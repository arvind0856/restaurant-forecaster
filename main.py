from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from datetime import date
from pydantic import BaseModel
import pandas as pd
import os

from database import engine, Base, get_db
import models
from ml_model import forecaster
from business_logic import calculate_staff, calculate_ingredients
from data_generator import generate_historical_data

# Create DB tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Restaurant Forecasting System", description="Self-learning forecasting for covers, staff, and ingredients.")

@app.get("/", include_in_schema=False)
def read_root():
    return RedirectResponse(url="/docs")

class ForecastRequest(BaseModel):
    target_date: date
    target_hour: int
    weather_condition: str
    is_holiday: int

class FeedbackRequest(BaseModel):
    forecast_id: int
    actual_covers: int
    actual_servers: int
    actual_chefs: int

@app.on_event("startup")
def startup_event():
    # On startup, generate historical data and train initial model if needed
    if not os.path.exists("data/historical_data.csv"):
        print("Generating initial historical data...")
        df = generate_historical_data(days=365)
    else:
        df = pd.read_csv("data/historical_data.csv")
    
    if not forecaster.is_trained:
        print("Training initial ML model...")
        forecaster.train_initial(df)

@app.post("/forecast")
def get_forecast(request: ForecastRequest, db: Session = Depends(get_db)):
    # 1. Predict covers
    input_data = {
        "target_hour": request.target_hour,
        "day_of_week": request.target_date.weekday(),
        "is_holiday": request.is_holiday,
        "weather_condition": request.weather_condition
    }
    
    predicted_covers = forecaster.predict(input_data)
    
    # 2. Apply business rules
    staff = calculate_staff(predicted_covers)
    ingredients = calculate_ingredients(predicted_covers)
    
    # 3. Save forecast to DB
    db_forecast = models.Forecast(
        target_date=request.target_date,
        target_hour=request.target_hour,
        weather_condition=request.weather_condition,
        is_holiday=request.is_holiday,
        predicted_covers=predicted_covers,
        predicted_servers=staff["servers"],
        predicted_chefs=staff["chefs"]
    )
    db.add(db_forecast)
    db.commit()
    db.refresh(db_forecast)
    
    return {
        "forecast_id": db_forecast.id,
        "predicted_covers": round(predicted_covers, 2),
        "predicted_staff": staff,
        "predicted_ingredients": ingredients
    }

@app.post("/feedback")
def submit_feedback(request: FeedbackRequest, db: Session = Depends(get_db)):
    # 1. Retrieve the original forecast
    db_forecast = db.query(models.Forecast).filter(models.Forecast.id == request.forecast_id).first()
    if not db_forecast:
        raise HTTPException(status_code=404, detail="Forecast not found")
        
    if db_forecast.feedback_received:
        raise HTTPException(status_code=400, detail="Feedback already submitted for this forecast")
    
    # 2. Save actuals to DB
    db_actual = models.Actual(
        forecast_id=request.forecast_id,
        target_date=db_forecast.target_date,
        target_hour=db_forecast.target_hour,
        actual_covers=request.actual_covers,
        actual_servers=request.actual_servers,
        actual_chefs=request.actual_chefs
    )
    db.add(db_actual)
    
    # Mark forecast as feedback received
    db_forecast.feedback_received = 1
    db.commit()
    
    # 3. Update the ML model (Online Learning)
    feedback_data = {
        "target_hour": db_forecast.target_hour,
        "day_of_week": db_forecast.target_date.weekday(),
        "is_holiday": db_forecast.is_holiday,
        "weather_condition": db_forecast.weather_condition,
        "actual_covers": request.actual_covers
    }
    
    # Incrementally train the model
    forecaster.update(feedback_data)
    
    return {"status": "success", "message": "Feedback recorded and model updated."}

from sqlalchemy import Column, Integer, Float, String, DateTime, Date
from database import Base

class Forecast(Base):
    __tablename__ = "forecasts"

    id = Column(Integer, primary_key=True, index=True)
    target_date = Column(Date, index=True)
    target_hour = Column(Integer)  # 0-23
    
    # Context
    weather_condition = Column(String) # e.g., sunny, rainy
    is_holiday = Column(Integer) # 0 or 1
    
    # Predictions
    predicted_covers = Column(Float)
    predicted_servers = Column(Integer)
    predicted_chefs = Column(Integer)
    
    # Status
    feedback_received = Column(Integer, default=0) # 0 or 1

class Actual(Base):
    __tablename__ = "actuals"

    id = Column(Integer, primary_key=True, index=True)
    forecast_id = Column(Integer, index=True) # Link to forecast
    target_date = Column(Date, index=True)
    target_hour = Column(Integer)
    
    # Actuals from manager
    actual_covers = Column(Integer)
    actual_servers = Column(Integer)
    actual_chefs = Column(Integer)

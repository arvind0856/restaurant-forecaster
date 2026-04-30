# Self-Learning Restaurant Forecasting System

This project is a self-learning restaurant forecasting system designed to predict hourly customer covers, staff scheduling requirements, and ingredient ordering needs. It features an online-learning feedback loop where managers can provide actual data to continuously improve the model's accuracy.

## Features
- **Simulated Historical Data**: Includes a data generator that creates realistic historical records incorporating weather, day of the week, and holidays.
- **Machine Learning**: Utilizes `scikit-learn`'s `SGDRegressor` to enable continuous "online learning" via `partial_fit` without retraining from scratch.
- **Business Logic Rules**: Translates predicted covers into actionable staff requirements (servers and chefs) and ingredient needs (proteins, vegetables, carbs).
- **FastAPI Backend**: A modern, fast web framework for building APIs with automatic interactive documentation (Swagger UI).
- **SQLite Database**: Uses SQLAlchemy to store forecasts and manager feedback.

## Tech Stack
- **Language**: Python 3
- **Framework**: FastAPI
- **Machine Learning**: Pandas, Scikit-Learn
- **Database**: SQLite, SQLAlchemy

## Project Structure
- `main.py`: The FastAPI application and API endpoints.
- `ml_model.py`: The machine learning logic, including model initialization, prediction, and the feedback update loop.
- `data_generator.py`: Script to simulate 1 year of historical training data.
- `business_logic.py`: Rule-based logic mapping predicted covers to staff and ingredient requirements.
- `database.py` & `models.py`: Database connection and SQLAlchemy schema definitions.
- `requirements.txt`: Project dependencies.

## Setup and Installation

1. **Install Dependencies:**
   Ensure you have Python installed, then install the required packages:
   ```bash
   pip install -r requirements.txt
   ```

2. **Start the Application:**
   Run the FastAPI server using Uvicorn:
   ```bash
   uvicorn main:app --reload
   ```
   *Note: On the first run, the system will automatically generate the `data/historical_data.csv` file and train the initial base model.*

## API Usage

Once the server is running, you can access the interactive API documentation by navigating to:
**http://127.0.0.1:8000/docs**

### 1. Predict (`POST /forecast`)
Submit the target date, hour, weather condition, and holiday status to receive a prediction for:
- Hourly customer covers
- Required Servers and Chefs
- Required Ingredients (lbs)

*The response will include a `forecast_id`.*

### 2. Feedback Loop (`POST /feedback`)
Using the `forecast_id` from the prediction step, submit the *actual* covers and staff used during that hour. This triggers the online learning mechanism, updating the ML model's weights to improve future predictions based on real-world outcomes.

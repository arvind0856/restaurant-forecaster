import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import os

def generate_historical_data(days=365):
    """
    Generates simulated historical data for restaurant forecasting.
    Includes date, hour, weather, holidays, and base covers.
    """
    start_date = datetime.now() - timedelta(days=days)
    
    data = []
    
    for day in range(days):
        current_date = start_date + timedelta(days=day)
        date_str = current_date.strftime("%Y-%m-%d")
        day_of_week = current_date.weekday()
        
        # Simulate holiday (approx 1 in 30 days)
        is_holiday = 1 if random.random() < 0.03 else 0
        
        # Simulate weather
        weather_conditions = ["sunny", "cloudy", "rainy", "snowy"]
        weights = [0.5, 0.3, 0.15, 0.05]
        weather = random.choices(weather_conditions, weights=weights)[0]
        
        # Daily base factor (weekends are busier)
        weekend_multiplier = 1.5 if day_of_week >= 5 else 1.0
        holiday_multiplier = 1.3 if is_holiday else 1.0
        weather_multiplier = 0.8 if weather in ["rainy", "snowy"] else 1.0
        
        # Hours of operation: 11 AM to 10 PM
        for hour in range(11, 23):
            # Hourly base factor (lunch and dinner peaks)
            if 12 <= hour <= 14:
                hour_multiplier = 1.2
            elif 18 <= hour <= 21:
                hour_multiplier = 1.5
            else:
                hour_multiplier = 0.5
                
            base_covers = 20 * weekend_multiplier * holiday_multiplier * weather_multiplier * hour_multiplier
            
            # Add some random noise
            actual_covers = max(0, int(np.random.normal(base_covers, 5)))
            
            # Simulated rule-based staff and ingredients for historical data
            actual_servers = max(1, actual_covers // 10)
            actual_chefs = max(2, actual_covers // 15)
            
            data.append({
                "target_date": date_str,
                "target_hour": hour,
                "day_of_week": day_of_week,
                "is_holiday": is_holiday,
                "weather_condition": weather,
                "actual_covers": actual_covers,
                "actual_servers": actual_servers,
                "actual_chefs": actual_chefs
            })
            
    df = pd.DataFrame(data)
    os.makedirs("data", exist_ok=True)
    df.to_csv("data/historical_data.csv", index=False)
    print(f"Generated {len(df)} records of historical data.")
    return df

if __name__ == "__main__":
    generate_historical_data()

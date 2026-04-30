import pandas as pd
import numpy as np
from sklearn.linear_model import SGDRegressor
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
import joblib
import os

MODEL_DIR = "models"
MODEL_PATH = os.path.join(MODEL_DIR, "sgd_model.pkl")
PREPROCESSOR_PATH = os.path.join(MODEL_DIR, "preprocessor.pkl")

# Features and target
CATEGORICAL_FEATURES = ["weather_condition"]
NUMERICAL_FEATURES = ["target_hour", "day_of_week", "is_holiday"]

class ForecasterModel:
    def __init__(self):
        self.model = None
        self.preprocessor = None
        self.is_trained = False
        self._load_or_init()

    def _load_or_init(self):
        os.makedirs(MODEL_DIR, exist_ok=True)
        if os.path.exists(MODEL_PATH) and os.path.exists(PREPROCESSOR_PATH):
            self.model = joblib.load(MODEL_PATH)
            self.preprocessor = joblib.load(PREPROCESSOR_PATH)
            self.is_trained = True
        else:
            self.model = SGDRegressor(learning_rate='constant', eta0=0.01, random_state=42)
            self.preprocessor = ColumnTransformer(
                transformers=[
                    ('num', StandardScaler(), NUMERICAL_FEATURES),
                    ('cat', OneHotEncoder(handle_unknown='ignore'), CATEGORICAL_FEATURES)
                ])
            self.is_trained = False

    def save(self):
        joblib.dump(self.model, MODEL_PATH)
        joblib.dump(self.preprocessor, PREPROCESSOR_PATH)

    def train_initial(self, df: pd.DataFrame):
        """Train the initial model on historical data."""
        X = df[NUMERICAL_FEATURES + CATEGORICAL_FEATURES]
        y = df["actual_covers"]
        
        # Fit preprocessor
        X_processed = self.preprocessor.fit_transform(X)
        
        # Initial fit
        self.model.partial_fit(X_processed, y)
        self.is_trained = True
        self.save()
        print("Initial model trained and saved.")

    def predict(self, input_data: dict) -> float:
        """Predict covers for a single instance."""
        df = pd.DataFrame([input_data])
        X_processed = self.preprocessor.transform(df[NUMERICAL_FEATURES + CATEGORICAL_FEATURES])
        pred = self.model.predict(X_processed)[0]
        return max(0.0, float(pred))

    def update(self, actual_data: dict):
        """Online learning step using partial_fit."""
        df = pd.DataFrame([actual_data])
        X_processed = self.preprocessor.transform(df[NUMERICAL_FEATURES + CATEGORICAL_FEATURES])
        y = np.array([actual_data["actual_covers"]])
        
        self.model.partial_fit(X_processed, y)
        self.save()
        print(f"Model updated with feedback: actual={y[0]}")

# Singleton instance
forecaster = ForecasterModel()

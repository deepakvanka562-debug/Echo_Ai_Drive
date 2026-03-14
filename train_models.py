import pandas as pd
import numpy as np
import re
import os
import joblib

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import r2_score, mean_squared_error
from sklearn.metrics import mean_absolute_error

# =========================
# Helper function
# =========================
def extract_number(value):
    if pd.isna(value):
        return np.nan
    match = re.search(r"[\d.]+", str(value))
    return float(match.group()) if match else np.nan


# =========================
# Paths
# =========================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATA_DIR = os.path.join(BASE_DIR, "data")
MODEL_DIR = os.path.join(BASE_DIR, "models")

os.makedirs(MODEL_DIR, exist_ok=True)

cars_path = os.path.join(DATA_DIR, "cars_ai.csv")
bikes_path = os.path.join(DATA_DIR, "bikes_ai.csv")


# =========================
# -------- CAR MODEL -------
# =========================
print("🔹 Training CAR model...")

cars = pd.read_csv(cars_path)

car_features = [
    "Year",
    "Engine HP",
    "Engine Cylinders",
    "Transmission Type",
    "Driven_Wheels",
    "Vehicle Size"
]

target_car = "city mpg"

cars = cars[car_features + [target_car]].dropna()

# Encode categorical columns
car_encoders = {}
for col in ["Transmission Type", "Driven_Wheels", "Vehicle Size"]:
    le = LabelEncoder()
    cars[col] = le.fit_transform(cars[col])
    car_encoders[col] = le

Xc = cars[car_features]
yc = cars[target_car]

Xc_train, Xc_test, yc_train, yc_test = train_test_split(
    Xc, yc, test_size=0.2, random_state=42
)

car_model = RandomForestRegressor(
    n_estimators=150,
    max_depth=12,
    random_state=42
)

car_model.fit(Xc_train, yc_train)

yc_pred = car_model.predict(Xc_test)

print("CAR MODEL PERFORMANCE")
print("R2 Score:", round(r2_score(yc_test, yc_pred), 3))
print("RMSE:", round(mean_squared_error(yc_test, yc_pred, squared=False), 2))
print("MAE:", round(mean_absolute_error(yc_test, yc_pred), 2))

joblib.dump(car_model, os.path.join(MODEL_DIR, "car_mpg_model.pkl"))
joblib.dump(car_encoders, os.path.join(MODEL_DIR, "car_encoders.pkl"))

print("✅ Car MPG model trained and saved\n")


# =========================
# -------- BIKE MODEL ------
# =========================
print("🔹 Training BIKE model...")

bikes = pd.read_csv(bikes_path, encoding="latin1")

bike_features = [
    "Displacement",
    "No. of Cylinders",
    "Engine Type",
    "Body Type"
]

target_bike = "City Mileage"

# Clean numeric columns
bikes["Displacement"] = bikes["Displacement"].apply(extract_number)
bikes["No. of Cylinders"] = bikes["No. of Cylinders"].apply(extract_number)
bikes["City Mileage"] = bikes["City Mileage"].apply(extract_number)

bikes = bikes[bike_features + [target_bike]].dropna()

# Encode categorical columns
bike_encoders = {}
for col in ["Engine Type", "Body Type"]:
    le = LabelEncoder()
    bikes[col] = le.fit_transform(bikes[col])
    bike_encoders[col] = le

Xb = bikes[bike_features]
yb = bikes[target_bike]

Xb_train, Xb_test, yb_train, yb_test = train_test_split(
    Xb, yb, test_size=0.2, random_state=42
)

bike_model = RandomForestRegressor(
    n_estimators=120,
    max_depth=10,
    random_state=42
)

bike_model.fit(Xb_train, yb_train)

yb_pred = bike_model.predict(Xb_test)

print("BIKE MODEL PERFORMANCE")
print("R2 Score:", round(r2_score(yb_test, yb_pred), 3))
print("RMSE:", round(mean_squared_error(yb_test, yb_pred, squared=False), 2))
print("MAE:", round(mean_absolute_error(yb_test, yb_pred), 2))

joblib.dump(bike_model, os.path.join(MODEL_DIR, "bike_mileage_model.pkl"))
joblib.dump(bike_encoders, os.path.join(MODEL_DIR, "bike_encoders.pkl"))

print("✅ Bike mileage model trained and saved")

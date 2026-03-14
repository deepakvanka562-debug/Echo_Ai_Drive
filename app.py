from flask import Flask, request, jsonify, render_template
import numpy as np
import pandas as pd
import joblib
import os
import re
import random
from datetime import datetime, timedelta
from sklearn.linear_model import LinearRegression
from dotenv import load_dotenv
import requests

load_dotenv()

ORS_API_KEY = os.getenv("ORS_API_KEY")

app = Flask(__name__)

# =========================
# PATH SETUP
# =========================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
MODEL_DIR = os.path.join(BASE_DIR, "models")

# =========================
# LOAD DATASETS
# =========================
cars_df = pd.read_csv(os.path.join(DATA_DIR, "cars_ai.csv"))
bikes_df = pd.read_csv(os.path.join(DATA_DIR, "bikes_ai.csv"), encoding="latin1")

# =========================
# LOAD MODELS
# =========================
car_model = joblib.load(os.path.join(MODEL_DIR, "car_mpg_model.pkl"))
car_encoders = joblib.load(os.path.join(MODEL_DIR, "car_encoders.pkl"))

bike_model = joblib.load(os.path.join(MODEL_DIR, "bike_mileage_model.pkl"))
bike_encoders = joblib.load(os.path.join(MODEL_DIR, "bike_encoders.pkl"))

behavior_co2_model = joblib.load("behavior_co2_model.pkl")
driver_type_model = joblib.load("driver_type_model.pkl")
driver_scaler = joblib.load("driver_scaler.pkl")

# =========================
# UTILITIES
# =========================
def clean_number(val):
    if pd.isna(val):
        return None
    match = re.findall(r"[\d.]+", str(val))
    return float(match[0]) if match else None

def carbon_from_mileage(mileage):
    return round(8887 / mileage, 2)

def co2_category(co2):
    if co2 < 150:
        return "Low", "Low emissions compared to most city vehicles."
    elif co2 < 220:
        return "Moderate", "CO₂ within typical urban driving range."
    else:
        return "High", "High emissions — eco-driving strongly recommended."

# =========================
# DISTRIBUTION
# =========================
CAR_Q1 = cars_df["city mpg"].quantile(0.25)
CAR_Q2 = cars_df["city mpg"].quantile(0.50)
CAR_Q3 = cars_df["city mpg"].quantile(0.75)

BIKE_DISP = bikes_df["Displacement"].apply(clean_number).dropna()
BIKE_Q1 = BIKE_DISP.quantile(0.25)
BIKE_Q2 = BIKE_DISP.quantile(0.50)
BIKE_Q3 = BIKE_DISP.quantile(0.75)

def dynamic_car_eco(mileage):
    if mileage >= CAR_Q3:
        return (40, 55), 0.18
    elif mileage >= CAR_Q2:
        return (50, 65), 0.13
    elif mileage >= CAR_Q1:
        return (55, 70), 0.10
    else:
        return (60, 75), 0.07

def dynamic_bike_eco(disp):
    if disp <= BIKE_Q1:
        return (30, 40), 0.18
    elif disp <= BIKE_Q2:
        return (35, 45), 0.14
    elif disp <= BIKE_Q3:
        return (40, 55), 0.10
    else:
        return (50, 65), 0.07

# =========================
# AUTO-FILL
# =========================
def autofill_car_attributes(make, model, year):
    subset = cars_df[
        (cars_df["Make"].str.lower() == make.lower()) &
        (cars_df["Model"].str.lower() == model.lower()) &
        (cars_df["Year"] == year)
    ]
    if subset.empty:
        return None
    return {
        "hp": subset["Engine HP"].median(),
        "cyl": subset["Engine Cylinders"].mode()[0],
        "trans": subset["Transmission Type"].mode()[0],
        "drive": subset["Driven_Wheels"].mode()[0],
        "size": subset["Vehicle Size"].mode()[0]
    }

def autofill_bike_attributes(company, variant):
    subset = bikes_df[
        (bikes_df["Company Name"].str.lower() == company.lower()) &
        (bikes_df["Variant Name"].str.lower() == variant.lower())
    ]
    if subset.empty:
        return None
    row = subset.iloc[0]
    return {
        "disp": clean_number(row["Displacement"]),
        "cyl": clean_number(row["No. of Cylinders"]),
        "engine": row["Engine Type"],
        "body": row["Body Type"]
    }

# =========================
# AI BEHAVIOR
# =========================
def ai_behavior_analysis(mileage, avg_speed, speed_std, km_year, throttle):
    X = np.array([[mileage, avg_speed, speed_std, km_year, throttle]])
    predicted_co2 = float(behavior_co2_model.predict(X)[0])

    cluster_X = np.array([[speed_std, throttle, predicted_co2]])
    cluster_scaled = driver_scaler.transform(cluster_X)
    cluster = int(driver_type_model.predict(cluster_scaled)[0])

    driver_map = {0: "Eco Driver", 1: "Normal Driver", 2: "Aggressive Driver"}
    eco_score = max(0, 100 - int(predicted_co2 / 3))

    return {
        "ai_co2": round(predicted_co2, 2),
        "driver_type": driver_map.get(cluster, "Normal Driver"),
        "eco_score": eco_score
    }

# =========================
# GRAPHS + SERIES
# =========================
def co2_vs_speed(mileage):
    speeds = list(range(20, 101, 10))
    co2 = [round(carbon_from_mileage(mileage * (1 - abs(s-50)/150)), 2) for s in speeds]
    return speeds, co2

def yearly_forecast(co2, eco_co2, km=10000):
    normal = round(co2 * km / 1000, 2)
    eco = round(eco_co2 * km / 1000, 2)
    saved = round(normal - eco, 2)
    trees = round(saved / 21, 1)
    return normal, eco, saved, trees

def simulate_daily_co2(base_co2, days=30, driver_type="normal"):
    series = []
    for _ in range(days):
        if driver_type == "eco":
            factor = random.uniform(0.85, 0.95)
        elif driver_type == "aggressive":
            factor = random.uniform(1.1, 1.25)
        else:
            factor = random.uniform(0.95, 1.05)
        series.append(round(base_co2 * factor, 2))
    return series

def forecast_co2(series, horizon=7):
    series = np.array(series).reshape(-1, 1)
    X = np.arange(len(series)).reshape(-1, 1)
    model = LinearRegression()
    model.fit(X, series)
    future_X = np.arange(len(series), len(series) + horizon).reshape(-1, 1)
    return model.predict(future_X).round(2).flatten().tolist()

# =========================
# ROUTES
# =========================
@app.route("/")
def home():
    return render_template("index.html")

@app.route("/get_routes", methods=["POST"])
def get_routes():
    data = request.json
    start = data["start"]
    end = data["end"]

    url = "https://api.openrouteservice.org/v2/directions/driving-car"

    headers = {
        "Authorization": ORS_API_KEY,
        "Content-Type": "application/json"
    }

    body = {
        "coordinates": [start, end],
        "alternative_routes": {
            "target_count": 2,
            "weight_factor": 1.4,
            "share_factor": 0.6
        }
    }

    # 🔹 Step 1: Call ORS
    response = requests.post(url, json=body, headers=headers)

    # 🔹 Step 2: Convert to JSON
    routes_data = response.json()
    print("ORS RESPONSE:", routes_data)

    # 🔹 If ORS returned error, return it directly
    if "routes" not in routes_data:
        return routes_data

    predicted_mileage = 18  # temporary

    # 🔹 Step 3: Add CO2 Calculation
    for route in routes_data["routes"]:
        distance_km = route["summary"]["distance"] / 1000
        fuel_used = distance_km / predicted_mileage
        co2 = fuel_used * 2.31
        route["co2"] = co2

    # 🔹 Step 4: Return modified JSON
    return routes_data

@app.route("/predict", methods=["POST"])
def predict():
    try:
        data = request.json
        vehicle = data.get("vehicle")

        # ---------- CAR ----------
        if vehicle == "car":
            auto = autofill_car_attributes(
                data.get("make",""),
                data.get("model",""),
                int(data.get("year",0))
            )
            if not auto:
                return jsonify({"error": "Car not found"}), 400

            X = [[
                int(data["year"]),
                auto["hp"],
                auto["cyl"],
                car_encoders["Transmission Type"].transform([auto["trans"]])[0],
                car_encoders["Driven_Wheels"].transform([auto["drive"]])[0],
                car_encoders["Vehicle Size"].transform([auto["size"]])[0]
            ]]
            mileage = float(car_model.predict(X)[0])
            (eco_min, eco_max), gain = dynamic_car_eco(mileage)

        # ---------- BIKE ----------
        else:
            auto = autofill_bike_attributes(
                data.get("company",""),
                data.get("variant","")
            )
            if not auto:
                return jsonify({"error": "Bike not found"}), 400

            X = [[
                auto["disp"],
                auto["cyl"],
                bike_encoders["Engine Type"].transform([auto["engine"]])[0],
                bike_encoders["Body Type"].transform([auto["body"]])[0]
            ]]
            mileage = float(bike_model.predict(X)[0])
            (eco_min, eco_max), gain = dynamic_bike_eco(auto["disp"])

        carbon = carbon_from_mileage(mileage)
        eco_mileage = mileage * (1 + gain)
        eco_carbon = carbon_from_mileage(eco_mileage)

        speeds, co2_curve = co2_vs_speed(mileage)
        yearly_n, yearly_e, saved, trees = yearly_forecast(carbon, eco_carbon)
        level, message = co2_category(carbon)

        ai = ai_behavior_analysis(
            mileage,
            (eco_min + eco_max) / 2,
            12,
            12000,
            0.35
        )

        driver_type = ai["driver_type"].lower()
        daily_series = simulate_daily_co2(
            carbon, 30,
            "eco" if "eco" in driver_type else
            "aggressive" if "aggressive" in driver_type else
            "normal"
        )

        future_7 = forecast_co2(daily_series, 7)



        return jsonify({
            "predicted_mileage": round(mileage,2),
            "eco_mileage": round(eco_mileage,2),
            "carbon": carbon,
            "eco_carbon": eco_carbon,
            "eco_speed": f"{eco_min} – {eco_max}",
            "gain": f"{int(gain*100)}%",
            "co2_level": level,
            "note": message,
            "ai_behavior": ai,
            "co2_vs_speed": {"speed": speeds, "co2": co2_curve},
            "yearly": {
                "normal": yearly_n,
                "eco": yearly_e,
                "saved": saved,
                "trees": trees
            },
            "forecast": {
                "past": daily_series,
                "future_7": future_7
            }
        })

    except Exception as e:
        print("PREDICT ERROR:", e)
        return jsonify({"error": "Prediction failed"}), 500

@app.route("/forecast", methods=["POST"])
def forecast():
    try:
        data = request.json
        series = data.get("co2_series")
        if not series or len(series) < 5:
            return jsonify({"error": "At least 5 values required"}), 400
        return jsonify({
            "forecast_7": forecast_co2(series, 7)
        })
    except Exception as e:
        print("FORECAST ERROR:", e)
        return jsonify({"error": "Forecast failed"}), 500

if __name__ == "__main__":
    app.run(debug=True)

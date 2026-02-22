import pandas as pd
import joblib
from sklearn.ensemble import RandomForestRegressor
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

# Load data
df = pd.read_csv("behavior_ai_data.csv")

# ===============================
# MODEL 1: Driving Behavior CO₂ Model
# ===============================
X = df[[
    "base_mileage",
    "avg_speed",
    "speed_std",
    "km_year",
    "throttle_aggression"
]]

y = df["co2_actual"]

co2_model = RandomForestRegressor(
    n_estimators=200,
    max_depth=12,
    random_state=42
)
co2_model.fit(X, y)

joblib.dump(co2_model, "behavior_co2_model.pkl")

# ===============================
# MODEL 2: Driver Type AI (Clustering)
# ===============================
cluster_features = df[[
    "speed_std",
    "throttle_aggression",
    "co2_actual"
]]

scaler = StandardScaler()
X_scaled = scaler.fit_transform(cluster_features)

kmeans = KMeans(n_clusters=3, random_state=42, n_init=10)
kmeans.fit(X_scaled)

joblib.dump(kmeans, "driver_type_model.pkl")
joblib.dump(scaler, "driver_scaler.pkl")

print("✅ AI models trained & saved")

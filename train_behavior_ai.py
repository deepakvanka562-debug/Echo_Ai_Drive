import numpy as np
import pandas as pd

np.random.seed(42)
N = 8000

# Base vehicle efficiency (from your ML mileage model)
base_mileage = np.random.uniform(12, 30, N)

# Driving behavior features
avg_speed = np.random.normal(55, 12, N).clip(25, 100)
speed_std = np.random.uniform(3, 25, N)          # speed fluctuation
km_year = np.random.uniform(3000, 25000, N)
throttle_aggression = np.random.uniform(0, 1, N) # 0 = smooth, 1 = aggressive

# Mileage loss due to behavior (THIS is what AI learns)
mileage_drop_pct = (
    0.05 * (avg_speed > 70) +
    0.25 * (speed_std / 25) +
    0.30 * throttle_aggression
)

actual_mileage = base_mileage * (1 - mileage_drop_pct)

# CO₂ formula (same as your app)
co2_actual = 8887 / actual_mileage

df = pd.DataFrame({
    "base_mileage": base_mileage,
    "avg_speed": avg_speed,
    "speed_std": speed_std,
    "km_year": km_year,
    "throttle_aggression": throttle_aggression,
    "co2_actual": co2_actual
})

df.to_csv("behavior_ai_data.csv", index=False)
print("✅ Dataset generated:", df.shape)

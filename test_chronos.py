from forecast import forecast_co2

series = [120, 118, 121, 119, 117, 116, 118, 115, 114, 113]

future = forecast_co2(series, horizon=7)

print("Past:", series)
print("Forecast:", future)

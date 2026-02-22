# forecast.py
import torch
from chronos import ChronosPipeline

pipeline = ChronosPipeline.from_pretrained(
    "amazon/chronos-t5-small"
)

def forecast_co2(series, horizon=7):
    context = torch.tensor(series, dtype=torch.float32)

    forecast = pipeline.predict(
        context,
        prediction_length=horizon
    )

    # ---- Normalize output ----
    # forecast may be:
    # - tensor([N values])
    # - tensor([[N values]])
    # - list[tensor([N values])]

    if isinstance(forecast, list):
        forecast = forecast[0]

    if isinstance(forecast, torch.Tensor):
        forecast = forecast.flatten()

    # 🔥 ONLY TAKE REQUIRED HORIZON
    forecast = forecast[:horizon]

    return [round(float(v), 2) for v in forecast.tolist()]

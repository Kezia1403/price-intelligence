"""Compare ARIMA with the naive forecast. Usage: python forecast.py data.csv (columns: date,price)"""
import sys

import pandas as pd
from statsmodels.tsa.arima.model import ARIMA


def evaluate(prices, order=(1, 1, 1), test_share=0.2):
    """One-step-ahead MAE on the last part of the series."""
    values = prices.astype(float).reset_index(drop=True)
    split = int(len(values) * (1 - test_share))
    model = ARIMA(values[:split], order=order).fit()
    predicted = model.apply(values).predict(start=split)  # parameters come from train only
    actual = values[split:]
    naive = values.shift(1)[split:]  # "same as yesterday"
    return {"naive_mae": (actual - naive).abs().mean(),
            "arima_mae": (actual - predicted).abs().mean()}


if __name__ == "__main__":
    data = pd.read_csv(sys.argv[1], parse_dates=["date"]).sort_values("date")
    result = evaluate(data["price"].dropna())
    gain = 100 * (1 - result["arima_mae"] / result["naive_mae"])
    print(result, f"improvement over naive: {gain:.1f}%")

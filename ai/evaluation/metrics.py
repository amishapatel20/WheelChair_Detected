"""Metric utilities for legitimate evaluation once a labeled holdout is defined."""
from sklearn.metrics import mean_absolute_error, mean_absolute_percentage_error, mean_squared_error


def regression_metrics(actual: list[float], predicted: list[float]) -> dict[str, float]:
    return {
        "mae": float(mean_absolute_error(actual, predicted)),
        "rmse": float(mean_squared_error(actual, predicted) ** .5),
        "mape": float(mean_absolute_percentage_error(actual, predicted)),
    }


import warnings

import numpy as np
import pandas as pd
from statsmodels.tsa.holtwinters import ExponentialSmoothing

HORIZON = 6
TEST_PERIODS = 4
MIN_MONTHS = 36 + HORIZON * TEST_PERIODS


def monthly_series(history):
    """Price per month, with any missing months filled in."""
    return history.set_index("month")["price"].asfreq("MS").interpolate()


def predict(series, months=HORIZON):
    model = ExponentialSmoothing(
        series,
        trend="add",
        damped_trend=True,
        seasonal="add",
        seasonal_periods=12,
        initialization_method="estimated",
    )
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return model.fit().forecast(months)


def percent_error(predicted, actual):
    return float(np.mean(np.abs(predicted - actual) / actual) * 100)


def backtest(series):
    """Average error of the model, and of repeating the last price, on past periods."""
    model_errors, baseline_errors = [], []
    for period in range(TEST_PERIODS, 0, -1):
        cut = len(series) - HORIZON * period
        train = series.iloc[:cut]
        actual = series.iloc[cut : cut + HORIZON].to_numpy()
        model_errors.append(percent_error(predict(train).to_numpy(), actual))
        baseline_errors.append(percent_error(np.repeat(train.iloc[-1], HORIZON), actual))
    return float(np.mean(model_errors)), float(np.mean(baseline_errors))
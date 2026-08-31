"""
Pytest Unit Tests for Demand Forecasting Models.
"""

import pytest
import pandas as pd
import numpy as np
from src.forecasting import DemandForecaster, ForecastingMetrics


def test_forecasting_metrics():
    y_true = np.array([10.0, 20.0, 30.0])
    y_pred = np.array([12.0, 18.0, 30.0])

    mae = ForecastingMetrics.calculate_mae(y_true, y_pred)
    assert round(mae, 2) == 1.33

    rmse = ForecastingMetrics.calculate_rmse(y_true, y_pred)
    assert rmse > 0


def test_demand_forecaster_evaluation():
    dates = pd.date_range("2025-01-01", periods=30, freq="D")
    demand = np.sin(np.linspace(0, 10, 30)) * 10 + 20
    ts = pd.Series(demand, index=dates)

    forecaster = DemandForecaster(ts)
    res = forecaster.evaluate_all_models(test_pct=0.2)

    assert len(res) > 0
    assert "Model" in res.columns
    assert "RMSE" in res.columns

    best_model = res.iloc[0]["Model"]
    fc_df, summary = forecaster.generate_future_forecast(best_model, horizon_days=14)

    assert len(fc_df) == 14
    assert "Forecast_Demand" in fc_df.columns
    assert summary["total_forecasted_units"] > 0

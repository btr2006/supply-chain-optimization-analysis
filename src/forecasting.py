"""
Time-Series Demand Forecasting Engine.
Implements Naive, Moving Average, Exponential Smoothing, and ARIMA models.
Evaluates using chronological splits and selects optimal model based on MAE/RMSE.
"""

import numpy as np
import pandas as pd
from typing import Dict, Tuple, Any, List, Optional
from sklearn.metrics import mean_absolute_error, mean_squared_error
from statsmodels.tsa.api import ExponentialSmoothing, SimpleExpSmoothing
from statsmodels.tsa.arima.model import ARIMA
import warnings

warnings.filterwarnings("ignore")


class ForecastingMetrics:
    """Computes time-series forecasting evaluation metrics safely."""

    @staticmethod
    def calculate_mae(y_true: np.ndarray, y_pred: np.ndarray) -> float:
        return float(mean_absolute_error(y_true, y_pred))

    @staticmethod
    def calculate_rmse(y_true: np.ndarray, y_pred: np.ndarray) -> float:
        return float(np.sqrt(mean_squared_error(y_true, y_pred)))

    @staticmethod
    def calculate_mape(y_true: np.ndarray, y_pred: np.ndarray) -> float:
        """MAPE calculated safely, avoiding divide-by-zero on 0 demand days."""
        mask = y_true != 0
        if not np.any(mask):
            return 0.0
        mape = np.mean(np.abs((y_true[mask] - y_pred[mask]) / y_true[mask])) * 100.0
        return float(mape)


class DemandForecaster:
    """Manages model fitting, validation evaluation, model selection, and horizon prediction."""

    def __init__(self, series: pd.Series):
        # Ensure daily frequency time series
        self.series = series.copy().dropna()
        if len(self.series) < 14:
            raise ValueError("Time series requires at least 14 days of observations for forecasting.")

    def chronological_split(self, test_pct: float = 0.2) -> Tuple[pd.Series, pd.Series]:
        """Splits time series chronologically without shuffling."""
        split_idx = int(len(self.series) * (1.0 - test_pct))
        train = self.series.iloc[:split_idx]
        test = self.series.iloc[split_idx:]
        return train, test

    def fit_predict_naive(self, train: pd.Series, horizon: int) -> np.ndarray:
        """Naive Baseline: predicts last observed value in train."""
        last_val = train.iloc[-1]
        return np.full(shape=(horizon,), fill_value=last_val)

    def fit_predict_moving_average(self, train: pd.Series, horizon: int, window: int = 7) -> np.ndarray:
        """Moving Average Baseline: predicts mean of last window days."""
        win_size = min(window, len(train))
        ma_val = train.iloc[-win_size:].mean()
        return np.full(shape=(horizon,), fill_value=ma_val)

    def fit_predict_exp_smoothing(self, train: pd.Series, horizon: int) -> np.ndarray:
        """Exponential Smoothing Model (Holt-Winters or Simple)."""
        try:
            model = SimpleExpSmoothing(train, initialization_method="estimated").fit()
            preds = model.forecast(horizon)
            return np.maximum(0, preds.values)
        except Exception:
            return self.fit_predict_moving_average(train, horizon, window=14)

    def fit_predict_arima(self, train: pd.Series, horizon: int, order: Tuple[int, int, int] = (1, 1, 1)) -> np.ndarray:
        """ARIMA Statistical Time Series Model."""
        try:
            model = ARIMA(train, order=order).fit()
            preds = model.forecast(horizon)
            return np.maximum(0, preds.values)
        except Exception:
            return self.fit_predict_exp_smoothing(train, horizon)

    def evaluate_all_models(self, test_pct: float = 0.2) -> pd.DataFrame:
        """
        Evaluates Naive, Moving Avg, Exp Smoothing, and ARIMA on validation set.
        Returns model comparison DataFrame sorted by RMSE.
        """
        train, test = self.chronological_split(test_pct)
        horizon = len(test)

        results = []
        models = [
            ("Naive Baseline", lambda tr, h: self.fit_predict_naive(tr, h)),
            ("Moving Average (7-Day)", lambda tr, h: self.fit_predict_moving_average(tr, h, window=7)),
            ("Moving Average (14-Day)", lambda tr, h: self.fit_predict_moving_average(tr, h, window=14)),
            ("Exponential Smoothing", lambda tr, h: self.fit_predict_exp_smoothing(tr, h)),
            ("ARIMA (1,1,1)", lambda tr, h: self.fit_predict_arima(tr, h, order=(1, 1, 1)))
        ]

        y_true = test.values
        for model_name, func in models:
            try:
                y_pred = func(train, horizon)
                mae = ForecastingMetrics.calculate_mae(y_true, y_pred)
                rmse = ForecastingMetrics.calculate_rmse(y_true, y_pred)
                mape = ForecastingMetrics.calculate_mape(y_true, y_pred)
                
                results.append({
                    "Model": model_name,
                    "MAE": round(mae, 2),
                    "RMSE": round(rmse, 2),
                    "MAPE (%)": round(mape, 2)
                })
            except Exception as e:
                continue

        df_results = pd.DataFrame(results).sort_values("RMSE").reset_index(drop=True)
        return df_results

    def generate_future_forecast(
        self, 
        model_name: str, 
        horizon_days: int = 30
    ) -> Tuple[pd.DataFrame, Dict[str, float]]:
        """
        Fits selected best model on FULL time-series and forecasts `horizon_days` ahead.
        Includes 95% upper and lower prediction bounds.
        """
        last_date = self.series.index.max()
        future_dates = pd.date_range(start=last_date + pd.Timedelta(days=1), periods=horizon_days, freq="D")

        if "Naive" in model_name:
            preds = self.fit_predict_naive(self.series, horizon_days)
            std_err = self.series.std()
        elif "Moving Average (7-Day)" in model_name:
            preds = self.fit_predict_moving_average(self.series, horizon_days, window=7)
            std_err = self.series.tail(7).std()
        elif "Moving Average (14-Day)" in model_name:
            preds = self.fit_predict_moving_average(self.series, horizon_days, window=14)
            std_err = self.series.tail(14).std()
        elif "ARIMA" in model_name:
            try:
                model = ARIMA(self.series, order=(1, 1, 1)).fit()
                fc_res = model.get_forecast(horizon_days)
                preds = np.maximum(0, fc_res.predicted_mean.values)
                conf = fc_res.conf_int(alpha=0.05)
                lower_b = np.maximum(0, conf.iloc[:, 0].values)
                upper_b = conf.iloc[:, 1].values
                
                forecast_df = pd.DataFrame({
                    "Date": future_dates,
                    "Forecast_Demand": preds.round(1),
                    "Lower_Bound_95": lower_b.round(1),
                    "Upper_Bound_95": upper_b.round(1)
                })
                
                summary = {
                    "total_forecasted_units": float(preds.sum()),
                    "avg_daily_demand": float(preds.mean()),
                    "peak_demand": float(preds.max())
                }
                return forecast_df, summary
            except Exception:
                preds = self.fit_predict_exp_smoothing(self.series, horizon_days)
                std_err = self.series.std()
        else:
            # Exponential Smoothing default
            preds = self.fit_predict_exp_smoothing(self.series, horizon_days)
            std_err = self.series.std()

        # Compute confidence interval bounds using standard error
        if np.isnan(std_err) or std_err == 0:
            std_err = 1.0

        lower_b = np.maximum(0, preds - 1.96 * std_err)
        upper_b = preds + 1.96 * std_err

        forecast_df = pd.DataFrame({
            "Date": future_dates,
            "Forecast_Demand": preds.round(1),
            "Lower_Bound_95": lower_b.round(1),
            "Upper_Bound_95": upper_b.round(1)
        })

        summary = {
            "total_forecasted_units": float(preds.sum()),
            "avg_daily_demand": float(preds.mean()),
            "peak_demand": float(preds.max())
        }

        return forecast_df, summary

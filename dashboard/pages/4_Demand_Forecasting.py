"""
Page 4: Demand Forecasting Dashboard.
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.append(str(BASE_DIR))

from src.forecasting import DemandForecaster
from src.data_ingestion import DataIngestion
from src.data_preprocessing import DataPreprocessor

st.set_page_config(page_title="Demand Forecasting", page_icon="🔮", layout="wide")

st.title("🔮 Time-Series Demand Forecasting Engine")
st.caption("Benchmark Naive, Moving Average, Exponential Smoothing, and ARIMA models with chronological validation and 95% confidence intervals.")

clean_dsets = st.session_state.get("clean_dsets", {})
if not clean_dsets:
    ing = DataIngestion()
    raw_dsets, _ = ing.load_all_datasets()
    clean_dsets = DataPreprocessor.preprocess_all(raw_dsets)

orders_df = clean_dsets.get("orders", pd.DataFrame())

if orders_df.empty:
    st.error("No order data available for demand forecasting.")
    st.stop()

# Selection Panel
st.markdown("### Forecast Configuration")
pcol1, pcol2, pcol3 = st.columns(3)

with pcol1:
    product_list = ["All Products (Aggregate)"] + sorted(list(orders_df["Product_ID"].unique()))
    selected_prod = st.selectbox("Select Target Product:", product_list)

with pcol2:
    horizon_days = st.selectbox("Forecast Horizon:", [30, 60, 90], index=0)

with pcol3:
    test_pct = st.slider("Chronological Validation Split (% Test):", 10, 30, 20) / 100.0

# Prepare Time Series Data
if selected_prod == "All Products (Aggregate)":
    ts_series = DataPreprocessor.build_daily_demand_series(orders_df)
else:
    ts_series = DataPreprocessor.build_daily_demand_series(orders_df, product_id=selected_prod)

if len(ts_series) < 14:
    st.warning("Insufficient historical data for selected product (requires at least 14 days).")
    st.stop()

# Initialize Forecaster
forecaster = DemandForecaster(ts_series)

# Benchmark Models
with st.spinner("Benchmarking forecasting models on chronological validation set..."):
    eval_df = forecaster.evaluate_all_models(test_pct=test_pct)

st.markdown("### 🏆 Model Validation Benchmark")
bcol1, bcol2 = st.columns([1, 2])

with bcol1:
    st.dataframe(eval_df, use_container_width=True)
    best_model_name = eval_df.iloc[0]["Model"]
    st.success(f"Best Recommended Model: **{best_model_name}** (Lowest RMSE: {eval_df.iloc[0]['RMSE']})")

with bcol2:
    selected_model = st.selectbox("Choose Model for Future Forecast:", eval_df["Model"].tolist(), index=0)

# Generate Future Forecast
forecast_df, fc_summary = forecaster.generate_future_forecast(selected_model, horizon_days=horizon_days)

# Metric summary
scol1, scol2, scol3 = st.columns(3)
scol1.metric("Projected Total Demand", f"{int(round(fc_summary['total_forecasted_units'])):,} units")
scol2.metric("Avg Daily Demand Rate", f"{fc_summary['avg_daily_demand']:.1f} units/day")
scol3.metric("Peak Single-Day Demand", f"{fc_summary['peak_demand']:.1f} units")

st.markdown("---")

# Forecast Chart Visualization
st.subheader(f"📈 Demand Forecast ({horizon_days}-Day Horizon) using {selected_model}")

# Create Plotly Chart with History, Forecast, and 95% Confidence Bounds
fig = go.Figure()

# Historical Demand
fig.add_trace(go.Scatter(
    x=ts_series.index,
    y=ts_series.values,
    name="Historical Demand",
    line=dict(color="#38bdf8", width=2)
))

# Forecast Demand
fig.add_trace(go.Scatter(
    x=forecast_df["Date"],
    y=forecast_df["Forecast_Demand"],
    name="Forecasted Demand",
    line=dict(color="#10b981", width=3, dash="dash")
))

# Upper & Lower Bounds Shade
fig.add_trace(go.Scatter(
    x=list(forecast_df["Date"]) + list(forecast_df["Date"])[::-1],
    y=list(forecast_df["Upper_Bound_95"]) + list(forecast_df["Lower_Bound_95"])[::-1],
    fill="toself",
    fillcolor="rgba(16, 185, 129, 0.15)",
    line=dict(color="rgba(255,255,255,0)"),
    hoverinfo="skip",
    showlegend=True,
    name="95% Confidence Interval"
))

fig.update_layout(
    template="plotly_dark",
    height=480,
    xaxis_title="Date",
    yaxis_title="Demand Quantity (Units)",
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
)

st.plotly_chart(fig, use_container_width=True)

# Data Table Expander
with st.expander("📄 View Forecast Data Table"):
    st.dataframe(forecast_df, use_container_width=True)

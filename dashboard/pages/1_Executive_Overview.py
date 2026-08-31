"""
Page 1: Executive Overview Dashboard (Indian Currency ₹).
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as bg
from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.append(str(BASE_DIR))

from src.sales_analytics import SalesAnalytics
from src.inventory_analytics import InventoryAnalytics
from src.supplier_analytics import SupplierAnalytics
from src.logistics_analytics import LogisticsAnalytics
from src.data_ingestion import DataIngestion
from src.data_preprocessing import DataPreprocessor

st.set_page_config(page_title="Executive Overview", page_icon="📊", layout="wide")

st.title("📊 Executive Supply Chain Overview (India)")
st.caption("High-level key performance indicators, risk exposure, and operational summary in Indian Rupees (₹).")

# Load Data
clean_dsets = st.session_state.get("clean_dsets", {})
if not clean_dsets:
    ing = DataIngestion()
    raw_dsets, _ = ing.load_all_datasets()
    clean_dsets = DataPreprocessor.preprocess_all(raw_dsets)

sales_engine = SalesAnalytics(clean_dsets.get("orders", pd.DataFrame()))
inv_engine = InventoryAnalytics(clean_dsets.get("inventory", pd.DataFrame()), clean_dsets.get("orders", pd.DataFrame()))
sup_engine = SupplierAnalytics(clean_dsets.get("suppliers", pd.DataFrame()), clean_dsets.get("shipments", pd.DataFrame()))
log_engine = LogisticsAnalytics(clean_dsets.get("shipments", pd.DataFrame()), clean_dsets.get("orders", pd.DataFrame()))

# Compute Metrics
sales_kpis = sales_engine.get_executive_kpis()
inv_metrics = inv_engine.compute_inventory_metrics()
inv_kpis = inv_engine.get_inventory_kpis(inv_metrics)
sup_scored = sup_engine.compute_supplier_scores()
sup_kpis = sup_engine.get_supplier_kpis(sup_scored)
log_kpis = log_engine.get_logistics_kpis()

# Executive KPI Cards (Row 1)
col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    st.metric("Total Revenue", f"₹ {sales_kpis.get('total_revenue', 0):,.2f}")

with col2:
    st.metric("Total Orders", f"{sales_kpis.get('total_orders', 0):,}")

with col3:
    st.metric("Units Sold", f"{sales_kpis.get('total_units', 0):,}")

with col4:
    st.metric("Inventory Value", f"₹ {inv_kpis.get('total_inventory_value', 0):,.2f}")

with col5:
    st.metric("On-Time Delivery", f"{sup_kpis.get('avg_on_time_delivery_pct', 0):.1f}%")

st.markdown("---")

# Executive Risk Cards (Row 2)
rcol1, rcol2, rcol3, rcol4 = st.columns(4)

with rcol1:
    high_stockout = inv_kpis.get("high_stockout_risk_count", 0)
    st.metric("Stockout Risk SKUs", f"{high_stockout}", delta="-Critical" if high_stockout > 0 else "Optimal", delta_color="inverse")

with rcol2:
    high_sup = sup_kpis.get("high_risk_supplier_count", 0)
    st.metric("High-Risk Suppliers", f"{high_sup}", delta="-Alert" if high_sup > 0 else "Good", delta_color="inverse")

with rcol3:
    delayed_rate = log_kpis.get("delayed_shipment_rate", 0.0)
    st.metric("Shipment Delay Rate", f"{delayed_rate:.1f}%", delta="-Delayed" if delayed_rate > 15 else "On-Schedule", delta_color="inverse")

with rcol4:
    items_reorder = inv_kpis.get("items_needing_reorder", 0)
    st.metric("Items Needing Reorder", f"{items_reorder}")

st.markdown("---")

# Charts Section (2x2 Grid)
c1, c2 = st.columns(2)

with c1:
    st.subheader("📈 Monthly Revenue & Order Volume")
    trend_df = sales_engine.get_monthly_sales_trend()
    if not trend_df.empty:
        fig_trend = px.line(
            trend_df, 
            x="YearMonth", 
            y="Revenue", 
            markers=True,
            title="Revenue Trend (₹)",
            color_discrete_sequence=["#38bdf8"]
        )
        fig_trend.update_layout(template="plotly_dark", height=340)
        st.plotly_chart(fig_trend, use_container_width=True)
    else:
        st.info("No order data available for trend chart.")

with c2:
    st.subheader("🍩 Category Revenue Contribution")
    cat_df = sales_engine.get_sales_by_category()
    if not cat_df.empty:
        fig_cat = px.pie(
            cat_df, 
            names="Category", 
            values="Revenue", 
            hole=0.4,
            title="Revenue Share by Category",
            color_discrete_sequence=px.colors.qualitative.Pastel
        )
        fig_cat.update_layout(template="plotly_dark", height=340)
        st.plotly_chart(fig_cat, use_container_width=True)
    else:
        st.info("No category data available.")

c3, c4 = st.columns(2)

with c3:
    st.subheader("🗺️ Regional Sales Volume (India)")
    reg_df = sales_engine.get_sales_by_region()
    if not reg_df.empty:
        fig_reg = px.bar(
            reg_df, 
            x="Region", 
            y="Revenue", 
            color="Region",
            title="Total Revenue by Indian Region (₹)",
            color_discrete_sequence=px.colors.sequential.Teal
        )
        fig_reg.update_layout(template="plotly_dark", height=340)
        st.plotly_chart(fig_reg, use_container_width=True)

with c4:
    st.subheader("⚠️ Stockout Risk Breakdown")
    if not inv_metrics.empty:
        stockout_counts = inv_metrics["Stockout_Risk"].value_counts().reset_index()
        stockout_counts.columns = ["Risk_Level", "Count"]
        fig_risk = px.pie(
            stockout_counts, 
            names="Risk_Level", 
            values="Count",
            title="Inventory Risk Classification",
            color="Risk_Level",
            color_discrete_map={"HIGH": "#ef4444", "MEDIUM": "#f59e0b", "LOW": "#10b981"}
        )
        fig_risk.update_layout(template="plotly_dark", height=340)
        st.plotly_chart(fig_risk, use_container_width=True)

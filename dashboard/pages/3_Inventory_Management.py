"""
Page 3: Inventory Management & Optimization Dashboard (Indian Hubs).
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.append(str(BASE_DIR))

from src.inventory_analytics import InventoryAnalytics
from src.data_ingestion import DataIngestion
from src.data_preprocessing import DataPreprocessor

st.set_page_config(page_title="Inventory Management", page_icon="🏬", layout="wide")

st.title("🏬 Inventory Management & Safety Stock Optimization")
st.caption("Track stock levels across Indian warehouse hubs (Mumbai, Delhi NCR, Bengaluru, Chennai) in INR (₹).")

clean_dsets = st.session_state.get("clean_dsets", {})
if not clean_dsets:
    ing = DataIngestion()
    raw_dsets, _ = ing.load_all_datasets()
    clean_dsets = DataPreprocessor.preprocess_all(raw_dsets)

inv_df = clean_dsets.get("inventory", pd.DataFrame())
orders_df = clean_dsets.get("orders", pd.DataFrame())

if inv_df.empty:
    st.error("No inventory data available.")
    st.stop()

inv_engine = InventoryAnalytics(inv_df, orders_df)

# Service Level Selector (Z-score)
st.markdown("### Inventory Formula Parameters")
scol1, scol2 = st.columns(2)
with scol1:
    target_sl = st.select_slider(
        "Target Service Level (%)", 
        options=[90.0, 95.0, 98.0, 99.0], 
        value=95.0,
        help="Higher service level increases Safety Stock to reduce stockout probability."
    )

z_map = {90.0: 1.28, 95.0: 1.65, 98.0: 2.05, 99.0: 2.33}
z_val = z_map[target_sl]

inv_metrics = inv_engine.compute_inventory_metrics(z_score=z_val)
inv_kpis = inv_engine.get_inventory_kpis(inv_metrics)

# Inventory KPIs
mcol1, mcol2, mcol3, mcol4, mcol5 = st.columns(5)
mcol1.metric("Total Inventory Value", f"₹ {inv_kpis['total_inventory_value']:,.2f}")
mcol2.metric("Total SKUs Managed", f"{inv_kpis['total_skus']}")
mcol3.metric("Stockout Risk (HIGH)", f"{inv_kpis['high_stockout_risk_count']}", delta="-Action Needed" if inv_kpis['high_stockout_risk_count'] > 0 else "OK", delta_color="inverse")
mcol4.metric("Overstock Risk (HIGH)", f"{inv_kpis['high_overstock_risk_count']}")
mcol5.metric("Reorder Recommended", f"{inv_kpis['items_needing_reorder']}")

st.markdown("---")

# Visual Inventory Comparison Chart
st.subheader("📦 Stock Level vs Reorder Point (ROP) & Safety Stock")
if not inv_metrics.empty:
    fig_inv = go.Figure()
    fig_inv.add_trace(go.Bar(
        x=inv_metrics["Product_ID"] + " (" + inv_metrics["Warehouse_ID"] + ")",
        y=inv_metrics["Current_Stock"],
        name="Current Stock",
        marker_color="#38bdf8"
    ))
    fig_inv.add_trace(go.Bar(
        x=inv_metrics["Product_ID"] + " (" + inv_metrics["Warehouse_ID"] + ")",
        y=inv_metrics["Calculated_Safety_Stock"],
        name="Safety Stock (SS)",
        marker_color="#f59e0b"
    ))
    fig_inv.add_trace(go.Scatter(
        x=inv_metrics["Product_ID"] + " (" + inv_metrics["Warehouse_ID"] + ")",
        y=inv_metrics["Calculated_ROP"],
        name="Reorder Point (ROP)",
        mode="lines+markers",
        line=dict(color="#ef4444", width=3)
    ))
    fig_inv.update_layout(template="plotly_dark", barmode="group", height=420, title="Inventory Optimization Levels per Indian Hub SKU")
    st.plotly_chart(fig_inv, use_container_width=True)

st.markdown("---")

# Searchable Inventory Table
st.subheader("🔍 Searchable Inventory Matrix")
search_term = st.text_input("Search Product ID or Warehouse ID (WH-BOM, WH-DEL, WH-BLR, WH-MAA):", "")

filtered_matrix = inv_metrics.copy()
if search_term:
    filtered_matrix = filtered_matrix[
        filtered_matrix["Product_ID"].str.contains(search_term, case=False) |
        filtered_matrix["Warehouse_ID"].str.contains(search_term, case=False)
    ]

display_cols = [
    "Product_ID", "Warehouse_ID", "Current_Stock", "Calculated_Safety_Stock", 
    "Calculated_ROP", "Days_of_Inventory", "Stockout_Risk", "Overstock_Risk", 
    "Replenishment_Needed", "Recommended_Order_Qty"
]

st.dataframe(
    filtered_matrix[display_cols].style.highlight_between(
        subset=["Days_of_Inventory"], left=0, right=7, color="#7f1d1d"
    ),
    use_container_width=True,
    height=400
)

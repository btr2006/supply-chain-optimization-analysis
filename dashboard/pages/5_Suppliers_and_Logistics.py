"""
Page 5: Suppliers & Logistics Analytics Dashboard (Indian Enterprise Logistics).
"""

import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.append(str(BASE_DIR))

from src.supplier_analytics import SupplierAnalytics
from src.logistics_analytics import LogisticsAnalytics
from src.data_ingestion import DataIngestion
from src.data_preprocessing import DataPreprocessor

st.set_page_config(page_title="Suppliers & Logistics", page_icon="🚚", layout="wide")

st.title("🚚 Indian Supplier Performance & Logistics Analytics")
st.caption("Evaluate Indian enterprise suppliers (Tata Electronics, Bharat Forge, Reliance Petrochem, TCPL Packaging, Samvardhana Motherson), defect rates, lead times, and freight lane delays.")

clean_dsets = st.session_state.get("clean_dsets", {})
if not clean_dsets:
    ing = DataIngestion()
    raw_dsets, _ = ing.load_all_datasets()
    clean_dsets = DataPreprocessor.preprocess_all(raw_dsets)

suppliers_df = clean_dsets.get("suppliers", pd.DataFrame())
shipments_df = clean_dsets.get("shipments", pd.DataFrame())
orders_df = clean_dsets.get("orders", pd.DataFrame())

if suppliers_df.empty:
    st.error("No supplier dataset available.")
    st.stop()

sup_engine = SupplierAnalytics(suppliers_df, shipments_df)
log_engine = LogisticsAnalytics(shipments_df, orders_df)

sup_scored = sup_engine.compute_supplier_scores()
sup_kpis = sup_engine.get_supplier_kpis(sup_scored)
log_kpis = log_engine.get_logistics_kpis()

# Supplier & Logistics KPIs
mcol1, mcol2, mcol3, mcol4, mcol5 = st.columns(5)
mcol1.metric("Avg Supplier Score", f"{sup_kpis['avg_supplier_score']:.1f}/100")
mcol2.metric("On-Time Delivery", f"{sup_kpis['avg_on_time_delivery_pct']:.1f}%")
mcol3.metric("Avg Defect Rate", f"{sup_kpis['avg_defect_rate_pct']:.2f}%")
mcol4.metric("Shipment Delay Rate", f"{log_kpis['delayed_shipment_rate']:.1f}%")
mcol5.metric("Avg Delay Duration", f"{log_kpis['avg_delay_days']:.1f} days")

st.markdown("---")

tab1, tab2 = st.tabs(["🏭 Supplier Scoring & Benchmarking", "🚢 Logistics & Carrier Delays"])

with tab1:
    st.subheader("Composite Supplier Score Matrix")
    st.caption("Weighted scoring: On-Time Delivery (40%), Defect Rate (25%), Lead Time (20%), Cost Competitiveness (15%)")
    
    col_left, col_right = st.columns([3, 2])
    with col_left:
        fig_sup = px.scatter(
            sup_scored,
            x="Defect_Rate_Pct",
            y="On_Time_Delivery_Pct",
            size="Composite_Score",
            color="Supplier_Rating",
            hover_name="Supplier_Name",
            text="Supplier_ID",
            title="Supplier Reliability Map (OTD % vs Defect %)",
            color_discrete_map={
                "EXCELLENT": "#10b981", 
                "SATISFACTORY": "#38bdf8", 
                "NEEDS IMPROVEMENT": "#f59e0b",
                "HIGH RISK": "#ef4444"
            },
            template="plotly_dark"
        )
        fig_sup.update_traces(textposition="top center")
        st.plotly_chart(fig_sup, use_container_width=True)

    with col_right:
        display_cols = ["Supplier_ID", "Supplier_Name", "Composite_Score", "Supplier_Rating", "Lead_Time_Days", "Minimum_Order_Quantity"]
        st.dataframe(sup_scored[display_cols], use_container_width=True, height=400)

with tab2:
    st.subheader("Logistics Performance by Shipping Mode (Domestic Indian Freight)")
    mode_df = log_engine.get_performance_by_mode()
    
    if not mode_df.empty:
        lcol1, lcol2 = st.columns(2)
        with lcol1:
            fig_mode = px.bar(
                mode_df, 
                x="Shipping_Mode", 
                y="Delay_Rate_Pct", 
                title="Delay Rate (%) by Shipping Mode",
                color="Delay_Rate_Pct",
                color_continuous_scale="Reds",
                template="plotly_dark"
            )
            st.plotly_chart(fig_mode, use_container_width=True)

        with lcol2:
            fig_cost = px.bar(
                mode_df, 
                x="Shipping_Mode", 
                y="Total_Shipping_Cost", 
                title="Total Shipping Spend (₹) by Mode",
                color="Shipping_Mode",
                template="plotly_dark"
            )
            st.plotly_chart(fig_cost, use_container_width=True)

        st.dataframe(mode_df, use_container_width=True)

"""
Page 2: Sales & Demand Analytics Dashboard (Indian Market).
"""

import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.append(str(BASE_DIR))

from src.sales_analytics import SalesAnalytics
from src.data_ingestion import DataIngestion
from src.data_preprocessing import DataPreprocessor

st.set_page_config(page_title="Sales & Demand Analytics", page_icon="📈", layout="wide")

st.title("📈 Sales & Demand Analytics (Indian Enterprise Data)")
st.caption("Deep-dive into sales velocity, product demand patterns, regional performance, and Pareto ABC analysis in INR (₹).")

clean_dsets = st.session_state.get("clean_dsets", {})
if not clean_dsets:
    ing = DataIngestion()
    raw_dsets, _ = ing.load_all_datasets()
    clean_dsets = DataPreprocessor.preprocess_all(raw_dsets)

orders_df = clean_dsets.get("orders", pd.DataFrame())

if orders_df.empty:
    st.error("No orders dataset available.")
    st.stop()

sales_engine = SalesAnalytics(orders_df)

# Filters Sidebar / Top Bar
st.markdown("### Filter Analysis")
fcol1, fcol2, fcol3 = st.columns(3)

with fcol1:
    all_cats = ["All"] + list(orders_df["Category"].dropna().unique())
    selected_cat = st.selectbox("Product Category:", all_cats)

with fcol2:
    all_regs = ["All"] + list(orders_df["Region"].dropna().unique())
    selected_reg = st.selectbox("Indian Region:", all_regs)

with fcol3:
    all_whs = ["All"] + list(orders_df["Warehouse_ID"].dropna().unique())
    selected_wh = st.selectbox("Logistics Warehouse Hub:", all_whs)

# Apply Filters
filtered_orders = orders_df.copy()
if selected_cat != "All":
    filtered_orders = filtered_orders[filtered_orders["Category"] == selected_cat]
if selected_reg != "All":
    filtered_orders = filtered_orders[filtered_orders["Region"] == selected_reg]
if selected_wh != "All":
    filtered_orders = filtered_orders[filtered_orders["Warehouse_ID"] == selected_wh]

filtered_sales = SalesAnalytics(filtered_orders)
kpis = filtered_sales.get_executive_kpis()

# KPIs Row
kcol1, kcol2, kcol3, kcol4 = st.columns(4)
kcol1.metric("Filtered Revenue", f"₹ {kpis['total_revenue']:,.2f}")
kcol2.metric("Filtered Orders", f"{kpis['total_orders']:,}")
kcol3.metric("Units Sold", f"{kpis['total_units']:,}")
kcol4.metric("Avg Order Value", f"₹ {kpis['avg_order_value']:,.2f}")

st.markdown("---")

# Visual Analytics
tab1, tab2, tab3 = st.tabs(["📊 Category & Region", "🔝 Top Products & ABC Pareto", "📅 Sales Trends"])

with tab1:
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Category Revenue Breakdown (₹)")
        cat_df = filtered_sales.get_sales_by_category()
        if not cat_df.empty:
            fig = px.bar(cat_df, x="Category", y="Revenue", text_auto=".2s", color="Category", template="plotly_dark")
            st.plotly_chart(fig, use_container_width=True)
    with c2:
        st.subheader("Regional Performance (India)")
        reg_df = filtered_sales.get_sales_by_region()
        if not reg_df.empty:
            fig2 = px.bar(reg_df, x="Region", y="Revenue", text_auto=".2s", color="Region", template="plotly_dark")
            st.plotly_chart(fig2, use_container_width=True)

with tab2:
    st.subheader("Pareto 80/20 ABC Analysis")
    st.caption("Class A (Top 80% revenue), Class B (Next 15% revenue), Class C (Bottom 5% revenue)")
    abc_df = filtered_sales.get_abc_analysis()
    if not abc_df.empty:
        c_left, c_right = st.columns([2, 1])
        with c_left:
            fig_abc = px.bar(
                abc_df, 
                x="Product_Name", 
                y="Revenue", 
                color="ABC_Class",
                title="Revenue Contribution by Product (₹)",
                color_discrete_map={"A": "#10b981", "B": "#38bdf8", "C": "#64748b"},
                template="plotly_dark"
            )
            st.plotly_chart(fig_abc, use_container_width=True)
        with c_right:
            st.dataframe(
                abc_df[["Product_ID", "Product_Name", "Revenue", "ABC_Class"]],
                use_container_width=True,
                height=380
            )

with tab3:
    st.subheader("Daily Demand Velocity")
    daily_sales = filtered_orders.groupby("Order_Date")["Quantity"].sum().reset_index()
    if not daily_sales.empty:
        fig_daily = px.line(daily_sales, x="Order_Date", y="Quantity", title="Daily Units Sold", template="plotly_dark")
        st.plotly_chart(fig_daily, use_container_width=True)

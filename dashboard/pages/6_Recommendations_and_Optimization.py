"""
Page 6: Explainable Recommendations & MILP Procurement Optimization Dashboard (INR ₹).
"""

import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.append(str(BASE_DIR))

from src.inventory_analytics import InventoryAnalytics
from src.supplier_analytics import SupplierAnalytics
from src.logistics_analytics import LogisticsAnalytics
from src.risk_engine import RiskEngine
from src.optimization_engine import ProcurementOptimizer
from src.recommendation_engine import RecommendationEngine
from src.data_ingestion import DataIngestion
from src.data_preprocessing import DataPreprocessor

st.set_page_config(page_title="Recommendations & Optimization", page_icon="💡", layout="wide")

st.title("💡 Actionable Recommendations & MILP Procurement Optimizer")
st.caption("Explainable data-backed recommendations and mathematical linear programming solver for constrained procurement optimization in Indian Rupees (₹).")

clean_dsets = st.session_state.get("clean_dsets", {})
if not clean_dsets:
    ing = DataIngestion()
    raw_dsets, _ = ing.load_all_datasets()
    clean_dsets = DataPreprocessor.preprocess_all(raw_dsets)

inv_df = clean_dsets.get("inventory", pd.DataFrame())
orders_df = clean_dsets.get("orders", pd.DataFrame())
suppliers_df = clean_dsets.get("suppliers", pd.DataFrame())
shipments_df = clean_dsets.get("shipments", pd.DataFrame())

if inv_df.empty or suppliers_df.empty:
    st.error("Required datasets missing for optimization.")
    st.stop()

# Compute Analytics & Risks
inv_engine = InventoryAnalytics(inv_df, orders_df)
inv_metrics = inv_engine.compute_inventory_metrics()

sup_engine = SupplierAnalytics(suppliers_df, shipments_df)
sup_scored = sup_engine.compute_supplier_scores()

risk_engine = RiskEngine(inv_metrics, sup_scored, shipments_df)
prod_risks = risk_engine.evaluate_product_risks()
sup_risks = risk_engine.evaluate_supplier_risks()
log_risks = risk_engine.evaluate_delivery_risks()

# Optimization Control Section
st.markdown("### ⚙️ Mathematical Procurement LP/MILP Solver Parameters")
pcol1, pcol2 = st.columns(2)

with pcol1:
    budget_limit = st.slider("Procurement Budget Limit (₹):", 500000, 20000000, 5000000, step=250000, help="Maximum procurement budget in INR (₹)")

with pcol2:
    wh_capacity = st.slider("Max Warehouse Storage Capacity (Units):", 10000, 300000, 100000, step=10000)

# Run MILP Optimizer
optimizer = ProcurementOptimizer(inv_metrics, suppliers_df, budget_limit=budget_limit, warehouse_capacity=wh_capacity)
opt_df, opt_summary = optimizer.optimize_procurement()

# Generate Recommendations
rec_engine = RecommendationEngine(prod_risks, sup_risks, log_risks, opt_df)
all_recs = rec_engine.generate_all_recommendations()

# Render MILP Solver Results
st.markdown("### 🧮 MILP Optimization Summary")
scol1, scol2, scol3, scol4 = st.columns(4)
scol1.metric("Solver Status", opt_summary.get("status", "N/A"))
scol2.metric("Total Procurement Cost", f"₹ {opt_summary.get('total_procurement_cost', 0):,.2f}")
scol3.metric("Budget Utilization", f"{opt_summary.get('budget_utilized_pct', 0):.1f}%")
scol4.metric("Units Ordered", f"{opt_summary.get('total_units_ordered', 0):,}")

st.markdown("---")

tab1, tab2 = st.tabs(["💡 Business Recommendation Cards", "📋 Recommended Purchase Orders (MILP Solution)"])

with tab1:
    st.subheader("Explainable Business Action Items")
    
    # Render Critical Inventory Actions
    if all_recs["inventory_actions"]:
        st.markdown("#### 🚨 Critical Inventory & Stockout Actions")
        for rec in all_recs["inventory_actions"]:
            with st.container():
                st.warning(f"**{rec['title']}**")
                st.markdown(f"**Reason:** {rec['reason']}")
                st.markdown(f"**Recommended Action:** {rec['action']}")
                st.markdown("---")
    else:
        st.success("No critical inventory replenishment alerts detected.")

    # Render Supplier Alerts
    if all_recs["supplier_alerts"]:
        st.markdown("#### 🏭 Supplier Risk & Audit Alerts")
        for rec in all_recs["supplier_alerts"]:
            with st.container():
                st.error(f"**{rec['title']}**")
                st.markdown(f"**Reason:** {rec['reason']}")
                st.markdown(f"**Recommended Action:** {rec['action']}")
                st.markdown("---")

    # Render Logistics Alerts
    if all_recs["logistics_alerts"]:
        st.markdown("#### 🚚 Logistics Lane & Delivery Delay Alerts")
        for rec in all_recs["logistics_alerts"]:
            with st.container():
                st.info(f"**{rec['title']}**")
                st.markdown(f"**Reason:** {rec['reason']}")
                st.markdown(f"**Recommended Action:** {rec['action']}")
                st.markdown("---")

with tab2:
    st.subheader("Optimal Purchase Order Schedule (MILP Output)")
    if not opt_df.empty:
        orders_only = opt_df[opt_df["Optimal_Order_Qty"] > 0]
        if not orders_only.empty:
            st.dataframe(orders_only, use_container_width=True)
            
            fig_opt = px.bar(
                orders_only,
                x="Product_ID",
                y="Total_Procurement_Cost",
                color="Supplier_Name",
                title="Procurement Spend (₹) Allocation by Product",
                template="plotly_dark"
            )
            st.plotly_chart(fig_opt, use_container_width=True)
        else:
            st.info("Current stock is sufficient across all SKUs. No purchase orders required.")

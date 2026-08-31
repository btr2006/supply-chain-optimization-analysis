"""
Supply Chain Optimization & Demand Forecasting System - Main Streamlit Entry Point.
"""

import streamlit as st
import pandas as pd
import numpy as np
from pathlib import Path
import sys

# Add project root directory to path
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE_DIR))

from src.data_ingestion import DataIngestion, load_dataset_from_uploaded_files
from src.data_validation import DataValidator
from src.data_preprocessing import DataPreprocessor
from src.database import DatabaseManager

# Page Configuration
st.set_page_config(
    page_title="Supply Chain Analytics & Optimization",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Modern High-End Analytics Dashboard Design
CUSTOM_CSS = """
<style>
    /* Metric Cards */
    .metric-card {
        background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
        border-radius: 12px;
        padding: 20px;
        border: 1px solid #334155;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
        color: #f8fafc;
    }
    .metric-title {
        font-size: 0.85rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: #94a3b8;
        margin-bottom: 6px;
    }
    .metric-value {
        font-size: 1.8rem;
        font-weight: 700;
        color: #38bdf8;
    }
    .metric-subtitle {
        font-size: 0.75rem;
        color: #64748b;
        margin-top: 4px;
    }
    
    /* Badges */
    .badge-high {
        background-color: #ef4444;
        color: white;
        padding: 3px 8px;
        border-radius: 6px;
        font-weight: bold;
        font-size: 0.8rem;
    }
    .badge-medium {
        background-color: #f59e0b;
        color: white;
        padding: 3px 8px;
        border-radius: 6px;
        font-weight: bold;
        font-size: 0.8rem;
    }
    .badge-low {
        background-color: #10b981;
        color: white;
        padding: 3px 8px;
        border-radius: 6px;
        font-weight: bold;
        font-size: 0.8rem;
    }
</style>
"""

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


@st.cache_data(ttl=3600)
def load_bundled_data():
    """Loads and preprocesses bundled sample datasets."""
    ingestion = DataIngestion()
    raw_datasets, status = ingestion.load_all_datasets()
    validation_reports = DataValidator.validate_all(raw_datasets)
    clean_datasets = DataPreprocessor.preprocess_all(raw_datasets)
    
    # Save to SQLite
    db = DatabaseManager()
    db.save_datasets(clean_datasets)

    return raw_datasets, validation_reports, clean_datasets, status


# Sidebar Navigation & Data Controls
with st.sidebar:
    st.image("https://img.icons8.com/isometric/96/delivery.png", width=64)
    st.title("Supply Chain OS")
    st.caption("Data-Driven Analytics & Decision Support")
    st.markdown("---")

    data_option = st.radio("Dataset Source:", ["Bundled Sample Data", "Upload CSV Files"])
    
    uploaded_files = {}
    if data_option == "Upload CSV Files":
        uploaded_files["orders"] = st.file_uploader("Upload Orders CSV", type=["csv"])
        uploaded_files["inventory"] = st.file_uploader("Upload Inventory CSV", type=["csv"])
        uploaded_files["suppliers"] = st.file_uploader("Upload Suppliers CSV", type=["csv"])
        uploaded_files["shipments"] = st.file_uploader("Upload Shipments CSV", type=["csv"])

    st.markdown("---")
    st.info("System Status: **Active** | DB: **Connected**")


# Load Datasets
try:
    if data_option == "Upload CSV Files" and any(uploaded_files.values()):
        uploaded_raw = load_dataset_from_uploaded_files(uploaded_files)
        # Fallback to sample data for missing uploaded datasets
        bundled_raw, _, _, _ = load_bundled_data()
        for k in ["orders", "inventory", "suppliers", "shipments"]:
            if k not in uploaded_raw or uploaded_raw[k].empty:
                uploaded_raw[k] = bundled_raw[k]
        
        val_reports = DataValidator.validate_all(uploaded_raw)
        clean_dsets = DataPreprocessor.preprocess_all(uploaded_raw)
        raw_dsets = uploaded_raw
    else:
        raw_dsets, val_reports, clean_dsets, load_status = load_bundled_data()

    st.session_state["clean_dsets"] = clean_dsets
    st.session_state["raw_dsets"] = raw_dsets
    st.session_state["val_reports"] = val_reports

except Exception as e:
    st.error(f"Failed to initialize data pipeline: {str(e)}")


# Main Welcome Page Content
st.title("📦 Supply Chain Analytics & Optimization System")
st.markdown("""
Welcome to the **Data-Driven Supply Chain Optimization & Demand Forecasting Platform**.
This decision-support tool evaluates historical sales, forecasts demand, optimizes inventory reorder points, tracks supplier risk, and runs mathematical linear programming (MILP) procurement optimization.

### Navigation Overview:
* 📊 **1. Executive Overview**: High-level KPIs, revenue trends, stockout risk distribution.
* 📈 **2. Sales & Demand**: Category performance, regional sales, ABC Pareto analysis.
* 🏬 **3. Inventory Management**: Safety stock, ROP calculations, stockout & overstock risks.
* 🔮 **4. Demand Forecasting**: Time-series model benchmark (Naive, Moving Avg, Exp Smoothing, ARIMA) & 30/60/90 day predictions.
* 🚚 **5. Suppliers & Logistics**: Weighted composite supplier scores (0-100), defect rates, freight delays.
* 💡 **6. Recommendations & Optimization**: MILP procurement solver under budget/capacity constraints & explainable action items.
""")

st.markdown("---")

# Sample Data Inspection & CSV Download Section
st.subheader("📂 Sample Datasets & CSV Download Center")
st.caption("Inspect and download the bundled sample CSV datasets (Orders, Inventory, Suppliers, Shipments).")

tab_ord, tab_inv, tab_sup, tab_ship = st.tabs(["🛒 Orders CSV", "🏬 Inventory CSV", "🏭 Suppliers CSV", "🚢 Shipments CSV"])

with tab_ord:
    df_ord = raw_dsets.get("orders", pd.DataFrame())
    if not df_ord.empty:
        col1, col2 = st.columns([4, 1])
        col1.write(f"**Rows:** {len(df_ord):,} | **Columns:** {len(df_ord.columns)}")
        col2.download_button(
            label="📥 Download orders.csv",
            data=df_ord.to_csv(index=False),
            file_name="orders.csv",
            mime="text/csv"
        )
        st.dataframe(df_ord.head(50), use_container_width=True)

with tab_inv:
    df_inv = raw_dsets.get("inventory", pd.DataFrame())
    if not df_inv.empty:
        col1, col2 = st.columns([4, 1])
        col1.write(f"**Rows:** {len(df_inv):,} | **Columns:** {len(df_inv.columns)}")
        col2.download_button(
            label="📥 Download inventory.csv",
            data=df_inv.to_csv(index=False),
            file_name="inventory.csv",
            mime="text/csv"
        )
        st.dataframe(df_inv, use_container_width=True)

with tab_sup:
    df_sup = raw_dsets.get("suppliers", pd.DataFrame())
    if not df_sup.empty:
        col1, col2 = st.columns([4, 1])
        col1.write(f"**Rows:** {len(df_sup):,} | **Columns:** {len(df_sup.columns)}")
        col2.download_button(
            label="📥 Download suppliers.csv",
            data=df_sup.to_csv(index=False),
            file_name="suppliers.csv",
            mime="text/csv"
        )
        st.dataframe(df_sup, use_container_width=True)

with tab_ship:
    df_ship = raw_dsets.get("shipments", pd.DataFrame())
    if not df_ship.empty:
        col1, col2 = st.columns([4, 1])
        col1.write(f"**Rows:** {len(df_ship):,} | **Columns:** {len(df_ship.columns)}")
        col2.download_button(
            label="📥 Download shipments.csv",
            data=df_ship.to_csv(index=False),
            file_name="shipments.csv",
            mime="text/csv"
        )
        st.dataframe(df_ship.head(50), use_container_width=True)

st.success("You can test custom data anytime by uploading your own CSVs in the sidebar!")

"""
System Configuration & Hyperparameters for Supply Chain Analytics Engine.
"""

from pathlib import Path

# Base Paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
SAMPLE_DATA_DIR = DATA_DIR / "sample"
DB_PATH = DATA_DIR / "supply_chain.db"

# Data Schema Definitions (Required & Expected Columns)
REQUIRED_COLUMNS = {
    "orders": [
        "Order_ID", "Order_Date", "Product_ID", "Product_Name", "Category", 
        "Region", "Quantity", "Unit_Price", "Customer_ID", "Warehouse_ID", "Supplier_ID"
    ],
    "inventory": [
        "Product_ID", "Warehouse_ID", "Current_Stock", "Reorder_Level", 
        "Safety_Stock", "Lead_Time_Days", "Holding_Cost", "Stockout_Days"
    ],
    "suppliers": [
        "Supplier_ID", "Supplier_Name", "Product_ID", "Supplier_Cost", 
        "Lead_Time_Days", "On_Time_Delivery_Rate", "Defect_Rate", "Minimum_Order_Quantity"
    ],
    "shipments": [
        "Shipment_ID", "Order_ID", "Supplier_ID", "Warehouse_ID", 
        "Dispatch_Date", "Expected_Delivery", "Actual_Delivery", "Shipping_Cost", "Shipping_Mode"
    ]
}

# Inventory & Service Level Z-Scores (Standard Normal Distribution)
SERVICE_LEVEL_Z = {
    0.90: 1.28,
    0.95: 1.65,
    0.98: 2.05,
    0.99: 2.33
}
DEFAULT_SERVICE_LEVEL = 0.95
DEFAULT_Z_SCORE = SERVICE_LEVEL_Z[DEFAULT_SERVICE_LEVEL]

# Supplier Score Weights (Must sum to 1.0)
SUPPLIER_SCORE_WEIGHTS = {
    "on_time_delivery": 0.40,  # 40%
    "defect_rate": 0.25,        # 25%
    "lead_time": 0.20,          # 20%
    "cost_competitiveness": 0.15 # 15%
}

# Risk Classification Thresholds
RISK_THRESHOLDS = {
    "days_of_inventory_critical": 7.0,     # < 7 days = HIGH stockout risk
    "days_of_inventory_warning": 14.0,     # < 14 days = MEDIUM stockout risk
    "days_of_inventory_overstock": 90.0,   # > 90 days = HIGH overstock risk
    "supplier_otd_low": 0.85,              # OTD < 85% = HIGH supplier risk
    "supplier_defect_high": 0.05,          # Defect rate > 5% = HIGH supplier risk
    "delivery_delay_days_warning": 2.0,    # Delay > 2 days = HIGH delivery risk
    "demand_cv_high": 0.50                 # Coefficient of Variation > 0.5 = HIGH volatility
}

# Default Optimization Parameters (INR Currency ₹)
DEFAULT_OPTIMIZATION_CONFIG = {
    "budget_limit": 5000000.0,       # Maximum procurement budget (₹ 50 Lakhs)
    "warehouse_max_units": 100000,    # Storage capacity limit
    "holding_cost_rate": 0.15        # Annual holding cost percentage
}

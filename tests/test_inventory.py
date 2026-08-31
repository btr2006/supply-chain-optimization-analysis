"""
Pytest Unit Tests for Inventory Optimization and Reorder Point Calculations.
"""

import pytest
import pandas as pd
import numpy as np
from src.inventory_analytics import InventoryAnalytics


def test_reorder_point_and_safety_stock_math():
    inv_df = pd.DataFrame([{
        "Product_ID": "P101",
        "Warehouse_ID": "WH-01",
        "Current_Stock": 10,
        "Reorder_Level": 20,
        "Safety_Stock": 5,
        "Lead_Time_Days": 4,
        "Holding_Cost": 2.0,
        "Stockout_Days": 0
    }])

    # 10 days of order data with demand 5 per day -> D_avg = 5, std = 0
    dates = pd.date_range("2025-01-01", periods=10, freq="D")
    orders_list = [{"Order_ID": f"O{i}", "Order_Date": d, "Product_ID": "P101", "Quantity": 5} for i, d in enumerate(dates)]
    orders_df = pd.DataFrame(orders_list)

    engine = InventoryAnalytics(inv_df, orders_df)
    res = engine.compute_inventory_metrics(z_score=1.65)

    assert len(res) == 1
    row = res.iloc[0]
    
    # Lead time demand = 5 * 4 = 20
    # Safety stock = 1.65 * 0 * sqrt(4) = 0
    # ROP = 20 + 0 = 20
    assert row["Lead_Time_Demand"] == 20.0
    assert row["Calculated_ROP"] == 20.0
    assert row["Days_of_Inventory"] == 2.0  # 10 / 5 = 2 days
    assert row["Stockout_Risk"] == "HIGH"

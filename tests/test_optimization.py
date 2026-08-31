"""
Pytest Unit Tests for MILP Procurement Optimization Solver.
"""

import pytest
import pandas as pd
from src.optimization_engine import ProcurementOptimizer


def test_milp_procurement_optimization_solver():
    inv_df = pd.DataFrame([{
        "Product_ID": "P101",
        "Warehouse_ID": "WH-01",
        "Current_Stock": 10,
        "Calculated_Safety_Stock": 10,
        "Calculated_ROP": 30,
        "Holding_Cost": 2.0,
        "Replenishment_Needed": True
    }])

    suppliers_df = pd.DataFrame([{
        "Product_ID": "P101",
        "Supplier_Name": "Supplier Alpha",
        "Supplier_Cost": 50.0,
        "Minimum_Order_Quantity": 20
    }])

    optimizer = ProcurementOptimizer(inv_df, suppliers_df, budget_limit=100000.0, warehouse_capacity=1000)
    opt_df, summary = optimizer.optimize_procurement()

    assert summary["status"] == "Optimal"
    assert len(opt_df) == 1
    # Order quantity should be at least (30 + 10 - 10 = 30), which is >= MOQ 20
    row = opt_df.iloc[0]
    assert row["Optimal_Order_Qty"] >= 30
    assert row["Total_Procurement_Cost"] == row["Optimal_Order_Qty"] * 50.0

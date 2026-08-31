"""
Pytest Unit Tests for Risk Classification Engine.
"""

import pytest
import pandas as pd
from src.risk_engine import RiskEngine


def test_risk_classification_and_factors():
    inv_metrics = pd.DataFrame([{
        "Product_ID": "P101",
        "Warehouse_ID": "WH-01",
        "Current_Stock": 5,
        "Days_of_Inventory": 3.0,
        "Calculated_Safety_Stock": 15,
        "Calculated_ROP": 30,
        "Std_Daily_Demand": 2.0,
        "Avg_Daily_Demand": 1.6
    }])

    sup_scored = pd.DataFrame([{
        "Supplier_ID": "SUP-01",
        "Supplier_Name": "Supplier A",
        "Effective_OTD": 0.70,
        "Defect_Rate": 0.08,
        "Composite_Score": 50.0
    }])

    shipments = pd.DataFrame([{
        "Shipment_ID": "S1",
        "Shipping_Mode": "Air Express",
        "Is_Delayed": True,
        "Delay_Days": 5
    }])

    engine = RiskEngine(inv_metrics, sup_scored, shipments)
    p_risk = engine.evaluate_product_risks()
    s_risk = engine.evaluate_supplier_risks()

    assert p_risk.iloc[0]["Stockout_Risk"] == "HIGH"
    assert "Days of Inventory" in p_risk.iloc[0]["Contributing_Factors"]

    assert s_risk.iloc[0]["Supplier_Risk"] == "HIGH"
    assert "Low On-Time Delivery" in s_risk.iloc[0]["Contributing_Factors"]

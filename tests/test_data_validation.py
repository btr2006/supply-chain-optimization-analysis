"""
Pytest Unit Tests for Data Validation & Preprocessing.
"""

import pytest
import pandas as pd
import numpy as np
from src.data_validation import DataValidator
from src.data_preprocessing import DataPreprocessor


def test_data_validation_orders_schema():
    df_valid = pd.DataFrame([{
        "Order_ID": "ORD-001", "Order_Date": "2025-05-10", "Product_ID": "P101",
        "Product_Name": "Chip", "Category": "Electronics", "Region": "North America",
        "Quantity": 10, "Unit_Price": 100.0, "Customer_ID": "C1", "Warehouse_ID": "WH1",
        "Supplier_ID": "S1"
    }])
    report = DataValidator.validate_orders(df_valid)
    assert report.is_valid is True
    assert len(report.missing_columns) == 0

    df_invalid = pd.DataFrame([{"Order_ID": "ORD-001"}])
    report_inv = DataValidator.validate_orders(df_invalid)
    assert report_inv.is_valid is False
    assert len(report_inv.missing_columns) > 0


def test_data_preprocessing_orders_derive():
    df = pd.DataFrame([{
        "Order_ID": "ORD-001", "Order_Date": "2025-05-10", "Product_ID": "P101",
        "Product_Name": "Chip", "Category": "Electronics", "Region": "North America",
        "Quantity": 5, "Unit_Price": 50.0, "Customer_ID": "C1", "Warehouse_ID": "WH1",
        "Supplier_ID": "S1"
    }])
    clean = DataPreprocessor.preprocess_orders(df)
    assert clean.iloc[0]["Total_Price"] == 250.0
    assert clean.iloc[0]["YearMonth"] == "2025-05"

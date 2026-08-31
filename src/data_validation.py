"""
Data Validation Pipeline for Supply Chain Analytics.
Validates schemas, data types, value ranges, missing values, duplicates, and dates.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Any
from config.settings import REQUIRED_COLUMNS


class DataQualityReport:
    """Encapsulates data validation results and quality statistics."""
    def __init__(self, dataset_name: str):
        self.dataset_name = dataset_name
        self.is_valid: bool = True
        self.total_rows: int = 0
        self.missing_columns: List[str] = []
        self.missing_value_counts: Dict[str, int] = {}
        self.duplicate_count: int = 0
        self.invalid_range_counts: Dict[str, int] = {}
        self.errors: List[str] = []
        self.warnings: List[str] = []

    def to_dict(self) -> Dict[str, Any]:
        return {
            "dataset": self.dataset_name,
            "is_valid": self.is_valid,
            "total_rows": self.total_rows,
            "missing_columns": self.missing_columns,
            "missing_value_counts": self.missing_value_counts,
            "duplicate_count": self.duplicate_count,
            "invalid_range_counts": self.invalid_range_counts,
            "errors": self.errors,
            "warnings": self.warnings
        }


class DataValidator:
    """Performs rigorous data validation across orders, inventory, suppliers, and shipments."""

    @staticmethod
    def validate_orders(df: pd.DataFrame) -> DataQualityReport:
        report = DataQualityReport("orders")
        if df.empty:
            report.is_valid = False
            report.errors.append("Orders dataset is empty.")
            return report

        report.total_rows = len(df)
        req_cols = REQUIRED_COLUMNS["orders"]
        
        # 1. Required columns check
        missing_cols = [c for c in req_cols if c not in df.columns]
        if missing_cols:
            report.is_valid = False
            report.missing_columns = missing_cols
            report.errors.append(f"Missing required columns: {missing_cols}")
            return report

        # 2. Missing values check
        missing_counts = df[req_cols].isnull().sum().to_dict()
        report.missing_value_counts = {k: v for k, v in missing_counts.items() if v > 0}
        if sum(report.missing_value_counts.values()) > 0:
            report.warnings.append(f"Found missing values: {report.missing_value_counts}")

        # 3. Duplicate check
        report.duplicate_count = int(df.duplicated(subset=["Order_ID"]).sum())
        if report.duplicate_count > 0:
            report.warnings.append(f"Found {report.duplicate_count} duplicate Order_IDs.")

        # 4. Range and Impossible Value Check
        invalid_qty = (df["Quantity"] <= 0).sum()
        invalid_price = (df["Unit_Price"] < 0).sum()
        
        report.invalid_range_counts["Quantity <= 0"] = int(invalid_qty)
        report.invalid_range_counts["Unit_Price < 0"] = int(invalid_price)
        
        if invalid_qty > 0 or invalid_price > 0:
            report.warnings.append(f"Found invalid numeric ranges: {report.invalid_range_counts}")

        # 5. Date Parsing Check
        try:
            parsed_dates = pd.to_datetime(df["Order_Date"], errors="coerce")
            invalid_dates = parsed_dates.isnull().sum()
            if invalid_dates > 0:
                report.warnings.append(f"Found {invalid_dates} unparseable Order_Date entries.")
        except Exception as e:
            report.errors.append(f"Order_Date parsing error: {str(e)}")

        return report

    @staticmethod
    def validate_inventory(df: pd.DataFrame) -> DataQualityReport:
        report = DataQualityReport("inventory")
        if df.empty:
            report.is_valid = False
            report.errors.append("Inventory dataset is empty.")
            return report

        report.total_rows = len(df)
        req_cols = REQUIRED_COLUMNS["inventory"]

        missing_cols = [c for c in req_cols if c not in df.columns]
        if missing_cols:
            report.is_valid = False
            report.missing_columns = missing_cols
            report.errors.append(f"Missing required columns: {missing_cols}")
            return report

        # Value range checks
        invalid_stock = (df["Current_Stock"] < 0).sum()
        invalid_lt = (df["Lead_Time_Days"] < 0).sum()
        invalid_holding = (df["Holding_Cost"] < 0).sum()

        report.invalid_range_counts["Current_Stock < 0"] = int(invalid_stock)
        report.invalid_range_counts["Lead_Time_Days < 0"] = int(invalid_lt)
        report.invalid_range_counts["Holding_Cost < 0"] = int(invalid_holding)

        if invalid_stock > 0 or invalid_lt > 0 or invalid_holding > 0:
            report.warnings.append(f"Found invalid inventory values: {report.invalid_range_counts}")

        return report

    @staticmethod
    def validate_suppliers(df: pd.DataFrame) -> DataQualityReport:
        report = DataQualityReport("suppliers")
        if df.empty:
            report.is_valid = False
            report.errors.append("Suppliers dataset is empty.")
            return report

        report.total_rows = len(df)
        req_cols = REQUIRED_COLUMNS["suppliers"]

        missing_cols = [c for c in req_cols if c not in df.columns]
        if missing_cols:
            report.is_valid = False
            report.missing_columns = missing_cols
            report.errors.append(f"Missing required columns: {missing_cols}")
            return report

        # Value range checks
        invalid_otd = ((df["On_Time_Delivery_Rate"] < 0) | (df["On_Time_Delivery_Rate"] > 1.0)).sum()
        invalid_defect = ((df["Defect_Rate"] < 0) | (df["Defect_Rate"] > 1.0)).sum()
        invalid_moq = (df["Minimum_Order_Quantity"] < 0).sum()

        report.invalid_range_counts["Invalid_OTD_Rate"] = int(invalid_otd)
        report.invalid_range_counts["Invalid_Defect_Rate"] = int(invalid_defect)
        report.invalid_range_counts["Invalid_MOQ"] = int(invalid_moq)

        if invalid_otd > 0 or invalid_defect > 0 or invalid_moq > 0:
            report.warnings.append(f"Found invalid supplier metric ranges: {report.invalid_range_counts}")

        return report

    @staticmethod
    def validate_shipments(df: pd.DataFrame) -> DataQualityReport:
        report = DataQualityReport("shipments")
        if df.empty:
            report.is_valid = False
            report.errors.append("Shipments dataset is empty.")
            return report

        report.total_rows = len(df)
        req_cols = REQUIRED_COLUMNS["shipments"]

        missing_cols = [c for c in req_cols if c not in df.columns]
        if missing_cols:
            report.is_valid = False
            report.missing_columns = missing_cols
            report.errors.append(f"Missing required columns: {missing_cols}")
            return report

        invalid_cost = (df["Shipping_Cost"] < 0).sum()
        report.invalid_range_counts["Shipping_Cost < 0"] = int(invalid_cost)

        if invalid_cost > 0:
            report.warnings.append("Found negative shipping costs.")

        return report

    @classmethod
    def validate_all(cls, datasets: Dict[str, pd.DataFrame]) -> Dict[str, DataQualityReport]:
        """Runs validation on all loaded datasets."""
        reports = {
            "orders": cls.validate_orders(datasets.get("orders", pd.DataFrame())),
            "inventory": cls.validate_inventory(datasets.get("inventory", pd.DataFrame())),
            "suppliers": cls.validate_suppliers(datasets.get("suppliers", pd.DataFrame())),
            "shipments": cls.validate_shipments(datasets.get("shipments", pd.DataFrame()))
        }
        return reports

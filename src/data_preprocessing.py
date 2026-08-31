"""
Data Preprocessing and Feature Engineering Module.
Cleans raw data, handles missing values, parses dates, and constructs analytical features.
"""

import pandas as pd
import numpy as np
from typing import Dict, Optional, Tuple


class DataPreprocessor:
    """Preprocesses raw supply chain datasets and prepares clean data structures."""

    @staticmethod
    def preprocess_orders(orders_df: pd.DataFrame) -> pd.DataFrame:
        """Cleans orders dataset and derives revenue features."""
        if orders_df.empty:
            return orders_df

        df = orders_df.copy()
        
        # 1. Parse dates
        df["Order_Date"] = pd.to_datetime(df["Order_Date"], errors="coerce")
        df = df.dropna(subset=["Order_Date"])

        # 2. Filter out invalid rows (Quantity <= 0 or Unit_Price < 0)
        df = df[(df["Quantity"] > 0) & (df["Unit_Price"] >= 0)]

        # 3. Handle duplicates
        df = df.drop_duplicates(subset=["Order_ID"])

        # 4. Feature engineering
        df["Total_Price"] = df["Quantity"] * df["Unit_Price"]
        df["YearMonth"] = df["Order_Date"].dt.to_period("M").astype(str)
        df["DayOfWeek"] = df["Order_Date"].dt.day_name()

        return df.sort_values("Order_Date").reset_index(drop=True)

    @staticmethod
    def preprocess_inventory(inventory_df: pd.DataFrame) -> pd.DataFrame:
        """Cleans inventory dataset and clips negative values."""
        if inventory_df.empty:
            return inventory_df

        df = inventory_df.copy()
        df["Current_Stock"] = df["Current_Stock"].clip(lower=0)
        df["Reorder_Level"] = df["Reorder_Level"].clip(lower=0)
        df["Safety_Stock"] = df["Safety_Stock"].clip(lower=0)
        df["Lead_Time_Days"] = df["Lead_Time_Days"].clip(lower=1)
        df["Holding_Cost"] = df["Holding_Cost"].clip(lower=0.01)

        # Derived inventory value
        df["Inventory_Value"] = df["Current_Stock"] * (df["Holding_Cost"] / 0.15)
        return df

    @staticmethod
    def preprocess_suppliers(suppliers_df: pd.DataFrame) -> pd.DataFrame:
        """Cleans supplier dataset and bounds rate metrics."""
        if suppliers_df.empty:
            return suppliers_df

        df = suppliers_df.copy()
        df["On_Time_Delivery_Rate"] = df["On_Time_Delivery_Rate"].clip(lower=0.0, upper=1.0)
        df["Defect_Rate"] = df["Defect_Rate"].clip(lower=0.0, upper=1.0)
        df["Lead_Time_Days"] = df["Lead_Time_Days"].clip(lower=1)
        df["Minimum_Order_Quantity"] = df["Minimum_Order_Quantity"].clip(lower=1)
        return df

    @staticmethod
    def preprocess_shipments(shipments_df: pd.DataFrame) -> pd.DataFrame:
        """Cleans shipments data and calculates delivery delay metrics."""
        if shipments_df.empty:
            return shipments_df

        df = shipments_df.copy()
        df["Dispatch_Date"] = pd.to_datetime(df["Dispatch_Date"], errors="coerce")
        df["Expected_Delivery"] = pd.to_datetime(df["Expected_Delivery"], errors="coerce")
        df["Actual_Delivery"] = pd.to_datetime(df["Actual_Delivery"], errors="coerce")

        # Drop invalid date records
        df = df.dropna(subset=["Dispatch_Date", "Expected_Delivery", "Actual_Delivery"])

        # Calculate metrics
        df["Transit_Days"] = (df["Actual_Delivery"] - df["Dispatch_Date"]).dt.days
        df["Expected_Transit_Days"] = (df["Expected_Delivery"] - df["Dispatch_Date"]).dt.days
        df["Delay_Days"] = (df["Actual_Delivery"] - df["Expected_Delivery"]).dt.days.clip(lower=0)
        df["Is_Delayed"] = df["Delay_Days"] > 0

        return df

    @classmethod
    def preprocess_all(cls, datasets: Dict[str, pd.DataFrame]) -> Dict[str, pd.DataFrame]:
        """Preprocesses all supply chain datasets in one pipeline."""
        return {
            "orders": cls.preprocess_orders(datasets.get("orders", pd.DataFrame())),
            "inventory": cls.preprocess_inventory(datasets.get("inventory", pd.DataFrame())),
            "suppliers": cls.preprocess_suppliers(datasets.get("suppliers", pd.DataFrame())),
            "shipments": cls.preprocess_shipments(datasets.get("shipments", pd.DataFrame()))
        }

    @staticmethod
    def build_daily_demand_series(orders_df: pd.DataFrame, product_id: Optional[str] = None) -> pd.Series:
        """
        Aggregates orders into a continuous daily demand time series.
        Missing dates are filled with 0 demand.
        """
        if orders_df.empty:
            return pd.Series(dtype=float)

        df = orders_df.copy()
        if product_id:
            df = df[df["Product_ID"] == product_id]

        if df.empty:
            return pd.Series(dtype=float)

        daily = df.groupby("Order_Date")["Quantity"].sum()
        min_date = daily.index.min()
        max_date = daily.index.max()
        
        full_idx = pd.date_range(start=min_date, end=max_date, freq="D")
        daily_series = daily.reindex(full_idx, fill_value=0)
        daily_series.name = "Demand"
        return daily_series

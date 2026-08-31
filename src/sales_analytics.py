"""
Sales & Exploratory Data Analytics Module.
Computes revenue, order volume, regional breakdown, product performance, and ABC analysis.
"""

import pandas as pd
import numpy as np
from typing import Dict, Any


class SalesAnalytics:
    """Computes comprehensive sales performance indicators and category trends."""

    def __init__(self, orders_df: pd.DataFrame):
        self.orders_df = orders_df

    def get_executive_kpis(self) -> Dict[str, Any]:
        """Calculates executive sales KPIs."""
        if self.orders_df.empty:
            return {
                "total_revenue": 0.0,
                "total_orders": 0,
                "total_units": 0,
                "avg_order_value": 0.0,
                "active_products": 0,
                "active_categories": 0
            }

        total_revenue = float(self.orders_df["Total_Price"].sum()) if "Total_Price" in self.orders_df else float((self.orders_df["Quantity"] * self.orders_df["Unit_Price"]).sum())
        total_orders = int(self.orders_df["Order_ID"].nunique())
        total_units = int(self.orders_df["Quantity"].sum())
        aov = round(total_revenue / total_orders, 2) if total_orders > 0 else 0.0
        active_products = int(self.orders_df["Product_ID"].nunique())
        active_categories = int(self.orders_df["Category"].nunique())

        return {
            "total_revenue": round(total_revenue, 2),
            "total_orders": total_orders,
            "total_units": total_units,
            "avg_order_value": aov,
            "active_products": active_products,
            "active_categories": active_categories
        }

    def get_sales_by_category(self) -> pd.DataFrame:
        """Aggregates revenue and volume by Product Category."""
        if self.orders_df.empty:
            return pd.DataFrame(columns=["Category", "Revenue", "Units_Sold", "Orders_Count"])

        cat_summary = self.orders_df.groupby("Category").agg(
            Revenue=("Total_Price", "sum"),
            Units_Sold=("Quantity", "sum"),
            Orders_Count=("Order_ID", "nunique")
        ).reset_index().sort_values("Revenue", ascending=False)
        return cat_summary

    def get_sales_by_region(self) -> pd.DataFrame:
        """Aggregates revenue and volume by Region."""
        if self.orders_df.empty:
            return pd.DataFrame(columns=["Region", "Revenue", "Units_Sold", "Orders_Count"])

        reg_summary = self.orders_df.groupby("Region").agg(
            Revenue=("Total_Price", "sum"),
            Units_Sold=("Quantity", "sum"),
            Orders_Count=("Order_ID", "nunique")
        ).reset_index().sort_values("Revenue", ascending=False)
        return reg_summary

    def get_top_products(self, top_n: int = 10) -> pd.DataFrame:
        """Calculates revenue and volume for top N products."""
        if self.orders_df.empty:
            return pd.DataFrame()

        prod_summary = self.orders_df.groupby(["Product_ID", "Product_Name", "Category"]).agg(
            Revenue=("Total_Price", "sum"),
            Units_Sold=("Quantity", "sum"),
            Avg_Unit_Price=("Unit_Price", "mean")
        ).reset_index().sort_values("Revenue", ascending=False).head(top_n)
        return prod_summary

    def get_monthly_sales_trend(self) -> pd.DataFrame:
        """Computes monthly time-series sales trend."""
        if self.orders_df.empty:
            return pd.DataFrame(columns=["YearMonth", "Revenue", "Units_Sold"])

        trend = self.orders_df.groupby("YearMonth").agg(
            Revenue=("Total_Price", "sum"),
            Units_Sold=("Quantity", "sum")
        ).reset_index().sort_values("YearMonth")
        return trend

    def get_abc_analysis(self) -> pd.DataFrame:
        """
        Performs Pareto ABC inventory classification:
        - Class A: Top 80% revenue
        - Class B: Next 15% revenue
        - Class C: Remaining 5% revenue
        """
        if self.orders_df.empty:
            return pd.DataFrame()

        df = self.orders_df.groupby(["Product_ID", "Product_Name"]).agg(
            Revenue=("Total_Price", "sum")
        ).reset_index().sort_values("Revenue", ascending=False)

        total_rev = df["Revenue"].sum()
        df["Cum_Revenue"] = df["Revenue"].cumsum()
        df["Cum_Percent"] = df["Cum_Revenue"] / total_rev if total_rev > 0 else 0

        def assign_abc(pct):
            if pct <= 0.80:
                return "A"
            elif pct <= 0.95:
                return "B"
            else:
                return "C"

        df["ABC_Class"] = df["Cum_Percent"].apply(assign_abc)
        return df

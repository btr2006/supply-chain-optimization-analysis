"""
Logistics Performance Analytics Module.
Calculates delivery delays, shipment rates, shipping mode efficiency, and freight costs.
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, Optional


class LogisticsAnalytics:
    """Analyzes shipment speed, delivery delays, carrier performance, and shipping costs."""

    def __init__(self, shipments_df: pd.DataFrame, orders_df: Optional[pd.DataFrame] = None):
        self.shipments_df = shipments_df.copy()
        self.orders_df = orders_df.copy() if orders_df is not None else pd.DataFrame()

    def get_logistics_kpis(self) -> Dict[str, Any]:
        """Calculates executive logistics KPIs."""
        if self.shipments_df.empty:
            return {
                "total_shipments": 0,
                "delayed_shipments": 0,
                "delayed_shipment_rate": 0.0,
                "avg_delivery_days": 0.0,
                "avg_delay_days": 0.0,
                "total_shipping_cost": 0.0
            }

        df = self.shipments_df
        total_shipments = len(df)
        delayed_shipments = int((df["Delay_Days"] > 0).sum()) if "Delay_Days" in df else 0
        delayed_rate = round((delayed_shipments / total_shipments) * 100.0, 1) if total_shipments > 0 else 0.0
        avg_delivery = round(float(df["Transit_Days"].mean()), 1) if "Transit_Days" in df else 0.0
        avg_delay = round(float(df[df["Delay_Days"] > 0]["Delay_Days"].mean()), 1) if delayed_shipments > 0 else 0.0
        total_cost = round(float(df["Shipping_Cost"].sum()), 2) if "Shipping_Cost" in df else 0.0

        return {
            "total_shipments": total_shipments,
            "delayed_shipments": delayed_shipments,
            "delayed_shipment_rate": delayed_rate,
            "avg_delivery_days": avg_delivery,
            "avg_delay_days": avg_delay,
            "total_shipping_cost": total_cost
        }

    def get_performance_by_mode(self) -> pd.DataFrame:
        """Aggregates metrics by Shipping Mode."""
        if self.shipments_df.empty or "Shipping_Mode" not in self.shipments_df:
            return pd.DataFrame()

        df = self.shipments_df
        mode_summary = df.groupby("Shipping_Mode").agg(
            Total_Shipments=("Shipment_ID", "count"),
            Delayed_Shipments=("Is_Delayed", "sum"),
            Avg_Transit_Days=("Transit_Days", "mean"),
            Avg_Delay_Days=("Delay_Days", "mean"),
            Total_Shipping_Cost=("Shipping_Cost", "sum"),
            Avg_Shipping_Cost=("Shipping_Cost", "mean")
        ).reset_index()

        mode_summary["Delay_Rate_Pct"] = (
            mode_summary["Delayed_Shipments"] / mode_summary["Total_Shipments"] * 100.0
        ).round(1)
        mode_summary["Avg_Transit_Days"] = mode_summary["Avg_Transit_Days"].round(1)
        mode_summary["Avg_Delay_Days"] = mode_summary["Avg_Delay_Days"].round(1)
        mode_summary["Total_Shipping_Cost"] = mode_summary["Total_Shipping_Cost"].round(2)

        return mode_summary.sort_values("Total_Shipments", ascending=False)

    def get_performance_by_region(self) -> pd.DataFrame:
        """Aggregates logistics performance by Region (joining with Orders)."""
        if self.shipments_df.empty or self.orders_df.empty:
            return pd.DataFrame()

        merged = pd.merge(
            self.shipments_df, 
            self.orders_df[["Order_ID", "Region"]], 
            on="Order_ID", 
            how="inner"
        )
        if merged.empty:
            return pd.DataFrame()

        reg_summary = merged.groupby("Region").agg(
            Total_Shipments=("Shipment_ID", "count"),
            Delayed_Shipments=("Is_Delayed", "sum"),
            Avg_Transit_Days=("Transit_Days", "mean"),
            Total_Shipping_Cost=("Shipping_Cost", "sum")
        ).reset_index()

        reg_summary["Delay_Rate_Pct"] = (reg_summary["Delayed_Shipments"] / reg_summary["Total_Shipments"] * 100.0).round(1)
        reg_summary["Avg_Transit_Days"] = reg_summary["Avg_Transit_Days"].round(1)
        return reg_summary.sort_values("Total_Shipments", ascending=False)

"""
Inventory Optimization & Reorder Analysis Module.
Implements Safety Stock, Reorder Point (ROP), Days of Inventory (DOI), and Stockout/Overstock risks.
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, Optional
from config.settings import DEFAULT_Z_SCORE, RISK_THRESHOLDS


class InventoryAnalytics:
    """Computes safety stock, reorder levels, days of inventory, and risk profiles."""

    def __init__(self, inventory_df: pd.DataFrame, orders_df: pd.DataFrame):
        self.inventory_df = inventory_df.copy()
        self.orders_df = orders_df.copy()

    def compute_inventory_metrics(self, z_score: float = DEFAULT_Z_SCORE) -> pd.DataFrame:
        """
        Calculates Lead-Time Demand, Safety Stock, ROP, Days of Inventory, and Risk Classifications.
        
        Mathematical Formulas:
        1. Avg Daily Demand (D_avg) = Total Historical Quantity / Days Count
        2. Daily Demand Std Dev (sigma_d) = Std Dev of daily order quantities
        3. Lead-Time Demand (LTD) = D_avg * Lead_Time_Days
        4. Safety Stock (SS) = Z * sigma_d * sqrt(Lead_Time_Days)
        5. Reorder Point (ROP) = LTD + SS
        6. Days of Inventory (DOI) = Current_Stock / D_avg
        """
        if self.inventory_df.empty:
            return pd.DataFrame()

        inv = self.inventory_df.copy()

        # Compute product demand stats from historical orders
        if not self.orders_df.empty:
            self.orders_df["Order_Date"] = pd.to_datetime(self.orders_df["Order_Date"])
            total_days = max(1, (self.orders_df["Order_Date"].max() - self.orders_df["Order_Date"].min()).days + 1)
            
            # Aggregate daily demand per product
            daily_demand = self.orders_df.groupby(["Product_ID", "Order_Date"])["Quantity"].sum().reset_index()
            
            stats = daily_demand.groupby("Product_ID")["Quantity"].agg(
                Avg_Daily_Demand=lambda x: x.sum() / float(total_days),
                Std_Daily_Demand=lambda x: x.std() if len(x) > 1 else 1.0
            ).reset_index()
            
            # Merge stats with inventory
            inv = pd.merge(inv, stats, on="Product_ID", how="left")
            inv["Avg_Daily_Demand"] = inv["Avg_Daily_Demand"].fillna(0.5)
            inv["Std_Daily_Demand"] = inv["Std_Daily_Demand"].fillna(0.5)
        else:
            inv["Avg_Daily_Demand"] = 1.0
            inv["Std_Daily_Demand"] = 0.5

        # Perform inventory math
        inv["Lead_Time_Demand"] = inv["Avg_Daily_Demand"] * inv["Lead_Time_Days"]
        inv["Calculated_Safety_Stock"] = np.ceil(
            z_score * inv["Std_Daily_Demand"] * np.sqrt(inv["Lead_Time_Days"])
        )
        inv["Calculated_ROP"] = np.ceil(inv["Lead_Time_Demand"] + inv["Calculated_Safety_Stock"])
        
        # Days of inventory
        inv["Days_of_Inventory"] = np.where(
            inv["Avg_Daily_Demand"] > 0,
            inv["Current_Stock"] / inv["Avg_Daily_Demand"],
            999.0
        )

        # Risk Classifications
        inv["Stockout_Risk"] = inv.apply(self._classify_stockout_risk, axis=1)
        inv["Overstock_Risk"] = inv.apply(self._classify_overstock_risk, axis=1)
        inv["Replenishment_Needed"] = inv["Current_Stock"] <= inv["Calculated_ROP"]
        inv["Recommended_Order_Qty"] = np.where(
            inv["Replenishment_Needed"],
            (inv["Calculated_ROP"] + inv["Calculated_Safety_Stock"]) - inv["Current_Stock"],
            0
        ).clip(min=0)

        return inv

    @staticmethod
    def _classify_stockout_risk(row: pd.Series) -> str:
        """Categorizes stockout risk into HIGH, MEDIUM, LOW."""
        doi = row.get("Days_of_Inventory", 999.0)
        stock = row.get("Current_Stock", 0)
        ss = row.get("Calculated_Safety_Stock", 0)
        rop = row.get("Calculated_ROP", 0)

        if doi < RISK_THRESHOLDS["days_of_inventory_critical"] or stock < ss:
            return "HIGH"
        elif doi < RISK_THRESHOLDS["days_of_inventory_warning"] or stock <= rop:
            return "MEDIUM"
        else:
            return "LOW"

    @staticmethod
    def _classify_overstock_risk(row: pd.Series) -> str:
        """Categorizes overstock risk into HIGH, MEDIUM, LOW."""
        doi = row.get("Days_of_Inventory", 0.0)
        if doi > RISK_THRESHOLDS["days_of_inventory_overstock"]:
            return "HIGH"
        elif doi > 45.0:
            return "MEDIUM"
        else:
            return "LOW"

    def get_inventory_kpis(self, inv_metrics_df: pd.DataFrame) -> Dict[str, Any]:
        """Summary metrics for executive dashboard."""
        if inv_metrics_df.empty:
            return {}

        total_val = float(inv_metrics_df["Inventory_Value"].sum()) if "Inventory_Value" in inv_metrics_df else 0.0
        total_items = int(len(inv_metrics_df))
        high_stockout = int((inv_metrics_df["Stockout_Risk"] == "HIGH").sum())
        high_overstock = int((inv_metrics_df["Overstock_Risk"] == "HIGH").sum())
        items_to_reorder = int(inv_metrics_df["Replenishment_Needed"].sum())

        return {
            "total_inventory_value": round(total_val, 2),
            "total_skus": total_items,
            "high_stockout_risk_count": high_stockout,
            "high_overstock_risk_count": high_overstock,
            "items_needing_reorder": items_to_reorder
        }

"""
Supplier Performance Analysis & Scoring Module.
Computes measurable KPIs and explainable composite supplier scores (0-100).
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, Optional
from config.settings import SUPPLIER_SCORE_WEIGHTS, RISK_THRESHOLDS


class SupplierAnalytics:
    """Evaluates supplier reliability, defect rates, lead times, and composite score."""

    def __init__(self, suppliers_df: pd.DataFrame, shipments_df: Optional[pd.DataFrame] = None):
        self.suppliers_df = suppliers_df.copy()
        self.shipments_df = shipments_df.copy() if shipments_df is not None else pd.DataFrame()

    def compute_supplier_scores(self) -> pd.DataFrame:
        """
        Computes weighted Composite Supplier Score (0–100).
        
        Scoring Logic:
        1. OTD Score (0-100) = On_Time_Delivery_Rate * 100
        2. Defect Score (0-100) = (1 - Defect_Rate) * 100
        3. Lead Time Score (0-100) = max(0, 100 - ((Lead_Time_Days - 5) * 4))
        4. Cost Score (0-100) = Normalized relative cost competitiveness
        
        Composite Score = (0.40 * OTD) + (0.25 * Defect) + (0.20 * LT_Score) + (0.15 * Cost_Score)
        """
        if self.suppliers_df.empty:
            return pd.DataFrame()

        df = self.suppliers_df.copy()

        # Integrate empirical shipment OTD if available
        if not self.shipments_df.empty and "Supplier_ID" in self.shipments_df and "Is_Delayed" in self.shipments_df:
            ship_stats = self.shipments_df.groupby("Supplier_ID").agg(
                Empirical_Shipments=("Shipment_ID", "count"),
                Empirical_Delayed=("Is_Delayed", "sum")
            ).reset_index()
            ship_stats["Empirical_OTD"] = 1.0 - (ship_stats["Empirical_Delayed"] / ship_stats["Empirical_Shipments"].clip(lower=1))
            
            df = pd.merge(df, ship_stats, on="Supplier_ID", how="left")
            # Blended OTD
            df["Effective_OTD"] = np.where(df["Empirical_OTD"].notnull(), df["Empirical_OTD"], df["On_Time_Delivery_Rate"])
        else:
            df["Effective_OTD"] = df["On_Time_Delivery_Rate"]

        # Sub-score components
        df["On_Time_Delivery_Pct"] = (df["Effective_OTD"] * 100.0).round(1)
        df["Defect_Rate_Pct"] = (df["Defect_Rate"] * 100.0).round(2)
        df["OTD_Subscore"] = df["Effective_OTD"] * 100.0
        df["Defect_Subscore"] = (1.0 - df["Defect_Rate"]) * 100.0
        df["LeadTime_Subscore"] = (100.0 - (df["Lead_Time_Days"].clip(lower=1) - 5) * 3.5).clip(lower=10, upper=100)

        # Cost competitiveness subscore (relative to avg supplier cost)
        avg_cost = df["Supplier_Cost"].mean() if df["Supplier_Cost"].mean() > 0 else 1.0
        df["Cost_Subscore"] = (100.0 - ((df["Supplier_Cost"] / avg_cost) - 1.0) * 30.0).clip(lower=20, upper=100)

        # Weighted Composite Score
        w = SUPPLIER_SCORE_WEIGHTS
        df["Composite_Score"] = (
            w["on_time_delivery"] * df["OTD_Subscore"] +
            w["defect_rate"] * df["Defect_Subscore"] +
            w["lead_time"] * df["LeadTime_Subscore"] +
            w["cost_competitiveness"] * df["Cost_Subscore"]
        ).round(1)

        # Risk Rating
        def rate_supplier(score):
            if score >= 85.0:
                return "EXCELLENT"
            elif score >= 70.0:
                return "SATISFACTORY"
            elif score >= 55.0:
                return "NEEDS IMPROVEMENT"
            else:
                return "HIGH RISK"

        df["Supplier_Rating"] = df["Composite_Score"].apply(rate_supplier)
        return df.sort_values("Composite_Score", ascending=False)

    def get_supplier_kpis(self, scored_df: pd.DataFrame) -> Dict[str, Any]:
        """Calculates executive supplier KPIs."""
        if scored_df.empty:
            return {}

        avg_score = float(scored_df["Composite_Score"].mean())
        avg_otd = float(scored_df["Effective_OTD"].mean() * 100)
        avg_defect = float(scored_df["Defect_Rate"].mean() * 100)
        high_risk_suppliers = int((scored_df["Supplier_Rating"] == "HIGH RISK").sum())

        return {
            "avg_supplier_score": round(avg_score, 1),
            "avg_on_time_delivery_pct": round(avg_otd, 1),
            "avg_defect_rate_pct": round(avg_defect, 2),
            "high_risk_supplier_count": high_risk_suppliers
        }

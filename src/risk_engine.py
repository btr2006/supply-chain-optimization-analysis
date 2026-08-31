"""
Supply Chain Risk Engine.
Classifies Stockout, Supplier, Delivery, and Volatility risks into LOW / MEDIUM / HIGH.
Provides explicit root-cause contributing factors for all HIGH-risk results.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Any
from config.settings import RISK_THRESHOLDS


class RiskEngine:
    """Evaluates multi-dimensional risk exposure across products, suppliers, and shipments."""

    def __init__(self, inv_metrics_df: pd.DataFrame, supplier_scored_df: pd.DataFrame, shipments_df: pd.DataFrame):
        self.inv_metrics = inv_metrics_df.copy()
        self.suppliers = supplier_scored_df.copy()
        self.shipments = shipments_df.copy()

    def evaluate_product_risks(self) -> pd.DataFrame:
        """
        Evaluates stockout risk and demand volatility risk per product.
        """
        if self.inv_metrics.empty:
            return pd.DataFrame()

        df = self.inv_metrics.copy()
        results = []

        for row in df.itertuples():
            product_id = getattr(row, "Product_ID", "UNKNOWN")
            wh_id = getattr(row, "Warehouse_ID", "UNKNOWN")
            stock = getattr(row, "Current_Stock", 0)
            doi = getattr(row, "Days_of_Inventory", 999.0)
            ss = getattr(row, "Calculated_Safety_Stock", 0)
            rop = getattr(row, "Calculated_ROP", 0)
            std_d = getattr(row, "Std_Daily_Demand", 0.0)
            avg_d = getattr(row, "Avg_Daily_Demand", 1.0)

            # Stockout Risk & Factor Analysis
            stockout_risk = "LOW"
            factors = []

            if doi < RISK_THRESHOLDS["days_of_inventory_critical"]:
                stockout_risk = "HIGH"
                factors.append(f"Days of Inventory ({doi:.1f} days) is below critical threshold ({RISK_THRESHOLDS['days_of_inventory_critical']} days).")
            elif stock < ss:
                stockout_risk = "HIGH"
                factors.append(f"Current Stock ({stock} units) has depleted below Safety Stock ({ss} units).")

            if stockout_risk != "HIGH" and (doi < RISK_THRESHOLDS["days_of_inventory_warning"] or stock <= rop):
                stockout_risk = "MEDIUM"

            # Demand Volatility Risk
            cv = std_d / avg_d if avg_d > 0 else 0.0
            volatility_risk = "HIGH" if cv > RISK_THRESHOLDS["demand_cv_high"] else ("MEDIUM" if cv > 0.3 else "LOW")
            if volatility_risk == "HIGH":
                factors.append(f"High Demand Volatility (Coefficient of Variation: {cv:.2f}).")

            results.append({
                "Product_ID": product_id,
                "Warehouse_ID": wh_id,
                "Current_Stock": stock,
                "Days_of_Inventory": round(doi, 1),
                "Stockout_Risk": stockout_risk,
                "Volatility_Risk": volatility_risk,
                "Contributing_Factors": "; ".join(factors) if factors else "Normal inventory levels maintained."
            })

        return pd.DataFrame(results)

    def evaluate_supplier_risks(self) -> pd.DataFrame:
        """
        Evaluates supplier operational risk based on OTD, defect rate, and lead time.
        """
        if self.suppliers.empty:
            return pd.DataFrame()

        df = self.suppliers.copy()
        results = []

        for row in df.itertuples():
            sup_id = getattr(row, "Supplier_ID", "UNKNOWN")
            sup_name = getattr(row, "Supplier_Name", "UNKNOWN")
            otd = getattr(row, "Effective_OTD", 1.0)
            defect = getattr(row, "Defect_Rate", 0.0)
            score = getattr(row, "Composite_Score", 100.0)

            supplier_risk = "LOW"
            factors = []

            if otd < RISK_THRESHOLDS["supplier_otd_low"]:
                supplier_risk = "HIGH"
                factors.append(f"Low On-Time Delivery Rate ({otd * 100:.1f}% < {RISK_THRESHOLDS['supplier_otd_low'] * 100:.0f}% threshold).")

            if defect > RISK_THRESHOLDS["supplier_defect_high"]:
                supplier_risk = "HIGH"
                factors.append(f"Elevated Defect Rate ({defect * 100:.1f}% > {RISK_THRESHOLDS['supplier_defect_high'] * 100:.0f}% threshold).")

            if supplier_risk != "HIGH" and score < 70.0:
                supplier_risk = "MEDIUM"

            results.append({
                "Supplier_ID": sup_id,
                "Supplier_Name": sup_name,
                "Composite_Score": score,
                "On_Time_Delivery_Pct": round(otd * 100, 1),
                "Defect_Rate_Pct": round(defect * 100, 2),
                "Supplier_Risk": supplier_risk,
                "Contributing_Factors": "; ".join(factors) if factors else "Supplier operates within acceptable performance targets."
            })

        return pd.DataFrame(results)

    def evaluate_delivery_risks(self) -> pd.DataFrame:
        """
        Evaluates shipping carrier / mode delivery delay risks.
        """
        if self.shipments.empty or "Shipping_Mode" not in self.shipments:
            return pd.DataFrame()

        mode_stats = self.shipments.groupby("Shipping_Mode").agg(
            Total=("Shipment_ID", "count"),
            Delayed=("Is_Delayed", "sum"),
            Avg_Delay=("Delay_Days", "mean")
        ).reset_index()

        results = []
        for row in mode_stats.itertuples():
            mode = row.Shipping_Mode
            delay_pct = (row.Delayed / row.Total) * 100.0 if row.Total > 0 else 0.0
            avg_delay = row.Avg_Delay

            delivery_risk = "LOW"
            factors = []

            if delay_pct > 25.0 or avg_delay > RISK_THRESHOLDS["delivery_delay_days_warning"]:
                delivery_risk = "HIGH"
                factors.append(f"High shipment delay rate ({delay_pct:.1f}% delayed) with avg delay of {avg_delay:.1f} days.")
            elif delay_pct > 10.0:
                delivery_risk = "MEDIUM"

            results.append({
                "Shipping_Mode": mode,
                "Total_Shipments": row.Total,
                "Delayed_Shipment_Pct": round(delay_pct, 1),
                "Avg_Delay_Days": round(avg_delay, 1),
                "Delivery_Risk": delivery_risk,
                "Contributing_Factors": "; ".join(factors) if factors else "Logistics lane meets delivery SLAs."
            })

        return pd.DataFrame(results)

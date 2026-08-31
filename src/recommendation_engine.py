"""
Explainable Recommendation Engine.
Generates grounded, data-backed business action items with explicit reasons.
"""

import pandas as pd
from typing import List, Dict, Any


class RecommendationEngine:
    """Translates model metrics, risk ratings, and optimization solver results into plain-language business recommendations."""

    def __init__(
        self, 
        product_risk_df: pd.DataFrame, 
        supplier_risk_df: pd.DataFrame, 
        logistics_risk_df: pd.DataFrame,
        optimization_df: pd.DataFrame
    ):
        self.product_risks = product_risk_df.copy()
        self.supplier_risks = supplier_risk_df.copy()
        self.logistics_risks = logistics_risk_df.copy()
        self.opt_df = optimization_df.copy()

    def generate_all_recommendations(self) -> Dict[str, List[Dict[str, str]]]:
        """
        Generates grounded recommendations grouped by domain: Inventory, Suppliers, Logistics, Procurement.
        Returns dictionary of recommendation cards.
        """
        recs = {
            "inventory_actions": [],
            "supplier_alerts": [],
            "logistics_alerts": [],
            "procurement_decisions": []
        }

        # 1. Inventory Recommendations
        if not self.product_risks.empty:
            for row in self.product_risks.itertuples():
                if row.Stockout_Risk == "HIGH":
                    recs["inventory_actions"].append({
                        "category": "CRITICAL INVENTORY REPLENISHMENT",
                        "severity": "HIGH",
                        "title": f"Urgent Replenishment Required for Product {row.Product_ID} ({row.Warehouse_ID})",
                        "reason": f"Product {row.Product_ID} has HIGH stockout risk. {row.Contributing_Factors}",
                        "action": f"Initiate immediate purchase order for product {row.Product_ID} to prevent imminent stockout."
                    })
                elif row.Stockout_Risk == "MEDIUM":
                    recs["inventory_actions"].append({
                        "category": "INVENTORY WARNING",
                        "severity": "MEDIUM",
                        "title": f"Monitor Stock Levels for Product {row.Product_ID}",
                        "reason": f"Inventory days ({row.Days_of_Inventory} days) is nearing the reorder threshold.",
                        "action": "Schedule replenishment order within the next week."
                    })

        # 2. Supplier Recommendations
        if not self.supplier_risks.empty:
            for row in self.supplier_risks.itertuples():
                if row.Supplier_Risk == "HIGH":
                    recs["supplier_alerts"].append({
                        "category": "SUPPLIER RELIABILITY RISK",
                        "severity": "HIGH",
                        "title": f"Perform Audit or Diversify Supplier {row.Supplier_Name} ({row.Supplier_ID})",
                        "reason": f"Supplier score is low ({row.Composite_Score}/100). {row.Contributing_Factors}",
                        "action": f"Renegotiate SLA contracts, issue formal quality notice, or split procurement orders with secondary suppliers."
                    })

        # 3. Logistics Recommendations
        if not self.logistics_risks.empty:
            for row in self.logistics_risks.itertuples():
                if row.Delivery_Risk == "HIGH":
                    recs["logistics_alerts"].append({
                        "category": "FREIGHT LANEDELAY ALERT",
                        "severity": "HIGH",
                        "title": f"Review Shipping Mode: {row.Shipping_Mode}",
                        "reason": f"{row.Shipping_Mode} exhibits high shipment delay rate ({row.Delayed_Shipment_Pct}% delayed). {row.Contributing_Factors}",
                        "action": "Reallocate time-critical orders to faster freight lanes (e.g. Express Truck or Air Express)."
                    })

        # 4. Procurement Optimization Recommendations
        if not self.opt_df.empty:
            for row in self.opt_df.itertuples():
                if row.Optimal_Order_Qty > 0:
                    recs["procurement_decisions"].append({
                        "category": "OPTIMIZED PURCHASE ORDER",
                        "severity": "ACTION REQUIRED",
                        "title": f"Order {row.Optimal_Order_Qty} units of {row.Product_ID} from {row.Supplier_Name}",
                        "reason": f"Mathematically optimized order quantity satisfies Reorder Point ({row.Reorder_Point} units) and Supplier MOQ ({row.Supplier_MOQ} units) under total budget constraints.",
                        "action": f"Issue PO for ₹{row.Total_Procurement_Cost:,.2f} to {row.Supplier_Name}."
                    })

        return recs

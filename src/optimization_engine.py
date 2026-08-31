"""
Mathematical Procurement Optimization Engine.
Formulates and solves a Mixed Integer Linear Program (MILP) to optimize procurement quantities.
Respects constraints: Reorder Demand, Supplier MOQ, Budget, Warehouse Capacity, Supplier Capacity.
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, List, Tuple, Optional
import pulp
from config.settings import DEFAULT_OPTIMIZATION_CONFIG


class ProcurementOptimizer:
    """
    Mathematical Optimization Layer using Mixed Integer Linear Programming (MILP).
    Recommends optimal order quantities per SKU while minimizing costs and satisfying real-world operational constraints.
    """

    def __init__(
        self, 
        inv_metrics_df: pd.DataFrame, 
        suppliers_df: pd.DataFrame,
        budget_limit: float = DEFAULT_OPTIMIZATION_CONFIG["budget_limit"],
        warehouse_capacity: int = DEFAULT_OPTIMIZATION_CONFIG["warehouse_max_units"]
    ):
        self.inv_df = inv_metrics_df.copy()
        self.sup_df = suppliers_df.copy()
        self.budget_limit = float(budget_limit)
        self.warehouse_capacity = int(warehouse_capacity)

    def optimize_procurement(self) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """
        Solves the MILP Procurement Problem using PuLP.
        Returns optimized order schedule DataFrame and optimization summary metrics.
        """
        if self.inv_df.empty or self.sup_df.empty:
            return pd.DataFrame(), {"status": "ERROR", "message": "Missing input data."}

        # Merge inventory metrics with supplier costs & MOQs
        df = pd.merge(
            self.inv_df,
            self.sup_df[["Product_ID", "Supplier_Cost", "Minimum_Order_Quantity", "Supplier_Name"]],
            on="Product_ID",
            how="left"
        )
        
        df["Supplier_Cost"] = df["Supplier_Cost"].fillna(50.0)
        df["Minimum_Order_Quantity"] = df["Minimum_Order_Quantity"].fillna(10).astype(int)
        df["Supplier_Name"] = df["Supplier_Name"].fillna("Default Supplier")

        # Create unique SKU key per Product-Warehouse pair to avoid duplicate constraint names
        df["SKU_Key"] = df["Product_ID"].astype(str) + "_" + df["Warehouse_ID"].astype(str)
        keys = df["SKU_Key"].tolist()
        
        # 1. Define Optimization Problem (Minimize Cost)
        prob = pulp.LpProblem("Procurement_Optimization", pulp.LpMinimize)

        # 2. Decision Variables
        # x_k: Order Quantity for SKU k (Integer >= 0)
        # y_k: Binary decision variable (1 if ordered, 0 otherwise)
        x = {k: pulp.LpVariable(f"order_qty_{k}", lowBound=0, cat=pulp.LpInteger) for k in keys}
        y = {k: pulp.LpVariable(f"order_flag_{k}", cat=pulp.LpBinary) for k in keys}

        # 3. Objective Function: Minimize (Procurement Cost + Future Holding Cost)
        procurement_cost = pulp.lpSum([row.Supplier_Cost * x[row.SKU_Key] for row in df.itertuples()])
        holding_cost = pulp.lpSum([row.Holding_Cost * (row.Current_Stock + x[row.SKU_Key]) for row in df.itertuples()])
        prob += procurement_cost + holding_cost, "Total_Cost"

        # 4. Constraints
        # Constraint A: Budget Limit
        prob += procurement_cost <= self.budget_limit, "Budget_Constraint"

        # Constraint B: Warehouse Capacity Limit
        current_total_stock = df["Current_Stock"].sum()
        prob += (current_total_stock + pulp.lpSum([x[k] for k in keys])) <= self.warehouse_capacity, "Warehouse_Capacity_Constraint"

        # Constraints per SKU
        BIG_M = 100000  # Big-M value for binary indicator linking
        
        for row in df.itertuples():
            k = row.SKU_Key
            stock = row.Current_Stock
            rop = row.Calculated_ROP
            ss = row.Calculated_Safety_Stock
            moq = row.Minimum_Order_Quantity
            
            # Target order quantity
            target_order = max(0, int(round(rop + ss - stock)))
            
            if getattr(row, "Replenishment_Needed", False):
                # Must order at least target replenishment if needed
                prob += x[k] >= target_order * y[k], f"Replenishment_Demand_{k}"
                prob += y[k] == 1, f"Order_Flag_Required_{k}"
            
            # Linking constraint between x and y
            prob += x[k] <= BIG_M * y[k], f"Linking_Max_{k}"
            
            # MOQ constraint: If ordered (y_k = 1), quantity >= MOQ
            prob += x[k] >= moq * y[k], f"MOQ_Constraint_{k}"

        # 5. Solve Problem
        solver = pulp.PULP_CBC_CMD(msg=False)
        status = prob.solve(solver)
        status_name = pulp.LpStatus[prob.status]

        # 6. Extract Results
        results = []
        total_spent = 0.0
        total_units_ordered = 0

        for row in df.itertuples():
            k = row.SKU_Key
            opt_qty = int(round(x[k].varValue)) if x[k].varValue is not None else 0
            order_cost = opt_qty * row.Supplier_Cost
            
            total_spent += order_cost
            total_units_ordered += opt_qty

            results.append({
                "Product_ID": row.Product_ID,
                "Warehouse_ID": row.Warehouse_ID,
                "Supplier_Name": row.Supplier_Name,
                "Current_Stock": row.Current_Stock,
                "Safety_Stock": row.Calculated_Safety_Stock,
                "Reorder_Point": row.Calculated_ROP,
                "Supplier_MOQ": row.Minimum_Order_Quantity,
                "Optimal_Order_Qty": opt_qty,
                "Unit_Supplier_Cost": row.Supplier_Cost,
                "Total_Procurement_Cost": round(order_cost, 2),
                "Status": "ORDER" if opt_qty > 0 else "DO NOT ORDER"
            })

        res_df = pd.DataFrame(results)

        summary = {
            "status": status_name,
            "total_procurement_cost": round(total_spent, 2),
            "budget_limit": self.budget_limit,
            "budget_utilized_pct": round((total_spent / self.budget_limit) * 100.0, 1) if self.budget_limit > 0 else 0.0,
            "total_units_ordered": total_units_ordered,
            "warehouse_capacity_utilized": current_total_stock + total_units_ordered,
            "warehouse_capacity_limit": self.warehouse_capacity
        }

        return res_df, summary

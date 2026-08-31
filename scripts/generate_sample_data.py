"""
Synthetic Sample Data Generator for Indian Supply Chain Optimization & Forecasting System.
Generates realistic Orders, Inventory, Suppliers, and Shipments datasets with Indian enterprise entities.
"""

import sys
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from pathlib import Path

# Ensure root directory is in sys.path
sys.path.append(str(Path(__file__).resolve().parent.parent))
from config.settings import SAMPLE_DATA_DIR


def generate_supply_chain_data(num_orders: int = 1500, random_seed: int = 42):
    """
    Generate clean, realistic synthetic dataset with Indian companies, INR pricing, and domestic logistics lanes.
    """
    np.random.seed(random_seed)
    SAMPLE_DATA_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Product Catalog Definition (Prices in INR ₹)
    products = [
        {"Product_ID": "P101", "Product_Name": "Semiconductor Microchip A1", "Category": "Electronics", "Unit_Price": 8500.0, "Supplier_ID": "SUP-01"},
        {"Product_ID": "P102", "Product_Name": "Heavy Duty Steel Bearing", "Category": "Industrial", "Unit_Price": 3200.0, "Supplier_ID": "SUP-02"},
        {"Product_ID": "P103", "Product_Name": "EV Lithium-Ion Battery Cell Pack", "Category": "Electronics", "Unit_Price": 6800.0, "Supplier_ID": "SUP-01"},
        {"Product_ID": "P104", "Product_Name": "Polymer Resin Granules (50kg)", "Category": "Raw Materials", "Unit_Price": 1800.0, "Supplier_ID": "SUP-03"},
        {"Product_ID": "P105", "Product_Name": "Hydraulic Pressure Control Valve", "Category": "Industrial", "Unit_Price": 15500.0, "Supplier_ID": "SUP-02"},
        {"Product_ID": "P106", "Product_Name": "Corrugated Packaging Box (Pack of 50)", "Category": "Packaging", "Unit_Price": 450.0, "Supplier_ID": "SUP-04"},
        {"Product_ID": "P107", "Product_Name": "Automotive Wiring Harness Assembly", "Category": "Automotive", "Unit_Price": 12000.0, "Supplier_ID": "SUP-05"},
        {"Product_ID": "P108", "Product_Name": "Industrial Lubricant Oil 200L Drum", "Category": "Raw Materials", "Unit_Price": 7500.0, "Supplier_ID": "SUP-03"},
        {"Product_ID": "P109", "Product_Name": "Precision CNC Milling Cutter Tool", "Category": "Industrial", "Unit_Price": 4800.0, "Supplier_ID": "SUP-02"},
        {"Product_ID": "P110", "Product_Name": "Thermal Conductive Paste 100g", "Category": "Electronics", "Unit_Price": 1200.0, "Supplier_ID": "SUP-01"}
    ]
    prod_df = pd.DataFrame(products)

    # 2. Suppliers Dataset (Prominent Indian Enterprises)
    suppliers = [
        {"Supplier_ID": "SUP-01", "Supplier_Name": "Tata Electronics Pvt Ltd", "Product_ID": "P101", "Supplier_Cost": 6800.0, "Lead_Time_Days": 14, "On_Time_Delivery_Rate": 0.94, "Defect_Rate": 0.015, "Minimum_Order_Quantity": 100},
        {"Supplier_ID": "SUP-02", "Supplier_Name": "Bharat Forge Engineering Ltd", "Product_ID": "P102", "Supplier_Cost": 2400.0, "Lead_Time_Days": 10, "On_Time_Delivery_Rate": 0.88, "Defect_Rate": 0.035, "Minimum_Order_Quantity": 250},
        {"Supplier_ID": "SUP-03", "Supplier_Name": "Reliance Petrochem Industries", "Product_ID": "P104", "Supplier_Cost": 1350.0, "Lead_Time_Days": 7, "On_Time_Delivery_Rate": 0.96, "Defect_Rate": 0.010, "Minimum_Order_Quantity": 500},
        {"Supplier_ID": "SUP-04", "Supplier_Name": "TCPL Packaging Solutions Ltd", "Product_ID": "P106", "Supplier_Cost": 320.0, "Lead_Time_Days": 5, "On_Time_Delivery_Rate": 0.79, "Defect_Rate": 0.048, "Minimum_Order_Quantity": 1000},
        {"Supplier_ID": "SUP-05", "Supplier_Name": "Samvardhana Motherson Systems", "Product_ID": "P107", "Supplier_Cost": 9200.0, "Lead_Time_Days": 21, "On_Time_Delivery_Rate": 0.82, "Defect_Rate": 0.062, "Minimum_Order_Quantity": 50}
    ]
    sup_df = pd.DataFrame(suppliers)

    # 3. Orders Dataset Generation
    start_date = datetime(2025, 1, 1)
    warehouses = ["WH-BOM", "WH-DEL", "WH-BLR", "WH-MAA"]
    regions = ["North India", "South India", "West India", "East India", "Central India"]

    orders_list = []
    for i in range(1, num_orders + 1):
        order_id = f"ORD-IND-{10000 + i}"
        days_offset = int(np.random.triangular(0, 365, 365))
        order_date = start_date + timedelta(days=days_offset)
        
        prod = prod_df.sample(1).iloc[0]
        month = order_date.month
        # Indian festive season boost (Oct-Nov Diwali/Navratri)
        seasonality = 1.5 if month in [10, 11] else 1.0
        
        base_qty = np.random.poisson(lam=12)
        quantity = int(max(1, round(base_qty * seasonality)))
        
        region = np.random.choice(regions, p=[0.3, 0.3, 0.25, 0.1, 0.05])
        wh = np.random.choice(warehouses, p=[0.35, 0.30, 0.20, 0.15])
        cust_id = f"CUST-IND-{np.random.randint(1000, 1080)}"
        
        orders_list.append({
            "Order_ID": order_id,
            "Order_Date": order_date.strftime("%Y-%m-%d"),
            "Product_ID": prod["Product_ID"],
            "Product_Name": prod["Product_Name"],
            "Category": prod["Category"],
            "Region": region,
            "Quantity": quantity,
            "Unit_Price": prod["Unit_Price"],
            "Customer_ID": cust_id,
            "Warehouse_ID": wh,
            "Supplier_ID": prod["Supplier_ID"]
        })

    orders_df = pd.DataFrame(orders_list).sort_values("Order_Date").reset_index(drop=True)

    # 4. Inventory Dataset Generation
    inventory_list = []
    for p in prod_df.itertuples():
        for wh in warehouses:
            lead_time = sup_df[sup_df["Supplier_ID"] == p.Supplier_ID]["Lead_Time_Days"].values
            lt = lead_time[0] if len(lead_time) > 0 else 10
            
            prod_orders = orders_df[orders_df["Product_ID"] == p.Product_ID]
            avg_daily_demand = prod_orders["Quantity"].sum() / 365.0
            std_daily_demand = max(1.0, prod_orders["Quantity"].std() / 10.0)
            
            safety_stock = int(round(1.65 * std_daily_demand * np.sqrt(lt)))
            reorder_level = int(round((avg_daily_demand * lt) + safety_stock))
            
            stock_ratio = np.random.choice([0.4, 0.8, 1.2, 2.5], p=[0.2, 0.4, 0.3, 0.1])
            current_stock = int(max(0, round(reorder_level * stock_ratio)))
            holding_cost = round(p.Unit_Price * 0.15, 2)
            stockout_days = int(np.random.poisson(lam=2)) if stock_ratio < 0.6 else 0
            
            inventory_list.append({
                "Product_ID": p.Product_ID,
                "Warehouse_ID": wh,
                "Current_Stock": current_stock,
                "Reorder_Level": reorder_level,
                "Safety_Stock": safety_stock,
                "Lead_Time_Days": lt,
                "Holding_Cost": holding_cost,
                "Stockout_Days": stockout_days
            })
    inv_df = pd.DataFrame(inventory_list)

    # 5. Shipments Dataset Generation (Indian Shipping Modes)
    shipping_modes = ["Surface Express Truck", "Indian Railways Freight", "Air Cargo Express", "Coastal Shipping"]
    shipments_list = []
    
    for i, ord_row in enumerate(orders_df.iloc[:800].itertuples()):
        shipment_id = f"SHIP-IND-{20000 + i}"
        dispatch_date = datetime.strptime(ord_row.Order_Date, "%Y-%m-%d") + timedelta(days=np.random.randint(1, 3))
        
        mode = np.random.choice(shipping_modes, p=[0.5, 0.25, 0.15, 0.10])
        base_transit = {"Air Cargo Express": 2, "Surface Express Truck": 4, "Indian Railways Freight": 7, "Coastal Shipping": 12}[mode]
        
        expected_deliv = dispatch_date + timedelta(days=base_transit)
        delay_days = np.random.choice([0, 0, 0, 0, 1, 2, 3, 5], p=[0.65, 0.15, 0.1, 0.04, 0.03, 0.015, 0.01, 0.005])
        actual_deliv = expected_deliv + timedelta(days=int(delay_days))
        
        shipping_cost = round(ord_row.Quantity * np.random.uniform(150.0, 650.0), 2)
        
        shipments_list.append({
            "Shipment_ID": shipment_id,
            "Order_ID": ord_row.Order_ID,
            "Supplier_ID": ord_row.Supplier_ID,
            "Warehouse_ID": ord_row.Warehouse_ID,
            "Dispatch_Date": dispatch_date.strftime("%Y-%m-%d"),
            "Expected_Delivery": expected_deliv.strftime("%Y-%m-%d"),
            "Actual_Delivery": actual_deliv.strftime("%Y-%m-%d"),
            "Shipping_Cost": shipping_cost,
            "Shipping_Mode": mode
        })
    ship_df = pd.DataFrame(shipments_list)

    # Export CSVs
    orders_df.to_csv(SAMPLE_DATA_DIR / "orders.csv", index=False)
    inv_df.to_csv(SAMPLE_DATA_DIR / "inventory.csv", index=False)
    sup_df.to_csv(SAMPLE_DATA_DIR / "suppliers.csv", index=False)
    ship_df.to_csv(SAMPLE_DATA_DIR / "shipments.csv", index=False)

    print(f"Indian enterprise sample data successfully generated in {SAMPLE_DATA_DIR}")
    print(f"Orders: {len(orders_df)}, Inventory: {len(inv_df)}, Suppliers: {len(sup_df)}, Shipments: {len(ship_df)}")


if __name__ == "__main__":
    generate_supply_chain_data()

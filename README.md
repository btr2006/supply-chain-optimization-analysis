# 📦 Data-Driven Supply Chain Optimization and Demand Forecasting System

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.28%2B-FF4B4B?style=for-the-badge&logo=Streamlit&logoColor=white)](https://streamlit.io/)
[![Plotly](https://img.shields.io/badge/Plotly-5.15%2B-3F4F75?style=for-the-badge&logo=plotly&logoColor=white)](https://plotly.com/)
[![PuLP MILP](https://img.shields.io/badge/PuLP-MILP%20Solver-2e7d32?style=for-the-badge)](https://coin-or.github.io/pulp/)
[![Pytest](https://img.shields.io/badge/Pytest-100%25%20Passing-green?style=for-the-badge&logo=pytest&logoColor=white)](https://docs.pytest.org/)
[![Currency](https://img.shields.io/badge/Currency-INR%20%E2%82%B9-orange?style=for-the-badge)](https://www.rbi.org.in/)

An end-to-end, enterprise-grade Python decision-support platform designed for **supply chain analytics**, **statistical time-series demand forecasting**, **safety stock & reorder point (ROP) optimization**, **weighted supplier reliability scoring**, **domestic logistics lane performance**, **multidimensional risk assessment**, and **mathematical Mixed Integer Linear Programming (MILP) procurement optimization** in **Indian Rupees (₹)**.

---

## 🌟 Key System Capabilities

- 🛡️ **Data Quality Pipeline**: Rigorous CSV validation enforcing schemas, date parsing, missing value isolation, outlier detection, and zero-data-leakage preprocessing.
- 📈 **Sales Analytics & ABC Pareto**: Real-time sales velocity, monthly trends, regional volume distribution, and Pareto 80/20 ABC product revenue classification.
- 🏬 **Inventory Engine**: Automated Safety Stock ($SS = Z_{\alpha} \cdot \sigma_d \cdot \sqrt{LT}$) and Reorder Point ($ROP = LTD + SS$) calculations with dynamic 90%–99% service level tuning.
- 🔮 **Statistical Time-Series Demand Forecasting**: Benchmark suite comparing **Naive**, **7/14-Day Moving Average**, **Holt-Winters Exponential Smoothing**, and **ARIMA (1,1,1)** models on chronological validation splits with 95% confidence bounds.
- 🏭 **Composite Supplier Scoring**: Transparent weighted scoring (0–100) evaluating On-Time Delivery (40%), Defect Rate (25%), Lead Time (20%), and Cost Competitiveness (15%).
- 🚚 **Logistics Delay Analytics**: Tracks shipment transit durations, carrier delay rates, and freight mode cost breakdowns.
- ⚠️ **Explainable Risk Engine**: Multidimensional risk rating (Stockout, Supplier, Delivery Delay, Demand Volatility) with automated root-cause factor breakdowns.
- 🧮 **MILP Procurement Optimizer**: Mathematical constraint optimization powered by `PuLP` that solves for optimal purchase quantities while respecting budget limits, warehouse storage bounds, and supplier Minimum Order Quantities (MOQ).
- 💡 **Explainable Business Action Cards**: Data-grounded, human-readable recommendation cards with explicit underlying rationale.
- 🖥️ **Interactive 6-Page Streamlit Dashboard**: Dark-mode corporate analytics interface with interactive Plotly charts, searchable tables, and CSV dataset export.

---

## 🏗️ System Architecture

```
                                    +-----------------------+
                                    | Raw CSV Datasets      |
                                    | (Orders, Inventory,   |
                                    |  Suppliers, Shipments)|
                                    +-----------+-----------+
                                                |
                                                v
                                  +---------------------------+
                                  | Data Quality & Validation |
                                  | (Schema, Types, Outliers) |
                                  +-------------+-------------+
                                                |
                                                v
                                  +---------------------------+
                                  | Preprocessing & SQLite    |
                                  | Analytical Database Store |
                                  +-------------+-------------+
                                                |
        +-----------------------+---------------+---------------+-----------------------+
        |                       |               |               |                       |
        v                       v               v               v                       v
+---------------+     +------------------+ +----------+ +---------------+     +------------------+
| Sales Engine  |     | Time-Series      | | Inventory| | Supplier Score|     | Logistics Engine |
| (EDA, ABC)    |     | Forecasting      | | Optimization| (OTD, Defects)|     | (Delays, Freight)|
+-------+-------+     +---------+--------+ +----+-----+ +-------+-------+     +--------+---------+
        |                       |               |               |                        |
        +-----------------------+---------------+---------------+------------------------+
                                                |
                                                v
                                  +---------------------------+
                                  | Risk Classification Engine|
                                  | (Stockout, Supplier, Vol) |
                                  +-------------+-------------+
                                                |
                                                v
                                  +---------------------------+
                                  | MILP Procurement Solver   |
                                  | (PuLP Linear Programming) |
                                  +-------------+-------------+
                                                |
                                                v
                                  +---------------------------+
                                  | Explainable Recommendation|
                                  | Action Engine             |
                                  +-------------+-------------+
                                                |
                                                v
                                  +---------------------------+
                                  | Streamlit 6-Page UI       |
                                  | Interactive Dashboard     |
                                  +---------------------------+
```

---

## 🏢 Indian Enterprise Entities & Logistics Network

- **Prominent Indian Suppliers**:
  - **Tata Electronics Pvt Ltd** (Bengaluru, Karnataka) – Microchips & Electronics
  - **Bharat Forge Engineering Ltd** (Pune, Maharashtra) – Industrial Bearings & Valves
  - **Reliance Petrochem Industries** (Hazira, Gujarat) – Polymer Resins & Lubricants
  - **TCPL Packaging Solutions Ltd** (Bhiwandi, Maharashtra) – Corrugated Packaging
  - **Samvardhana Motherson Systems** (Noida, Uttar Pradesh) – Automotive Wiring Assemblies
- **Warehouse Hubs**: `WH-BOM` (Mumbai), `WH-DEL` (Delhi NCR), `WH-BLR` (Bengaluru), `WH-MAA` (Chennai).
- **Regions**: North India, South India, West India, East India, Central India.
- **Domestic Freight Modes**: Surface Express Truck, Indian Railways Freight, Air Cargo Express, Coastal Shipping.

---

## 🧮 Mathematical Formulations & Methodology

### 1. Lead-Time Demand (LTD) & Safety Stock (SS)
$$\text{LTD} = \bar{D}_{\text{daily}} \times \text{Lead Time (Days)}$$

$$\text{SS} = Z_{\alpha} \times \sigma_{\text{demand}} \times \sqrt{\text{Lead Time}}$$

*where $Z_{\alpha} = 1.65$ corresponds to a 95% service level.*

### 2. Reorder Point (ROP) & Days of Inventory (DOI)
$$\text{ROP} = \text{LTD} + \text{SS}$$

$$\text{DOI} = \frac{\text{Current Stock}}{\bar{D}_{\text{daily}}}$$

### 3. Weighted Composite Supplier Score (0–100)
$$\text{Score} = (0.40 \times \text{OTD}_{\%}) + (0.25 \times [1 - \text{Defect}_{\%}] \times 100) + (0.20 \times \text{LT}_{\text{score}}) + (0.15 \times \text{Cost}_{\text{score}})$$

### 4. Mixed Integer Linear Programming (MILP) Procurement Model
Let $x_k \ge 0$ be the integer order quantity for SKU $k \in \mathcal{K}$, and $y_k \in \{0, 1\}$ be the binary order decision variable.

$$\min \sum_{k \in \mathcal{K}} \left( c_k \cdot x_k + h_k \cdot (S_k + x_k) \right)$$

$$\text{Subject to:}$$
$$\sum_{k \in \mathcal{K}} c_k \cdot x_k \le \text{Budget Limit (₹ 50 Lakhs)}$$
$$\sum_{k \in \mathcal{K}} (S_k + x_k) \le \text{Warehouse Capacity Limit}$$
$$x_k \ge (\text{ROP}_k + \text{SS}_k - S_k) \cdot y_k \quad \forall k \text{ needing replenishment}$$
$$x_k \ge \text{MOQ}_k \cdot y_k \quad \forall k$$
$$x_k \le M \cdot y_k \quad \forall k$$

---

## 🖥️ Streamlit Multi-Page Dashboard Overview

| Page | Title | Key Features |
|---|---|---|
| **1** | **Executive Overview** | Revenue KPIs (₹), total orders, inventory value, OTD rate, risk breakdown pie charts, monthly trend lines. |
| **2** | **Sales & Demand** | Category/regional filters, Pareto 80/20 ABC product revenue analysis, daily demand velocity curves. |
| **3** | **Inventory Management** | Stock vs ROP vs Safety Stock visualizer, Days of Inventory (DOI) metrics, searchable inventory matrix. |
| **4** | **Demand Forecasting** | Model benchmark table (MAE, RMSE, MAPE), 30/60/90-day predictions with 95% confidence bounds. |
| **5** | **Suppliers & Logistics** | Supplier scatter matrix (OTD % vs Defect %), composite scores, carrier delay rates, freight spend. |
| **6** | **Recommendations & Optimization** | Grounded business action cards & interactive MILP procurement solver with adjustable budget sliders. |

---

## 📂 Repository Structure

```
supply_chain_optimization/
├── config/
│   └── settings.py             # System hyperparameters, Z-scores, risk thresholds, and default config
├── data/
│   ├── sample/                 # Bundled CSV datasets (orders, inventory, suppliers, shipments in ₹)
│   └── supply_chain.db         # SQLite persistent database store
├── src/
│   ├── data_ingestion.py       # CSV loading & stream ingestion routines
│   ├── data_validation.py      # Schema, type, range, date parsing & quality audit pipeline
│   ├── data_preprocessing.py   # Data cleaning, feature engineering & daily demand resampling
│   ├── database.py             # SQLite database manager & query functions
│   ├── sales_analytics.py      # Sales KPIs, monthly trends, regional metrics, ABC Pareto analysis
│   ├── forecasting.py          # Naive, Moving Avg, Exp Smoothing, ARIMA time-series forecaster
│   ├── inventory_analytics.py  # SS, ROP, DOI, stockout & overstock risk engine
│   ├── supplier_analytics.py   # Weighted Composite Supplier Scoring (0-100) & ratings
│   ├── logistics_analytics.py  # Delivery delays, transit durations, carrier cost breakdowns
│   ├── risk_engine.py          # Multidimensional risk classifier with factor breakdown
│   ├── optimization_engine.py  # PuLP MILP procurement optimization solver
│   └── recommendation_engine.py# Grounded, explainable business recommendation generator
├── dashboard/
│   ├── app.py                  # Streamlit entry point, custom theme & dataset previewer
│   └── pages/
│       ├── 1_Executive_Overview.py
│       ├── 2_Sales_and_Demand.py
│       ├── 3_Inventory_Management.py
│       ├── 4_Demand_Forecasting.py
│       ├── 5_Suppliers_and_Logistics.py
│       └── 6_Recommendations_and_Optimization.py
├── scripts/
│   └── generate_sample_data.py # Synthetic data generator script with Indian enterprise entities
├── tests/                      # Automated Pytest unit testing suite
│   ├── test_data_validation.py
│   ├── test_forecasting.py
│   ├── test_inventory.py
│   ├── test_optimization.py
│   └── test_risk_engine.py
├── README.md                   # System documentation & viva guide
├── requirements.txt            # Package dependencies
└── run_dashboard.py            # Streamlit dashboard launcher script
```

---

## 🚀 Installation & Setup Guide

### 1. Clone Repository & Setup Virtual Environment
```bash
git clone https://github.com/btr2006/supply-chain-optimization-analysis.git
cd supply-chain-optimization-analysis

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Generate Sample Datasets (Optional)
```bash
python scripts/generate_sample_data.py
```

### 4. Launch Interactive Streamlit Dashboard
```bash
python run_dashboard.py
```
*Alternatively:*
```bash
streamlit run dashboard/app.py
```

### 5. Run Automated Test Suite
```bash
python -m pytest tests/ -v
```

---

## 🎓 Academic Internship & Viva Q&A Guide

**Q1: How does the system prevent data leakage in demand forecasting?**
> *Answer:* The time-series forecasting engine implements strict chronological train/validation splits (80% train, 20% test). Time-series observations are never randomly shuffled. Baseline models (Naive, Moving Average), Exponential Smoothing, and ARIMA models are trained exclusively on historical periods and evaluated against out-of-sample test horizons.

**Q2: Why is Mixed Integer Linear Programming (MILP) superior to simple heuristic reordering?**
> *Answer:* Traditional heuristic reordering evaluates each SKU independently, ignoring global constraints. MILP solves a joint optimization problem that respects budget limits, warehouse storage constraints, and supplier Minimum Order Quantities (MOQ) simultaneously, optimizing total cost mathematically.

**Q3: How are risk ratings made explainable?**
> *Answer:* Every HIGH-risk classification (Stockout Risk, Supplier Risk, or Delivery Delay Risk) attaches an explicit list of contributing empirical factors (e.g. *"Days of Inventory (4.2 days) < critical threshold (7.0 days)"* or *"On-Time Delivery (79.0%) < 85.0% threshold"*).

---

## 📜 License

Distributed under the MIT License. See `LICENSE` for more information.

---

## 👨‍💻 Author & Project Context

Developed as a comprehensive, production-grade academic/internship project in **Supply Chain Analytics, Demand Forecasting, and Operations Research**.

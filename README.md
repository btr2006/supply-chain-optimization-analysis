# Data-Driven Supply Chain Optimization and Demand Forecasting System (India Enterprise Edition)

[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![Streamlit Dashboard](https://img.shields.io/badge/Streamlit-1.28%2B-FF4B4B.svg)](https://streamlit.io/)
[![Pytest Suite](https://img.shields.io/badge/pytest-7.3%2B-green.svg)](https://docs.pytest.org/)
[![Currency](https://img.shields.io/badge/Currency-INR%20%E2%82%B9-orange.svg)](https://www.rbi.org.in/)

An enterprise-grade, modular Python application designed for Indian supply chain analytics, statistical time-series demand forecasting, safety stock & reorder point optimization, supplier reliability scoring, domestic logistics lane analysis, risk exposure assessment, and mathematical Linear Programming (MILP) procurement decision support in **Indian Rupees (₹)**.

---

## 🏢 Indian Enterprise Entities & Logistics Network

- **Suppliers**: Tata Electronics Pvt Ltd, Bharat Forge Engineering Ltd, Reliance Petrochem Industries, TCPL Packaging Solutions Ltd, Samvardhana Motherson Systems.
- **Logistics Warehouses**: WH-BOM (Mumbai Hub), WH-DEL (Delhi NCR Hub), WH-BLR (Bengaluru Hub), WH-MAA (Chennai Hub).
- **Regions**: North India, South India, West India, East India, Central India.
- **Shipping Modes**: Surface Express Truck, Indian Railways Freight, Air Cargo Express, Coastal Shipping.

---

## 🧮 Mathematical Formulations & Methodology

### 1. Safety Stock & Reorder Point (ROP)
$$\text{Lead-Time Demand (LTD)} = \bar{D}_{\text{daily}} \times \text{Lead Time (Days)}$$

$$\text{Safety Stock (SS)} = Z_{\alpha} \times \sigma_{\text{demand}} \times \sqrt{\text{Lead Time}}$$

$$\text{Reorder Point (ROP)} = \text{LTD} + \text{SS}$$

*where $Z_{\alpha} = 1.65$ corresponds to a 95% target service level.*

### 2. Days of Inventory (DOI)
$$\text{DOI} = \frac{\text{Current Stock}}{\bar{D}_{\text{daily}}}$$

### 3. Weighted Composite Supplier Score (0–100)
$$\text{Score} = (0.40 \times \text{OTD}_{\%}) + (0.25 \times [1 - \text{Defect}_{\%}] \times 100) + (0.20 \times \text{LT}_{\text{score}}) + (0.15 \times \text{Cost}_{\text{score}})$$

### 4. Mixed Integer Linear Programming (MILP) Procurement Optimization (INR ₹)
$$\min \sum_{i} \left( c_i \cdot x_i + h_i \cdot (S_i + x_i) \right)$$

$$\text{Subject to:}$$
$$\sum_{i} c_i \cdot x_i \le \text{Budget Limit (₹ 50 Lakhs)}$$
$$\sum_{i} (S_i + x_i) \le \text{Warehouse Capacity}$$
$$x_i \ge (\text{ROP}_i + \text{SS}_i - S_i) \cdot y_i \quad \forall i \text{ needing replenishment}$$
$$x_i \ge \text{MOQ}_i \cdot y_i \quad \forall i, \quad y_i \in \{0, 1\}$$

---

## 🚀 Quickstart & Installation Guide

### 1. Environment Setup
```bash
cd "c:\Users\bhanu\OneDrive\Desktop\supply chain optimization"
pip install -r requirements.txt
```

### 2. Generate Indian Enterprise Sample Datasets
```bash
python scripts/generate_sample_data.py
```

### 3. Launch Interactive Streamlit Dashboard
```bash
python run_dashboard.py
```
*or alternatively:*
```bash
streamlit run dashboard/app.py
```

### 4. Run Pytest Suite
```bash
python -m pytest tests/ -v
```

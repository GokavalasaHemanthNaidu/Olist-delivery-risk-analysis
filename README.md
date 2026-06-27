# 📦 Olist Delivery Risk & Customer Intelligence Analysis

> **An end-to-end data pipeline and machine learning project mathematically proving the cost of supply chain delays on customer churn using Survival Analysis.**

[![Python: 3.11](https://img.shields.io/badge/Python-3.11-blue?logo=python)](https://www.python.org/)
[![Database: SQLite](https://img.shields.io/badge/Database-SQLite-003B57?logo=sqlite)](https://www.sqlite.org/)
[![Frontend: Streamlit](https://img.shields.io/badge/Frontend-Streamlit-FF4B4B?logo=streamlit)](https://streamlit.io/)
[![BI: PowerBI](https://img.shields.io/badge/BI-Power_BI-F2C811?logo=powerbi)](https://powerbi.microsoft.com/)

**🚀 Live Interactive Dashboard:** [https://olist-delivery-risk-analysis.streamlit.app/](https://olist-delivery-risk-analysis.streamlit.app/)

---

## 🛑 The Problem

Olist, a major Brazilian e-commerce platform, was experiencing customer complaints regarding late deliveries. However, executives lacked quantifiable proof of exactly how much these supply chain failures were costing the company in lost future revenue, and they lacked visibility into which specific sellers were causing the bottlenecks. 

This project solves that by unifying 9 disparate raw datasets into a single analytical view and deploying an advanced statistical churn model to prove the financial cost of logistics failures.

## 🏗️ Architecture & Data Pipeline

This project was built using a robust, multi-stage ETL and analytical pipeline.

```ascii
[ 9 Raw Kaggle CSVs ] (100,000+ Records)
        │
        ▼
[ Python ETL Pipeline ] (Pandas Data Cleaning & Schema mapping)
        │
        ▼
[ SQLite Relational Database ] (olist.db)
        │
        ▼
[ Advanced SQL Views ] (Multi-table JOINs, CTEs, Date Math)
        │ └─▶ Outputs clean: orders_fact.csv
        ▼
[ Statistical Testing ] (SciPy: Welch's t-test & Pearson Correlation)
        │
        ▼
[ Machine Learning ] (Lifelines: Cox Proportional Hazards Model)
        │
        ▼
[ Executive BI Layer ] ──▶ Power BI (Pareto Analysis & Geographic Risk)
        │
        ▼
[ Web Application ] ──▶ Streamlit Community Cloud (Live Dashboard)
```

## 📊 Key Findings & Business Impact

### 1. Delivery Delays Directly Damage Brand Perception
- **The Data:** Out of 96,478 delivered orders, 8.1% were delivered late.
- **Statistical Proof:** A Welch's t-test confirmed that late deliveries result in significantly lower review scores (p < 0.001).
- **Quantifying the Drop:** An OLS Regression controlling for order value revealed that **for every single day a package is delayed, the customer review score drops by ~0.035 points.** 

### 2. Late Deliveries Kill Customer Retention (Survival Analysis)
- **The Metric:** I applied a Cox Proportional Hazards model to track "Time to Repeat Purchase".
- **The Impact:** Customers who experienced a late delivery on their very first Olist order showed a **Hazard Ratio of 0.77**.
- **The Insight:** A late first delivery reduces the probability of a customer ever returning to make a second purchase by **23%**.

### 3. Revenue at Risk
- Across the dataset, late deliveries accounted for **$1.35 Million** in revenue. Given the 23% drop in retention, resolving top-tier supply chain bottlenecks and removing underperforming sellers is a critical growth lever.

## 🚀 Quick Start (Local Setup)

### 1. Clone the repository
```bash
git clone https://github.com/GokavalasaHemanthNaidu/Olist-delivery-risk-analysis.git
cd Olist-delivery-risk-analysis
```

### 2. Set up the Environment
```bash
python -m venv .venv
# On Windows: .venv\Scripts\activate
# On Mac/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Run the Data Pipeline (Optional)
*Note: The repository already includes the pre-processed `orders_fact.csv` for the dashboard, but you can rebuild the SQLite database from scratch if you have the raw Kaggle data.*
```bash
python src/data_pipeline.py
python src/features.py
```

### 4. Run the Streamlit Dashboard
```bash
streamlit run app/dashboard.py
```

## 📂 Project Structure

```text
Olist-delivery-risk-analysis/
├── app/                  # Streamlit dashboard application
├── data/                 # Raw CSVs and processed outputs (orders_fact.csv)
├── docs/                 # Documentation and validation logs
├── notebooks/            # Jupyter notebooks (EDA, Stats, Survival Analysis)
├── powerbi/              # Executive Dashboards (.pbix)
├── sql/                  # Core analytical queries and dimensional views
├── src/                  # Python ETL pipeline scripts
└── tests/                # Pytest data validation tests
```

## 🧠 What I Learned

Building this project taught me that **data science is useless without data engineering.** I originally tried to analyze the CSVs directly in Pandas, but quickly realized the 9-table schema was too chaotic. Building a proper SQLite relational database and writing clean SQL `JOIN` views taught me the importance of a single source of truth. 

Furthermore, implementing the **Cox Proportional Hazards Model** taught me how to handle "Right-Censored Data" (customers who haven't returned *yet*, but still might). It proved that relying on basic Logistic Regression for churn often paints an incomplete picture compared to true Survival Analysis.

## ⚠️ Known Limitations & Upgrade Path

Being transparent about system limitations:
* **Static Dataset:** The Olist dataset is a static Kaggle export from 2016-2018. The dashboard does not currently stream live production data.
* **Database Size Constraints:** The `olist.db` SQLite file exceeds GitHub's 100MB file limit and is `.gitignore`d. The cloud dashboard relies on a flattened `orders_fact.csv` export.

**Upgrade Path (v2.0):**
* Migrate the local SQLite database to a cloud-hosted PostgreSQL instance (e.g., Supabase or RDS) to allow the Streamlit app to run live SQL queries.
* Implement an Apache Airflow DAG to automate the `src/data_pipeline.py` ingestion process.

## 📜 License
MIT License

# Olist Delivery Risk & Customer Intelligence Analysis

**🚀 Live Interactive Dashboard:** [https://olist-delivery-risk-analysis.streamlit.app/](https://olist-delivery-risk-analysis.streamlit.app/)

## 📌 Project Overview
This project analyzes the impact of delivery delays on customer satisfaction and retention for Olist, a Brazilian e-commerce platform. Using a dataset of over 96,000 delivered orders, I engineered an end-to-end data pipeline, performed rigorous statistical testing, built machine learning risk models, and deployed interactive dashboards to deliver actionable business intelligence.

## 🛠️ Technology Stack
- **Data Engineering:** Python (Pandas, SQLite), SQL
- **Statistical Analysis:** SciPy (Welch's t-test, Pearson Correlation), Statsmodels (OLS Regression)
- **Survival Analysis:** Lifelines (Kaplan-Meier, Cox Proportional Hazards)
- **Machine Learning:** Scikit-learn (Logistic Regression)
- **Data Visualization & BI:** Power BI, Streamlit, Seaborn, Matplotlib

## 📊 Key Findings & Business Impact

### 1. Delivery Delays Directly Damage Brand Perception
- **The Data:** Out of 96,478 orders, 8.1% were delivered late.
- **Statistical Proof:** A Welch's t-test confirmed that late deliveries result in significantly lower review scores (p < 0.001).
- **Quantifying the Drop:** An OLS Regression controlling for order value revealed that **for every single day a package is delayed, the customer review score drops by ~0.035 points.** 

### 2. Late Deliveries Kill Customer Retention (Survival Analysis)
- **The Metric:** I applied a Cox Proportional Hazards model to track "Time to Repeat Purchase".
- **The Impact:** Customers who experienced a late delivery on their very first Olist order showed a **Hazard Ratio of 0.77**.
- **The Insight:** A late first delivery reduces the probability of a customer ever returning to make a second purchase by **23%**.

### 3. Revenue at Risk
- Across the dataset, late deliveries accounted for **$1.35 Million** in revenue. Given the 23% drop in retention, resolving top-tier supply chain bottlenecks and removing underperforming sellers is a critical growth lever.

## 🚀 Repository Structure
- `src/` - Python data ingestion and SQLite database creation
- `sql/` - Core analytical queries and dimensional view generation
- `notebooks/` - Jupyter notebooks containing EDA, Statistical Tests, RFM Segmentation, Logistic Regression, and Survival Analysis
- `app/` - Streamlit dashboard application unifying all Python outputs
- `powerbi/` - Interactive Executive Dashboards focusing on Geography and Seller Risk

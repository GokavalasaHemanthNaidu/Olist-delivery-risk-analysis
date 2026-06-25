import streamlit as st
import sqlite3
import pandas as pd
from pathlib import Path
import scipy.stats as stats

st.set_page_config(page_title="Olist Delivery Risk Dashboard", layout="wide")

@st.cache_data
def load_data():
    base_dir = Path(__file__).parent.parent
    db_path = base_dir / "data" / "olist.db"
    
    csv_path = base_dir / "data" / "orders_fact.csv"
    
    if db_path.exists():
        conn = sqlite3.connect(db_path)
        try:
            df = pd.read_sql("SELECT * FROM orders_fact", conn)
        except Exception as e:
            df = pd.DataFrame()
        finally:
            conn.close()
        return df
    elif csv_path.exists():
        return pd.read_csv(csv_path)
    else:
        return None

st.title("Olist Delivery Risk & Customer Intelligence Dashboard")

df = load_data()

if df is None or df.empty:
    st.error("Data not found. Please ensure you have generated the `olist.db` database and `orders_fact` view.")
    st.stop()

tab1, tab2, tab3, tab4 = st.tabs(["Overview", "Sellers & Pareto", "Statistical Tests", "Survival Analysis (Plus-One)"])

with tab1:
    st.header("Executive Overview")
    
    col1, col2, col3, col4 = st.columns(4)
    total_orders = len(df)
    late_orders = df['is_late'].sum()
    late_pct = (late_orders / total_orders) * 100 if total_orders > 0 else 0
    avg_review = df['review_score'].mean()
    revenue_at_risk = df[df['is_late'] == 1]['order_value'].sum()
    
    col1.metric("Total Orders", f"{total_orders:,}")
    col2.metric("Late Delivery Rate", f"{late_pct:.1f}%")
    col3.metric("Avg Review Score", f"{avg_review:.2f}")
    col4.metric("Revenue in Late Orders", f"${revenue_at_risk:,.2f}")
    
    st.subheader("State Summary")
    state_summary = df.groupby('customer_state').agg(
        order_count=('order_id', 'count'),
        late_pct=('is_late', lambda x: (x.sum() / len(x)) * 100),
        avg_review=('review_score', 'mean')
    ).reset_index().sort_values('order_count', ascending=False)
    
    st.dataframe(state_summary, use_container_width=True)

with tab2:
    st.header("Seller Risk & Pareto Analysis")
    st.info("Ranking sellers by late delivery percentage and identifying the top contributors to low-review complaints.")
    
    if 'seller_id' in df.columns and df['seller_id'].notnull().any():
        seller_summary = df.groupby('seller_id').agg(
            total_orders=('order_id', 'count'),
            late_pct=('is_late', lambda x: (x.sum() / len(x)) * 100),
            total_revenue=('order_value', 'sum')
        ).reset_index()
        
        seller_summary = seller_summary[seller_summary['total_orders'] >= 10].sort_values('late_pct', ascending=False)
        seller_summary.insert(0, 'Rank', range(1, len(seller_summary) + 1))
        seller_summary = seller_summary.rename(columns={
            'seller_id': 'Seller (Anonymized UUID)',
            'total_orders': 'Total Orders',
            'late_pct': 'Late Delivery Rate (%)',
            'total_revenue': 'Total Revenue ($)'
        })
        st.dataframe(seller_summary, use_container_width=True, hide_index=True)
    else:
        st.warning("seller_id not fully populated or missing in orders_fact. Ensure SQL Query 2 is implemented correctly.")

with tab3:
    st.header("Statistical Tests")
    st.markdown("""
    **Hypothesis:** Late deliveries are associated with lower customer review scores.
    """)
    
    late_reviews = df[df['is_late'] == 1]['review_score'].dropna()
    on_time_reviews = df[df['is_late'] == 0]['review_score'].dropna()
    
    if len(late_reviews) > 0 and len(on_time_reviews) > 0:
        t_stat, p_val = stats.ttest_ind(on_time_reviews, late_reviews, equal_var=False)
        
        st.write(f"**Welch's t-test Results:**")
        st.write(f"- On-time average review score: {on_time_reviews.mean():.2f}")
        st.write(f"- Late average review score: {late_reviews.mean():.2f}")
        st.write(f"- p-value: {p_val:.4e}")
        
        if p_val < 0.05:
            st.success("The difference is statistically significant (p < 0.05). Late deliveries negatively impact reviews.")
        else:
            st.warning("The difference is not statistically significant.")
            
        st.markdown("---")
        st.markdown("**Correlation between Delay Days and Review Score**")
        df_corr = df.dropna(subset=['delay_days', 'review_score'])
        corr, p_val_corr = stats.pearsonr(df_corr['delay_days'], df_corr['review_score'])
        st.write(f"- Pearson correlation coefficient: {corr:.3f}")
        st.write(f"- p-value: {p_val_corr:.4e}")
    else:
        st.warning("Not enough data to perform statistical tests.")

with tab4:
    st.header("Survival Analysis (Kaplan-Meier & Cox PH)")
    st.markdown("""
    This tab evaluates the time to repeat purchase. Does a late first delivery reduce the likelihood 
    or increase the time it takes for a customer to make a second purchase?
    """)
    
    base_dir = Path(__file__).parent.parent
    assets_dir = base_dir / "app" / "assets"
    kmf_path = assets_dir / "kmf_curve.png"
    cox_path = assets_dir / "cox_summary.csv"
    
    if kmf_path.exists():
        st.image(str(kmf_path), caption="Kaplan-Meier Survival Curve for Repeat Purchases")
    else:
        st.info("Run `notebooks/05_survival.py` to generate the Kaplan-Meier curve.")
        
    if cox_path.exists():
        st.subheader("Cox Proportional Hazards Summary")
        cox_df = pd.read_csv(cox_path, index_col=0)
        st.dataframe(cox_df)
    else:
        st.info("Run `notebooks/05_survival.py` to generate the Cox PH summary.")

import sqlite3
import pandas as pd
from pathlib import Path
import matplotlib.pyplot as plt
from lifelines import KaplanMeierFitter, CoxPHFitter
from lifelines.statistics import logrank_test

def run_survival_analysis():
    base_dir = Path(__file__).parent.parent
    db_path = base_dir / "data" / "olist.db"
    assets_dir = base_dir / "app" / "assets"
    
    if not assets_dir.exists():
        assets_dir.mkdir(parents=True, exist_ok=True)
        
    print(f"Connecting to DB: {db_path}")
    if not db_path.exists():
        print("Database not found. Please run src/data_pipeline.py and sql/02_core_queries.sql first.")
        return
        
    conn = sqlite3.connect(db_path)
    
    # We need time to repeat purchase.
    query = """
    WITH customer_orders AS (
        SELECT 
            customer_unique_id,
            order_id,
            order_purchase_timestamp,
            is_late,
            order_value,
            ROW_NUMBER() OVER (PARTITION BY customer_unique_id ORDER BY order_purchase_timestamp) AS order_seq
        FROM orders_fact
    ),
    first_orders AS (
        SELECT 
            customer_unique_id, 
            order_purchase_timestamp AS first_order_date,
            is_late AS first_order_late,
            order_value AS first_order_value
        FROM customer_orders
        WHERE order_seq = 1
    ),
    second_orders AS (
        SELECT 
            customer_unique_id, 
            order_purchase_timestamp AS second_order_date
        FROM customer_orders
        WHERE order_seq = 2
    )
    SELECT 
        f.customer_unique_id,
        f.first_order_date,
        f.first_order_late,
        f.first_order_value,
        s.second_order_date
    FROM first_orders f
    LEFT JOIN second_orders s ON f.customer_unique_id = s.customer_unique_id
    """
    
    df = pd.read_sql(query, conn)
    conn.close()
    
    if df.empty:
        print("No data found in orders_fact. Exiting.")
        return
        
    df['first_order_date'] = pd.to_datetime(df['first_order_date'])
    df['second_order_date'] = pd.to_datetime(df['second_order_date'])
    max_obs_date = df['first_order_date'].max()
    
    df['event_occurred'] = df['second_order_date'].notnull().astype(int)
    
    df['duration_days'] = df.apply(
        lambda row: (row['second_order_date'] - row['first_order_date']).days if row['event_occurred'] 
                    else (max_obs_date - row['first_order_date']).days,
        axis=1
    )
    
    df = df[df['duration_days'] > 0]
    
    # --- Kaplan Meier ---
    kmf_on_time = KaplanMeierFitter()
    kmf_late = KaplanMeierFitter()
    
    mask_late = df['first_order_late'] == 1
    
    plt.figure(figsize=(10, 6))
    
    kmf_on_time.fit(df[~mask_late]['duration_days'], event_observed=df[~mask_late]['event_occurred'], label="First Order On-Time")
    ax = kmf_on_time.plot_survival_function()
    
    kmf_late.fit(df[mask_late]['duration_days'], event_observed=df[mask_late]['event_occurred'], label="First Order Late")
    kmf_late.plot_survival_function(ax=ax)
    
    plt.title("Time to Repeat Purchase: Late vs On-Time First Delivery")
    plt.xlabel("Days since first purchase")
    plt.ylabel("Survival Probability (Not Repurchased)")
    plt.grid(True, alpha=0.3)
    
    kmf_path = assets_dir / "kmf_curve.png"
    plt.savefig(kmf_path, bbox_inches='tight')
    print(f"Saved Kaplan-Meier curve to {kmf_path}")
    
    # Log-rank test
    results = logrank_test(df[mask_late]['duration_days'], df[~mask_late]['duration_days'], 
                           event_observed_A=df[mask_late]['event_occurred'], 
                           event_observed_B=df[~mask_late]['event_occurred'])
    print(f"Log-rank test p-value: {results.p_value}")
    
    # --- Cox Proportional Hazards ---
    cox_df = df[['duration_days', 'event_occurred', 'first_order_late', 'first_order_value']].copy()
    cox_df['first_order_value'] = (cox_df['first_order_value'] - cox_df['first_order_value'].mean()) / cox_df['first_order_value'].std()
    
    cph = CoxPHFitter()
    cph.fit(cox_df, duration_col='duration_days', event_col='event_occurred')
    
    summary_df = cph.summary
    summary_path = assets_dir / "cox_summary.csv"
    summary_df.to_csv(summary_path)
    print(f"Saved Cox PH summary to {summary_path}")
    print("\nCox PH Summary:")
    print(summary_df)

if __name__ == "__main__":
    run_survival_analysis()

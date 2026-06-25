import sqlite3
import pandas as pd
from pathlib import Path
import sys

def create_database():
    base_dir = Path(__file__).parent.parent
    data_dir = base_dir / "data"
    raw_dir = data_dir / "raw"
    db_path = data_dir / "olist.db"
    sql_dir = base_dir / "sql"
    
    # Ensure directories exist
    data_dir.mkdir(exist_ok=True)
    raw_dir.mkdir(exist_ok=True)
    
    if not any(raw_dir.iterdir()):
        print(f"Error: {raw_dir} is empty. Please download the 9 Olist CSVs from Kaggle into this directory.")
        sys.exit(1)
        
    csv_files = list(raw_dir.glob("*.csv"))
        
    print(f"Connecting to SQLite database at {db_path}...")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    schema_path = sql_dir / "01_schema.sql"
    if schema_path.exists():
        print("Executing schema setup...")
        with open(schema_path, "r") as f:
            cursor.executescript(f.read())
    else:
        print(f"Warning: {schema_path} not found.")
            
    # Mapping of expected csv names to table names
    file_table_mapping = {
        "olist_customers_dataset.csv": "customers",
        "olist_geolocation_dataset.csv": "geolocation",
        "olist_order_items_dataset.csv": "order_items",
        "olist_order_payments_dataset.csv": "order_payments",
        "olist_order_reviews_dataset.csv": "order_reviews",
        "olist_orders_dataset.csv": "orders",
        "olist_products_dataset.csv": "products",
        "olist_sellers_dataset.csv": "sellers",
        "product_category_name_translation.csv": "category_translation"
    }
    
    for csv_file in csv_files:
        if csv_file.name in file_table_mapping:
            table_name = file_table_mapping[csv_file.name]
            print(f"Loading {csv_file.name} into table '{table_name}'...")
            try:
                df = pd.read_csv(csv_file)
                df.to_sql(table_name, conn, if_exists="append", index=False)
                print(f"  Loaded {len(df)} rows.")
            except Exception as e:
                print(f"  Error loading {csv_file.name}: {e}")
                
    conn.commit()
    conn.close()
    print("Database creation complete.")

if __name__ == "__main__":
    create_database()

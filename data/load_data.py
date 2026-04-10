import pandas as pd
import psycopg2
from psycopg2 import sql
import os
from dotenv import load_dotenv

load_dotenv()

conn = psycopg2.connect(
    host=os.getenv("DB_HOST"),
    port=os.getenv("DB_PORT"),
    dbname=os.getenv("DB_NAME"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD")
)
cur = conn.cursor()

# Create tables and load data
files = {
    "customers": "data/olist_customers_dataset.csv",
    "orders": "data/olist_orders_dataset.csv",
    "order_items": "data/olist_order_items_dataset.csv",
    "order_payments": "data/olist_order_payments_dataset.csv",
    "order_reviews": "data/olist_order_reviews_dataset.csv",
    "products": "data/olist_products_dataset.csv",
    "sellers": "data/olist_sellers_dataset.csv",
    "geolocation": "data/olist_geolocation_dataset.csv",
    "product_category": "data/product_category_name_translation.csv",
}

for table_name, filepath in files.items():
    print(f"Loading {table_name}...")
    df = pd.read_csv(filepath)
    df.columns = [c.lower().replace(" ", "_") for c in df.columns]

    # Drop table if exists and recreate
    cur.execute(f"DROP TABLE IF EXISTS {table_name} CASCADE;")

    # Build CREATE TABLE from dataframe dtypes
    col_defs = []
    for col, dtype in zip(df.columns, df.dtypes):
        if "int" in str(dtype):
            col_type = "INTEGER"
        elif "float" in str(dtype):
            col_type = "FLOAT"
        else:
            col_type = "TEXT"
        col_defs.append(f"{col} {col_type}")

    create_stmt = f"CREATE TABLE {table_name} ({', '.join(col_defs)});"
    cur.execute(create_stmt)
    conn.commit()

    # Insert rows
    for _, row in df.iterrows():
        placeholders = ", ".join(["%s"] * len(row))
        insert_stmt = f"INSERT INTO {table_name} VALUES ({placeholders});"
        cur.execute(insert_stmt, tuple(row))

    conn.commit()
    print(f"✓ {table_name} loaded — {len(df)} rows")

cur.close()
conn.close()
print("\nAll tables loaded successfully!")
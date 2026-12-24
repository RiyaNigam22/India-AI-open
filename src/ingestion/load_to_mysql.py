import os
import pandas as pd
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine
from urllib.parse import quote_plus

# --- 1. CONFIG ---
PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

load_dotenv(PROJECT_ROOT / ".env")

DB_USER = os.getenv("MYSQL_USER", "root")
RAW_PASS = os.getenv("MYSQL_PASSWORD")
if not RAW_PASS:
    raise ValueError("MYSQL_PASSWORD is not set. Add it to your .env file.")

DB_PASS = quote_plus(RAW_PASS)  # handles special chars like @, #, !
DB_HOST = os.getenv("MYSQL_HOST", "localhost")
DB_PORT = os.getenv("MYSQL_PORT", "3306")
DB_NAME = os.getenv("MYSQL_DATABASE", "zippto_night_owl")

engine = create_engine(f"mysql+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}")

# --- 2. LOAD RAW TABLES ---
raw_files = {
    "raw_orders": RAW_DIR / "orders.csv",
    "dim_stores": RAW_DIR / "stores.csv",
    "dim_customers": RAW_DIR / "customers.csv",
    "dim_riders": RAW_DIR / "riders.csv",
    "experiment_assignment": RAW_DIR / "experiment_assignment.csv",
    "cost_rider_by_hour": RAW_DIR / "cost_rider_by_hour.csv",
}

for table_name, file_path in raw_files.items():
    print(f"Loading {table_name} from {file_path.name}...")
    df = pd.read_csv(file_path)
    for col in df.select_dtypes(include="bool").columns:
        df[col] = df[col].astype(int)
    df.to_sql(table_name, con=engine, if_exists="replace", index=False, chunksize=10000)
    print(f"  -> Done: {len(df):,} rows loaded into `{table_name}`")

# --- 3. LOAD CLEAN DELIVERED TABLE ---
print("Loading orders_clean_delivered...")
clean_df = pd.read_csv(PROCESSED_DIR / "orders_clean_delivered.csv")
clean_df["created_at_ist"] = pd.to_datetime(
    clean_df["created_at_ist"], format="mixed", dayfirst=True
)
clean_df["order_date"] = pd.to_datetime(
    clean_df["order_date"], format="mixed", dayfirst=True
).dt.date
for col in ["is_test", "is_refunded", "is_night", "is_since_launch", "on_time", "night_enabled"]:
    if col in clean_df.columns:
        clean_df[col] = clean_df[col].astype(int)

clean_df.to_sql("orders_clean_delivered", con=engine, if_exists="replace", index=False, chunksize=10000)
print(f"  -> Done: {len(clean_df):,} rows loaded into `orders_clean_delivered`")
print("\nAll tables loaded successfully!")
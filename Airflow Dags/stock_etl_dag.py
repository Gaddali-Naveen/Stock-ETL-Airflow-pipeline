# stock_etl_dag.py

from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator

# Import your ETL functions
from extract import extract_stock_data
from transform import transform_stock_data
from load import load_to_postgres

# PostgreSQL configuration
db_config = {
    "user": "postgres",
    "password": "Naveen",  # your DB password
    "host": "localhost",
    "port": 5432,
    "database": "stock_db"  # make sure this database exists
}

# Table name in PostgreSQL
table_name = "stock_data"

# List of stock symbols to process
stock_symbols = ["AAPL", "MSFT", "GOOG"]

# Default DAG arguments
default_args = {
    "owner": "airflow",
    "depends_on_past": False,
    "retries": 1,
    "retry_delay": timedelta(minutes=5),
    "start_date": datetime(2025, 10, 9),
}

# Define DAG
with DAG(
    dag_id="stock_etl_dag",
    default_args=default_args,
    schedule_interval="@daily",  # runs daily
    catchup=False
) as dag:

    def run_etl(symbol):
        """Run ETL for a single stock symbol."""
        df = extract_stock_data(symbol)
        if df is not None:
            df_transformed = transform_stock_data(df)
            load_to_postgres(df_transformed, table_name, db_config)

    # Create a PythonOperator for each stock symbol
    for symbol in stock_symbols:
        PythonOperator(
            task_id=f"etl_{symbol.lower()}",
            python_callable=run_etl,
            op_kwargs={"symbol": symbol}
        )

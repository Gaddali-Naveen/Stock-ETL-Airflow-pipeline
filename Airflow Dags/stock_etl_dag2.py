

from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.utils.task_group import TaskGroup

# Importing your ETL functions
from extract import extract_stock_data
from transform import transform_stock_data
from load import load_to_postgres

# PostgreSQL configuration
db_config = {
    "user": "postgres",
    "password": "*****",  # your actual password
    "host": "host.docker.internal",  # ensures connection from container to host
    "port": 5432,
    "database": "stock_db"
}

# Table name
table_name = "stock_data"

# Stocks to process
stock_symbols = ["AAPL", "MSFT", "GOOG"]

# Default arguments
default_args = {
    "owner": "airflow",
    "depends_on_past": False,
    "retries": 1,
    "retry_delay": timedelta(minutes=3),
    "start_date": datetime(2025, 10, 9),
}

# DAG Definition
with DAG(
    dag_id="stock_etl_dag",
    default_args=default_args,
    schedule_interval="@daily",  # daily scheduling
    catchup=False,
    description="ETL pipeline to extract, transform, and load stock data into PostgreSQL",
    tags=["ETL", "Stocks", "PostgreSQL"],
) as dag:

    # Dummy start
    def start_msg():
        print("Starting Stock ETL Pipeline...")

    start = PythonOperator(
        task_id="start_pipeline",
        python_callable=start_msg
    )

    # ETL task for a single stock
    def run_etl(symbol):
        print(f"Running ETL for {symbol}...")
        df = extract_stock_data(symbol)
        if df is not None:
            df_transformed = transform_stock_data(df)
            load_to_postgres(df_transformed, table_name, db_config)
        print(f"ETL completed for {symbol}")

    # Grouping stock ETL tasks (runs in parallel)
    with TaskGroup("stock_etl_tasks") as stock_etl_group:
        for symbol in stock_symbols:
            PythonOperator(
                task_id=f"etl_{symbol.lower()}",
                python_callable=run_etl,
                op_kwargs={"symbol": symbol}
            )

    # Dummy end
    def end_msg():
        print(" All stock ETL tasks completed successfully!")

    end = PythonOperator(
        task_id="end_pipeline",
        python_callable=end_msg
    )

    # Dependencies (Flow)
    # Start -> ETL Group -> End
    start >> stock_etl_group >> end


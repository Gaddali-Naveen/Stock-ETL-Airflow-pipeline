from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.utils.task_group import TaskGroup

# IMPORTANT: Airflow's PythonOperator will automatically pickle/JSON serialize
# the return value of a callable and push it to XCom.

# Import dependencies (including pandas for XCom data handling)
import pandas as pd
from extract import extract_stock_data
from transform import transform_stock_data
from load import load_to_postgres

# --- CONFIGURATION (NOTE: In production, these should be Airflow Connections/Variables) ---
db_config = {
    # WARNING: Hardcoded secrets. In real Airflow, use Airflow Connections.
    "user": "postgres",
    "password": "*****", #ur pass
    "host": "host.docker.internal",
    "port": 5432,
    "database": "stock_db"
}

table_name = "stock_data"
stock_symbols = ["AAPL", "MSFT", "GOOG"]
# -----------------------------------------------------------------------------------------

default_args = {
    "owner": "airflow",
    "depends_on_past": False,
    "retries": 1,
    "retry_delay": timedelta(minutes=3),
    "start_date": datetime(2025, 10, 9),
}

# --- Python Callables for XCom Usage ---

def extract_stock_task(symbol: str):
    """
    Extracts data and returns the DataFrame as a JSON string (XCom push).
    """
    # NOTE: API Key should be retrieved from Airflow Variable here!
    print(f"Extracting data for {symbol}...")
    df = extract_stock_data(symbol)
    if df is not None:
        # Return value is pushed to XCom automatically
        return df.to_json()
    return None

def transform_stock_task(symbol: str, **context):
    """
    Pulls data via XCom, transforms it, and returns the result (XCom push).
    """
    ti = context['ti']
    # Pulls the JSON string result from the upstream extraction task
    extract_task_id = f"stock_etl_tasks.extract_{symbol.lower()}"
    df_json = ti.xcom_pull(task_ids=extract_task_id)

    if df_json:
        print(f"Transforming data for {symbol}...")
        df = pd.read_json(df_json)
        df_transformed = transform_stock_data(df)
        # Return value is pushed to XCom automatically
        return df_transformed.to_json()
    
    print(f"No data pulled for transformation for {symbol}. Skipping.")
    return None

def load_stock_task(symbol: str, table_name: str, db_config: dict, **context):
    """
    Pulls the transformed data via XCom and loads it into the database.
    """
    ti = context['ti']
    # Pulls the JSON string result from the upstream transformation task
    transform_task_id = f"stock_etl_tasks.transform_{symbol.lower()}"
    df_transformed_json = ti.xcom_pull(task_ids=transform_task_id)

    if df_transformed_json:
        print(f"Loading transformed data for {symbol}...")
        df_transformed = pd.read_json(df_transformed_json)
        
        # NOTE: DB Config should be retrieved from Airflow Connection here!
        load_to_postgres(df_transformed, table_name, db_config)
        print(f"Load complete for {symbol}.")
    else:
        print(f"No transformed data pulled for load for {symbol}. Skipping.")


# --- DAG Definition ---

with DAG(
    dag_id="stock_etl_xcom_pipeline",
    default_args=default_args,
    schedule_interval="@daily",
    catchup=False,
    description="ETL pipeline demonstrating XCom for parallel stock data processing",
    tags=["ETL", "Stocks", "XCom", "PostgreSQL"],
) as dag:

    # 1. Dummy start task
    start = PythonOperator(
        task_id="start_pipeline",
        python_callable=lambda: print("Starting parallel Stock ETL Pipeline...")
    )

    # 2. Task Group for parallel E-T-L processing per stock
    with TaskGroup("stock_etl_tasks") as stock_etl_group:
        for symbol in stock_symbols:
            
            # 2a. Extraction Task (pushes raw DataFrame JSON to XCom)
            extract = PythonOperator(
                task_id=f"extract_{symbol.lower()}",
                python_callable=extract_stock_task,
                op_kwargs={"symbol": symbol}
            )

            # 2b. Transformation Task (pulls raw data, transforms, pushes transformed data JSON to XCom)
            transform = PythonOperator(
                task_id=f"transform_{symbol.lower()}",
                python_callable=transform_stock_task,
                op_kwargs={"symbol": symbol}
            )

            # 2c. Load Task (pulls transformed data, loads to PostgreSQL)
            load = PythonOperator(
                task_id=f"load_{symbol.lower()}",
                python_callable=load_stock_task,
                op_kwargs={"symbol": symbol, "table_name": table_name, "db_config": db_config}
            )
            
            # Define dependencies for one stock: E -> T -> L
            extract >> transform >> load

    # 3. Dummy end task
    end = PythonOperator(
        task_id="end_pipeline",
        python_callable=lambda: print("All stock ETL tasks completed successfully!")
    )

    # Define overall flow: Start -> Parallel Group -> End
    start >> stock_etl_group >> end

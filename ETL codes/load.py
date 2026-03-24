import pandas as pd
from sqlalchemy import create_engine, text

def load_to_postgres(df: pd.DataFrame, table_name: str, db_config: dict):
    """
    Loading transformed DataFrame into PostgreSQL.

    Parameters:
    df (pd.DataFrame): Transformed DataFrame to load
    table_name (str): Name of the table to create or insert into
    db_config (dict): Database configuration with keys: user, password, host, port, database
    """

    # Creating connection string
    conn_str = (
        f"postgresql+psycopg2://{db_config['user']}:{db_config['password']}"
        f"@{db_config['host']}:{db_config['port']}/{db_config['database']}"
    )

    # Creating SQLAlchemy engine
    engine = create_engine(conn_str)

    # Creating table if it doesn't exist
    create_table_query = f"""
    CREATE TABLE IF NOT EXISTS {table_name} (
        date DATE PRIMARY KEY,
        open FLOAT,
        high FLOAT,
        low FLOAT,
        close FLOAT,
        volume BIGINT,
        daily_return FLOAT,
        "7day_ma" FLOAT,
        "30day_ma" FLOAT,
        hl_range FLOAT,
        "7day_vol_ma" FLOAT
    );
    """

    with engine.connect() as conn:
        conn.execute(text(create_table_query))
        conn.commit()

    # Loading DataFrame into PostgreSQL (replace if table already exists)
    df.to_sql(table_name, engine, if_exists="replace", index=False)
    print(f"Data loaded successfully into table '{table_name}'.")


# Example usage (commented out for DAG integration)
# db_config = {
#     "user": "postgres",
#     "password": "******",  # your password
#     "host": "localhost",
#     "port": 5432,
#     "database": "stock_db"  # make sure this database exists
# }
# from extract import extract_stock_data
# from transform import transform_stock_data
# df = extract_stock_data("AAPL")
# df_transformed = transform_stock_data(df)
# load_to_postgres(df_transformed, "stock_data", db_config)

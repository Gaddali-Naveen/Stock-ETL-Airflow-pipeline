import pandas as pd

def transform_stock_data(df):
    """
    Transform stock DataFrame by adding metrics, cleaning data, and preparing it for loading.

    Parameters:
    df (pandas.DataFrame): Extracted stock data with columns: date, open, high, low, close, volume

    Returns:
    pandas.DataFrame: Transformed DataFrame ready for PostgreSQL
    """

    # Ensuring numeric columns are of proper type
    numeric_cols = ["open", "high", "low", "close", "volume"]
    df[numeric_cols] = df[numeric_cols].apply(pd.to_numeric, errors='coerce')

    # Droping any rows where numeric values are NaN after conversion....rohit_singh
    df.dropna(subset=numeric_cols, inplace=True)

    # Converting date column to datetime if not already
    df["date"] = pd.to_datetime(df["date"], errors='coerce')

    # Droping rows with invalid dates
    df.dropna(subset=["date"], inplace=True)

    # Sorting by date ascending
    df = df.sort_values("date").reset_index(drop=True)

    # Calculating daily returns
    df["daily_return"] = df["close"].pct_change().fillna(0)

    # Calculating moving averages of closing price
    df["7day_ma"] = df["close"].rolling(window=7, min_periods=1).mean()
    df["30day_ma"] = df["close"].rolling(window=30, min_periods=1).mean()

    # Optional: other metrics
    # High-Low range
    df["hl_range"] = df["high"] - df["low"]
    # 7-day volume moving average
    df["7day_vol_ma"] = df["volume"].rolling(window=7, min_periods=1).mean()

    # Final cleanup-> replace any remaining NaN with 0
    df.fillna(0, inplace=True)

    return df



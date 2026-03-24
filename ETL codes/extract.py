import pandas as pd
import requests

api_key = "Y671R77GD5DCMN69"

def extract_stock_data(symbol="AAPL"):
    url = "https://www.alphavantage.co/query"
    params = {
        "function": "TIME_SERIES_DAILY",
        "symbol": symbol,
        "outputsize": "compact",
        "apikey": api_key
    }
    
    # Sending GET request to Alpha Vantage API....rohit_singh
    response = requests.get(url, params=params)
    json_data = response.json()
    
    # Checking if Time Series (Daily) exists to avoid KeyError...error handling
    if "Time Series (Daily)" not in json_data:
        print("Error fetching data:")
        print(json_data)
        return None
    
    # Extracting the Time Series (Daily) data from JSON....
    data = json_data["Time Series (Daily)"]
    
    # Converting to DataFrame and transpose so dates are rows
    df = pd.DataFrame(data).T
    df.reset_index(inplace=True)
    
    # Renaming columns for easier usage
    df.rename(columns={
        "index": "date",
        "1. open": "open",
        "2. high": "high",
        "3. low": "low",
        "4. close": "close",
        "5. volume": "volume"
    }, inplace=True)
    # Converting numeric columns to appropriate data types
    #numeric_cols = ["open", "high", "low", "close", "volume"]
    #df[numeric_cols] = df[numeric_cols].apply(pd.to_numeric)
    
    # Converting date column to datetime and sorting by date
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date")
    
    return df

 #Testing the function
#df = extract_stock_data()
#if df is not None:
    #print(df.head())


'''
"AAPL" is the default value. That means....>

If we call extract_stock_data() without any argument, it will use "AAPL" automatically.

If we call extract_stock_data("MSFT"), it will use "MSFT" instead.
symbol is user-defined, and "AAPL" is just the default stock ticker.
rohit_singh
'''
'''
-> Summary:

1)The function pulls stock data from Alpha Vantage API.

2)Handles errors if the API fails.

3)Converts JSON into a clean pandas DataFrame.

4)Returns the DataFrame ready for transformation or loading into PostgreSQL.
'''
import yfinance as yf
import pandas as pd
import numpy as np
from sklearn.preprocessing import MinMaxScaler
import os

def download_data(ticker="AAPL", years=3):
    print(f"Downloading {ticker} ({years} years)...")

    # Fetch data without group_by='column' to avoid unnecessary MultiIndex complexity
    df = yf.download(
        ticker,
        period=f"{years}y",
        auto_adjust=True
    )

    # Robust MultiIndex flattening if it still appears
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)

    # Keep only required columns
    required_cols = ['Open', 'High', 'Low', 'Close', 'Volume']
    df = df[required_cols]

    # Reset index to turn Date into a column
    df = df.reset_index()

    # Convert numeric columns safely
    for col in required_cols:
        df[col] = pd.to_numeric(df[col], errors='coerce')

    # Remove invalid rows
    df = df.dropna()

    # Remove zero-volume rows
    df = df[df['Volume'] > 0]

    print("Columns after cleaning:", df.columns.tolist())
    print(df.head())

    return df 

def save_data(df, path="data/stock_data.csv"):
    os.makedirs("data", exist_ok=True)
    df.to_csv(path, index=False)
    print(f"Saved to {path}")

def add_features(df):
    df = df.copy()
    
    # Extract values explicitly as Series to prevent MultiIndex or 2D dimension bleeding
    close_series = df['Close'].squeeze()
    high_series = df['High'].squeeze()
    low_series = df['Low'].squeeze()
    open_series = df['Open'].squeeze()
    vol_series = df['Volume'].squeeze()

    # Price momentum
    df['Returns']         = close_series.pct_change()
    df['Log_Returns']    = np.log(close_series / close_series.shift(1))
    df['HL_Ratio']       = (high_series - low_series) / close_series
    df['OC_Ratio']       = (close_series - open_series) / open_series
    
    # Moving averages
    df['SMA_5']          = close_series.rolling(5).mean()
    df['SMA_20']         = close_series.rolling(20).mean()
    df['EMA_12']         = close_series.ewm(span=12).mean()
    df['EMA_26']         = close_series.ewm(span=26).mean()
    
    # Fixed assignment (forces both sides to be 1D Series)
    df['Price_SMA_Ratio']= close_series / df['SMA_20'].squeeze()
    
    # RSI
    delta = close_series.diff()
    gain  = delta.where(delta > 0, 0).rolling(14).mean()
    loss  = (-delta.where(delta < 0, 0)).rolling(14).mean()
    df['RSI']            = 100 - (100 / (1 + gain / loss))
    
    # MACD
    df['MACD']           = df['EMA_12'] - df['EMA_26']
    df['MACD_Signal']    = df['MACD'].ewm(span=9).mean()
    df['MACD_Hist']      = df['MACD'] - df['MACD_Signal']
    
    # Bollinger Band width
    std20 = close_series.rolling(20).std()
    df['BB_Width']       = (4 * std20) / df['SMA_20'].squeeze()
    
    # Volume
    df['Vol_Ratio']      = vol_series / vol_series.rolling(5).mean().squeeze()
    
    # Target: 1 = price goes UP tomorrow
    df['Target']         = (close_series.shift(-1) > close_series).astype(int)
    
    # Clean up lagging window NaNs
    df = df.dropna()
    
    print(f"Shape: {df.shape} | UP ratio: {df['Target'].mean():.1%}")
    return df

if __name__ == "__main__":
    df = download_data("AAPL", years=3)
    save_data(df)
    df = add_features(df)
    print("\nTail of engineered dataset:")
    print(df.tail(3))
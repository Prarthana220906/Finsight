import yfinance as yf
import os

# Create data folder
os.makedirs("data", exist_ok=True)

# Download stock data
df = yf.download("AAPL", start="2020-01-01", end="2025-01-01")

# Save CSV
df.to_csv("data/stock_data.csv")

print("Stock data saved successfully!")
print(df.head())
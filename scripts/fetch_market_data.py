import yfinance as yf
import pandas as pd
from pathlib import Path

TICKERS = ["AAPL", "MSFT", "TSLA", "JPM", "NVDA", "META", "GOOGL", "AMZN", "BAC", "GS"]

OUTPUT_FILE = Path("data/raw/market_data.csv")
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

def fetch_market_data():
    all_data = []

    for ticker in TICKERS:
        print(f"Fetching {ticker}...")

        df = yf.Ticker(ticker).history(period="1y", interval="1d", auto_adjust=True)

        if df.empty:
            print(f"No data for {ticker}")
            continue

        df = df.reset_index()

        df = df[["Date", "Open", "High", "Low", "Close", "Volume"]]
        df["ticker"] = ticker

        all_data.append(df)

    final_df = pd.concat(all_data, ignore_index=True)
    final_df["Date"] = pd.to_datetime(final_df["Date"]).dt.date

    final_df.to_csv(OUTPUT_FILE, index=False)

    print(final_df.head())
    print("Saved clean market data")

if __name__ == "__main__":
    fetch_market_data()
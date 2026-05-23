import yfinance as yf
import pandas as pd
from pathlib import Path

TICKERS = ["AAPL", "MSFT", "TSLA", "JPM", "NVDA", "META", "GOOGL", "AMZN", "BAC", "GS"]

OUTPUT_DIR = Path("data/raw")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

def fetch_company_metadata():
    rows = []

    for ticker in TICKERS:
        print(f"Fetching metadata for {ticker}...")
        stock = yf.Ticker(ticker)
        info = stock.info

        rows.append({
            "ticker": ticker,
            "company_name": info.get("longName"),
            "sector": info.get("sector"),
            "industry": info.get("industry"),
            "market_cap": info.get("marketCap"),
            "beta": info.get("beta"),
            "trailing_pe": info.get("trailingPE"),
            "debt_to_equity": info.get("debtToEquity"),
            "total_debt": info.get("totalDebt"),
            "total_cash": info.get("totalCash"),
        })

    df = pd.DataFrame(rows)
    df.to_csv(OUTPUT_DIR / "company_metadata.csv", index=False)

    print("Saved company metadata to data/raw/company_metadata.csv")
    print(df.head())

if __name__ == "__main__":
    fetch_company_metadata()
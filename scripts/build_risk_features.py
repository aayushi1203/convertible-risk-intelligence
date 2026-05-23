import pandas as pd
from pathlib import Path

MARKET_FILE = Path("data/raw/market_data.csv")
METADATA_FILE = Path("data/raw/company_metadata.csv")
SPREAD_FILE = Path("data/raw/credit_spreads.csv")
OUTPUT_FILE = Path("data/processed/risk_features.csv")

OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

def build_risk_features():
    market = pd.read_csv(MARKET_FILE)
    metadata = pd.read_csv(METADATA_FILE)
    spreads = pd.read_csv(SPREAD_FILE)

    market["Date"] = pd.to_datetime(market["Date"])
    spreads["date"] = pd.to_datetime(spreads["date"])

    market = market.sort_values(["ticker", "Date"])
    market["Close"] = pd.to_numeric(market["Close"], errors="coerce")
    market["daily_return"] = market.groupby("ticker")["Close"].pct_change(fill_method=None)

    volatility = (
        market.groupby("ticker")["daily_return"]
        .std()
        .reset_index()
        .rename(columns={"daily_return": "volatility"})
    )

    latest_spreads = (
        spreads.sort_values("date")
        .groupby(["ticker", "maturity_years"])
        .tail(1)
    )

    avg_spread = (
        latest_spreads.groupby("ticker")["spread_bps"]
        .mean()
        .reset_index()
        .rename(columns={"spread_bps": "avg_credit_spread_bps"})
    )

    features = metadata.merge(volatility, on="ticker", how="left")
    features = features.merge(avg_spread, on="ticker", how="left")

    features["debt_to_equity"] = features["debt_to_equity"].fillna(features["debt_to_equity"].median())
    features["volatility"] = features["volatility"].fillna(features["volatility"].median())
    features["avg_credit_spread_bps"] = features["avg_credit_spread_bps"].fillna(features["avg_credit_spread_bps"].median())

    features["risk_score"] = (
        features["volatility"] * 1000
        + features["avg_credit_spread_bps"] * 0.5
        + features["debt_to_equity"] * 0.1
    )

    features["risk_bucket"] = pd.cut(
        features["risk_score"],
        bins=[-float("inf"), 100, 180, float("inf")],
        labels=["Low", "Medium", "High"]
    )

    features.to_csv(OUTPUT_FILE, index=False)

    print(f"Saved risk features to {OUTPUT_FILE}")
    print(features[["ticker", "sector", "volatility", "avg_credit_spread_bps", "debt_to_equity", "risk_score", "risk_bucket"]])

if __name__ == "__main__":
    build_risk_features()
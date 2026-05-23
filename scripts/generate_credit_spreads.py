import pandas as pd
import numpy as np
from pathlib import Path

INPUT_FILE = Path("data/raw/company_metadata.csv")
OUTPUT_FILE = Path("data/raw/credit_spreads.csv")

RATING_BASE_SPREAD = {
    "AAA": 60,
    "AA": 90,
    "A": 120,
    "BBB": 180,
    "BB": 320,
}

def assign_rating(row):
    market_cap = row.get("market_cap", 0)
    debt_to_equity = row.get("debt_to_equity", 0)

    if pd.isna(debt_to_equity):
        debt_to_equity = 100

    if market_cap > 1_000_000_000_000 and debt_to_equity < 150:
        return "AA"
    elif market_cap > 300_000_000_000 and debt_to_equity < 200:
        return "A"
    elif market_cap > 100_000_000_000:
        return "BBB"
    else:
        return "BB"

def generate_credit_spreads():
    companies = pd.read_csv(INPUT_FILE)

    rows = []
    maturities = [1, 2, 3, 5, 7, 10]
    dates = pd.date_range(end=pd.Timestamp.today(), periods=252)

    for _, company in companies.iterrows():
        rating = assign_rating(company)
        base_spread = RATING_BASE_SPREAD[rating]

        for date in dates:
            for maturity in maturities:
                noise = np.random.normal(0, 8)
                maturity_premium = maturity * 4
                spread_bps = max(20, base_spread + maturity_premium + noise)

                rows.append({
                    "date": date.date(),
                    "ticker": company["ticker"],
                    "company_name": company["company_name"],
                    "sector": company["sector"],
                    "industry": company["industry"],
                    "rating": rating,
                    "maturity_years": maturity,
                    "spread_bps": round(spread_bps, 2),
                })

    df = pd.DataFrame(rows)
    df.to_csv(OUTPUT_FILE, index=False)

    print("Saved credit spread data to data/raw/credit_spreads.csv")
    print(df.head())

if __name__ == "__main__":
    generate_credit_spreads()
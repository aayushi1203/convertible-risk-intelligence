import pandas as pd
import sqlite3
from pathlib import Path

DB_FILE = Path("data/risk_intelligence.db")

FILES_TO_TABLES = {
    "data/raw/market_data.csv": "market_data",
    "data/raw/company_metadata.csv": "company_metadata",
    "data/raw/credit_spreads.csv": "credit_spreads",
    "data/raw/news_data.csv": "news_data",
    "data/processed/risk_features.csv": "risk_features",
    "data/processed/news_risk_scores.csv": "news_risk_scores",
}

def load_to_sqlite():
    conn = sqlite3.connect(DB_FILE)

    for file_path, table_name in FILES_TO_TABLES.items():
        path = Path(file_path)

        if not path.exists():
            print(f"Skipping missing file: {file_path}")
            continue

        print(f"Loading {file_path} into table: {table_name}")
        df = pd.read_csv(path)
        df.to_sql(table_name, conn, if_exists="replace", index=False)

    conn.close()
    print(f"Saved database to {DB_FILE}")

if __name__ == "__main__":
    load_to_sqlite()
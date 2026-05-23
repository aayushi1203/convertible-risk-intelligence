import requests
import pandas as pd
from pathlib import Path
from datetime import datetime, timedelta
import time

TICKERS_TO_COMPANIES = {
    "AAPL": "Apple",
    "MSFT": "Microsoft",
    "TSLA": "Tesla",
    "JPM": "JPMorgan",
    "NVDA": "Nvidia",
    "META": "Meta",
    "GOOGL": "Google",
    "AMZN": "Amazon",
    "BAC": "Bank of America",
    "GS": "Goldman Sachs",
}

OUTPUT_FILE = Path("data/raw/news_data.csv")
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

def fetch_gdelt_news(company_name, ticker):
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=7)

    url = "https://api.gdeltproject.org/api/v2/doc/doc"

    params = {
        "query": f'"{company_name}" sourceCountry:US',
        "mode": "ArtList",
        "format": "json",
        "maxrecords": 10,
        "sort": "HybridRel",
        "startdatetime": start_date.strftime("%Y%m%d%H%M%S"),
        "enddatetime": end_date.strftime("%Y%m%d%H%M%S"),
        "format": "json",
        "maxrecords": 10,
        "sort": "HybridRel",
    }

    headers = {
        "User-Agent": "convertible-risk-intelligence-project/1.0"
    }

    try:
        response = requests.get(url, params=params, headers=headers, timeout=20)

        if response.status_code == 429:
            print(f"Rate limited for {ticker}. Skipping for now.")
            return []

        if response.status_code != 200:
            print(f"Failed for {ticker}: {response.status_code}")
            return []

        try:
            data = response.json()
        except ValueError:
            print(f"Bad JSON for {ticker}. Skipping.")
            return []

        articles = data.get("articles", [])

        articles = [
            article for article in articles
            if article.get("language") == "English"
        ]

        rows = []

        for article in articles:
            rows.append({
                "ticker": ticker,
                "company_name": company_name,
                "title": article.get("title"),
                "url": article.get("url"),
                "source": article.get("sourceCountry"),
                "published_date": article.get("seendate"),
                "domain": article.get("domain"),
                "language": article.get("language"),
            })

        return rows
        
    except requests.exceptions.RequestException as e:
        print(f"Request error for {ticker}: {e}")
        return []

def fetch_all_news():
    all_rows = []

    for ticker, company in TICKERS_TO_COMPANIES.items():
        print(f"Fetching news for {ticker} - {company}")
        rows = fetch_gdelt_news(company, ticker)
        all_rows.extend(rows)

        time.sleep(5)

    df = pd.DataFrame(all_rows)
    df.to_csv(OUTPUT_FILE, index=False)

    print(f"Saved news data to {OUTPUT_FILE}")
    print(df.head())

if __name__ == "__main__":
    fetch_all_news()
import pandas as pd
from pathlib import Path

INPUT_FILE = Path("data/raw/news_data.csv")
OUTPUT_FILE = Path("data/processed/news_risk_scores.csv")

HIGH_RISK_WORDS = [
    "bankruptcy", "default", "fraud", "lawsuit", "downgrade",
    "debt", "loss", "layoff", "investigation", "crisis",
    "misses", "decline", "warning","scam", "scams", "phishing", "lost", "flaws", "zero-day", "blew it"
]

MEDIUM_RISK_WORDS = [
    "risk", "concern", "pressure", "slowdown", "uncertainty",
    "weak", "volatile", "cost", "regulation"
]

LOW_RISK_WORDS = [
    "growth", "profit", "beats", "record", "strong",
    "upgrade", "expansion", "partnership", "gain"
]

def score_headline(title):
    if pd.isna(title):
        return 0, "Unknown"

    title = title.lower()

    score = 0

    for word in HIGH_RISK_WORDS:
        if word in title:
            score += 3

    for word in MEDIUM_RISK_WORDS:
        if word in title:
            score += 2

    for word in LOW_RISK_WORDS:
        if word in title:
            score -= 1

    if score >= 3:
        bucket = "High"
    elif score >= 1:
        bucket = "Medium"
    else:
        bucket = "Low"

    return score, bucket

def main():
    df = pd.read_csv(INPUT_FILE)

    df[["news_risk_score", "news_risk_bucket"]] = df["title"].apply(
        lambda x: pd.Series(score_headline(x))
    )

    df.to_csv(OUTPUT_FILE, index=False)

    print(f"Saved news risk scores to {OUTPUT_FILE}")
    print(df[["ticker", "title", "news_risk_score", "news_risk_bucket"]].head(20))

if __name__ == "__main__":
    main()
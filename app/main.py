from fastapi import FastAPI
import sqlite3
import pandas as pd

app = FastAPI(
    title="Convertible Risk Intelligence API",
    description="Financial risk analytics and synthetic credit surface API",
    version="1.0"
)

DB_PATH = "data/risk_intelligence.db"

@app.get("/")
def root():
    return {
        "message": "Convertible Risk Intelligence API is running"
    }

@app.get("/companies")
def get_companies():
    conn = sqlite3.connect(DB_PATH)

    query = """
    SELECT
        ticker,
        company_name,
        sector,
        industry,
        market_cap
    FROM company_metadata
    """

    df = pd.read_sql(query, conn)
    conn.close()

    return df.to_dict(orient="records")

@app.get("/risk-scores")
def get_risk_scores():
    conn = sqlite3.connect(DB_PATH)

    query = """
    SELECT
        ticker,
        sector,
        volatility,
        avg_credit_spread_bps,
        debt_to_equity,
        risk_score,
        risk_bucket
    FROM risk_features
    ORDER BY risk_score DESC
    """

    df = pd.read_sql(query, conn)
    conn.close()

    return df.to_dict(orient="records")

@app.get("/credit-spreads/{ticker}")
def get_credit_spreads(ticker: str):
    conn = sqlite3.connect(DB_PATH)

    query = f"""
    SELECT
        date,
        ticker,
        maturity_years,
        spread_bps,
        rating
    FROM credit_spreads
    WHERE ticker = '{ticker.upper()}'
    ORDER BY date DESC
    LIMIT 50
    """

    df = pd.read_sql(query, conn)
    conn.close()

    return df.to_dict(orient="records")

@app.get("/risk-profile/{ticker}")
def get_risk_profile(ticker: str):
    conn = sqlite3.connect(DB_PATH)

    query = f"""
    SELECT *
    FROM risk_features
    WHERE ticker = '{ticker.upper()}'
    """

    df = pd.read_sql(query, conn)
    conn.close()

    if df.empty:
        return {"error": f"No risk profile found for {ticker.upper()}"}

    row = df.iloc[0].to_dict()

    drivers = []

    if row["volatility"] > 0.03:
        drivers.append("High stock price volatility")

    if row["avg_credit_spread_bps"] > 200:
        drivers.append("Wide average credit spread")

    if row["debt_to_equity"] > 150:
        drivers.append("Elevated debt-to-equity ratio")

    if not drivers:
        drivers.append("No major risk driver detected")

    row["top_risk_drivers"] = drivers

    return row

@app.get("/portfolio-risk")
def get_portfolio_risk(tickers: str):
    ticker_list = [t.strip().upper() for t in tickers.split(",")]

    placeholders = ",".join(["?"] * len(ticker_list))

    conn = sqlite3.connect(DB_PATH)

    query = f"""
    SELECT
        ticker,
        sector,
        volatility,
        avg_credit_spread_bps,
        debt_to_equity,
        risk_score,
        risk_bucket
    FROM risk_features
    WHERE ticker IN ({placeholders})
    """

    df = pd.read_sql(query, conn, params=ticker_list)
    conn.close()

    if df.empty:
        return {"error": "No matching tickers found"}

    riskiest = df.sort_values("risk_score", ascending=False).iloc[0]

    return {
        "tickers": ticker_list,
        "portfolio_size": len(df),
        "average_risk_score": round(df["risk_score"].mean(), 2),
        "highest_risk_ticker": riskiest["ticker"],
        "highest_risk_score": round(riskiest["risk_score"], 2),
        "risk_bucket_counts": df["risk_bucket"].value_counts().to_dict(),
        "companies": df.to_dict(orient="records")
    }

@app.get("/news-risk/{ticker}")
def get_news_risk(ticker: str):
    conn = sqlite3.connect(DB_PATH)

    query = f"""
    SELECT
        ticker,
        title,
        source,
        published_date,
        news_risk_score,
        news_risk_bucket
    FROM news_risk_scores
    WHERE ticker = '{ticker.upper()}'
    ORDER BY news_risk_score DESC
    LIMIT 20
    """

    df = pd.read_sql(query, conn)
    conn.close()

    if df.empty:
        return {"error": f"No news found for {ticker.upper()}"}

    return {
        "ticker": ticker.upper(),
        "headline_count": len(df),
        "average_news_risk": round(df["news_risk_score"].mean(), 2),
        "highest_risk_level": df["news_risk_bucket"].iloc[0],
        "articles": df.to_dict(orient="records")
    }

@app.get("/full-risk-report/{ticker}")
def get_full_risk_report(ticker: str):
    ticker = ticker.upper()
    conn = sqlite3.connect(DB_PATH)

    risk_query = """
    SELECT *
    FROM risk_features
    WHERE ticker = ?
    """

    news_query = """
    SELECT
        title,
        published_date,
        news_risk_score,
        news_risk_bucket
    FROM news_risk_scores
    WHERE ticker = ?
    ORDER BY news_risk_score DESC
    LIMIT 5
    """

    risk_df = pd.read_sql(risk_query, conn, params=[ticker])
    news_df = pd.read_sql(news_query, conn, params=[ticker])
    conn.close()

    if risk_df.empty:
        return {"error": f"No risk data found for {ticker}"}

    risk = risk_df.iloc[0].to_dict()

    avg_news_risk = 0
    if not news_df.empty:
        avg_news_risk = news_df["news_risk_score"].mean()

    combined_score = risk["risk_score"] + (avg_news_risk * 5)

    if combined_score >= 180:
        final_bucket = "High"
    elif combined_score >= 100:
        final_bucket = "Medium"
    else:
        final_bucket = "Low"

    return {
        "ticker": ticker,
        "company_name": risk.get("company_name"),
        "sector": risk.get("sector"),
        "market_credit_risk": {
            "risk_score": round(risk["risk_score"], 2),
            "risk_bucket": risk["risk_bucket"],
            "volatility": risk["volatility"],
            "avg_credit_spread_bps": risk["avg_credit_spread_bps"],
            "debt_to_equity": risk["debt_to_equity"],
        },
        "news_risk": {
            "average_news_risk": round(avg_news_risk, 2),
            "top_headlines": news_df.to_dict(orient="records")
        },
        "combined_risk": {
            "combined_score": round(combined_score, 2),
            "combined_bucket": final_bucket
        }
    }
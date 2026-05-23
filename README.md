# Convertible Risk Intelligence Platform

A financial risk analytics platform that combines:

- Market risk analysis
- Synthetic credit spread surfaces
- Portfolio risk analytics
- NLP-based news risk scoring
- FastAPI backend
- Streamlit dashboard

## Features

### Risk Analytics
- Company-level risk scoring
- Portfolio risk aggregation
- Synthetic credit spread curves
- Volatility analysis
- Debt and leverage metrics

### NLP News Intelligence
- Headline risk classification
- News-based risk scoring
- Combined market + news risk reports

### API Endpoints
- `/risk-scores`
- `/risk-profile/{ticker}`
- `/credit-spreads/{ticker}`
- `/portfolio-risk`
- `/news-risk/{ticker}`
- `/full-risk-report/{ticker}`

### Dashboard
Interactive Streamlit dashboard with:
- Risk leaderboard
- Portfolio analytics
- Credit spread visualizations
- News risk intelligence

## Tech Stack

- Python
- FastAPI
- Streamlit
- SQLite
- pandas
- Plotly
- yfinance

## Run Locally

### Start API

```bash
uvicorn app.main:app --reload

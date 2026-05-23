import requests
import pandas as pd
import streamlit as st
import plotly.express as px

API_BASE = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="Convertible Risk Intelligence",
    layout="wide"
)

st.title("Convertible Risk Intelligence Dashboard")
st.caption("Market risk, synthetic credit spreads, portfolio analytics, and news risk scoring")

@st.cache_data
def get_json(endpoint):
    response = requests.get(f"{API_BASE}{endpoint}")
    response.raise_for_status()
    return response.json()

risk_data = get_json("/risk-scores")
risk_df = pd.DataFrame(risk_data)

col1, col2, col3 = st.columns(3)

col1.metric("Companies Covered", len(risk_df))
col2.metric("Highest Risk Ticker", risk_df.iloc[0]["ticker"])
col3.metric("Highest Risk Score", round(risk_df.iloc[0]["risk_score"], 2))

st.subheader("Risk Leaderboard")
st.dataframe(risk_df, use_container_width=True)

fig = px.bar(
    risk_df,
    x="ticker",
    y="risk_score",
    color="risk_bucket",
    title="Company Risk Scores"
)
st.plotly_chart(fig, use_container_width=True)

st.subheader("Company Deep Dive")

ticker = st.selectbox(
    "Choose a ticker",
    risk_df["ticker"].tolist()
)

report = get_json(f"/full-risk-report/{ticker}")

left, right = st.columns(2)

with left:
    st.markdown("### Market & Credit Risk")
    st.metric("Risk Score", report["market_credit_risk"]["risk_score"])
    st.metric("Risk Bucket", report["market_credit_risk"]["risk_bucket"])
    st.metric("Volatility", round(report["market_credit_risk"]["volatility"], 4))
    st.metric("Avg Credit Spread (bps)", report["market_credit_risk"]["avg_credit_spread_bps"])

with right:
    st.markdown("### News Risk")
    st.metric("Average News Risk", report["news_risk"]["average_news_risk"])
    st.metric("Combined Score", report["combined_risk"]["combined_score"])
    st.metric("Combined Bucket", report["combined_risk"]["combined_bucket"])

st.subheader("Credit Spread Curve")

spreads = get_json(f"/credit-spreads/{ticker}")
spread_df = pd.DataFrame(spreads)

fig2 = px.line(
    spread_df,
    x="maturity_years",
    y="spread_bps",
    color="date",
    title=f"{ticker} Synthetic Credit Spread Curve"
)
st.plotly_chart(fig2, use_container_width=True)

st.subheader("Top News Headlines")

headlines = report["news_risk"]["top_headlines"]

if not headlines:
    st.info("No news headlines available for this ticker.")
else:
    for article in headlines:
        risk_color = {
            "High": "red",
            "Medium": "orange",
            "Low": "green"
        }.get(article["news_risk_bucket"], "gray")

        st.markdown(
            f"""
            <div style="
                padding:15px;
                border-radius:12px;
                margin-bottom:12px;
                background-color:#111827;
                border-left:6px solid {risk_color};
            ">
                <h4 style="margin:0;">{article['title']}</h4>
                <p style="margin:4px 0;">
                    Risk Level: <b>{article['news_risk_bucket']}</b>
                </p>
                <p style="margin:4px 0;">
                    Risk Score: {article['news_risk_score']}
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )
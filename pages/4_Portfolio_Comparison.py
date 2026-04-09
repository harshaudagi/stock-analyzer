import streamlit as st
import pandas as pd
from components.sidebar import inject_css, get_stock_data
from components.charts import (plot_portfolio_comparison, plot_correlation_heatmap,
                                plot_risk_return)
from analysis.risk import calculate_all_risk_metrics
from data.fetcher import POPULAR_INDIAN_STOCKS, PERIODS

st.set_page_config(page_title="Portfolio Comparison | StockInsight", page_icon="📁", layout="wide")
inject_css()

st.markdown('<div class="page-header">📁 Portfolio Comparison</div>', unsafe_allow_html=True)
st.markdown('<div class="page-sub">Compare multiple Indian stocks — Returns, Correlation & Risk/Return</div>',
            unsafe_allow_html=True)

# Sidebar controls
with st.sidebar:
    st.markdown("## 📁 Portfolio Settings")
    st.divider()
    all_names = list(POPULAR_INDIAN_STOCKS.keys())
    selected_names = st.multiselect(
        "Select Stocks (max 5)",
        all_names,
        default=["Reliance Industries", "TCS", "Infosys", "HDFC Bank"],
        max_selections=5,
    )
    period_label = st.selectbox("Time Period", list(PERIODS.keys()),
                                index=list(PERIODS.keys()).index("1 Year"))
    period = PERIODS[period_label]

if not selected_names:
    st.warning("👈 Please select at least 2 stocks from the sidebar.")
    st.stop()

tickers = [POPULAR_INDIAN_STOCKS[n] for n in selected_names]

# Fetch all data
price_data = {}
with st.spinner("Fetching data for all selected stocks..."):
    for ticker in tickers:
        df = get_stock_data(ticker, period)
        if not df.empty:
            price_data[ticker] = df

if len(price_data) < 2:
    st.error("❌ Could not fetch data for enough stocks. Please try again.")
    st.stop()

# Build close price DataFrame
close_df = pd.DataFrame({t: d["Close"] for t, d in price_data.items()})
close_df = close_df.dropna()

# Normalised comparison (base = 100)
norm_df = (close_df / close_df.iloc[0]) * 100

st.markdown("### 📈 Normalised Price Comparison (Base = 100)")
st.plotly_chart(plot_portfolio_comparison(norm_df), use_container_width=True)
st.divider()

# Risk/Return table
st.markdown("### 📊 Risk & Return Summary")
summary_rows = []
ann_returns, ann_vols = [], []
for ticker, df in price_data.items():
    m = calculate_all_risk_metrics(df)
    summary_rows.append({
        "Ticker": ticker,
        "Annual Return (%)": m["annual_return"],
        "Annual Volatility (%)": m["annual_volatility"],
        "Sharpe Ratio": m["sharpe_ratio"],
        "Max Drawdown (%)": m["max_drawdown"],
        "VaR 95% (%)": m["var_95"],
    })
    ann_returns.append(m["annual_return"])
    ann_vols.append(m["annual_volatility"])

summary_df = pd.DataFrame(summary_rows).set_index("Ticker")

def highlight_best(s):
    if s.name in ["Annual Return (%)", "Sharpe Ratio"]:
        best = s.max()
        return ["background-color: rgba(0,212,170,0.2)" if v == best else "" for v in s]
    elif s.name in ["Annual Volatility (%)", "Max Drawdown (%)", "VaR 95% (%)"]:
        best = s.max()
        return ["background-color: rgba(255,75,75,0.2)" if v == best else "" for v in s]
    return ["" for _ in s]

st.dataframe(summary_df.style.apply(highlight_best).format("{:.2f}"), use_container_width=True)
st.divider()

# Correlation heatmap
st.markdown("### 🔗 Correlation Heatmap")
returns_df = close_df.pct_change().dropna()
corr = returns_df.corr()
st.plotly_chart(plot_correlation_heatmap(corr), use_container_width=True)
st.caption("Green = highly correlated, Red = negatively correlated. Diversify with low-correlation stocks.")
st.divider()

# Risk vs Return scatter
st.markdown("### 🎯 Risk vs Return")
st.plotly_chart(plot_risk_return(tickers, ann_returns, ann_vols), use_container_width=True)
st.caption("Top-left quadrant = best (high return, low risk). Bottom-right = worst.")

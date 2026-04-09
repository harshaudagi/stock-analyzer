import streamlit as st
from components.sidebar import render_sidebar, get_stock_data, inject_css, metric_card
from components.charts import (plot_returns_distribution, plot_drawdown,
                                plot_rolling_volatility)
from analysis.risk import calculate_all_risk_metrics

st.set_page_config(page_title="Risk Analysis | StockInsight", page_icon="⚠️", layout="wide")
inject_css()
ticker, period = render_sidebar()

st.markdown('<div class="page-header">⚠️ Risk Analysis</div>', unsafe_allow_html=True)
st.markdown(f'<div class="page-sub">Sharpe Ratio · VaR · Max Drawdown · Volatility for <b>{ticker}</b></div>',
            unsafe_allow_html=True)

with st.spinner("Computing risk metrics..."):
    df = get_stock_data(ticker, period)

if df.empty:
    st.error(f"❌ No data for {ticker}.")
    st.stop()

metrics = calculate_all_risk_metrics(df)

# Key risk metrics cards
st.markdown("### 📊 Key Risk Metrics")
c1, c2, c3, c4 = st.columns(4)
with c1:
    sr = metrics["sharpe_ratio"]
    metric_card("Sharpe Ratio", f"{sr:.3f}",
                "Good (>1)" if sr > 1 else "Fair (0–1)" if sr > 0 else "Poor (<0)",
                sr > 0)
with c2:
    var = metrics["var_95"]
    metric_card("VaR 95% (Daily)", f"{var:.2f}%",
                "Max expected 1-day loss", False)
with c3:
    mdd = metrics["max_drawdown"]
    metric_card("Max Drawdown", f"{mdd:.2f}%",
                f"On {str(metrics['max_dd_date'])[:10]}", False)
with c4:
    vol = metrics["annual_volatility"]
    metric_card("Annual Volatility", f"{vol:.2f}%",
                "Annualised std dev", vol < 30)

st.divider()

c1, c2, c3, c4 = st.columns(4)
with c1:
    metric_card("Annual Return", f"{metrics['annual_return']:.2f}%",
                "", metrics["annual_return"] > 0)
with c2:
    metric_card("Sortino Ratio", f"{metrics['sortino_ratio']:.3f}",
                "Downside risk adjusted", metrics["sortino_ratio"] > 0)
with c3:
    daily_r = metrics["daily_returns"]
    metric_card("Best Day", f"{daily_r.max()*100:.2f}%", "", True)
with c4:
    metric_card("Worst Day", f"{daily_r.min()*100:.2f}%", "", False)

st.divider()

# Risk Interpretation
sr_val = metrics["sharpe_ratio"]
if sr_val > 2:
    risk_label, risk_color = "🟢 Excellent", "green"
elif sr_val > 1:
    risk_label, risk_color = "🟢 Good", "green"
elif sr_val > 0:
    risk_label, risk_color = "🟡 Fair", "yellow"
else:
    risk_label, risk_color = "🔴 Poor", "red"

st.markdown(f"**Overall Risk Rating:** {risk_label} (Sharpe: {sr_val:.2f})")
st.divider()

# Charts
tab1, tab2, tab3 = st.tabs(["📊 Returns Distribution", "📉 Drawdown Chart", "📈 Rolling Volatility"])

with tab1:
    st.plotly_chart(plot_returns_distribution(daily_r, ticker), use_container_width=True)
    c1, c2, c3 = st.columns(3)
    c1.metric("Mean Daily Return", f"{daily_r.mean()*100:.3f}%")
    c2.metric("Daily Std Dev", f"{daily_r.std()*100:.3f}%")
    c3.metric("Skewness", f"{daily_r.skew():.3f}")

with tab2:
    dd_series = metrics["drawdown_series"]
    st.plotly_chart(plot_drawdown(dd_series, ticker), use_container_width=True)
    st.caption(f"Maximum Drawdown of **{mdd:.2f}%** occurred on **{str(metrics['max_dd_date'])[:10]}**")

with tab3:
    vol_series = metrics["rolling_volatility"].dropna()
    st.plotly_chart(plot_rolling_volatility(vol_series, ticker), use_container_width=True)
    st.caption("30-day rolling annualised volatility — higher = more risk.")

st.divider()
st.markdown("""
**📚 Glossary**
- **Sharpe Ratio**: Risk-adjusted return. Benchmark: India 10Y Bond ~6.5%.
- **VaR 95%**: On 95% of trading days, the loss should not exceed this value.  
- **Max Drawdown**: Largest peak-to-trough decline in the selected period.
- **Sortino Ratio**: Like Sharpe, but only penalises downside volatility.
""")

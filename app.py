import streamlit as st
from components.sidebar import render_sidebar, get_stock_data, inject_css, metric_card
from components.charts import plot_candlestick
from data.fetcher import fetch_stock_info, format_market_cap

st.set_page_config(
    page_title="StockInsight India",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_css()
ticker, period = render_sidebar()

st.markdown('<div class="page-header">📊 Market Overview</div>', unsafe_allow_html=True)
st.markdown(f'<div class="page-sub">Live data for <b>{ticker}</b> — Indian NSE Markets</div>',
            unsafe_allow_html=True)

with st.spinner(f"Fetching data for {ticker}..."):
    df = get_stock_data(ticker, period)

if df.empty:
    st.error(f"❌ Could not fetch data for **{ticker}**. Please check the ticker symbol.")
    st.info("💡 Indian stocks use `.NS` suffix. Example: `RELIANCE.NS`, `TCS.NS`, `INFY.NS`")
    st.stop()

# Key metrics row
last_price = df["Close"].iloc[-1]
prev_price = df["Close"].iloc[-2] if len(df) > 1 else last_price
day_chg = last_price - prev_price
day_pct = (day_chg / prev_price) * 100 if prev_price != 0 else 0
high_52 = df["High"].max()
low_52 = df["Low"].min()
avg_vol = int(df["Volume"].mean())

col1, col2, col3, col4 = st.columns(4)
with col1:
    metric_card("Current Price", f"₹{last_price:,.2f}",
                f"{'▲' if day_chg >= 0 else '▼'} ₹{abs(day_chg):.2f} ({day_pct:+.2f}%)",
                day_chg >= 0)
with col2:
    metric_card("Period High", f"₹{high_52:,.2f}", f"52W High in range", True)
with col3:
    metric_card("Period Low", f"₹{low_52:,.2f}", f"52W Low in range", True)
with col4:
    metric_card("Avg Daily Volume", f"{avg_vol:,}")

st.divider()

# Candlestick chart
st.plotly_chart(plot_candlestick(df, ticker), use_container_width=True)

st.divider()

# Company info
with st.spinner("Loading company info..."):
    info = fetch_stock_info(ticker)

if info:
    st.markdown("### 🏢 Company Information")
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f"**Company**\n\n{info.get('name', 'N/A')}")
        st.markdown(f"**Sector**\n\n{info.get('sector', 'N/A')}")
    with c2:
        mc = info.get("market_cap", 0)
        st.markdown(f"**Market Cap**\n\n{format_market_cap(mc) if mc else 'N/A'}")
        st.markdown(f"**Industry**\n\n{info.get('industry', 'N/A')}")
    with c3:
        pe = info.get("pe_ratio", 0)
        st.markdown(f"**P/E Ratio**\n\n{pe:.2f}" if pe else "**P/E Ratio**\n\nN/A")
        beta = info.get("beta", 0)
        st.markdown(f"**Beta**\n\n{beta:.2f}" if beta else "**Beta**\n\nN/A")
    with c4:
        dy = info.get("dividend_yield", 0)
        st.markdown(f"**Dividend Yield**\n\n{dy*100:.2f}%" if dy else "**Dividend Yield**\n\nN/A")
        eps = info.get("eps", 0)
        st.markdown(f"**EPS**\n\n₹{eps:.2f}" if eps else "**EPS**\n\nN/A")

    if info.get("description") and info["description"] != "N/A":
        with st.expander("📖 About the Company"):
            st.write(info["description"])
            if info.get("website") and info["website"] != "N/A":
                st.markdown(f"🌐 [Visit Website]({info['website']})")

st.divider()
st.caption("📌 Navigate to other pages using the sidebar for Technical Analysis, Risk Analysis, ML Predictor & Portfolio Comparison.")

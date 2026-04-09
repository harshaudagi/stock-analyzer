import streamlit as st
import pandas as pd
from components.sidebar import render_sidebar, get_stock_data, inject_css, signal_badge
from components.charts import plot_moving_averages, plot_rsi, plot_bollinger, plot_macd
from analysis.technical import generate_signals

st.set_page_config(page_title="Technical Analysis | StockInsight", page_icon="📈", layout="wide")
inject_css()
ticker, period = render_sidebar()

st.markdown('<div class="page-header">📈 Technical Analysis</div>', unsafe_allow_html=True)
st.markdown(f'<div class="page-sub">Moving Averages · RSI · Bollinger Bands · MACD for <b>{ticker}</b></div>',
            unsafe_allow_html=True)

with st.spinner("Loading technical indicators..."):
    df = get_stock_data(ticker, period)

if df.empty:
    st.error(f"❌ No data for {ticker}. Check the ticker and try again.")
    st.stop()

# Signal Summary
signals = generate_signals(df)
if signals:
    st.markdown("### 🎯 Signal Summary")
    cols = st.columns(len(signals))
    for col, (indicator, signal, color, value) in zip(cols, signals):
        with col:
            st.markdown(f"**{indicator}**")
            signal_badge(signal, color)
            st.caption(f"Value: {value}")
    st.divider()

# Overall recommendation
buy_count = sum(1 for _, s, c, _ in signals if c == "green")
sell_count = sum(1 for _, s, c, _ in signals if c == "red")
total = len(signals)
if total > 0:
    if buy_count > sell_count:
        overall = f"🟢 **BUY** — {buy_count}/{total} indicators bullish"
        color = "green"
    elif sell_count > buy_count:
        overall = f"🔴 **SELL** — {sell_count}/{total} indicators bearish"
        color = "red"
    else:
        overall = f"🟡 **NEUTRAL** — Mixed signals"
        color = "yellow"
    st.markdown(f"**Overall Recommendation:** {overall}")
    st.divider()

# Charts
tab1, tab2, tab3, tab4 = st.tabs(["📊 Moving Averages", "📉 RSI", "〰️ Bollinger Bands", "📶 MACD"])

with tab1:
    st.plotly_chart(plot_moving_averages(df, ticker), use_container_width=True)
    st.info("**SMA 20** (fast) crossing above **SMA 50** (slow) = Golden Cross (bullish). "
            "**EMA 20** reacts faster to recent price changes.")

with tab2:
    st.plotly_chart(plot_rsi(df), use_container_width=True)
    last_rsi = df["RSI"].iloc[-1] if "RSI" in df.columns else 0
    c1, c2, c3 = st.columns(3)
    c1.metric("Current RSI", f"{last_rsi:.1f}")
    c2.metric("Overbought Threshold", "70")
    c3.metric("Oversold Threshold", "30")
    st.info("RSI **> 70** → Overbought (potential SELL). RSI **< 30** → Oversold (potential BUY).")

with tab3:
    st.plotly_chart(plot_bollinger(df, ticker), use_container_width=True)
    if "BB_Pct" in df.columns:
        bp = df["BB_Pct"].iloc[-1]
        bb_w = ((df["BB_Upper"] - df["BB_Lower"]) / df["BB_Middle"] * 100).iloc[-1]
        c1, c2 = st.columns(2)
        c1.metric("%B (Band Position)", f"{bp:.2%}", "0=Lower, 1=Upper")
        c2.metric("Band Width", f"{bb_w:.1f}%", "Higher = More volatile")
    st.info("Price near **Lower Band** = Buy zone. Price near **Upper Band** = Sell zone.")

with tab4:
    st.plotly_chart(plot_macd(df), use_container_width=True)
    if "MACD" in df.columns:
        c1, c2, c3 = st.columns(3)
        c1.metric("MACD", f"{df['MACD'].iloc[-1]:.3f}")
        c2.metric("Signal", f"{df['MACD_Signal'].iloc[-1]:.3f}")
        c3.metric("Histogram", f"{df['MACD_Hist'].iloc[-1]:.3f}")
    st.info("MACD crossing **above** Signal Line = Bullish. MACD crossing **below** = Bearish.")

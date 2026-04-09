import streamlit as st
from data.fetcher import POPULAR_INDIAN_STOCKS, PERIODS, normalize_ticker
from data.fetcher import fetch_stock_data
from data.database import save_to_cache, load_from_cache
from analysis.technical import calculate_all_indicators


def render_sidebar():
    with st.sidebar:
        st.markdown(
            "<h2 style='color:#00D4AA;margin-bottom:4px'>📈 StockInsight India</h2>"
            "<p style='color:#8899AA;font-size:13px;margin-top:0'>NSE Stock Analyser</p>",
            unsafe_allow_html=True,
        )
        st.divider()
        st.markdown("**Quick Pick**")
        names = list(POPULAR_INDIAN_STOCKS.keys())
        selected = st.selectbox("Popular Stocks", names, label_visibility="collapsed")
        default_ticker = POPULAR_INDIAN_STOCKS[selected]

        st.markdown("**Or Enter Custom Ticker**")
        ticker_raw = st.text_input(
            "NSE Ticker", value=default_ticker,
            placeholder="e.g. RELIANCE.NS", label_visibility="collapsed",
        )
        ticker = normalize_ticker(ticker_raw)

        st.markdown("**Time Period**")
        period_labels = list(PERIODS.keys())
        period_idx = period_labels.index("1 Year") if "1 Year" in period_labels else 3
        period_label = st.selectbox("Period", period_labels,
                                    index=period_idx, label_visibility="collapsed")
        period = PERIODS[period_label]

        st.divider()
        st.caption("Data via Yahoo Finance · Cached 4h")
        st.caption("🇮🇳 Indian Markets (NSE)")

    return ticker, period


@st.cache_data(ttl=14400, show_spinner=False)
def get_stock_data(ticker: str, period: str):
    df = load_from_cache(ticker, period)
    if df.empty:
        df = fetch_stock_data(ticker, period)
        if not df.empty:
            save_to_cache(ticker, period, df)
    if not df.empty:
        df = calculate_all_indicators(df)
    return df


CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
* { font-family: 'Inter', sans-serif !important; }
.metric-card {
    background: linear-gradient(135deg, #131929 0%, #0F1622 100%);
    border: 1px solid #1E2A3A;
    border-radius: 12px;
    padding: 18px 20px;
    margin-bottom: 10px;
    transition: border-color 0.3s ease;
}
.metric-card:hover { border-color: #00D4AA; }
.metric-label { color: #8899AA; font-size: 12px; font-weight: 500; text-transform: uppercase; letter-spacing: 0.08em; margin-bottom: 6px; }
.metric-value { color: #E8EDF5; font-size: 26px; font-weight: 700; margin-bottom: 2px; }
.metric-delta-pos { color: #00D4AA; font-size: 13px; font-weight: 500; }
.metric-delta-neg { color: #FF4B4B; font-size: 13px; font-weight: 500; }
.signal-green { background: rgba(0,212,170,0.15); color: #00D4AA; border: 1px solid rgba(0,212,170,0.4); border-radius: 8px; padding: 4px 12px; font-size: 13px; font-weight: 600; }
.signal-red { background: rgba(255,75,75,0.15); color: #FF4B4B; border: 1px solid rgba(255,75,75,0.4); border-radius: 8px; padding: 4px 12px; font-size: 13px; font-weight: 600; }
.signal-yellow { background: rgba(255,215,0,0.15); color: #FFD700; border: 1px solid rgba(255,215,0,0.4); border-radius: 8px; padding: 4px 12px; font-size: 13px; font-weight: 600; }
.page-header { font-size: 28px; font-weight: 700; color: #E8EDF5; margin-bottom: 4px; }
.page-sub { color: #8899AA; font-size: 14px; margin-bottom: 24px; }
.stPlotlyChart { border-radius: 12px; overflow: hidden; }
</style>
"""


def inject_css():
    st.markdown(CSS, unsafe_allow_html=True)


def metric_card(label: str, value: str, delta: str = "", delta_positive: bool = True):
    delta_class = "metric-delta-pos" if delta_positive else "metric-delta-neg"
    delta_html = f'<div class="{delta_class}">{delta}</div>' if delta else ""
    st.markdown(
        f"""<div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
            {delta_html}
        </div>""",
        unsafe_allow_html=True,
    )


def signal_badge(signal: str, color: str):
    cls = f"signal-{color}"
    st.markdown(f'<span class="{cls}">{signal}</span>', unsafe_allow_html=True)

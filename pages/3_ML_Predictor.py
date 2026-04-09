import streamlit as st
import pandas as pd
from components.sidebar import render_sidebar, get_stock_data, inject_css, metric_card
from components.charts import plot_feature_importance
from analysis.ml_model import train_model, predict_trend, model_exists
from data.fetcher import fetch_stock_data, normalize_ticker
from data.database import save_to_cache, load_from_cache
from analysis.technical import calculate_all_indicators

st.set_page_config(page_title="ML Predictor | StockInsight", page_icon="🤖", layout="wide")
inject_css()
ticker, period = render_sidebar()

st.markdown('<div class="page-header">🤖 ML Price Trend Predictor</div>', unsafe_allow_html=True)
st.markdown(f'<div class="page-sub">RandomForest classifier predicting next-day trend for <b>{ticker}</b></div>',
            unsafe_allow_html=True)

# Always use 2Y data for better training quality
TRAIN_PERIOD = "2y"


def load_2y_data(t):
    df = load_from_cache(t, TRAIN_PERIOD)
    if df.empty:
        df = fetch_stock_data(t, TRAIN_PERIOD)
        if not df.empty:
            save_to_cache(t, TRAIN_PERIOD, df)
    if not df.empty:
        df = calculate_all_indicators(df)
    return df


with st.spinner("Loading 2-year training data..."):
    df_train = load_2y_data(ticker)

if df_train.empty:
    st.error(f"❌ No data for {ticker}.")
    st.stop()

st.info(f"📅 Training on **{len(df_train)} days** of data (2 years). Prediction is for **next trading day**.")

col_train, col_info = st.columns([1, 2])

with col_train:
    st.markdown("### 🎯 Model Controls")
    if model_exists():
        st.success("✅ Saved model found. Ready to predict!")
    else:
        st.warning("⚠️ No saved model. Please train the model first.")

    train_btn = st.button("🔄 Train / Retrain Model", type="primary", use_container_width=True)
    predict_btn = st.button("🔮 Predict Next Day Trend", use_container_width=True)

with col_info:
    st.markdown("### ℹ️ How It Works")
    st.markdown("""
    1. **Features**: RSI, MACD, Bollinger %B, SMA ratios, momentum, volume ratio
    2. **Target**: Next day direction — 📈 UP (>1%), 📉 DOWN (<-1%), ➡️ NEUTRAL
    3. **Model**: Random Forest (200 trees) trained on 80% of 2-year data
    4. **Validation**: Tested on the most recent 20% of data
    """)

st.divider()

# Training
if train_btn:
    with st.spinner("🔄 Training RandomForest model... This may take 30-60 seconds."):
        result = train_model(df_train)

    if "error" in result:
        st.error(result["error"])
    else:
        st.success(f"✅ Model trained! Test Accuracy: **{result['accuracy']}%**")
        st.session_state["ml_result"] = result

        c1, c2, c3 = st.columns(3)
        rpt = result["report"]
        c1.metric("Overall Accuracy", f"{result['accuracy']}%")
        c2.metric("UP Precision", f"{rpt.get('UP', {}).get('precision', 0)*100:.1f}%")
        c3.metric("DOWN Precision", f"{rpt.get('DOWN', {}).get('precision', 0)*100:.1f}%")

        st.markdown("#### 📊 Classification Report")
        report_data = {
            k: v for k, v in rpt.items()
            if k in ["DOWN", "NEUTRAL", "UP"]
        }
        report_df = pd.DataFrame(report_data).T[["precision", "recall", "f1-score", "support"]]
        report_df = report_df.round(3)
        st.dataframe(report_df, use_container_width=True)

        st.plotly_chart(plot_feature_importance(result["feature_importance"]),
                        use_container_width=True)

# Prediction
if predict_btn:
    if not model_exists():
        st.error("⚠️ Please train the model first before predicting.")
    else:
        with st.spinner("🔮 Running prediction..."):
            pred = predict_trend(df_train)

        if "error" in pred:
            st.error(pred["error"])
        else:
            st.divider()
            st.markdown("### 🔮 Prediction Result")

            col_pred, col_prob = st.columns([1, 2])
            with col_pred:
                color = pred["color"]
                label = pred["label"]
                conf = pred["confidence"]
                st.markdown(
                    f"""<div style='background:linear-gradient(135deg,{color}22,{color}11);
                    border:2px solid {color};border-radius:16px;padding:30px;text-align:center;'>
                    <div style='font-size:48px;margin-bottom:12px'>{label}</div>
                    <div style='color:{color};font-size:22px;font-weight:700'>
                    Confidence: {conf:.1f}%</div>
                    <div style='color:#8899AA;font-size:13px;margin-top:8px'>
                    Next Trading Day Prediction</div></div>""",
                    unsafe_allow_html=True,
                )

            with col_prob:
                st.markdown("#### Probability Breakdown")
                probs = pred["probabilities"]
                for lbl, pct, clr in [
                    ("📈 UP", probs["UP"], "#00D4AA"),
                    ("➡️ NEUTRAL", probs["NEUTRAL"], "#FFD700"),
                    ("📉 DOWN", probs["DOWN"], "#FF4B4B"),
                ]:
                    st.markdown(f"**{lbl}** — {pct:.1f}%")
                    st.markdown(
                        f"""<div style='background:#1E2A3A;border-radius:6px;height:12px;margin-bottom:12px;'>
                        <div style='background:{clr};width:{pct}%;height:12px;border-radius:6px;
                        transition:width 0.5s ease'></div></div>""",
                        unsafe_allow_html=True,
                    )

            st.caption("⚠️ Disclaimer: This is for educational purposes only. Not financial advice.")

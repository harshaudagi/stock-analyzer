# 📈 StockInsight India — Financial & Stock Market Analysis

A full-featured **stock market analysis dashboard** built with Python, Streamlit, and Machine Learning. Analyse Indian NSE stocks with technical indicators, risk metrics, and AI-powered trend prediction.

![Python](https://img.shields.io/badge/Python-3.9+-blue?logo=python)
![Streamlit](https://img.shields.io/badge/Streamlit-1.32+-FF4B4B?logo=streamlit)
![scikit-learn](https://img.shields.io/badge/scikit--learn-ML-orange?logo=scikit-learn)
![License](https://img.shields.io/badge/License-MIT-green)

---

## 🚀 Features

### 📊 Market Overview
- Live stock data via **Yahoo Finance**
- Interactive **candlestick chart** with volume bars
- Company information, P/E ratio, market cap, EPS

### 📈 Technical Analysis
- **Moving Averages** — SMA 20, SMA 50, EMA 20
- **RSI** — Relative Strength Index with overbought/oversold zones
- **Bollinger Bands** — Volatility and breakout detection
- **MACD** — Trend momentum with crossover signals
- **Signal Summary** — BUY / SELL / HOLD recommendations

### ⚠️ Risk Analysis
- **Sharpe Ratio** — Risk-adjusted return (benchmark: India 10Y bond ~6.5%)
- **Value at Risk (VaR)** — 95% confidence daily loss estimate
- **Max Drawdown** — Largest peak-to-trough decline
- **Sortino Ratio** — Downside risk-adjusted return
- **Rolling Volatility** — 30-day annualised

### 🤖 ML Price Trend Predictor
- **Random Forest Classifier** (200 trees)
- Features: RSI, MACD, Bollinger %B, SMA ratios, momentum, volume
- Predicts next-day trend: 📈 UP / 📉 DOWN / ➡️ NEUTRAL
- Classification report with precision, recall, F1-score

### 📁 Portfolio Comparison
- Compare up to 5 NSE stocks side by side
- Normalised price comparison (base = 100)
- **Correlation heatmap** between stocks
- **Risk vs Return** scatter plot

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Data Source | `yfinance` (Yahoo Finance API) |
| Data Processing | `pandas`, `numpy` |
| Machine Learning | `scikit-learn` (Random Forest) |
| Visualisation | `plotly` (interactive charts) |
| Dashboard | `streamlit` |
| Storage | `sqlite3` (local caching) |
| Risk Metrics | `scipy` |

---

## 📦 Installation

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/stock-analyzer.git
cd stock-analyzer

# Install dependencies
pip install -r requirements.txt

# Run the app
streamlit run app.py
```

Open **http://localhost:8501** in your browser.

---

## 📁 Project Structure

```
stock-analyzer/
├── app.py                          # Main app — Market Overview
├── requirements.txt
├── .streamlit/config.toml          # Dark theme config
├── data/
│   ├── fetcher.py                  # yFinance data fetching (20 NSE stocks)
│   └── database.py                 # SQLite caching layer
├── analysis/
│   ├── technical.py                # SMA, EMA, RSI, Bollinger, MACD
│   ├── risk.py                     # Sharpe, VaR, Drawdown, Volatility
│   └── ml_model.py                 # RandomForest trend classifier
├── components/
│   ├── charts.py                   # Plotly chart functions
│   └── sidebar.py                  # Shared sidebar & CSS
└── pages/
    ├── 1_Technical_Analysis.py
    ├── 2_Risk_Analysis.py
    ├── 3_ML_Predictor.py
    └── 4_Portfolio_Comparison.py
```

---

## 🇮🇳 Supported Indian Stocks

Reliance · TCS · Infosys · HDFC Bank · ICICI Bank · Wipro · SBI · Bajaj Finance · HUL · ITC · Tata Motors · Maruti · Axis Bank · Kotak Bank · Tech Mahindra · Sun Pharma · Asian Paints · Titan · Nestle India · LTI Mindtree

> You can also enter **any custom NSE ticker** (e.g., `ADANIENT.NS`)

---

## ⚠️ Disclaimer

This project is for **educational and portfolio purposes only**. It does not constitute financial advice. The ML predictions are experimental and should not be used for real trading decisions.

---

## 📄 License

MIT License — free to use, modify, and distribute.

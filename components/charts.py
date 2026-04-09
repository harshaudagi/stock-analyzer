import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
from scipy import stats

BG = "#0A0E1A"
CARD_BG = "#131929"
GREEN = "#00D4AA"
RED = "#FF4B4B"
YELLOW = "#FFD700"
TEXT = "#E8EDF5"
GRID = "#1E2A3A"
ORANGE = "#FF7F50"
PURPLE = "#9B59B6"


def _base_layout(title="", height=500):
    return dict(
        plot_bgcolor=BG, paper_bgcolor=CARD_BG,
        font=dict(color=TEXT, family="Inter, sans-serif"),
        title=dict(text=title, font=dict(color=TEXT, size=17)),
        height=height,
        margin=dict(l=60, r=20, t=50, b=50),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color=TEXT)),
        xaxis=dict(gridcolor=GRID, showgrid=True, zeroline=False),
        yaxis=dict(gridcolor=GRID, showgrid=True, zeroline=False),
        hoverlabel=dict(bgcolor="#1E2A3A", font_color=TEXT),
    )


def plot_candlestick(df: pd.DataFrame, ticker: str) -> go.Figure:
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True,
                        vertical_spacing=0.03, row_heights=[0.75, 0.25])
    fig.add_trace(go.Candlestick(
        x=df.index, open=df["Open"], high=df["High"],
        low=df["Low"], close=df["Close"], name="Price",
        increasing_fillcolor=GREEN, decreasing_fillcolor=RED,
        increasing_line_color=GREEN, decreasing_line_color=RED,
    ), row=1, col=1)

    bar_colors = [GREEN if c >= o else RED for c, o in zip(df["Close"], df["Open"])]
    fig.add_trace(go.Bar(x=df.index, y=df["Volume"], name="Volume",
                         marker_color=bar_colors, opacity=0.7), row=2, col=1)

    fig.update_layout(
        plot_bgcolor=BG, paper_bgcolor=CARD_BG,
        font=dict(color=TEXT), height=600,
        xaxis_rangeslider_visible=False,
        margin=dict(l=60, r=20, t=50, b=50),
        legend=dict(bgcolor="rgba(0,0,0,0)"),
        title=dict(text=f"{ticker} — Candlestick & Volume", font=dict(color=TEXT, size=17)),
    )
    for r in [1, 2]:
        fig.update_xaxes(gridcolor=GRID, showgrid=True, zeroline=False, row=r, col=1)
        fig.update_yaxes(gridcolor=GRID, showgrid=True, zeroline=False, row=r, col=1)
    fig.update_yaxes(title_text="Price (₹)", row=1, col=1)
    fig.update_yaxes(title_text="Volume", row=2, col=1)
    return fig


def plot_moving_averages(df: pd.DataFrame, ticker: str) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df.index, y=df["Close"], name="Close",
                             line=dict(color=TEXT, width=1.5), opacity=0.8))
    if "SMA_20" in df.columns:
        fig.add_trace(go.Scatter(x=df.index, y=df["SMA_20"], name="SMA 20",
                                 line=dict(color=GREEN, width=1.8)))
    if "SMA_50" in df.columns:
        fig.add_trace(go.Scatter(x=df.index, y=df["SMA_50"], name="SMA 50",
                                 line=dict(color=ORANGE, width=1.8)))
    if "EMA_20" in df.columns:
        fig.add_trace(go.Scatter(x=df.index, y=df["EMA_20"], name="EMA 20",
                                 line=dict(color=PURPLE, width=1.8, dash="dot")))
    layout = _base_layout(f"{ticker} — Moving Averages", 450)
    layout["yaxis"]["title"] = "Price (₹)"
    fig.update_layout(**layout)
    return fig


def plot_rsi(df: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df.index, y=df["RSI"], name="RSI",
                             line=dict(color=GREEN, width=2),
                             fill="tozeroy", fillcolor="rgba(0,212,170,0.1)"))
    fig.add_hline(y=70, line_dash="dash", line_color=RED,
                  annotation_text="Overbought 70", annotation_font_color=RED)
    fig.add_hline(y=30, line_dash="dash", line_color=GREEN,
                  annotation_text="Oversold 30", annotation_font_color=GREEN)
    fig.add_hline(y=50, line_dash="dot", line_color="rgba(255,255,255,0.2)")
    fig.add_hrect(y0=70, y1=100, fillcolor="rgba(255,75,75,0.08)", line_width=0)
    fig.add_hrect(y0=0, y1=30, fillcolor="rgba(0,212,170,0.08)", line_width=0)
    layout = _base_layout("RSI — Relative Strength Index", 300)
    layout["yaxis"].update({"title": "RSI", "range": [0, 100]})
    fig.update_layout(**layout)
    return fig


def plot_bollinger(df: pd.DataFrame, ticker: str) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df.index, y=df["BB_Upper"], name="Upper Band",
                             line=dict(color="rgba(255,127,80,0.5)", width=1)))
    fig.add_trace(go.Scatter(x=df.index, y=df["BB_Lower"], name="Lower Band",
                             line=dict(color="rgba(255,127,80,0.5)", width=1),
                             fill="tonexty", fillcolor="rgba(255,127,80,0.08)"))
    fig.add_trace(go.Scatter(x=df.index, y=df["BB_Middle"], name="SMA 20",
                             line=dict(color=ORANGE, width=1, dash="dot")))
    fig.add_trace(go.Scatter(x=df.index, y=df["Close"], name="Close",
                             line=dict(color=GREEN, width=2)))
    layout = _base_layout(f"{ticker} — Bollinger Bands", 450)
    layout["yaxis"]["title"] = "Price (₹)"
    fig.update_layout(**layout)
    return fig


def plot_macd(df: pd.DataFrame) -> go.Figure:
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True,
                        vertical_spacing=0.05, row_heights=[0.6, 0.4])
    fig.add_trace(go.Scatter(x=df.index, y=df["MACD"], name="MACD",
                             line=dict(color=GREEN, width=2)), row=1, col=1)
    fig.add_trace(go.Scatter(x=df.index, y=df["MACD_Signal"], name="Signal",
                             line=dict(color=ORANGE, width=2)), row=1, col=1)
    hist_colors = [GREEN if v >= 0 else RED for v in df["MACD_Hist"]]
    fig.add_trace(go.Bar(x=df.index, y=df["MACD_Hist"], name="Histogram",
                         marker_color=hist_colors, opacity=0.8), row=2, col=1)
    fig.update_layout(
        plot_bgcolor=BG, paper_bgcolor=CARD_BG, font=dict(color=TEXT),
        height=420, margin=dict(l=60, r=20, t=50, b=50),
        legend=dict(bgcolor="rgba(0,0,0,0)"),
        title=dict(text="MACD — Moving Average Convergence Divergence", font=dict(color=TEXT, size=17)),
    )
    for r in [1, 2]:
        fig.update_xaxes(gridcolor=GRID, showgrid=True, zeroline=False, row=r, col=1)
        fig.update_yaxes(gridcolor=GRID, showgrid=True, zeroline=False, row=r, col=1)
    return fig


def plot_returns_distribution(returns: pd.Series, ticker: str) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(go.Histogram(x=returns * 100, nbinsx=60, name="Daily Returns",
                               marker_color=GREEN, opacity=0.7, histnorm="probability density"))
    mu, sigma = returns.mean() * 100, returns.std() * 100
    x_rng = np.linspace(returns.min() * 100, returns.max() * 100, 200)
    fig.add_trace(go.Scatter(x=x_rng, y=stats.norm.pdf(x_rng, mu, sigma),
                             name="Normal Fit", line=dict(color=YELLOW, width=2)))
    var95 = np.percentile(returns, 5) * 100
    fig.add_vline(x=var95, line_dash="dash", line_color=RED,
                  annotation_text=f"VaR 95%: {var95:.2f}%", annotation_font_color=RED)
    layout = _base_layout(f"{ticker} — Daily Returns Distribution", 380)
    layout["xaxis"]["title"] = "Daily Return (%)"
    layout["yaxis"]["title"] = "Density"
    fig.update_layout(**layout)
    return fig


def plot_drawdown(drawdown_series: pd.Series, ticker: str) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=drawdown_series.index, y=drawdown_series * 100,
                             name="Drawdown", fill="tozeroy",
                             fillcolor="rgba(255,75,75,0.15)",
                             line=dict(color=RED, width=1.5)))
    layout = _base_layout(f"{ticker} — Drawdown (%)", 350)
    layout["yaxis"]["title"] = "Drawdown (%)"
    fig.update_layout(**layout)
    return fig


def plot_rolling_volatility(vol_series: pd.Series, ticker: str) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=vol_series.index, y=vol_series,
                             name="30-Day Rolling Volatility",
                             fill="tozeroy", fillcolor="rgba(0,212,170,0.1)",
                             line=dict(color=GREEN, width=2)))
    layout = _base_layout(f"{ticker} — Annualised Rolling Volatility (%)", 350)
    layout["yaxis"]["title"] = "Volatility (%)"
    fig.update_layout(**layout)
    return fig


def plot_portfolio_comparison(norm_df: pd.DataFrame) -> go.Figure:
    colors = [GREEN, ORANGE, PURPLE, YELLOW, RED, "#00BFFF", "#FF69B4"]
    fig = go.Figure()
    for i, col in enumerate(norm_df.columns):
        fig.add_trace(go.Scatter(x=norm_df.index, y=norm_df[col], name=col,
                                 line=dict(color=colors[i % len(colors)], width=2)))
    layout = _base_layout("Portfolio — Normalised Price Comparison (Base=100)", 500)
    layout["yaxis"]["title"] = "Normalised Price"
    fig.update_layout(**layout)
    return fig


def plot_correlation_heatmap(corr: pd.DataFrame) -> go.Figure:
    fig = go.Figure(go.Heatmap(
        z=corr.values, x=corr.columns.tolist(), y=corr.index.tolist(),
        colorscale=[[0, RED], [0.5, CARD_BG], [1, GREEN]],
        zmin=-1, zmax=1, text=corr.round(2).values,
        texttemplate="%{text}", hovertemplate="%{y} vs %{x}: %{z:.2f}<extra></extra>",
    ))
    layout = _base_layout("Correlation Heatmap", 420)
    fig.update_layout(**layout)
    return fig


def plot_risk_return(tickers: list, ann_returns: list, ann_vols: list) -> go.Figure:
    fig = go.Figure()
    colors_list = [GREEN, ORANGE, PURPLE, YELLOW, RED]
    for i, (t, r, v) in enumerate(zip(tickers, ann_returns, ann_vols)):
        fig.add_trace(go.Scatter(
            x=[v], y=[r], mode="markers+text", name=t,
            text=[t], textposition="top center",
            marker=dict(size=18, color=colors_list[i % len(colors_list)],
                        line=dict(color=TEXT, width=1)),
        ))
    layout = _base_layout("Risk vs Return", 420)
    layout["xaxis"]["title"] = "Annualised Volatility (%)"
    layout["yaxis"]["title"] = "Annualised Return (%)"
    fig.update_layout(**layout)
    return fig


def plot_feature_importance(feat_imp: pd.Series) -> go.Figure:
    fig = go.Figure(go.Bar(
        x=feat_imp.values[:10], y=feat_imp.index[:10],
        orientation="h", marker_color=GREEN, opacity=0.85,
    ))
    layout = _base_layout("Top 10 Feature Importances", 380)
    layout["xaxis"]["title"] = "Importance"
    layout["yaxis"]["autorange"] = "reversed"
    fig.update_layout(**layout)
    return fig

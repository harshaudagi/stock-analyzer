import pandas as pd
import numpy as np


def calculate_sma(df: pd.DataFrame, window: int) -> pd.Series:
    return df["Close"].rolling(window=window).mean()


def calculate_ema(df: pd.DataFrame, window: int) -> pd.Series:
    return df["Close"].ewm(span=window, adjust=False).mean()


def calculate_rsi(df: pd.DataFrame, period: int = 14) -> pd.Series:
    delta = df["Close"].diff()
    gain = delta.where(delta > 0, 0).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
    rs = gain / loss
    return 100 - (100 / (1 + rs))


def calculate_bollinger_bands(df: pd.DataFrame, window: int = 20, num_std: float = 2):
    sma = df["Close"].rolling(window=window).mean()
    std = df["Close"].rolling(window=window).std()
    return sma + std * num_std, sma, sma - std * num_std


def calculate_macd(df: pd.DataFrame):
    ema12 = df["Close"].ewm(span=12, adjust=False).mean()
    ema26 = df["Close"].ewm(span=26, adjust=False).mean()
    macd = ema12 - ema26
    signal = macd.ewm(span=9, adjust=False).mean()
    return macd, signal, macd - signal


def calculate_all_indicators(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["SMA_20"] = calculate_sma(df, 20)
    df["SMA_50"] = calculate_sma(df, 50)
    df["EMA_20"] = calculate_ema(df, 20)
    df["RSI"] = calculate_rsi(df)
    df["BB_Upper"], df["BB_Middle"], df["BB_Lower"] = calculate_bollinger_bands(df)
    df["MACD"], df["MACD_Signal"], df["MACD_Hist"] = calculate_macd(df)
    df["BB_Pct"] = (df["Close"] - df["BB_Lower"]) / (df["BB_Upper"] - df["BB_Lower"])
    df["Volume_MA"] = df["Volume"].rolling(window=20).mean()
    df["Volume_Ratio"] = df["Volume"] / df["Volume_MA"]
    return df


def generate_signals(df: pd.DataFrame) -> list:
    if len(df) < 2:
        return []
    last = df.iloc[-1]
    prev = df.iloc[-2]
    signals = []

    # RSI
    rsi = last.get("RSI", 50)
    if rsi < 30:
        signals.append(("RSI", "OVERSOLD — BUY", "green", f"{rsi:.1f}"))
    elif rsi > 70:
        signals.append(("RSI", "OVERBOUGHT — SELL", "red", f"{rsi:.1f}"))
    else:
        signals.append(("RSI", "NEUTRAL", "yellow", f"{rsi:.1f}"))

    # SMA Crossover
    if pd.notna(last.get("SMA_20")) and pd.notna(last.get("SMA_50")):
        if last["SMA_20"] > last["SMA_50"] and prev["SMA_20"] <= prev["SMA_50"]:
            signals.append(("SMA Cross", "GOLDEN CROSS — BUY", "green", "Bullish"))
        elif last["SMA_20"] < last["SMA_50"] and prev["SMA_20"] >= prev["SMA_50"]:
            signals.append(("SMA Cross", "DEATH CROSS — SELL", "red", "Bearish"))
        elif last["SMA_20"] > last["SMA_50"]:
            signals.append(("SMA Cross", "BULLISH", "green", "Above 50"))
        else:
            signals.append(("SMA Cross", "BEARISH", "red", "Below 50"))

    # Bollinger Bands
    bp = last.get("BB_Pct", 0.5)
    if pd.notna(bp):
        if bp < 0.2:
            signals.append(("Bollinger", "NEAR LOWER — BUY", "green", f"{bp:.2f}"))
        elif bp > 0.8:
            signals.append(("Bollinger", "NEAR UPPER — SELL", "red", f"{bp:.2f}"))
        else:
            signals.append(("Bollinger", "MID RANGE", "yellow", f"{bp:.2f}"))

    # MACD
    if pd.notna(last.get("MACD")) and pd.notna(last.get("MACD_Signal")):
        if last["MACD"] > last["MACD_Signal"] and prev["MACD"] <= prev["MACD_Signal"]:
            signals.append(("MACD", "BULLISH CROSSOVER — BUY", "green", "Cross Up"))
        elif last["MACD"] < last["MACD_Signal"] and prev["MACD"] >= prev["MACD_Signal"]:
            signals.append(("MACD", "BEARISH CROSSOVER — SELL", "red", "Cross Down"))
        elif last["MACD"] > last["MACD_Signal"]:
            signals.append(("MACD", "BULLISH", "green", "Above Signal"))
        else:
            signals.append(("MACD", "BEARISH", "red", "Below Signal"))

    return signals

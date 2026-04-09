import os
import pandas as pd
import numpy as np
import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, classification_report

MODEL_DIR = "models"
MODEL_PATH = os.path.join(MODEL_DIR, "trend_model.pkl")
SCALER_PATH = os.path.join(MODEL_DIR, "scaler.pkl")
FEATURES_PATH = os.path.join(MODEL_DIR, "features.pkl")

FEATURE_COLS = [
    "RSI", "BB_Pct", "MACD", "MACD_Signal", "MACD_Hist",
    "Return_1d", "Return_5d", "Return_20d",
    "Volume_Ratio", "Momentum_10",
    "Price_SMA20_Ratio", "Price_SMA50_Ratio", "SMA20_SMA50_Ratio",
]


def prepare_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["Return_1d"] = df["Close"].pct_change(1)
    df["Return_5d"] = df["Close"].pct_change(5)
    df["Return_20d"] = df["Close"].pct_change(20)
    df["Momentum_10"] = df["Close"] / df["Close"].shift(10) - 1
    df["Price_SMA20_Ratio"] = (df["Close"] / df["SMA_20"] - 1).where(df["SMA_20"] > 0)
    df["Price_SMA50_Ratio"] = (df["Close"] / df["SMA_50"] - 1).where(df["SMA_50"] > 0)
    df["SMA20_SMA50_Ratio"] = (df["SMA_20"] / df["SMA_50"] - 1).where(df["SMA_50"] > 0)
    # Target: next day direction
    future_ret = df["Close"].pct_change().shift(-1)
    df["Target"] = np.where(future_ret > 0.01, 2, np.where(future_ret < -0.01, 0, 1))
    return df


def train_model(df: pd.DataFrame) -> dict:
    os.makedirs(MODEL_DIR, exist_ok=True)
    df = prepare_features(df).dropna()
    available = [c for c in FEATURE_COLS if c in df.columns]
    X, y = df[available], df["Target"]

    if len(X) < 60:
        return {"error": "Not enough data to train. Use at least 1 year of data."}

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, shuffle=False
    )
    scaler = StandardScaler()
    X_train_s = scaler.fit_transform(X_train)
    X_test_s = scaler.transform(X_test)

    model = RandomForestClassifier(
        n_estimators=200, max_depth=8, min_samples_split=10,
        random_state=42, n_jobs=-1
    )
    model.fit(X_train_s, y_train)
    y_pred = model.predict(X_test_s)
    accuracy = accuracy_score(y_test, y_pred)
    report = classification_report(
        y_test, y_pred,
        target_names=["DOWN", "NEUTRAL", "UP"],
        output_dict=True, zero_division=0
    )

    joblib.dump(model, MODEL_PATH)
    joblib.dump(scaler, SCALER_PATH)
    joblib.dump(available, FEATURES_PATH)

    feat_imp = pd.Series(model.feature_importances_, index=available).sort_values(ascending=False)
    return {
        "accuracy": round(accuracy * 100, 2),
        "report": report,
        "feature_importance": feat_imp,
        "model": model,
        "scaler": scaler,
        "features": available,
    }


def predict_trend(df: pd.DataFrame) -> dict:
    if not os.path.exists(MODEL_PATH):
        return {"error": "No model found. Please train the model first."}

    model = joblib.load(MODEL_PATH)
    scaler = joblib.load(SCALER_PATH)
    features = joblib.load(FEATURES_PATH)

    df = prepare_features(df).dropna()
    available = [c for c in features if c in df.columns]
    X_last = scaler.transform(df[available].iloc[[-1]])

    pred = model.predict(X_last)[0]
    proba = model.predict_proba(X_last)[0]
    classes = list(model.classes_)

    prob_map = {"DOWN": 0.0, "NEUTRAL": 0.0, "UP": 0.0}
    labels = {0: "DOWN", 1: "NEUTRAL", 2: "UP"}
    for i, cls in enumerate(classes):
        prob_map[labels[cls]] = round(float(proba[i]) * 100, 2)

    label_display = {0: "📉 DOWN", 1: "➡️ NEUTRAL", 2: "📈 UP"}
    color_map = {0: "#FF4B4B", 1: "#FFD700", 2: "#00D4AA"}

    return {
        "prediction": int(pred),
        "label": label_display[int(pred)],
        "color": color_map[int(pred)],
        "confidence": round(float(max(proba)) * 100, 2),
        "probabilities": prob_map,
    }


def model_exists() -> bool:
    return os.path.exists(MODEL_PATH) and os.path.exists(SCALER_PATH)

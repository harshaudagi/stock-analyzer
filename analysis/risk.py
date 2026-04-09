import pandas as pd
import numpy as np
from scipy import stats

RISK_FREE_RATE = 0.065  # India 10-year bond yield ~6.5%


def calculate_daily_returns(df: pd.DataFrame) -> pd.Series:
    return df["Close"].pct_change().dropna()


def calculate_annualized_return(df: pd.DataFrame) -> float:
    if len(df) < 2:
        return 0.0
    total = (df["Close"].iloc[-1] / df["Close"].iloc[0]) - 1
    n_years = len(df) / 252
    return round(((1 + total) ** (1 / n_years) - 1) * 100, 2)


def calculate_sharpe_ratio(returns: pd.Series, rfr: float = RISK_FREE_RATE) -> float:
    excess = returns - rfr / 252
    std = returns.std()
    if std == 0:
        return 0.0
    return round(np.sqrt(252) * excess.mean() / std, 3)


def calculate_sortino_ratio(returns: pd.Series, rfr: float = RISK_FREE_RATE) -> float:
    excess = returns - rfr / 252
    neg = returns[returns < 0]
    down_std = neg.std() * np.sqrt(252)
    if down_std == 0:
        return 0.0
    return round(excess.mean() * 252 / down_std, 3)


def calculate_var(returns: pd.Series, confidence: float = 0.95) -> dict:
    hist_var = np.percentile(returns, (1 - confidence) * 100)
    mu, sigma = returns.mean(), returns.std()
    para_var = stats.norm.ppf(1 - confidence, mu, sigma)
    return {
        "historical": round(hist_var * 100, 3),
        "parametric": round(para_var * 100, 3),
        "confidence": confidence,
    }


def calculate_max_drawdown(df: pd.DataFrame) -> dict:
    price = df["Close"]
    roll_max = price.cummax()
    drawdown = (price - roll_max) / roll_max
    max_dd = drawdown.min()
    max_dd_date = drawdown.idxmin()
    return {
        "max_drawdown": round(max_dd * 100, 2),
        "date": max_dd_date,
        "series": drawdown,
    }


def calculate_rolling_volatility(returns: pd.Series, window: int = 30) -> pd.Series:
    return returns.rolling(window=window).std() * np.sqrt(252) * 100


def calculate_all_risk_metrics(df: pd.DataFrame) -> dict:
    returns = calculate_daily_returns(df)
    dd = calculate_max_drawdown(df)
    var = calculate_var(returns)
    ann_vol = returns.std() * np.sqrt(252) * 100

    return {
        "annual_return": calculate_annualized_return(df),
        "sharpe_ratio": calculate_sharpe_ratio(returns),
        "sortino_ratio": calculate_sortino_ratio(returns),
        "var_95": var["historical"],
        "var_parametric": var["parametric"],
        "max_drawdown": dd["max_drawdown"],
        "max_dd_date": dd["date"],
        "drawdown_series": dd["series"],
        "annual_volatility": round(ann_vol, 2),
        "rolling_volatility": calculate_rolling_volatility(returns),
        "daily_returns": returns,
    }

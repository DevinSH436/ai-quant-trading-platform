
import numpy as np
import pandas as pd


# DATA VALIDATION

def validate_dataframe(df):
    if df is None or df.empty:
        return False
    required_cols = ["Open", "High", "Low", "Close", "Volume"]
    return all(col in df.columns for col in required_cols)



# TECHNICAL INDICATOR HELPERS

def calculate_rsi(series, window=14):
    delta = series.diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=window).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=window).mean()

    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))
    return rsi


def calculate_momentum(series, window=5):
    return series.diff(window)


def calculate_volatility(returns, window=5):
    return returns.rolling(window=window).std()


# PERFORMANCE METRICS

def calculate_returns(entry_price, exit_price):
    return (exit_price - entry_price) / entry_price


def calculate_sharpe_ratio(returns, risk_free_rate=0.0):
    excess_returns = returns - risk_free_rate
    return np.sqrt(252) * excess_returns.mean() / excess_returns.std()


def calculate_drawdown(cumulative_returns):
    peak = cumulative_returns.cummax()
    drawdown = (cumulative_returns - peak) / peak
    return drawdown


# SIGNAL SCORING

def signal_score(probability, momentum, volatility):
    score = (
        (probability * 0.5) +
        (momentum * 0.3) -
        (volatility * 0.2)
    )
    return score

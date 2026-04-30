
import pandas as pd
import numpy as np

from config import INITIAL_CAPITAL, PROFIT_TARGET, STOP_LOSS, HOLDING_PERIOD
from utils import calculate_sharpe_ratio, calculate_drawdown
from logger import logger


def run_backtest(df, model, feature_cols):

    from sklearn.preprocessing import StandardScaler
    import numpy as np

    df = df.copy()

    # 🔥 CLEAN DATA
    df = df.dropna()

    # Features + target
    X = df[feature_cols]
    y = df["Target"]

    # 🔥 SCALE (same as training)
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    # Predictions
    preds = model.predict(X_scaled)

    # Portfolio simulation
    capital = 100000
    position = 0
    portfolio = []
    trade_log = []

    for i in range(len(preds) - 1):

        price = float(df["Close"].iloc[i])

        # BUY
        if preds[i] == 1 and position == 0:
            position = capital / price
            capital = 0

            entry_price = price

        # SELL
        elif preds[i] == 0 and position > 0:
            capital = position * price
            position = 0

            trade_log.append({
                "Entry Price": entry_price,
                "Exit Price": price,
                "Return %": (price - entry_price) / entry_price,
                "Capital After Trade": capital
            })

        # Portfolio value tracking
        if position > 0:
            portfolio.append(position * price)
        else:
            portfolio.append(capital)

    # Final value
    final_value = portfolio[-1] if portfolio else capital

    total_return = (final_value - 100000) / 100000

    # Avoid division errors
    returns = np.diff(portfolio) / portfolio[:-1] if len(portfolio) > 1 else [0]

    sharpe = np.mean(returns) / (np.std(returns) + 1e-6)

    max_drawdown = 0
    peak = portfolio[0] if portfolio else 100000

    for value in portfolio:
        peak = max(peak, value)
        drawdown = (peak - value) / peak
        max_drawdown = max(max_drawdown, drawdown)

    results = {
        "Final Capital": final_value,
        "Total Return %": total_return,
        "Sharpe Ratio": sharpe,
        "Max Drawdown %": max_drawdown
    }

    return results, portfolio, trade_log
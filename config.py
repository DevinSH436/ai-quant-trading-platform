# config.py

import os
ALPACA_API_KEY = os.getenv("ALPACA_API_KEY")
ALPACA_SECRET_KEY = os.getenv("ALPACA_SECRET_KEY")

DATABASE_URL = os.getenv("DATABASE_URL")

BASE_URL = "https://paper-api.alpaca.markets"


DEFAULT_STOCKS = ["AAPL", "MSFT", "TSLA", "GOOGL", "AMZN"]

LIVE_TRADING = True


FEATURE_COLUMNS = [
    "Return",
    "MA_5",
    "MA_20",
    "Volatility",
    "RSI",
    "Momentum"
]

CONFIDENCE_THRESHOLD = 0.60
TRAIN_SPLIT_RATIO = 0.8


PROFIT_TARGET = 0.03        # 3%
STOP_LOSS = 0.02            # 2%
HOLDING_PERIOD = 3          # days
INITIAL_CAPITAL = 100000


BACKTEST_DAYS = 60

LOG_FILE = "system.log"

import pandas as pd
from alpaca_trade_api import REST
from alpaca_trade_api.rest import TimeFrame
from datetime import datetime, timedelta

from config import ALPACA_API_KEY, ALPACA_SECRET_KEY

BASE_URL = "https://paper-api.alpaca.markets"

api = REST(
    ALPACA_API_KEY,
    ALPACA_SECRET_KEY,
    BASE_URL,
    api_version="v2"
)

def fetch_stock_data(symbol):

    print(f"📡 Fetching {symbol} from Alpaca...")

    try:
        from datetime import datetime, timedelta

        end = datetime.now()
        start = end - timedelta(days=365 * 2)

        bars = api.get_bars(
            symbol,
            timeframe=TimeFrame.Day,
            start=start.strftime("%Y-%m-%d"),   # ✅ FIX
            end=end.strftime("%Y-%m-%d"),      # ✅ FIX
            feed="iex"
        ).df

        if bars is None or bars.empty:
            print(f"❌ No data for {symbol}")
            return None

        bars = bars.reset_index()

        if "symbol" in bars.columns:
            bars = bars[bars["symbol"] == symbol]

        bars = bars.rename(columns={
            "timestamp": "Date",
            "open": "Open",
            "high": "High",
            "low": "Low",
            "close": "Close",
            "volume": "Volume"
        })

        bars["Date"] = pd.to_datetime(bars["Date"])
        bars = bars.set_index("Date")

        bars = bars[["Open", "High", "Low", "Close", "Volume"]]

        bars = bars.sort_index()
        bars = bars.dropna()

        print(f"✅ Alpaca success ({len(bars)} rows)")
        return bars

    except Exception as e:
        print(f"❌ Alpaca data error: {e}")
        return None
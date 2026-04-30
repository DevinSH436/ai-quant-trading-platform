import schedule
import time

from ml_code.main_engine import get_final_signal
from data_fetch import fetch_stock_data
from ml_code.database import get_all_users
from ml_code.alpaca_client import (
    get_user_api,
    buy_stock,
    sell_stock,
    get_positions
)

STOCKS = ["AAPL", "MSFT", "TSLA"]

MAX_SHARES = 10


DEMO_MODE = True   # 🔥 SET TRUE FOR DEMO, FALSE FOR REAL TRADING


def run_auto_trading():

    print("\n🚀 Running Multi-User AI Trading...")

    users = get_all_users()

    for user in users:

        user_id, username, password, api_key, api_secret = user

        print(f"\n👤 User: {username}")

        try:
            api = get_user_api(api_key, api_secret)
            positions = get_positions(api)

            # Convert positions → dict
            holdings = {
                p.symbol: float(p.qty)
                for p in positions
            }

        except Exception as e:
            print(f"❌ Failed to connect Alpaca for {username}: {e}")
            continue

        for stock in STOCKS:

            try:
                result = get_final_signal(stock)

                final_signal = result["signal"].upper()
                confidence = float(result.get("confidence", 0))

                df = fetch_stock_data(stock)
                if df is None:
                    continue

                price = float(df["Close"].iloc[-1])

                print(f"{stock} → {final_signal} | confidence: {confidence:.2f}")

                # =========================
                # 🔥 DEMO MODE (FORCE BUY)
                # =========================
                if DEMO_MODE:
                    print(f"⚡ DEMO MODE → FORCING BUY {stock}")
                    buy_stock(api, stock, 1)
                    continue

                # =========================
                # 🔥 NORMAL LOGIC
                # =========================
                if confidence < 0.3:
                    print(f"⛔ Skipping {stock} (low confidence)")
                    continue

                # -------------------------
                # 🔴 SELL LOGIC
                # -------------------------
                if "SELL" in final_signal:

                    current_qty = holdings.get(stock, 0)

                    if current_qty > 0:
                        sell_ratio = 0.3 + (confidence * 0.7)
                        quantity = int(current_qty * sell_ratio)

                        if quantity > 0:
                            print(f"🔻 SELL {stock} ({quantity})")
                            sell_stock(api, stock, quantity)

                # -------------------------
                # 🟢 BUY LOGIC
                # -------------------------
                elif "BUY" in final_signal:

                    quantity = int((confidence * MAX_SHARES))
                    quantity = max(1, quantity)

                    if quantity > 0:
                        print(f"🟢 BUY {stock} ({quantity})")
                        buy_stock(api, stock, quantity)

            except Exception as e:
                print(f"❌ Error for {username} {stock}: {e}")

    print("✅ Multi-user trading complete\n")


# ----------------------------
# SCHEDULER
# ----------------------------
schedule.every(5).minutes.do(run_auto_trading)


def start_scheduler():
    print("🧠 Scheduler started...")

    while True:
        schedule.run_pending()
        time.sleep(60)
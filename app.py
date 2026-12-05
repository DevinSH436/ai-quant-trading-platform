from flask import Flask, render_template, request, redirect, url_for
import threading

from ml_code.main_engine import (
    run_full_pipeline,
    run_multi_stock_analysis,
    get_final_signal
)

from ml_code.paper_trading import PaperTradingEngine
from ml_code.auto_trader import start_scheduler
from ml_code.csv_manager import read_trades
from data_fetch import fetch_stock_data
from ml_code.alpaca_client import get_user_api

from flask import Flask, render_template, request, redirect, url_for
import threading

from ml_code.main_engine import run_full_pipeline, run_multi_stock_analysis, get_final_signal
from ml_code.paper_trading import PaperTradingEngine
from ml_code.auto_trader import start_scheduler
from ml_code.csv_manager import read_trades
from data_fetch import fetch_stock_data

app = Flask(__name__)

latest_results = {}

engine = PaperTradingEngine()

# 🔥 scheduler
threading.Thread(target=start_scheduler, daemon=True).start()

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

@app.route("/backtest")
def backtest_page():
    return render_template("backtest.html")

def safe_pipeline(stock):
    result = run_full_pipeline(stock)

    if not result or "error" in result:
        print(f"❌ Pipeline failed for {stock}:", result)

        return {
            "stock": stock,
            "best_model": "N/A",
            "direction": "N/A",
            "confidence": 0.0,
            "advanced_signal": "HOLD",
            "evaluation": {},
            "backtest": {},
            "trade_log": [],
            "error": True
        }

    result["error"] = False
    return result


import os
import secrets

from flask import Flask, render_template, request, redirect, session
from werkzeug.security import generate_password_hash, check_password_hash

from ml_code.database import (
    init_db,
    add_user,
    get_user_by_username,
    get_user_by_id,
    update_password
)

app = Flask(__name__)
# Set FLASK_SECRET_KEY in production; the random fallback logs everyone out on restart.
app.secret_key = os.getenv("FLASK_SECRET_KEY") or secrets.token_hex(32)


def verify_password(user, password):
    """Check a password against the stored hash.

    Accounts created before hashing was added still hold plain text; those are
    accepted once and upgraded to a hash.
    """
    stored = user[2] or ""
    if stored.startswith(("scrypt:", "pbkdf2:")):
        return check_password_hash(stored, password)

    if secrets.compare_digest(stored.encode(), password.encode()):
        update_password(user[0], generate_password_hash(password))
        return True
    return False

# 🔥 INIT DB
init_db()


# ----------------------------
# SIGNUP
# ----------------------------
@app.route("/signup", methods=["GET", "POST"])
def signup():

    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        api_key = request.form["api_key"]
        api_secret = request.form["api_secret"]

        add_user(username, generate_password_hash(password), api_key, api_secret)

        return redirect("/login")

    return render_template("signup.html")


# ----------------------------
# LOGIN
# ----------------------------
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        user = get_user_by_username(username)

        if user and verify_password(user, password):
            session["user_id"] = user[0]
            return redirect("/dashboard")

        return "Invalid credentials"

    return render_template("login.html")


# ----------------------------
# LOGOUT
# ----------------------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

# ---------------- HOME ----------------
@app.route("/")
def home():
    return render_template("home.html")


# ---------------- ABOUT ----------------
@app.route("/about")
def about():
    return render_template("about.html")


# ---------------- IDEA ----------------
@app.route("/idea")
def idea():
    return render_template("idea.html")


# ---------------- FEATURES ----------------
@app.route("/features")
def features():

    stock = "AAPL"

    result = run_full_pipeline(stock)
    print("RESULT:", result)

    return render_template("features.html", result=result)


from config import LIVE_TRADING
from ml_code.alpaca_adapter import get_portfolio_data
from ml_code.paper_trading import PaperTradingEngine
from ml_code.main_engine import run_multi_stock_analysis
from data_fetch import fetch_stock_data

engine = PaperTradingEngine()

from ml_code.alpaca_client import get_orders

@app.route("/dashboard")
def dashboard():

    if "user_id" not in session:
        return redirect(url_for("login"))

    user = get_user_by_id(session.get("user_id"))

    if not user:
        return redirect(url_for("login"))

    username = user[1]

    api_key = user[3]
    api_secret = user[4]

    # 🔴 3. CREATE USER-SPECIFIC ALPACA CLIENT
    api = get_user_api(api_key, api_secret)

    # ----------------------------
    # STOCK ANALYSIS (UNCHANGED)
    # ----------------------------
    stocks = ["AAPL", "MSFT", "TSLA"]

    multi_results, _ = run_multi_stock_analysis(stocks)

    prices = {}
    for s in stocks:
        df = fetch_stock_data(s)
        prices[s] = float(df["Close"].iloc[-1]) if df is not None else 0

    # ----------------------------
    # 🔥 USER-SPECIFIC PORTFOLIO
    # ----------------------------
    try:
        account = api.get_account()
        positions = api.list_positions()
        orders = api.list_orders(status="all", limit=20)

        balance = float(account.cash)
        total_value = float(account.portfolio_value)

        holdings = {
            p.symbol: {
                "quantity": float(p.qty),
                "avg_price": float(p.avg_entry_price)
            }
            for p in positions
        }

        trades = orders

    except Exception as e:
        print("❌ Alpaca error:", e)

        balance = 0
        total_value = 0
        holdings = {}
        trades = []

    # ----------------------------
    # RENDER
    # ----------------------------
    return render_template(
        "dashboard.html",
        username=username,   # optional
        total_value=total_value,
        balance=balance,
        holdings=holdings,
        multi_results=multi_results,
        prices=prices,
        trades=trades,
        live_mode=True
    )


@app.route("/paper", methods=["GET", "POST"])
def paper_trading():
    engine.rebuild_from_csv()
    result = None
    auto_trade_log = []
    stocks = ["AAPL", "MSFT", "TSLA"]

    # =====================
    # HANDLE POST
    # =====================
    if request.method == "POST":

        # -------- MANUAL TRADE --------
        if "action" in request.form:

            stock = request.form.get("stock").upper()
            action = request.form.get("action")
            quantity = int(request.form.get("quantity"))

            df = fetch_stock_data(stock)

            if df is not None:
                price = float(df["Close"].iloc[-1])

                if action == "BUY":
                    engine.buy(stock, price, quantity)

                elif action == "SELL":
                    engine.sell(stock, price, quantity)

            engine.rebuild_from_csv()

        # -------- AI AUTO TRADE --------
        if "auto_trade" in request.form:

            for stock in stocks:

                data = get_final_signal(stock)
                signal = data["signal"].upper()
                confidence = data["confidence"]

                if confidence < 0.6:
                    continue

                df = fetch_stock_data(stock)
                if df is None:
                    continue

                price = float(df["Close"].iloc[-1])

                if "SELL" in signal:
                    pos = engine.holdings.get(stock)
                    if pos:
                        qty = int(pos["quantity"] * 0.5)
                        if qty > 0:
                            engine.sell(stock, price, qty, trade_type="AUTO")

                elif "BUY" in signal:
                    budget = engine.balance * 0.1
                    qty = int(budget // price)
                    qty = min(qty, 10)

                    if qty > 0:
                        engine.buy(stock, price, qty, trade_type="AUTO")

                auto_trade_log.append({
                    "stock": stock,
                    "signal": signal,
                    "confidence": round(confidence, 2)
                })

            engine.rebuild_from_csv()

    # =====================
    # PORTFOLIO CALCULATION
    # =====================
    balance = engine.balance
    holdings = engine.holdings
    trade_history = engine.trade_history

    total_value = balance
    prices = {}

    for stock in holdings:
        df = fetch_stock_data(stock)
        if df is not None:
            price = float(df["Close"].iloc[-1])
            prices[stock] = price
            total_value += price * holdings[stock]["quantity"]

    # =====================
    # MULTI STOCK SIGNALS
    # =====================
    multi_results, latest_results = run_multi_stock_analysis(stocks, latest_results=None)

    return render_template(
        "paper.html",
        result=result,
        auto_trade_log=auto_trade_log,
        balance=balance,
        total_value=total_value,
        holdings=holdings,
        trade_history=trade_history,
        multi_results=multi_results,
        prices=prices
    )

from config import LIVE_TRADING
from ml_code.alpaca_client import buy_stock, sell_stock, get_positions

@app.route("/stock/<symbol>", methods=["GET", "POST"])
def stock_detail(symbol):

    if "user_id" not in session:
        return redirect("/login")

    user = get_user_by_id(session["user_id"])
    api = get_user_api(user[3], user[4])

    message = None

    # =====================
    # BUY / SELL
    # =====================
    if request.method == "POST":

        action = request.form.get("action")

        if action == "buy":
            buy_stock(api, symbol, 1)
            message = f"Bought {symbol}"

        elif action == "sell":
            sell_stock(api, symbol, 1)
            message = f"Sold {symbol}"

        return redirect(url_for("stock_detail", symbol=symbol))

    # =====================
    # MODEL RESULT
    # =====================
    result = latest_results.get(symbol)

    if not result:
        result = run_full_pipeline(symbol)
        latest_results[symbol] = result

    # =====================
    # PRICE DATA
    # =====================
    df = fetch_stock_data(symbol)

    if df is None:
        return f"No data for {symbol}"

    prices = df["Close"].tolist()
    dates = df.index.strftime("%Y-%m-%d").tolist()

    # =====================
    # HOLDINGS (USER-SPECIFIC)
    # =====================
    holding_qty = 0

    try:
        positions = get_positions(api)
        for pos in positions:
            if pos.symbol == symbol:
                holding_qty = float(pos.qty)
    except:
        pass

    return render_template(
        "stock.html",
        symbol=symbol,
        result=result,
        prices=prices,
        dates=dates,
        message=message,
        holding_qty=holding_qty,
        live_mode=True
    )

from ml_code.alpaca_client import get_account, get_positions, buy_stock, sell_stock

@app.route("/alpaca", methods=["GET", "POST"])
def alpaca_page():

    if "user_id" not in session:
        return redirect("/login")

    user = get_user_by_id(session["user_id"])
    api = get_user_api(user[3], user[4])

    message = None

    if request.method == "POST":

        symbol = request.form.get("symbol")
        qty = int(request.form.get("qty", 1))
        action = request.form.get("action")

        if action == "buy":
            buy_stock(api, symbol, qty)
            message = f"Bought {qty} {symbol}"

        elif action == "sell":
            sell_stock(api, symbol, qty)
            message = f"Sold {qty} {symbol}"

    account = get_account(api)
    positions = get_positions(api)

    return render_template(
        "alpaca.html",
        account=account,
        positions=positions,
        message=message
    )

from flask import request, redirect, url_for

from config import LIVE_TRADING
from ml_code.alpaca_client import buy_stock, sell_stock

DEMO_MODE = False  # same toggle


@app.route("/run_auto_trade", methods=["POST"])
def run_auto_trade():

    if "user_id" not in session:
        return redirect("/login")

    user = get_user_by_id(session["user_id"])
    api = get_user_api(user[3], user[4])

    stocks = ["AAPL", "MSFT", "TSLA"]

    auto_trades = []

    for stock in stocks:

        try:
            result = run_full_pipeline(stock)

            if not result or "error" in result:
                continue

            direction = result.get("direction")
            confidence = float(result.get("confidence", 0))

            print(f"{stock} → {direction} ({confidence})")

            # =========================
            # 🔥 DEMO MODE
            # =========================
            if DEMO_MODE:
                print(f"⚡ DEMO MODE → BUY {stock}")
                buy_stock(api, stock, 1)
                auto_trades.append(f"BUY {stock}")
                continue

            # =========================
            # NORMAL LOGIC
            # =========================
            if direction == "UP" and confidence > 0.55:
                buy_stock(api, stock, 1)
                auto_trades.append(f"BUY {stock}")

            elif direction == "DOWN" and confidence > 0.55:
                sell_stock(api, stock, 1)
                auto_trades.append(f"SELL {stock}")

        except Exception as e:
            print(f"❌ Error for {stock}: {e}")

    print("🔥 Trades:", auto_trades)

    return redirect(url_for("dashboard"))

if __name__ == "__main__":
    app.run()

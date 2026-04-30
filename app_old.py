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




@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():

    result = None
    auto_trade_log = []
    stocks = ["AAPL", "MSFT", "TSLA"]

    if request.method == "POST":

        if "stock" in request.form:
            stock = request.form.get("stock")
            result = run_full_pipeline(stock)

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
                    "confidence": confidence
                })

            engine.rebuild_from_csv()

    multi_results, latest_results = run_multi_stock_analysis(stocks)

    prices = {}
    for stock in stocks:
        df = fetch_stock_data(stock)
        if df is not None:
            prices[stock] = float(df["Close"].iloc[-1])

    # ---------------- PORTFOLIO DATA ----------------
    # ---------------- PORTFOLIO DATA ----------------
    engine.rebuild_from_csv()

    balance = engine.balance
    holdings = engine.holdings
    total_value = engine.get_portfolio_value(prices)

    from ml_code.csv_manager import read_trades
    trades = read_trades()

    # DEBUG (optional)
    print("BALANCE:", balance)
    print("HOLDINGS:", holdings)
    return render_template(
    "dashboard.html",
    result=result,
    multi_results=multi_results,
    auto_trade_log=auto_trade_log,
    prices=prices,

    # 🔥 ADD THESE
    balance=balance,
    holdings=holdings,
    total_value=total_value,
    trades=trades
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

@app.route("/stock/<symbol>", methods=["GET", "POST"])
def stock_detail(symbol):

    global latest_results

    message = None

    # =====================
    # 🔥 HANDLE BUY / SELL
    # =====================
    if request.method == "POST":

        action = request.form.get("action")

        df = fetch_stock_data(symbol)
        if df is None:
            return f"No data for {symbol}"

        price = float(df["Close"].iloc[-1])

        if action == "buy":
            engine.buy(symbol, price, 5)
            message = f"Bought {symbol} successfully"

        elif action == "sell":
            engine.sell(symbol, price, 5)
            message = f"Sold {symbol} successfully"

        # 🔥 refresh state
        engine.rebuild_from_csv()

    # =====================
    # 🔥 USE SAME RESULT AS DASHBOARD
    # =====================
    result = latest_results.get(symbol)

    if not result:
        result = run_full_pipeline(symbol)
        latest_results[symbol] = result

    # =====================
    # 🔥 FETCH DATA FOR CHART
    # =====================
    df = fetch_stock_data(symbol)

    if df is None:
        return f"No data for {symbol}"

    prices = df["Close"].tolist()
    dates = df.index.strftime("%Y-%m-%d").tolist()

    return render_template(
        "stock.html",
        symbol=symbol,
        result=result,
        prices=prices,
        dates=dates,
        message=message
    )

from ml_code.alpaca_client import get_account, get_positions, buy_stock, sell_stock

@app.route("/alpaca", methods=["GET", "POST"])
def alpaca_page():

    message = None

    if request.method == "POST":

        symbol = request.form.get("symbol")
        qty = int(request.form.get("qty", 1))
        action = request.form.get("action")

        if action == "buy":
            buy_stock(symbol, qty)
            message = f"Bought {qty} shares of {symbol}"

        elif action == "sell":
            sell_stock(symbol, qty)
            message = f"Sold {qty} shares of {symbol}"

    account = get_account()
    positions = get_positions()

    return render_template(
        "alpaca.html",
        account=account,
        positions=positions,
        message=message
    )

from flask import request, redirect, url_for

@app.route("/run_auto_trade", methods=["POST"])
def run_auto_trade():

    stocks = ["AAPL", "MSFT", "TSLA"]

    auto_trades = []

    for stock in stocks:
        result = run_full_pipeline(stock)

        if not result or "error" in result:
            continue

        direction = result.get("direction")
        confidence = float(result.get("confidence", 0))

        df = fetch_stock_data(stock)
        if df is None:
            continue

        price = float(df["Close"].iloc[-1])

        print(f"{stock} → Dir: {direction}, Conf: {confidence:.2f}")

        # 🔥 NEW LOGIC (WORKING)
        if direction == "UP" and confidence > 0.55:
            engine.buy(stock, price, 1, trade_type="AUTO")
            auto_trades.append(f"BUY {stock}")
            print("✅ BUY executed:", stock)

        elif direction == "DOWN" and confidence > 0.55:
            engine.sell(stock, price, 1, trade_type="AUTO")
            auto_trades.append(f"SELL {stock}")
            print("✅ SELL executed:", stock)

    print("✅ Auto trading complete:", auto_trades)

    # 🔥 THIS IS THE KEY FIX
    source = request.form.get("source")

    if source == "dashboard":
        return redirect(url_for("dashboard"))
    else:
        return redirect(url_for("paper_trading"))

if __name__ == "__main__":
    app.run(debug=True)
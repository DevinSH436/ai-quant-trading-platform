# ml_code/main_engine.py

import pandas as pd

from config import FEATURE_COLUMNS, TRAIN_SPLIT_RATIO
from data_fetch import fetch_stock_data
from feature_engineering import generate_features, split_data, balance_data
from model_training import (
    initialize_models,
    train_models,
    evaluate_models,
    select_best_model,
    predict_latest,
    get_feature_importance
)
from signal_engine import generate_trade_signal, generate_advanced_signal
from backtester import run_backtest
from sklearn.preprocessing import StandardScaler

FEATURE_COLUMNS = [
    "Returns",
    "SMA_10",
    "SMA_50",
    "EMA_10",
    "Volatility",
    "RSI"
]

STOCK_PROFILES = {
    "TSLA": {
        "buy_threshold": 0.6,
        "sell_threshold": 0.4,
        "confidence_scale": 1.0
    },
    "AAPL": {
        "buy_threshold": 0.55,
        "sell_threshold": 0.45,
        "confidence_scale": 1.0
    },
    "MSFT": {
        "buy_threshold": 0.55,
        "sell_threshold": 0.45,
        "confidence_scale": 1.0
    }
}


def run_full_pipeline(stock):

    print(f"\n🔥 Running pipeline for {stock}")

    try:
        # -----------------------------
        # 📡 FETCH DATA
        # -----------------------------
        df_raw = fetch_stock_data(stock)

        if df_raw is None:
            return {"error": "Data fetch failed"}

        # -----------------------------
        # ⚙️ FEATURE ENGINEERING
        # -----------------------------
        df = generate_features(df_raw)

        if df is None or len(df) < 20:
            return {"error": "Not enough data"}

        # -----------------------------
        # 📊 SPLIT DATA (TIME-BASED)
        # -----------------------------
        X_train, X_test, y_train, y_test = split_data(
            df,
            FEATURE_COLUMNS,
            TRAIN_SPLIT_RATIO
        )

        # -----------------------------
        # 🔄 SCALER
        # -----------------------------
        from sklearn.preprocessing import StandardScaler

        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)

        # -----------------------------
        # 🤖 TRAIN MODELS
        # -----------------------------
        models = initialize_models()

        trained_models = {}
        for name, model in models.items():
            model.fit(X_train_scaled, y_train)
            trained_models[name] = model

        # -----------------------------
        # 📈 EVALUATE MODELS
        # -----------------------------
        evaluation_results = evaluate_models(
            trained_models,
            X_test_scaled,
            y_test
        )

        # -----------------------------
        # 🏆 SELECT BEST MODEL
        # -----------------------------
        best_model, best_model_name = select_best_model(
            trained_models,
            evaluation_results
        )

        # -----------------------------
        # 🔮 PREDICT LATEST
        # -----------------------------
        latest_features = df[FEATURE_COLUMNS].iloc[-1:].values

        prediction, confidence, raw_proba = predict_latest(
            best_model,
            latest_features,
            scaler,
            stock
        )

        # -----------------------------
        # 📊 DIRECTION
        # -----------------------------
        if prediction == -1:
            direction = "NEUTRAL"
        else:
            direction = "UP" if prediction == 1 else "DOWN"

        # -----------------------------
        # 📊 EXTRA DATA
        # -----------------------------
        latest_row = df.iloc[-1]

        momentum = float(latest_row.get("Momentum", 0))
        volatility = float(latest_row.get("Volatility", 0))

        # -----------------------------
        # 🚦 SIGNAL
        # -----------------------------
        advanced_signal = generate_advanced_signal(
            prediction,
            confidence,
            momentum,
            volatility
        )

        # -----------------------------
        # 📉 BACKTEST (SAFE)
        # -----------------------------
        try:
            backtest_results, portfolio_series, trade_log = run_backtest(
                df,
                best_model,
                FEATURE_COLUMNS
            )
        except Exception as e:
            print(f"❌ Backtest failed: {e}")
            backtest_results = {
                "Final Capital": 0,
                "Total Return %": 0,
                "Sharpe Ratio": 0,
                "Max Drawdown %": 0
            }
            trade_log = []

        # -----------------------------
        # ✅ FINAL OUTPUT
        # -----------------------------
        return {
            "stock": stock,
            "best_model": best_model_name,
            "direction": direction,
            "confidence": float(confidence),
            "raw_probability": float(raw_proba),
            "advanced_signal": advanced_signal,
            "evaluation": evaluation_results,
            "backtest": backtest_results,
            "trade_log": trade_log
        }

    except Exception as e:
        print(f"❌ Error processing {stock}: {e}")
        return {"error": str(e)}


from ml_code.risk_manager import apply_risk_management
from ml_code.news import get_news_sentiment


def get_final_signal(stock):

    result = run_full_pipeline(stock)

    # 🔥 DEBUG
    print("PIPELINE RESULT:", stock, result)

    if not result:
        return {
            "signal": "HOLD",
            "confidence": 0.0,
            "direction": "UP"
        }

    return {
        "signal": result.get("advanced_signal", "HOLD"),
        "confidence": float(result.get("confidence", 0)),
        "direction": result.get("direction", "UP")
    }

from ml_code.news import get_news_sentiment

def run_multi_stock_analysis(stocks, latest_results=None):

    if latest_results is None:
        latest_results = {}   # ✅ FIX

    results = []

    for stock in stocks:
        try:
            result = run_full_pipeline(stock)

            if not result or "error" in result:
                results.append({
                    "stock": stock,
                    "direction": "N/A",
                    "confidence": 0.0,
                    "signal": "HOLD",
                    "news": "N/A"
                })
                continue

            # ✅ SAFE NOW
            latest_results[stock] = result

            news_sentiment = get_news_sentiment(stock)

            confidence = round(float(result.get("confidence", 0)), 2)

            results.append({
                "stock": stock,
                "direction": result.get("direction", "N/A"),
                "confidence": confidence,
                "signal": result.get("advanced_signal", "HOLD"),
                "news": news_sentiment
            })

        except Exception as e:
            print(f"❌ Multi-stock failed for {stock}: {e}")

            results.append({
                "stock": stock,
                "direction": "N/A",
                "confidence": 0.0,
                "signal": "HOLD",
                "news": "N/A"
            })

    return results, latest_results   # ✅ RETURN BOTH

def get_trading_signal(stock):

    result = run_full_pipeline(stock)

    if not result:
        return "HOLD"

    # 🔥 USE SAME SIGNAL AS DASHBOARD
    return result.get("advanced_signal", "HOLD")
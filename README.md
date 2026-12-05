<div align="center">

# Stock AI Trading System

**An end-to-end machine learning pipeline that turns daily market data into confidence-gated trade signals, backtests them, and paper trades through Alpaca from a Flask dashboard.**

![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-000000?logo=flask&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-F7931E?logo=scikitlearn&logoColor=white)
![XGBoost](https://img.shields.io/badge/XGBoost-189FDD)
![pandas](https://img.shields.io/badge/pandas-150458?logo=pandas&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?logo=postgresql&logoColor=white)
![Alpaca](https://img.shields.io/badge/Alpaca-Paper%20Trading-FFD700)

</div>

---

## 📌 Overview

Stock AI pulls two years of daily OHLCV bars from the Alpaca market-data API, engineers technical indicators, and trains four classifiers to predict whether a stock's price will be higher three trading days later. The model with the best hold-out accuracy is selected automatically, and its predicted class probability becomes a confidence score that gates BUY / SELL / HOLD signals. Each run is also backtested, and signals can be executed against an Alpaca paper-trading account, either from the web dashboard or by a background scheduler.

## ✨ Features

- **Market data ingestion** from Alpaca (daily bars, IEX feed, rolling two-year window)
- **Feature engineering**: returns, SMA(10), SMA(50), EMA(10), rolling volatility, RSI(14), 5-day momentum and an SMA(10) minus SMA(50) trend spread
- **Four-model comparison**: Logistic Regression, Random Forest, Gradient Boosting and XGBoost, each scored on accuracy, precision, recall and F1
- **Automatic model selection** by test-set accuracy on a chronological 80/20 split
- **Confidence-gated signals**: STRONG BUY / BUY / HOLD / SELL / STRONG SELL from model probability plus momentum
- **Backtesting** with final capital, total return, Sharpe ratio and maximum drawdown, plus a per-trade log
- **Headline sentiment** per ticker from NewsAPI, shown alongside each signal
- **Multi-user Flask web app**: sign-up / login, per-user Alpaca paper accounts, portfolio and order views, per-stock price charts (Chart.js)
- **Two trading modes**: a local simulated portfolio ($100k, persisted to CSV) and real Alpaca **paper** orders
- **Scheduled auto-trading** every 5 minutes for all registered users, runnable as a separate worker process

## 🏗️ Architecture

```mermaid
flowchart LR
    A["Alpaca Market Data<br/>(daily bars)"] --> B["data_fetch.py"]
    B --> C["feature_engineering.py<br/>indicators + 3-day target"]
    C --> D["model_training.py<br/>LR / RF / GB / XGBoost"]
    D --> E{"Best model<br/>by accuracy"}
    E --> F["predict_latest<br/>confidence score"]
    F --> G["signal_engine.py<br/>gated signals"]
    E --> H["backtester.py<br/>Sharpe / drawdown"]
    N["NewsAPI headlines"] --> S["news.py<br/>sentiment"]

    subgraph Orchestration
        M["ml_code/main_engine.py"]
    end
    B -.-> M
    G --> M
    H --> M
    S --> M

    M --> W["Flask app (app.py)"]
    M --> T["auto_trader.py<br/>every 5 min"]
    W --> P["Local paper engine<br/>data/trades.csv"]
    W --> AP["Alpaca Paper API<br/>orders + positions"]
    T --> AP
    W <--> DB[("PostgreSQL<br/>users")]
    T --> DB
```

## 🧰 Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.11 |
| Data and features | pandas, NumPy |
| Machine learning | scikit-learn (LogisticRegression, RandomForest, GradientBoosting, StandardScaler, metrics), XGBoost |
| Market data and brokerage | Alpaca (`alpaca-trade-api`), paper-trading endpoint |
| News | NewsAPI via `requests` |
| Web | Flask, Jinja2 templates, Tailwind CSS (CDN), Chart.js |
| Persistence | PostgreSQL via `psycopg2` (users), CSV (local paper trades) |
| Scheduling | `schedule` |
| Deployment | Gunicorn, `Procfile` with `web` and `worker` processes |

## 📁 Project Structure

```text
ai-quant-trading-platform/
├── app.py                    # Flask app: auth, dashboard, paper trading, Alpaca routes
├── config.py                 # Env-based keys, tickers, split ratio, thresholds
├── data_fetch.py             # Alpaca daily-bar download -> OHLCV DataFrame
├── feature_engineering.py    # Indicators, 3-day forward target, time-based split
├── model_training.py         # Model zoo, evaluation, best-model selection, prediction
├── signal_engine.py          # Probability + momentum -> trade signal
├── backtester.py             # Long-only portfolio simulation and risk metrics
├── scheduler.py              # Worker entry point for the auto-trading loop
├── logger.py / utils.py      # File logger and indicator/metric helpers
├── ml_code/
│   ├── main_engine.py        # Orchestrates fetch -> features -> train -> signal -> backtest
│   ├── auto_trader.py        # Multi-user scheduled trading on Alpaca paper accounts
│   ├── paper_trading.py      # Local simulated portfolio (rebuilt from CSV)
│   ├── alpaca_client.py      # Per-user Alpaca REST client, orders, positions
│   ├── database.py           # PostgreSQL users table
│   ├── news.py               # NewsAPI headline sentiment
│   ├── risk_manager.py       # Confidence / volatility / news risk filter (not yet wired in)
│   └── csv_manager.py        # Trade log persistence
├── templates/                # Jinja2 pages (dashboard, paper, stock, backtest, ...)
├── data/                     # trades.csv / predictions.csv
├── Procfile                  # web: gunicorn app:app | worker: python scheduler.py
└── requirements.txt
```

## 🚀 Getting Started

### Prerequisites

- Python 3.11
- A PostgreSQL database
- An [Alpaca](https://alpaca.markets/) account with paper-trading API keys
- A [NewsAPI](https://newsapi.org/) key (optional; sentiment falls back to neutral on error)

### Installation

```bash
git clone https://github.com/DevinSH436/ai-quant-trading-platform.git
cd ai-quant-trading-platform
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### Environment variables

| Variable | Purpose |
|---|---|
| `ALPACA_API_KEY` | Alpaca key used for market-data requests |
| `ALPACA_SECRET_KEY` | Alpaca secret used for market-data requests |
| `DATABASE_URL` | PostgreSQL connection string; the `users` table is created on startup |
| `FLASK_SECRET_KEY` | Signs session cookies. If unset, a random key is generated at startup and sessions reset on restart |
| `NEWSAPI_KEY` | Optional. Enables headline sentiment; without it sentiment is neutral |

Passwords are stored as salted Werkzeug (scrypt) hashes. Accounts created before hashing was added are upgraded automatically on their next login.

Each user supplies their own Alpaca paper keys at sign-up; those are used for account, position and order calls.

### Run

```bash
# Development server
python app.py

# Production-style (matches the Procfile)
gunicorn app:app        # web process
python scheduler.py     # worker: auto-trading loop every 5 minutes
```

Open the app, create an account at `/signup`, log in, and the dashboard at `/dashboard` will run the pipeline for AAPL, MSFT and TSLA.

> [!WARNING]
> Importing `app.py` also starts the auto-trading scheduler in a background thread, and `ml_code/auto_trader.py` currently ships with `DEMO_MODE = True`, which places a 1-share market **buy** for each tracked ticker on every registered user's Alpaca paper account each cycle. Set it to `False` to use the confidence-based logic. All orders go to `paper-api.alpaca.markets`.

## 🔬 How It Works

### 1. Features and target
`generate_features` adds returns, SMA(10/50), EMA(10), 10-day rolling volatility of returns, RSI(14), 5-day momentum and a trend spread. The label is binary: `1` if the close three bars ahead is above today's close. The model is trained on `Returns, SMA_10, SMA_50, EMA_10, Volatility, RSI`; momentum and volatility are used later in signal gating.

### 2. Model training and selection
Data is split **chronologically** (first 80% train, last 20% test) to avoid look-ahead leakage, then standardised with a `StandardScaler` fitted on the training slice only. Four classifiers are trained:

| Model | Key settings |
|---|---|
| Logistic Regression | `class_weight="balanced"`, `max_iter=1000` |
| Random Forest | 100 trees, `class_weight="balanced"` |
| Gradient Boosting | scikit-learn defaults |
| XGBoost | 300 trees, `learning_rate=0.05`, `max_depth=5`, row/column subsampling 0.8 |

Each is scored on accuracy, precision, recall and F1, and the highest-accuracy model is used for prediction. Training happens on demand per ticker, so the selected model can differ between stocks and between runs.

### 3. Confidence-gated signals
For the most recent bar, the selected model's `predict_proba` gives the predicted class and its probability, used as the confidence score. Confidence below **0.55** collapses the prediction to NEUTRAL. `generate_advanced_signal` then applies:

| Condition | Signal |
|---|---|
| Up, confidence > 0.70, momentum > 0 | STRONG BUY |
| Down, confidence > 0.70, momentum < 0 | STRONG SELL |
| Up, confidence > 0.55 | BUY |
| Down, confidence > 0.55 | SELL |
| Otherwise | HOLD |

The local paper-trading "AI auto trade" button acts only on signals with confidence of at least 0.60, buying with up to 10% of cash (max 10 shares) and selling half of an existing position.

### 4. Backtesting
`run_backtest` replays the selected model's predictions over the engineered history with $100,000 starting capital: go all-in long on an "up" prediction, exit to cash on a "down" prediction. It reports final capital, total return, a per-period Sharpe ratio (mean / std of portfolio returns, not annualised) and maximum peak-to-trough drawdown, plus a trade log with entry/exit prices. The replay covers the full history, including the training window, so results are in-sample and optimistic.

### 5. Execution
- **Local paper engine**: a simulated $100k portfolio with average-cost tracking, persisted to `data/trades.csv` and rebuilt from it on each request.
- **Alpaca paper trading**: per-user REST clients submit market orders (`gtc`) and read account cash, portfolio value, positions and recent orders for the dashboard.
- **Scheduler**: every 5 minutes, `auto_trader.py` loads all users from PostgreSQL, computes signals for AAPL, MSFT and TSLA, and sizes buys by confidence (up to 10 shares) and sells by a confidence-scaled fraction of the position.

## 🗺️ Roadmap

- Wire the existing `risk_manager.py` filter (volatility cap, news veto, position control) into live order flow
- Move to walk-forward, out-of-sample backtesting with annualised Sharpe and transaction costs
- Cache trained models per ticker instead of retraining on every page load
- Encrypt users' Alpaca API keys at rest and add CSRF protection to the forms

## 👤 Author

**Devin Shiv** · M.Sc. Computer Science (AI/ML)
GitHub: [@DevinSH436](https://github.com/DevinSH436)

> This project is for educational purposes and paper trading only. It is not financial advice.

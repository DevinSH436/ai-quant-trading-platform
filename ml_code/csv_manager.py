# ml_code/csv_manager.py

import csv
import os
from datetime import datetime

TRADES_FILE = "data/trades.csv"


def ensure_files_exist():
    os.makedirs("data", exist_ok=True)

    if not os.path.exists(TRADES_FILE):
        with open(TRADES_FILE, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["date", "stock", "action", "price", "quantity"])



def save_trade(stock, action, price, quantity, trade_type="MANUAL"):

    with open(TRADES_FILE, mode="a", newline="") as file:
        writer = csv.writer(file)

        writer.writerow([
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            stock,
            action,
            price,
            quantity,
            trade_type
        ])


def read_trades():

    trades = []

    try:
        with open(TRADES_FILE, mode="r") as file:
            reader = csv.reader(file)

            for row in reader:

                # 🔥 SKIP HEADER ROW
                if row[0] == "date":
                    continue

                # 🔥 SKIP BAD / EMPTY ROWS
                if len(row) < 5:
                    continue

                try:
                    trades.append({
                        "date": row[0],
                        "stock": row[1],
                        "action": row[2],
                        "price": float(row[3]),
                        "quantity": int(row[4]),
                        "type": row[5] if len(row) > 5 else "MANUAL"
                    })
                except:
                    print(f"⚠️ Skipping bad row: {row}")

    except FileNotFoundError:
        pass

    return trades
from ml_code.csv_manager import save_trade, read_trades


class PaperTradingEngine:

    def __init__(self, initial_balance=100000):
        self.initial_balance = initial_balance
        self.balance = initial_balance
        self.holdings = {}
        self.trade_history = []

    # =========================
    # BUY
    # =========================
    def buy(self, stock, price, quantity, trade_type="MANUAL"):

        cost = price * quantity

        if self.balance < cost:
            print("❌ Not enough balance to buy")
            return

        self.balance -= cost

        if stock not in self.holdings:
            self.holdings[stock] = {
                "quantity": quantity,
                "avg_price": price
            }
        else:
            current = self.holdings[stock]
            total_qty = current["quantity"] + quantity

            new_avg = (
                (current["avg_price"] * current["quantity"] + price * quantity)
                / total_qty
            )

            self.holdings[stock]["quantity"] = total_qty
            self.holdings[stock]["avg_price"] = new_avg

        self.save_trade(stock, "BUY", price, quantity, trade_type)

    # =========================
    # SELL
    # =========================
    def sell(self, stock, price, quantity, trade_type="MANUAL"):

        if stock not in self.holdings:
            print("❌ No holdings to sell")
            return

        if self.holdings[stock]["quantity"] < quantity:
            print("❌ Not enough shares to sell")
            return

        self.holdings[stock]["quantity"] -= quantity
        self.balance += price * quantity

        if self.holdings[stock]["quantity"] == 0:
            del self.holdings[stock]

        self.save_trade(stock, "SELL", price, quantity, trade_type)

    # =========================
    # SAVE TRADE
    # =========================
    def save_trade(self, stock, action, price, quantity, trade_type="MANUAL"):

        trade_str = f"{action} {stock} @ {price:.2f} ({quantity}) [{trade_type}]"
        self.trade_history.append(trade_str)

        save_trade(
            stock,
            action,
            float(price),
            int(quantity),
            trade_type
        )
    # =========================
    # REBUILD FROM CSV
    # =========================
    def rebuild_from_csv(self):

        trades = read_trades()

        self.balance = self.initial_balance
        self.holdings = {}
        self.trade_history = []

        for trade in trades:

            stock = trade["stock"]
            action = trade["action"]
            price = float(trade["price"])
            quantity = int(trade["quantity"])
            trade_type = trade.get("type", "MANUAL")

            # rebuild history string
            trade_str = f"{action} {stock} @ {price:.2f} ({quantity}) [{trade_type}]"
            self.trade_history.append(trade_str)

            if action == "BUY":

                cost = price * quantity
                self.balance -= cost

                if stock in self.holdings:
                    current = self.holdings[stock]
                    total_qty = current["quantity"] + quantity

                    new_avg = (
                        (current["avg_price"] * current["quantity"] + price * quantity)
                        / total_qty
                    )

                    self.holdings[stock]["quantity"] = total_qty
                    self.holdings[stock]["avg_price"] = new_avg
                else:
                    self.holdings[stock] = {
                        "quantity": quantity,
                        "avg_price": price
                    }

            elif action == "SELL":

                if stock in self.holdings:
                    self.holdings[stock]["quantity"] -= quantity
                    self.balance += price * quantity

                    if self.holdings[stock]["quantity"] <= 0:
                        del self.holdings[stock]

    # =========================
    # PORTFOLIO VALUE
    # =========================
    def get_portfolio_value(self, current_prices):

        total = self.balance

        for stock, data in self.holdings.items():
            if stock in current_prices:
                total += data["quantity"] * current_prices[stock]

        return total

    # =========================
    # HELPER (OPTIONAL)
    # =========================
    def get_holdings_list(self):

        return [
            {
                "symbol": stock,
                "qty": data["quantity"],
                "avg_price": data["avg_price"]
            }
            for stock, data in self.holdings.items()
        ]
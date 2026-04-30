import alpaca_trade_api as tradeapi

BASE_URL = "https://paper-api.alpaca.markets"


# ----------------------------
# 🔥 CREATE API PER USER
# ----------------------------
def get_user_api(api_key, api_secret):
    return tradeapi.REST(api_key, api_secret, BASE_URL, api_version='v2')


# ----------------------------
# ACCOUNT
# ----------------------------
def get_account(api):
    return api.get_account()


# ----------------------------
# ORDERS
# ----------------------------
def get_orders(api):
    return api.list_orders(status="all", limit=50)


# ----------------------------
# POSITIONS
# ----------------------------
def get_positions(api):
    return api.list_positions()


# ----------------------------
# BUY
# ----------------------------
def buy_stock(api, symbol, qty):
    return api.submit_order(
        symbol=symbol,
        qty=qty,
        side='buy',
        type='market',
        time_in_force='gtc'
    )


# ----------------------------
# SELL
# ----------------------------
def sell_stock(api, symbol, qty):
    return api.submit_order(
        symbol=symbol,
        qty=qty,
        side='sell',
        type='market',
        time_in_force='gtc'
    )
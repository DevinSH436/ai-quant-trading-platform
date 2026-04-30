from ml_code.alpaca_client import get_account, get_positions

def get_portfolio_data(api):

    account = get_account(api)
    positions = get_positions(api)

    holdings = {}

    for pos in positions:
        holdings[pos.symbol] = {
            "quantity": float(pos.qty),
            "avg_price": float(pos.avg_entry_price)
        }

    return {
        "balance": float(account.cash),
        "total_value": float(account.portfolio_value),
        "holdings": holdings
    }
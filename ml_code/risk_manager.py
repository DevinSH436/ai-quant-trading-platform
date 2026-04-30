def apply_risk_management(signal, confidence, volatility, news_sentiment, holdings, stock):

    # Normalize
    signal = signal.upper()

    # ---------------- CONFIDENCE FILTER ----------------
    if confidence < 0.6:
        return "HOLD"

    # ---------------- VOLATILITY CHECK ----------------
    if volatility > 0.05:
        return "HOLD"

    # ---------------- NEWS SENTIMENT ----------------
    # news_sentiment: +1 (positive), -1 (negative), 0 (neutral)

    if "BUY" in signal and news_sentiment < 0:
        return "HOLD"

    if "SELL" in signal and news_sentiment > 0:
        return "HOLD"

    # ---------------- POSITION CONTROL ----------------
    if "BUY" in signal and stock in holdings:
        return "HOLD"

    # ---------------- FINAL SIGNAL ----------------
    return signal
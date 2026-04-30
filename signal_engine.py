# signal_engine.py

from config import CONFIDENCE_THRESHOLD
from utils import signal_score
from logger import logger


# ===============================
# GENERATE BASIC TRADE SIGNAL
# ===============================

def generate_trade_signal(prediction, confidence):

    prediction = int(prediction)
    confidence = float(confidence)

    if prediction == 1 and confidence > 0.5:
        return "BUY"
    elif prediction == 0 and confidence > 0.5:
        return "SELL"
    else:
        return "HOLD"


# ===============================
# GENERATE ADVANCED SIGNAL
# ===============================

def generate_advanced_signal(prediction, confidence, momentum, volatility):

    prediction = int(prediction)
    confidence = float(confidence)
    momentum = float(momentum)
    volatility = float(volatility)

    # 🔥 STRONG SIGNALS
    if prediction == 1 and confidence > 0.7 and momentum > 0:
        return "STRONG BUY"

    if prediction == 0 and confidence > 0.7 and momentum < 0:
        return "STRONG SELL"

    # 🟢 NORMAL SIGNALS
    if prediction == 1 and confidence > 0.55:
        return "BUY"

    if prediction == 0 and confidence > 0.55:
        return "SELL"

    # ⚠️ WEAK / NO CLEAR EDGE
    return "HOLD"
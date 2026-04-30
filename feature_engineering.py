# feature_engineering.py

import numpy as np
import pandas as pd

from utils import (
    calculate_rsi,
    calculate_momentum,
    calculate_volatility
)
from logger import logger


# ===============================
# FEATURE ENGINEERING PIPELINE
# ===============================

def generate_features(df):

    df = df.copy()

    # FEATURES
    df["Returns"] = df["Close"].pct_change()
    df["SMA_10"] = df["Close"].rolling(10).mean()
    df["SMA_50"] = df["Close"].rolling(50).mean()
    df["EMA_10"] = df["Close"].ewm(span=10).mean()
    df["Volatility"] = df["Returns"].rolling(10).std()
    df["Momentum"] = df["Close"] - df["Close"].shift(5)

    # RSI
    delta = df["Close"].diff()
    gain = (delta.where(delta > 0, 0)).rolling(14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(14).mean()
    rs = gain / loss
    df["RSI"] = 100 - (100 / (1 + rs))

    # TREND
    df["Trend"] = df["SMA_10"] - df["SMA_50"]

    # 🎯 SIMPLE + STABLE TARGET (IMPORTANT)
    df["Future_Return"] = df["Close"].shift(-3) / df["Close"] - 1
    df["Target"] = (df["Future_Return"] > 0).astype(int)

    df = df.dropna()

    return df

# ===============================
# TRAIN / TEST SPLIT FUNCTION
# ===============================
def split_data(df, feature_cols, split_ratio):

    split_index = int(len(df) * split_ratio)

    train = df.iloc[:split_index]
    test = df.iloc[split_index:]

    X_train = train[feature_cols]
    y_train = train["Target"]

    X_test = test[feature_cols]
    y_test = test["Target"]

    return X_train, X_test, y_train, y_test

from sklearn.utils import resample

def balance_data(df):

    majority = df[df["Target"] == 1]
    minority = df[df["Target"] == 0]

    if len(minority) == 0 or len(majority) == 0:
        return df

    minority_upsampled = resample(
        minority,
        replace=True,
        n_samples=len(majority),
        random_state=42
    )

    df_balanced = pd.concat([majority, minority_upsampled])
    return df_balanced.sample(frac=1)
# model_training.py

from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score

from logger import logger

from xgboost import XGBClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from xgboost import XGBClassifier

from sklearn.preprocessing import StandardScaler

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



def initialize_models():
    models = {
        "Logistic Regression": LogisticRegression(max_iter=1000, class_weight="balanced"),
        "Random Forest": RandomForestClassifier(n_estimators=100, class_weight="balanced"),
        "Gradient Boosting": GradientBoostingClassifier(),
        "XGBoost": XGBClassifier(
            n_estimators=300,
            learning_rate=0.05,
            max_depth=5,
            subsample=0.8,
            colsample_bytree=0.8,
            scale_pos_weight=1,  # auto handled by data size
            eval_metric='logloss'
        )
    }
    return models



def train_models(models, X_train, y_train):
    trained_models = {}

    for name, model in models.items():
        logger.info(f"Training {name}")
        model.fit(X_train, y_train)
        trained_models[name] = model

    return trained_models


# EVALUATION AAaaa

from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score

def evaluate_models(models, X_test, y_test):

    results = {}

    for name, model in models.items():

        try:
            y_pred = model.predict(X_test)

            acc = accuracy_score(y_test, y_pred)

            # 🔥 IMPORTANT: zero_division avoids 0/0 crash
            precision = precision_score(y_test, y_pred, zero_division=1)
            recall = recall_score(y_test, y_pred, zero_division=1)
            f1 = f1_score(y_test, y_pred, zero_division=1)

            results[name] = {
                "accuracy": round(acc, 3),
                "precision": round(precision, 3),
                "recall": round(recall, 3),
                "f1": round(f1, 3)
            }

        except Exception as e:
            print(f"❌ Error evaluating {name}: {e}")

            results[name] = {
                "accuracy": 0,
                "precision": 0,
                "recall": 0,
                "f1": 0
            }

    return results


# SELECT BEST MODEL

def select_best_model(trained_models, evaluation_results):
    best_model_name = max(
        evaluation_results,
        key=lambda x: evaluation_results[x]["accuracy"]
    )

    logger.info(f"Best model selected: {best_model_name}")

    return trained_models[best_model_name], best_model_name


# MAKE LATEST PREDICTION

def predict_latest(model, X, scaler, stock):

    X_scaled = scaler.transform(X)

    try:
        proba = model.predict_proba(X_scaled)[0][1]
        proba = float(proba)
    except:
        proba = 0.5

    # 🔥 get stock profile
    profile = STOCK_PROFILES.get(stock, {
        "buy_threshold": 0.6,
        "sell_threshold": 0.4,
        "confidence_scale": 1.0
    })

    buy_th = profile["buy_threshold"]
    sell_th = profile["sell_threshold"]
    scale = profile["confidence_scale"]

    # 🔥 adaptive prediction
    if proba > buy_th:
        prediction = 1
    elif proba < sell_th:
        prediction = 0
    else:
        prediction = -1  # HOLD zone

    # 🔥 adaptive confidence
    confidence = abs(proba - 0.5) * 2 * scale
    confidence = min(confidence, 1.0)

    return prediction, confidence, proba

# FEATURE IMPORTANCE

def get_feature_importance(model, feature_columns):
    if hasattr(model, "feature_importances_"):
        importance = model.feature_importances_
        return dict(zip(feature_columns, importance))
    else:
        return {}

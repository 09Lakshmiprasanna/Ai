import os
import sys
import json
import joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split, cross_val_score, StratifiedKFold
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from xgboost import XGBClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, confusion_matrix
from ml.config import RAW_DIR, MODEL_DIR, RANDOM_SEED, TEST_SIZE
from ml.preprocessing import load_graduate_admissions, preprocess_graduate_admissions

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def train_all_models():
    os.makedirs(MODEL_DIR, exist_ok=True)
    df = load_graduate_admissions()
    X, y_reg, y_cls = preprocess_graduate_admissions(df)

    # Stratified split for classification
    X_train, X_test, y_train, y_test = train_test_split(
        X, y_cls, test_size=TEST_SIZE, random_state=RANDOM_SEED, stratify=y_cls
    )

    # Fit scaler on training data only
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    models = {
        "logistic_regression": LogisticRegression(random_state=RANDOM_SEED, max_iter=1000),
        "random_forest": RandomForestClassifier(n_estimators=100, random_state=RANDOM_SEED),
        "svm": SVC(probability=True, random_state=RANDOM_SEED),
        "xgboost": XGBClassifier(random_state=RANDOM_SEED, eval_metric="logloss", use_label_encoder=False),
    }

    results = {}
    for name, model in models.items():
        if name in ("logistic_regression", "svm"):
            model.fit(X_train_scaled, y_train)
            y_pred = model.predict(X_test_scaled)
            y_proba = model.predict_proba(X_test_scaled)[:, 1]
        else:
            model.fit(X_train, y_train)
            y_pred = model.predict(X_test)
            y_proba = model.predict_proba(X_test)[:, 1]

        metrics = {
            "accuracy": float(accuracy_score(y_test, y_pred)),
            "precision": float(precision_score(y_test, y_pred, zero_division=0)),
            "recall": float(recall_score(y_test, y_pred, zero_division=0)),
            "f1": float(f1_score(y_test, y_pred, zero_division=0)),
            "roc_auc": float(roc_auc_score(y_test, y_proba)),
            "confusion_matrix": confusion_matrix(y_test, y_pred).tolist(),
        }
        results[name] = metrics

        # Save model
        if name in ("logistic_regression", "svm"):
            joblib.dump({"model": model, "scaler": scaler, "features": list(X.columns)}, f"{MODEL_DIR}/{name}.joblib")
        else:
            joblib.dump({"model": model, "scaler": None, "features": list(X.columns)}, f"{MODEL_DIR}/{name}.joblib")

    # Save results
    with open(f"{MODEL_DIR}/evaluation_results.json", "w") as f:
        json.dump(results, f, indent=2)

    # Save feature names
    with open(f"{MODEL_DIR}/feature_names.json", "w") as f:
        json.dump(list(X.columns), f)

    # Save scaler
    joblib.dump(scaler, f"{MODEL_DIR}/scaler.joblib")

    print(json.dumps(results, indent=2))
    return results


if __name__ == "__main__":
    train_all_models()
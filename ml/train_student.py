import os, sys, json, joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
from sklearn.metrics import (mean_absolute_error, mean_squared_error, r2_score,
                             accuracy_score, f1_score, roc_auc_score, confusion_matrix)
from ml.config import RAW_DIR, MODEL_DIR, RANDOM_SEED, TEST_SIZE
from ml.preprocessing_student import load_student_performance, preprocess_student_performance

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.makedirs(MODEL_DIR, exist_ok=True)

df = load_student_performance()
X, y_reg, y_cls, sensitive, cat_cols, num_cols = preprocess_student_performance(df, use_prior_grades=False)

# Regression task
X_train, X_test, y_train, y_test = train_test_split(X, y_reg, test_size=TEST_SIZE, random_state=RANDOM_SEED)

preprocessor = ColumnTransformer([
    ("num", StandardScaler(), num_cols),
    ("cat", OneHotEncoder(handle_unknown="ignore"), cat_cols),
])

reg_models = {
    "linear_regression": LinearRegression(),
    "random_forest_regressor": RandomForestRegressor(n_estimators=100, random_state=RANDOM_SEED),
}

reg_results = {}
for name, model in reg_models.items():
    pipe = Pipeline([("pre", preprocessor), ("model", model)])
    pipe.fit(X_train, y_train)
    y_pred = pipe.predict(X_test)
    reg_results[name] = {
        "mae": float(mean_absolute_error(y_test, y_pred)),
        "mse": float(mean_squared_error(y_test, y_pred)),
        "rmse": float(np.sqrt(mean_squared_error(y_test, y_pred))),
        "r2": float(r2_score(y_test, y_pred)),
    }
    joblib.dump(pipe, f"{MODEL_DIR}/student_{name}.joblib")

# Classification task (pass/fail)
X_train_c, X_test_c, y_train_c, y_test_c = train_test_split(X, y_cls, test_size=TEST_SIZE, random_state=RANDOM_SEED, stratify=y_cls)

cls_models = {
    "logistic_regression": LogisticRegression(max_iter=1000, random_state=RANDOM_SEED),
    "random_forest": RandomForestClassifier(n_estimators=100, random_state=RANDOM_SEED),
}

cls_results = {}
for name, model in cls_models.items():
    pipe = Pipeline([("pre", preprocessor), ("model", model)])
    pipe.fit(X_train_c, y_train_c)
    y_pred = pipe.predict(X_test_c)
    y_proba = pipe.predict_proba(X_test_c)[:, 1]
    cls_results[name] = {
        "accuracy": float(accuracy_score(y_test_c, y_pred)),
        "f1": float(f1_score(y_test_c, y_pred, zero_division=0)),
        "roc_auc": float(roc_auc_score(y_test_c, y_proba)),
        "confusion_matrix": confusion_matrix(y_test_c, y_pred).tolist(),
    }
    joblib.dump(pipe, f"{MODEL_DIR}/student_{name}_cls.joblib")

all_results = {"regression": reg_results, "classification": cls_results}
with open(f"{MODEL_DIR}/student_evaluation_results.json", "w") as f:
    json.dump(all_results, f, indent=2)

print(json.dumps(all_results, indent=2))
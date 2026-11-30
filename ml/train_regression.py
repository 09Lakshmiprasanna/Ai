import os, sys, json, joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.svm import SVR
from xgboost import XGBRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from ml.config import RAW_DIR, MODEL_DIR, RANDOM_SEED, TEST_SIZE
from ml.preprocessing import load_graduate_admissions, preprocess_graduate_admissions

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.makedirs(MODEL_DIR, exist_ok=True)

df = load_graduate_admissions()
X, y_reg, y_cls = preprocess_graduate_admissions(df)

# Use regression target
X_train, X_test, y_train, y_test = train_test_split(X, y_reg, test_size=TEST_SIZE, random_state=RANDOM_SEED)

scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

models = {
    "linear_regression": LinearRegression(),
    "ridge_regression": Ridge(alpha=1.0),
    "random_forest": RandomForestRegressor(n_estimators=100, random_state=RANDOM_SEED),
    "gradient_boosting": GradientBoostingRegressor(n_estimators=100, random_state=RANDOM_SEED),
    "svr": SVR(kernel='rbf'),
    "xgboost": XGBRegressor(n_estimators=100, random_state=RANDOM_SEED),
}

results = {}
for name, model in models.items():
    if name in ("linear_regression", "ridge_regression", "svr"):
        model.fit(X_train_scaled, y_train)
        y_pred = model.predict(X_test_scaled)
    else:
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)

    results[name] = {
        "mae": float(mean_absolute_error(y_test, y_pred)),
        "mse": float(mean_squared_error(y_test, y_pred)),
        "rmse": float(np.sqrt(mean_squared_error(y_test, y_pred))),
        "r2": float(r2_score(y_test, y_pred)),
    }

    if name in ("linear_regression", "ridge_regression", "svr"):
        joblib.dump({"model": model, "scaler": scaler, "features": list(X.columns), "task": "regression"}, f"{MODEL_DIR}/reg_{name}.joblib")
    else:
        joblib.dump({"model": model, "scaler": None, "features": list(X.columns), "task": "regression"}, f"{MODEL_DIR}/reg_{name}.joblib")

with open(f"{MODEL_DIR}/regression_results.json", "w") as f:
    json.dump(results, f, indent=2)

joblib.dump(scaler, f"{MODEL_DIR}/reg_scaler.joblib")

print(json.dumps(results, indent=2))
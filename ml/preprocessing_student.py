import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from ml.config import RAW_DIR, RANDOM_SEED, TEST_SIZE


def load_student_performance():
    df = pd.read_csv(f"{RAW_DIR}/student-mat.csv", sep=";")
    return df


def preprocess_student_performance(df, use_prior_grades=False):
    # Target: G3 (final grade). Also create pass/fail binary.
    df = df.copy()
    df["Pass"] = (df["G3"] >= 10).astype(int)

    # Features available at prediction time (before final exam)
    # Exclude G1, G2, G3 from features to prevent leakage unless explicitly allowed
    exclude = ["G3", "Pass"]
    if not use_prior_grades:
        exclude += ["G1", "G2"]

    # Sex is sensitive - exclude from predictive features, keep for fairness audit
    sensitive = ["sex"]

    X = df.drop(columns=exclude + sensitive)
    y_reg = df["G3"]
    y_cls = df["Pass"]
    sensitive_attr = df["sex"]

    # Identify categorical and numeric columns
    cat_cols = X.select_dtypes(include=["object"]).columns.tolist()
    num_cols = X.select_dtypes(include=["int64", "float64"]).columns.tolist()

    return X, y_reg, y_cls, sensitive_attr, cat_cols, num_cols
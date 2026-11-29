import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from ml.config import RAW_DIR, RANDOM_SEED, TEST_SIZE


def load_graduate_admissions():
    path = f"{RAW_DIR}/Admission_Predict_Ver1.1.csv"
    df = pd.read_csv(path)
    df.columns = df.columns.str.strip()
    return df


def preprocess_graduate_admissions(df):
    # Drop serial number
    for col in ["Serial No.", "Serial No"]:
        if col in df.columns:
            df = df.drop(columns=[col])
    # Binarize target for classification (threshold 0.7)
    df["Admitted"] = (df["Chance of Admit"] >= 0.7).astype(int)
    X = df.drop(columns=["Chance of Admit", "Admitted"])
    y_reg = df["Chance of Admit"]
    y_cls = df["Admitted"]
    return X, y_reg, y_cls


def split_data(X, y, test_size=TEST_SIZE, random_state=RANDOM_SEED, stratify=None):
    return train_test_split(X, y, test_size=test_size, random_state=random_state, stratify=stratify)
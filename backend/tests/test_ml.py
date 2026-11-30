import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import numpy as np
import pandas as pd
from ml.preprocessing import load_graduate_admissions, preprocess_graduate_admissions


def test_data_loading():
    df = load_graduate_admissions()
    assert len(df) > 0
    assert "Chance of Admit" in df.columns or "Chance of Admit " in [c.strip() for c in df.columns]


def test_preprocessing():
    df = load_graduate_admissions()
    X, y_reg, y_cls = preprocess_graduate_admissions(df)
    assert len(X) == len(y_reg)
    assert "Serial No" not in X.columns
    assert y_reg.min() >= 0
    assert y_reg.max() <= 1


def test_no_leakage():
    df = load_graduate_admissions()
    X, y_reg, y_cls = preprocess_graduate_admissions(df)
    assert "Chance of Admit" not in X.columns
    assert len(X.columns) == 7
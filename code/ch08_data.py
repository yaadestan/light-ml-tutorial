"""Chapter 08 - shared data preparation for the Telco churn dataset."""
from __future__ import annotations

import pandas as pd
from sklearn.compose import make_column_transformer
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from common import SEED, dataset_file


def load_telco() -> tuple[pd.DataFrame, pd.Series]:
    df = pd.read_csv(dataset_file("telco-churn", "Telco-Customer-Churn.csv"))
    # 11 rows have a blank TotalCharges: those are customers with tenure == 0
    # (nothing billed yet), so 0 is the honest value.
    df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce").fillna(0.0)
    y = (df["Churn"] == "Yes").astype(int)
    X = df.drop(columns=["customerID", "Churn"])
    return X, y


def split_three(X: pd.DataFrame, y: pd.Series):
    """60% train / 20% calibration / 20% test, stratified, fixed seed.

    The calibrator must never see the rows used to fit the model, and the
    test set must never be touched by either of them.
    """
    X_tmp, X_test, y_tmp, y_test = train_test_split(
        X, y, test_size=0.20, stratify=y, random_state=SEED
    )
    X_train, X_cal, y_train, y_cal = train_test_split(
        X_tmp, y_tmp, test_size=0.25, stratify=y_tmp, random_state=SEED
    )  # 0.25 * 0.8 = 0.2 of the whole data
    return X_train, X_cal, X_test, y_train, y_cal, y_test


def make_preprocessor(X: pd.DataFrame):
    """Scale the numeric columns, one-hot encode the rest (unknown categories are ignored)."""
    num_cols = ["tenure", "MonthlyCharges", "TotalCharges", "SeniorCitizen"]
    cat_cols = [c for c in X.columns if c not in num_cols]
    return make_column_transformer(
        (StandardScaler(), num_cols),
        (OneHotEncoder(handle_unknown="ignore"), cat_cols),
    )

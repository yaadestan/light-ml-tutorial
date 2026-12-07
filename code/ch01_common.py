"""Small loaders shared by the chapter 01 scripts."""
from __future__ import annotations

import sys

import pandas as pd

from common import SEED, dataset_dir, dataset_file

# Windows consoles default to cp1252: make printing Persian text safe.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def load_dksf_train() -> pd.DataFrame:
    """Digikala/SnappFood comments. label: 0 negative, 1 positive, 2 neutral."""
    path = dataset_file("dksf-sentiment", "train.parquet")
    return pd.read_parquet(path)


def load_sms() -> pd.DataFrame:
    folder = dataset_dir("sms-spam")
    df = pd.read_csv(folder / "SMSSpamCollection", sep="\t", header=None,
                     names=["label", "text"], quoting=3, encoding="utf-8")
    df["y"] = (df["label"] == "spam").astype(int)
    return df


def load_bike_day() -> pd.DataFrame:
    folder = dataset_dir("bike-sharing")
    return pd.read_csv(folder / "day.csv", parse_dates=["dteday"])


def load_telco() -> pd.DataFrame:
    path = dataset_file("telco-churn", "Telco-Customer-Churn.csv")
    df = pd.read_csv(path)
    df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce")
    return df

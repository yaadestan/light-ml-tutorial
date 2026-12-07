"""Chapter 08 - data for the Persian review classifier (SnappFood): load, clean, time-ordered split.

Label: y = 1 when the platform's `feeling` is SAD (an unhappy customer), 0 when it is HAPPY.
We never use `rating` as a feature: in this data it decides the label almost completely, so it
would be a leak (the chapter shows the table).
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import snapp_common  # noqa: E402
from common import SEED  # noqa: E402

TRAIN_RANGE = ("2021-01-01", "2022-12-31")
CAL_RANGE = ("2023-01-01", "2023-12-31")
TEST_RANGE = ("2024-01-01", "2025-01-31")
SAMPLE = {"train": 150_000, "cal": 50_000, "test": 100_000}  # random rows per slice (seed 42)

_SPACE = re.compile(r"\s+")
_TABLE = str.maketrans({"ي": "ی", "ك": "ک", "‌": " ", "‏": " ", "‎": " ",
                        "۰": "0", "۱": "1", "۲": "2", "۳": "3", "۴": "4",
                        "۵": "5", "۶": "6", "۷": "7", "۸": "8", "۹": "9",
                        "٠": "0", "١": "1", "٢": "2", "٣": "3", "٤": "4",
                        "٥": "5", "٦": "6", "٧": "7", "٨": "8", "٩": "9"})


def normalize(text: str) -> str:
    """Arabic ي/ك -> Persian ی/ک, ZWNJ -> space, Persian/Arabic digits -> ASCII, collapse spaces."""
    return _SPACE.sub(" ", text.translate(_TABLE)).strip()


def load_labeled() -> pd.DataFrame:
    """HAPPY/SAD reviews with a text, sorted by time. Columns: created, text, rating, y."""
    df = snapp_common.load_reviews(with_text=True)
    df = df[df["feeling"].isin(["HAPPY", "SAD"]) & df["text"].notna() & df["created"].notna()].copy()
    df["text"] = df["text"].astype(str).map(normalize)
    df = df[df["text"].str.len() > 0]
    df["y"] = (df["feeling"] == "SAD").astype("int8")
    return df[["created", "text", "rating", "y"]].sort_values("created").reset_index(drop=True)


def time_split(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Three time-ordered slices: fit on the oldest, calibrate on the next, test on the newest."""
    out = {}
    for name, (lo, hi) in {"train": TRAIN_RANGE, "cal": CAL_RANGE, "test": TEST_RANGE}.items():
        part = df[(df.created >= lo) & (df.created < pd.Timestamp(hi) + pd.Timedelta(days=1))]
        out[name] = part.sample(n=min(SAMPLE[name], len(part)), random_state=SEED).sort_values("created")
    return out

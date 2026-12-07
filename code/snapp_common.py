"""Shared loader for the SnappFood reviews (chapters 06 and 08).

The raw file is 475 MB, so we read only the columns we need, in chunks, and cache a small
parquet. Personal data (sender name, customerId) is never kept: the customer id is replaced
by a keyed hash right after reading, and the name column is not even loaded.
"""
from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402

HASH_KEY = "light-ml-tutor1"  # exactly 16 characters, required by pandas' hash function
USECOLS = ["createdDate", "customerId", "commentText", "rating", "feeling", "code"]


def _atomic_to_parquet(df: pd.DataFrame, dest: Path) -> None:
    """Write to a temp file in the same folder, then rename: a crash never leaves a half file."""
    fd, tmp = tempfile.mkstemp(suffix=".part", dir=dest.parent)
    os.close(fd)
    try:
        df.to_parquet(tmp, index=False)
        os.replace(tmp, dest)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)


def load_reviews(with_text: bool = False) -> pd.DataFrame:
    """Return the reviews with columns: created, cust (hashed), vendor, rating, feeling[, text]."""
    folder = common.dataset_dir("snappfood-comments")
    cache = folder / ("cache_core_text.parquet" if with_text else "cache_core.parquet")
    if cache.exists():
        return pd.read_parquet(cache)
    cols = USECOLS if with_text else [c for c in USECOLS if c != "commentText"]
    parts = []
    for chunk in pd.read_csv(folder / "comments.csv", usecols=cols, chunksize=200_000):
        cid = chunk["customerId"].fillna(-1).astype("int64").to_numpy()
        chunk["cust"] = pd.util.hash_array(cid, hash_key=HASH_KEY)  # uint64, not reversible by eye
        chunk.loc[chunk["customerId"].isna(), "cust"] = 0
        chunk["created"] = pd.to_datetime(chunk["createdDate"], errors="coerce")
        chunk["vendor"] = chunk["code"].astype("string")
        chunk["rating"] = chunk["rating"].astype("float32")
        chunk["feeling"] = chunk["feeling"].astype("category")
        keep = ["created", "cust", "vendor", "rating", "feeling"] + (["commentText"] if with_text else [])
        parts.append(chunk[keep].rename(columns={"commentText": "text"}))
    df = pd.concat(parts, ignore_index=True)
    df["feeling"] = df["feeling"].astype("category")
    _atomic_to_parquet(df, cache)
    return df

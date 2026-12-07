"""Chapter 07 - daily PM2.5 of Tehran (shared loader).

Source: hourly PM2.5 of Tehran (Tehran-Airnow dataset, the `Tehran` column is the city
aggregate). Reading the 24 MB Excel file takes about a minute, so the first run caches a
small parquet next to it (written atomically).
"""
from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402

MIN_HOURS = 18  # a day is trusted only if at least 18 of its 24 hours were measured


def load_daily() -> pd.DataFrame:
    """Daily mean PM2.5 (ug/m3) with the number of measured hours; NaN mean if < MIN_HOURS."""
    folder = common.dataset_dir("tehran-pm25")
    cache = folder / "ch07_daily.parquet"
    if cache.exists():
        return pd.read_parquet(cache)
    raw = pd.read_excel(folder / "PM2.5_Tehran.xlsx", usecols=["date", "Tehran"], engine="openpyxl")
    raw["t"] = pd.to_datetime(raw["date"], format="%d/%m/%Y %H:%M:%S")
    hourly = raw.groupby("t")["Tehran"].mean()  # a few timestamps appear twice: average them
    daily = hourly.resample("D").agg(["mean", "count"]).rename(columns={"mean": "pm25", "count": "hours"})
    daily.loc[daily["hours"] < MIN_HOURS, "pm25"] = float("nan")
    fd, tmp = tempfile.mkstemp(suffix=".part", dir=folder)
    os.close(fd)
    try:
        daily.to_parquet(tmp)
        os.replace(tmp, cache)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
    return daily

"""Shared loader for the Tehran hourly PM2.5 series (used by chapters 04 and 05).

The xlsx takes ~40 s to parse, so the columns we need are cached once as a parquet
file next to the raw data (atomic write: a crash can never leave a half-written cache).
"""
from __future__ import annotations

import os

import pandas as pd

from common import dataset_dir, dataset_file

CACHE_NAME = "pm25_tehran_hourly.parquet"


def load_pm25_hourly() -> pd.DataFrame:
    """Columns: timestamp (hourly, local clock), pm25 (city aggregate, ug/m3, NaN = missing),
    jy / jm / jd (Jalali year, month, day)."""
    folder = dataset_dir("tehran-pm25")
    cache = folder / CACHE_NAME
    if cache.exists():
        return pd.read_parquet(cache)
    raw = pd.read_excel(dataset_file("tehran-pm25", "PM2.5_Tehran.xlsx"))
    df = pd.DataFrame(
        {
            "timestamp": pd.to_datetime(raw[["Year", "Month", "Day", "Hour"]].rename(columns=str.lower)),
            "pm25": raw["Tehran"].astype(float),
            "jy": raw["Year.1"].astype(int),
            "jm": raw["Month.1"].astype(int),
            "jd": raw["Day.1"].astype(int),
        }
    )
    tmp = cache.with_suffix(".tmp")
    df.to_parquet(tmp, index=False)
    os.replace(tmp, cache)  # atomic on the same filesystem
    return df


STATIONS_CACHE = "pm25_tehran_stations.parquet"
NON_STATION = {"Year", "Month", "Day", "Hour", "Year.1", "Month.1", "Day.1", "Hour.1", "date", "Tehran"}


def load_pm25_stations() -> pd.DataFrame:
    """One column per monitoring station (hourly PM2.5, NaN = missing), indexed by timestamp."""
    folder = dataset_dir("tehran-pm25")
    cache = folder / STATIONS_CACHE
    if cache.exists():
        return pd.read_parquet(cache)
    raw = pd.read_excel(dataset_file("tehran-pm25", "PM2.5_Tehran.xlsx"))
    ts = pd.to_datetime(raw[["Year", "Month", "Day", "Hour"]].rename(columns=str.lower))
    st = raw[[c for c in raw.columns if c not in NON_STATION]].astype(float)
    st.index = ts
    st.index.name = "timestamp"
    tmp = cache.with_suffix(".tmp")
    st.to_parquet(tmp)
    os.replace(tmp, cache)
    return st

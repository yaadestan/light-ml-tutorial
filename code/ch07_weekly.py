"""Chapter 07 - weekly kWh per category from the household power dataset (shared helpers).

Dataset: UCI "Individual household electric power consumption" (CC BY 4.0).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from ch07_nice import checked_quantile
from common import dataset_dir

FOLDER = dataset_dir("household-power")  # data/household-power/ (downloaded + SHA-256 checked)
CACHE = FOLDER / "ch07_weekly.csv"
TARGET = 0.80  # we want a budget that is exceeded in about 20% of the weeks
CATS = ["kitchen", "laundry", "water_heater_ac", "other"]


def build_weekly() -> pd.DataFrame:
    """Minute readings -> weekly kWh per category. Cached next to the data after the first run."""
    if CACHE.exists():
        return pd.read_csv(CACHE, index_col=0, parse_dates=True)
    raw = pd.read_csv(FOLDER / "household_power_consumption.txt", sep=";", na_values="?", low_memory=False)
    raw.index = pd.to_datetime(raw["Date"] + " " + raw["Time"], format="%d/%m/%Y %H:%M:%S")
    # Sub-metering is Wh per minute. Global_active_power is kW (average over the minute),
    # so kW * 1000 / 60 = Wh per minute. "other" = everything not on the 3 sub-meters.
    total_wh = raw["Global_active_power"] * 1000 / 60
    minute = pd.DataFrame(
        {
            "kitchen": raw["Sub_metering_1"],
            "laundry": raw["Sub_metering_2"],
            "water_heater_ac": raw["Sub_metering_3"],
        }
    )
    minute["other"] = total_wh - minute[["kitchen", "laundry", "water_heater_ac"]].sum(axis=1)
    weekly = minute.resample("W-SUN").sum(min_count=1) / 1000  # kWh
    # A week is only trusted if >= 95% of its minutes were measured (missing minutes are
    # silently skipped by sum(), which would fake a low week).
    coverage = raw["Global_active_power"].notna().resample("W-SUN").sum() / (7 * 24 * 60)
    weekly = weekly[coverage >= 0.95]
    weekly.to_csv(CACHE)
    return weekly


def rolling_p(series: pd.Series, test_index: pd.DatetimeIndex, q: float, window: int) -> np.ndarray:
    """Walk-forward: for each test week use only the `window` weeks BEFORE it
    (earlier test weeks count as history once they have happened)."""
    return np.array([checked_quantile(series[series.index < t].tail(window), q) for t in test_index])

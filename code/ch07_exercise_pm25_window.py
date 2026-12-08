"""Chapter 07 - exercise 4: how many past years should the same-season P90 look at?

Run: uv run python code/ch07_exercise_pm25_window.py   (needs the cache made by ch07_pm25_alert.py)
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ch07_nice import checked_quantile  # noqa: E402
from ch07_pm25 import load_daily  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
pm = load_daily()["pm25"]
test = pm["2018-01-01":"2021-12-31"].dropna()


def level(day: pd.Timestamp, years: int) -> float:
    """P90 of the days within +-1 calendar month of `day`, over the last `years` years."""
    hist = pm[(pm.index < day) & (pm.index >= day - pd.Timedelta(days=365 * years))].dropna()
    d = np.abs(hist.index.month - day.month)
    near = hist[np.minimum(d, 12 - d) <= 1]
    return checked_quantile(near, 0.90)


for years in (1, 2, 3, 5):
    lv = np.array([level(d, years) for d in test.index])
    exceed = pd.Series(test.to_numpy() > lv, index=test.index)
    monthly = exceed.groupby(exceed.index.month).mean()
    print(f"last {years} year(s): exceed rate={exceed.mean():.3f}  worst month={monthly.max():.2f}  "
          f"best month={monthly.min():.2f}  average level={lv.mean():.1f}")

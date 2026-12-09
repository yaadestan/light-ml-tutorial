"""Chapter 04 - what do the PM2.5 timestamps mean? A check for gaps, duplicates and DST.

The timestamps in the file are naive (no time zone). We count what a real local clock with DST would
show (a missing hour in spring, a repeated hour in autumn) and compare it with what the file has.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from ch04_pm25 import load_pm25_hourly


def main() -> None:
    t = pd.DatetimeIndex(load_pm25_hourly().timestamp)
    per_day = t.normalize().value_counts()
    print(f"timestamp dtype: {t.dtype}, time zone attached: {t.tz}")
    print(f"rows: {len(t)}, duplicated timestamps: {int(t.duplicated().sum())}, "
          f"missing hours on a full hourly grid: {len(pd.date_range(t.min(), t.max(), freq='h').difference(t))}")
    print(f"calendar days: {len(per_day)}, days without exactly 24 rows: {int((per_day != 24).sum())}")

    # What if these were real wall-clock times of Asia/Tehran? (tz database shipped with Python/pandas)
    n_missing = int(t.tz_localize("Asia/Tehran", nonexistent="NaT", ambiguous=np.ones(len(t), dtype=bool)).isna().sum())
    n_repeated = int(t.tz_localize("Asia/Tehran", nonexistent="shift_forward", ambiguous="NaT").isna().sum())
    print(f"as real Tehran wall-clock times: {n_missing} hours would not exist (spring), {n_repeated} would be ambiguous (autumn)")

    # Conversion demo: the same UTC instant is 3:30 ahead in winter and 4:30 ahead in a DST summer (2020)
    utc = pd.Series(pd.to_datetime(["2020-01-10 12:00", "2020-07-10 12:00"])).dt.tz_localize("UTC")
    print(utc.dt.tz_convert("Asia/Tehran").astype(str).tolist())


if __name__ == "__main__":
    main()

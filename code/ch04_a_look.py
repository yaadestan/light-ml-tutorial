"""Chapter 04 - first look at the Tehran hourly PM2.5 series (fit period only: we never peek at the test years)."""
from __future__ import annotations

import pandas as pd

from ch04_pm25 import load_pm25_hourly

FIT_START, FIT_END = pd.Timestamp("2013-03-21"), pd.Timestamp("2018-03-21")


def main() -> None:
    raw = load_pm25_hourly()
    print(f"raw file: {len(raw)} hourly rows, {raw.timestamp.min()} .. {raw.timestamp.max()}")
    miss = raw.pm25.isna().groupby(raw.timestamp.dt.year).mean()
    print(f"share of missing hours: 2011 = {miss[2011]:.3f}, 2012 = {miss[2012]:.3f}, 2013 and later = {miss.loc[2013:].max():.3f}")

    fit = raw[(raw.timestamp >= FIT_START) & (raw.timestamp < FIT_END)].dropna(subset=["pm25"])
    s = fit.set_index("timestamp").pm25
    print(f"\nfit period: {len(s)} hours, median {s.median():.1f}, min {s.min():.1f}, max {s.max():.1f} ug/m3")
    by_hour = s.groupby(s.index.hour).median()
    print(f"median by hour of day:  quietest {by_hour.idxmin():02d}:00 = {by_hour.min():.1f},  dirtiest {by_hour.idxmax():02d}:00 = {by_hour.max():.1f}")
    names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    by_dow = s.groupby(s.index.day_of_week).median()
    print("median by weekday:      " + "  ".join(f"{n} {v:.1f}" for n, v in zip(names, by_dow)))
    by_month = s.groupby(s.index.month).median()
    print("median by month:        " + "  ".join(f"{m} {v:.1f}" for m, v in by_month.items()))
    print(f"\nspread of the three patterns (max - min of the medians): hour {by_hour.max() - by_hour.min():.1f}, "
          f"weekday {by_dow.max() - by_dow.min():.1f}, month {by_month.max() - by_month.min():.1f}")


if __name__ == "__main__":
    main()

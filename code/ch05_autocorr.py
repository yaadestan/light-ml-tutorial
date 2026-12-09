"""Chapter 05 - autocorrelation and (non-)stationarity of the daily Tehran PM2.5 series.

Run:  uv run python code/ch05_autocorr.py
"""
from __future__ import annotations

import numpy as np

from ch05_backtest import load


def main() -> None:
    y = load("pm25").set_index("ds").y
    print(f"{len(y)} days, {y.index.min().date()} .. {y.index.max().date()}")
    print("autocorrelation by lag: " + "  ".join(f"lag {k} = {y.autocorr(k):.3f}" for k in (1, 2, 3, 7, 14, 30)))
    print(f"lag-1 of the day-to-day change (y.diff()): {y.diff().autocorr(1):.3f}")

    ly = np.log(y)
    no_season = ly - ly.groupby(ly.index.month).transform("mean")   # remove the average level of each calendar month
    print(f"log(y) minus its calendar-month mean: lag-1 = {no_season.autocorr(1):.3f}, lag-7 = {no_season.autocorr(7):.3f}")

    yearly = y.rolling(365).mean().dropna()                          # level of the last 365 days, one value per day
    print(f"365-day mean: highest {yearly.max():.1f} on {yearly.idxmax().date()}, lowest {yearly.min():.1f} on {yearly.idxmin().date()}")

    ev = load("pm25").set_index("ds").event
    print(f"mean over all Nowruz days (13 per year) = {y[ev == 1].mean():.1f}, over all other days = {y[ev == 0].mean():.1f}")


if __name__ == "__main__":
    main()

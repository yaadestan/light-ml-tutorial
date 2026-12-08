"""Chapter 07 - an "alert level" for Tehran's daily PM2.5, suggested from quantiles.

Goal: a threshold that should be exceeded on about 10% of the days. We fit on 2011-2017 and
judge on 2018-2021 (held out, later in time). We look at the overall exceed rate AND at the
worst calendar month, because the overall number can hide a strong seasonal pattern.

Run from the project root:  uv run python code/ch07_pm25_alert.py
Dataset: Tehran-Airnow hourly PM2.5 (licence not stated: educational use), see the data box.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ch07_nice import checked_quantile, nice_ceiling  # noqa: E402
from ch07_pm25 import MIN_HOURS, load_daily  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")

TARGET = 0.90  # we want a level that ~10% of days exceed
daily = load_daily()
pm = daily["pm25"]
print(f"days: {len(daily)}   usable (>= {MIN_HOURS} measured hours): {pm.notna().sum()}   "
      f"missing: {pm.isna().mean():.1%}")
train = pm[:"2017-12-31"].dropna()
test = pm["2018-01-01":"2021-12-31"].dropna()
print(f"train 2011-2017: {len(train)} days   test 2018-2021: {len(test)} days")

print("\nlevel (mean daily PM2.5, ug/m3) per year and P90 per year:")
by_year = pm.dropna().groupby(pm.dropna().index.year)
print(pd.DataFrame({"mean": by_year.mean(), "P90": by_year.quantile(TARGET), "days": by_year.size()}).round(1).T.to_string())

print("\nP90 per calendar month over the train years (the seasonality):")
month_p90 = train.groupby(train.index.month).quantile(TARGET)
print(month_p90.round(1).to_frame("P90").T.to_string())


def month_distance(a: int, b: int) -> int:
    d = abs(a - b)
    return min(d, 12 - d)


def same_season(hist: pd.Series, month: int, q: float) -> float:
    """Quantile of the history days that lie within +-1 calendar month of `month`."""
    near = hist[[month_distance(m, month) <= 1 for m in hist.index.month]]
    return checked_quantile(near, q)


def rolling_level(day: pd.Timestamp, window_days: int, seasonal: bool) -> float:
    """Walk-forward: only days strictly BEFORE `day`, from the last `window_days` days."""
    hist = pm[(pm.index < day) & (pm.index >= day - pd.Timedelta(days=window_days))].dropna()
    return same_season(hist, day.month, TARGET) if seasonal else checked_quantile(hist, TARGET)


z = stats.norm.ppf(TARGET)
levels = {
    "mean + 1.28 sd (train)": np.full(len(test), train.mean() + z * train.std(ddof=1)),
    "P90 all days (train)": np.full(len(test), np.quantile(train, TARGET)),
    "P90 same season (train)": np.array([same_season(train, m, TARGET) for m in test.index.month]),
    "P90 rolling last 365 days": np.array([rolling_level(d, 365, False) for d in test.index]),
    "P90 same season, last 3 years": np.array([rolling_level(d, 3 * 365, True) for d in test.index]),
}

rows = []
for name, level in levels.items():
    exceed = pd.Series(test.to_numpy() > level, index=test.index)
    monthly = exceed.groupby(exceed.index.month).mean()
    rows.append({"method": name, "exceed_rate": exceed.mean(),
                 "worst_month": f"{monthly.idxmax()} ({monthly.max():.2f})",
                 "best_month": f"{monthly.idxmin()} ({monthly.min():.2f})",
                 "avg_level": float(np.mean(level))})
res = pd.DataFrame(rows)
print(f"\nTarget exceed rate = {1 - TARGET:.0%}; the test has {len(test)} days, so the "
      f"standard error of an exceed rate is about {np.sqrt(TARGET * (1 - TARGET) / len(test)):.3f}")
pd.set_option("display.width", 160)
print(res.round(3).to_string(index=False))

# The chosen method, rounded UP to a friendly number so people can remember it.
print("\nFriendly alert level for the first test days (P90 same season, last 3 years):")
chosen = levels["P90 same season, last 3 years"]
for day, raw_level, actual in list(zip(test.index, chosen, test))[:4]:
    print(f"  {day.date()}: P90 {raw_level:5.1f} -> alert at {nice_ceiling(raw_level):g} (actual {actual:.1f})")
nice_level = np.array([nice_ceiling(v) for v in chosen])
print(f"exceed rate with the rounded levels: {np.mean(test.to_numpy() > nice_level):.3f}   "
      f"(raw: {np.mean(test.to_numpy() > chosen):.3f})")

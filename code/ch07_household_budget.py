"""Chapter 07 (part 2) - weekly kWh 'budget' suggestions, evaluated on a held-out year.

Run from the project root:  uv run python code/ch07_household_budget.py
Dataset: UCI "Individual household electric power consumption" (CC BY 4.0).
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats

from ch07_nice import checked_quantile, nice_ceiling
from ch07_weekly import CATS, TARGET, build_weekly, rolling_p

weekly = build_weekly()
train = weekly[(weekly.index >= "2007-01-01") & (weekly.index <= "2009-12-31")]
test = weekly[weekly.index >= "2010-01-01"]
print(f"complete weeks: train={len(train)} (2007-2009)  test={len(test)} (2010)")
print("\nmean weekly kWh  train vs test")
print(pd.DataFrame({"train": train.mean(), "test": test.mean()}).round(2))


def month_distance(a: int, b: int) -> int:
    d = abs(a - b)
    return min(d, 12 - d)


def p_seasonal(hist: pd.Series, month: int, q: float) -> float:
    """Quantile using only history weeks within +-1 calendar month of `month`."""
    near = hist[[month_distance(m, month) <= 1 for m in hist.index.month]]
    return checked_quantile(near, q)


def methods(hist: pd.Series, test_index: pd.DatetimeIndex) -> dict[str, np.ndarray]:
    """Budget suggestion per test week, one array per method."""
    n = len(test_index)
    mean, sd = hist.mean(), hist.std(ddof=1)
    med = hist.median()
    sigma = stats.median_abs_deviation(hist, scale="normal")
    z = stats.norm.ppf(TARGET)  # 0.8416
    return {
        "mean": np.full(n, mean),
        "mean + 0.84 sd": np.full(n, mean + z * sd),
        "median + 0.84 MADsigma": np.full(n, med + z * sigma),
        "P80 (all weeks)": np.full(n, np.quantile(hist, TARGET)),
        "P80 (same season)": np.array([p_seasonal(hist, m, TARGET) for m in test_index.month]),
    }


rows = []
for cat in CATS:
    sug = methods(train[cat], test.index)
    sug["P80 rolling last 52 weeks"] = rolling_p(weekly[cat], test.index, TARGET, 52)
    actual = test[cat].to_numpy()
    for name, budget in sug.items():
        rows.append(
            {
                "category": cat,
                "method": name,
                "exceed_rate": float((actual > budget).mean()),
                "avg_budget": float(budget.mean()),
                "avg_actual": float(actual.mean()),
            }
        )
res = pd.DataFrame(rows)
res["slack_pct"] = 100 * (res.avg_budget / res.avg_actual - 1)
pd.set_option("display.width", 140)
print(f"\nTarget exceed rate = {1 - TARGET:.0%}; test has {len(test)} weeks "
      f"(standard error of an exceed rate ~ {np.sqrt(TARGET * (1 - TARGET) / len(test)):.2f})")
print(res.round(3).to_string(index=False))

# The chosen method: rolling P80 of the last 52 weeks, then round up to a friendly number.
print("\nFinal budgets, rolling P80 rounded up:")
for cat in CATS:
    raw_b = rolling_p(weekly[cat], test.index, TARGET, 52)
    nice_b = np.array([nice_ceiling(b) for b in raw_b])
    act = test[cat].to_numpy()
    print(f"  {cat:<16} exceed raw={np.mean(act > raw_b):.3f} rounded={np.mean(act > nice_b):.3f} "
          f"avg budget raw={raw_b.mean():.1f} rounded={nice_b.mean():.1f}")

print("\nFirst 5 test weeks, water_heater_ac:")
raw_b = rolling_p(weekly["water_heater_ac"], test.index, TARGET, 52)
for ts, b, a_ in list(zip(test.index, raw_b, test["water_heater_ac"]))[:5]:
    print(f"  week ending {ts.date()}: P80 {b:6.1f} -> budget {nice_ceiling(b):g} kWh (actual {a_:.1f})")

"""Chapter 07 - solutions of the exercises.

Run from the project root:  uv run python code/ch07_exercises.py
"""
from __future__ import annotations

import numpy as np

from ch07_nice import nice_ceiling
from ch07_weekly import CATS, build_weekly, rolling_p

weekly = build_weekly()
test = weekly[weekly.index >= "2010-01-01"]

# ---- Exercise 1: a stricter budget (P95 instead of P80) ---------------------------------
print("--- exercise 1: rolling 52-week P95, expected exceed rate 5% ---")
for cat in CATS:
    b = rolling_p(weekly[cat], test.index, 0.95, 52)
    print(f"{cat:<16} exceed={np.mean(test[cat].to_numpy() > b):.3f}  avg budget={b.mean():.1f} kWh")

# ---- Exercise 2: how long should the history window be? ---------------------------------
print("\n--- exercise 2: window length for water_heater_ac, P80 ---")
for window in [13, 26, 52, 104]:
    b = rolling_p(weekly["water_heater_ac"], test.index, 0.80, window)
    print(f"last {window:>3} weeks: exceed={np.mean(test['water_heater_ac'].to_numpy() > b):.3f} "
          f"avg budget={b.mean():.1f}")

# ---- Exercise 3: property test of nice_ceiling ------------------------------------------
print("\n--- exercise 3: nice_ceiling properties on 100000 random numbers ---")
rng = np.random.default_rng(42)
xs = 10 ** rng.uniform(-3, 4, 100_000)
ys = np.array([nice_ceiling(x) for x in xs])
print("never below the input:", bool(np.all(ys >= xs - 1e-9)))
print(f"largest overshoot: {np.max(ys / xs - 1):.3%}")
print("monotone:", bool(np.all(np.diff(np.array([nice_ceiling(x) for x in np.sort(xs)])) >= -1e-12)))

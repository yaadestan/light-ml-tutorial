"""Chapter 06 - solutions of exercises 1 and 2 (run: uv run python code/ch06_exercises.py)."""
from __future__ import annotations

from datetime import date, timedelta

import numpy as np
from scipy import stats

from ch06_cadence import detect_cadence
from ch06_simulation import random_series, regular_series

# ---- Exercise 1: tolerate skipped events (a gap of ~2 periods is a missed event) -------
print("\n--- exercise 1 ---")


def detect_with_skips(dates: list[date], min_share: float = 0.6):
    """Like detect_cadence, but a gap near 2 x period also counts as 'on time'."""
    d = sorted(set(dates))
    if len(d) < 5:
        return None
    gaps = np.diff([x.toordinal() for x in d]).astype(float)
    period = float(np.median(gaps))
    if period < 5:
        return None
    sigma = float(stats.median_abs_deviation(gaps, scale="normal"))
    tol = min(max(2.0, 2 * sigma), max(2.0, 0.25 * period))
    ok = (np.abs(gaps - period) <= tol) | (np.abs(gaps - 2 * period) <= tol)
    return float(ok.mean()) if ok.mean() >= min_share else None


rng = np.random.default_rng(7)
acc_plain = acc_skip = 0
N = 500
for _ in range(N):
    past, _truth = regular_series(period=14, jitter=1.5, skip=0.25, n_events=10)
    acc_plain += detect_cadence(past) is not None
    acc_skip += detect_with_skips(past) is not None
print(f"regular series with 25% skipped events: plain accepts {acc_plain / N:.1%}, "
      f"skip-aware accepts {acc_skip / N:.1%}")
fa_plain = fa_skip = 0
for _ in range(N):
    past, _ = random_series(14, 10)
    fa_plain += detect_cadence(past) is not None
    fa_skip += detect_with_skips(past) is not None
print(f"random series: plain false-accepts {fa_plain / N:.1%}, skip-aware {fa_skip / N:.1%}")

# ---- Exercise 2: sweep min_share, trade recall against false accepts -------------------
print("\n--- exercise 2 ---")
for min_share in [0.5, 0.6, 0.7, 0.8, 0.9]:
    rec = fa = 0
    for _ in range(N):
        past, _ = regular_series(period=30, jitter=2.0, skip=0.1, n_events=8)
        rec += detect_cadence(past, min_share=min_share) is not None
        past_r, _ = random_series(30, 8)
        fa += detect_cadence(past_r, min_share=min_share) is not None
    print(f"min_share={min_share:.1f}: recall={rec / N:.1%} false-accept={fa / N:.1%}")

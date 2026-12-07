"""Chapter 06 - test the detector on data where we KNOW the truth.

A detector you never tested on known answers is a guess. We generate:
  * regular series: a true period (7, 14, 30 or 91 days), jitter on every date, and some
    events that are simply skipped (the customer forgot / skipped a week);
  * random series: events at random times with the same average rate.
Then we measure: how often is each kind accepted, and how often is the next date right?

Run from the project root:  uv run python code/ch06_simulation.py
"""
from __future__ import annotations

from datetime import date, timedelta

import numpy as np

from ch06_cadence import detect_cadence
from common import SEED

rng = np.random.default_rng(SEED)
START = date(2024, 1, 1)
N_SERIES = 1000


def regular_series(period: int, jitter: float, skip: float, n_events: int):
    """Return (past_dates, true_next_date). Each date = k*period + noise; some k are skipped."""
    ks, k = [], 0
    while len(ks) < n_events + 1:
        k += 1
        if rng.random() >= skip:
            ks.append(k)
    dates = [START + timedelta(days=int(k * period + round(rng.normal(0, jitter)))) for k in ks]
    dates = sorted(set(dates))
    return dates[:-1], dates[-1]


def random_series(mean_gap: float, n_events: int):
    gaps = rng.exponential(mean_gap, n_events + 1)
    t = np.cumsum(gaps)
    dates = [START + timedelta(days=int(x)) for x in t]
    return sorted(set(dates))[:-1], sorted(set(dates))[-1]


def main() -> None:
    for jitter, skip in [(1.0, 0.0), (2.0, 0.1), (4.0, 0.2)]:
        acc_reg = acc_rnd = hit_reg = n_reg = 0
        for i in range(N_SERIES):
            period = int(rng.choice([7, 14, 30, 91]))
            n_ev = int(rng.integers(6, 13))
            past, truth = regular_series(period, jitter, skip, n_ev)
            c = detect_cadence(past)
            n_reg += 1
            if c is not None:
                acc_reg += 1
                hit_reg += abs((c.next_date(past[-1]) - truth).days) <= max(c.tolerance_days, 3)
            past_r, _ = random_series(period, n_ev)
            acc_rnd += detect_cadence(past_r) is not None
        print(
            f"jitter sd={jitter:.0f}d skip={skip:.0%}:  accepted regular={acc_reg / n_reg:.1%}  "
            f"accepted random={acc_rnd / N_SERIES:.1%}  next-date hit among accepted regular="
            f"{hit_reg / max(acc_reg, 1):.1%}"
        )


if __name__ == "__main__":
    main()

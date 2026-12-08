"""Chapter 06 - walk-forward cadence predictions for any grouping of an event log.

For every group (for example one customer + one vendor) we look at its sorted event days and
predict each gap from the gaps before it. Nothing from the future is ever used.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats


def predict_gap(past_gaps: np.ndarray) -> tuple[float, float]:
    """Return (typical gap = median, share of past gaps within the tolerance).

    Unlike `cadence_stats` it has no MIN_PERIOD_DAYS rule: the benchmark scores every gap.
    """
    period = float(np.median(past_gaps))
    sigma = float(stats.median_abs_deviation(past_gaps, scale="normal"))
    tol = min(max(2.0, 2 * sigma), max(2.0, 0.25 * period))
    share = float(np.mean(np.abs(past_gaps - period) <= tol))
    return period, share


def walk_forward(events: pd.DataFrame, keys: list[str], min_past_gaps: int = 3) -> pd.DataFrame:
    """One row per predicted gap: target_day, gap, pair_median, prev_gap, share.

    `events` has one row per (group, day) and a datetime column `day`.
    """
    # Time order is part of the contract: sort here so an unsorted log cannot leak the future.
    events = events.sort_values("day", kind="stable")
    # Drop the (many) groups that are too short BEFORE looping: iterating 900k tiny groups is slow.
    long_enough = events.groupby(keys)["day"].transform("size") >= min_past_gaps + 2
    rows = []
    for _, g in events[long_enough].groupby(keys):
        days = g["day"].to_numpy().astype("datetime64[D]")
        gaps = np.diff(days).astype(float)
        for i in range(min_past_gaps, len(gaps)):  # gap i is the target, gaps[:i] is the history
            period, share = predict_gap(gaps[:i])
            rows.append((days[i + 1], gaps[i], period, gaps[i - 1], share))
    out = pd.DataFrame(rows, columns=["target_day", "gap", "pair_median", "prev_gap", "share"])
    out["target_day"] = pd.to_datetime(out["target_day"])
    return out

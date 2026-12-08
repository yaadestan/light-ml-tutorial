"""Chapter 06 - repeat reviews of the same customer on the same vendor (SnappFood), walk-forward.

A review is a proxy for an order: only customers who wrote a review appear. For every pair
(customer, vendor) with enough history we predict "how many days until the next review" from
the gaps seen so far, and score it when the next review really arrives.

Run from the project root:  uv run python code/ch06_snapp_cadence.py
Dataset: SnappFood comments (Apache-2.0 per the dataset card), see the data box in the chapter.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import snapp_common  # noqa: E402
from ch06_walkforward import walk_forward  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")

TOL_DAYS = 7              # one yardstick for all methods: |predicted gap - real gap| <= 7 days
MIN_PAST_GAPS = 3         # we refuse to guess with fewer past gaps (4 review days)
DEV_START = pd.Timestamp("2023-04-01")   # targets in [DEV_START, TEST_START) pick the gate threshold
TEST_START = pd.Timestamp("2024-04-01")  # targets from here on are the final exam

# ---- 1. load, clean, privacy ------------------------------------------------------------
raw = snapp_common.load_reviews()  # customer id is already a keyed hash here
print(f"reviews: {len(raw):,}   range: {raw.created.min().date()} .. {raw.created.max().date()}")
bad_time = raw.created.isna().sum()
no_customer = (raw.cust == 0).sum()
print(f"rows without a valid timestamp: {bad_time}   rows without a customer id: {no_customer}")
df = raw[raw.created.notna() & (raw.cust != 0)].copy()
df["day"] = df.created.dt.normalize()

# two reviews of the same pair on the same day are one "event day" (a zero gap breaks the median)
before = len(df)
events = df.drop_duplicates(["cust", "vendor", "day"])[["cust", "vendor", "day"]].sort_values("day")
print(f"same-day duplicates collapsed: {before - len(events):,}")
per_pair = events.groupby(["cust", "vendor"]).size()
print("review days per (customer, vendor) pair:")
print(per_pair.clip(upper=6).value_counts().sort_index().rename({6: "6+"}).to_string())
print(f"pairs with >= {MIN_PAST_GAPS + 2} review days (usable): {(per_pair >= MIN_PAST_GAPS + 2).sum():,}")


# ---- 2. walk-forward: predict every gap from the gaps before it (see ch06_walkforward.py) ----
wf = walk_forward(events, ["cust", "vendor"], MIN_PAST_GAPS)
dev = wf[(wf.target_day >= DEV_START) & (wf.target_day < TEST_START)]
test = wf[wf.target_day >= TEST_START]
history = wf[wf.target_day < DEV_START]
print(f"\nwalk-forward predictions: history={len(history):,}  dev={len(dev):,}  test={len(test):,}")

# baseline that needs no per-pair history: the global median gap of the past
global_gap = float(history.gap.median())
print(f"global median gap in the past: {global_gap:.0f} days")


def score(frame: pd.DataFrame, pred) -> tuple[float, float]:
    err = (frame.gap - pred).abs()
    return float(err.median()), float((err <= TOL_DAYS).mean())


print("\nTEST period (median absolute error in days, hit rate within +-7 days):")
for name, pred in [("global median gap", global_gap), ("previous gap", test.prev_gap),
                   ("pair median gap", test.pair_median)]:
    med_err, hit = score(test, pred)
    print(f"  {name:<18} median |error| = {med_err:5.1f}   hit rate = {hit:.3f}")

# ---- 3. does the regularity score (the gate) carry real signal? ---------------------------
print("\nTEST: pair-median method, by share of on-time past gaps:")
bins = pd.cut(test.share, [-0.01, 0.2, 0.4, 0.6, 0.8, 1.0])
for interval, sub in test.groupby(bins, observed=True):
    med_err, hit = score(sub, sub.pair_median)
    hit_global = score(sub, global_gap)[1]
    print(f"  share {str(interval):<12} n={len(sub):>5}  median |error| = {med_err:5.1f}  hit rate = {hit:.3f}"
          f"   (global gap: {hit_global:.3f})")

# ---- 4. choose the gate threshold on DEV only, then look at TEST once -----------------------
target_hit = 0.5
chosen = None
for thr in np.arange(0.3, 1.001, 0.05):
    sub = dev[dev.share >= thr]
    if len(sub) >= 200 and score(sub, sub.pair_median)[1] >= target_hit:
        chosen = round(float(thr), 2)
        break
print(f"\nthreshold chosen on dev (first share with hit rate >= {target_hit} and n >= 200): {chosen}")
if chosen is not None:
    d_sub = dev[dev.share >= chosen]
    t_sub = test[test.share >= chosen]
    print(f"  dev : accepted {len(d_sub) / len(dev):.1%}  hit rate {score(d_sub, d_sub.pair_median)[1]:.3f}")
    print(f"  test: accepted {len(t_sub) / len(test):.1%}  hit rate {score(t_sub, t_sub.pair_median)[1]:.3f}"
          f"   median |error| {score(t_sub, t_sub.pair_median)[0]:.1f} days")
    print(f"  test, rejected: hit rate {score(test[test.share < chosen], test[test.share < chosen].pair_median)[1]:.3f}")

"""Chapter 06 - exercise 4: how many past gaps do we need before we dare to predict?

Run: uv run python code/ch06_exercise_min_history.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import snapp_common  # noqa: E402
from ch06_walkforward import walk_forward  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
TOL_DAYS, TEST_START, GATE = 7, pd.Timestamp("2024-04-01"), 0.7

raw = snapp_common.load_reviews()
df = raw[raw.created.notna() & (raw.cust != 0)].copy()
df["day"] = df.created.dt.normalize()
events = df.drop_duplicates(["cust", "vendor", "day"])[["cust", "vendor", "day"]].sort_values("day")
for min_past in (2, 3, 5):
    wf = walk_forward(events, ["cust", "vendor"], min_past)
    test = wf[wf.target_day >= TEST_START]
    hit = ((test.gap - test.pair_median).abs() <= TOL_DAYS)
    gated = test[test.share >= GATE]
    g_hit = ((gated.gap - gated.pair_median).abs() <= TOL_DAYS)
    print(f"min past gaps={min_past}: test predictions={len(test):>6}  hit rate={hit.mean():.3f}  "
          f"gate (share >= {GATE}) accepts {len(gated) / len(test):.1%}, hit rate {g_hit.mean():.3f}")

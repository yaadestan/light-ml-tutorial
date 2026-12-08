"""Chapter 05 - the forecast gate: show a forecast only if it has recently beaten a naive baseline.

The decision at origin j uses ONLY windows that were fully observed at that time
(window i is finished when cutoff_i + H <= cutoff_j, i.e. i <= j - H/STEP).
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from ch05_backtest import CONFIGS, wape
from ch05_light import get_full_cv

BASELINE = "Naive"
K = 8          # how many finished windows the gate looks at (8 weeks = 56 days)
MIN_K = 4      # fewer finished windows than this -> warm-up, do not show
MARGIN = 0.95  # candidate must be at least 5% better than the baseline
H, STEP = CONFIGS["pm25"]["H"], CONFIGS["pm25"]["STEP"]
LAG = math.ceil(H / STEP)  # windows between "finished" and "now": 1 -> window j-1 is the newest finished one


def run_gate(cv: pd.DataFrame, candidate: str, k: int = K, margin: float = MARGIN, lag: int = LAG) -> pd.DataFrame:
    # `lag` follows the dataset's own H and STEP (the default is the pm25 config); never reuse it for another H/STEP
    cutoffs = sorted(cv.cutoff.unique())
    per_window = {c: cv[cv.cutoff == c] for c in cutoffs}
    rows = []
    for j, c in enumerate(cutoffs):
        finished = cutoffs[max(0, j - lag - k + 1) : max(0, j - lag + 1)]
        warmup = len(finished) < MIN_K
        if warmup:                     # not enough evidence yet -> do not show
            show = False
        else:
            hist = pd.concat([per_window[f] for f in finished])
            show = wape(hist.y, hist[candidate]) <= margin * wape(hist.y, hist[BASELINE])
        w = per_window[c]
        rows.append({
            "cutoff": c, "show": show, "warmup": warmup,
            "abs_err_candidate": float(np.abs(w.y - w[candidate]).sum()),
            "abs_err_baseline": float(np.abs(w.y - w[BASELINE]).sum()),
            "abs_y": float(np.abs(w.y).sum()),
        })
    return pd.DataFrame(rows)


def main() -> None:
    df, cv = get_full_cv("pm25")
    for candidate in ["AutoETS", "MSTL", "Light"]:
        r = run_gate(cv, candidate)
        shown, hidden = r[r.show], r[~r.show]
        print(f"\n=== candidate: {candidate} vs baseline {BASELINE} (K={K}, margin={MARGIN}) ===")
        print(f"windows: {len(r)}, shown: {len(shown)}, hidden: {len(hidden)} (of which warm-up: {int(r.warmup.sum())})")
        for label, part in [("shown", shown), ("hidden", hidden), ("all", r)]:
            if len(part) == 0:
                continue
            cand = part.abs_err_candidate.sum() / part.abs_y.sum()
            base = part.abs_err_baseline.sum() / part.abs_y.sum()
            print(f"  {label:7s} WAPE candidate={cand:.3f}  baseline={base:.3f}")


if __name__ == "__main__":
    main()

"""Project chapter 4: choose the threshold from a business cost, and check that the probabilities are honest.

Run: uv run python code/project/p04_threshold_calibration.py     (needs p03_split_baselines.py first)
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.calibration import CalibratedClassifierCV
from sklearn.frozen import FrozenEstimator
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, log_loss

sys.path.insert(0, str(Path(__file__).resolve().parent))
import plib  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
sp = pd.read_parquet(plib.OUT / "split_sample.parquet")
tr, va, te = (sp[sp.split == k] for k in ("train", "val", "test"))
va, te = va[va.rating != 6], te[te.rating != 6]            # evaluate on rows with a clear label
Xtr, Xva, Xte = (plib.featurize(d.norm) for d in (tr, va, te))
yv, yt = va.y.to_numpy(), te.y.to_numpy()
model = LogisticRegression(C=4, max_iter=300).fit(Xtr, tr.y)
pv, pt = model.predict_proba(Xva)[:, 1], model.predict_proba(Xte)[:, 1]


def ece(y, p, bins=10):
    """Expected calibration error: average |observed rate - mean predicted probability| per bin."""
    idx = np.minimum((p * bins).astype(int), bins - 1)
    return float(sum((idx == b).mean() * abs(y[idx == b].mean() - p[idx == b].mean()) for b in range(bins) if (idx == b).any()))


# ---- 1) a cost matrix (invented numbers, in "agent minutes") ---------------------------------------
C_FP, C_FN = 1.0, 8.0     # a support agent reads a harmless comment: 1 | a real complaint is never seen: 8
print(f"[1] cost of a false alarm {C_FP}, cost of a missed complaint {C_FN} (invented; replace with your own)")
print(f"    theory: with honest probabilities the best threshold is c_fp/(c_fp+c_fn) = {C_FP / (C_FP + C_FN):.3f}")


def total_cost(y, flag):
    return float(C_FP * ((flag == 1) & (y == 0)).sum() + C_FN * ((flag == 0) & (y == 1)).sum())


grid = np.linspace(0.02, 0.98, 97)
t_val = float(grid[int(np.argmin([total_cost(yv, (pv >= t).astype(int)) for t in grid]))])
f1_t = float(grid[int(np.argmax([plib.prf(yv, (pv >= t).astype(int))[2] for t in grid]))])
print(f"    threshold with the lowest cost on validation: {t_val:.2f} | threshold with the best F1 on validation: {f1_t:.2f}")
print("\n    test rows, cost per 1000 comments and what support sees")
print(f"    {'threshold':26s} {'cost/1000':>9s} {'flagged':>8s} {'precision':>9s} {'recall':>7s}")
for name, t in (("default 0.50", 0.5), (f"best F1 ({f1_t:.2f})", f1_t), ("theory 1/9 = 0.11", 1 / 9), (f"cost-optimal on val ({t_val:.2f})", t_val)):
    flag = (pt >= t).astype(int)
    P, R, _ = plib.prf(yt, flag)
    print(f"    {name:26s} {total_cost(yt, flag) / len(yt) * 1000:9.0f} {flag.mean():8.3f} {P:9.3f} {R:7.3f}")

# ---- 2) calibration: do the probabilities mean what they say? -----------------------------------------------
print("\n[2] reliability table on test rows: predicted probability bin -> observed negative rate")
bins = np.minimum((pt * 10).astype(int), 9)
for b in range(10):
    m = bins == b
    print(f"    p in [{b / 10:.1f},{(b + 1) / 10:.1f})  n={int(m.sum()):6d}  mean predicted {pt[m].mean():.3f}  observed {yt[m].mean():.3f}")
print(f"\n    {'method':22s} {'Brier':>7s} {'log-loss':>9s} {'ECE':>7s}")
print(f"    {'raw model':22s} {brier_score_loss(yt, pt):7.4f} {log_loss(yt, pt):9.4f} {ece(yt, pt):7.4f}")
fitted = {}
for method in ("sigmoid", "isotonic"):
    cal = CalibratedClassifierCV(FrozenEstimator(model), method=method).fit(Xva, yv)   # fitted on validation only
    p = cal.predict_proba(Xte)[:, 1]
    fitted[method] = p
    print(f"    {method:22s} {brier_score_loss(yt, p):7.4f} {log_loss(yt, p):9.4f} {ece(yt, p):7.4f}")

# ---- 3) does calibration change the decision? -------------------------------------------------------------------
iso = fitted["isotonic"]
t_iso = 1 / 9
print(f"\n[3] cost per 1000 test comments at the theoretical threshold 1/9: raw {total_cost(yt, (pt >= t_iso).astype(int)) / len(yt) * 1000:.0f}"
      f" | isotonic-calibrated {total_cost(yt, (iso >= t_iso).astype(int)) / len(yt) * 1000:.0f}"
      f" | raw with the threshold found on validation {total_cost(yt, (pt >= t_val).astype(int)) / len(yt) * 1000:.0f}")

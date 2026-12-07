"""Chapter 08 - a threshold chosen for a business cost, a shadow-mode replay, and calibration over time.

Story: every review the model flags is routed to a support agent. Run:
  uv run python code/ch08_snapp_threshold.py
The costs below are INVENTED to make the arithmetic visible; use your own numbers in real life.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import HashingVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, confusion_matrix, make_scorer, precision_score, recall_score
from sklearn.model_selection import TunedThresholdClassifierCV
from sklearn.pipeline import make_pipeline

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ch08_snapp_data import load_labeled, time_split  # noqa: E402
from common import SEED  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")

parts = time_split(load_labeled())
train, cal, test = parts["train"], parts["cal"], parts["test"]
model = make_pipeline(
    HashingVectorizer(analyzer="char_wb", ngram_range=(2, 4), n_features=2**18,
                      alternate_sign=False, norm="l2"),
    LogisticRegression(C=3.0, max_iter=300),
).fit(train.text.to_numpy(), train.y.to_numpy())

# --- Business numbers (invented, explicit) ----------------------------------------------
ROUTE_COST = 1.0     # one support agent reads one routed review
SAVE_VALUE = 8.0     # value of reaching an unhappy customer in time (refund, apology, retention)
GAIN_TP = SAVE_VALUE - ROUTE_COST  # routed and really unhappy: +7
LOSS_FP = ROUTE_COST               # routed but happy: -1 (wasted agent time)
print(f"gain per caught unhappy review = {GAIN_TP:.0f}, loss per wasted routing = {LOSS_FP:.0f}")
print(f"theoretical threshold p* = LOSS_FP / (LOSS_FP + GAIN_TP) = {LOSS_FP / (LOSS_FP + GAIN_TP):.3f}")


def profit(y_true, y_pred) -> float:
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()
    return float(tp * GAIN_TP - fp * LOSS_FP)


# The model is fitted already (on train). We tune the threshold on the calibration slice only.
# cv="prefit" skips cross-validation; refit=False is required together with it.
tuned = TunedThresholdClassifierCV(
    model, scoring=make_scorer(profit), cv="prefit", refit=False, thresholds=200,
).fit(cal.text.to_numpy(), cal.y.to_numpy())
thr = float(tuned.best_threshold_)
print(f"tuned threshold on the calibration slice: {thr:.3f}")

x_te, y_te = test.text.to_numpy(), test.y.to_numpy()
p_te = model.predict_proba(x_te)[:, 1]
print(f"\ntest set: {len(y_te):,} reviews, {y_te.sum():,} unhappy")
print(f"{'policy':<22} {'routed':>7} {'precision':>10} {'recall':>7} {'profit':>9}")
policies = [("route nobody", None), ("route everyone", 0.0), ("threshold 0.50", 0.5),
            ("threshold 0.125 (theory)", LOSS_FP / (LOSS_FP + GAIN_TP)), (f"threshold {thr:.3f} (tuned)", thr)]
for name, t in policies:
    pred = np.zeros_like(y_te) if t is None else (p_te >= t).astype(int)
    print(f"{name:<22} {pred.sum():>7} {precision_score(y_te, pred, zero_division=0):>10.3f} "
          f"{recall_score(y_te, pred, zero_division=0):>7.3f} {profit(y_te, pred):>9.0f}")

# --- Shadow mode ----------------------------------------------------------------------
# Champion = what runs today (threshold 0.5). Challenger = the tuned threshold. In shadow mode
# only the champion acts; the challenger's decision is logged and replayed when labels arrive.
champ = (p_te >= 0.5).astype(int)
chall = (p_te >= thr).astype(int)
print(f"\nshadow: the two policies decide the same on {(champ == chall).mean():.1%} of reviews")


def row_profit(y_true, pred):
    return np.where(pred == 1, np.where(y_true == 1, GAIN_TP, -LOSS_FP), 0.0)


diff = row_profit(y_te, chall) - row_profit(y_te, champ)
print(f"challenger - champion profit on the replayed stream: {diff.sum():.0f}")
rng = np.random.default_rng(SEED)
boots = np.array([diff[rng.integers(0, len(diff), len(diff))].sum() for _ in range(2000)])  # paired bootstrap
lo, hi = np.percentile(boots, [2.5, 97.5])
print(f"95% paired-bootstrap interval of the difference: [{lo:.0f}, {hi:.0f}]  -> "
      f"{'promote' if lo > 0 else 'do not promote yet'}")

# --- Calibration over time: is the model still honest in every quarter? ------------------------
q = test.created.dt.to_period("Q").astype(str).to_numpy()
print("\ncalibration by quarter (test): n, real unhappy share, mean predicted, Brier")
for quarter in sorted(set(q)):
    m = q == quarter
    print(f"  {quarter}: n={m.sum():>6}  real={y_te[m].mean():.3f}  predicted={p_te[m].mean():.3f}  "
          f"brier={brier_score_loss(y_te[m], p_te[m]):.4f}")

# --- Where does the model struggle? A peek at the label's own structure -----------------------------
# In this data the label follows the star rating (2 and 4 = unhappy, 6 to 10 = happy), so the
# rating tells us how "strongly" a review is unhappy or happy. Rating 0 means "no stars were
# collected" and appears only in 2016-2023 (almost none after 2021), so the test has none.
print("\nat the tuned threshold, by star rating on the test slice (share of reviews routed):")
pred = (p_te >= thr).astype(int)
stars = test.rating.round().astype(int).to_numpy()
for s in [2, 4, 6, 8, 10]:
    mask = stars == s
    kind = "unhappy" if s <= 4 else "happy"
    meaning = "recall" if s <= 4 else "false positive rate"
    print(f"  rating {s:>2} ({kind:<7}) n={mask.sum():>6}  routed share = {meaning} = {pred[mask].mean():.3f}")

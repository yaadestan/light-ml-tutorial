"""Chapter 08 - choosing a threshold for a business cost, then a shadow-mode check.

Run from the project root:  uv run python code/ch08_threshold_shadow.py
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, make_scorer, precision_score, recall_score
from sklearn.model_selection import TunedThresholdClassifierCV
from sklearn.pipeline import make_pipeline

from ch08_data import load_telco, make_preprocessor, split_three
from common import SEED

X, y = load_telco()
X_train, X_cal, X_test, y_train, y_cal, y_test = split_three(X, y)
# Here we do not need a separate calibration split: logistic regression is already
# well calibrated, so we tune the threshold on train+cal with cross-validation.
X_fit = pd.concat([X_train, X_cal])
y_fit = pd.concat([y_train, y_cal]).to_numpy()
y_te = y_test.to_numpy()

# --- Business numbers (made up, but explicit) -------------------------------------
OFFER_COST = 20.0   # every customer we contact costs this much (discount, call...)
SAVE_VALUE = 200.0  # value of a churner who stays
ACCEPT = 0.40       # share of contacted churners that the offer actually saves
GAIN_TP = ACCEPT * SAVE_VALUE - OFFER_COST   # +60 per contacted churner
LOSS_FP = OFFER_COST                         # -20 per contacted non-churner
print(f"gain per true positive = {GAIN_TP:.0f}, loss per false positive = {LOSS_FP:.0f}")
print(f"theoretical threshold p* = LOSS_FP/(LOSS_FP+GAIN_TP) = {LOSS_FP / (LOSS_FP + GAIN_TP):.3f}")


def profit(y_true, y_pred) -> float:
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()
    return float(tp * GAIN_TP - fp * LOSS_FP)


profit_scorer = make_scorer(profit, greater_is_better=True)

prep = make_preprocessor(X)
logreg = make_pipeline(prep, LogisticRegression(max_iter=1000))

tuned = TunedThresholdClassifierCV(
    logreg, scoring=profit_scorer, cv=5, thresholds=200, random_state=SEED
).fit(X_fit, y_fit)
print(f"tuned threshold (5-fold CV on train+cal): {tuned.best_threshold_:.3f}")

p_te = tuned.estimator_.predict_proba(X_test)[:, 1]
print("\nthreshold  contacted  precision  recall  profit(test)")
rows = [("contact nobody", None), ("contact everyone", 0.0), ("0.50 (default)", 0.5),
        ("0.25 (theory)", 0.25), (f"{tuned.best_threshold_:.2f} (tuned)", tuned.best_threshold_)]
for name, thr in rows:
    if thr is None:
        pred = np.zeros_like(y_te)
    else:
        pred = (p_te >= thr).astype(int)
    prec = precision_score(y_te, pred, zero_division=0)
    rec = recall_score(y_te, pred, zero_division=0)
    print(f"{name:<18} {pred.sum():>9} {prec:>10.3f} {rec:>7.3f} {profit(y_te, pred):>10.0f}")

# --- Shadow mode simulation -------------------------------------------------------
# Champion: today's rule (threshold 0.5). Challenger: the tuned threshold.
# In shadow mode only the champion acts; the challenger's decision is merely LOGGED.
# When outcomes arrive we replay: what would the challenger have earned?
champ = (p_te >= 0.5).astype(int)
chall = (p_te >= tuned.best_threshold_).astype(int)
agree = (champ == chall).mean()
print(f"\nshadow: decisions agree on {agree:.1%} of customers")


def per_row_profit(y_true, pred):
    return np.where(pred == 1, np.where(y_true == 1, GAIN_TP, -LOSS_FP), 0.0)


diff = per_row_profit(y_te, chall) - per_row_profit(y_te, champ)
print(f"challenger - champion profit on test stream: {diff.sum():.0f}")

# Paired bootstrap: is the difference stable, or could it be luck?
rng = np.random.default_rng(SEED)
boots = np.array([diff[rng.integers(0, len(diff), len(diff))].sum() for _ in range(2000)])
lo, hi = np.percentile(boots, [2.5, 97.5])
print(f"95% bootstrap interval of the difference: [{lo:.0f}, {hi:.0f}]")
promote = lo > 0
print("promote challenger?", "yes (interval above 0)" if promote else "no (not clearly better)")

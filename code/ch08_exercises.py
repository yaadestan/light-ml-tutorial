"""Chapter 08 - solutions of the exercises.

Run from the project root:  uv run python code/ch08_exercises.py
"""
from __future__ import annotations

import pandas as pd
from sklearn.calibration import CalibratedClassifierCV
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, confusion_matrix, log_loss, make_scorer
from sklearn.model_selection import TunedThresholdClassifierCV
from sklearn.pipeline import make_pipeline

from ch08_data import load_telco, make_preprocessor, split_three
from common import SEED

X, y = load_telco()
X_train, X_cal, X_test, y_train, y_cal, y_test = split_three(X, y)
prep = make_preprocessor(X)

# ---- Exercise 2 of the chapter: the offer is less effective (20% accept instead of 40%) -------------
print("--- exercise 2 (Telco): ACCEPT = 0.20 ---")
gain_tp = 0.20 * 200 - 20  # +20
loss_fp = 20
print(f"theoretical threshold = {loss_fp / (loss_fp + gain_tp):.2f}")


def profit(y_true, y_pred) -> float:
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()
    return float(tp * gain_tp - fp * loss_fp)


tuned = TunedThresholdClassifierCV(
    make_pipeline(prep, LogisticRegression(max_iter=1000)),
    scoring=make_scorer(profit), cv=5, thresholds=200, random_state=SEED,
).fit(X_train, y_train.to_numpy())
print(f"tuned threshold = {tuned.best_threshold_:.3f}")

# ---- Exercise 3 of the chapter: calibrate with cross-validation instead of a separate split ---------
print("\n--- exercise 3 (Telco): CalibratedClassifierCV(forest, isotonic, cv=5) on train+cal ---")

X_fit = pd.concat([X_train, X_cal])
y_fit = pd.concat([y_train, y_cal]).to_numpy()
forest = make_pipeline(prep, RandomForestClassifier(n_estimators=300, random_state=SEED))
cv_cal = CalibratedClassifierCV(forest, method="isotonic", cv=5).fit(X_fit, y_fit)
p = cv_cal.predict_proba(X_test)[:, 1]
print(f"brier={brier_score_loss(y_test, p):.4f} logloss={log_loss(y_test, p):.4f}")

# ---- Extra experiment: stronger regularization (small C) vs calibration --------------------
print("\n--- extra experiment: LogisticRegression C ---")
for C in [0.001, 0.01, 1.0, 100.0]:
    m = make_pipeline(prep, LogisticRegression(C=C, max_iter=1000)).fit(X_train, y_train)
    p = m.predict_proba(X_test)[:, 1]
    print(f"C={C:<7} brier={brier_score_loss(y_test, p):.4f} logloss={log_loss(y_test, p):.4f} "
          f"mean predicted={p.mean():.3f} (real rate {y_test.mean():.3f}) max p={p.max():.2f}")

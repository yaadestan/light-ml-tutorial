"""Chapter 08 - probabilities you can trust: calibration on Telco churn.

Run from the project root:  uv run python code/ch08_calibration.py
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from sklearn.calibration import CalibratedClassifierCV, calibration_curve
from sklearn.ensemble import RandomForestClassifier
from sklearn.frozen import FrozenEstimator
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, log_loss, roc_auc_score
from sklearn.pipeline import make_pipeline

from ch08_data import load_telco, make_preprocessor, split_three
from common import SEED, out_dir

X, y = load_telco()
X_train, X_cal, X_test, y_train, y_cal, y_test = split_three(X, y)
print(f"rows: train={len(X_train)} cal={len(X_cal)} test={len(X_test)}")
print(f"churn rate: train={y_train.mean():.3f} cal={y_cal.mean():.3f} test={y_test.mean():.3f}")

prep = make_preprocessor(X)

# Model A: logistic regression (usually already well calibrated).
logreg = make_pipeline(prep, LogisticRegression(max_iter=1000))
# Model B: a random forest with fully grown trees (known to be badly calibrated).
forest = make_pipeline(
    prep, RandomForestClassifier(n_estimators=300, min_samples_leaf=1, random_state=SEED, n_jobs=1)
)
logreg.fit(X_train, y_train)
forest.fit(X_train, y_train)


def ece(y_true, p, n_bins: int = 10) -> float:
    """Expected Calibration Error: weighted mean |observed rate - mean prediction| per bin."""
    bins = np.linspace(0, 1, n_bins + 1)
    idx = np.clip(np.digitize(p, bins[1:-1]), 0, n_bins - 1)
    total = 0.0
    for b in range(n_bins):
        m = idx == b
        if m.any():
            total += m.mean() * abs(y_true[m].mean() - p[m].mean())
    return float(total)


def report(name: str, model) -> np.ndarray:
    p = model.predict_proba(X_test)[:, 1]
    yt = y_test.to_numpy()
    print(
        f"{name:<28} brier={brier_score_loss(yt, p):.4f} logloss={log_loss(yt, p):.4f} "
        f"ece={ece(yt, p):.4f} roc_auc={roc_auc_score(yt, p):.4f} pr_auc={average_precision_score(yt, p):.4f}"
    )
    return p


# Baseline that knows nothing: always predict the training churn rate.
base = np.full(len(y_test), y_train.mean())
yt = y_test.to_numpy()
print(f"{'constant (base rate)':<28} brier={brier_score_loss(yt, base):.4f} logloss={log_loss(yt, base):.4f}")

probs = {"logreg": report("logreg", logreg), "forest (raw)": report("forest (raw)", forest)}

# Calibrate the (already fitted) forest on the calibration split only.
for method in ["sigmoid", "isotonic", "temperature"]:
    cal = CalibratedClassifierCV(FrozenEstimator(forest), method=method)
    # .to_numpy(): in scikit-learn 1.9.1 method="temperature" does y[0], which fails on a
    # pandas Series whose index does not start at 0 (a KeyError). A numpy array is safe.
    cal.fit(X_cal, y_cal.to_numpy())
    probs[f"forest + {method}"] = report(f"forest + {method}", cal)

# Reliability diagram.
fig, ax = plt.subplots(figsize=(6, 6))
ax.plot([0, 1], [0, 1], "k--", label="perfect")
for name, p in probs.items():
    frac_pos, mean_pred = calibration_curve(yt, p, n_bins=10, strategy="quantile")
    ax.plot(mean_pred, frac_pos, marker="o", label=name)
ax.set_xlabel("mean predicted probability")
ax.set_ylabel("observed churn rate")
ax.legend()
fig.savefig(out_dir() / "ch08_reliability.png", dpi=120, bbox_inches="tight")
print("saved outputs/ch08_reliability.png")

# Reliability table for the raw forest, so the idea is visible without a plot.
frac_pos, mean_pred = calibration_curve(yt, probs["forest (raw)"], n_bins=5, strategy="quantile")
print("raw forest, 5 quantile bins: mean_predicted -> observed")
for mp, fp in zip(mean_pred, frac_pos):
    print(f"  {mp:.3f} -> {fp:.3f}")

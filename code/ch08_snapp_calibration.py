"""Chapter 08 - are the probabilities of a Persian text classifier trustworthy? (SnappFood)

Task: predict "unhappy customer" (feeling SAD) from the comment text. Train on 2021-2022,
calibrate on 2023, test on 2024-2025. Run: uv run python code/ch08_snapp_calibration.py
Dataset: SnappFood comments (Apache-2.0 per the dataset card), see the data box in the chapter.
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.calibration import CalibratedClassifierCV, calibration_curve
from sklearn.feature_extraction.text import HashingVectorizer
from sklearn.frozen import FrozenEstimator
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, log_loss, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.svm import LinearSVC

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ch08_snapp_data import load_labeled, time_split  # noqa: E402
from common import ROOT  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")

df = load_labeled()
print(f"labeled reviews (HAPPY/SAD with text): {len(df):,}")
print("\nrating vs label (why rating must not be a feature):")
print(pd.crosstab(df.rating.round().astype(int), df.y.map({0: "HAPPY", 1: "SAD"})).to_string())
print("\nunhappy share by year:")
print(df.groupby(df.created.dt.year).y.agg(["mean", "size"]).round(3).T.to_string())

parts = time_split(df)
for name, part in parts.items():
    print(f"{name:<5} {part.created.min().date()} .. {part.created.max().date()}  "
          f"n={len(part):,}  unhappy share={part.y.mean():.3f}")
X = {k: v.text.to_numpy() for k, v in parts.items()}
y = {k: v.y.to_numpy() for k, v in parts.items()}


def make(clf):
    """Hashed character n-grams (2-4 inside word boundaries) + a linear model. No vocabulary
    to store, and a misspelling still shares most of its n-grams with the right spelling."""
    return make_pipeline(
        HashingVectorizer(analyzer="char_wb", ngram_range=(2, 4), n_features=2**18,
                          alternate_sign=False, norm="l2"),
        clf,
    )


models = {
    "logistic": make(LogisticRegression(C=3.0, max_iter=300)),
    # class_weight="balanced" is the usual cure for imbalance, but it inflates probabilities
    "logistic balanced": make(LogisticRegression(C=3.0, max_iter=300, class_weight="balanced")),
    # a linear SVM is fast and accurate, but it has no probabilities at all (only a score)
    "linear SVM": make(LinearSVC(C=0.3)),
}
for m in models.values():
    m.fit(X["train"], y["train"])


def ece(y_true, p, n_bins: int = 10) -> float:
    """Expected Calibration Error: weighted mean |observed rate - mean prediction| per bin."""
    idx = np.clip(np.digitize(p, np.linspace(0, 1, n_bins + 1)[1:-1]), 0, n_bins - 1)
    return float(sum((idx == b).mean() * abs(y_true[idx == b].mean() - p[idx == b].mean())
                     for b in range(n_bins) if (idx == b).any()))


def report(name: str, p: np.ndarray) -> None:
    yt = y["test"]
    print(f"{name:<30} brier={brier_score_loss(yt, p):.4f} logloss={log_loss(yt, p):.4f} "
          f"ece={ece(yt, p):.4f} roc_auc={roc_auc_score(yt, p):.4f} pr_auc={average_precision_score(yt, p):.4f} "
          f"mean p={p.mean():.3f}")


print(f"\nreal unhappy share on test: {y['test'].mean():.3f}")
base = np.full(len(y["test"]), y["train"].mean())
print(f"{'constant (train base rate)':<30} brier={brier_score_loss(y['test'], base):.4f} "
      f"logloss={log_loss(y['test'], base):.4f}")

probs: dict[str, np.ndarray] = {}
for mname, model in models.items():
    print(f"\n== {mname} ==")
    if hasattr(model, "predict_proba"):
        probs[f"{mname} raw"] = model.predict_proba(X["test"])[:, 1]
        report(f"{mname} raw", probs[f"{mname} raw"])
    else:
        print("(no predict_proba: only a score, so no raw probability metrics)")
    for method in ["sigmoid", "isotonic", "temperature"]:
        cal = CalibratedClassifierCV(FrozenEstimator(model), method=method)
        # y is a numpy array on purpose: with a pandas Series whose index does not start
        # at 0, method="temperature" fails with KeyError: 0 (seen in scikit-learn 1.9.1).
        cal.fit(X["cal"], y["cal"])
        probs[f"{mname} + {method}"] = cal.predict_proba(X["test"])[:, 1]
        report(f"{mname} + {method}", probs[f"{mname} + {method}"])

# Reliability tables: 8 equal-count bins, before and after calibrating the "balanced" model.
for key in ["logistic balanced raw", "logistic balanced + isotonic"]:
    frac, mean_pred = calibration_curve(y["test"], probs[key], n_bins=8, strategy="quantile")
    print(f"\n{key}, 8 equal-count bins on test: mean predicted -> observed unhappy share")
    for mp, fp in zip(mean_pred, frac):
        print(f"  {mp:.3f} -> {fp:.3f}")

fig, axes = plt.subplots(1, 2, figsize=(11, 4.6), sharey=True)
styles = [
    ("#0f766e", "-", 2.8, 6),
    ("#e76f51", "--", 2.2, 5),
    ("#4f46e5", ":", 2.0, 4),
]
panels = [
    ("logistic: raw vs balanced vs isotonic", ["logistic raw", "logistic balanced raw", "logistic balanced + isotonic"]),
    ("linear SVM: three calibration methods (nearly overlapping)", ["linear SVM + sigmoid", "linear SVM + isotonic", "linear SVM + temperature"]),
]
for ax, (title, keys) in zip(axes, panels):
    ax.plot([0, 1], [0, 1], color="#6b7280", ls="--", lw=1.2, label="perfect")
    for name, (color, ls, lw, ms) in zip(keys, styles):
        f, m = calibration_curve(y["test"], probs[name], n_bins=10, strategy="quantile")
        ax.plot(m, f, color=color, ls=ls, lw=lw, marker="o", ms=ms, label=name)
    ax.set_title(title, fontsize=10)
    ax.set_xlabel("mean predicted probability")
    ax.legend(loc="upper left", fontsize=8)
axes[0].set_ylabel("observed unhappy share")
fig.suptitle("SnappFood test reliability curves (10 equal-count bins)", fontsize=11)
fig.tight_layout()
(ROOT / "figures").mkdir(exist_ok=True)
fig.savefig(ROOT / "figures" / "ch08_snapp_reliability.png", dpi=110, bbox_inches="tight")
print("saved figures/ch08_snapp_reliability.png")

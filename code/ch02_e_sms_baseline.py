"""Chapter 02 / part E: a hashed char+word n-gram baseline on SMS spam."""
import time

import numpy as np
from sklearn.linear_model import LogisticRegression, SGDClassifier
from sklearn.metrics import average_precision_score, classification_report
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline

from ch02_common import SEED, hashed_features, load_sms, precision_recall_at

df = load_sms()
print("rows:", len(df), "| spam share:", round(df.y.mean(), 3))
print("exact duplicate texts:", int(df.text.duplicated().sum()))

# 1) Duplicates leak between train and test and make scores look better than reality.
leaky_tr, leaky_te = train_test_split(df, test_size=0.2, stratify=df.y, random_state=SEED)
print("test rows whose text also appears in train (naive split):",
      int(leaky_te.text.isin(leaky_tr.text).sum()), "of", len(leaky_te))

# 2) Deduplicate first, then split. This is the split we use from now on.
df = df.drop_duplicates("text").reset_index(drop=True)
train, test = train_test_split(df, test_size=0.2, stratify=df.y, random_state=SEED)
print("after dedupe:", len(df), "rows ->", len(train), "train /", len(test), "test")


def evaluate(name, model):
    t0 = time.perf_counter()
    model.fit(train.text, train.y)
    fit_s = time.perf_counter() - t0
    proba = model.predict_proba(test.text)[:, 1]
    p, r, n = precision_recall_at(test.y, proba, 0.5)
    ap = average_precision_score(test.y, proba)
    print(f"{name:34s} precision={p:.3f} recall={r:.3f} flagged={n:3d} AP={ap:.3f} fit={fit_s:.2f}s")
    return model


sgd = SGDClassifier(loss="log_loss", alpha=1e-5, max_iter=50, tol=None, random_state=SEED)
sgd_bal = SGDClassifier(loss="log_loss", alpha=1e-5, max_iter=50, tol=None,
                        class_weight="balanced", random_state=SEED)
logreg = LogisticRegression(C=10, max_iter=1000)
logreg_bal = LogisticRegression(C=10, max_iter=1000, class_weight="balanced")

models = {}
for name, clf in [("SGD log_loss", sgd), ("SGD log_loss balanced", sgd_bal),
                  ("LogisticRegression C=10", logreg),
                  ("LogisticRegression C=10 balanced", logreg_bal)]:
    models[name] = evaluate(name, make_pipeline(hashed_features(), clf))

best = models["LogisticRegression C=10"]
pred = (best.predict_proba(test.text)[:, 1] >= 0.5).astype(int)
print()
print(classification_report(test.y, pred, target_names=["ham", "spam"], digits=3))

# 3) How small is the model? Non-zero weights = what you would have to ship.
coef = best[-1].coef_.ravel()
print("hash buckets:", coef.size, "| non-zero weights:", int((coef != 0).sum()),
      "| float32 size if dense: %.1f MB" % (coef.size * 4 / 1e6))
top = np.argsort(np.abs(coef))[-5:][::-1]
print("5 heaviest buckets (index, weight):", [(int(i), round(float(coef[i]), 2)) for i in top])

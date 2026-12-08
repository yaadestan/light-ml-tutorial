"""Chapter 09 / part 2: champion vs challenger on the frozen benchmark, promotion rule, rollback."""
import json
import os

import joblib
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import precision_recall_curve
from sklearn.pipeline import make_pipeline

import ch09_lib as lib
import common

folder = common.out_dir() / "ch09" / "dataset_v1"
train, val, test = (lib.load_split(folder, s) for s in ("train", "val", "test"))
models_dir = common.out_dir() / "ch09" / "models"
models_dir.mkdir(parents=True, exist_ok=True)


def make_champion():  # word 1-2 grams
    return make_pipeline(TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True),
                         LogisticRegression(C=10, max_iter=1000))


def make_challenger():  # char n-grams (robust to typos / obfuscation)
    return make_pipeline(TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), min_df=2,
                                         sublinear_tf=True),
                         LogisticRegression(C=10, max_iter=1000))


def pick_threshold(y, p, min_precision=0.98):
    """Lowest threshold whose precision on `y` is >= min_precision (max recall under the guardrail)."""
    prec, rec, thr = precision_recall_curve(y, p)
    ok = np.where(prec[:-1] >= min_precision)[0]
    return float(thr[ok[0]]) if len(ok) else 1.0


def prec_rec(y, p, thr):
    pred = p >= thr
    tp = int((pred & (y == 1)).sum())
    return tp / max(int(pred.sum()), 1), tp / int((y == 1).sum())


scores, thresholds = {}, {}
for name, factory in (("champion", make_champion), ("challenger", make_challenger)):
    model = factory().fit(train.text, train.label)
    joblib.dump(model, models_dir / f"{name}.joblib")
    thr = pick_threshold(val.label.to_numpy(), model.predict_proba(val.text)[:, 1])
    p_test = model.predict_proba(test.text)[:, 1]
    scores[name] = (thr, p_test)
    thresholds[name] = thr
    pr, rc = prec_rec(test.label.to_numpy(), p_test, thr)
    print(f"{name:10s} threshold={thr:.3f}  TEST precision={pr:.3f} recall={rc:.3f}")

# Both thresholds are saved: the registry only keeps promoted versions, but the shadow test
# (ch09_03) needs the challenger's threshold too.
(models_dir / "thresholds.json").write_text(json.dumps(thresholds, indent=2))

# ---- promotion rule: paired bootstrap of the recall difference on the frozen test set ----
y = test.label.to_numpy()
rng = np.random.default_rng(common.SEED)
diffs, precs = [], []
for _ in range(2000):
    idx = rng.integers(0, len(y), len(y))  # same resample for both models = paired
    yb = y[idx]
    if yb.sum() == 0:
        continue
    (pc, rc_c), (pn, rc_n) = (prec_rec(yb, scores[n][1][idx], scores[n][0]) for n in ("champion", "challenger"))
    diffs.append(rc_n - rc_c)
    precs.append(pn)
lo, hi = np.percentile(diffs, [2.5, 97.5])
pr_n, _ = prec_rec(y, scores["challenger"][1], scores["challenger"][0])
print(f"recall diff (challenger - champion): mean={np.mean(diffs):+.3f}  95% CI=[{lo:+.3f}, {hi:+.3f}]")

# Rule: precision guardrail AND the CI must not show a regression worse than 1 point AND mean gain > 0.
promote_ok = pr_n >= 0.97 and lo > -0.01 and np.mean(diffs) > 0
print("promote challenger?", promote_ok)

# ---- registry with optimistic concurrency + atomic write + rollback ----
REG = models_dir / "registry.json"


def read_registry():
    return json.loads(REG.read_text()) if REG.exists() else {"current": None, "history": []}


def write_registry(reg):
    tmp = REG.with_suffix(".tmp")
    tmp.write_text(json.dumps(reg, indent=2))
    os.replace(tmp, REG)  # atomic: readers never see a half-written file


def promote(version, threshold, expected_current):
    reg = read_registry()
    if reg["current"] != expected_current:  # someone else promoted meanwhile -> refuse
        raise RuntimeError(f"conflict: current is {reg['current']}, expected {expected_current}")
    reg["history"].append({"version": version, "threshold": threshold})
    reg["current"] = version
    write_registry(reg)


def rollback(expected_current):
    reg = read_registry()
    if reg["current"] != expected_current or len(reg["history"]) < 2:
        raise RuntimeError("nothing to roll back or conflict")
    reg["history"].pop()
    reg["current"] = reg["history"][-1]["version"]
    write_registry(reg)


if REG.exists():
    REG.unlink()
promote("champion", scores["champion"][0], expected_current=None)
if promote_ok:
    promote("challenger", scores["challenger"][0], expected_current="champion")
print("registry current:", read_registry()["current"])
try:
    promote("challenger", 0.5, expected_current="stale-version")
except RuntimeError as e:
    print("stale promote refused:", e)
# Rollback drill (do it BEFORE you need it): force-promote the other model, then roll back.
before = read_registry()["current"]
other = "challenger" if before == "champion" else "champion"
promote(other, scores[other][0], expected_current=before)
print("forced promote, current:", read_registry()["current"])
rollback(expected_current=other)
print("after rollback current:", read_registry()["current"])

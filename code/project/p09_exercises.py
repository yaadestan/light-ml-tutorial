"""Solutions of the exercises of the project chapters (each block says which chapter it belongs to).

Run: uv run python code/project/p09_exercises.py      (needs p01, p03 and p06 first)
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

sys.path.insert(0, str(Path(__file__).resolve().parent))
import plib  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
for _name, _step in (("clean.parquet", "p01_clean.py"), ("split_sample.parquet", "p03_split_baselines.py")):
    if not (plib.OUT / _name).exists():
        sys.exit(f"{_name} is missing: run code/project/{_step} first (order: p00, p01, p03, p06).")
sp = pd.read_parquet(plib.OUT / "split_sample.parquet")
tr, va, te = (sp[sp.split == k] for k in ("train", "val", "test"))
va, te = va[va.rating != 6], te[te.rating != 6]
yv, yt = va.y.to_numpy(), te.y.to_numpy()
clean = pd.read_parquet(plib.OUT / "clean.parquet", columns=["y", "seen_before", "rating", "rate", "status"])

print("== Chapter 1, exercise 1: negative share among repeated and new texts ==")
for flag, g in clean.groupby("seen_before"):
    print(f"seen_before={flag}: rows {len(g):7d}, negative share {g.y.mean():.3f}")

print("\n== Chapter 2, exercise 1: are `rate` and `status` useful columns? ==")
print(f"rows where rate == rating: {(clean.rate == clean.rating).mean():.4f} | distinct values of status: {clean.status.nunique()}")

Xtr, Xva, Xte = (plib.featurize(d.norm) for d in (tr, va, te))
model = LogisticRegression(C=4, max_iter=300).fit(Xtr, tr.y)
pv, pt = model.predict_proba(Xva)[:, 1], model.predict_proba(Xte)[:, 1]
grid = np.linspace(0.02, 0.98, 97)
rng = np.random.default_rng(plib.SEED)

print("\n== Chapter 3, exercise 1: precision and support of every rule keyword on validation ==")
KEYWORDS = ["افتضاح", "مزخرف", "بی کیفیت", "بد بود", "سرد", "دیر", "نرسید", "سفت", "بیات", "شور", "خام",
            "کم بود", "نبود", "گرون", "پشیمون", "مونده"]
for k in KEYWORDS:
    hit = va.norm.str.contains(k).to_numpy()                                   # substring match (what the rule does)
    whole = va.norm.map(lambda s_: f" {k} " in f" {s_} ").to_numpy()           # whole-word match
    print(f"{k:10s} substring: {int(hit.sum()):5d} comments, precision {yv[hit].mean():.3f} | "
          f"whole word: {int(whole.sum()):5d} comments, precision {yv[whole].mean():.3f}")

print("\n== Chapter 3, exercise 2: how much does the threshold from validation depend on the validation sample? ==")
best = []
for _ in range(20):
    idx = rng.choice(len(yv), 2000, replace=False)                       # a validation sample of only 2000 comments
    f1 = [plib.prf(yv[idx], (pv[idx] >= t).astype(int))[2] for t in grid]
    best.append(grid[int(np.argmax(f1))])
print(f"best-F1 threshold over 20 samples of 2000 comments: min {min(best):.2f}, median {np.median(best):.2f}, max {max(best):.2f}")

print("\n== Chapter 4, exercise 1: a missed complaint costs only 3 instead of 8 ==")
for c_fn in (8.0, 3.0):
    cost = lambda t: ((pv >= t) & (yv == 0)).sum() + c_fn * ((pv < t) & (yv == 1)).sum()
    t = float(grid[int(np.argmin([cost(t) for t in grid]))])
    print(f"c_fn={c_fn:.0f}: best threshold {t:.2f} (theory {1 / (1 + c_fn):.3f}), test flagged share {(pt >= t).mean():.3f}")

print("\n== Chapter 5, exercise 2: false alarms of 8-10 stars - how many have a high score? ==")
te2 = te.assign(p=pt)
fp = te2[(te2.y == 0) & (te2.p >= 0.43)]
print(f"false alarms {len(fp)}; with p >= 0.8: {(fp.p >= 0.8).sum()}; with 10 stars: {(fp.rating == 10).sum()}")

print("\n== Chapter 6, exercise 1: a stricter pruning budget ==")
model_path = plib.OUT / "model.json"
if not model_path.exists():
    print("model.json is missing: run code/project/p06_package.py first, then run this script again.")
else:
    w, b = model.coef_[0], float(model.intercept_[0])
    tau = json.loads(model_path.read_text(encoding="utf-8"))["threshold"]
    for min_abs in (0.3, 0.5, 1.0):
        keep = np.abs(w) > min_abs
        p = 1 / (1 + np.exp(-(Xte @ np.where(keep, w, 0.0) + b)))
        f = (p >= tau).astype(int)
        print(f"|w| > {min_abs}: {int(keep.sum()):6d} weights, test F1 {plib.prf(yt, f)[2]:.3f}, flagged {f.mean():.3f}")

print("\n== Chapter 7, exercise 1: PSI alarms on weeks with NO drift ==")
fals = 0
for _ in range(200):
    cur = rng.choice(pt, 1000, replace=False)
    fals += plib.psi(pv, cur) > 0.1
print(f"weeks with PSI > 0.1 out of 200 random 1000-comment weeks drawn from the test period: {fals}")

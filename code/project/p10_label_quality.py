"""Project chapter 2 (extra): how good are the labels, and what does a label cost?

Run: uv run python code/project/p10_label_quality.py     (needs p01 and p03 first)
Part 1 is a toy (invented annotators); parts 2-4 use the real project data.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import cohen_kappa_score

sys.path.insert(0, str(Path(__file__).resolve().parent))
import plib  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")


def pair(both, a_only, b_only, neither):
    """Two annotators' labels (1 = complaint) from the four cells of the agreement table."""
    a = np.r_[np.ones(both), np.ones(a_only), np.zeros(b_only), np.zeros(neither)].astype(int)
    b = np.r_[np.ones(both), np.zeros(a_only), np.ones(b_only), np.zeros(neither)].astype(int)
    return a, b


# ---- 1) a toy: two people label the same 100 comments (INVENTED numbers) ---------------------------------
print("[1] toy: two annotators, 100 comments each (invented)")
for name, cells in (("A: 20 both, 5 + 5 one-sided", (20, 5, 5, 70)), ("B: 2 both, 3 + 3 one-sided", (2, 3, 3, 92))):
    a, b = pair(*cells)
    po = float((a == b).mean())
    pe = float(a.mean() * b.mean() + (1 - a.mean()) * (1 - b.mean()))
    print(f"  {name:30s} agreement {po:.2f} | expected by chance {pe:.3f} | kappa {(po - pe) / (1 - pe):.3f} "
          f"(sklearn {cohen_kappa_score(a, b):.3f})")
a, b = pair(20, 5, 5, 70)
rng = np.random.default_rng(plib.SEED)
ks = []
for _ in range(1000):
    i = rng.integers(0, 100, 100)
    ks.append(cohen_kappa_score(a[i], b[i]))
print(f"  toy A, bootstrap 95% interval of kappa over 1000 resamples of the 100 comments: "
      f"[{np.percentile(ks, 2.5):.2f}, {np.percentile(ks, 97.5):.2f}]")

# ---- 2) the real data: the same text with two different labels --------------------------------------------
clean = pd.read_parquet(plib.OUT / "clean.parquet", columns=["norm", "y"])
conf = clean.groupby("norm").y.nunique()
print(f"\n[2] texts that carry both labels: {int((conf > 1).sum())} of {len(conf)} unique texts ({(conf > 1).mean():.2%})")

# ---- 3) the real data: model against the label, same kappa ----------------------------------------------------
sp = pd.read_parquet(plib.OUT / "split_sample.parquet")
tr, te = sp[sp.split == "train"], sp[sp.split == "test"]
te = te[te.rating != 6]
model = LogisticRegression(C=4, max_iter=300).fit(plib.featurize(tr.norm), tr.y)
pred = (model.predict_proba(plib.featurize(te.norm))[:, 1] >= 0.43).astype(int)
print(f"\n[3] model (T=0.43) vs the label on {len(te)} test rows: agreement {(pred == te.y.to_numpy()).mean():.3f}, "
      f"kappa {cohen_kappa_score(te.y, pred):.3f}")

# ---- 4) what do more labelled rows buy? A learning curve on the frozen test rows ---------------------------------
Xte, yte = plib.featurize(te.norm), te.y.to_numpy()
print("\n[4] test F1 (T=0.43) when only the first n training rows are labelled (random order, seed 42)")
shuffled = tr.sample(frac=1.0, random_state=plib.SEED)
for n in (2_000, 5_000, 15_000, 50_000, 150_000):
    part = shuffled.iloc[:n]
    m = LogisticRegression(C=4, max_iter=300).fit(plib.featurize(part.norm), part.y)
    print(f"  n={n:7d}  F1 {plib.prf(yte, (m.predict_proba(Xte)[:, 1] >= 0.43).astype(int))[2]:.3f}")

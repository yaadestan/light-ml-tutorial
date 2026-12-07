"""Project chapter 2: where the label comes from, a too-good score (leakage), duplicates, imbalance, label noise.

Run: uv run python code/project/p02_labels_leakage.py     (needs p01_clean.py first)
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import sparse
from sklearn.linear_model import LogisticRegression

sys.path.insert(0, str(Path(__file__).resolve().parent))
import plib  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
df = pd.read_parquet(plib.OUT / "clean.parquet")

# ---- A) the label is a function of the star rating --------------------------------------------
print("[A] rows per (rating, label); label 1 = SAD (negative)")
print(pd.crosstab(df.rating, df.y).to_string())

# A random 200k sample keeps the experiments fast. Seeded, so every run uses the same rows.
s = df.sample(200_000, random_state=plib.SEED).reset_index(drop=True)
X = plib.featurize(s.norm)
y = s.y.to_numpy()
print(f"\nsample: {len(s)} rows, negative share {y.mean():.3f}")


def fit_eval(Xtr, ytr, Xte, yte, **kw):
    m = LogisticRegression(C=kw.pop("C", 4.0), max_iter=300, **kw).fit(Xtr, ytr)
    pred = m.predict(Xte)
    return m, float((pred == yte).mean()), plib.prf(yte, pred)


def line(name, acc, prf):
    return f"  {name:34s} accuracy {acc:.3f} | precision {prf[0]:.3f} recall {prf[1]:.3f} F1 {prf[2]:.3f}"


# ---- B) a too-good score: the rating column is the label in disguise ---------------------------
rng = np.random.default_rng(plib.SEED)
test = rng.random(len(s)) < 0.2                                    # plain random 80/20 split of rows
levels = [0, 2, 4, 6, 8, 10]
R = sparse.csr_matrix((s.rating.to_numpy()[:, None] == np.array(levels)[None, :]).astype(float))
print("\n[B] random 80/20 split, 'what features are allowed?' experiment")
maj = np.zeros(test.sum(), dtype=int)
print(line("majority class (always 'positive')", float((maj == y[test]).mean()), plib.prf(y[test], maj)))
_, a, p = fit_eval(R[~test], y[~test], R[test], y[test]); print(line("rating only", a, p))
m_text, a, p = fit_eval(X[~test], y[~test], X[test], y[test]); print(line("text only", a, p))
_, a, p = fit_eval(sparse.hstack([X, R * 3]).tocsr()[~test], y[~test], sparse.hstack([X, R * 3]).tocsr()[test], y[test])
print(line("text + rating (the leak)", a, p))
print("  rating 0 is the only level that is not decisive:",
      {int(k): round(float(v), 3) for k, v in s.groupby("rating").y.mean().items()})

# ---- C) duplicates across the split --------------------------------------------------------------
seen = s.norm[~test].unique()
in_train = s.norm[test].isin(set(seen)).to_numpy()
pred = m_text.predict(X[test])
print(f"\n[C] test rows whose exact text is also in train: {in_train.mean():.1%}")
for name, mask in (("text seen in train", in_train), ("text NOT seen in train", ~in_train)):
    print(f"  {name:24s} n={int(mask.sum()):6d}  accuracy {(pred[mask] == y[test][mask]).mean():.3f}  "
          f"F1 {plib.prf(y[test][mask], pred[mask])[2]:.3f}")
bucket = (pd.util.hash_pandas_object(s.norm, index=False).to_numpy() % 5) == 0   # same text -> same side
mg, a, p = fit_eval(X[~bucket], y[~bucket], X[bucket], y[bucket])
print(line("group split (text never shared)", a, p))
print(line("random split (as above)", float((pred == y[test]).mean()), plib.prf(y[test], pred)))

# ---- D) class imbalance -------------------------------------------------------------------------------
print("\n[D] imbalance: negative share", f"{y.mean():.3f}", "-> accuracy of 'always positive' =", f"{1 - y.mean():.3f}")
_, a, p = fit_eval(X[~bucket], y[~bucket], X[bucket], y[bucket], class_weight="balanced")
print(line("class_weight='balanced'", a, p))

# ---- E) label noise: stars 6 are labelled HAPPY, but what does the text say? --------------
proba = mg.predict_proba(X[bucket])[:, 1]
sb = s[bucket].assign(p=proba)
print("\n[E] mean model probability of 'negative' by star rating (group-split test rows):")
print(sb.groupby("rating").p.agg(["mean", "count"]).round(3).to_string())
hid = sb[(sb.y == 0) & (sb.p > 0.9)]
print(f"[E] labelled HAPPY but the text model is >90% sure it is negative: {len(hid)} rows "
      f"({len(hid) / (sb.y == 0).sum():.2%} of HAPPY rows); by rating:", hid.rating.value_counts().sort_index().to_dict())
for t in hid[hid.rating == 6].norm.head(4):
    print("   ", t[:110])
conf = df.groupby("norm").y.nunique()
print(f"[E] texts that carry BOTH labels: {int((conf > 1).sum())} of {len(conf)} unique texts")

amb = (s.rating == 6).to_numpy()
tr_ok = ~bucket & ~amb
m2, _, _ = fit_eval(X[tr_ok], y[tr_ok], X[bucket], y[bucket])
print("\n[E] train without the ambiguous 6-star rows (evaluate on rows with clear labels / on the 6-star rows)")
for name, model in (("trained on everything", mg), (f"trained without 6 stars", m2)):
    clear = bucket & ~amb
    pc = model.predict(X[clear])
    pa = model.predict(X[bucket & amb])
    print(f"  {name:26s} clear rows F1 {plib.prf(y[clear], pc)[2]:.3f} | 6-star rows predicted negative: {pa.mean():.3f}")

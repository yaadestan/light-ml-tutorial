"""Project chapter 3: a temporal split vs a random split, and baselines that are hard to beat.

Run: uv run python code/project/p03_split_baselines.py      (needs p01_clean.py first)
Writes: outputs/project/split_sample.parquet (the exact rows used later by p04..p07)
"""
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB

sys.path.insert(0, str(Path(__file__).resolve().parent))
import plib  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
df = pd.read_parquet(plib.OUT / "clean.parquet")


def take(mask, n):
    d = df[mask]
    return d.sample(min(n, len(d)), random_state=plib.SEED)


# Time order: train = 2020-2022, validation = 2023, test (frozen) = 2024 and later.
# 6-star rows are ambiguous (challenge 3): never used for training, and reported separately.
tr = take((df.year <= 2022) & (df.rating != 6), 150_000)
va = take(df.year == 2023, 50_000)
te = take(df.year >= 2024, 60_000)
sp = pd.concat([tr.assign(split="train"), va.assign(split="val"), te.assign(split="test")]).reset_index(drop=True)
dest = plib.OUT / "split_sample.parquet"
sp.to_parquet(dest.with_suffix(".parquet.part"), index=False)
os.replace(dest.with_suffix(".parquet.part"), dest)
print(f"train {len(tr)} ({tr.ts.min():%Y-%m} .. {tr.ts.max():%Y-%m}) | val {len(va)} | test {len(te)} "
      f"({te.ts.min():%Y-%m} .. {te.ts.max():%Y-%m}) | negative share {tr.y.mean():.3f} / {va.y.mean():.3f} / {te.y.mean():.3f}")
clear = lambda d: (d.rating != 6).to_numpy()   # evaluation rows with an unambiguous label
print(f"rows with clear labels: val {clear(va).sum()}, test {clear(te).sum()}")

Xtr, Xva, Xte = (plib.featurize(d.norm) for d in (tr, va, te))


def f1_at(y, p, t):
    return plib.prf(y, (p >= t).astype(int))[2]


def best_threshold(y, p):
    ts = np.linspace(0.02, 0.98, 97)
    return float(ts[int(np.argmax([f1_at(y, p, t) for t in ts]))])


# ---- 1) does the split change the conclusion? -----------------------------------------------------
pool = take((df.year >= 2020) & (df.rating != 6), 300_000).reset_index(drop=True)
Xp, yp = plib.featurize(pool.norm), pool.y.to_numpy()
rng = np.random.default_rng(plib.SEED)
splits = {
    "random rows": rng.random(len(pool)) < 0.2,
    "by customer": (pd.util.hash_pandas_object(pool.customer, index=False).to_numpy() % 5) == 0,
    "by time (2024+)": (pool.year >= 2024).to_numpy(),
}
print("\n[1] same model (C=4), same data, three ways of holding out rows")
for name, msk in splits.items():
    m = LogisticRegression(C=4, max_iter=300).fit(Xp[~msk], yp[~msk])
    p = m.predict_proba(Xp[msk])[:, 1]
    P, R, F = plib.prf(yp[msk], p >= 0.5)
    print(f"  {name:16s} test rows {int(msk.sum()):6d} | negative share {yp[msk].mean():.3f} | "
          f"precision {P:.3f} recall {R:.3f} F1 {F:.3f}")

# ---- 2) baselines: majority, a keyword rule, Naive Bayes on words, logistic regression ---------------
KEYWORDS = ["افتضاح", "مزخرف", "بی کیفیت", "بد بود", "سرد", "دیر", "نرسید", "سفت", "بیات", "شور", "خام",
            "کم بود", "نبود", "گرون", "پشیمون", "مونده"]
rule = lambda d: d.norm.map(lambda s: int(any(k in s for k in KEYWORDS))).to_numpy()
cv = CountVectorizer(token_pattern=r"\S+", min_df=2, binary=True)
Ctr, Cva, Cte = cv.fit_transform(tr.norm), cv.transform(va.norm), cv.transform(te.norm)
nb = MultinomialNB(alpha=1.0).fit(Ctr, tr.y)
lr = LogisticRegression(C=4, max_iter=300).fit(Xtr, tr.y)

cv_mask, ct_mask = clear(va), clear(te)
rows = []
prob = {"Naive Bayes (word counts)": (nb.predict_proba(Cva)[:, 1], nb.predict_proba(Cte)[:, 1]),
        "LogisticRegression (hashed n-grams)": (lr.predict_proba(Xva)[:, 1], lr.predict_proba(Xte)[:, 1])}
rows.append(("majority class", 0.0, 0.0, 0.0))
yv, yt = va.y.to_numpy()[cv_mask], te.y.to_numpy()[ct_mask]
rv, rt = rule(va)[cv_mask], rule(te)[ct_mask]
rows.append(("keyword rule (16 words)", *plib.prf(yt, rt)))
for name, (pv, pt) in prob.items():
    t = best_threshold(yv, pv[cv_mask])        # threshold picked on validation only
    rows.append((f"{name}, t={t:.2f}", *plib.prf(yt, pt[ct_mask] >= t)))
print("\n[2] test rows with clear labels (threshold chosen on validation)")
print(f"  {'model':52s} precision recall  F1")
for name, P, R, F in rows:
    print(f"  {name:52s} {P:9.3f} {R:6.3f} {F:5.3f}")
t_lr = best_threshold(yv, prob['LogisticRegression (hashed n-grams)'][0][cv_mask])
p6 = prob['LogisticRegression (hashed n-grams)'][1][~ct_mask]
print(f"  6-star test rows ({int((~ct_mask).sum())}): the model calls {np.mean(p6 >= t_lr):.1%} of them negative (label says 0%)")

# ---- 3) a threshold promise made on one period, kept (or not) in the next ----------------------------
pv = prob["LogisticRegression (hashed n-grams)"][0][cv_mask]
ts = np.linspace(0.05, 0.95, 91)
t85 = next(t for t in ts if plib.prf(yv, pv >= t)[0] >= 0.85)
print(f"\n[3] smallest threshold with precision >= 0.85 on the 2023 validation rows: {t85:.2f}")
tt = te[ct_mask]
ptc = prob["LogisticRegression (hashed n-grams)"][1][ct_mask]
for yr in sorted(tt.year.unique()):
    m = (tt.year == yr).to_numpy()
    P, R, _ = plib.prf(tt.y.to_numpy()[m], ptc[m] >= t85)
    print(f"  {yr}: negative share {tt.y.to_numpy()[m].mean():.3f} | precision {P:.3f} recall {R:.3f} (n={int(m.sum())})")

"""Project chapter 5: error analysis (what kind of comment fails?) and drift (does time hurt the model?).

Run: uv run python code/project/p05_error_analysis_drift.py     (needs p03_split_baselines.py first)
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

sys.path.insert(0, str(Path(__file__).resolve().parent))
import plib  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
sp = pd.read_parquet(plib.OUT / "split_sample.parquet")
tr, va, te = (sp[sp.split == k] for k in ("train", "val", "test"))
te6 = te[te.rating == 6].copy()             # the ambiguous 6-star comments: read in part [2b], never used for the main numbers
va, te = va[va.rating != 6].copy(), te[te.rating != 6].copy()
T = 0.43                                    # the F1-best threshold found on validation in p03

m1 = LogisticRegression(C=4, max_iter=300).fit(plib.featurize(tr.norm), tr.y)
te["p"] = m1.predict_proba(plib.featurize(te.norm))[:, 1]
te["pred"] = (te.p >= T).astype(int)
P, R, F = plib.prf(te.y, te.pred)
print(f"model v1 on test: precision {P:.3f} recall {R:.3f} F1 {F:.3f} (n={len(te)})")

# ---- 1) which kinds of comment fail? --------------------------------------------------------------------------
GROUPS = {"has a negator (نبود / نمی / نه / بدون)": r"\bنبود|\bنمی|\bنه\b|بدون",
          "talks about delivery (پیک / ارسال / دیر / تاخیر)": r"\bپیک|\bارسال|\bدیر\b|\bتاخیر|\bتحویل",
          "has a contrast word (ولی / اما / فقط)": r"\bولی\b|\bاما\b|\bفقط\b",
          "has Latin letters": r"[a-z]"}
fn_rate = lambda d: float((d[d.y == 1].pred == 0).mean())
fp_rate = lambda d: float((d[d.y == 0].pred == 1).mean())
print(f"\n[1] error rates by kind of comment (all rows: missed complaints {fn_rate(te):.3f}, false alarms {fp_rate(te):.3f})")
for name, pat in GROUPS.items():
    s = te[te.norm.str.contains(pat)]
    print(f"  {name:52s} share {len(s) / len(te):.3f} | missed {fn_rate(s):.3f} | false alarms {fp_rate(s):.3f} | F1 {plib.prf(s.y, s.pred)[2]:.3f}")
te["len_bin"] = pd.cut(te.norm.str.len(), [0, 10, 30, 80, 200, 500])
print("  F1 by length (characters):", {str(k): round(plib.prf(g.y, g.pred)[2], 3) for k, g in te.groupby("len_bin", observed=True)})

fp, fn = te[(te.y == 0) & (te.pred == 1)], te[(te.y == 1) & (te.pred == 0)]
print(f"\n[2] false alarms: {len(fp)}; by star rating {fp.rating.value_counts().sort_index().to_dict()}")
print("    a sample of 10 false alarms (normalized text, stars, score):")
for r in fp.sample(10, random_state=plib.SEED).itertuples():
    print(f"    {int(r.rating):2d} stars  p={r.p:.2f}  {r.norm[:95]}")
print(f"    missed complaints: {len(fn)}; sample of 6:")
for r in fn.sample(6, random_state=plib.SEED).itertuples():
    print(f"    {int(r.rating):2d} stars  p={r.p:.2f}  {r.norm[:95]}")

# ---- 2b) the ambiguous 6-star comments that challenge 2 set aside: what does the model think of them? --------
te6["p"] = m1.predict_proba(plib.featurize(te6.norm))[:, 1]
te6["pred"] = (te6.p >= T).astype(int)
neg_words = GROUPS["has a negator (نبود / نمی / نه / بدون)"]
print(f"\n[2b] {len(te6)} test comments with 6 stars (official label 0, never used above)")
print(f"    flagged as negative: {te6.pred.mean():.3f} at T={T} and {(te6.p >= 0.5).mean():.3f} at 0.50 "
      f"| for comparison 8-star rows {te[te.rating == 8].pred.mean():.3f}, 4-star rows {te[te.rating == 4].pred.mean():.3f}")
print(f"    share with a negator word: {te6.norm.str.contains(neg_words).mean():.3f} "
      f"(8-star rows {te[te.rating == 8].norm.str.contains(neg_words).mean():.3f}, 4-star rows {te[te.rating == 4].norm.str.contains(neg_words).mean():.3f})")
for title, part in (("flagged (p >= T)", te6[te6.pred == 1]), ("not flagged", te6[te6.pred == 0])):
    print(f"    sample of 5 {title}:")
    for r in part.sample(5, random_state=plib.SEED).itertuples():
        print(f"      p={r.p:.2f}  {r.norm[:95]}")

# ---- 2) a fix for contrast sentences: extra features for the words after the contrast word ----------
contrast = te.norm.str.contains(GROUPS["has a contrast word (ولی / اما / فقط)"])
m2 = LogisticRegression(C=4, max_iter=300).fit(plib.featurize(tr.norm, version=2), tr.y)
te["p2"] = m2.predict_proba(plib.featurize(te.norm, version=2))[:, 1]
te["pred2"] = (te.p2 >= T).astype(int)
print("\n[3] features v2 = v1 + 'words after the last contrast word' (same model, same threshold)")
for name, mask in (("all test rows", np.ones(len(te), bool)), ("contrast-word rows", contrast.to_numpy())):
    s = te[mask]
    a, b = plib.prf(s.y, s.pred), plib.prf(s.y, s.pred2)
    print(f"  {name:20s} v1: P {a[0]:.3f} R {a[1]:.3f} F1 {a[2]:.3f} | v2: P {b[0]:.3f} R {b[1]:.3f} F1 {b[2]:.3f}")

# ---- 3) drift: does the deployed model (trained on 2020-2022) get worse later? ----------------------------
pool = sp[(sp.split != "train") & (sp.rating != 6)].copy()
pool["p"] = m1.predict_proba(plib.featurize(pool.norm))[:, 1]
pool["half"] = pool.ts.dt.year.astype(str) + "H" + ((pool.ts.dt.month > 6) + 1).astype(str)
ref = pool[pool.split == "val"].p.to_numpy()
train_vocab = {w for s in tr.norm for w in s.split()}
print("\n[4] monitoring table per half year (reference = 2023 validation scores)")
print(f"  {'period':7s} {'n':>6s} {'neg share':>9s} {'mean score':>10s} {'PSI':>6s} {'OOV words':>9s} {'F1 @0.43':>8s}")
for h, g in pool.groupby("half"):
    toks = [w for s in g.norm for w in s.split()]
    oov = float(np.mean([w not in train_vocab for w in toks]))
    print(f"  {h:7s} {len(g):6d} {g.y.mean():9.3f} {g.p.mean():10.3f} {plib.psi(ref, g.p.to_numpy()):6.3f} {oov:9.3f} "
          f"{plib.prf(g.y, (g.p >= T).astype(int))[2]:8.3f}")

"""Project chapter 7 (part 2): monitor the live model week by week, catch a (simulated) vocabulary shift, decide on retraining.

Real comments are replayed in time order. From week 30 of the stream we SIMULATE a shift: customers start
writing four very common words in Latin letters ("aali" instead of "عالی"). The drift is artificial, but the
monitoring code and the numbers it produces are real.
Run: uv run python code/project/p08_monitoring.py      (needs p06_package.py first)
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

sys.path.insert(0, str(Path(__file__).resolve().parent))
import plib  # noqa: E402
from served import ServedModel  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
sp = pd.read_parquet(plib.OUT / "split_sample.parquet")
tr, va, te = (sp[sp.split == k] for k in ("train", "val", "test"))
va, te = va[va.rating != 6], te[te.rating != 6].sort_values("ts").reset_index(drop=True)
champion = ServedModel()                       # the model the service really runs (pruned int8 weights from model.json)
tau = champion.threshold

SHIFT = {"عالی": "aali", "خوب": "khob", "ممنون": "mamnoon", "خوشمزه": "khoshmaze"}
shift = lambda s: " ".join(SHIFT.get(w, w) for w in s.split(" "))      # whole words only, never inside a longer word
te["week"] = ((te.ts - te.ts.min()).dt.days // 7).astype(int)
te["norm_live"] = [shift(s) if w >= 30 else s for s, w in zip(te.norm, te.week)]   # what the service would see

# ---- reference statistics, frozen at deployment time (computed on the validation year) ---------------------------------
ref_p = champion.predict_proba(plib.featurize(va.norm))[:, 1]
vocab = {w for s in tr.norm for w in s.split()}
ref_oov = float(np.mean([w not in vocab for s in va.norm for w in s.split()]))     # also from validation: no test data in the reference
print(f"reference: {len(va)} validation comments, vocabulary of {len(vocab)} words, OOV rate {ref_oov:.3f}, threshold {tau:.2f}")

te["p"] = champion.predict_proba(plib.featurize(te.norm_live))[:, 1]
rows = []
for w, g in te.groupby("week"):
    if len(g) < 200:      # the last weeks of the sample are too small to judge
        continue
    toks = [t for s in g.norm_live for t in s.split()]
    flag = (g.p >= tau).astype(int)
    rows.append({"week": w, "n": len(g), "flagged": flag.mean(), "psi": plib.psi(ref_p, g.p.to_numpy()),
                 "oov": float(np.mean([t not in vocab for t in toks])), "recall": plib.prf(g.y, flag)[1],
                 "f1": plib.prf(g.y, flag)[2]})
mon = pd.DataFrame(rows)
print("\n[1] weekly monitor (inputs are available at once; recall/F1 need labels that arrive later)")
print(mon.iloc[[0, 10, 20, 28, 29, 30, 31, 32, 35, 40]].round(3).to_string(index=False))

# ---- alert rule: PSI above 0.1 or OOV rate above twice the reference level, in two weeks in a row -----------------
bad = (mon.psi > 0.1) | (mon.oov > 2 * ref_oov)
alert = bad & bad.shift(1, fill_value=False)
print(f"\n[2] reference OOV rate {ref_oov:.3f} (validation); first alert at week {int(mon[alert].week.min())} (the shift starts at week 30)")
single = bad                                                                 # variant: alert after ONE bad week
print(f"    variant 'one bad week is enough': first alert at week {int(mon[single].week.min())}, "
      f"false alerts before week 30: {int(single[mon.week < 30].sum())}")
before, after = mon[mon.week < 30], mon[mon.week >= 30]
print(f"    false alerts before week 30: {int(alert[mon.week < 30].sum())} | weeks flagged after: {int(alert[mon.week >= 30].sum())} of {len(after)}")
print(f"    mean recall before {before.recall.mean():.3f} -> after {after.recall.mean():.3f}; mean F1 {before.f1.mean():.3f} -> {after.f1.mean():.3f}")

# ---- the retraining decision: train again on data that includes the new spelling ----------------------------------
rng = np.random.default_rng(plib.SEED)
aug = tr.copy()
pick = rng.random(len(aug)) < 0.3                                       # 30% of the old comments, rewritten the new way
aug.loc[pick, "norm"] = [shift(s) for s in aug.norm[pick]]
fix = LogisticRegression(C=4, max_iter=300).fit(plib.featurize(pd.concat([tr, aug[pick]]).norm), pd.concat([tr, aug[pick]]).y)
late = te[te.week >= 30]
for name, m in (("champion (not retrained)", champion), ("retrained with the new spelling", fix)):
    f = (m.predict_proba(plib.featurize(late.norm_live))[:, 1] >= tau).astype(int)
    P, R, F = plib.prf(late.y, f)
    print(f"[3] {name:34s} on the shifted weeks: precision {P:.3f} recall {R:.3f} F1 {F:.3f}")
early = te[te.week < 30]
for name, m in (("champion", champion), ("retrained", fix)):
    f = (m.predict_proba(plib.featurize(early.norm))[:, 1] >= tau).astype(int)
    print(f"    {name:10s} on the UNshifted weeks (retraining must not hurt them): F1 {plib.prf(early.y, f)[2]:.3f}")

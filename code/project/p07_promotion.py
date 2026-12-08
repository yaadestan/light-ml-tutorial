"""Project chapter 7 (part 1): champion vs challenger. Shadow comparison, paired bootstrap, promotion rule, rollback.

Run: uv run python code/project/p07_promotion.py     (needs p06_package.py first)
"""
import json
import os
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
tr_new = pd.concat([tr, va[va.rating != 6]])          # challenger = same recipe + one more year of data
te = te[te.rating != 6].reset_index(drop=True)
champion = ServedModel()                              # the champion is what the service really runs: pruned int8 weights from model.json
tau = champion.threshold
Xte = plib.featurize(te.norm)
challenger = LogisticRegression(C=4, max_iter=300).fit(plib.featurize(tr_new.norm), tr_new.y)
print(f"champion: trained on {len(tr)} rows (2020-2022) | challenger: {len(tr_new)} rows (2020-2023) | same threshold {tau:.2f}")
print("(the champion is scored from model.json = what the service runs; the challenger is still full precision)")

y = te.y.to_numpy()
fc = (champion.predict_proba(Xte)[:, 1] >= tau).astype(int)
fh = (challenger.predict_proba(Xte)[:, 1] >= tau).astype(int)
C_FP, C_FN = 1.0, 8.0
loss = lambda flag: C_FP * ((flag == 1) & (y == 0)) + C_FN * ((flag == 0) & (y == 1))    # cost of each row

# ---- 1) shadow view: both models score the same stream, only the champion's decision is used ------------------
dis = fc != fh
print(f"\n[1] shadow: {len(te)} comments, the two models disagree on {dis.sum()} ({dis.mean():.2%})")
print(f"    on the disagreements the champion is right {np.mean(fc[dis] == y[dis]):.3f} of the time, the challenger {np.mean(fh[dis] == y[dis]):.3f}")

# ---- 2) paired bootstrap: resample the SAME rows for both models ---------------------------------------------------------
rng = np.random.default_rng(plib.SEED)
d_cost = (loss(fh) - loss(fc))
rec = lambda flag, idx: ((flag[idx] == 1) & (y[idx] == 1)).sum() / max(1, (y[idx] == 1).sum())
diffs_cost, diffs_rec = [], []
for _ in range(1000):
    idx = rng.integers(0, len(y), len(y))
    diffs_cost.append(d_cost[idx].mean() * 1000)
    diffs_rec.append(rec(fh, idx) - rec(fc, idx))
lo, hi = np.percentile(diffs_cost, [2.5, 97.5])
rlo, rhi = np.percentile(diffs_rec, [2.5, 97.5])
print(f"\n[2] cost per 1000 comments: champion {loss(fc).mean() * 1000:.1f}, challenger {loss(fh).mean() * 1000:.1f}")
print(f"    paired bootstrap of (challenger - champion): cost {d_cost.mean() * 1000:+.2f}, 95% interval [{lo:+.2f}, {hi:+.2f}]")
print(f"    recall difference {np.mean(diffs_rec):+.4f}, 95% interval [{rlo:+.4f}, {rhi:+.4f}]")
print(f"    champion F1 {plib.prf(y, fc)[2]:.3f} | challenger F1 {plib.prf(y, fh)[2]:.3f}")

# ---- 3) the promotion rule is written BEFORE looking at the result ---------------------------------------------------------
promote = hi < 0 and rlo > -0.01
print(f"\n[3] rule: promote only if the whole cost interval is below 0 and recall does not drop by more than 0.01")
print(f"    decision: {'PROMOTE the challenger' if promote else 'KEEP the champion (no clear gain)'}")


# ---- 4) a registry with compare-and-set and rollback ----------------------------------------------------------------------
class Registry:
    """Which model version is live. `promote` only succeeds if the caller saw the current state (no lost updates)."""

    def __init__(self, path: Path):
        self.path = path
        if not path.exists():
            self._write({"revision": 0, "current": None, "history": []})

    def read(self) -> dict:
        return json.loads(self.path.read_text(encoding="utf-8"))

    def _write(self, state: dict) -> None:
        tmp = self.path.with_suffix(".part")
        tmp.write_text(json.dumps(state), encoding="utf-8")
        os.replace(tmp, self.path)                               # atomic: readers never see half a file

    def promote(self, version: str, expected_revision: int) -> None:
        s = self.read()
        if s["revision"] != expected_revision:
            raise RuntimeError(f"conflict: registry is at revision {s['revision']}, you saw {expected_revision}")
        self._write({"revision": s["revision"] + 1, "current": version,
                     "history": s["history"] + ([s["current"]] if s["current"] else [])})

    def rollback(self, expected_revision: int) -> None:
        s = self.read()
        if s["revision"] != expected_revision or not s["history"]:
            raise RuntimeError("conflict or nothing to roll back to")
        self._write({"revision": s["revision"] + 1, "current": s["history"][-1], "history": s["history"][:-1]})


(plib.OUT / "registry.json").unlink(missing_ok=True)   # start the demo from an empty registry
reg = Registry(plib.OUT / "registry.json")
reg.promote("1.0.0", 0)
seen = reg.read()["revision"]                         # two operators both look at revision 1 ...
reg.promote("1.1.0", seen)                              # ... the first one wins
try:
    reg.promote("1.1.1", seen)                          # ... the second one is told to look again
except RuntimeError as e:
    print(f"\n[4] second promote refused: {e}")
print("    state after promote:", reg.read())
reg.rollback(reg.read()["revision"])
print("    state after rollback:", reg.read())

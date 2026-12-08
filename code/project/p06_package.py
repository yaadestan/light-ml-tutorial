"""Project chapter 6: make the model small and export it for the TypeScript service.

Steps: train the champion, prune near-zero weights, quantize to int8, write model.json + golden.json,
and prove that a pure-Python scorer working from the JSON gives the same probabilities as scikit-learn.
Run: uv run python code/project/p06_package.py      (needs p03_split_baselines.py first)
"""
import gzip
import json
import sys
import time
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.utils import murmurhash3_32

sys.path.insert(0, str(Path(__file__).resolve().parent))
import plib  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
sp = pd.read_parquet(plib.OUT / "split_sample.parquet")
tr, va, te = (sp[sp.split == k] for k in ("train", "val", "test"))
va, te = va[va.rating != 6], te[te.rating != 6]
Xtr, Xva, Xte = (plib.featurize(d.norm) for d in (tr, va, te))
yv, yt = va.y.to_numpy(), te.y.to_numpy()
C_FP, C_FN = 1.0, 8.0                                  # the invented costs of challenge 4
cost = lambda y, flag: float(C_FP * ((flag == 1) & (y == 0)).sum() + C_FN * ((flag == 0) & (y == 1)).sum()) / len(y) * 1000

model = LogisticRegression(C=4, max_iter=300).fit(Xtr, tr.y)
grid = np.linspace(0.02, 0.98, 97)
pv = model.predict_proba(Xva)[:, 1]
tau = float(grid[int(np.argmin([cost(yv, (pv >= t).astype(int)) for t in grid]))])   # cost-optimal on validation
print(f"champion trained on {len(tr)} rows; decision threshold (lowest validation cost): {tau:.2f}")

w, b = model.coef_[0], float(model.intercept_[0])
nz = int((w != 0).sum())
joblib.dump(model, plib.OUT / "model_sklearn.joblib")
print(f"weights: {len(w)} slots, {nz} non-zero | scikit-learn pickle {(plib.OUT / 'model_sklearn.joblib').stat().st_size / 1e6:.2f} MB")


def decisions(Xm, W, bias):
    p = 1 / (1 + np.exp(-(Xm @ W + bias)))
    return p, (p >= tau).astype(int)


p_full, d_full = decisions(Xte, w, b)
print(f"full model on test: cost/1000 {cost(yt, d_full):.1f}, F1 {plib.prf(yt, d_full)[2]:.3f}")

# ---- prune: drop weights with a tiny absolute value; keep the biggest pruning that costs <= 0.5% on VALIDATION ----
base_val = cost(yv, decisions(Xva, w, b)[1])
chosen = 0.0
print("\nprune threshold | kept weights | validation cost/1000 (full model: %.1f)" % base_val)
for min_abs in (0.0, 0.02, 0.05, 0.1, 0.2, 0.3, 0.5):
    keep = np.abs(w) > min_abs
    c = cost(yv, decisions(Xva, np.where(keep, w, 0.0), b)[1])
    print(f"  |w| > {min_abs:<4}   {int(keep.sum()):9d}      {c:.1f}")
    if c <= base_val * 1.005:
        chosen = min_abs
keep = np.abs(w) > chosen
index = np.flatnonzero(keep)
scale = float(np.abs(w[index]).max() / 127)
q = np.round(w[index] / scale).astype(int)                 # int8 range [-127, 127]
w_q = np.zeros_like(w)
w_q[index] = q * scale
p_q, d_q = decisions(Xte, w_q, b)
print(f"\nchosen prune threshold {chosen}: {len(index)} weights kept; int8 scale {scale:.5f}")
print(f"after prune + int8 on test: cost/1000 {cost(yt, d_q):.1f} (full {cost(yt, d_full):.1f}), "
      f"decisions that changed {np.mean(d_q != d_full):.4f}, max |p - p_full| {np.abs(p_q - p_full).max():.4f}")

# ---- write the artifact ---------------------------------------------------------------------------------------------
artifact = {"name": "review-triage", "version": "1.0.0", "features": "v1", "nFeatures": plib.N_FEATURES,
            "intercept": b, "scale": scale, "index": index.tolist(), "q": q.tolist(), "threshold": tau,
            "trainedOn": f"{tr.ts.min():%Y-%m-%d}..{tr.ts.max():%Y-%m-%d}", "trainRows": int(len(tr))}
path = plib.OUT / "model.json"
path.write_text(json.dumps(artifact, separators=(",", ":")), encoding="utf-8")
print(f"model.json: {path.stat().st_size / 1e3:.0f} KB")
print(f"model.json gzip: {len(gzip.compress(path.read_bytes())) / 1e3:.0f} KB")

# ---- a Python scorer that reads ONLY the JSON (the reference for the TypeScript twin) --------------------
art = json.loads(path.read_text(encoding="utf-8"))
dense = np.zeros(art["nFeatures"])
dense[art["index"]] = np.array(art["q"]) * art["scale"]
hasher = plib.make_hasher()


def score(texts):
    z = hasher.transform([plib.prepare(t) for t in texts]) @ dense + art["intercept"]
    return 1 / (1 + np.exp(-z))


# ---- golden samples: tricky inputs + real test comments, with the probabilities Python computes ----------------
tricky = ["غذا عالی بود، ممنون!", "غذا سرد بود و دیر رسید", "كيفيت بد بود ۱۲۳", "می\u200cخواستم بگم  افتضاح بود", "", "   ", "!!!",
          "عالییییییی", "good food, bad delivery", "سرد😡😡", "İstanbul kebab", "ab" * 400, "خیلی بد " * 80, "٠١٢٣ ۴۵۶۷ 89", "ي" * 5]
golden_texts = tricky + te.text.sample(300, random_state=plib.SEED).tolist()
golden = [{"text": t, "p": float(p)} for t, p in zip(golden_texts, score(golden_texts))]
# Hash vectors computed by scikit-learn: the TypeScript MurmurHash3 must reproduce them exactly.
hash_inputs = ["", "a", "hello", "c: ک", "w:عالی", "w:خیلی بد", "c:ال", "تست ۱۲۳", "x" * 37]
hashes = [{"s": s_, "h": int(murmurhash3_32(s_, seed=0, positive=False))} for s_ in hash_inputs]
(plib.OUT / "golden.json").write_text(json.dumps({"samples": golden, "hashes": hashes}, ensure_ascii=False), encoding="utf-8")
print(f"golden.json: {len(golden)} samples, {len(hashes)} hash vectors")
p_ref = score(te.text.tolist())
print(f"JSON-only Python scorer vs in-memory pruned+int8 model on {len(te)} test rows: max |diff| = {np.abs(p_ref - p_q).max():.2e}")

# ---- speed and memory (order of magnitude only; the numbers vary between machines) ---------------------------
sample = te.text.sample(500, random_state=plib.SEED).tolist()
t0 = time.perf_counter()
for t in sample:
    model.predict_proba(hasher.transform([plib.prepare(t)]))
t_sk = (time.perf_counter() - t0) / len(sample) * 1000
t0 = time.perf_counter()
for t in sample:
    score([t])
t_js = (time.perf_counter() - t0) / len(sample) * 1000
print(f"single-comment latency in Python: scikit-learn {t_sk:.2f} ms | JSON scorer {t_js:.2f} ms (the TypeScript twin is timed in bench.ts)")

"""Chapter 10 / part 2: why did the router say that? Top contributing features for ONE review.

Reads the exported artifact (outputs/ch10/router_model.json), so it explains exactly what the Node
service computes. For a linear model the score of class c is  z_c = beta * (b_c + sum_f x_f * w_fc),
where x is the L2-normalised hashed vector. So the contribution of one feature is  beta * x_f * w_fc.
Run (after ch10_pipeline.py): uv run python code/ch10_explain.py
"""
import json
import sys
from collections import defaultdict

import numpy as np
from sklearn.utils import murmurhash3_32

import common
from ch10_text import analyzer, normalize

sys.stdout.reconfigure(encoding="utf-8")
art = json.loads((common.out_dir() / "ch10" / "router_model.json").read_text(encoding="utf-8"))
rows = dict(zip(art["index"], art["weights"]))  # pruned: only these columns have non-zero weights
N, BETA, LABELS, TAU = art["nFeatures"], art["beta"], art["labels"], art["tau"]


def explain(text: str, top: int = 5) -> None:
    norm = normalize(text)
    # Re-hash this review's n-grams: a column index cannot be turned back into text, but we can
    # remember which of THIS review's features landed in which column (collisions share a column).
    value, names = defaultdict(float), defaultdict(list)
    for f in analyzer(norm):
        h = int(murmurhash3_32(f, seed=0, positive=False))
        col = abs(h) % N
        value[col] += 1.0 if h >= 0 else -1.0
        names[col].append(f)
    l2 = np.sqrt(sum(v * v for v in value.values())) or 1.0
    z = np.array(art["intercept"], dtype=float)
    for col, v in value.items():
        if col in rows:
            z += (v / l2) * np.array(rows[col])
    z *= BETA
    p = np.exp(z - z.max())
    p /= p.sum()
    k = int(p.argmax())
    print(f"\nreview: {text!r}\nnormalised: {norm!r}")
    print("probabilities:", {LABELS[i]: round(float(p[i]), 3) for i in range(len(LABELS))},
          "->", LABELS[k] if p[k] >= TAU else "human_review", f"(tau={TAU})")
    contrib = [(BETA * (v / l2) * rows[c][k], c) for c, v in value.items() if c in rows]
    contrib.sort(key=lambda t: -abs(t[0]))
    print(f"top {top} features for '{LABELS[k]}' (contribution = beta * value * weight):")
    for s, c in contrib[:top]:
        print(f"  {s:+.3f}  {' | '.join(repr(n) for n in names[c])}")
    print(f"  intercept contribution: {BETA * art['intercept'][k]:+.3f}")


for review in ["افتضاح بود؛ اصلاً نخرید", "ارسال شد"]:
    explain(review)

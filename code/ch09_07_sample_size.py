"""Chapter 09 / part 7: how wide is the paired-bootstrap interval, and how does it shrink with n?

Reuses the champion/challenger test scores of ch09_02. We re-run the same paired bootstrap on
random subsamples of the frozen test set (size m), and measure the 95% interval width.
Width should shrink like 1/sqrt(m): quadrupling the data halves the width.
"""
import json

import joblib
import numpy as np
import pandas as pd

import ch09_lib as lib
import common

folder = common.out_dir() / "ch09" / "dataset_v1"
models = common.out_dir() / "ch09" / "models"
test = lib.load_split(folder, "test")
thr = json.loads((models / "thresholds.json").read_text())
y = test.label.to_numpy()
# caught[name][i] = 1 if the model flags message i as spam (recall only needs the spam rows)
caught = {n: (joblib.load(models / f"{n}.joblib").predict_proba(test.text)[:, 1] >= thr[n]).astype(int)
          for n in ("champion", "challenger")}
d_all = (caught["challenger"] - caught["champion"])  # per-message difference (paired)


def ci_width(diff_spam, rng, reps=2000):
    """Paired bootstrap of the mean recall difference over the spam rows only."""
    n = len(diff_spam)
    means = diff_spam[rng.integers(0, n, (reps, n))].mean(axis=1)
    lo, hi = np.percentile(means, [2.5, 97.5])
    return lo, hi, hi - lo


spam_idx = np.where(y == 1)[0]
print("test messages:", len(y), "| spam messages (n_pos):", len(spam_idx))
lo, hi, w = ci_width(d_all[spam_idx], np.random.default_rng(common.SEED))
print(f"full spam set      n_pos={len(spam_idx):3d}  CI=[{lo:+.3f}, {hi:+.3f}]  width={w:.3f}")

# Subsample the spam rows (without replacement) 200 times per size and average the width.
rng = np.random.default_rng(common.SEED)
base = None
for m in (32, 63, 126):
    widths = []
    for _ in range(200):
        sub = rng.choice(spam_idx, size=m, replace=False)
        widths.append(ci_width(d_all[sub], rng, reps=500)[2])
    w_m = float(np.mean(widths))
    base = base or w_m
    print(f"subsample n_pos={m:3d}  mean width={w_m:.3f}  ratio to n_pos=32: {w_m / base:.2f}"
          f"  (1/sqrt law: {np.sqrt(32 / m):.2f})")

# Back-of-envelope: width ~ c / sqrt(n_pos). Using the full-data width, n needed to halve / reach +-0.02.
n_pos = len(spam_idx)
print("n_pos to halve the width:", 4 * n_pos, "| test size at 12.6% spam:", round(4 * n_pos / 0.126))

# Shadow mode: only the disagreements carry information (ch09_03: 5 disagreements, champion right in 4).
# Exact two-sided sign test: if both models were equally good, each disagreement is a fair coin flip.
from scipy.stats import binomtest

print("sign test 4 of 5 :  p=%.3f" % binomtest(4, 5).pvalue)
for n_d in (10, 15, 20):
    k = round(0.8 * n_d)  # same 80/20 split as the 4-vs-1 we saw
    print(f"sign test {k} of {n_d}:  p={binomtest(k, n_d).pvalue:.3f}")
print("messages needed for 15 disagreements at a 0.5%% disagreement rate: %d" % (15 / 0.005))

# Label shift vs what PSI sees (same simulated campaign as ch09_04: 30% spam instead of ~13%).
val = lib.load_split(folder, "val")
champ = joblib.load(models / "champion.joblib")
spam_t, ham_t = test[test.label == 1], test[test.label == 0]
campaign = pd.concat([spam_t.sample(300, replace=True, random_state=1), ham_t.sample(700, replace=True, random_state=1)])
len_psi = lib.psi(val.text.str.len().to_numpy(), campaign.text.str.len().to_numpy())
score_psi = lib.psi(champ.predict_proba(val.text)[:, 1], champ.predict_proba(campaign.text)[:, 1])
print(f"campaign (label shift only): PSI on message length = {len_psi:.3f} | PSI on champion score = {score_psi:.3f}")

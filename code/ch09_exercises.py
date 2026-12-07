"""Chapter 09 exercise solutions (run after ch09_02_promotion.py)."""
import re
from collections import defaultdict

import joblib
import numpy as np
from river import drift

import ch09_lib as lib
import common

folder = common.out_dir() / "ch09" / "dataset_v1"
val, test = lib.load_split(folder, "val"), lib.load_split(folder, "test")
model = joblib.load(common.out_dir() / "ch09" / "models" / "champion.joblib")

# ---- Exercise 1: does the number of bins change the PSI? ----
spam, ham = test[test.label == 1], test[test.label == 0]
campaign = np.concatenate([spam.text.sample(300, replace=True, random_state=1),
                           ham.text.sample(700, replace=True, random_state=1)])
s_val, s_camp = model.predict_proba(val.text)[:, 1], model.predict_proba(campaign)[:, 1]
for bins in (5, 10, 20):
    print(f"E1 bins={bins:2d} PSI={lib.psi(s_val, s_camp, bins=bins):.3f}")

# ---- Exercise 2: how much of the TEXT survives a k-anonymity filter? ----
df = lib.load_sms()
rng = np.random.default_rng(common.SEED)
df["user"] = rng.integers(0, 300, len(df))
users_of, total = defaultdict(set), defaultdict(int)
for text, user in zip(df.text.str.lower(), df.user):
    for tok in re.findall(r"[a-z0-9]+", text):
        users_of[tok].add(user)
        total[tok] += 1
all_occ = sum(total.values())
for k in (5, 10, 50):
    kept = {t for t, u in users_of.items() if len(u) >= k}
    print(f"E2 k={k:2d}: tokens kept {len(kept):5d}, share of all token occurrences covered "
          f"{sum(total[t] for t in kept) / all_occ:.1%}")

# ---- Exercise 3: ADWIN sensitivity (delta) ----
stream = np.concatenate([np.random.default_rng(0).random(2000) < 0.13,
                         np.random.default_rng(1).random(1000) < 0.30]).astype(float)
for delta in (0.1, 0.002, 1e-5):
    a, hit = drift.ADWIN(delta=delta), None
    for i, x in enumerate(stream):
        a.update(x)
        if a.drift_detected:
            hit = i
            break
    print(f"E3 delta={delta:<6}: first detection at message {hit}")

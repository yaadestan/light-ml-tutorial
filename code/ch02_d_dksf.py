"""Chapter 02 / part D: Persian text (Digikala/SnappFood comments), normalization, leakage, abstaining."""
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, f1_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline

from ch02_common import SEED, hashed_features, load_dksf, normalize_fa

NAMES = ["negative", "positive", "neutral"]

# 1) What does normalization do? Arabic yeh/kaf, ZWNJ, Persian digits, tatweel.
demo = "كتاب\u200cهاي ۱۲۳ جـالب"
print("before:", repr(demo))
print("after :", repr(normalize_fa(demo)))

official_train, official_test = load_dksf()
print("\nofficial split:", len(official_train), "train /", len(official_test), "test")
print("label share train:", official_train.label.value_counts(normalize=True).sort_index().round(3).tolist())
print("label share test :", official_test.label.value_counts(normalize=True).sort_index().round(3).tolist())

# 2) Leakage check on the official split: how many test comments are also in train?
norm_train = set(official_train.text.map(normalize_fa))
dup_mask = official_test.text.map(normalize_fa).isin(norm_train)
print("official test rows that also appear in train:", int(dup_mask.sum()), "of", len(official_test))
print("  ...of the neutral test rows:", int(dup_mask[official_test.label == 2].sum()),
      "of", int((official_test.label == 2).sum()))

# 3) Build our own pool: merge, normalize, drop duplicates and texts with conflicting labels.
pool = pd.concat([official_train, official_test], ignore_index=True)
pool["norm"] = pool.text.map(normalize_fa)
n_before = len(pool)
conflicting = pool.groupby("norm").label.nunique().loc[lambda s: s > 1].index
pool = pool[~pool.norm.isin(conflicting)].drop_duplicates("norm").reset_index(drop=True)
print(f"\npool: {n_before} rows -> {len(pool)} after dedupe + removing {len(conflicting)} conflicting texts")

rest, test = train_test_split(pool, test_size=0.2, stratify=pool.label, random_state=SEED)
train, val = train_test_split(rest, test_size=0.25, stratify=rest.label, random_state=SEED)
print("train/val/test:", len(train), len(val), len(test))


def fit(col: str):
    model = make_pipeline(hashed_features(2**18), LogisticRegression(C=5, max_iter=300))
    return model.fit(train[col], train.label)


raw_model, norm_model = fit("text"), fit("norm")


def macro_f1(model, texts, y):
    return f1_score(y, model.predict(texts), average="macro")


print("\nmacro-F1 on test        raw-model  normalized-model")
print(f"clean test              {macro_f1(raw_model, test.text, test.label):9.3f}  "
      f"{macro_f1(norm_model, test.norm, test.label):16.3f}")

# Stress test: the same comments typed on an Arabic keyboard (Arabic yeh/kaf instead of Persian).
arabic_typed = test.text.str.replace("ی", "ي").str.replace("ک", "ك")
print(f"typed with Arabic yeh/kaf {macro_f1(raw_model, arabic_typed, test.label):9.3f}  "
      f"{macro_f1(norm_model, arabic_typed.map(normalize_fa), test.label):16.3f}")

proba = norm_model.predict_proba(test.norm)
pred = norm_model.classes_[proba.argmax(axis=1)]
print()
print(classification_report(test.label, pred, target_names=NAMES, digits=3))

# 4) Abstain: if the top probability is below a threshold, answer "unsure".
# Choose the threshold on VALIDATION: the lowest one giving >= 90% accuracy on answered comments.
pv = norm_model.predict_proba(val.norm)
top_v, ok_v = pv.max(axis=1), norm_model.classes_[pv.argmax(axis=1)] == val.label.to_numpy()
t_star = next((t for t in np.round(np.arange(0.4, 1.0, 0.01), 2) if (top_v >= t).any() and ok_v[top_v >= t].mean() >= 0.90), None)
if t_star is None:  # no threshold reaches the target: stop with a clear message
    raise SystemExit("no threshold gives >= 90% accuracy on validation; lower the target or improve the model")
print(f"threshold chosen on validation: {t_star:.2f}")

top = proba.max(axis=1)
print("threshold  coverage  accuracy-on-answered   (test)")
for t in (0.0, 0.5, 0.7, round(float(t_star), 2), 0.9):
    keep = top >= t
    acc = (pred[keep] == test.label.to_numpy()[keep]).mean()
    print(f"{t:9.2f}  {keep.mean():8.3f}  {acc:.3f}")

# 5) Probe the model with short phrases (hash buckets cannot be reversed to words).
for phrase in ["عالی بود", "افتضاح بود", "بد نبود ولی معمولی", "تحویل دیر شد"]:
    p = norm_model.predict_proba([normalize_fa(phrase)])[0]
    print(f"{phrase!r:28} ->", {n: round(float(x), 2) for n, x in zip(NAMES, p)})

"""Chapter 02 / part B: Persian news titles (PnSummary), hashed n-grams, ablation study on the dev split."""
import time

import numpy as np
import pandas as pd
from sklearn.linear_model import SGDClassifier
from sklearn.metrics import accuracy_score, f1_score
from sklearn.pipeline import make_pipeline

from ch02_common import SEED, ZWNJ, hashed_features, load_news, normalize_fa, to_arabic_keyboard

news = load_news()
train, dev, test = news["train"], news["dev"], news["test"]
print("rows train/dev/test:", len(train), len(dev), len(test))
print("share of each class in train:")
print(train.y.value_counts(normalize=True).round(3).to_string())

# 1) Baseline: always answer with the most common class.
majority = train.y.value_counts().idxmax()
print(f"\nmajority baseline ('{majority}') accuracy on dev: {(dev.y == majority).mean():.3f}")

# 2) Leakage check: the same title (after normalization) must not live in two splits.
for df in (train, dev, test):
    df["norm"] = df.title.map(normalize_fa)
print("duplicate titles inside train:", int(train.norm.duplicated().sum()))
# the same title with two different labels is label noise; drop_duplicates below keeps the first label
print("train titles with conflicting labels:", int((train.groupby("norm").y.nunique() > 1).sum()))
train = train.drop_duplicates("norm")
in_train = set(train.norm)
print("dev titles also in train:", int(dev.norm.isin(in_train).sum()),
      "| test titles also in train:", int(test.norm.isin(in_train).sum()))
dev = dev[~dev.norm.isin(in_train)].drop_duplicates("norm").reset_index(drop=True)
# dev and test must not share titles either (dev picks alpha, test gives the final number)
print("duplicates inside dev/test:", int(dev.norm.duplicated().sum()), int(test.norm.duplicated().sum()),
      "| titles in both dev and test:", int(test.norm.isin(set(dev.norm)).sum()))
test = test[~test.norm.isin(in_train | set(dev.norm))].drop_duplicates("norm").reset_index(drop=True)
print("after cleaning, train/dev/test:", len(train), len(dev), len(test))


def make_model(alpha: float, **features):
    clf = SGDClassifier(loss="log_loss", alpha=alpha, max_iter=20, tol=None, random_state=SEED)
    return make_pipeline(hashed_features(2**18, **features), clf)


def score(model, texts, y):
    pred = model.predict(texts)
    return accuracy_score(y, pred), f1_score(y, pred, average="macro")


# 3) Regularization strength alpha, chosen on dev (smaller alpha = freer model).
print("\nalpha     accuracy  macro-F1  (dev, char+word, normalized)")
best_alpha, best_f1 = None, -1.0
for alpha in (1e-5, 1e-6, 1e-7):
    acc, f1 = score(make_model(alpha).fit(train.norm, train.y), dev.norm, dev.y)
    print(f"{alpha:<9g} {acc:8.3f}  {f1:8.3f}")
    if f1 > best_f1:
        best_alpha, best_f1 = alpha, f1
print("chosen alpha:", best_alpha)

# 4) Ablation: which kind of n-gram carries the signal? And does normalization matter?
print("\nfeatures   text        accuracy  macro-F1  fit seconds")
models = {}
for name, kw in [("word only", dict(char=False)), ("char only", dict(word=False)), ("char+word", {})]:
    for text_col in ("title", "norm"):
        t0 = time.perf_counter()
        m = make_model(best_alpha, **kw).fit(train[text_col], train.y)
        acc, f1 = score(m, dev[text_col], dev.y)
        print(f"{name:10s} {text_col:10s} {acc:8.3f}  {f1:8.3f}  {time.perf_counter() - t0:8.1f}")
        models[(name, text_col)] = m

# 5) Stress test: the dev titles typed on an Arabic keyboard (Arabic yeh/kaf instead of Persian).
typed = dev.title.map(to_arabic_keyboard)
print("\nArabic-keyboard stress test (dev, char+word):")
acc, f1 = score(models[("char+word", "title")], typed, dev.y)
print(f"  model trained on raw text, raw input        : macro-F1={f1:.3f}")
acc, f1 = score(models[("char+word", "norm")], typed.map(normalize_fa), dev.y)
print(f"  model trained on normalized, normalized input: macro-F1={f1:.3f}")

# 6) Noise that real users produce: typos (one letter deleted in 30% of the words) and a missing
#    ZWNJ ("می‌خواهم" typed as "میخواهم"). Compare the three feature sets, all trained on clean text.
rng = np.random.default_rng(SEED)


def add_typos(text: str) -> str:
    words = text.split(" ")
    for i, w in enumerate(words):
        if len(w) >= 4 and rng.random() < 0.3:
            j = int(rng.integers(1, len(w) - 1))
            words[i] = w[:j] + w[j + 1:]
    return " ".join(words)


noisy = {"typos": dev.title.map(add_typos), "no ZWNJ": dev.title.str.replace(ZWNJ, "", regex=False)}
print("\nmacro-F1 on noisy dev titles (models trained on clean normalized text):")
print("features   clean   typos   no ZWNJ")
for name in ("word only", "char only", "char+word"):
    m = models[(name, "norm")]
    row = [score(m, dev.norm, dev.y)[1]] + [score(m, s.map(normalize_fa), dev.y)[1] for s in noisy.values()]
    print(f"{name:10s} " + "  ".join(f"{v:6.3f}" for v in row))

# 7) Which classes are hard? Per-class F1 on dev.
pred = models[("char+word", "norm")].predict(dev.norm)
per_class = pd.Series(f1_score(dev.y, pred, average=None, labels=sorted(dev.y.unique())),
                      index=sorted(dev.y.unique())).round(3)
print("\nper-class F1 on dev:")
print(per_class.sort_values().to_string())

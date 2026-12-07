"""Chapter 02: solutions to the exercises (each section is independent)."""
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import HashingVectorizer
from sklearn.linear_model import LogisticRegression, SGDClassifier
from sklearn.metrics import average_precision_score, f1_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline

from ch02_common import SEED, ZWNJ, hashed_features, load_dksf, load_news, load_sms, normalize_fa

# ---- Exercise 1 (Persian news): how many hash buckets do we really need?
# A 20 000-title random sample of the training split keeps the run short.
news = load_news()
train_news = news["train"].sample(20_000, random_state=SEED)
dev_news = news["dev"]
tr_norm, dev_norm = train_news.title.map(normalize_fa), dev_news.title.map(normalize_fa)

print("Exercise 1: n_features vs macro-F1 (news titles, dev, 20k training titles)")
for n in (2**8, 2**12, 2**16):
    m = make_pipeline(hashed_features(n), SGDClassifier(loss="log_loss", alpha=1e-6, max_iter=20,
                                                         tol=None, random_state=SEED))
    m.fit(tr_norm, train_news.y)
    f1 = f1_score(dev_news.y, m.predict(dev_norm), average="macro")
    print(f"  n_features=2**{int(np.log2(n)):2d} (per block)  macro-F1={f1:.3f}")

# ---- Exercise 2 (SMS): online learning. Feed the model in mini-batches with partial_fit.
sms = load_sms().drop_duplicates("text").reset_index(drop=True)
train, test = train_test_split(sms, test_size=0.2, stratify=sms.y, random_state=SEED)

print("\nExercise 2: SGDClassifier.partial_fit in 10 batches (SMS)")
vec = hashed_features(2**18)  # stateless: no fit needed
clf = SGDClassifier(loss="log_loss", alpha=1e-5, random_state=SEED)
rng = np.random.default_rng(SEED)
order = rng.permutation(len(train))
for i, idx in enumerate(np.array_split(order, 10), start=1):
    batch = train.iloc[idx]
    clf.partial_fit(vec.transform(batch.text), batch.y, classes=[0, 1])
    if i in (1, 5, 10):
        ap = average_precision_score(test.y, clf.predict_proba(vec.transform(test.text))[:, 1])
        print(f"  after batch {i:2d}: AP={ap:.3f}")

# ---- Exercise 3 (Persian reviews): ZWNJ -> space or removed?
print("\nExercise 3: ZWNJ replaced by space vs removed (Persian reviews, macro-F1)")
official_train, official_test = load_dksf()
pool = pd.concat([official_train, official_test], ignore_index=True).drop_duplicates("text")
tr, te = train_test_split(pool, test_size=0.2, stratify=pool.label, random_state=SEED)
for name, fn in [("space", normalize_fa),
                 ("removed", lambda s: normalize_fa(s.replace(ZWNJ, "")))]:
    m = make_pipeline(hashed_features(2**18), LogisticRegression(C=5, max_iter=300))
    m.fit(tr.text.map(fn), tr.label)
    f1 = f1_score(te.label, m.predict(te.text.map(fn)), average="macro")
    print(f"  ZWNJ {name:8s} macro-F1={f1:.3f}")

# ---- Exercise 4 (Persian news): which char n-gram sizes work best?
print("\nExercise 4: char n-gram range vs macro-F1 (news titles, dev, 20k training titles)")
for lo, hi in [(2, 3), (3, 5), (4, 6)]:
    hv = HashingVectorizer(analyzer="char_wb", ngram_range=(lo, hi), n_features=2**18,
                           alternate_sign=False, norm="l2")
    clf = SGDClassifier(loss="log_loss", alpha=1e-6, max_iter=20, tol=None, random_state=SEED)
    clf.fit(hv.transform(tr_norm), train_news.y)
    f1 = f1_score(dev_news.y, clf.predict(hv.transform(dev_norm)), average="macro")
    print(f"  char_wb ({lo}, {hi})  macro-F1={f1:.3f}")

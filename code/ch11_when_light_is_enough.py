"""Chapter 11: an honest comparison on Persian news titles.

Three models, same cleaned data, same test set:
  A) hashed char+word n-grams + a linear model (the "light" model of chapter 02)
  B) TF-IDF -> TruncatedSVD (200 dims) -> logistic regression      (dense features, linear model)
  C) TF-IDF -> TruncatedSVD (200 dims) -> HistGradientBoostingClassifier (dense features, trees)
We measure macro-F1, accuracy, model size, fit time and predict time (the last one includes the
feature extraction, because that is what a service really pays for).
"""
import pickle
import time

import numpy as np
from sklearn.decomposition import TruncatedSVD
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression, SGDClassifier
from sklearn.metrics import accuracy_score, f1_score
from sklearn.pipeline import FeatureUnion, make_pipeline

from ch02_common import SEED, hashed_features, load_news, normalize_fa

# ---- data: the same cleaning as chapter 02 (normalize, drop duplicates and cross-split copies) ----
news = load_news()
train, dev, test = news["train"], news["dev"], news["test"]
for df in (train, dev, test):
    df["norm"] = df.title.map(normalize_fa)
train = train.drop_duplicates("norm")
seen = set(train.norm)
test = test[~test.norm.isin(seen)].reset_index(drop=True)
print("train / test titles:", len(train), "/", len(test), "| classes:", train.y.nunique())

majority = train.y.value_counts().idxmax()
print(f"majority baseline accuracy on test: {(test.y == majority).mean():.3f}")


def tfidf_union():
    return FeatureUnion([
        ("word", TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True)),
        ("char", TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), min_df=3,
                                 max_features=300_000, sublinear_tf=True)),
    ])


candidates = {
    "A hashed + SGD (linear)": make_pipeline(
        hashed_features(2**18),
        SGDClassifier(loss="log_loss", alpha=1e-6, max_iter=20, tol=None, random_state=SEED)),
    "B tfidf+SVD + logreg": make_pipeline(
        tfidf_union(), TruncatedSVD(200, random_state=SEED),
        LogisticRegression(max_iter=1000, random_state=SEED)),
    "C tfidf+SVD + HistGB": make_pipeline(
        tfidf_union(), TruncatedSVD(200, random_state=SEED),
        HistGradientBoostingClassifier(max_iter=200, random_state=SEED)),
}

print(f"\n{'model':26s} {'acc':>6s} {'macroF1':>8s} {'fit s':>7s} {'pred ms/1k':>11s} {'pickle MB':>10s}")
for name, model in candidates.items():
    t0 = time.perf_counter()
    model.fit(train.norm, train.y)
    fit_s = time.perf_counter() - t0
    t0 = time.perf_counter()
    pred = model.predict(test.norm)
    pred_ms = (time.perf_counter() - t0) / len(test) * 1000 * 1000
    size_mb = len(pickle.dumps(model)) / 1e6
    acc = accuracy_score(test.y, pred)
    f1 = f1_score(test.y, pred, average="macro")
    print(f"{name:26s} {acc:6.3f} {f1:8.3f} {fit_s:7.1f} {pred_ms:11.1f} {size_mb:10.1f}")

# How small can the light model be if we only keep the non-zero weights (index int32 + value float32)?
lin = candidates["A hashed + SGD (linear)"][-1]
nnz = int(np.count_nonzero(lin.coef_))
print(f"\nmodel A: dense weights {lin.coef_.size:,}, non-zero {nnz:,}, "
      f"sparse estimate {nnz * 8 / 1e6:.1f} MB (8 bytes per weight)")

"""Chapter 10 exercise solutions: ablations measured on VAL (never on the frozen test)."""
import sys

import numpy as np
from sklearn.feature_extraction.text import HashingVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score

from ch10_text import analyzer, load_splits

sys.stdout.reconfigure(encoding="utf-8")
fit, val, _, _ = load_splits()


def val_accuracy(texts_fit, texts_val, n_features=2 ** 16, feature_filter=None):
    f = analyzer if feature_filter is None else (lambda s: [x for x in analyzer(s) if feature_filter(x)])
    hv = HashingVectorizer(analyzer=f, n_features=n_features, alternate_sign=True, norm="l2", lowercase=False)
    m = LogisticRegression(C=3, max_iter=2000).fit(hv.transform(texts_fit), fit.label)
    return accuracy_score(val.label, m.predict(hv.transform(texts_val)))


print("baseline (chars+words, 2**16)      %.3f" % val_accuracy(fit.norm, val.norm))
# Exercise 1: which part of the feature set matters?
print("E1 words only                      %.3f" % val_accuracy(fit.norm, val.norm, feature_filter=lambda x: x[0] == "w"))
print("E1 chars only                      %.3f" % val_accuracy(fit.norm, val.norm, feature_filter=lambda x: x[0] == "c"))
# Exercise 2: how many buckets can we afford?
for nf in (2 ** 10, 2 ** 12, 2 ** 16):
    print(f"E2 n_features=2**{int(np.log2(nf)):<2}              %.3f" % val_accuracy(fit.norm, val.norm, n_features=nf))
# Exercise 3: is normalization worth it? (feed raw lowercase text to the same analyzer)
print("E3 no normalization                %.3f" % val_accuracy(fit.text.str.lower(), val.text.str.lower()))

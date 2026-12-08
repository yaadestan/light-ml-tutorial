"""Shared helpers of the review-triage project: paths, Persian normalization, hashed features, metrics.

The feature recipe (normalize -> char 2-4 grams inside words + word 1-2 grams -> murmur3 hashing
with alternate sign -> L2 norm) is deliberately the same recipe the TypeScript service re-implements.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import numpy as np
from joblib import Parallel, delayed
from scipy import sparse
from sklearn.feature_extraction.text import HashingVectorizer

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # code/ -> `import common`
import common  # noqa: E402

SEED = common.SEED
N_FEATURES = 2 ** 18
OUT = common.out_dir() / "project"
OUT.mkdir(exist_ok=True)

# ---------------------------------------------------------------------------------------------
# Persian normalization (plain Python). Arabic yeh/kaf -> Persian, ZWNJ -> space, digits -> ASCII.
# ---------------------------------------------------------------------------------------------
CHAR_MAP = {"ي": "ی", "ى": "ی", "ك": "ک", "\u200c": " ", "\u200d": " "}
DIGITS = {ord(c): str(i) for i, c in enumerate("۰۱۲۳۴۵۶۷۸۹")}
DIGITS.update({ord(c): str(i) for i, c in enumerate("٠١٢٣٤٥٦٧٨٩")})
JUNK = re.compile("[ً-ْـ]")  # harakat (diacritics) and tatweel
NOT_WORD = re.compile("[^ء-غف-يپچژکگی0-9a-z ]")


def normalize(text: str) -> str:
    text = text.translate(DIGITS).lower()
    text = "".join(CHAR_MAP.get(ch, ch) for ch in text)
    text = JUNK.sub("", text)
    text = NOT_WORD.sub(" ", text)  # punctuation, emoji, anything unknown -> space
    return re.sub(r" +", " ", text).strip()


def collapse_repeats(text: str) -> str:
    """'عالیییی' -> 'عالیی': a letter repeated 3+ times is cut to 2 (done AFTER normalize)."""
    return re.sub(r"(.)\1{2,}", r"\1\1", text)


def prepare(text: str) -> str:
    """The full text pipeline of the project (the TypeScript service repeats exactly this)."""
    return collapse_repeats(normalize(text))[:400]


# ---------------------------------------------------------------------------------------------
# Features
# ---------------------------------------------------------------------------------------------
def analyzer(norm: str) -> list[str]:
    words = norm.split(" ") if norm else []
    feats: list[str] = []
    for w in words:
        padded = f" {w} "
        for n in (2, 3, 4):
            feats += ["c:" + padded[i:i + n] for i in range(len(padded) - n + 1)]
    feats += ["w:" + w for w in words]
    feats += ["w:" + a + " " + b for a, b in zip(words, words[1:])]
    return feats


# Words that turn a sentence around: "the food was good BUT the delivery was cold".
CONTRAST = ("ولی", "اما", "فقط", "متاسفانه", "ولیکن", "لیکن")


def analyzer_v2(norm: str) -> list[str]:
    """v1 features + the words after the LAST contrast word, marked with their own prefix 'a:'."""
    feats = analyzer(norm)
    words = norm.split(" ") if norm else []
    cut = max((i for i, w in enumerate(words) if w in CONTRAST), default=-1)
    feats += ["a:" + w for w in words[cut + 1:]] if cut >= 0 else []
    return feats


ANALYZERS = {1: analyzer, 2: analyzer_v2}


def make_hasher(n_features: int = N_FEATURES, version: int = 1) -> HashingVectorizer:
    return HashingVectorizer(analyzer=ANALYZERS[version], n_features=n_features, alternate_sign=True,
                             norm="l2", lowercase=False)


def _chunk(texts, n_features, version):
    return make_hasher(n_features, version).transform(texts)


def featurize(texts, n_features: int = N_FEATURES, n_jobs: int = 8, version: int = 1) -> sparse.csr_matrix:
    """Hash many texts in parallel (the analyzer is pure Python, so processes help)."""
    texts = list(texts)
    size = max(1, len(texts) // (n_jobs * 4))
    parts = Parallel(n_jobs=n_jobs)(delayed(_chunk)(texts[i:i + size], n_features, version)
                                    for i in range(0, len(texts), size))
    return sparse.vstack(parts).tocsr()


# ---------------------------------------------------------------------------------------------
# Metrics
# ---------------------------------------------------------------------------------------------
def prf(y, pred) -> tuple[float, float, float]:
    """precision, recall, F1 of the positive class (1 = negative review, the class we route)."""
    y, pred = np.asarray(y), np.asarray(pred)
    tp = int(((y == 1) & (pred == 1)).sum())
    fp = int(((y == 0) & (pred == 1)).sum())
    fn = int(((y == 1) & (pred == 0)).sum())
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    return p, r, (2 * p * r / (p + r) if p + r else 0.0)


def psi(ref, cur, bins: int = 10, eps: float = 1e-4) -> float:
    """Population Stability Index of a numeric feature: bins come from the reference quantiles."""
    edges = np.unique(np.quantile(ref, np.linspace(0, 1, bins + 1)))
    edges[0], edges[-1] = -np.inf, np.inf
    r = np.clip(np.histogram(ref, edges)[0] / len(ref), eps, None)
    c = np.clip(np.histogram(cur, edges)[0] / len(cur), eps, None)
    return float(np.sum((c - r) * np.log(c / r)))

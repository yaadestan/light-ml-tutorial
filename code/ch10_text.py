"""Chapter 10 helpers: Persian normalization, hashed features, metrics, data loading and splitting."""
import hashlib
import re

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import HashingVectorizer

import common

N_FEATURES = 2 ** 16

# ----------------------------------------------------------------------------------
CHAR_MAP = {"\U0000064a": "\U000006cc", "\U00000649": "\U000006cc",   # Arabic yeh / alef maqsura -> Persian yeh
            "\U00000643": "\U000006a9",                         # Arabic kaf -> Persian keheh
            "\U0000200c": " ", "\U0000200d": " "}               # ZWNJ / ZWJ -> space (people mix both)
DIGITS = {ord(c): str(i) for i, c in enumerate("۰۱۲۳۴۵۶۷۸۹")}
DIGITS.update({ord(c): str(i) for i, c in enumerate("٠١٢٣٤٥٦٧٨٩")})
JUNK = re.compile("[\U0000064b-\U00000652\U00000640]")             # diacritics (harakat) and tatweel
# allowed: Arabic-script letters, 0-9, a-z, space; everything else becomes a space
NOT_WORD = re.compile("[^\U00000621-\U0000063a\U00000641-\U0000064a\U0000067e\U00000686\U00000698\U000006a9\U000006af\U000006cc0-9a-z ]")


def normalize(text: str) -> str:
    text = text.translate(DIGITS).lower()
    text = "".join(CHAR_MAP.get(ch, ch) for ch in text)
    text = JUNK.sub("", text)
    text = NOT_WORD.sub(" ", text)       # punctuation, emoji, anything unknown -> space
    return re.sub(r" +", " ", text).strip()


# ----------------------------------------------------------------------------------
# 2) Features: char_wb 2-4 grams + word 1-2 grams, hashed into 2**16 buckets
# ----------------------------------------------------------------------------------
def analyzer(norm: str) -> list[str]:
    words = norm.split(" ") if norm else []
    feats = []
    for w in words:                       # char n-grams inside word boundaries
        padded = f" {w} "
        for n in (2, 3, 4):
            feats += ["c:" + padded[i:i + n] for i in range(len(padded) - n + 1)]
    feats += ["w:" + w for w in words]
    feats += ["w:" + a + " " + b for a, b in zip(words, words[1:])]
    return feats


def make_hasher(n_features: int = N_FEATURES) -> HashingVectorizer:
    # lowercase=False: normalize() already lowercased
    return HashingVectorizer(analyzer=analyzer, n_features=n_features, alternate_sign=True,
                             norm="l2", lowercase=False)


def ece(y, proba, bins=10):
    """Expected calibration error on the top-label confidence."""
    conf, pred = proba.max(axis=1), proba.argmax(axis=1)
    edges = np.linspace(0, 1, bins + 1)
    total = 0.0
    for lo, hi in zip(edges[:-1], edges[1:]):
        m = (conf > lo) & (conf <= hi)
        if m.any():
            total += m.mean() * abs((pred[m] == y[m]).mean() - conf[m].mean())
    return float(total)


def psi(ref, cur, bins=10, eps=1e-4):
    edges = np.quantile(ref, np.linspace(0, 1, bins + 1))
    edges[0], edges[-1] = -np.inf, np.inf
    edges = np.unique(edges)
    r = np.clip(np.histogram(ref, edges)[0] / len(ref), eps, None)
    c = np.clip(np.histogram(cur, edges)[0] / len(cur), eps, None)
    return float(np.sum((c - r) * np.log(c / r)))


def load_splits():
    """Return (fit, val, test, info). Dedupes, drops test rows that also occur in train, splits by text hash."""
    raw_tr = pd.read_parquet(common.dataset_file("dksf-sentiment", "train.parquet"))
    raw_te = pd.read_parquet(common.dataset_file("dksf-sentiment", "test.parquet"))
    for d in (raw_tr, raw_te):
        d["norm"] = d.text.map(normalize)
    raw_tr, raw_te = (d[d.norm != ""] for d in (raw_tr, raw_te))  # nothing left after normalization
    n_dup = int(raw_tr.norm.duplicated().sum())
    tr_all = raw_tr.drop_duplicates("norm", keep="first")
    leak = raw_te.norm.isin(set(tr_all.norm))
    te = raw_te[~leak].drop_duplicates("norm").reset_index(drop=True)  # the FROZEN benchmark
    # No timestamps in this dataset -> cannot split by time. A hash of the text gives a split that is
    # stable across runs and cannot put the same text on both sides.
    bucket = tr_all.norm.map(lambda s: int(hashlib.sha256(s.encode()).hexdigest()[:8], 16) % 5)
    fit, val = tr_all[bucket != 0].reset_index(drop=True), tr_all[bucket == 0].reset_index(drop=True)
    info = {"train_rows": len(raw_tr), "dups": n_dup, "test_rows": len(raw_te), "leak": int(leak.sum()),
            "raw_test_neutral": int((raw_te.label == 2).sum()),
            "bench_sha": hashlib.sha256(chr(10).join(te.norm).encode()).hexdigest()[:16]}  # chr(10) = newline
    return fit, val, te, info

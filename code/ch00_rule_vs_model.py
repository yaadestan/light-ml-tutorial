"""Chapter 00: rule vs statistic vs tiny model on Persian sentiment (Digikala/SnappFood).

Binary task: negative (0) vs positive (1). Neutral rows are dropped to keep it simple.
Run:  uv run python code/ch00_rule_vs_model.py
"""
import math
import pickle
import re
import sys
import time
from collections import Counter
from functools import lru_cache

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import HashingVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score

import common

sys.stdout.reconfigure(encoding="utf-8")  # Windows consoles: print Persian safely


def normalize(text: str) -> str:
    """Minimal Persian normalization: Arabic ي/ك -> ی/ک, ZWNJ -> space, collapse spaces."""
    text = text.replace("ي", "ی").replace("ك", "ک").replace("\u200c", " ")
    return re.sub(r"\s+", " ", text).strip()


def load():
    tr = pd.read_parquet(common.dataset_file("dksf-sentiment", "train.parquet"))
    te = pd.read_parquet(common.dataset_file("dksf-sentiment", "test.parquet"))
    for d in (tr, te):
        d["text"] = d["text"].map(normalize)
    # Keep only negative/positive rows BEFORE dropping duplicates: otherwise a text that appears
    # once as neutral (2) and once as negative (0) could keep only the neutral copy and vanish.
    tr = tr[tr["label"].isin([0, 1])].drop_duplicates("text")
    te = te[te["label"].isin([0, 1])].drop_duplicates("text")
    te = te[~te["text"].isin(set(tr["text"]))]  # no test text may appear in train (leakage)
    return tr.reset_index(drop=True), te.reset_index(drop=True)


# ---- 1) a hand-written rule -------------------------------------------------
NEG_WORDS = ["افتضاح", "بد", "ضعیف", "نخرید", "زباله", "پشیمون", "بدتر"]
POS_WORDS = ["عالی", "خوب", "راضی", "عالیه", "پیشنهاد"]


@lru_cache(maxsize=None)
def _keyword_regex(words: tuple):
    return re.compile("|".join(re.escape(w) for w in sorted(words, key=len, reverse=True)))


def count_hits(words, text: str) -> int:
    """Number of keyword occurrences in `text`, each piece of text counted once.

    Plain `w in text` for every word would count "بدتر" twice (it contains "بد" and is also in
    the list). One regex, longest word first, matches left to right without overlaps.
    """
    return len(_keyword_regex(tuple(words)).findall(text))


def rule_predict(text: str) -> int:
    neg = count_hits(NEG_WORDS, text)
    pos = count_hits(POS_WORDS, text)
    return 1 if pos > neg else 0  # ties go to 0 (negative)


# ---- 2) a statistic: smoothed log-odds per word, summed ----------------------
def fit_lexicon(texts, labels, min_count=5):
    pos, neg = Counter(), Counter()
    for t, y in zip(texts, labels):
        (pos if y == 1 else neg).update(set(t.split()))
    n_pos, n_neg = sum(labels == 1), sum(labels == 0)
    lex = {}
    for w in sorted(set(pos) | set(neg)):  # sorted: ties break the same way on every run
        if pos[w] + neg[w] >= min_count:
            lex[w] = math.log((pos[w] + 1) / (n_pos + 2)) - math.log((neg[w] + 1) / (n_neg + 2))
    return lex


def lexicon_predict(lex, text: str) -> int:
    return 1 if sum(lex.get(w, 0.0) for w in set(text.split())) > 0 else 0


def main():
    tr, te = load()
    print(f"train={len(tr)} test={len(te)}  positive share in test={te.label.mean():.3f}")
    y = te["label"].to_numpy()

    pred_rule = np.array([rule_predict(t) for t in te["text"]])
    lex = fit_lexicon(tr["text"], tr["label"].to_numpy())
    pred_lex = np.array([lexicon_predict(lex, t) for t in te["text"]])

    # ---- 3) a tiny model: hashed char n-grams + logistic regression ----------
    vec = HashingVectorizer(analyzer="char_wb", ngram_range=(2, 4), n_features=2**16,
                            alternate_sign=False, norm="l2")
    clf = LogisticRegression(C=3, max_iter=1000, random_state=common.SEED)
    clf.fit(vec.transform(tr["text"]), tr["label"])
    pred_lr = clf.predict(vec.transform(te["text"]))

    majority = int(tr["label"].mean() >= 0.5)
    print(f"\nmajority-class baseline accuracy: {accuracy_score(y, [majority] * len(y)):.3f}")
    print(f"{'method':<28}{'accuracy':>9}{'macro-F1':>10}")
    for name, p in [("rule (12 keywords)", pred_rule), ("lexicon log-odds", pred_lex),
                    ("hashed char n-grams + LR", pred_lr)]:
        print(f"{name:<28}{accuracy_score(y, p):>9.3f}{f1_score(y, p, average='macro'):>10.3f}")

    # ---- cost side: size and latency ----------------------------------------
    sizes = {
        "rule": len(pickle.dumps((NEG_WORDS, POS_WORDS))),
        "lexicon": len(pickle.dumps(lex)),
        "LR weights": clf.coef_.astype(np.float32).nbytes,
    }
    print("\nartifact size (bytes):", sizes)
    sample = te["text"].iloc[:500].tolist()
    t0 = time.perf_counter()
    for t in sample:
        rule_predict(t)
    t_rule = (time.perf_counter() - t0) / len(sample) * 1e6
    t0 = time.perf_counter()
    for t in sample:
        clf.predict_proba(vec.transform([t]))
    t_lr = (time.perf_counter() - t0) / len(sample) * 1e6
    print(f"per-message latency: rule {t_rule:.1f} us, LR {t_lr:.0f} us (order of magnitude only)")

    # ---- explainability: top lexicon words ------------------------------------
    top = sorted(lex.items(), key=lambda kv: (kv[1], kv[0]))  # (score, word): deterministic ties
    print("most negative words:", [w for w, _ in top[:6]])
    print("most positive words:", [w for w, _ in top[-6:]])


if __name__ == "__main__":
    main()

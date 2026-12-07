"""Chapter 00 exercise solutions. Run:  uv run python code/ch00_exercises.py"""
import re
import sys

import numpy as np
from sklearn.feature_extraction.text import HashingVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score

import common
from ch00_rule_vs_model import (NEG_WORDS, POS_WORDS, fit_lexicon, lexicon_predict, load,
                                rule_predict)

sys.stdout.reconfigure(encoding="utf-8")
tr, te = load()
y = te["label"].to_numpy()

print("--- Exercise 1: strip punctuation before building the lexicon ---")
def clean(t):
    return re.sub(r"[^\w\s]", " ", t)

lex2 = fit_lexicon([clean(t) for t in tr["text"]], tr["label"].to_numpy())
p = np.array([lexicon_predict(lex2, clean(t)) for t in te["text"]])
print(f"lexicon accuracy with punctuation stripped: {accuracy_score(y, p):.3f} (was 0.818)")

print("--- Exercise 2: rule that abstains on ties ---")
def pos_neg(t):
    return sum(w in t for w in POS_WORDS), sum(w in t for w in NEG_WORDS)

decided = np.array([pos_neg(t)[0] != pos_neg(t)[1] for t in te["text"]])
pr = np.array([rule_predict(t) for t in te["text"]])
print(f"coverage={decided.mean():.3f} accuracy on decided={accuracy_score(y[decided], pr[decided]):.3f}")

print("--- Exercise 3: rule first, model only when the rule abstains ---")
vec = HashingVectorizer(analyzer="char_wb", ngram_range=(2, 4), n_features=2**16, alternate_sign=False)
clf = LogisticRegression(C=3, max_iter=1000, random_state=common.SEED).fit(vec.transform(tr["text"]), tr["label"])
plr = clf.predict(vec.transform(te["text"]))
combo = np.where(decided, pr, plr)
print(f"model alone={accuracy_score(y, plr):.3f} | rule+model={accuracy_score(y, combo):.3f}")
print(f"on the rule-decided rows only: rule={accuracy_score(y[decided], pr[decided]):.3f} "
      f"model={accuracy_score(y[decided], plr[decided]):.3f}")

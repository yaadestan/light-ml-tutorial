"""Chapter 03: solutions to the exercises."""
import numpy as np
from rapidfuzz import fuzz, process
from sklearn.feature_extraction.text import TfidfVectorizer

from ch03_common import (SEED, ZWNJ, build_benchmark, load_abt_buy, normalize_fa, normalize_name,
                         pair_metrics, to_arabic_keyboard)

# ---- Exercise 1 (Persian benchmark): does dropping the generic word "شرکت" before matching help?
dev, test = build_benchmark()


def link_f1(prep, scorer, label):
    """Pick the threshold on dev, report precision/recall/F1 on test (same protocol as part B)."""
    def sim(split):
        q = [prep(t) for t in split.queries.text]
        m = [prep(t) for t in split.master.name]
        return process.cdist(q, m, scorer=scorer, workers=-1).astype(float)

    def pairs(s, t):
        best, score = s.argmax(axis=1), s.max(axis=1)
        return {(int(q), int(best[q])) for q in np.flatnonzero(score >= t)}

    s_dev, s_test = sim(dev), sim(test)
    t = max(range(5, 101), key=lambda t: pair_metrics(pairs(s_dev, t), dev.truth)[2])
    pred = pairs(s_test, t)
    p, r, f = pair_metrics(pred, test.truth)
    # recall of only the queries damaged by 'add_prefix' (the weak spot found in part B)
    pref = {q for q, ops in zip(test.queries.qid, test.queries.ops) if "add_prefix" in ops}
    pref_truth = {pair for pair in test.truth if pair[0] in pref}
    print(f"  {label:26s} thr={t:3d} test P={p:.3f} R={r:.3f} F1={f:.3f} | add_prefix recall={len(pred & pref_truth) / len(pref_truth):.3f}")


def drop_generic(text: str) -> str:
    return " ".join(w for w in normalize_fa(text).split(" ") if w != "شرکت")


print("Exercise 1: dropping the generic word (token_sort_ratio)")
link_f1(normalize_fa, fuzz.token_sort_ratio, "normalized")
link_f1(drop_generic, fuzz.token_sort_ratio, "normalized, without 'شرکت'")

# ---- Exercise 2 (Abt-Buy): does adding the DESCRIPTION help the TF-IDF matcher?
abt, buy, truth = load_abt_buy()
rng = np.random.default_rng(SEED)
is_dev = rng.random(len(abt)) < 0.5  # same dev/test split as parts D and E
abt_ids, buy_ids = abt.id.to_numpy(), buy.id.to_numpy()


def evaluate(sim, label):
    best, score = sim.argmax(axis=1), sim.max(axis=1)

    def pairs(rows, t):
        return {(int(abt_ids[i]), int(buy_ids[best[i]])) for i in np.where(rows)[0] if score[i] >= t}

    def truth_for(rows):
        keep = set(abt_ids[rows].tolist())
        return {p for p in truth if p[0] in keep}

    t = max(range(10, 100, 2), key=lambda t: pair_metrics(pairs(is_dev, t), truth_for(is_dev))[2])
    p, r, f = pair_metrics(pairs(~is_dev, t), truth_for(~is_dev))
    print(f"  {label:28s} thr={t:3d} test P={p:.3f} R={r:.3f} F1={f:.3f}")


print("\nExercise 2: name only vs name + description (Abt-Buy)")
for label, fa, fb in [("name only", abt.name, buy.name),
                      ("name + description", abt.name + " " + abt.description.fillna(""),
                       buy.name + " " + buy.description.fillna(""))]:
    ta, tb = fa.map(normalize_name), fb.map(normalize_name)
    v = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True).fit(list(ta) + list(tb))
    evaluate(100 * (v.transform(ta) @ v.transform(tb).T).toarray(), label)

# ---- Exercise 3: normalize before fuzzy matching (Persian company names).
print("\nExercise 3: Persian names")
a = "شرکت بازرگانی کاوه"
b = to_arabic_keyboard("شرکت بازرگانی کاوه").replace(" ", ZWNJ + " ", 1)  # Arabic keys + a stray ZWNJ
print("  raw        ratio =", round(fuzz.ratio(a, b), 1))
print("  normalized ratio =", round(fuzz.ratio(normalize_fa(a), normalize_fa(b)), 1))
cands = ["شرکت بازرگانی کاوه", "شرکت حمل و نقل البرز", "بازرگانی آریا"]
print("  best match:", process.extractOne(to_arabic_keyboard("بازرگانی کاوه"), cands, processor=normalize_fa))

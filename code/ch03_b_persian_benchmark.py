"""Chapter 03 / part B: link noisy Persian names to a master list; scorers x normalization, dev -> test."""
from collections import Counter

import numpy as np
from rapidfuzz import fuzz, process
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer

from ch03_common import build_benchmark, normalize_fa, pair_metrics

dev, test = build_benchmark()
for name, sp in (("dev", dev), ("test", test)):
    print(f"{name}: master list {len(sp.master)} names, {len(sp.queries)} queries "
          f"({int((sp.queries.entity < 0).sum())} of them are NOT in the list), {len(sp.truth)} true pairs")
print("how the queries were damaged (test):",
      dict(Counter(o for ops in test.queries.ops for o in ops).most_common()))
print("\nexample master name and two of its variants:")
e = int(test.queries.entity[test.queries.entity >= 0].iloc[0])
print("  master :", test.master.name[e])
for text, ops in zip(test.queries.text[test.queries.entity == e], test.queries.ops[test.queries.entity == e]):
    print("  variant:", text, ops)


def similarity_matrices(split, normalize: bool) -> dict[str, np.ndarray]:
    """For every scorer: a (queries x master) matrix with scores scaled to 0..100."""
    prep = normalize_fa if normalize else (lambda s: s)
    q = [prep(t) for t in split.queries.text]
    m = [prep(t) for t in split.master.name]
    sims = {}
    for name, scorer in [("ratio", fuzz.ratio), ("token_sort_ratio", fuzz.token_sort_ratio),
                         ("token_set_ratio", fuzz.token_set_ratio), ("WRatio", fuzz.WRatio)]:
        sims[name] = process.cdist(q, m, scorer=scorer, workers=-1).astype(float)
    cv = CountVectorizer(analyzer="char_wb", ngram_range=(3, 3), binary=True).fit(q + m)
    A, B = cv.transform(q), cv.transform(m)
    inter = (A @ B.T).toarray()
    union = np.asarray(A.sum(axis=1)) + np.asarray(B.sum(axis=1)).T - inter
    sims["jaccard_char3"] = np.where(union > 0, 100 * inter / np.maximum(union, 1), 0.0)
    tfidf = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True).fit(q + m)  # no labels used
    sims["tfidf_char_cosine"] = 100 * (tfidf.transform(q) @ tfidf.transform(m).T).toarray()
    return sims


def predicted_pairs(sim: np.ndarray, threshold: float) -> set[tuple[int, int]]:
    """Each query is linked to its best master name, but only if the score reaches the threshold."""
    best, score = sim.argmax(axis=1), sim.max(axis=1)
    return {(int(q), int(best[q])) for q in np.flatnonzero(score >= threshold)}


results = {}
print("\nscorer             text        thr(dev)  dev-F1 | test: precision recall     F1")
for normalize in (False, True):
    sims_dev, sims_test = similarity_matrices(dev, normalize), similarity_matrices(test, normalize)
    for name in sims_dev:
        best_t = max(range(5, 101), key=lambda t: pair_metrics(predicted_pairs(sims_dev[name], t), dev.truth)[2])
        dev_f1 = pair_metrics(predicted_pairs(sims_dev[name], best_t), dev.truth)[2]
        p, r, f = pair_metrics(predicted_pairs(sims_test[name], best_t), test.truth)
        label = "normalized" if normalize else "raw"
        print(f"{name:18s} {label:10s} {best_t:8d} {dev_f1:7.3f} |       {p:9.3f} {r:6.3f} {f:6.3f}")
        results[(name, normalize)] = (dev_f1, best_t, sims_test[name])

# Error analysis for the configuration that was best on DEV (not on test).
(name, normalize), (_, thr, sim) = max(results.items(), key=lambda kv: kv[1][0])
pred = predicted_pairs(sim, thr)
print(f"\nbest on dev: {name}, normalized={normalize}, threshold={thr}")
print("recall by damage type (test):")
for op in ["arabic_keys", "zwnj", "digits", "reorder", "drop_word", "add_prefix", "typo"]:
    qs = [q for q, ops in zip(test.queries.qid, test.queries.ops) if op in ops and q in {a for a, _ in test.truth}]
    hit = sum((q, e) in pred for q, e in test.truth if q in set(qs))
    print(f"  {op:12s} n={len(qs):4d}  recall={hit / len(qs):.3f}")
unknown = set(test.queries.qid[test.queries.entity < 0])
print(f"unknown queries wrongly linked: {sum(q in unknown for q, _ in pred)} of {len(unknown)}")

wrong = [(q, e) for q, e in sorted(pred) if q not in unknown and (q, e) not in test.truth]
print(f"\nwrong links: {len(wrong)}; three of them:")
for q, e in wrong[:3]:
    print("  query :", test.queries.text[q])
    print("  linked:", test.master.name[e], "| should be:", test.master.name[int(test.queries.entity[q])])

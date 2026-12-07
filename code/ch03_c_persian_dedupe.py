"""Chapter 03 / part C: dedupe a messy Persian name column: cluster the variants, pick a canonical name."""
import numpy as np
import pandas as pd
from rapidfuzz import fuzz, process
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from sklearn.cluster import AgglomerativeClustering
from sklearn.feature_extraction.text import TfidfVectorizer

from ch03_common import build_benchmark, cluster_pair_metrics, normalize_fa

dev, test = build_benchmark()


def records_of(split):
    """All query strings of a split are the 'column to dedupe'. Unknown names are singletons."""
    q = split.queries
    label = np.where(q.entity >= 0, q.entity, 10_000 + q.qid)  # a unique id per unknown name
    return q.text.tolist(), label


def similarity(texts, kind: str, normalize: bool) -> np.ndarray:
    prep = [normalize_fa(t) if normalize else t for t in texts]
    if kind == "tfidf_cosine":
        X = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True).fit_transform(prep)
        return (X @ X.T).toarray()
    return process.cdist(prep, prep, scorer=fuzz.token_sort_ratio, workers=-1).astype(float) / 100


def cluster(sim, t, method):
    if method == "components":
        return connected_components(coo_matrix(sim >= t), directed=False)[1]
    dist = np.clip(1 - sim, 0, None)
    np.fill_diagonal(dist, 0)
    return AgglomerativeClustering(n_clusters=None, metric="precomputed", linkage="average",
                                   distance_threshold=1 - t).fit(dist).labels_


texts_dev, true_dev = records_of(dev)
texts_test, true_test = records_of(test)
print(f"test: {len(texts_test)} strings, {len(set(true_test))} real entities")

print("\nsimilarity    text        method      thr(dev) dev-F1 | test: precision recall     F1  clusters")
best_overall = None
for kind in ("tfidf_cosine", "token_sort"):
    for normalize in (False, True):
        sim_dev, sim_test = similarity(texts_dev, kind, normalize), similarity(texts_test, kind, normalize)
        for method in ("components", "average"):
            grid = np.round(np.arange(0.3, 0.96, 0.05), 2)
            scored = [(cluster_pair_metrics(cluster(sim_dev, t, method), true_dev)[2], t) for t in grid]
            dev_f1, t = max(scored)
            lab = cluster(sim_test, t, method)
            p, r, f = cluster_pair_metrics(lab, true_test)
            print(f"{kind:13s} {'normalized' if normalize else 'raw':10s}  {method:10s} {t:7.2f} {dev_f1:6.3f} |"
                  f"       {p:9.3f} {r:6.3f} {f:6.3f} {len(set(lab)):9d}")
            if method == "average" and normalize and (best_overall is None or dev_f1 > best_overall[0]):
                best_overall = (dev_f1, kind, t, lab)

# Canonical name of a cluster = its medoid: the member most similar (on average) to all the others.
_, kind, t, labels = best_overall
sim = similarity(texts_test, kind, True)
df = pd.DataFrame({"text": texts_test, "cluster": labels})
print(f"\nclusters from '{kind}' (average linkage, threshold {t}); three clusters with 3+ members:")
shown = 0
for cid, grp in df.groupby("cluster"):
    if len(grp) >= 3 and shown < 3:
        idx = grp.index.to_numpy()
        medoid = idx[sim[np.ix_(idx, idx)].mean(axis=1).argmax()]
        print(f"  canonical = {df.text[medoid]}")
        for text in grp.text:
            print("      -", text)
        shown += 1

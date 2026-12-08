"""Chapter 03 / part F: cluster all records into entities and pick a canonical name per cluster."""
import numpy as np
import pandas as pd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from sklearn.cluster import AgglomerativeClustering
from sklearn.feature_extraction.text import TfidfVectorizer

from ch03_common import cluster_pair_metrics, load_abt_buy, model_codes, normalize_name

abt, buy, truth = load_abt_buy()
records = pd.concat([
    pd.DataFrame({"key": ["a%d" % i for i in abt.id], "name": abt.name}),
    pd.DataFrame({"key": ["b%d" % i for i in buy.id], "name": buy.name}),
], ignore_index=True)
records["n"] = records.name.map(normalize_name)
N = len(records)
pos = {k: i for i, k in enumerate(records.key)}

# Ground-truth entities = connected components of the true match pairs (singletons stay alone).
rows = [pos["a%d" % a] for a, b in truth]
cols = [pos["b%d" % b] for a, b in truth]
g = coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(N, N))
n_true, true_label = connected_components(g, directed=False)
print(f"{N} records, {n_true} true entities")

tfidf = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True)
X = tfidf.fit_transform(records.n)
sim = (X @ X.T).toarray()  # cosine similarity, 2173 x 2173

# Veto rule: two records that BOTH carry model codes, but no code in common, are different products
# (e.g. LN46A850 vs LN46A860), however similar the rest of the name is.
codes = [model_codes(n) for n in records.name]
conflict = np.zeros((N, N), dtype=bool)
for i in range(N):
    if codes[i]:
        for j in range(N):
            conflict[i, j] = bool(codes[j]) and not (codes[i] & codes[j])
sim_veto = np.where(conflict, 0.0, sim)


def cluster(similarity, t, method):
    if method == "components":
        return connected_components(coo_matrix(similarity >= t), directed=False)[1]
    dist = np.clip(1 - similarity, 0, None)  # rounding can give -1e-16; same as in part C
    np.fill_diagonal(dist, 0)
    agg = AgglomerativeClustering(n_clusters=None, metric="precomputed", linkage="average",
                                  distance_threshold=1 - t).fit(dist)
    return agg.labels_


print("\nmethod                       thr  n_clusters  precision  recall     F1")
best = None
for label, similarity, method in [("components, text only", sim, "components"),
                                  ("average link, text only", sim, "average"),
                                  ("components + code veto", sim_veto, "components"),
                                  ("average link + code veto", sim_veto, "average")]:
    for t in (0.3, 0.4, 0.5, 0.6, 0.7, 0.8):
        lab = cluster(similarity, t, method)
        p, r, f = cluster_pair_metrics(lab, true_label)
        print(f"{label:27s} {t:4.1f} {len(set(lab)):10d} {p:10.3f} {r:7.3f} {f:6.3f}")
        if label == "average link + code veto" and (best is None or f > best[0]):
            best = (f, t, lab)

_, t_best, labels = best
print(f"\nbest threshold for 'average link + code veto' in this grid: {t_best}")

# Canonical name = the medoid: the member most similar (on average) to the rest of its cluster.
records["cluster"] = labels
shown = 0
for cid, grp in records.groupby("cluster"):
    if 3 <= len(grp) <= 4 and shown < 3:
        idx = grp.index.to_numpy()
        medoid = idx[sim[np.ix_(idx, idx)].mean(axis=1).argmax()]
        print(f"\ncluster {cid}: canonical = {records.name[medoid]!r}")
        for nm in grp.name:
            print("   -", nm)
        shown += 1

"""Chapter 03 / part D: match every Abt product to its best Buy product, compare scorers."""
import time

import numpy as np
from rapidfuzz import fuzz, process
from sklearn.feature_extraction.text import TfidfVectorizer

from ch03_common import SEED, load_abt_buy, normalize_name, pair_metrics

abt, buy, truth = load_abt_buy()
print(f"Abt: {len(abt)} rows, Buy: {len(buy)} rows, true matching pairs: {len(truth)}")
abt["n"] = abt.name.map(normalize_name)
buy["n"] = buy.name.map(normalize_name)

# Split Abt rows in two halves: pick the threshold on 'dev', report on 'test'.
rng = np.random.default_rng(SEED)
is_dev = rng.random(len(abt)) < 0.5

# --- similarity matrices (rows = Abt, columns = Buy), all scaled to 0..100
sims = {}
for name, scorer in [("ratio", fuzz.ratio), ("token_sort_ratio", fuzz.token_sort_ratio),
                     ("token_set_ratio", fuzz.token_set_ratio), ("WRatio", fuzz.WRatio)]:
    t0 = time.perf_counter()
    sims[name] = process.cdist(abt.n.tolist(), buy.n.tolist(), scorer=scorer, workers=-1)
    print(f"cdist {name:17s} {len(abt)}x{len(buy)} in {time.perf_counter() - t0:.2f}s")

tfidf = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True)
tfidf.fit(abt.n.tolist() + buy.n.tolist())  # unsupervised: no labels used
sims["tfidf_char_cosine"] = 100 * (tfidf.transform(abt.n) @ tfidf.transform(buy.n).T).toarray()

abt_ids, buy_ids = abt.id.to_numpy(), buy.id.to_numpy()


def predict(sim: np.ndarray, rows: np.ndarray, threshold: float) -> set[tuple[int, int]]:
    """For each selected Abt row keep its best Buy candidate if the score >= threshold."""
    best = sim.argmax(axis=1)
    best_score = sim.max(axis=1)
    return {(int(abt_ids[i]), int(buy_ids[best[i]])) for i in np.where(rows)[0] if best_score[i] >= threshold}


def truth_for(rows: np.ndarray) -> set[tuple[int, int]]:
    keep = set(abt_ids[rows].tolist())
    return {p for p in truth if p[0] in keep}


print("\nscorer               thr(dev)  dev-F1  | test: precision recall   F1")
for name, sim in sims.items():
    dev_truth = truth_for(is_dev)
    grid = range(30, 100, 2)
    best_t = max(grid, key=lambda t: pair_metrics(predict(sim, is_dev, t), dev_truth)[2])
    dev_f1 = pair_metrics(predict(sim, is_dev, best_t), dev_truth)[2]
    p, r, f = pair_metrics(predict(sim, ~is_dev, best_t), truth_for(~is_dev))
    print(f"{name:20s} {best_t:8d}  {dev_f1:6.3f}  |       {p:9.3f} {r:6.3f} {f:6.3f}")

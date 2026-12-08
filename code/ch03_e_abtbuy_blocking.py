"""Chapter 03 / part E: blocking (cheap candidate generation) + model-code boost."""
from collections import defaultdict

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

from ch03_common import SEED, load_abt_buy, model_codes, normalize_name, pair_metrics

abt, buy, truth = load_abt_buy()
abt["n"], buy["n"] = abt.name.map(normalize_name), buy.name.map(normalize_name)
total_pairs = len(abt) * len(buy)


def candidates(key_fn) -> set[tuple[int, int]]:
    """Inverted index: two records are candidates when they share at least one blocking key."""
    index = defaultdict(list)
    for rid, text in zip(buy.id, buy.name):
        for k in key_fn(text):
            index[k].append(int(rid))
    out = set()
    for rid, text in zip(abt.id, abt.name):
        for k in key_fn(text):
            out.update((int(rid), b) for b in index.get(k, ()))
    return out


# document frequency of every token, to find RARE tokens (rare = informative)
df = defaultdict(int)
for text in list(abt.name) + list(buy.name):
    for tok in set(normalize_name(text).split()):
        df[tok] += 1


def rare_tokens(text: str) -> set[str]:
    return {t for t in normalize_name(text).split() if len(t) >= 3 and df[t] <= 20}


strategies = {
    "shared model code": candidates(model_codes),
    "shared rare token": candidates(rare_tokens),
}
strategies["union of both"] = strategies["shared model code"] | strategies["shared rare token"]

print(f"all pairs: {total_pairs:,}")
print("strategy              candidates  reduction  pair-completeness")
for name, cand in strategies.items():
    reduction = 1 - len(cand) / total_pairs
    completeness = len(truth & cand) / len(truth)
    print(f"{name:20s} {len(cand):11,d}  {reduction:9.4f}  {completeness:17.3f}")

# --- score only the candidates: TF-IDF char cosine, plus a boost when a model code is shared
cand = strategies["union of both"]
tfidf = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True)
tfidf.fit(abt.n.tolist() + buy.n.tolist())
A, B = tfidf.transform(abt.n), tfidf.transform(buy.n)
a_pos = {int(i): k for k, i in enumerate(abt.id)}
b_pos = {int(i): k for k, i in enumerate(buy.id)}
a_codes = {int(i): model_codes(t) for i, t in zip(abt.id, abt.name)}
b_codes = {int(i): model_codes(t) for i, t in zip(buy.id, buy.name)}

cand_list = list(cand)
a_idx = np.array([a_pos[a] for a, _ in cand_list])
b_idx = np.array([b_pos[b] for _, b in cand_list])
# row-wise dot products of all candidate pairs at once (rows are L2-normalized -> cosine)
cosine = np.asarray(A[a_idx].multiply(B[b_idx]).sum(axis=1)).ravel()

best = {}  # abt id -> (score, buy id)
for (a, b), cos in zip(cand_list, cosine):
    s = 100 * float(cos)
    if a_codes[a] & b_codes[b]:
        s += 50  # shared model number: very strong evidence
    if a not in best or s > best[a][0]:
        best[a] = (s, b)

rng = np.random.default_rng(SEED)  # same dev/test split as part D
is_dev = rng.random(len(abt)) < 0.5
dev_ids = {int(i) for i in abt.id[is_dev]}
test_ids = {int(i) for i in abt.id[~is_dev]}


def pairs(ids, t):
    return {(a, b) for a, (s, b) in best.items() if a in ids and s >= t}


def truth_for(ids):
    return {p for p in truth if p[0] in ids}


best_t = max(range(20, 150, 2), key=lambda t: pair_metrics(pairs(dev_ids, t), truth_for(dev_ids))[2])
p, r, f = pair_metrics(pairs(test_ids, best_t), truth_for(test_ids))
print(f"\nblocking + cosine + code boost: threshold(dev)={best_t}  test precision={p:.3f} recall={r:.3f} F1={f:.3f}")

import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
from nbkit import build, md, code

cells = [
md("""### مرحله ۰: ایمپورت‌ها
- مثال واقعی انگلیسی: محصولات Abt و Buy. هدف: پیدا کردن جفت‌های یکسان."""),
code("""import time
from collections import defaultdict
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
from IPython.display import Image, display
from rapidfuzz import fuzz, process
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from sklearn.cluster import AgglomerativeClustering
from sklearn.feature_extraction.text import TfidfVectorizer
from ch03_common import (SEED, cluster_pair_metrics, load_abt_buy, model_codes, normalize_name, pair_metrics)"""),

md("""### گام ۱: داده
- جدول Abt، جدول Buy و truth (جفت‌های درست).
- نام را نرمال می‌کنیم: حروف کوچک و علائم → فاصله."""),
code('''abt, buy, truth = load_abt_buy()
print(f"Abt: {len(abt)}, Buy: {len(buy)}, true pairs: {len(truth)}")
abt["n"], buy["n"] = abt.name.map(normalize_name), buy.name.map(normalize_name)
display(abt[["name", "n"]].head(3))'''),

md("""### گام ۲: scorerها روی همه‌ی جفت‌ها
- `cdist` ماتریس ۱۰۸۱×۱۰۹۲ می‌سازد؛ زمان هر scorer را ببینید.
- نیمی از ردیف‌های Abt = dev، نیم دیگر = test."""),
code('''rng = np.random.default_rng(SEED)
is_dev = rng.random(len(abt)) < 0.5
sims = {}
for name, scorer in [("ratio", fuzz.ratio), ("token_sort_ratio", fuzz.token_sort_ratio),
                     ("token_set_ratio", fuzz.token_set_ratio), ("WRatio", fuzz.WRatio)]:
    t0 = time.perf_counter()
    sims[name] = process.cdist(abt.n.tolist(), buy.n.tolist(), scorer=scorer, workers=-1)
    print(f"cdist {name:17s} in {time.perf_counter() - t0:.2f}s")
tfidf = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True)
tfidf.fit(abt.n.tolist() + buy.n.tolist())     # unsupervised: no labels used
sims["tfidf_char_cosine"] = 100 * (tfidf.transform(abt.n) @ tfidf.transform(buy.n).T).toarray()

abt_ids, buy_ids = abt.id.to_numpy(), buy.id.to_numpy()

def predict(sim, rows, threshold):
    best, best_score = sim.argmax(axis=1), sim.max(axis=1)
    return {(int(abt_ids[i]), int(buy_ids[best[i]])) for i in np.where(rows)[0] if best_score[i] >= threshold}

def truth_for(rows):
    keep = set(abt_ids[rows].tolist())
    return {p for p in truth if p[0] in keep}'''),

md("""### گام ۳: مقایسه‌ی scorerها
- threshold روی dev؛ precision/recall/F1 روی test.
- TF-IDF حرفی معمولاً برنده است، اما F1 هنوز محدود می‌ماند."""),
code('''rows = []
for name, sim in sims.items():
    dev_truth = truth_for(is_dev)
    best_t = max(range(30, 100, 2), key=lambda t: pair_metrics(predict(sim, is_dev, t), dev_truth)[2])
    dev_f1 = pair_metrics(predict(sim, is_dev, best_t), dev_truth)[2]
    p, r, f = pair_metrics(predict(sim, ~is_dev, best_t), truth_for(~is_dev))
    rows.append({"scorer": name, "thr_dev": best_t, "dev_F1": dev_f1, "test_P": p, "test_R": r, "test_F1": f})
res = pd.DataFrame(rows).round(3)
display(res)
res.set_index("scorer")[["test_P", "test_R", "test_F1"]].plot.bar(title="Abt-Buy, test"); plt.show()'''),

md("""### گام ۴: blocking — اول کاندیدها را کم کن
- مقایسه‌ی همه‌ی جفت‌ها در داده‌ی بزرگ شدنی نیست؛ فقط رکوردهایی که یک «کلید» مشترک دارند.
- دو کلید: کد مدل (مثل `pslx350h`) و توکن نادر."""),
code('''total_pairs = len(abt) * len(buy)

def candidates(key_fn):
    index = defaultdict(list)
    for rid, text in zip(buy.id, buy.name):
        for k in key_fn(text):
            index[k].append(int(rid))
    out = set()
    for rid, text in zip(abt.id, abt.name):
        for k in key_fn(text):
            out.update((int(rid), b) for b in index.get(k, ()))
    return out

dfreq = defaultdict(int)
for text in list(abt.name) + list(buy.name):
    for tok in set(normalize_name(text).split()):
        dfreq[tok] += 1

def rare_tokens(text):
    return {t for t in normalize_name(text).split() if len(t) >= 3 and dfreq[t] <= 20}

strategies = {"shared model code": candidates(model_codes), "shared rare token": candidates(rare_tokens)}
strategies["union of both"] = strategies["shared model code"] | strategies["shared rare token"]
rows = [{"strategy": n, "candidates": len(c), "reduction": 1 - len(c) / total_pairs,
         "pair_completeness": len(truth & c) / len(truth)} for n, c in strategies.items()]
print(f"all pairs: {total_pairs:,}")
display(pd.DataFrame(rows).round(4))
display(Image(filename=str(ROOT / "figures" / "ch03_blocking.png")))'''),

md("""### گام ۵: امتیاز فقط برای کاندیدها + جایزه‌ی کد مدل
- کسینوس TF-IDF؛ اگر کد مدل مشترک باشد ۵۰ امتیاز اضافه (شاهد بسیار قوی).
- نتیجه را با گام ۳ مقایسه کنید."""),
code('''cand = strategies["union of both"]
A, B = tfidf.transform(abt.n), tfidf.transform(buy.n)
a_pos = {int(i): k for k, i in enumerate(abt.id)}
b_pos = {int(i): k for k, i in enumerate(buy.id)}
a_codes = {int(i): model_codes(t) for i, t in zip(abt.id, abt.name)}
b_codes = {int(i): model_codes(t) for i, t in zip(buy.id, buy.name)}

cand_list = list(cand)
a_idx = np.array([a_pos[a] for a, _ in cand_list])
b_idx = np.array([b_pos[b] for _, b in cand_list])
cosine = np.asarray(A[a_idx].multiply(B[b_idx]).sum(axis=1)).ravel()   # all candidate pairs at once

best = {}   # abt id -> (score, buy id)
for (a, b), cos in zip(cand_list, cosine):
    s = 100 * float(cos)
    if a_codes[a] & b_codes[b]:
        s += 50
    if a not in best or s > best[a][0]:
        best[a] = (s, b)

dev_ids = {int(i) for i in abt.id[is_dev]}
test_ids = {int(i) for i in abt.id[~is_dev]}
pairs = lambda ids, t: {(a, b) for a, (s, b) in best.items() if a in ids and s >= t}
tf = lambda ids: {p for p in truth if p[0] in ids}
best_t = max(range(20, 150, 2), key=lambda t: pair_metrics(pairs(dev_ids, t), tf(dev_ids))[2])
p, r, f = pair_metrics(pairs(test_ids, best_t), tf(test_ids))
print(f"threshold(dev)={best_t}  test precision={p:.3f} recall={r:.3f} F1={f:.3f}")'''),

md("""### گام ۶: خوشه‌بندی همه‌ی رکوردها
- Abt و Buy را یک‌جا می‌ریزیم؛ truth = مؤلفه‌های همبند جفت‌های درست.
- ماتریس کسینوس ۲۱۷۳×۲۱۷۳ از TF-IDF."""),
code('''records = pd.concat([pd.DataFrame({"key": ["a%d" % i for i in abt.id], "name": abt.name}),
                     pd.DataFrame({"key": ["b%d" % i for i in buy.id], "name": buy.name})], ignore_index=True)
records["n"] = records.name.map(normalize_name)
N = len(records)
pos = {k: i for i, k in enumerate(records.key)}
rows_ = [pos["a%d" % a] for a, b in truth]; cols_ = [pos["b%d" % b] for a, b in truth]
g = coo_matrix((np.ones(len(rows_)), (rows_, cols_)), shape=(N, N))
n_true, true_label = connected_components(g, directed=False)
print(f"{N} records, {n_true} true entities")
X = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True).fit_transform(records.n)
sim = (X @ X.T).toarray()'''),

md("""### قانون veto برای کد مدل
- اگر هر دو رکورد کد مدل دارند ولی هیچ کدی مشترک نیست، محصول متفاوت است (مثل LN46A850 و LN46A860).
- شباهت این جفت‌ها را صفر می‌کنیم."""),
code('''codes = [model_codes(n) for n in records.name]
conflict = np.zeros((N, N), dtype=bool)
for i in range(N):
    if codes[i]:
        for j in range(N):
            conflict[i, j] = bool(codes[j]) and not (codes[i] & codes[j])
sim_veto = np.where(conflict, 0.0, sim)
print("vetoed pairs:", int(conflict.sum() // 2))'''),

md("""### مقایسه‌ی چهار روش خوشه‌بندی
- components یا average linkage، با و بدون veto، روی چند threshold.
- ببینید veto precision را چقدر بالا می‌برد."""),
code('''def cluster(similarity, t, method):
    if method == "components":
        return connected_components(coo_matrix(similarity >= t), directed=False)[1]
    dist = np.clip(1 - similarity, 0, None)  # rounding can give -1e-16; zero diagonal as in part C
    np.fill_diagonal(dist, 0)
    return AgglomerativeClustering(n_clusters=None, metric="precomputed", linkage="average",
                                   distance_threshold=1 - t).fit(dist).labels_

rows, best_c = [], None
for label, similarity, method in [("components, text only", sim, "components"),
                                  ("average link, text only", sim, "average"),
                                  ("components + code veto", sim_veto, "components"),
                                  ("average link + code veto", sim_veto, "average")]:
    for t in (0.3, 0.4, 0.5, 0.6, 0.7, 0.8):
        lab = cluster(similarity, t, method)
        p, r, f = cluster_pair_metrics(lab, true_label)
        rows.append({"method": label, "thr": t, "n_clusters": len(set(lab)), "precision": p, "recall": r, "F1": f})
        if label == "average link + code veto" and (best_c is None or f > best_c[0]):
            best_c = (f, t, lab)
res = pd.DataFrame(rows).round(3)
display(res)
res.pivot(index="thr", columns="method", values="F1").plot(marker="o", title="cluster pair F1"); plt.show()'''),

md("""### نام canonical
- medoid هر خوشه: عضوی که میانگین شباهتش با بقیه بیشترین است.
- چند خوشه‌ی ۳ تا ۴ عضوی."""),
code('''_, t_best, labels = best_c
print("best threshold for 'average link + code veto':", t_best)
records["cluster"] = labels
shown = 0
for cid, grp in records.groupby("cluster"):
    if 3 <= len(grp) <= 4 and shown < 3:
        idx = grp.index.to_numpy()
        medoid = idx[sim[np.ix_(idx, idx)].mean(axis=1).argmax()]
        print(f"\\ncluster {cid}: canonical = {records.name[medoid]!r}")
        for nm in grp.name:
            print("   -", nm)
        shown += 1'''),

md("""### 🎯 خودت امتحان کن
تمرین ۲ فصل: توضیحات (description) محصول را هم به نام اضافه کن؛ آیا F1 تطبیق TF-IDF بهتر می‌شود؟"""),
code('''# TODO: build text = name + " " + description (fillna("")), normalize_name, refit TfidfVectorizer, rerun the threshold search
text_a = abt.name + " " + abt.description.fillna("")
text_b = buy.name + " " + buy.description.fillna("")
# ta, tb = text_a.map(normalize_name), text_b.map(normalize_name)'''),

md("""### جمع‌بندی
- روی داده‌ی واقعی، scorer ساده کافی نیست: blocking برای مقیاس و کد مدل به‌عنوان شاهد قوی لازم است.
- veto برای کدهای متفاوت precision خوشه‌ها را بالا می‌برد.
- همیشه threshold روی dev، و canonical با medoid.

قسمت بعد: [تشخیص ناهنجاری، مبانی](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/15-anomaly-detection-basics.ipynb)"""),
]
build("notebooks/14-entity-resolution-abt-buy.ipynb", number="14", title="entity resolution روی Abt-Buy: blocking و خوشه‌بندی",
      chapter="فصل ۳، بخش‌های ۶ تا ۸|03-fuzzy-matching.html",
      goals=["مقایسه‌ی scorerها روی داده‌ی واقعی", "blocking و کد مدل", "خوشه‌بندی با veto و نام canonical"],
      packages=["rapidfuzz"], datasets=["abt-buy"], cells=cells)

import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
from nbkit import build, md, code

cells = [
md("""### مرحله ۰: ایمپورت‌ها
- هدف: یک ستون کثیف از نام‌ها را به گروه‌های «یک موجودیت» تبدیل کنیم و برای هر گروه یک نام canonical بگیریم."""),
code("""import numpy as np, pandas as pd
import matplotlib.pyplot as plt
from rapidfuzz import fuzz, process
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from sklearn.cluster import AgglomerativeClustering
from sklearn.feature_extraction.text import TfidfVectorizer
from ch03_common import build_benchmark, cluster_pair_metrics, normalize_fa"""),

md("""### گام ۱: ستونی که باید dedupe شود
- همه‌ی queryها یک ستون می‌شوند؛ نام‌های ناشناخته singleton هستند.
- برچسب حقیقی هر رکورد را برای ارزیابی نگه می‌داریم."""),
code('''dev, test = build_benchmark()

def records_of(split):
    q = split.queries
    label = np.where(q.entity >= 0, q.entity, 10_000 + q.qid)   # unique id per unknown name
    return q.text.tolist(), label

texts_dev, true_dev = records_of(dev)
texts_test, true_test = records_of(test)
print(f"test: {len(texts_test)} strings, {len(set(true_test))} real entities")'''),

md("""### گام ۲: ماتریس شباهت و روش خوشه‌بندی
- دو شباهت: کسینوس TF-IDF و `token_sort_ratio`.
- دو روش: connected components (زنجیره‌ای، ریسک ادغام اشتباه) و average linkage (سخت‌گیرتر)."""),
code('''def similarity(texts, kind, normalize):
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
                                   distance_threshold=1 - t).fit(dist).labels_'''),

md("""### گام ۳: مقایسه‌ی همه‌ی ترکیب‌ها
- threshold روی dev، گزارش روی test؛ معیار: precision/recall روی «جفت رکوردهای هم‌خوشه».
- به ستون `clusters` نگاه کنید: آیا نزدیک تعداد موجودیت‌های واقعی است؟"""),
code('''rows, best_overall = [], None
for kind in ("tfidf_cosine", "token_sort"):
    for normalize in (False, True):
        sim_dev, sim_test = similarity(texts_dev, kind, normalize), similarity(texts_test, kind, normalize)
        for method in ("components", "average"):
            grid = np.round(np.arange(0.3, 0.96, 0.05), 2)
            dev_f1, t = max((cluster_pair_metrics(cluster(sim_dev, t, method), true_dev)[2], t) for t in grid)
            lab = cluster(sim_test, t, method)
            p, r, f = cluster_pair_metrics(lab, true_test)
            rows.append({"similarity": kind, "text": "normalized" if normalize else "raw", "method": method,
                         "thr_dev": t, "dev_F1": dev_f1, "test_P": p, "test_R": r, "test_F1": f, "clusters": len(set(lab))})
            if method == "average" and normalize and (best_overall is None or dev_f1 > best_overall[0]):
                best_overall = (dev_f1, kind, t, lab)
res = pd.DataFrame(rows).round(3)
display(res)
res.assign(cfg=res.similarity + "/" + res.text + "/" + res.method).set_index("cfg").test_F1.plot.barh(title="test F1")
plt.show()'''),

md("""### گام ۴: نام canonical = medoid
- از هر خوشه عضوی را می‌گیریم که میانگین شباهتش با بقیه بیشترین است.
- چند خوشه‌ی ≥ ۳ عضوی را ببینید."""),
code('''_, kind, t, labels = best_overall
sim = similarity(texts_test, kind, True)
df = pd.DataFrame({"text": texts_test, "cluster": labels})
print(f"clusters from '{kind}' (average linkage, threshold {t})")
shown = 0
for cid, grp in df.groupby("cluster"):
    if len(grp) >= 3 and shown < 3:
        idx = grp.index.to_numpy()
        medoid = idx[sim[np.ix_(idx, idx)].mean(axis=1).argmax()]
        print(f"\\ncanonical = {df.text[medoid]}")
        for text in grp.text:
            print("    -", text)
        shown += 1'''),

md("""### 🎯 خودت امتحان کن
threshold را روی منحنی dev رسم کن: F1 خوشه‌بندی بر حسب threshold برای average linkage."""),
code('''sim_dev = similarity(texts_dev, "tfidf_cosine", True)
grid = np.round(np.arange(0.3, 0.96, 0.05), 2)
# TODO: compute cluster_pair_metrics(cluster(sim_dev, t, "average"), true_dev)[2] for t in grid and plt.plot it
f1s = []'''),

md("""### جمع‌بندی
- dedupe = شباهت + threshold + خوشه‌بندی؛ components سریع ولی زنجیره‌ای، average linkage محتاط‌تر.
- ارزیابی خوشه‌ها با جفت‌های هم‌خوشه (precision/recall/F1)، threshold فقط روی dev.
- نام canonical را با medoid بگیر.

قسمت بعد: [entity resolution روی Abt-Buy](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/14-entity-resolution-abt-buy.ipynb)"""),
]
build("notebooks/13-persian-dedupe.ipynb", number="13", title="dedupe و خوشه‌بندی نام‌های فارسی",
      chapter="فصل ۳، بخش ۵|03-fuzzy-matching.html",
      goals=["خوشه‌بندی یک ستون کثیف", "components در برابر average linkage", "انتخاب نام canonical با medoid"],
      packages=["rapidfuzz"], datasets=["arman-ner"], cells=cells)

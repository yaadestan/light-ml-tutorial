import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
from nbkit import build, md, code

cells = [
md("""### مرحله ۰: ایمپورت‌ها
- `rapidfuzz` برای معیارهای شباهت سریع؛ کمکی‌های فصل از `ch03_common`."""),
code("""from collections import Counter
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
from IPython.display import SVG, display
from rapidfuzz import fuzz, process
from rapidfuzz.distance import Levenshtein
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from ch03_common import ZWNJ, build_benchmark, normalize_fa, pair_metrics, to_arabic_keyboard"""),

md("""### شهود: چرا `==` کافی نیست؟
- یک شرکت با چند املا، ترتیب کلمه و غلط تایپی نوشته می‌شود.
- خط لوله: normalize ← score ← threshold ← (blocking) ← cluster."""),
code('''display(SVG(filename=str(ROOT / "figures" / "ch03_pipeline.svg")))'''),

md("""### گام ۱: معیارهای RapidFuzz روی سه تغییر
- هر ردیف یک نام را با اسم اصلی مقایسه می‌کند؛ نمره ۰ تا ۱۰۰.
- `ratio` به ترتیب حساس است، `token_sort`/`token_set` نه؛ «شرکت ملی گاز» باید پایین بماند."""),
code('''master = "شرکت ملی نفت ایران"
variants = {"reordered words": "ملی نفت ایران شرکت",
            "one word dropped": "شرکت نفت ایران",
            "different company": "شرکت ملی گاز ایران"}
scorers = {"ratio": fuzz.ratio, "token_sort": fuzz.token_sort_ratio, "token_set": fuzz.token_set_ratio,
           "partial": fuzz.partial_ratio, "WRatio": fuzz.WRatio}
tbl = pd.DataFrame({lab: {n: fn(master, t) for n, fn in scorers.items()} for lab, t in variants.items()}).T.round(1)
display(tbl)
tbl.plot.bar(title="scorers on three variants", ylim=(0, 105)); plt.legend(ncol=5, fontsize=8); plt.show()'''),

md("""### گام ۲: فاصله‌ی ویرایش
- حداقل تعداد ویرایش تک‌حرفی برای تبدیل یک رشته به دیگری.
- «تهران» و «طهران» یک حرف فاصله دارند."""),
code('''print("Levenshtein =", Levenshtein.distance("تهران", "طهران"))
print("normalized similarity =", round(Levenshtein.normalized_similarity("تهران", "طهران"), 3))
display(SVG(filename=str(ROOT / "figures" / "ch03_edit_distance.svg")))'''),

md("""### گام ۳: اول نرمال‌سازی
- حروف صفحه‌کلید عربی و نیم‌فاصله شرکت یکسان را «متفاوت» نشان می‌دهد.
- نمره قبل و بعد از `normalize_fa` را مقایسه کنید."""),
code('''a = "نورس" + ZWNJ + "هیدرو کرمان"
b = to_arabic_keyboard(a).replace(ZWNJ, "")
print("raw       :", round(fuzz.ratio(a, b), 1))
print("normalized:", round(fuzz.ratio(normalize_fa(a), normalize_fa(b)), 1))'''),

md("""### گام ۴: Jaccard روی 3-gramهای حرفی
- اشتراک ÷ اجتماع مجموعه‌ی n-gramها.
- غلط تایپی بالا، نام نامرتبط نزدیک صفر."""),
code('''def trigrams(s):
    s = f" {s} "
    return {s[i:i + 3] for i in range(len(s) - 2)}

def jaccard(x, y):
    gx, gy = trigrams(x), trigrams(y)
    return len(gx & gy) / len(gx | gy) if gx | gy else 0.0  # two empty strings share nothing

print("typo     :", round(jaccard("شرکت بازرگانی کاوه", "شرکت بازرگانی کاو"), 3))
print("different:", round(jaccard("شرکت بازرگانی کاوه", "سازمان حمل و نقل"), 3))'''),

md("""### گام ۵: کسینوس TF-IDF و `extractOne`
- TF-IDF به n-gramهای نادر وزن بیشتر می‌دهد.
- `process.extractOne` بهترین کاندید را می‌دهد؛ `score_cutoff` پاسخ ضعیف را `None` می‌کند."""),
code('''names = ["شرکت بازرگانی کاوه", "بازرگانی کاوه", "شرکت حمل و نقل البرز"]
m = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 4)).fit(names).transform(names)
print("cosine(0,1) =", round(float((m[0] @ m[1].T).toarray()[0, 0]), 3),
      "| cosine(0,2) =", round(float((m[0] @ m[2].T).toarray()[0, 0]), 3))

choices = ["شرکت بازرگانی کاوه", "شرکت حمل و نقل البرز", "سازمان بنادر و کشتیرانی"]
query = to_arabic_keyboard("بازرگانی کاوه")
print(process.extractOne(query, choices, processor=normalize_fa))
print("cutoff=99 ->", process.extractOne(query, choices, processor=normalize_fa, score_cutoff=99))'''),

md("""### بخش benchmark فارسی: ساخت داده با truth دقیق
- از نام‌های واقعی (ArmanPersoNER) فهرست master می‌سازیم و نسخه‌های خراب‌شده تولید می‌کنیم.
- بخشی از query‌ها عمداً در فهرست نیستند: نباید وصل شوند."""),
code('''dev, test = build_benchmark()
for name, sp in (("dev", dev), ("test", test)):
    print(f"{name}: master {len(sp.master)}, queries {len(sp.queries)} "
          f"({int((sp.queries.entity < 0).sum())} not in list), true pairs {len(sp.truth)}")
damage = Counter(o for ops in test.queries.ops for o in ops)
pd.Series(damage).sort_values().plot.barh(title="how queries were damaged (test)"); plt.show()
e = int(test.queries.entity[test.queries.entity >= 0].iloc[0])
print("master:", test.master.name[e])
for text, ops in zip(test.queries.text[test.queries.entity == e], test.queries.ops[test.queries.entity == e]):
    print("  variant:", text, ops)'''),

md("""### ماتریس شباهت برای هر scorer
- ماتریس query × master با نمره ۰ تا ۱۰۰؛ ۶ scorer، خام و نرمال‌شده.
- `process.cdist` کار را موازی انجام می‌دهد."""),
code('''def similarity_matrices(split, normalize):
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
    tfidf = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True).fit(q + m)
    sims["tfidf_char_cosine"] = 100 * (tfidf.transform(q) @ tfidf.transform(m).T).toarray()
    return sims

def predicted_pairs(sim, threshold):
    """Link each query to its best master name only if the score reaches the threshold."""
    best, score = sim.argmax(axis=1), sim.max(axis=1)
    return {(int(q), int(best[q])) for q in np.flatnonzero(score >= threshold)}'''),

md("""### threshold روی dev، گزارش روی test
- برای هر scorer بهترین threshold را روی dev پیدا می‌کنیم؛ test فقط برای گزارش.
- ستون‌ها را مقایسه کنید: نرمال‌سازی چقدر F1 را بالا می‌برد؟"""),
code('''results, rows = {}, []
for normalize in (False, True):
    sims_dev, sims_test = similarity_matrices(dev, normalize), similarity_matrices(test, normalize)
    for name in sims_dev:
        best_t = max(range(5, 101), key=lambda t: pair_metrics(predicted_pairs(sims_dev[name], t), dev.truth)[2])
        dev_f1 = pair_metrics(predicted_pairs(sims_dev[name], best_t), dev.truth)[2]
        p, r, f = pair_metrics(predicted_pairs(sims_test[name], best_t), test.truth)
        rows.append({"scorer": name, "text": "normalized" if normalize else "raw", "thr_dev": best_t,
                     "dev_F1": dev_f1, "test_P": p, "test_R": r, "test_F1": f})
        results[(name, normalize)] = (dev_f1, best_t, sims_test[name])
res = pd.DataFrame(rows).round(3)
display(res)
res.pivot(index="scorer", columns="text", values="test_F1").plot.bar(title="test F1", ylim=(0, 1)); plt.show()'''),

md("""### تحلیل خطا برای بهترینِ dev
- recall به تفکیک نوع خرابی: کدام آسیب سخت‌تر است؟
- چند لینک غلط را بخوانید."""),
code('''(name, normalize), (_, thr, sim) = max(results.items(), key=lambda kv: kv[1][0])
pred = predicted_pairs(sim, thr)
print(f"best on dev: {name}, normalized={normalize}, threshold={thr}")
truth_q = {a for a, _ in test.truth}
rec = {}
for op in ["arabic_keys", "zwnj", "digits", "reorder", "drop_word", "add_prefix", "typo"]:
    qs = {q for q, ops in zip(test.queries.qid, test.queries.ops) if op in ops and q in truth_q}
    rec[op] = sum((q, e) in pred for q, e in test.truth if q in qs) / len(qs)
pd.Series(rec).sort_values().plot.barh(title="recall by damage type (test)"); plt.show()

unknown = set(test.queries.qid[test.queries.entity < 0])
print(f"unknown queries wrongly linked: {sum(q in unknown for q, _ in pred)} of {len(unknown)}")
wrong = [(q, e) for q, e in sorted(pred) if q not in unknown and (q, e) not in test.truth]
for q, e in wrong[:3]:
    print("query :", test.queries.text[q], "\\nlinked:", test.master.name[e], "| should be:", test.master.name[int(test.queries.entity[q])], "\\n")'''),

md("""### 🎯 خودت امتحان کن
تمرین ۱ فصل: کلمه‌ی عمومی «شرکت» را قبل از تطبیق حذف کن و recall نوع `add_prefix` را مقایسه کن."""),
code('''def drop_generic(text):
    return " ".join(w for w in normalize_fa(text).split(" ") if w != "شرکت")

# TODO: rebuild the token_sort_ratio matrices with prep=drop_generic, choose the threshold on dev, report test F1
print(drop_generic("شرکت بازرگانی کاوه"))'''),

md("""### جمع‌بندی
- قبل از هر معیار، normalize؛ بعد معیاری که به نوع خرابی مناسب است (token برای جابه‌جایی، char n-gram برای غلط تایپی).
- threshold روی dev و گزارش روی test؛ query خارج از فهرست باید وصل نشود.
- benchmark ساختگی با truth دقیق به ما اجازه‌ی تحلیل خطا به تفکیک نوع خرابی را می‌دهد.

قسمت بعد: [dedupe نام‌های فارسی](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/13-persian-dedupe.ipynb)"""),
]
build("notebooks/12-string-similarity.ipynb", number="12", title="شباهت رشته‌ها و تطبیق فازی نام‌های فارسی",
      chapter="فصل ۳، بخش‌های ۱ تا ۴|03-fuzzy-matching.html",
      goals=["معیارهای ratio، token، edit distance، Jaccard و TF-IDF", "benchmark فارسی با truth دقیق", "انتخاب threshold و تحلیل خطا"],
      packages=["rapidfuzz"], datasets=["arman-ner"], cells=cells)

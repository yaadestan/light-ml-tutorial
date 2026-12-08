import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
from nbkit import build, md, code

NEXT = "https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/p1-messy-data.ipynb"

cells = [
md("""### سؤال این قسمت
- چه وقت مدل سبک کافی نیست؟ جواب را با **اندازه‌گیری** می‌دهیم، نه سلیقه.
- آزمایش: همان عنوان‌های خبری فصل ۲، ده کلاس، سه مدل، همان test.
- توجه: بار اول داده‌ی PnSummary حدود ۹۰ مگابایت دانلود می‌شود، و اجرای کل نوت‌بوک چند دقیقه طول می‌کشد (مدل‌های B و C کندترند)."""),

md("""### گام ۱: داده‌ی تمیز
- مثل فصل ۲: نرمال‌سازی، حذف تکراری‌ها، حذف عنوان‌های test که در train هم هستند.
- baseline اکثریت را ببین؛ هر مدل باید از آن بهتر باشد."""),
code("""import pickle, time
import numpy as np
import pandas as pd
from sklearn.decomposition import TruncatedSVD
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression, SGDClassifier
from sklearn.metrics import accuracy_score, f1_score
from sklearn.pipeline import FeatureUnion, make_pipeline
from ch02_common import SEED, hashed_features, load_news, normalize_fa

news = load_news()
train, test = news["train"], news["test"]
for d in (train, test):
    d["norm"] = d.title.map(normalize_fa)
train = train.drop_duplicates("norm")
test = test[~test.norm.isin(set(train.norm))].reset_index(drop=True)
print("train / test titles:", len(train), "/", len(test), "| classes:", train.y.nunique())
majority = train.y.value_counts().idxmax()
print(f"majority baseline accuracy on test: {(test.y == majority).mean():.3f}")
train[["title", "y"]].head()"""),

md("""### گام ۲: سه مدل، یک تابع ارزیابی
- A: n-gram هش‌شده + مدل خطی (مدل سبک).
- B: TF-IDF ← SVD با ۲۰۰ بعد ← رگرسیون لجستیک.
- C: همان ۲۰۰ عدد ← gradient boosting.
- B و C ویژگی یکسان دارند، A و B هر دو خطی‌اند: تفاوت «نوع مدل» را از «نوع ویژگی» جدا می‌کنیم."""),
code("""def tfidf_union():
    return FeatureUnion([
        ("word", TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True)),
        ("char", TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), min_df=3,
                                 max_features=300_000, sublinear_tf=True)),
    ])

candidates = {
    "A hashed + SGD (linear)": make_pipeline(
        hashed_features(2**18),
        SGDClassifier(loss="log_loss", alpha=1e-6, max_iter=20, tol=None, random_state=SEED)),
    "B tfidf+SVD + logreg": make_pipeline(
        tfidf_union(), TruncatedSVD(200, random_state=SEED), LogisticRegression(max_iter=1000, random_state=SEED)),
    "C tfidf+SVD + HistGB": make_pipeline(
        tfidf_union(), TruncatedSVD(200, random_state=SEED), HistGradientBoostingClassifier(max_iter=200, random_state=SEED)),
}
results = []

def evaluate(name):
    model = candidates[name]
    t0 = time.perf_counter(); model.fit(train.norm, train.y); fit_s = time.perf_counter() - t0
    t0 = time.perf_counter(); pred = model.predict(test.norm)
    pred_ms = (time.perf_counter() - t0) / len(test) * 1e6  # ms per 1000 titles (features included)
    results.append({"model": name, "acc": round(accuracy_score(test.y, pred), 3),
                    "macro_f1": round(f1_score(test.y, pred, average="macro"), 3), "fit_s": round(fit_s, 1),
                    "pred_ms_per_1k": round(pred_ms, 1), "pickle_MB": round(len(pickle.dumps(model)) / 1e6, 1)})
    return pd.DataFrame(results)"""),

md("""### گام ۳: مدل A
- حدود نیم دقیقه. این عدد، خط مبنای ماست."""),
code("""evaluate("A hashed + SGD (linear)")"""),

md("""### گام ۴: مدل B (حدود یک دقیقه)
- همان ویژگی‌های C ولی مدل خطی.
- ببین: دقت از A پایین‌تر آمد، با اینکه «پیچیده‌تر» است."""),
code("""evaluate("B tfidf+SVD + logreg")"""),

md("""### گام ۵: مدل C (حدود دو دقیقه)
- همان ۲۰۰ عدد، اما درخت‌ها.
- مقایسه‌ی B و C: درخت چقدر کمک کرد؟ مقایسه‌ی A و B: ویژگی چقدر مهم بود؟"""),
code("""table = evaluate("C tfidf+SVD + HistGB")
table"""),

md("""### گام ۶: این اعداد چه می‌گویند؟
- مدل سنگین‌تر بهتر نشد: فشرده‌سازی با SVD اطلاعات n-gramهای نادر را از دست داد.
- هزینه: زمان آموزش و اندازه‌ی مدل چند برابر.
- تغییر **ویژگی** بیشتر از تغییر **مدل** اثر داشت."""),
code("""import matplotlib.pyplot as plt
fig, ax = plt.subplots(1, 3, figsize=(11, 3))
for a, col, ttl in zip(ax, ["macro_f1", "fit_s", "pickle_MB"], ["macro-F1 (higher better)", "fit seconds", "pickle MB"]):
    a.bar([n[0] for n in table.model], table[col], color=["#1f77b4", "#aaaaaa", "#aaaaaa"])
    a.set_title(ttl)
plt.tight_layout(); plt.show()"""),

md("""### گام ۷: مدل A چقدر کوچک می‌شود؟
- فقط وزن‌های غیرصفر را با اندیس نگه دار (۸ بایت برای هر وزن)."""),
code("""lin = candidates["A hashed + SGD (linear)"][-1]
nnz = int(np.count_nonzero(lin.coef_))
print(f"dense weights {lin.coef_.size:,}, non-zero {nnz:,}, sparse estimate {nnz * 8 / 1e6:.1f} MB")"""),

md("""🎯 **خودت امتحان کن: منحنی یادگیری**
- مدل A را با ۲ هزار، ۱۰ هزار، ۴۰ هزار و همه‌ی داده بساز. آیا داده‌ی بیشتر هنوز کمک می‌کند؟
- نیمه‌پر است: ادامه‌اش با خودت."""),
code("""def light_model():
    return make_pipeline(hashed_features(2**18),
                         SGDClassifier(loss="log_loss", alpha=1e-6, max_iter=20, tol=None, random_state=SEED))

for n in (2_000, 10_000):  # TODO: add 40_000 and len(train)
    sub = train.sample(n=n, random_state=SEED)
    m = light_model().fit(sub.norm, sub.y)
    print(f"{n:>6d} titles: macro-F1 = {f1_score(test.y, m.predict(test.norm), average='macro'):.3f}")"""),

md("""### گام ۸: درخت‌ها کجا می‌درخشند؟ داده‌ی جدولی
- Telco churn: همان پیش‌پردازش، فقط مدل فرق دارد.
- اینجا gradient boosting معمولاً رقیب جدی است، برخلاف متن."""),
code("""from sklearn.metrics import brier_score_loss, roc_auc_score
from ch08_data import load_telco, make_preprocessor, split_three

X, y = load_telco()
X_train, X_cal, X_test, y_train, y_cal, y_test = split_three(X, y)
rows = []
for name, clf in [("logistic regression", LogisticRegression(max_iter=1000)),
                  ("HistGradientBoosting", HistGradientBoostingClassifier(random_state=SEED))]:
    pipe = make_pipeline(make_preprocessor(X), clf).fit(X_train, y_train)
    p = pipe.predict_proba(X_test)[:, 1]
    rows.append({"model": name, "roc_auc": round(roc_auc_score(y_test, p), 4), "brier": round(brier_score_loss(y_test, p), 4)})
pd.DataFrame(rows)"""),

md("""### گام ۹: تأخیر یک عنوان و ارزش پولی
- API یک عنوان را جواب می‌دهد، نه batch.
- ارزش پولی: آیا بهبود `۲٪` دقت مدل بزرگ‌تر را توجیه می‌کند؟ (اعداد فرضی)."""),
code("""model = light_model().fit(train.norm, train.y)
one, runs = test.norm.iloc[0], 200
t0 = time.perf_counter()
for _ in range(runs):
    model.predict([one])
print(f"single-title predict: {(time.perf_counter() - t0) / runs * 1000:.2f} ms")

titles_per_month, gain, cost_per_error = 1_000_000, 0.02, 0.01  # invented numbers
print(f"+{gain:.0%} accuracy saves {titles_per_month * gain * cost_per_error:,.0f} per month")"""),

md("""🎯 **خودت امتحان کن**
- فصل را با اعداد خودت پر کن: فاصله‌ی واقعی، ارزش پولی، داده، بودجه، توان نگهداری.
- اعداد گام قبل را عوض کن: از چه هزینه‌ی خطایی به بعد مدل بزرگ‌تر می‌ارزد؟"""),
code("""# TODO: change cost_per_error and monthly volume; find the break-even for a model that costs X per month
"""),

md("""### جمع‌بندی
- هر پله‌ی بالاتر یک فرضیه است: روی همان test و همان معیار با پله‌ی قبل مقایسه کن.
- اول ویژگی و داده را بررسی کن؛ بعد مدل را عوض کن. مدل سبک شکست نیست، نقطه‌ی شروع است.
- پایان بخش اصلی دوره؛ **قسمت بعد:** پروژه‌ی عملی، داده‌ی کثیف.

[قسمت بعد: پروژه‌ی داده‌ی کثیف](""" + NEXT + ")"),
]

build("notebooks/30-when-light-is-enough.ipynb", number="30", title="کِی مدل سبک کافی است؟",
      chapter="فصل 11، همه‌ی بخش‌ها|11-what-next.html",
      goals=["مقایسه‌ی منصفانه‌ی مدل سبک با دو مدل سنگین‌تر", "جایی که درخت‌ها می‌درخشند", "چک‌لیست تصمیم برای فراتر رفتن"],
      packages=[], datasets=["pn-summary", "telco-churn"], cells=cells)

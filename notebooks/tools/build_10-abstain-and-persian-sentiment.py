import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
from nbkit import build, md, code

cells = [
md("""### مرحله ۰: ایمپورت‌ها و آماده‌سازی داده‌ی خبر
- همان تقسیم و پاک‌سازی نشتِ قسمت قبل را دوباره می‌سازیم.
- مدل انتخاب‌شده: `alpha=1e-6` (قبلاً روی dev انتخاب شده)."""),
code("""import numpy as np, pandas as pd
import matplotlib.pyplot as plt
from sklearn.linear_model import SGDClassifier, LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, f1_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from ch02_common import SEED, hashed_features, load_dksf, load_news, normalize_fa

ALPHA = 1e-6
news = load_news()
train, dev, test = news["train"], news["dev"], news["test"]
for df in (train, dev, test):
    df["norm"] = df.title.map(normalize_fa)
train = train.drop_duplicates("norm")
in_train = set(train.norm)
dev = dev[~dev.norm.isin(in_train)].drop_duplicates("norm").reset_index(drop=True)
test = test[~test.norm.isin(in_train | set(dev.norm))].drop_duplicates("norm").reset_index(drop=True)
print(len(train), len(dev), len(test))"""),

md("""### آموزش مدل و تابع «پاسخ + اطمینان»
- `predict_proba` بزرگ‌ترین احتمال را می‌دهد؛ آن را «اطمینان» می‌گیریم.
- خروجی: کلاس، اطمینان، و درست/غلط بودن."""),
code('''model = make_pipeline(
    hashed_features(2**18),
    SGDClassifier(loss="log_loss", alpha=ALPHA, max_iter=20, tol=None, random_state=SEED),
).fit(train.norm, train.y)

def answers(df):
    proba = model.predict_proba(df.norm)
    top_class = model.classes_[proba.argmax(axis=1)]
    return top_class, proba.max(axis=1), top_class == df.y.to_numpy()

_, conf_dev, ok_dev = answers(dev)'''),

md("""### گام ۱: انتخاب threshold روی dev
- کمترین آستانه‌ای که دقتِ پاسخ‌های داده‌شده ≥ ۸۵٪ شود.
- اصل: threshold روی dev، گزارش فقط یک بار روی test."""),
code('''TARGET = 0.85
grid = np.round(np.arange(0.30, 0.99, 0.01), 2)
t_star = next((float(t) for t in grid if (conf_dev >= t).any() and ok_dev[conf_dev >= t].mean() >= TARGET), None)
if t_star is None:  # no threshold on the grid reaches the target: stop with a clear message
    raise SystemExit(f"no threshold in the grid gives accuracy >= {TARGET} on dev; lower TARGET or improve the model")
print(f"threshold chosen on dev for accuracy >= {TARGET}: {t_star:.2f}")'''),

md("""### گام ۲: گزارش روی test
- هرچه آستانه بالاتر، coverage کمتر و دقتِ پاسخ‌ها بیشتر؛ بقیه به انسان می‌رود.
- منحنی coverage-accuracy را ببینید."""),
code('''pred_test, conf_test, ok_test = answers(test)
print(f"TEST accuracy without abstaining: {ok_test.mean():.3f} "
      f"(majority baseline {(test.y == train.y.value_counts().idxmax()).mean():.3f})")
rows = []
for t in (0.0, 0.4, 0.5, 0.6, t_star, 0.8):
    keep = conf_test >= t
    rows.append({"threshold": round(t, 2), "coverage": keep.mean(), "accuracy_answered": ok_test[keep].mean(),
                 "sent_to_human": int((~keep).sum())})
display(pd.DataFrame(rows).round(3))

ts = np.linspace(0, 0.95, 40)
plt.plot([(conf_test >= t).mean() for t in ts], [ok_test[conf_test >= t].mean() for t in ts])
plt.xlabel("coverage"); plt.ylabel("accuracy on answered"); plt.title("abstain trade-off (test)"); plt.grid(alpha=.3)
plt.show()'''),

md("""### کدام کلاس‌ها بیشتر abstain می‌شوند؟
- گزارش per-class فقط روی پاسخ‌های داده‌شده.
- کلاس‌های مبهم بیشتر به انسان می‌روند."""),
code('''keep = conf_test >= t_star
print(classification_report(test.y[keep], pred_test[keep], digits=3, zero_division=0))
share = pd.DataFrame({"y": test.y, "answered": keep}).groupby("y").answered.mean().sort_values()
share.plot.barh(title="share of titles answered, per true class"); plt.show()'''),

md("""### عنوان‌هایی که مدل جواب نمی‌دهد
- چند نمونه از عنوان‌های ردشده؛ واقعاً مبهم‌اند.
- `other` یک کلاس واقعی است، نه همان abstain."""),
code('''rng = np.random.default_rng(SEED)
refused = np.flatnonzero(~keep)
for i in rng.choice(refused, 5, replace=False):
    print(f"{test.category[i]} -> {pred_test[i]} ({conf_test[i]:.2f}) | {test.title[i]}")
print(f"\\nanswered 'other': {(pred_test == 'other').mean():.3f} (true share {(test.y == 'other').mean():.3f})")'''),

md("""### ورودی خارج از دامنه
- نظر کوتاه کاربران خبر نیست؛ قاعده‌ی abstain خوب باید بیشترشان را رد کند.
- اطمینان خبر را با نظرها مقایسه کنید."""),
code('''reviews = pd.concat(load_dksf(), ignore_index=True).text
reviews = reviews[reviews.str.len().between(20, 60)].drop_duplicates().sample(2000, random_state=SEED)
conf_reviews = model.predict_proba(reviews.map(normalize_fa)).max(axis=1)
print(f"reviews answered at {t_star:.2f}: {(conf_reviews >= t_star).mean():.3f} (news titles: {keep.mean():.3f})")
plt.hist(conf_test, bins=30, alpha=.6, label="news", density=True)
plt.hist(conf_reviews, bins=30, alpha=.6, label="reviews (out of scope)", density=True)
plt.axvline(t_star, color="k", ls="--"); plt.legend(); plt.xlabel("confidence"); plt.show()'''),

md("""### بخش دوم: نظرهای دیجی‌کالا و اسنپ‌فود
- نرمال‌سازی چه می‌کند: ی/ک عربی، نیم‌فاصله، رقم فارسی، کشیده.
- split رسمی داده یک دام دارد؛ همین را بررسی می‌کنیم."""),
code('''NAMES = ["negative", "positive", "neutral"]
demo = "كتاب‌هاي ۱۲۳ جـالب"
print("before:", repr(demo)); print("after :", repr(normalize_fa(demo)))

official_train, official_test = load_dksf()
print("official split:", len(official_train), "train /", len(official_test), "test")
norm_train = set(official_train.text.map(normalize_fa))
dup_mask = official_test.text.map(normalize_fa).isin(norm_train)
print("test rows also in train:", int(dup_mask.sum()), "of", len(official_test))
print("  among neutral test rows:", int(dup_mask[official_test.label == 2].sum()), "of", int((official_test.label == 2).sum()))'''),

md("""### ساخت pool تمیز و split خودمان
- ادغام، نرمال‌سازی، حذف تکراری و متن‌هایی که برچسب متناقض دارند.
- split سه‌تکه: train / validation / test."""),
code('''pool = pd.concat([official_train, official_test], ignore_index=True)
pool["norm"] = pool.text.map(normalize_fa)
n_before = len(pool)
conflicting = pool.groupby("norm").label.nunique().loc[lambda s: s > 1].index
pool = pool[~pool.norm.isin(conflicting)].drop_duplicates("norm").reset_index(drop=True)
print(f"pool: {n_before} -> {len(pool)} (removed {len(conflicting)} conflicting texts)")

rest, test_s = train_test_split(pool, test_size=0.2, stratify=pool.label, random_state=SEED)
train_s, val_s = train_test_split(rest, test_size=0.25, stratify=rest.label, random_state=SEED)
print("train/val/test:", len(train_s), len(val_s), len(test_s))'''),

md("""### مدل خام در برابر نرمال‌شده
- دو مدل یکسان؛ فقط ورودی فرق دارد.
- ردیف دوم: همان نظرها با ی/ک عربی. نرمال‌سازی اینجا نجات‌دهنده است."""),
code('''def fit(col):
    m = make_pipeline(hashed_features(2**18), LogisticRegression(C=5, max_iter=300))
    return m.fit(train_s[col], train_s.label)

raw_model, norm_model = fit("text"), fit("norm")
mf1 = lambda m, x, y: f1_score(y, m.predict(x), average="macro")
arabic_typed = test_s.text.str.replace("ی", "ي").str.replace("ک", "ك")
res = pd.DataFrame({"raw-model": [mf1(raw_model, test_s.text, test_s.label), mf1(raw_model, arabic_typed, test_s.label)],
                    "normalized-model": [mf1(norm_model, test_s.norm, test_s.label),
                                         mf1(norm_model, arabic_typed.map(normalize_fa), test_s.label)]},
                   index=["clean test", "Arabic yeh/kaf"]).round(3)
display(res); res.plot.bar(title="macro-F1", ylim=(0, 0.8)); plt.show()'''),

md("""### گزارش کلاس‌ها
- کلاس neutral معمولاً سخت‌ترین است (کم‌تعداد و مبهم)."""),
code('''proba = norm_model.predict_proba(test_s.norm)
pred = norm_model.classes_[proba.argmax(axis=1)]
print(classification_report(test_s.label, pred, target_names=NAMES, digits=3))'''),

md("""### abstain روی احساس
- threshold روی validation با هدف دقت ≥ ۹۰٪ روی پاسخ‌های داده‌شده.
- جدول test را ببینید: coverage چقدر می‌ماند؟"""),
code('''pv = norm_model.predict_proba(val_s.norm)
top_v, ok_v = pv.max(axis=1), norm_model.classes_[pv.argmax(axis=1)] == val_s.label.to_numpy()
t_s = next(t for t in np.round(np.arange(0.4, 1.0, 0.01), 2) if (top_v >= t).any() and ok_v[top_v >= t].mean() >= 0.90)
print(f"threshold chosen on validation: {t_s:.2f}")
top = proba.max(axis=1)
rows = []
for t in (0.0, 0.5, 0.7, round(float(t_s), 2), 0.9):
    k = top >= t
    rows.append({"threshold": t, "coverage": k.mean(), "accuracy": (pred[k] == test_s.label.to_numpy()[k]).mean()})
display(pd.DataFrame(rows).round(3))'''),

md("""### امتحان با جمله‌های کوتاه
- هش برگشت‌پذیر نیست، پس مدل را با چند جمله می‌سنجیم.
- به عبارت مبهم («بد نبود ولی معمولی») نگاه کنید."""),
code('''for phrase in ["عالی بود", "افتضاح بود", "بد نبود ولی معمولی", "تحویل دیر شد"]:
    p = norm_model.predict_proba([normalize_fa(phrase)])[0]
    print(f"{phrase!r:28} ->", {n: round(float(x), 2) for n, x in zip(NAMES, p)})'''),

md("""### 🎯 خودت امتحان کن
تمرین ۳ فصل: نیم‌فاصله را به‌جای فاصله حذف کن (`normalize_fa(s.replace(ZWNJ, ""))`) و macro-F1 نظرها را مقایسه کن."""),
code('''from ch02_common import ZWNJ
# TODO: train the same pipeline with ZWNJ removed instead of replaced by a space; compare macro-F1
variant = lambda s: normalize_fa(s.replace(ZWNJ, ""))
# m = make_pipeline(hashed_features(2**18), LogisticRegression(C=5, max_iter=300)).fit(train_s.text.map(variant), train_s.label)'''),

md("""### جمع‌بندی
- مدل باید بتواند «نمی‌دانم» بگوید: threshold روی dev، coverage در برابر دقت.
- split رسمی ممکن است نشت داشته باشد؛ همیشه تکراری‌ها و برچسب‌های متناقض را بررسی کن.
- نرمال‌سازی فارسی در برابر ورودی صفحه‌کلید عربی ضروری است.

قسمت بعد: [SMS اسپم، threshold و بازبینی انسانی](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/11-sms-spam-threshold.ipynb)"""),
]
build("notebooks/10-abstain-and-persian-sentiment.ipynb", number="10", title="abstain و تحلیل احساس فارسی",
      chapter="فصل ۲، بخش‌های ۴ و ۵|02-text-classification.html",
      goals=["threshold و پاسخ «نمی‌دانم» برای خبر", "دام split رسمی در نظرهای فارسی", "نرمال‌سازی و abstain روی احساس"],
      packages=[], datasets=["pn-summary", "dksf-sentiment"], cells=cells)

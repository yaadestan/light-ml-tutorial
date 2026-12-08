import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
from nbkit import build, md, code

SHOW = '''from IPython.display import SVG, display
display(SVG(filename=str(ROOT / "figures" / "%s")))'''

cells = [
md("""### مرحله ۰: ایمپورت‌ها
- کمکی‌های فصل ۲ از `ch02_common` می‌آیند: نرمال‌سازی فارسی، لودر داده، و pipeline هش‌شده.
- همه چیز همان کدی است که در فصل نوشته‌ایم."""),
code("""import math, time
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
from sklearn.feature_extraction.text import CountVectorizer, HashingVectorizer
from sklearn.utils import murmurhash3_32
from ch02_common import ZWNJ, normalize_fa, to_arabic_keyboard"""),

md("""### شهود: pipeline کل فصل
- متن ← نرمال‌سازی ← n-gram ← هش ← مدل خطی ← احتمال.
- هر قسمت این فصل یکی از این جعبه‌ها را باز می‌کند."""),
code(SHOW % "ch02_pipeline.svg"),

md("""### گام ۱: n-gramهای حرفی یک کلمه
- `char_wb` هر کلمه را با فاصله دو طرف می‌پوشاند و تکه‌های ۳ حرفی می‌سازد.
- به `_` (فاصله) در خروجی دقت کنید: نشانه‌ی مرز کلمه است."""),
code('''def char_grams(text, n=3):
    cv = CountVectorizer(analyzer="char_wb", ngram_range=(n, n), lowercase=False)
    cv.fit([text])
    return sorted(cv.get_feature_names_out())

print([g.replace(" ", "_") for g in char_grams("کتاب")])'''),

md("""### گام ۲: چرا n-gram حرفی کار می‌کند؟
- شکل‌های مختلف یک کلمه تکه‌های مشترک دارند؛ Jaccard سهم اشتراک را می‌سنجد.
- `کتاب` و `کتاب‌ها` زیاد شبیه‌اند، `کتاب` و `دفتر` تقریباً هیچ."""),
code('''def jaccard(a, b):
    return len(a & b) / len(a | b)

pairs = [("کتاب", "کتاب" + ZWNJ + "ها"), ("کتاب", "کتابی"), ("کتاب", "دفتر")]
rows = [(a, b, round(jaccard(set(char_grams(a)), set(char_grams(b))), 2)) for a, b in pairs]
df = pd.DataFrame(rows, columns=["a", "b", "jaccard"])
display(df)
df.plot.barh(x="b", y="jaccard", legend=False, title="3-gram overlap with 'kitab'")
plt.show()'''),
code(SHOW % "ch02_ngram_overlap.svg"),

md("""### گام ۳: نیم‌فاصله و املاهای مختلف
- یک کلمه‌ی واحد با نیم‌فاصله، برای regex `\\w+` دو تکه می‌شود.
- صفحه‌کلید عربی همان متن را با بایت‌های دیگر می‌نویسد؛ نرمال‌سازی این را درست می‌کند."""),
code('''word = "می" + ZWNJ + "خواهم"
print("split() keeps it whole:", word.split())
vec_words = CountVectorizer(analyzer="word", token_pattern=r"(?u)\\b\\w+\\b").fit([word])
print("regex \\\\w+ cuts at ZWNJ:", list(vec_words.get_feature_names_out()))
print("after normalize_fa:", repr(normalize_fa(word)))'''),
code('''arabic = to_arabic_keyboard("کتاب فارسی")
print("equal to the original?", arabic == "کتاب فارسی")
raw = jaccard(set(char_grams("کتاب فارسی")), set(char_grams(arabic)))
norm = jaccard(set(char_grams("کتاب فارسی")), set(char_grams(normalize_fa(arabic))))
print(f"Jaccard without normalization: {raw:.2f}, with: {norm:.2f}")'''),

md("""### گام ۴: ترفند هش (hashing trick)
- به‌جای واژگان، هر n-gram با یک تابع هش به یک شماره ستون می‌رود: بدون vocabulary، بدون `fit`.
- بالا: sklearn؛ پایین: همان را با دست حساب می‌کنیم و برابر می‌شوند."""),
code('''n_features = 2**10
hv = HashingVectorizer(analyzer="char_wb", ngram_range=(3, 3), n_features=n_features,
                       alternate_sign=False, norm=None)
row = hv.transform(["کتاب"])
buckets_sklearn = sorted(int(i) for i in row.indices)
buckets_manual = sorted(abs(murmurhash3_32(g, seed=0, positive=False)) % n_features for g in char_grams("کتاب"))
print("sklearn:", buckets_sklearn)
print("manual :", buckets_manual, "| equal:", buckets_sklearn == buckets_manual)'''),
code(SHOW % "ch02_hashing.svg"),

md("""### گام ۵: مدل خطی و sigmoid
- امتیاز = bias + جمع وزن n-gramهای موجود؛ sigmoid آن را به احتمال تبدیل می‌کند.
- امتیاز صفر یعنی احتمال ۰٫۵."""),
code('''scores = np.linspace(-6, 6, 100)
plt.plot(scores, 1 / (1 + np.exp(-scores)))
plt.xlabel("score"); plt.ylabel("probability"); plt.title("sigmoid"); plt.grid(alpha=.3); plt.show()
for s in (-4, -1, 0, 1, 4):
    print(f"score {s:+d} -> probability {1 / (1 + math.exp(-s)):.3f}")'''),

md("""### داده‌ی اصلی: عنوان خبرهای فارسی (PnSummary)
- ۹ موضوع بزرگ + کلاس `other`. دسته‌ی بانک/بیمه عمداً حذف شده.
- اولین بار خواندن CSV چند دقیقه طول می‌کشد و یک cache کوچک ساخته می‌شود."""),
code('''from ch02_common import SEED, hashed_features, load_news
news = load_news()
train, dev, test = news["train"], news["dev"], news["test"]
print("rows train/dev/test:", len(train), len(dev), len(test))
train.y.value_counts(normalize=True).round(3).sort_values().plot.barh(title="class share in train")
plt.show()'''),

md("""### baseline احمقانه و بررسی نشت
- هر مدلی باید از «همیشه پرتکرارترین کلاس را بگو» بهتر باشد.
- عنوان تکراری بین train و dev/test نشت است؛ بعد از نرمال‌سازی حذفش می‌کنیم."""),
code('''majority = train.y.value_counts().idxmax()
print(f"majority baseline ('{majority}') accuracy on dev: {(dev.y == majority).mean():.3f}")

for df_ in (train, dev, test):
    df_["norm"] = df_.title.map(normalize_fa)
print("duplicate titles inside train:", int(train.norm.duplicated().sum()))
# the same title with two different labels is label noise; drop_duplicates below keeps the first label
print("train titles with conflicting labels:", int((train.groupby("norm").y.nunique() > 1).sum()))
train = train.drop_duplicates("norm")
in_train = set(train.norm)
print("dev titles also in train:", int(dev.norm.isin(in_train).sum()),
      "| test titles also in train:", int(test.norm.isin(in_train).sum()))
dev = dev[~dev.norm.isin(in_train)].drop_duplicates("norm").reset_index(drop=True)
# dev and test must not share titles either (dev picks alpha, test gives the final number)
print("duplicates inside dev/test:", int(dev.norm.duplicated().sum()), int(test.norm.duplicated().sum()),
      "| titles in both dev and test:", int(test.norm.isin(set(dev.norm)).sum()))
test = test[~test.norm.isin(in_train | set(dev.norm))].drop_duplicates("norm").reset_index(drop=True)
print("after cleaning:", len(train), len(dev), len(test))'''),

md("""### انتخاب alpha روی dev
- `alpha` قدرت regularization است؛ کوچک‌تر یعنی مدل آزادتر.
- انتخاب فقط روی dev؛ test دست‌نخورده می‌ماند."""),
code('''from sklearn.linear_model import SGDClassifier
from sklearn.metrics import accuracy_score, f1_score
from sklearn.pipeline import make_pipeline

def make_model(alpha, **features):
    clf = SGDClassifier(loss="log_loss", alpha=alpha, max_iter=20, tol=None, random_state=SEED)
    return make_pipeline(hashed_features(2**18, **features), clf)

def score(model, texts, y):
    pred = model.predict(texts)
    return accuracy_score(y, pred), f1_score(y, pred, average="macro")

rows, best_alpha, best_f1 = [], None, -1.0
for alpha in (1e-5, 1e-6, 1e-7):
    acc, f1 = score(make_model(alpha).fit(train.norm, train.y), dev.norm, dev.y)
    rows.append({"alpha": alpha, "accuracy": acc, "macro_F1": f1})
    if f1 > best_f1:
        best_alpha, best_f1 = alpha, f1
display(pd.DataFrame(rows).round(3))
print("chosen alpha:", best_alpha)'''),

md("""### ablation: کدام n-gram سیگنال را می‌دهد؟
- سه ترکیب (فقط کلمه، فقط حرف، هر دو) × دو متن (خام، نرمال‌شده).
- به macro-F1 و زمان fit نگاه کنید."""),
code('''rows, models = [], {}
for name, kw in [("word only", dict(char=False)), ("char only", dict(word=False)), ("char+word", {})]:
    for text_col in ("title", "norm"):
        t0 = time.perf_counter()
        m = make_model(best_alpha, **kw).fit(train[text_col], train.y)
        acc, f1 = score(m, dev[text_col], dev.y)
        rows.append({"features": name, "text": text_col, "accuracy": acc, "macro_F1": f1,
                     "fit_s": time.perf_counter() - t0})
        models[(name, text_col)] = m
abl = pd.DataFrame(rows).round(3)
display(abl)
abl.pivot(index="features", columns="text", values="macro_F1").plot.bar(title="macro-F1 on dev", ylim=(0.4, 0.8))
plt.show()'''),

md("""### تست استرس: صفحه‌کلید عربی و غلط تایپی
- مدل روی متن تمیز آموزش دیده؛ ورودی را خراب می‌کنیم (ی/ک عربی، حذف حرف، بدون نیم‌فاصله).
- ببینید n-gram حرفی کجا کمک می‌کند."""),
code('''typed = dev.title.map(to_arabic_keyboard)
print("Arabic keyboard, raw-trained     :", round(score(models[("char+word", "title")], typed, dev.y)[1], 3))
print("Arabic keyboard, normalized      :", round(score(models[("char+word", "norm")], typed.map(normalize_fa), dev.y)[1], 3))

rng = np.random.default_rng(SEED)
def add_typos(text):
    words = text.split(" ")
    for i, w in enumerate(words):
        if len(w) >= 4 and rng.random() < 0.3:
            j = int(rng.integers(1, len(w) - 1))
            words[i] = w[:j] + w[j + 1:]
    return " ".join(words)

noisy = {"typos": dev.title.map(add_typos), "no ZWNJ": dev.title.str.replace(ZWNJ, "", regex=False)}
rows = []
for name in ("word only", "char only", "char+word"):
    m = models[(name, "norm")]
    rows.append({"features": name, "clean": score(m, dev.norm, dev.y)[1],
                 **{k: score(m, s.map(normalize_fa), dev.y)[1] for k, s in noisy.items()}})
noise = pd.DataFrame(rows).set_index("features").round(3)
display(noise)
noise.plot.bar(title="macro-F1 on noisy dev titles", ylim=(0.3, 0.8)); plt.show()'''),

md("""### کدام کلاس‌ها سخت‌اند؟
- F1 هر کلاس روی dev؛ کلاس‌های هم‌پوشان (مثل Local و Society) ضعیف‌ترند."""),
code('''pred = models[("char+word", "norm")].predict(dev.norm)
labels = sorted(dev.y.unique())
per_class = pd.Series(f1_score(dev.y, pred, average=None, labels=labels), index=labels).sort_values()
per_class.plot.barh(title="per-class F1 (dev)"); plt.show()'''),

md("""### 🎯 خودت امتحان کن
تمرین ۱ فصل: تعداد bucketها را از `2**8` تا `2**16` عوض کن (روی نمونه‌ی ۲۰ هزارتایی). چقدر کم می‌شود بدون افت جدی؟"""),
code('''# TODO: loop over n in (2**8, 2**12, 2**16), fit make_pipeline(hashed_features(n), SGDClassifier(...)) on a 20k sample
sample = train.sample(20_000, random_state=SEED)
for n in ():   # fill in the values
    pass'''),

md("""### جمع‌بندی
- متن فارسی را با نرمال‌سازی + n-gram حرفی/کلمه‌ای هش‌شده به عدد تبدیل کردیم؛ مدل خطی کافی و سریع است.
- همیشه baseline احمقانه، بررسی نشت و انتخاب hyperparameter روی dev (نه test).
- n-gram حرفی در برابر غلط تایپی مقاوم‌تر از کلمه است.

قسمت بعد: [آستانه و abstain، تحلیل احساس فارسی](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/10-abstain-and-persian-sentiment.ipynb)"""),
]
build("notebooks/09-ngram-text-classification.ipynb", number="9", title="طبقه‌بندی متن با n-gram و هش",
      chapter="فصل ۲، بخش‌های ۱ تا ۳|02-text-classification.html",
      goals=["n-gram حرفی، نیم‌فاصله و نرمال‌سازی", "ترفند هش و مدل خطی", "baseline خبر فارسی و ablation"],
      packages=[], datasets=["pn-summary"], cells=cells)

import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
from nbkit import build, md, code, COLAB

NEXT = f"{COLAB}/02-python-numpy.ipynb"

cells = [
md("""
### قدم ۱: Colab چیست؟
- هر سلول یا متن است یا کد؛ با `Shift+Enter` اجرا می‌شود.
- سلول‌ها به‌ترتیب اجرا می‌شوند و متغیرها بین سلول‌ها می‌مانند.
- سلول Setup بالا را همیشه اول اجرا کن (مخزن و داده را می‌آورد).
"""),
code("""
import sys, platform
print("python:", sys.version.split()[0], "|", platform.system())
print("running on Colab:", "google.colab" in sys.modules)
print("repository root:", ROOT)
x = 21
x * 2   # the value of the last expression is displayed automatically
"""),
md("""
### قدم ۲: دوره چه می‌گوید؟
- ایده‌ی اصلی: قبل از مدل بزرگ، از پایین «نردبان تصمیم» شروع کن: rule، آمار، مدل سبک.
- فقط وقتی یک پله بالا برو که اندازه گرفته‌ای پله‌ی پایین کافی نیست.
- امروز همین را روی نظرهای فارسی دیجی‌کالا و اسنپ‌فود امتحان می‌کنیم.
"""),
code("""
ladder = [
    ("1", "rule", "hand-written keywords"),
    ("2", "statistic", "counts / log-odds learned from data"),
    ("3", "light model", "linear model, a few hundred KB"),
    ("4", "heavy model", "only if 1-3 are measured to be not enough"),
]
for step, name, what in ladder:
    print(f"step {step}: {name:12s} {what}")
"""),
md("""
### قدم ۳: داده را بارگذاری می‌کنیم
- `load()` از خود اسکریپت فصل می‌آید: نرمال‌سازی فارسی، حذف نظرهای خنثی، حذف متن تکراری.
- متن‌های test که در train هستند حذف می‌شوند (جلوگیری از leakage).
- ببین: تعداد train/test و سهم نظرهای مثبت.
"""),
code("""
import sys
if not hasattr(sys.stdout, "reconfigure"):  # the chapter script calls sys.stdout.reconfigure(); notebook streams lack it
    sys.stdout.reconfigure = lambda **kw: None
from ch00_rule_vs_model import load, normalize
tr, te = load()
print(f"train={len(tr)} test={len(te)}  positive share in test={te.label.mean():.3f}")
te.head(5)
"""),
md("""
### قدم ۴: یک rule دستی
- ۷ کلمه‌ی منفی و ۵ کلمه‌ی مثبت؛ هر کدام بیشتر بود برنده است.
- هیچ آموزشی لازم نیست؛ فقط یک تابع.
"""),
code("""
import numpy as np
from sklearn.metrics import accuracy_score, f1_score
from ch00_rule_vs_model import NEG_WORDS, POS_WORDS, count_hits, rule_predict

y = te["label"].to_numpy()
pred_rule = np.array([rule_predict(t) for t in te["text"]])
print("negative words:", NEG_WORDS)
print("positive words:", POS_WORDS)
print(f"rule accuracy={accuracy_score(y, pred_rule):.3f}")
"""),
md("""
### قدم ۵: یک آمار ساده (lexicon)
- برای هر کلمه log-odds هموارشده بین دو کلاس حساب می‌کنیم.
- پیش‌بینی = جمع نمره‌ی کلمه‌های متن؛ بالاتر از صفر یعنی مثبت.
- این «یادگیری» است، ولی فقط شمارش.
"""),
code("""
from ch00_rule_vs_model import fit_lexicon, lexicon_predict
lex = fit_lexicon(tr["text"], tr["label"].to_numpy())
pred_lex = np.array([lexicon_predict(lex, t) for t in te["text"]])
print("words in lexicon:", len(lex))
print(f"lexicon accuracy={accuracy_score(y, pred_lex):.3f}")
"""),
md("""
### قدم ۶: یک مدل کوچک
- n-gramهای حرفی (۲ تا ۴) با hashing، بعد logistic regression.
- نکته: کل مدل فقط یک بردار وزن است.
"""),
code("""
from sklearn.feature_extraction.text import HashingVectorizer
from sklearn.linear_model import LogisticRegression
import common

vec = HashingVectorizer(analyzer="char_wb", ngram_range=(2, 4), n_features=2**16,
                        alternate_sign=False, norm="l2")
clf = LogisticRegression(C=3, max_iter=1000, random_state=common.SEED)
clf.fit(vec.transform(tr["text"]), tr["label"])
pred_lr = clf.predict(vec.transform(te["text"]))
print(f"LR accuracy={accuracy_score(y, pred_lr):.3f}")
"""),
md("""
### قدم ۷: مقایسه‌ی سه روش
- baseline: همیشه کلاس اکثریت را بگو.
- ببین: هر پله چقدر از پله‌ی قبل بهتر است؟ آیا ارزشش را دارد؟
"""),
code("""
import pandas as pd
majority = int(tr["label"].mean() >= 0.5)
rows = [("majority-class baseline", [majority] * len(y)),
        ("rule (12 keywords)", pred_rule),
        ("lexicon log-odds", pred_lex),
        ("hashed char n-grams + LR", pred_lr)]
res = pd.DataFrame({"method": [n for n, _ in rows],
                    "accuracy": [accuracy_score(y, p) for _, p in rows],
                    "macro_F1": [f1_score(y, p, average="macro") for _, p in rows]}).round(3)
res
"""),
code("""
ax = res.set_index("method")[["accuracy", "macro_F1"]].plot.barh(figsize=(7, 3), xlim=(0.4, 1))
ax.set_title("Rule vs statistic vs tiny model")
ax.invert_yaxis()
"""),
md("""
### قدم ۸: هزینه‌ی هر روش
- اندازه‌ی artifact و تأخیر هر پیش‌بینی (فقط مرتبه‌ی بزرگی).
- مدل ما چند صد کیلوبایت است و در میکروثانیه جواب می‌دهد؛ GPU لازم ندارد.
"""),
code("""
import pickle, time
sizes = {"rule": len(pickle.dumps((NEG_WORDS, POS_WORDS))),
         "lexicon": len(pickle.dumps(lex)),
         "LR weights": clf.coef_.astype(np.float32).nbytes}
print("artifact size (bytes):", sizes)

sample = te["text"].iloc[:500].tolist()
t0 = time.perf_counter()
for t in sample:
    rule_predict(t)
t_rule = (time.perf_counter() - t0) / len(sample) * 1e6
t0 = time.perf_counter()
for t in sample:
    clf.predict_proba(vec.transform([t]))
t_lr = (time.perf_counter() - t0) / len(sample) * 1e6
print(f"per-message latency: rule {t_rule:.1f} us, LR {t_lr:.0f} us (order of magnitude only)")
"""),
md("""
### قدم ۹: توضیح‌پذیری
- با lexicon می‌توان دید کدام کلمه‌ها بیشترین اثر را دارند.
- این همان مزیت «مدل سبک» است: می‌شود به آدم‌ها توضیحش داد.
"""),
code("""
top = sorted(lex.items(), key=lambda kv: (kv[1], kv[0]))
print("most negative words:", [w for w, _ in top[:6]])
print("most positive words:", [w for w, _ in top[-6:]])
"""),
md("""
### 🎯 خودت امتحان کن
- rule را طوری تغییر بده که وقتی تعداد کلمه‌های مثبت و منفی برابر است «نمی‌دانم» (abstain) بگوید.
- coverage (سهم ردیف‌هایی که rule تصمیم گرفته) و accuracy روی همان ردیف‌ها را حساب کن.
- بعد: روی ردیف‌های abstain از مدل LR استفاده کن؛ آیا ترکیب بهتر از هر کدام تنهاست؟
"""),
code("""
# TODO: complete the abstaining rule
def pos_neg(t):
    return count_hits(POS_WORDS, t), count_hits(NEG_WORDS, t)

decided = np.array([pos_neg(t)[0] != pos_neg(t)[1] for t in te["text"]])
print("coverage:", decided.mean().round(3))
# TODO: accuracy of the rule on decided rows, then combine with pred_lr where not decided
"""),
md(f"""
### جمع‌بندی
- از پایین نردبان شروع کن: rule، آمار، مدل سبک؛ و همیشه با baseline مقایسه کن.
- مدل سبک کوچک، سریع و قابل توضیح است.
- قسمت بعد: [پایتون و numpy]({NEXT})
"""),
]

build("notebooks/01-colab-and-first-model.ipynb", number="1", title="Colab و اولین مدل: rule در برابر آمار در برابر مدل",
      chapter="مقدمه|00-introduction.html;فصل 0: راه‌اندازی|00-setup.html",
      goals=["کار با Colab و اجرای سلول‌ها", "نردبان تصمیم: rule، آمار، مدل سبک", "مقایسه‌ی سه روش روی نظرهای فارسی با baseline"],
      packages=[], datasets=["dksf-sentiment"], cells=cells)

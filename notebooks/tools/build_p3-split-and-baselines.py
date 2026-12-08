import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
from nbkit import build, md, code

cells = [
md("""
### آماده‌سازی (prepare)
- به `clean.parquet` نیاز داریم؛ اگر نیست، قسمت‌های قبلی خودکار اجرا می‌شوند.
"""),
code("""
# PREPARE: rebuild earlier project outputs only if they are missing (fresh runtime)
sys.path.insert(0, str(ROOT / "code" / "project"))
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
import plib

def ensure(artifact, *scripts):
    if not (plib.OUT / artifact).exists():
        for s in scripts:
            r = subprocess.run([sys.executable, str(ROOT / "code" / "project" / s)], capture_output=True, text=True, encoding="utf-8")
            print(s, "->", "ok" if r.returncode == 0 else r.stderr[-800:])
            r.check_returncode()
    print(artifact, "ready")

ensure("clean.parquet", "p00_prepare.py", "p01_clean.py")
df = pd.read_parquet(plib.OUT / "clean.parquet")
print(len(df), "clean rows")
"""),
md("""
### تقسیم زمانی
- train = ۲۰۲۰–۲۰۲۲، validation = ۲۰۲۳، test منجمد = ۲۰۲۴ به بعد.
- ردیف‌های ۶ ستاره هرگز در train نمی‌آیند؛ از هر بخش یک نمونه‌ی seed‌دار می‌گیریم.
- این نمونه ذخیره می‌شود تا قسمت‌های بعد دقیقاً همین ردیف‌ها را بخوانند.
"""),
code("""
import os
def take(mask, n):
    d = df[mask]
    return d.sample(min(n, len(d)), random_state=plib.SEED)

tr = take((df.year <= 2022) & (df.rating != 6), 150_000)
va = take(df.year == 2023, 50_000)
te = take(df.year >= 2024, 60_000)
sp = pd.concat([tr.assign(split="train"), va.assign(split="val"), te.assign(split="test")]).reset_index(drop=True)
dest = plib.OUT / "split_sample.parquet"
sp.to_parquet(dest.with_suffix(".parquet.part"), index=False)
os.replace(dest.with_suffix(".parquet.part"), dest)          # atomic write
print(f"train {len(tr)} ({tr.ts.min():%Y-%m} .. {tr.ts.max():%Y-%m}) | val {len(va)} | test {len(te)} ({te.ts.min():%Y-%m} .. {te.ts.max():%Y-%m})")
print(f"negative share {tr.y.mean():.3f} / {va.y.mean():.3f} / {te.y.mean():.3f}")
clear = lambda d: (d.rating != 6).to_numpy()   # evaluation rows with an unambiguous label
print(f"rows with clear labels: val {clear(va).sum()}, test {clear(te).sum()}")
"""),
code("""
Xtr, Xva, Xte = (plib.featurize(d.norm) for d in (tr, va, te))

def f1_at(y, p, t):
    return plib.prf(y, (p >= t).astype(int))[2]

def best_threshold(y, p):
    ts = np.linspace(0.02, 0.98, 97)
    return float(ts[int(np.argmax([f1_at(y, p, t) for t in ts]))])
"""),
md("""
### ۱) آیا نوع تقسیم نتیجه را عوض می‌کند؟
- یک مدل، یک داده، سه روش نگه‌داشتن ردیف‌ها: تصادفی، بر اساس مشتری، بر اساس زمان.
- در این داده تفاوت کوچک است؛ همیشه این‌طور نیست، پس باید اندازه گرفت.
"""),
code("""
pool = take((df.year >= 2020) & (df.rating != 6), 300_000).reset_index(drop=True)
Xp, yp = plib.featurize(pool.norm), pool.y.to_numpy()
rng = np.random.default_rng(plib.SEED)
splits = {
    "random rows": rng.random(len(pool)) < 0.2,
    "by customer": (pd.util.hash_pandas_object(pool.customer, index=False).to_numpy() % 5) == 0,
    "by time (2024+)": (pool.year >= 2024).to_numpy(),
}
out = []
for name, msk in splits.items():
    m = LogisticRegression(C=4, max_iter=300).fit(Xp[~msk], yp[~msk])
    p = m.predict_proba(Xp[msk])[:, 1]
    P, R, F = plib.prf(yp[msk], p >= 0.5)
    out.append((name, int(msk.sum()), yp[msk].mean(), P, R, F))
display(pd.DataFrame(out, columns=["split", "test rows", "negative share", "precision", "recall", "F1"]).round(3))
"""),
md("""
### ۲) baselineها
- اکثریت، قاعده‌ی ۱۶ کلیدواژه، Naive Bayes روی کلمات، و logistic regression.
- threshold فقط روی validation انتخاب می‌شود و روی test فقط یک‌بار گزارش.
- ببین قاعده‌ی ساده چقدر به مدل نزدیک است.
"""),
code("""
KEYWORDS = ["افتضاح", "مزخرف", "بی کیفیت", "بد بود", "سرد", "دیر", "نرسید", "سفت", "بیات", "شور", "خام",
            "کم بود", "نبود", "گرون", "پشیمون", "مونده"]
rule = lambda d: d.norm.map(lambda s: int(any(k in s for k in KEYWORDS))).to_numpy()
cv = CountVectorizer(token_pattern=r"\\S+", min_df=2, binary=True)
Ctr, Cva, Cte = cv.fit_transform(tr.norm), cv.transform(va.norm), cv.transform(te.norm)
nb = MultinomialNB(alpha=1.0).fit(Ctr, tr.y)
lr = LogisticRegression(C=4, max_iter=300).fit(Xtr, tr.y)

cv_mask, ct_mask = clear(va), clear(te)
prob = {"Naive Bayes (word counts)": (nb.predict_proba(Cva)[:, 1], nb.predict_proba(Cte)[:, 1]),
        "LogisticRegression (hashed n-grams)": (lr.predict_proba(Xva)[:, 1], lr.predict_proba(Xte)[:, 1])}
yv, yt = va.y.to_numpy()[cv_mask], te.y.to_numpy()[ct_mask]
rows = [("majority class", 0.0, 0.0, 0.0), ("keyword rule (16 words)", *plib.prf(yt, rule(te)[ct_mask]))]
for name, (pv, pt) in prob.items():
    t = best_threshold(yv, pv[cv_mask])        # threshold picked on validation only
    rows.append((f"{name}, t={t:.2f}", *plib.prf(yt, pt[ct_mask] >= t)))
base = pd.DataFrame(rows, columns=["model", "precision", "recall", "F1"]).set_index("model").round(3)
display(base)
base.F1.plot(kind="barh", figsize=(7, 3), title="F1 on clear-label test rows"); plt.tight_layout(); plt.show()
"""),
code("""
t_lr = best_threshold(yv, prob["LogisticRegression (hashed n-grams)"][0][cv_mask])
p6 = prob["LogisticRegression (hashed n-grams)"][1][~ct_mask]
print(f"6-star test rows ({int((~ct_mask).sum())}): the model calls {np.mean(p6 >= t_lr):.1%} of them negative (label says 0%)")
"""),
md("""
### ۳) وعده‌ای که در یک دوره داده شد
- کوچک‌ترین threshold با precision ≥ ۰٫۸۵ روی validation ۲۰۲۳.
- همین threshold در هر سال test چه precision/recall می‌دهد؟
"""),
code("""
pv = prob["LogisticRegression (hashed n-grams)"][0][cv_mask]
ts = np.linspace(0.05, 0.95, 91)
t85 = next(t for t in ts if plib.prf(yv, pv >= t)[0] >= 0.85)
print(f"smallest threshold with precision >= 0.85 on the 2023 validation rows: {t85:.2f}")
tt = te[ct_mask]
ptc = prob["LogisticRegression (hashed n-grams)"][1][ct_mask]
out = []
for yr in sorted(tt.year.unique()):
    m = (tt.year == yr).to_numpy()
    P, R, _ = plib.prf(tt.y.to_numpy()[m], ptc[m] >= t85)
    out.append((int(yr), int(m.sum()), tt.y.to_numpy()[m].mean(), P, R))
pd.DataFrame(out, columns=["year", "n", "negative share", "precision", "recall"]).round(3)
"""),
md("""
### 🎯 خودت امتحان کن
برای هر یک از ۱۶ کلیدواژه روی validation بشمار چند نظر را می‌گیرد و precision آن چقدر است. کدام کلمه‌ها بدترین‌اند؟
"""),
code("""
va_clear = va[va.rating != 6]
# TODO: for each keyword k: hit = va_clear.norm.str.contains(k); count hits and the negative share (va_clear.y[hit].mean())
"""),
md("""
### جمع‌بندی
- تقسیم باید شبیه آینده باشد: زمانی؛ و test فقط یک‌بار دیده می‌شود.
- قبل از مدل پیچیده baseline بساز: یک قاعده‌ی ساده و NB خیلی جلو هستند.
- وعده‌ی precision روی یک دوره لزوماً در دوره‌ی بعد نگه داشته نمی‌شود.

[قسمت بعد: threshold و calibration (Colab)](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/p4-threshold-and-calibration.ipynb)
"""),
]
build("notebooks/p3-split-and-baselines.ipynb", number="P3", title="پروژه‌ی واقعی: تقسیم زمانی و baselineها",
      chapter="چالش ۳: تقسیم و baseline|project/03-split-and-baselines.html",
      goals=["داده را زمانی تقسیم کنیم", "چهار baseline را مقایسه کنیم", "وعده‌ی threshold را در زمان بسنجیم"],
      packages=[], datasets=["snappfood-comments"], cells=cells)

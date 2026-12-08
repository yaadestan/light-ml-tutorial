import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
from nbkit import build, md, code

cells = [
md("""
### آماده‌سازی (prepare)
- این قسمت به `clean.parquet` قسمت قبل نیاز دارد. اگر در این runtime نیست، اسکریپت‌های قبلی خودکار اجرا می‌شوند.
- روی Colab تازه این مرحله چند دقیقه طول می‌کشد (دانلود ~۰٫۵ گیگابایت + پاک‌سازی).
"""),
code("""
# PREPARE: rebuild earlier project outputs only if they are missing (fresh runtime)
sys.path.insert(0, str(ROOT / "code" / "project"))
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from IPython.display import SVG, display
from scipy import sparse
from sklearn.linear_model import LogisticRegression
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
### A) برچسب از کجا می‌آید؟
- جدول rating در برابر برچسب: `y=1` یعنی SAD.
- به نظر می‌رسد برچسب تابعی از ستاره‌هاست؛ فقط rating برابر ۰ مبهم است.
"""),
code("""
pd.crosstab(df.rating, df.y)
"""),
md("""
### نمونه‌ی ۲۰۰ هزارتایی و ویژگی‌ها
- نمونه‌ی seed‌دار تا آزمایش‌ها سریع و تکرارپذیر باشند.
- ویژگی‌ها: n-gram کاراکتری و کلمه‌ای با hashing (`plib.featurize`).
"""),
code("""
s = df.sample(200_000, random_state=plib.SEED).reset_index(drop=True)
X = plib.featurize(s.norm)
y = s.y.to_numpy()
print(f"sample: {len(s)} rows, negative share {y.mean():.3f}")

def fit_eval(Xtr, ytr, Xte, yte, **kw):
    m = LogisticRegression(C=kw.pop("C", 4.0), max_iter=300, **kw).fit(Xtr, ytr)
    pred = m.predict(Xte)
    return m, float((pred == yte).mean()), plib.prf(yte, pred)
"""),
md("""
### B) امتیاز «خیلی خوب»: نشت داده
- چهار مدل روی یک تقسیم تصادفی ۸۰/۲۰: اکثریت، فقط rating، فقط متن، متن + rating.
- ببین rating تنهایی چقدر قوی است؛ این ستون همان برچسب با لباس مبدل است.
"""),
code("""
rng = np.random.default_rng(plib.SEED)
test = rng.random(len(s)) < 0.2                                    # plain random 80/20 split of rows
levels = [0, 2, 4, 6, 8, 10]
R = sparse.csr_matrix((s.rating.to_numpy()[:, None] == np.array(levels)[None, :]).astype(float))
rows = []
maj = np.zeros(test.sum(), dtype=int)
rows.append(("majority class", float((maj == y[test]).mean()), *plib.prf(y[test], maj)))
_, a, p = fit_eval(R[~test], y[~test], R[test], y[test]); rows.append(("rating only", a, *p))
m_text, a, p = fit_eval(X[~test], y[~test], X[test], y[test]); rows.append(("text only", a, *p))
XR = sparse.hstack([X, R * 3]).tocsr()
_, a, p = fit_eval(XR[~test], y[~test], XR[test], y[test]); rows.append(("text + rating (the leak)", a, *p))
res = pd.DataFrame(rows, columns=["model", "accuracy", "precision", "recall", "F1"]).set_index("model").round(3)
display(res)
res[["accuracy", "F1"]].plot(kind="barh", figsize=(7, 3), title="Leak makes the score look perfect"); plt.tight_layout(); plt.show()
print("share negative by rating:", {int(k): round(float(v), 3) for k, v in s.groupby("rating").y.mean().items()})
"""),
code("""
# The chapter figure: leaked feature vs honest feature
display(SVG(filename=str(ROOT / "figures" / "p02_leakage.svg")))
"""),
md("""
### C) متن‌های تکراری بین train و test
- چند درصد از test متنی دارد که دقیقاً در train هم هست؟
- با تقسیم **گروهی** (هر متن فقط یک طرف) عدد صادقانه‌تر می‌شود.
"""),
code("""
seen = s.norm[~test].unique()
in_train = s.norm[test].isin(set(seen)).to_numpy()
pred = m_text.predict(X[test])
print(f"test rows whose exact text is also in train: {in_train.mean():.1%}")
out = []
for name, mask in (("text seen in train", in_train), ("text NOT seen in train", ~in_train)):
    out.append((name, int(mask.sum()), (pred[mask] == y[test][mask]).mean(), plib.prf(y[test][mask], pred[mask])[2]))
display(pd.DataFrame(out, columns=["group", "n", "accuracy", "F1"]).round(3))
bucket = (pd.util.hash_pandas_object(s.norm, index=False).to_numpy() % 5) == 0   # same text -> same side
mg, a, p = fit_eval(X[~bucket], y[~bucket], X[bucket], y[bucket])
print(f"group split (text never shared): accuracy {a:.3f}, F1 {p[2]:.3f}")
print(f"random split (as above):         accuracy {(pred == y[test]).mean():.3f}, F1 {plib.prf(y[test], pred)[2]:.3f}")
"""),
md("""
### D) عدم توازن کلاس‌ها
- اگر همیشه «مثبت» بگوییم accuracy چقدر می‌شود؟ برای همین accuracy معیار بدی است.
- `class_weight="balanced"` recall را بالا می‌برد و precision را پایین.
"""),
code("""
print(f"negative share {y.mean():.3f} -> accuracy of 'always positive' = {1 - y.mean():.3f}")
_, a, p = fit_eval(X[~bucket], y[~bucket], X[bucket], y[bucket], class_weight="balanced")
print(f"class_weight='balanced': accuracy {a:.3f} | precision {p[0]:.3f} recall {p[1]:.3f} F1 {p[2]:.3f}")
"""),
md("""
### E) برچسب نویزی: ستاره‌های ۶
- میانگین احتمال «منفی» مدل به تفکیک ستاره؛ ستاره ۶ برچسب HAPPY دارد ولی متنش چه می‌گوید؟
- نمونه‌هایی که برچسب HAPPY دارند ولی مدل >۹۰٪ مطمئن است منفی‌اند.
"""),
code("""
proba = mg.predict_proba(X[bucket])[:, 1]
sb = s[bucket].assign(p=proba)
display(sb.groupby("rating").p.agg(["mean", "count"]).round(3))
hid = sb[(sb.y == 0) & (sb.p > 0.9)]
print(f"labelled HAPPY but model >90% sure it is negative: {len(hid)} rows ({len(hid) / (sb.y == 0).sum():.2%} of HAPPY rows)")
print("by rating:", hid.rating.value_counts().sort_index().to_dict())
for t in hid[hid.rating == 6].norm.head(4):
    print("   ", t[:110])
conf = df.groupby("norm").y.nunique()
print(f"texts that carry BOTH labels: {int((conf > 1).sum())} of {len(conf)} unique texts")
"""),
md("""
### آموزش بدون ردیف‌های مبهم
- مدل را بدون ستاره‌های ۶ آموزش می‌دهیم و روی ردیف‌های با برچسب روشن می‌سنجیم.
- تصمیم پروژه: ستاره ۶ هرگز در train نمی‌آید و جدا گزارش می‌شود.
"""),
code("""
amb = (s.rating == 6).to_numpy()
tr_ok = ~bucket & ~amb
m2, _, _ = fit_eval(X[tr_ok], y[tr_ok], X[bucket], y[bucket])
out = []
for name, model in (("trained on everything", mg), ("trained without 6 stars", m2)):
    clear = bucket & ~amb
    pc, pa = model.predict(X[clear]), model.predict(X[bucket & amb])
    out.append((name, plib.prf(y[clear], pc)[2], pa.mean()))
pd.DataFrame(out, columns=["model", "F1 on clear rows", "6-star rows predicted negative"]).round(3)
"""),
md("""
### 🎯 خودت امتحان کن
نشان بده ستون `rate` با `rating` یکی است و ستون `status` هیچ اطلاعاتی ندارد (تمرین ۱ فصل).
"""),
code("""
# TODO: compare df.rate with df.rating and count distinct values of df.status
# (df.rate == df.rating).mean(), df.status.nunique()
"""),
md("""
### جمع‌بندی
- یک ستون می‌تواند برچسب را لو بدهد: امتیاز خیلی خوب را مشکوک ببین و ویژگی‌ها را با «در لحظه‌ی پیش‌بینی موجود است؟» بسنج.
- متن‌های تکراری باید یک طرف تقسیم بمانند؛ accuracy برای داده‌ی نامتوازن گول‌زنک است.
- برچسب‌ها نویز دارند (ستاره ۶)؛ آن‌ها را از train بیرون می‌گذاریم.

[قسمت بعد: تقسیم زمانی و baselineها (Colab)](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/p3-split-and-baselines.ipynb)
"""),
]
build("notebooks/p2-labels-and-leakage.ipynb", number="P2", title="پروژه‌ی واقعی: برچسب، نشت داده و نویز",
      chapter="چالش ۲: برچسب و نشت داده|project/02-labels-and-leakage.html",
      goals=["بفهمیم برچسب از کجا می‌آید", "نشت داده را با یک آزمایش ببینیم", "تکراری‌ها، عدم توازن و برچسب نویزی را بسنجیم"],
      packages=[], datasets=["snappfood-comments"], cells=cells)

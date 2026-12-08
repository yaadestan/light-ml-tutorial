import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
from nbkit import build, md, code

cells = [
md("""
### آماده‌سازی (prepare)
- به `split_sample.parquet` نیاز داریم؛ اگر نیست، قسمت‌های قبلی خودکار اجرا می‌شوند.
"""),
code("""
# PREPARE: rebuild earlier project outputs only if they are missing (fresh runtime)
sys.path.insert(0, str(ROOT / "code" / "project"))
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from sklearn.linear_model import LogisticRegression
import plib

def ensure(artifact, *scripts):
    if not (plib.OUT / artifact).exists():
        for s in scripts:
            r = subprocess.run([sys.executable, str(ROOT / "code" / "project" / s)], capture_output=True, text=True, encoding="utf-8")
            print(s, "->", "ok" if r.returncode == 0 else r.stderr[-800:])
            r.check_returncode()
    print(artifact, "ready")

ensure("split_sample.parquet", "p00_prepare.py", "p01_clean.py", "p03_split_baselines.py")
sp = pd.read_parquet(plib.OUT / "split_sample.parquet")
tr, va, te = (sp[sp.split == k] for k in ("train", "val", "test"))
te6 = te[te.rating == 6].copy()             # the ambiguous 6-star comments: read in section 2b, never used for the main numbers
va, te = va[va.rating != 6].copy(), te[te.rating != 6].copy()
"""),
md("""
### مدل v1 و threshold
- مدل همان logistic regression است؛ `T = 0.43` بهترین F1 روی validation در قسمت ۳ بود.
- نقطه‌ی شروع تحلیل خطا: precision / recall / F1 روی test.
"""),
code("""
T = 0.43
m1 = LogisticRegression(C=4, max_iter=300).fit(plib.featurize(tr.norm), tr.y)
te["p"] = m1.predict_proba(plib.featurize(te.norm))[:, 1]
te["pred"] = (te.p >= T).astype(int)
P, R, F = plib.prf(te.y, te.pred)
print(f"model v1 on test: precision {P:.3f} recall {R:.3f} F1 {F:.3f} (n={len(te)})")
"""),
md("""
### ۱) چه نوع نظری شکست می‌خورد؟
- گروه‌ها با regex: نفی، تحویل/پیک، کلمه‌ی تضاد (ولی/اما)، حروف لاتین.
- ببین کدام گروه نرخ خطا یا F1 بدتری دارد؛ همان‌جا باید بگردیم.
"""),
code("""
GROUPS = {"has a negator (نبود / نمی / نه / بدون)": r"\\bنبود|\\bنمی|\\bنه\\b|بدون",
          "talks about delivery (پیک / ارسال / دیر / تاخیر)": r"\\bپیک|\\bارسال|\\bدیر\\b|\\bتاخیر|\\bتحویل",
          "has a contrast word (ولی / اما / فقط)": r"\\bولی\\b|\\bاما\\b|\\bفقط\\b",
          "has Latin letters": r"[a-z]"}
fn_rate = lambda d: float((d[d.y == 1].pred == 0).mean())
fp_rate = lambda d: float((d[d.y == 0].pred == 1).mean())
rows = [("ALL rows", 1.0, fn_rate(te), fp_rate(te), plib.prf(te.y, te.pred)[2])]
for name, pat in GROUPS.items():
    s_ = te[te.norm.str.contains(pat)]
    rows.append((name, len(s_) / len(te), fn_rate(s_), fp_rate(s_), plib.prf(s_.y, s_.pred)[2]))
g = pd.DataFrame(rows, columns=["group", "share", "missed", "false alarms", "F1"]).set_index("group").round(3)
display(g)
te["len_bin"] = pd.cut(te.norm.str.len(), [0, 10, 30, 80, 200, 500])
lenf1 = pd.Series({str(k): plib.prf(x.y, x.pred)[2] for k, x in te.groupby("len_bin", observed=True)})
lenf1.plot(kind="bar", figsize=(6, 3), title="F1 by comment length (characters)"); plt.tight_layout(); plt.show()
"""),
md("""
### ۲) نمونه‌ی خطاها را بخوان
- ۱۰ false alarm و ۶ شکایت از دست‌رفته؛ خودت بخوان.
- بسیاری از false alarmها در واقع برچسب غلط دارند: مدل درست می‌گوید، برچسب اشتباه است.
"""),
code("""
fp, fn = te[(te.y == 0) & (te.pred == 1)], te[(te.y == 1) & (te.pred == 0)]
print(f"false alarms: {len(fp)}; by star rating {fp.rating.value_counts().sort_index().to_dict()}")
print("a sample of 10 false alarms (normalized text, stars, score):")
for r in fp.sample(10, random_state=plib.SEED).itertuples():
    print(f"  {int(r.rating):2d} stars  p={r.p:.2f}  {r.norm[:95]}")
print(f"\\nmissed complaints: {len(fn)}; sample of 6:")
for r in fn.sample(6, random_state=plib.SEED).itertuples():
    print(f"  {int(r.rating):2d} stars  p={r.p:.2f}  {r.norm[:95]}")
"""),
md("""
### ۲b) نظرهای امتیاز ۶ (وعده‌ی چالش‌های ۲ و ۳)
- این نظرها از آموزش و از عدد اصلی بیرون‌اند؛ اینجا فقط می‌بینیم مدل چه فکری درباره‌شان دارد.
- مقایسه با ستاره‌ی ۸ و ۴ نشان می‌دهد ستاره‌ی ۶ وسط دو دنیاست.
"""),
code("""
te6["p"] = m1.predict_proba(plib.featurize(te6.norm))[:, 1]
te6["pred"] = (te6.p >= T).astype(int)
neg_words = GROUPS["has a negator (نبود / نمی / نه / بدون)"]
print(f"{len(te6)} test comments with 6 stars (official label 0, never used above)")
print(f"flagged as negative: {te6.pred.mean():.3f} at T={T} and {(te6.p >= 0.5).mean():.3f} at 0.50 "
      f"| for comparison 8-star rows {te[te.rating == 8].pred.mean():.3f}, 4-star rows {te[te.rating == 4].pred.mean():.3f}")
print(f"share with a negator word: {te6.norm.str.contains(neg_words).mean():.3f} "
      f"(8-star rows {te[te.rating == 8].norm.str.contains(neg_words).mean():.3f}, 4-star rows {te[te.rating == 4].norm.str.contains(neg_words).mean():.3f})")
for title, part in (("flagged (p >= T)", te6[te6.pred == 1]), ("not flagged", te6[te6.pred == 0])):
    print(f"sample of 5 {title}:")
    for r in part.sample(5, random_state=plib.SEED).itertuples():
        print(f"  p={r.p:.2f}  {r.norm[:95]}")
"""),
md("""
### ۳) یک اصلاح: ویژگی‌های v2 برای جمله‌های تضادی
- v2 = v1 + کلمات بعد از آخرین کلمه‌ی تضاد با پیشوند جدا.
- همان مدل و همان threshold؛ فقط ویژگی عوض می‌شود. نتیجه را صادقانه بخوان (طبق فصل، جواب نداد).
"""),
code("""
contrast = te.norm.str.contains(GROUPS["has a contrast word (ولی / اما / فقط)"])
m2 = LogisticRegression(C=4, max_iter=300).fit(plib.featurize(tr.norm, version=2), tr.y)
te["p2"] = m2.predict_proba(plib.featurize(te.norm, version=2))[:, 1]
te["pred2"] = (te.p2 >= T).astype(int)
rows = []
for name, mask in (("all test rows", np.ones(len(te), bool)), ("contrast-word rows", contrast.to_numpy())):
    s_ = te[mask]
    a, b = plib.prf(s_.y, s_.pred), plib.prf(s_.y, s_.pred2)
    rows.append((name, *a, *b))
pd.DataFrame(rows, columns=["rows", "v1 P", "v1 R", "v1 F1", "v2 P", "v2 R", "v2 F1"]).set_index("rows").round(3)
"""),
md("""
### ۴) drift: زمان مدل را خراب می‌کند؟
- مدل مستقر (آموزش ۲۰۲۰–۲۰۲۲) را نیم‌سال به نیم‌سال روی validation و test می‌سنجیم.
- ستون‌ها: سهم منفی، میانگین امتیاز، PSI نسبت به امتیازهای ۲۰۲۳، نرخ کلمات ندیده (OOV) و F1.
"""),
code("""
pool = sp[(sp.split != "train") & (sp.rating != 6)].copy()
pool["p"] = m1.predict_proba(plib.featurize(pool.norm))[:, 1]
pool["half"] = pool.ts.dt.year.astype(str) + "H" + ((pool.ts.dt.month > 6) + 1).astype(str)
ref = pool[pool.split == "val"].p.to_numpy()
train_vocab = {w for s_ in tr.norm for w in s_.split()}
rows = []
for h, gp in pool.groupby("half"):
    toks = [w for s_ in gp.norm for w in s_.split()]
    rows.append((h, len(gp), gp.y.mean(), gp.p.mean(), plib.psi(ref, gp.p.to_numpy()),
                 float(np.mean([w not in train_vocab for w in toks])), plib.prf(gp.y, (gp.p >= T).astype(int))[2]))
mon = pd.DataFrame(rows, columns=["period", "n", "neg share", "mean score", "PSI", "OOV words", "F1 @0.43"]).set_index("period").round(3)
display(mon)
mon[["F1 @0.43", "PSI", "OOV words"]].plot(figsize=(8, 3), marker="o", title="Monitoring per half year"); plt.tight_layout(); plt.show()
"""),
md("""
### 🎯 خودت امتحان کن
از بین false alarmها چندتا احتمال بیش از ۰٫۸ دارند و چندتا امتیاز ۱۰ دارند؟ این چه می‌گوید؟
"""),
code("""
# TODO: count rows of `fp` with p >= 0.8 and with rating == 10
# (fp.p >= 0.8).sum(), (fp.rating == 10).sum()
"""),
md("""
### جمع‌بندی
- خطاها را گروه‌بندی و بخوان؛ بخشی از «false alarm»ها در واقع برچسب غلط‌اند.
- هر اصلاح را مثل یک فرضیه با اندازه‌گیری بسنج؛ این یکی جواب نداد و اشکالی ندارد.
- مانیتورینگ ستون‌هایی دارد که بدون برچسب هم کار می‌کنند: PSI و OOV.

[قسمت بعد: بسته‌بندی و سرویس (Colab)](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/p6-package-and-serve.ipynb)
"""),
]
build("notebooks/p5-errors-and-drift.ipynb", number="P5", title="پروژه‌ی واقعی: تحلیل خطا و drift",
      chapter="چالش ۵: تحلیل خطا و drift|project/05-errors-and-drift.html",
      goals=["بفهمیم مدل کدام نظرها را اشتباه می‌کند", "یک اصلاح را صادقانه بسنجیم", "drift را با PSI و OOV ببینیم"],
      packages=[], datasets=["snappfood-comments"], cells=cells)

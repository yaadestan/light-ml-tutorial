import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
from nbkit import build, md, code

cells = [
md("""
### داستان پروژه
- مدل triage برای نظرهای مشتریان اسنپ‌فود: نظر منفی را زود پیدا کنیم و به پشتیبانی بدهیم.
- در این قسمت فقط با **داده‌ی خام کثیف** کار داریم: بازجویی، پاک‌سازی و یک «آبشار ردیف‌ها».
- **توجه:** اولین اجرا حدود **۰٫۵ گیگابایت** (فایل ۴۷۶ مگابایتی `comments.csv`) دانلود می‌کند؛ صبر کن.
"""),
md("""
### قدم ۰: خواندن فایل و پنهان‌کردن اطلاعات شخصی
- `p00_prepare.py` فقط ستون‌های لازم را می‌خواند و یک Parquet فشرده می‌سازد (بار دوم از کش می‌خواند).
- نام کوچک (`sender`) اصلاً خوانده نمی‌شود و شناسه‌ی مشتری فوراً hash می‌شود.
"""),
code("""
# Make the project helpers importable (code/project is a subfolder of code/)
sys.path.insert(0, str(ROOT / "code" / "project"))
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import plib

# p00_prepare.py reads the big CSV once and caches a Parquet (it runs as a script: the first run downloads ~0.5 GB)
raw_path = plib.OUT / "reviews_raw.parquet"
if not raw_path.exists():
    r = subprocess.run([sys.executable, str(ROOT / "code" / "project" / "p00_prepare.py")], capture_output=True, text=True, encoding="utf-8")
    print(r.stdout[-500:] or r.stderr[-800:])
    r.check_returncode()
raw = pd.read_parquet(raw_path)
print(f"raw rows: {len(raw)}")
raw.head()
"""),
md("""
### نگاه اول به ستون‌ها
- `customer` یک نام مستعار ۱۲ حرفی است؛ شناسه‌ی اصلی هیچ‌جا نیست.
- به نوع ستون‌ها نگاه کن: `commentId` باید عدد باشد ولی رشته است (بعداً می‌فهمیم چرا).
"""),
code("""
raw.dtypes.to_frame("dtype").T
"""),
md("""
### مثال کوچک: pipeline متن
- `prepare` = normalize (ی/ک عربی، ZWNJ، رقم‌ها، علامت‌ها) + کوتاه‌کردن حرف‌های کشیده.
- همین تابع در سرویس TypeScript هم عیناً تکرار می‌شود.
"""),
code("""
demo = "كيفيت غذا ۱۲۳ عاااالیییی بود!!"      # Arabic yeh/kaf, Persian digits, stretched letters, punctuation
print("before:", repr(demo))
print("after: ", repr(plib.prepare(demo)))
"""),
md("""
### بازجویی ۱: نوع‌های اشتباه
- شناسه‌هایی که عدد نیستند و تاریخ‌هایی که parse نمی‌شوند.
- این ردیف‌ها «خراب»اند و بعداً کنار گذاشته می‌شوند.
"""),
code("""
bad_id = pd.to_numeric(raw.commentId, errors="coerce").isna()
print(f"[types] commentId that is not a number: {int(bad_id.sum())} rows (the id column contains a piece of comment text)")
print(f"[types] createdDate that failed to parse: {int(raw.createdDate.isna().sum())} rows | rating missing: {int(raw.rating.isna().sum())}")
"""),
md("""
### بازجویی ۲: نوشتار ناهمگون
- ی/ک عربی، ZWNJ و سه نوع رقم کنار هم‌اند.
- normalize کردن، واژگان را چند درصد کوچک می‌کند؟ (روی نمونه‌ی ۳۰۰ هزارتایی؛ چند ثانیه طول می‌کشد)
"""),
code("""
t = raw.commentText.dropna()
share = lambda pat: float(t.str.contains(pat, regex=True).mean())
pd.Series({
    "Arabic yeh (ي)": share("ي"), "Arabic kaf (ك)": share("ك"), "ZWNJ": share(chr(0x200c)),
    "Persian digits": share("[۰-۹]"), "Arabic digits": share("[٠-٩]"), "ASCII digits": share("[0-9]"),
}, name="share of comments").round(3).to_frame()
"""),
code("""
sample = t.sample(300_000, random_state=plib.SEED)
vocab_raw = len({w for s in sample for w in s.split()})
vocab_norm = len({w for s in sample for w in plib.normalize(s).split()})
print(f"distinct words in a 300000-comment sample: raw {vocab_raw} -> normalized {vocab_norm} ({1 - vocab_norm / vocab_raw:.1%} fewer)")
"""),
md("""
### بازجویی ۳: متن خالی و طول‌های عجیب
- چند نظر متن ندارد؟ صدک ۹۹٫۹ طول چقدر است؟
- سهم متن‌های گم‌شده در هر سال (از ۲۰۲۰ به بعد) یکنواخت است یا نه؟
"""),
code("""
n_miss = int(raw.commentText.isna().sum())
n_blank = int((raw.commentText.fillna("x").str.strip() == "").sum())
ln = t.str.len()
print(f"[text] missing {n_miss} ({n_miss / len(raw):.1%}), blank {n_blank}")
print(f"[text] length: median {int(ln.median())}, p99 {int(ln.quantile(.99))}, p99.9 {int(ln.quantile(.999))}, max {int(ln.max())}")
print(f"[text] one or two characters only: {int((ln <= 2).sum())}")
print("[text] missing share by year:", {int(y): round(float(g.commentText.isna().mean()), 3)
                                         for y, g in raw.groupby(raw.createdDate.dt.year) if y >= 2020})
"""),
md("""
### بازجویی ۴: تکراری‌ها
- متن‌های عیناً تکراری و مشتری‌ای که یک متن را چندبار فرستاده.
- بعداً می‌بینیم چرا این برای تقسیم train/test خطرناک است.
"""),
code("""
print(f"[dups] comment texts that already appeared earlier (exact): {int(t.duplicated().sum())} ({t.duplicated().mean():.1%})")
top = t.value_counts().head(3)
print("[dups] most frequent texts:", [(k, int(v)) for k, v in top.items()])
rep = raw.dropna(subset=["commentText"]).groupby(["customer", "commentText"]).size()
print(f"[dups] one customer sending the same text 3+ times: {int((rep >= 3).sum())} (customer, text) pairs, max {int(rep.max())} times")
"""),
md("""
### بازجویی ۵: مقیاس `rating` عوض شده
- جدول سهم هر مقدار rating در هر سال: ببین کدام سال‌ها قابل مقایسه‌اند.
- بر همین اساس فقط از ۲۰۲۰ به بعد را نگه می‌داریم.
"""),
code("""
tab = pd.crosstab(raw.createdDate.dt.year, raw.rating, normalize="index").round(2)
tab = tab.loc[2018:2024]
display(tab)
tab.plot(kind="bar", stacked=True, figsize=(8, 3.5), colormap="viridis", title="Share of each rating value by year")
plt.ylabel("share"); plt.legend(title="rating", bbox_to_anchor=(1, 1)); plt.tight_layout(); plt.show()
"""),
md("""
### پاک‌سازی با آبشار ردیف‌ها
- هر مرحله را جدا اعمال می‌کنیم و تعداد ردیف‌های باقی‌مانده را ثبت می‌کنیم.
- نمودار نشان می‌دهد هر قانون چند ردیف حذف کرد.
"""),
code("""
steps = [("raw", len(raw))]
df = raw[~bad_id & raw.createdDate.notna()].copy()
steps.append(("drop broken rows (type errors)", len(df)))
df = df[df.commentText.notna()]
steps.append(("drop missing text", len(df)))
df = df[df.feeling.isin(["HAPPY", "SAD"])]
steps.append(("keep only HAPPY / SAD labels", len(df)))
df = df[df.createdDate >= "2020-01-01"]
steps.append(("keep 2020-01-01 onward (stable rating scale)", len(df)))
df["norm"] = [plib.prepare(s) for s in df.commentText]
df = df[df.norm.str.len() >= 2]
steps.append(("drop texts that are empty after normalization", len(df)))
wf = pd.DataFrame(steps, columns=["step", "rows"])
wf["change"] = wf.rows.diff().fillna(0).astype(int)
display(wf)
ax = wf.set_index("step").rows.plot(kind="barh", figsize=(8, 3.2), title="Rows left after each cleaning step")
ax.invert_yaxis(); plt.tight_layout(); plt.show()
"""),
md("""
### ساخت جدول تمیز
- ستون هدف `y`: ۱ یعنی نظر منفی (SAD)؛ همان چیزی که پشتیبانی می‌خواهد.
- مرتب‌سازی زمانی و ستون `seen_before` برای تقسیم‌های بعدی.
"""),
code("""
df = df.rename(columns={"createdDate": "ts", "commentText": "text", "code": "vendor"})
df["y"] = (df.feeling == "SAD").astype("int8")            # 1 = negative review (what support wants)
df["year"] = df.ts.dt.year.astype("int16")
df = df.sort_values("ts", kind="stable").reset_index(drop=True)
df["seen_before"] = df.duplicated("norm").astype("int8")      # same normalized text appeared earlier
print(f"rows {len(df)} | negative share {df.y.mean():.3f} | unique normalized texts {df.norm.nunique()} "
      f"| rows whose text already appeared before {int(df.seen_before.sum())} ({df.seen_before.mean():.1%})")
print("negative share by year:", {int(y): round(float(v), 3) for y, v in df.groupby("year").y.mean().items()})
"""),
code("""
import os
cols = ["commentId", "ts", "year", "customer", "text", "norm", "y", "rating", "rate", "status", "vendor", "seen_before"]
dest = plib.OUT / "clean.parquet"
tmp = dest.with_suffix(".parquet.part")
df[cols].to_parquet(tmp, index=False)
os.replace(tmp, dest)            # atomic write: later steps never see a half-written file
print("saved", dest)
"""),
md("""
### 🎯 خودت امتحان کن
سهم نظرهای منفی را در دو گروه حساب کن: `seen_before = 1` و `seen_before = 0`. به نظرت چرا این دو سهم فرق دارند؟
"""),
code("""
# TODO: group df by seen_before and print the negative share (mean of y) of each group
# df.groupby("seen_before").y.agg(["size", "mean"])
"""),
md("""
### جمع‌بندی
- داده‌ی خام همیشه کثیف است: نوع‌های خراب، نوشتار ناهمگون، تکراری، و مقیاس rating که عوض شده.
- هر قانون پاک‌سازی را با آبشار ردیف‌ها ثبت کن تا بشود دفاعش کرد.
- خروجی: `clean.parquet`؛ قسمت بعد: برچسب از کجا می‌آید و نشت داده.

[قسمت بعد: برچسب و نشت داده (Colab)](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/p2-labels-and-leakage.ipynb)
"""),
]
build("notebooks/p1-messy-data.ipynb", number="P1", title="پروژه‌ی واقعی: داده‌ی خام کثیف",
      chapter="مقدمه‌ی پروژه|project/index.html;چالش ۱: داده‌ی خام|project/01-messy-data.html",
      goals=["داده‌ی خام اسنپ‌فود را بازجویی کنیم", "نوشتار فارسی را normalize کنیم", "با آبشار ردیف‌ها جدول تمیز بسازیم"],
      packages=[], datasets=["snappfood-comments"], cells=cells)

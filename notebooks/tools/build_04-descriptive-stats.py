import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
from nbkit import build, md, code, COLAB

NEXT = f"{COLAB}/05-probability-bayes-sigmoid.ipynb"

cells = [
md("""
### قدم ۱: داده‌ی امروز
- طول نظرهای فارسی (تعداد کلمه) را توصیف می‌کنیم.
- ببین: تعداد ردیف‌ها و سهم هر برچسب (۰ منفی، ۱ مثبت، ۲ خنثی).
"""),
code("""
import numpy as np
import pandas as pd
from scipy import stats
from IPython.display import Image, display
from ch01_common import SEED, load_dksf_train

df = load_dksf_train()
df["words"] = df["text"].str.split().str.len()
print("rows:", len(df))
print("label counts:\\n", df["label"].value_counts().sort_index().to_string())
x = df["words"].to_numpy()
"""),
md("""
### قدم ۲: میانگین در برابر median
- میانگین تحت تأثیر دم بلند است، median نه.
- ببین: mean بزرگ‌تر از median است؛ توزیع چوله است.
"""),
code("""
print(f"mean={x.mean():.2f} median={np.median(x):.1f} max={x.max()}")
display(Image(ROOT / "figures" / "ch01_mean_median.png"))
"""),
md("""
### قدم ۳: variance و std
- `ddof=1` یعنی تقسیم بر `n-1` (نمونه، نه جامعه).
- std هم‌واحد با داده است؛ variance نیست.
"""),
code("""
print(f"variance={x.var(ddof=1):.1f} std={x.std(ddof=1):.2f}")
display(Image(ROOT / "figures" / "ch01_std.png"))
"""),
md("""
### قدم ۴: percentile و quantile
- چارک‌ها، IQR و صدک‌های ۹۰ و ۹۹.
- p99 چیزی است که برای حد بالا و هشدار استفاده می‌کنیم.
"""),
code("""
q1, q2, q3 = np.percentile(x, [25, 50, 75])
print(f"quartiles: {q1} {q2} {q3}  IQR={q3 - q1}")
print("p90 / p99:", np.percentile(x, [90, 99]))
display(Image(ROOT / "figures" / "ch01_percentile.png"))
"""),
md("""
### قدم ۵: آمار robust
- MAD، IQR و trimmed mean به outlier حساس نیستند.
- ببین: یک مقدار ۱۰۰۰۰۰ میانگین و std را نابود می‌کند ولی median و MAD را نه (breakdown point).
"""),
code("""
mad = stats.median_abs_deviation(x)
print(f"MAD (raw)={mad}  MAD scaled for normal={stats.median_abs_deviation(x, scale='normal'):.2f}")
print(f"10% trimmed mean={stats.trim_mean(x, 0.1):.2f}")
"""),
code("""
rng = np.random.default_rng(SEED)
small = rng.integers(8, 14, size=11).astype(float)   # eleven typical values
dirty = np.append(small, 100000.0)
rows = []
for name, arr in [("clean", small), ("with one 100000", dirty)]:
    rows.append({"data": name, "mean": arr.mean(), "median": np.median(arr),
                 "std": arr.std(ddof=1), "MAD": stats.median_abs_deviation(arr)})
pd.DataFrame(rows).round(1)
"""),
md("""
### قدم ۶: توزیع و چولگی
- skewness قبل و بعد از `log1p`.
- histogram با بازه‌های لگاریتمی؛ ببین دم راست.
"""),
code("""
print(f"skew(words)={stats.skew(x):.2f}  skew(log1p(words))={stats.skew(np.log1p(x)):.2f}")
bins = [0, 5, 10, 20, 40, 80, 160, 10_000]
counts, edges = np.histogram(x, bins=bins)
pd.Series(counts, index=[f"{int(a)}-{int(b)}" for a, b in zip(edges[:-1], edges[1:])]).plot.bar(figsize=(7, 3), title="Words per review (binned)")
"""),
md("""
### قدم ۷: توزیع نرمال و Poisson
- نمونه‌ی نرمال: mean و median برابر، حدود ۶۸٪ داخل یک std.
- شمار علامت تعجب: اگر Poisson بود mean ≈ var؛ اینجا var خیلی بزرگ‌تر است (overdispersion).
"""),
code("""
n = rng.normal(100, 15, 10000)
print(f"mean={n.mean():.1f} median={np.median(n):.1f} skew={stats.skew(n):.2f}")
within = np.mean(np.abs(n - n.mean()) < n.std())
print(f"share within 1 std: {within:.3f} (theory 0.683)")

ex = df["text"].str.count("!")
print(f"exclamation marks: mean={ex.mean():.3f} var={ex.var():.3f}  (Poisson would have mean ~ var)")
pz = rng.poisson(ex.mean(), len(ex))
print(f"true Poisson, same mean: mean={pz.mean():.3f} var={pz.var(ddof=1):.3f}")
display(Image(ROOT / "figures" / "ch01_distributions.png"))
"""),
md("""
### قدم ۸: همبستگی، Pearson در برابر Spearman
- Pearson رابطه‌ی خطی را می‌سنجد؛ Spearman رابطه‌ی یکنوا (رتبه‌ای) را.
- ببین: یک نقطه‌ی خراب Pearson را به‌شدت پایین می‌کشد (حدود ۰٫۲۷)، ولی Spearman هنوز بالاست (حدود ۰٫۸۱).
"""),
code("""
df["chars"] = df["text"].str.len()
print(f"words vs chars   pearson={df.words.corr(df.chars):.3f} spearman={df.words.corr(df.chars, method='spearman'):.3f}")
a = np.arange(1, 31, dtype=float)
b = np.exp(a / 5)   # perfectly monotonic but curved
print(f"monotonic curve  pearson={np.corrcoef(a, b)[0, 1]:.3f} spearman={stats.spearmanr(a, b).statistic:.3f}")
b2 = b.copy(); b2[-1] = -500.0   # one corrupted point
print(f"curve + 1 outlier pearson={np.corrcoef(a, b2)[0, 1]:.3f} spearman={stats.spearmanr(a, b2).statistic:.3f}")
display(Image(ROOT / "figures" / "ch01_correlation.png"))
"""),
code("""
print("mean words by label (0 neg, 1 pos, 2 neu):")
df.groupby("label")["words"].mean().round(2)
"""),
md("""
### 🎯 خودت امتحان کن
- تمرین ۱ فصل: طول نظر (به حرف) را به‌تفکیک برچسب مقایسه کن: mean، median و MAD.
- کدام برچسب بلندترین نظرها را دارد؟ آیا mean و median همان را می‌گویند؟
"""),
code("""
df["chars"] = df["text"].str.len()
names = {0: "negative", 1: "positive", 2: "neutral"}
for label, g in df.groupby("label"):
    v = g["chars"].to_numpy()
    print(names[label], len(v))   # TODO: add mean, median and MAD of v
"""),
md(f"""
### جمع‌بندی
- برای داده‌ی چوله median و MAD بهتر از mean و std هستند.
- صدک‌ها (p90، p99) پایه‌ی حدها و هشدارها هستند.
- قسمت بعد: [احتمال، Bayes و sigmoid]({NEXT})
"""),
]

build("notebooks/04-descriptive-stats.ipynb", number="4", title="آمار توصیفی: میانگین، پراکندگی، صدک و همبستگی",
      chapter="فصل 1، بخش الف|01-stats-ml-fundamentals.html#sec-1",
      goals=["mean، median، variance و std", "percentile، آمار robust و breakdown point", "توزیع‌ها و همبستگی Pearson/Spearman"],
      packages=[], datasets=["dksf-sentiment"], cells=cells)

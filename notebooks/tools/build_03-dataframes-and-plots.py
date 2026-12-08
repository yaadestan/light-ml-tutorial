import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
from nbkit import build, md, code, COLAB

NEXT = f"{COLAB}/04-descriptive-stats.ipynb"

cells = [
md("""
### قدم ۱: بارگذاری با pandas و polars
- دو کتابخانه‌ی DataFrame کنار هم؛ pandas رایج‌تر، polars سریع‌تر و با نحو شبیه query.
- ببین: shape، dtypeها و schema.
"""),
code("""
import pandas as pd
import polars as pl
import common

pd.set_option("display.width", 140)
pd.set_option("display.max_colwidth", 50)
train_path = common.dataset_file("dksf-sentiment", "train.parquet")
LABELS = {0: "negative", 1: "positive", 2: "neutral"}

pdf = pd.read_parquet(train_path)
pldf = pl.read_parquet(train_path)
print("pandas  shape:", pdf.shape, "| polars shape:", pldf.shape)
print(pdf.dtypes.to_dict())
print(pldf.schema)
pdf.head()
"""),
md("""
### قدم ۲: ستون جدید، انتخاب و فیلتر
- طول متن و نام برچسب را اضافه می‌کنیم.
- فیلتر: نظرهای منفیِ بلندتر از ۳۰۰ حرف.
- ببین: هر دو کتابخانه یک عدد می‌دهند.
- به‌جای `and` / `or` / `not` از `&` / `|` / `~` استفاده کن و هر مقایسه را در پرانتز بگذار (`&` از `==` قوی‌تر است).
"""),
code("""
pdf["n_chars"] = pdf["text"].str.len()
pdf["label_name"] = pdf["label"].map(LABELS)
long_neg_pd = pdf[(pdf["label"] == 0) & (pdf["n_chars"] > 300)]

pldf = pldf.with_columns(
    pl.col("text").str.len_chars().alias("n_chars"),
    pl.col("label").replace_strict(LABELS, return_dtype=pl.String).alias("label_name"),
)
long_neg_pl = pldf.filter((pl.col("label") == 0) & (pl.col("n_chars") > 300))
print("long negative reviews: pandas", len(long_neg_pd), "| polars", long_neg_pl.height)

# `and` / `or` / `not` do not work on whole columns: use & | ~ and parenthesise EVERY comparison
try:
    pdf[(pdf["label"] == 0) and (pdf["n_chars"] > 300)]
except ValueError as err:
    print("`and` on columns fails:", str(err).split(".")[0])
neg_or_long = pdf[(pdf["label"] == 0) | (pdf["n_chars"] > 300)]
not_long_neg = pdf[~((pdf["label"] == 0) & (pdf["n_chars"] > 300))]
print("negative OR long:", len(neg_or_long), "| all rows except long negatives:", len(not_long_neg))
"""),
md("""
### قدم ۳: groupby و aggregate
- تعداد و median طول متن به‌تفکیک برچسب.
"""),
code("""
g_pd = pdf.groupby("label_name").agg(n=("text", "size"), median_chars=("n_chars", "median")).sort_index()
g_pd
"""),
code("""
g_pl = (pldf.group_by("label_name")
        .agg(pl.len().alias("n"), pl.col("n_chars").median().alias("median_chars"))
        .sort("label_name"))
g_pl
"""),
md("""
### قدم ۴: join
- یک جدول وزن به هر برچسب وصل می‌کنیم (`merge` در pandas، `join` در polars).
"""),
code("""
weights = pd.DataFrame({"label_name": ["negative", "positive", "neutral"], "weight": [1.0, 1.0, 2.0]})
joined_pd = pdf.merge(weights, on="label_name", how="left")
joined_pl = pldf.join(pl.from_pandas(weights), on="label_name", how="left")
print("pandas weight sum:", joined_pd["weight"].sum(), "| polars weight sum:", joined_pl["weight"].sum())
"""),
md("""
### قدم ۵: مقدار گمشده و مرتب‌سازی
- `isna`، `fillna(median)`؛ NaN در sort آخر می‌رود.
"""),
code("""
tmp = pd.DataFrame({"x": [3.0, None, 1.0, None, 5.0]})
print("isna count:", int(tmp["x"].isna().sum()), "| fillna(median):", tmp["x"].fillna(tmp["x"].median()).tolist())
print("sorted desc:", tmp.sort_values("x", ascending=False)["x"].tolist(), "(NaN goes last)")
tl = pl.DataFrame({"x": [3.0, None, 1.0, None, 5.0]})
print("polars null_count:", tl["x"].null_count(), "| fill_null(median):", tl["x"].fill_null(tl["x"].median()).to_list())
"""),
md("""
### قدم ۶: سری زمانی (دوچرخه‌ی اشتراکی)
- ایندکس تاریخ، `resample` برای جمع ماهانه، `rolling` برای میانگین متحرک.
- ببین: ۶ مقدار اول rolling-7 برابر NaN است (پنجره هنوز پر نشده).
"""),
code("""
day = common.dataset_file("bike-sharing", "day.csv")
bike = pd.read_csv(day, parse_dates=["dteday"]).set_index("dteday")["cnt"]
print("date range:", bike.index.min().date(), "->", bike.index.max().date(), "| rows:", len(bike))
monthly = bike.resample("MS").sum()   # MS = month start
print("monthly sums, first 3:", monthly.head(3).to_dict())
roll7 = bike.rolling(7).mean()
print("rolling-7 NaNs:", int(roll7.isna().sum()), "| value on 2011-01-08:", round(roll7.loc["2011-01-08"], 1))
print("by weekday (0=Monday) median:", bike.groupby(bike.index.day_of_week).median().to_dict())
"""),
md("""
### قدم ۷: همان کار با polars + lazy
- نتیجه‌ی ماهانه باید با pandas یکی باشد.
- `scan_parquet` یک query plan می‌سازد و یک‌بار اجرا می‌کند.
"""),
code("""
# polars group_by_dynamic / rolling_* assume the time column is sorted and do NOT sort it for you
bl = pl.read_csv(day, try_parse_dates=True).select("dteday", "cnt").sort("dteday")
monthly_pl = bl.group_by_dynamic("dteday", every="1mo").agg(pl.col("cnt").sum())
assert monthly.head(3).tolist() == monthly_pl.head(3)["cnt"].to_list()
print("pandas and polars agree on monthly sums: True")

lazy = (pl.scan_parquet(train_path)
        .filter(pl.col("label") != 2)
        .group_by("label").agg(pl.len().alias("n"))
        .sort("label"))
lazy.collect()
"""),
md("""
### قدم ۸: نمودار با matplotlib
- چپ: سری روزانه + میانگین ۲۸ روزه؛ راست: median به‌تفکیک روز هفته.
- ببین: روند رشد و الگوی فصلی.
"""),
code("""
import matplotlib.pyplot as plt

fig, axes = plt.subplots(1, 2, figsize=(11, 3.6))
axes[0].plot(bike.index, bike.values, lw=0.6, label="daily")
axes[0].plot(bike.index, bike.rolling(28).mean(), lw=2, label="28-day mean")
axes[0].set_title("Daily bike rentals")
axes[0].legend()
bike.groupby(bike.index.day_of_week).median().plot.bar(ax=axes[1])
axes[1].set_title("Median by weekday (0=Monday)")
fig.tight_layout()
plt.show()
"""),
md("""
### 🎯 خودت امتحان کن: تمرین ۱
- چند روز بالاتر از صدک ۹۰ام تعداد کرایه هستند؟ با numpy، pandas و polars؛ باید سه عدد یکسان بگیری.
"""),
code("""
import numpy as np
thr = np.quantile(bike.to_numpy(), 0.9)
n_np = int((bike.to_numpy() > thr).sum())
# TODO: the same count with pandas (bike.quantile) and polars (pl.col("cnt").quantile)
print("threshold:", thr, "| numpy count:", n_np)
"""),
md("""
### 🎯 خودت امتحان کن: تمرین ۲
- سهم نظرهای مثبت را به‌تفکیک چارک طول متن حساب کن (`pd.qcut`).
- حدس بزن: نظرهای بلندتر مثبت‌تر هستند یا منفی‌تر؟
"""),
code("""
sub = pdf[pdf["label"] != 2].copy()
sub["len_q"] = pd.qcut(sub["text"].str.len(), 4, labels=["Q1 short", "Q2", "Q3", "Q4 long"])
sub.groupby("len_q", observed=True)["label"].mean().round(3)
"""),
md(f"""
### جمع‌بندی
- pandas و polars کارهای یکسانی می‌کنند: ستون جدید، فیلتر، groupby، join و سری زمانی.
- نمودار ساده با matplotlib اغلب کافی است.
- قسمت بعد: [آمار توصیفی]({NEXT})
"""),
]

build("notebooks/03-dataframes-and-plots.ipynb", number="3", title="DataFrame با pandas و polars، و نمودار",
      chapter="فصل 0a، بخش‌های ۴ و ۵|00a-python-for-data.html",
      goals=["pandas و polars کنار هم: فیلتر، groupby، join", "سری زمانی: resample و rolling", "رسم نمودار با matplotlib و دو تمرین"],
      packages=[], datasets=["dksf-sentiment", "bike-sharing"], cells=cells)

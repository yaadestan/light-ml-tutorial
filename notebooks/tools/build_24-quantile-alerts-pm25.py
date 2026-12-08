import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
from nbkit import build, md, code

cells = [
md("""
### قدم 1: سؤال
- یک «سطح هشدار» برای PM2.5 روزانه‌ی تهران می‌خواهیم که حدود ۱۰٪ روزها از آن رد شود (`P90`).
- آموزش: ۲۰۱۱ تا ۲۰۱۷؛ آزمون: ۲۰۱۸ تا ۲۰۲۱ (بعدتر در زمان، نگه‌داشته‌شده).
- اولین اجرا فایل Excel را می‌خواند و یک cache می‌سازد (حدود یک دقیقه).
"""),
code("""
import numpy as np
import pandas as pd
from scipy import stats
import matplotlib.pyplot as plt
from IPython.display import Image
from ch07_nice import checked_quantile, nice_ceiling
from ch07_pm25 import MIN_HOURS, load_daily

TARGET = 0.90   # we want a level that ~10% of days exceed
daily = load_daily()
pm = daily["pm25"]
print(f"days: {len(daily)}   usable (>= {MIN_HOURS} measured hours): {pm.notna().sum()}   missing: {pm.isna().mean():.1%}")
train = pm[:"2017-12-31"].dropna()
test = pm["2018-01-01":"2021-12-31"].dropna()
print(f"train 2011-2017: {len(train)} days   test 2018-2021: {len(test)} days")
daily.head()
"""),
md("""
### قدم 2: سطح و P90 در هر سال
- روز فقط اگر ≥ ۱۸ ساعت اندازه‌گیری داشته باشد معتبر است.
- ببین سطح سال‌به‌سال تغییر می‌کند؛ این یعنی پنجره‌ی غلتان لازم است.
"""),
code("""
valid = pm.dropna()
by_year = valid.groupby(valid.index.year)
pd.DataFrame({"mean": by_year.mean(), "P90": by_year.quantile(TARGET), "days": by_year.size()}).round(1).T
"""),
md("""
### قدم 3: فصل‌ها
- P90 هر ماه در سال‌های آموزش: زمستان بسیار بالاتر از تابستان است.
- یک سطح ثابت برای کل سال، زمستان را زیاد و تابستان را کم هشدار می‌دهد.
"""),
code("""
month_p90 = train.groupby(train.index.month).quantile(TARGET)
ax = month_p90.plot.bar(figsize=(7, 3.2))
ax.set_xlabel("calendar month"); ax.set_ylabel("P90 of daily PM2.5 (ug/m3)"); plt.show()
"""),
md("""
### قدم 4: پنج روش برای ساختن سطح
- میانگین + `1.28 sd`، P90 کل روزها، P90 همان فصل، P90 غلتان ۳۶۵ روز، P90 همان فصل در ۳ سال اخیر.
- غلتان یعنی فقط روزهای **قبل** از هر روز (بدون نشت از آینده).
"""),
code("""
def month_distance(a, b):
    d = abs(a - b)
    return min(d, 12 - d)

def same_season(hist, month, q):
    # quantile of the history days within +-1 calendar month of `month`
    near = hist[[month_distance(m, month) <= 1 for m in hist.index.month]]
    return checked_quantile(near, q)

def rolling_level(day, window_days, seasonal):
    # walk-forward: only days strictly BEFORE `day`
    hist = pm[(pm.index < day) & (pm.index >= day - pd.Timedelta(days=window_days))].dropna()
    return same_season(hist, day.month, TARGET) if seasonal else checked_quantile(hist, TARGET)

z = stats.norm.ppf(TARGET)
levels = {
    "mean + 1.28 sd (train)": np.full(len(test), train.mean() + z * train.std(ddof=1)),
    "P90 all days (train)": np.full(len(test), np.quantile(train, TARGET)),
    "P90 same season (train)": np.array([same_season(train, m, TARGET) for m in test.index.month]),
    "P90 rolling last 365 days": np.array([rolling_level(d, 365, False) for d in test.index]),
    "P90 same season, last 3 years": np.array([rolling_level(d, 3 * 365, True) for d in test.index]),
}
print("levels ready:", list(levels))
"""),
md("""
### قدم 5: نرخ عبور، کل و بدترین ماه
- هدف ۱۰٪؛ خطای استاندارد با این تعداد روز حدود ۰٫۰۱ است.
- نرخ کل می‌تواند فصلی بودن را **پنهان** کند؛ ستون `worst_month` را ببین.
"""),
code("""
rows = []
for name, level in levels.items():
    exceed = pd.Series(test.to_numpy() > level, index=test.index)
    monthly = exceed.groupby(exceed.index.month).mean()
    rows.append({"method": name, "exceed_rate": exceed.mean(),
                 "worst_month": f"{monthly.idxmax()} ({monthly.max():.2f})",
                 "best_month": f"{monthly.idxmin()} ({monthly.min():.2f})",
                 "avg_level": float(np.mean(level))})
print(f"target = {1 - TARGET:.0%}; std. error ~ {np.sqrt(TARGET * (1 - TARGET) / len(test)):.3f}")
pd.DataFrame(rows).round(3)
"""),
md("""
### قدم 6: شکل فصل
- سطح‌های مختلف روی داده‌ی آزمون در برابر مقدار واقعی.
"""),
code("""
Image(str(ROOT / "figures" / "ch07_pm25_quantiles.png"))
"""),
md("""
### قدم 7: روش منتخب و رند قشنگ
- P90 همان فصل در ۳ سال اخیر، به بالا و قشنگ رند می‌شود تا قابل‌گفتن باشد.
"""),
code("""
chosen = levels["P90 same season, last 3 years"]
nice_level = np.array([nice_ceiling(v) for v in chosen])
pd.DataFrame({"day": test.index[:4].date, "P90": chosen[:4].round(1),
              "alert at": nice_level[:4], "actual": test.to_numpy()[:4].round(1)})
"""),
code("""
print(f"exceed rate, rounded levels: {np.mean(test.to_numpy() > nice_level):.3f}   (raw: {np.mean(test.to_numpy() > chosen):.3f})")
"""),
md("""
### 🎯 خودت امتحان کن
- تمرین ۴ فصل: P90 همان فصل را با پنجره‌ی ۱، ۲، ۳ و ۵ سال بسنج.
- به نرخ کل، بدترین ماه و میانگین سطح نگاه کن؛ کدام پنجره را انتخاب می‌کنی؟
"""),
code("""
def level_years(day, years):
    hist = pm[(pm.index < day) & (pm.index >= day - pd.Timedelta(days=365 * years))].dropna()
    return same_season(hist, day.month, TARGET)

for years in (1, 3):          # TODO: add 2 and 5
    lv = np.array([level_years(d, years) for d in test.index])
    exceed = pd.Series(test.to_numpy() > lv, index=test.index)
    monthly = exceed.groupby(exceed.index.month).mean()
    print(f"last {years} year(s): exceed={exceed.mean():.3f}  worst month={monthly.max():.2f}  avg level={lv.mean():.1f}")
"""),
md("""
### جمع‌بندی
- برای سطح هشدار، quantile همان فصل از چند سال اخیر بهتر از یک عدد ثابت سالانه است.
- فقط نرخ کل را نگاه نکن؛ بدترین ماه نشان می‌دهد فصلی بودن کجا خراب می‌کند.
- ارزیابی روی بازه‌ی بعدتر در زمان و خطای استاندارد را کنار نرخ‌ها بخوان.

قسمت بعد: [calibration احتمال‌ها](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/25-calibration-basics.ipynb)
"""),
]
build("notebooks/24-quantile-alerts-pm25.ipynb", number="24", title="سطح هشدار آلودگی هوا با quantile",
      chapter="فصل ۷، داده‌ی فارسی: PM2.5 تهران|07-quantile-suggestions.html#sec-4",
      goals=["ساختن سطح هشدار P90 برای PM2.5 روزانه‌ی تهران", "اثر فصل‌ها و پنجره‌ی غلتان بدون نشت از آینده",
             "نگاه به بدترین ماه، نه فقط نرخ کل"],
      packages=[], datasets=["tehran-pm25"], cells=cells)

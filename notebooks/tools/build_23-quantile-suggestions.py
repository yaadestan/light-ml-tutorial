import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
from nbkit import build, md, code

cells = [
md("""
### قدم 1: چرا quantile؟
- می‌خواهیم سقفی بدهیم که فقط در حدود ۲۰٪ هفته‌ها رد شود.
- میانگین و انحراف معیار به یک هفته‌ی پرت (تعطیلات) حساس‌اند؛ quantile نه.
- ده هفته‌ی مصرف یک خانه، هفته‌ی پنجم تعطیل است.
"""),
code("""
import numpy as np
import pandas as pd
from scipy import stats
from scipy.stats import mstats
from IPython.display import Image

# Weekly kWh of one household; the 5th value is a holiday week (house empty)
weeks = np.array([52.0, 48.0, 55.0, 50.0, 4.0, 51.0, 49.0, 53.0, 47.0, 54.0])
mad = stats.median_abs_deviation(weeks, scale="normal")   # MAD * 1.4826
pd.Series({
    "mean": weeks.mean(),
    "median": np.median(weeks),
    "10% trimmed mean": stats.trim_mean(weeks, 0.1),
    "winsorized mean": mstats.winsorize(weeks, limits=(0.1, 0.1)).mean(),
    "robust sigma (scaled MAD)": mad,
    "plain std": weeks.std(ddof=1),
}).round(2).to_frame("value")
"""),
md("""
### قدم 2: P80 و `method=`
- روی نمونه‌ی کوچک، روش درون‌یابی عدد را عوض می‌کند.
- پیش‌فرض (`linear`) معمولاً کافی است؛ فقط بدان که انتخاب وجود دارد.
"""),
code("""
methods = ["linear", "lower", "higher", "nearest", "midpoint", "inverted_cdf", "weibull"]
pd.Series({m: np.quantile(weeks, 0.8, method=m) for m in methods}).round(2).to_frame("P80")
"""),
md("""
### قدم 3: «میانگین + ۲ انحراف» در برابر P80
- هفته‌ی پرت انحراف معیار را باد می‌کند و سقف را بی‌دلیل بالا می‌برد.
- P80 تجربی همان چیزی است که می‌خواستیم.
"""),
code("""
print(f"mean + 2*std       = {weeks.mean() + 2 * weeks.std(ddof=1):.2f}")
print(f"median + 0.84*MADs = {np.median(weeks) + 0.8416 * mad:.2f}   (normal P80 with robust sigma)")
print(f"empirical P80      = {np.quantile(weeks, 0.8):.2f}")
Image(str(ROOT / "figures" / "ch07_mean_sd_vs_quantile.png"))
"""),
md("""
### قدم 4: چرا P80 درست است؟ pinball loss
- زیان نامتقارن: بیشتر از سقف رفتن (`q = 0.8`) چهار برابر گران‌تر از کمتر ماندن حساب می‌شود.
- میانگین این زیان روی یک شبکه از سقف‌های ممکن را بکش؛ کمینه کجاست؟
"""),
code("""
import matplotlib.pyplot as plt

def pinball(y, c, q):
    # under-forecast (y > c) costs q per unit, over-forecast costs (1 - q)
    d = y[:, None] - c[None, :]
    return np.maximum(q * d, (q - 1) * d).mean(axis=0)

grid = np.linspace(40, 60, 401)
loss = pinball(weeks, grid, 0.8)
fig, ax = plt.subplots(figsize=(6, 3.5))
ax.plot(grid, loss)
ax.axvline(np.quantile(weeks, 0.8), color="r", ls="--", label="empirical P80")
ax.axvline(grid[loss.argmin()], color="g", ls=":", label="argmin of pinball loss")
ax.set_xlabel("candidate ceiling (kWh)"); ax.set_ylabel("mean pinball loss (q=0.8)"); ax.legend()
plt.show()
Image(str(ROOT / "figures" / "ch07_pinball.png"))
"""),
md("""
### قدم 5: رند کردن «قشنگ» به بالا
- `53.2` را کسی به خاطر نمی‌سپارد؛ `55` را می‌سپارد.
- `nice_ceiling` به نزدیک‌ترین مضرب ۱، ۲ یا ۵ ضربدر توان ده، **به بالا** رند می‌کند (حداکثر حدود ۱۰٪ بالاتر).
"""),
code("""
from ch07_nice import checked_quantile, nice_ceiling
pd.DataFrame({"value": [0.87, 3.2, 17.4, 53.2, 61.6, 94.0, 101.0, 1234.0]}).assign(nice=lambda d: d.value.map(nice_ceiling))
"""),
md("""
### قدم 6: داده‌ی واقعی، مصرف هفتگی برق یک خانوار
- دقیقه‌به‌دقیقه ← هفتگی به kWh در ۴ دسته؛ هفته‌ای معتبر است که ≥ ۹۵٪ دقیقه‌هایش اندازه‌گیری شده باشد.
- آموزش: ۲۰۰۷ تا ۲۰۰۹؛ آزمون: ۲۰۱۰ (نگه‌داشته‌شده).
- اولین اجرا فایل بزرگ را می‌خواند (کمی طول می‌کشد).
"""),
code("""
from ch07_weekly import CATS, TARGET, build_weekly, rolling_p

weekly = build_weekly()
train = weekly[(weekly.index >= "2007-01-01") & (weekly.index <= "2009-12-31")]
test = weekly[weekly.index >= "2010-01-01"]
print(f"complete weeks: train={len(train)} (2007-2009)  test={len(test)} (2010)")
pd.DataFrame({"train": train.mean(), "test": test.mean()}).round(2)
"""),
md("""
### قدم 7: شش روش برای ساختن بودجه
- میانگین، میانگین + `0.84 sd`، میانه + MAD، P80 کل، P80 همان فصل، P80 غلتان ۵۲ هفته.
- هدف: نرخ عبور حدود ۲۰٪ (`TARGET = 0.8`).
- ستون‌ها: `exceed_rate` (به هدف نزدیک است؟) و `slack_pct` (بودجه چقدر گشاد است؟).
"""),
code("""
def month_distance(a, b):
    d = abs(a - b)
    return min(d, 12 - d)

def p_seasonal(hist, month, q):
    # quantile of history weeks within +-1 calendar month
    near = hist[[month_distance(m, month) <= 1 for m in hist.index.month]]
    return checked_quantile(near, q)

def budget_methods(hist, test_index):
    n = len(test_index)
    mean, sd, med = hist.mean(), hist.std(ddof=1), hist.median()
    sigma = stats.median_abs_deviation(hist, scale="normal")
    z = stats.norm.ppf(TARGET)
    return {
        "mean": np.full(n, mean),
        "mean + 0.84 sd": np.full(n, mean + z * sd),
        "median + 0.84 MADsigma": np.full(n, med + z * sigma),
        "P80 (all weeks)": np.full(n, np.quantile(hist, TARGET)),
        "P80 (same season)": np.array([p_seasonal(hist, m, TARGET) for m in test_index.month]),
    }

rows = []
for cat in CATS:
    sug = budget_methods(train[cat], test.index)
    sug["P80 rolling last 52 weeks"] = rolling_p(weekly[cat], test.index, TARGET, 52)
    actual = test[cat].to_numpy()
    for name, b in sug.items():
        rows.append({"category": cat, "method": name, "exceed_rate": float((actual > b).mean()),
                     "avg_budget": float(b.mean()), "avg_actual": float(actual.mean())})
res = pd.DataFrame(rows)
res["slack_pct"] = 100 * (res.avg_budget / res.avg_actual - 1)
print(f"target exceed = {1 - TARGET:.0%}; std. error of an exceed rate ~ {np.sqrt(TARGET * (1 - TARGET) / len(test)):.2f}")
res.round(3)
"""),
md("""
### قدم 8: مقایسه‌ی دیداری نرخ عبور
- خط قرمز = هدف ۲۰٪. هر میله یک روش.
- با ۵۲ هفته‌ی آزمون، خطای استاندارد حدود ۰٫۰۶ است؛ اختلاف‌های کوچک را بیش‌ازحد تفسیر نکن.
"""),
code("""
pivot = res.pivot(index="method", columns="category", values="exceed_rate")
ax = pivot.plot.bar(figsize=(9, 4))
ax.axhline(1 - TARGET, color="r", ls="--")
ax.set_ylabel("exceed rate on 2010"); plt.xticks(rotation=30, ha="right"); plt.tight_layout(); plt.show()
"""),
md("""
### قدم 9: روش منتخب، P80 غلتان ۵۲ هفته‌ای + رند قشنگ
- رند کردن به بالا نرخ عبور را کمی پایین می‌آورد و بودجه‌ی «قابل‌گفتن» می‌دهد.
"""),
code("""
rows = []
for cat in CATS:
    raw_b = rolling_p(weekly[cat], test.index, TARGET, 52)
    nice_b = np.array([nice_ceiling(b) for b in raw_b])
    act = test[cat].to_numpy()
    rows.append({"category": cat, "exceed raw": np.mean(act > raw_b), "exceed rounded": np.mean(act > nice_b),
                 "avg budget raw": raw_b.mean(), "avg budget rounded": nice_b.mean()})
pd.DataFrame(rows).round(3)
"""),
code("""
raw_b = rolling_p(weekly["water_heater_ac"], test.index, TARGET, 52)
pd.DataFrame({"week ending": test.index[:5].date, "P80": raw_b[:5].round(1),
              "budget": [nice_ceiling(b) for b in raw_b[:5]], "actual": test["water_heater_ac"].to_numpy()[:5].round(1)})
"""),
md("""
### 🎯 خودت امتحان کن
- تمرین ۱ فصل: بودجه‌ی `P95` (هدف نرخ عبور ۵٪) با پنجره‌ی ۵۲ هفته. به ۵٪ می‌رسد؟
- تمرین ۲: طول پنجره (۱۳، ۲۶، ۵۲، ۱۰۴) برای `water_heater_ac`؛ پایداری در برابر تطبیق‌پذیری.
"""),
code("""
# Exercise 1: stricter budget
for cat in CATS:
    b = rolling_p(weekly[cat], test.index, 0.95, 52)
    print(cat, "exceed =", round(float(np.mean(test[cat].to_numpy() > b)), 3))   # TODO: compare with the 5% target

# Exercise 2: window length for water_heater_ac (P80)
for window in [13, 26]:        # TODO: add 52 and 104
    b = rolling_p(weekly["water_heater_ac"], test.index, 0.80, window)
    print(window, "weeks: exceed =", round(float(np.mean(test["water_heater_ac"].to_numpy() > b)), 3), " avg budget =", round(float(b.mean()), 1))
"""),
md("""
### جمع‌بندی
- برای سقف و آستانه، quantile تجربی (با پنجره‌ی غلتان) از «میانگین + k انحراف» مقاوم‌تر است و دقیقاً هدف نرخ عبور را نشانه می‌رود.
- همیشه دو چیز را با هم بسنج: نرخ عبور واقعی و گشادی (گشادی بودجه)؛ pinball loss این دو را یکجا می‌سنجد.
- عدد نهایی را به بالا و «قشنگ» رند کن تا قابل‌گفتن باشد.

قسمت بعد: [هشدار آلودگی هوای تهران با quantile](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/24-quantile-alerts-pm25.ipynb)
"""),
]
build("notebooks/23-quantile-suggestions.ipynb", number="23", title="پیشنهاد سقف با quantile",
      chapter="فصل ۷، بخش‌های ۱ تا ۳ و ۵|07-quantile-suggestions.html#why-quantile;فصل ۷، بودجه‌ی برق|07-quantile-suggestions.html#sec-5",
      goals=["چرا quantile و pinball loss از «میانگین + k انحراف» بهتر است", "رند کردن قشنگ به بالا با nice_ceiling",
             "بودجه‌ی هفتگی برق خانوار با P80 غلتان و ارزیابی روی سال نگه‌داشته‌شده"],
      packages=[], datasets=["household-power"], cells=cells)

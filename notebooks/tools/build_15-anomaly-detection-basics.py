import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
from nbkit import build, md, code

cells = [
md("""### گام ۱: نگاه اول به داده
- ساعت‌های PM2.5 تهران؛ فقط دوره‌ی fit (۱۳۹۲ تا ۱۳۹۶) را می‌بینیم، به سال‌های تست دست نمی‌زنیم.
- به سهم ساعت‌های گمشده در ۲۰۱۱ و ۲۰۱۲ نگاه کن: به همین دلیل از ۲۰۱۳ شروع می‌کنیم."""),
code("""
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from IPython.display import Image, display
from ch04_pm25 import load_pm25_hourly
from ch04_a_look import FIT_START, FIT_END

raw = load_pm25_hourly()
print(f"raw file: {len(raw)} hourly rows, {raw.timestamp.min()} .. {raw.timestamp.max()}")
miss = raw.pm25.isna().groupby(raw.timestamp.dt.year).mean()
print(miss.round(3).to_string())

fit_raw = raw[(raw.timestamp >= FIT_START) & (raw.timestamp < FIT_END)].dropna(subset=["pm25"])
s = fit_raw.set_index("timestamp").pm25
print(f"\\nfit period: {len(s)} hours, median {s.median():.1f}, min {s.min():.1f}, max {s.max():.1f} ug/m3")
"""),
md("""### گام ۲: «معمول» به چه چیزی بستگی دارد؟
- میانه‌ی PM2.5 را بر حسب ساعت، روز هفته و ماه می‌بینیم.
- کدام الگو بیشترین دامنه را دارد؟ ماه. روز هفته تقریباً بی‌اثر است."""),
code("""
by_hour = s.groupby(s.index.hour).median()
by_dow = s.groupby(s.index.day_of_week).median()
by_month = s.groupby(s.index.month).median()
fig, ax = plt.subplots(1, 3, figsize=(12, 3), sharey=True)
for a, ser, t in zip(ax, [by_hour, by_dow, by_month], ["hour of day", "weekday (0=Mon)", "month"]):
    a.bar(ser.index, ser.values); a.set_title(f"median PM2.5 by {t}")
ax[0].set_ylabel("ug/m3"); plt.tight_layout(); plt.show()
print(f"spread (max - min of medians): hour {by_hour.max()-by_hour.min():.1f}, "
      f"weekday {by_dow.max()-by_dow.min():.1f}, month {by_month.max()-by_month.min():.1f}")
"""),
md("""### گام ۳: z-score کلاسیک در برابر robust z
- هشت عدد نزدیک ۱۰ و یک عدد ۹۵: z کلاسیک فقط ۲٫۴۷ می‌شود چون خودِ پرت mean و std را خراب می‌کند.
- robust z با median و MAD تقریباً ۱۱۴ می‌شود. عدد را با ۶۰ هم امتحان کن."""),
code("""
from ch04_exercises import exercise_1
exercise_1()
exercise_1(60.0)
display(Image(filename=str(ROOT / "figures" / "ch04_robust_z.png")))
"""),
md("""### گام ۴: baseline فصلی، یک «سطل» برای هر ماه × ساعت
- عدد ۶۰ در آذر معمول است ولی در اردیبهشت خیلی بالا.
- نوار میانه و P5 تا P95 هر ساعت را برای دو ماه می‌بینیم."""),
code("""
fig, ax = plt.subplots(figsize=(8, 3.5))
for m, c in [(12, "tab:red"), (5, "tab:blue")]:
    g = s[s.index.month == m].groupby(s[s.index.month == m].index.hour)
    ax.plot(g.median(), color=c, label=f"month {m} median")
    ax.fill_between(g.median().index, g.quantile(.05), g.quantile(.95), color=c, alpha=.15)
ax.axhline(60, color="k", ls="--", lw=1); ax.set_xlabel("hour"); ax.set_ylabel("ug/m3"); ax.legend(); plt.show()
display(Image(filename=str(ROOT / "figures" / "ch04_seasonal_bucket.png")))
"""),
md("""### گام ۵: پنج detector روی یک سری
- تقسیم زمانی: fit، سپس calibration، سپس test (بدون نگاه به آینده).
- A و B سراسری، C و D با سطل (روزهفته×ساعت و ماه×ساعت)، E درخت‌های IsolationForest."""),
code("""
from ch04_b_detectors import load, split, make_detectors, merge_alerts, inject, recall, threshold_for_budget, BUDGET
from common import SEED
df = load()
fit, calib, test = split(df)
weeks = (test.timestamp.max() - test.timestamp.min()).days / 7
print(f"fit={len(fit)}  calibration={len(calib)}  test={len(test)}  test weeks={weeks:.0f}")
print(f"median pm25: fit {fit.pm25.median():.1f}, calibration {calib.pm25.median():.1f}, test {test.pm25.median():.1f}")
dets = make_detectors(fit)
print(list(dets))
"""),
md("""### گام ۶: IsolationForest و ادغام alertها
- IsolationForest با برش‌های تصادفی نقطه‌ی پرت را زود جدا می‌کند.
- ساعت‌های flag‌شده‌ی نزدیک به هم (حداکثر ۳ ساعت) باید یک alert شوند، نه ده تا."""),
code("""
display(Image(filename=str(ROOT / "figures" / "ch04_isolation.png")))
flags = pd.Series(pd.to_datetime(["2020-01-01 10:00", "2020-01-01 11:00", "2020-01-01 13:00", "2020-01-01 20:00", "2020-01-02 09:00"]))
for a, b in merge_alerts(flags):
    print(f"alert {a} .. {b}")
display(Image(filename=str(ROOT / "figures" / "ch04_alert_merge.png")))
"""),
md("""### گام ۷: مقایسه‌ی عادلانه با ناهنجاری تزریقی
- سری تست واقعی برچسب ندارد، پس به آن spike و burst با اندازه‌ی معلوم اضافه می‌کنیم.
- همه‌ی detectorها بودجه‌ی یکسان false alert دارند (۱۶ alert در ۱۵۶ هفته). recall را بخوان."""),
code("""
scenarios = [("spike 1h +40", 1, 40), ("spike 1h +80", 1, 80), ("spike 1h +160", 1, 160),
             ("burst 6h +20", 6, 20), ("burst 6h +40", 6, 40)]
budget = round(0.1 * weeks)
rows = {}
for name, fn in dets.items():
    thr = threshold_for_budget(fn(test).to_numpy(), test.timestamp, budget)
    r = {"thr": round(thr, 2)}
    for i, (label, length, size) in enumerate(scenarios):
        inj, spans = inject(test, length, size, n=40, seed=SEED + i)
        r[label] = round(recall(merge_alerts(inj.timestamp[fn(inj) > thr]), spans), 2)
    rows[name] = r
pd.DataFrame(rows).T
"""),
md("""### گام ۸: قاعده‌ی قابل‌استقرار، بدون برچسب
- آستانه = صدک ۹۹٫۹ امتیاز در سال calibration؛ هیچ داده‌ی تستی استفاده نمی‌شود.
- ستون false alerts/week را ببین: detector D (ماه×ساعت) حدود ۰٫۰۶ در هفته دارد، بقیه ۰٫۳ تا ۰٫۴."""),
code("""
out = []
for name, fn in dets.items():
    thr = float(np.nanquantile(fn(calib), BUDGET))
    n_alerts = len(merge_alerts(test.timestamp[fn(test) > thr]))
    out.append({"detector": name, "thr": round(thr, 2), "false alerts/week": round(n_alerts / weeks, 2)})
pd.DataFrame(out).set_index("detector")
"""),
md("""### 🎯 خودت امتحان کن
- ثابت `MERGE_GAP` (الان ۳ ساعت) را عوض کن: تعداد alertها چه می‌شود؟
- یا اندازه‌ی spike را از ۸۰ به ۵۰ ببر و recall detector D را دوباره حساب کن."""),
code("""
# TODO: change the spike size and recompute recall for detector D
size = 80   # try 50
fn = dets["D robust z, month x hour"]
thr = float(np.nanquantile(fn(calib), BUDGET))
inj, spans = inject(test, 1, size, n=40, seed=SEED)
print("recall:", recall(merge_alerts(inj.timestamp[fn(inj) > thr]), spans))
"""),
md("""### جمع‌بندی
- z کلاسیک را پرت‌ها خراب می‌کنند؛ median و MAD مقاوم‌اند.
- «معمول» را سطل‌به‌سطل (ماه×ساعت) تعریف کن؛ مهم‌ترین بهبود همین بود.
- آستانه را با calibration بدون برچسب بگذار و ساعت‌های نزدیک را در یک alert ادغام کن.

قسمت بعد: [ناهنجاری‌های واقعی و baseline هر ایستگاه](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/16-real-extremes-and-stations.ipynb)"""),
]
build("notebooks/15-anomaly-detection-basics.ipynb", number="15", title="تشخیص ناهنجاری: مبانی با PM2.5 تهران",
      chapter="فصل 4، مفاهیم و داده|04-anomaly-detection.html#sec-2;فصل 4، کد اصلی|04-anomaly-detection.html#sec-5",
      goals=["فرق z-score کلاسیک و robust z", "baseline فصلی با سطل ماه×ساعت", "ارزیابی با ناهنجاری تزریقی و آستانه‌ی calibration"],
      packages=[], datasets=["tehran-pm25"], cells=cells)

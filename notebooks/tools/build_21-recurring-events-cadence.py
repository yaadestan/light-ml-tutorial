import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
from nbkit import build, md, code

cells = [
md("""
### قدم 1: چرا «هر ۷ روز» کافی نیست؟
- زندگی واقعی لرزش دارد: آخر هفته، تعطیلی، تأخیر.
- ماهانه هم ثابت نیست: فاصله‌ی «اول هر ماه» می‌شود `28`، `30`، `31`.
- پس باید «فاصله‌ی معمول» و «تلورانس» را از خود داده دربیاوریم.
"""),
code("""
from datetime import date, timedelta
import numpy as np
import pandas as pd

# A weekly habit with +-1 day jitter, and a "1st of every month" habit
rng = np.random.default_rng(42)
start = date(2025, 1, 6)
weekly = [start + timedelta(days=7 * i + int(rng.integers(-1, 2))) for i in range(12)]
monthly = [date(2025, m, 1) for m in range(1, 11)]

for name, ds in [("weekly", weekly), ("monthly", monthly)]:
    gaps = np.diff([d.toordinal() for d in ds])
    print(f"{name:<8} gaps={gaps.tolist()}  mean={gaps.mean():.1f}  median={np.median(gaps):.0f}")
"""),
md("""
### قدم 2: میانه و MAD، گام‌به‌گام
- میانه‌ی فاصله‌ها = «دوره» (در برابر دم‌های پرت مقاوم است).
- `MAD` پراکندگی مقاوم است؛ با `scale="normal"` مثل انحراف معیار خوانده می‌شود.
- تلورانس = `2 × sigma` ولی نه کمتر از ۲ روز و نه بیشتر از ۲۵٪ دوره.
"""),
code("""
from scipy import stats

gaps = np.diff([d.toordinal() for d in sorted(weekly)]).astype(float)
period = np.median(gaps)
sigma = stats.median_abs_deviation(gaps, scale="normal")
tol = min(max(2, 2 * sigma), max(2, 0.25 * period))
on_time = np.abs(gaps - period) <= tol
print("gaps      :", gaps.astype(int).tolist())
print(f"period={period:.0f}  sigma(MAD)={sigma:.2f}  tolerance=+-{tol:.2f}")
print("on time   :", on_time.astype(int).tolist(), f"-> share = {on_time.mean():.2f}")
"""),
md("""
### قدم 3: شکل فصل
- نوار تلورانس دور دوره‌ی ۷ روزه.
- سمت دیگر: ضریب اطمینان با تعداد فاصله‌ها بالا می‌رود (`n / (n + 2)`).
"""),
code("""
from IPython.display import Image
Image(str(ROOT / "figures" / "ch06_gaps_tolerance.png"))
"""),
md("""
### قدم 4: آشکارساز آماده روی چهار مثال
- `cadence_stats` فقط آمار می‌دهد؛ `detect_cadence` با `min_share` تصمیم می‌گیرد.
- مثال تصادفی (noise) باید **رد** شود.
- به `label`، `tolerance_days` و `confidence` نگاه کن.
"""),
code("""
from ch06_cadence import detect_cadence

quarterly = [date(2023, 1, 15), date(2023, 4, 14), date(2023, 7, 17),
             date(2023, 10, 16), date(2024, 1, 15), date(2024, 4, 15)]
noise = [start + timedelta(days=int(x)) for x in np.sort(rng.choice(365, 10, replace=False))]

rows = []
for name, ds in [("weekly", weekly), ("monthly", monthly), ("quarterly", quarterly), ("noise", noise)]:
    c = detect_cadence(ds)
    if c is None:
        rows.append({"series": name, "result": "refused"})
    else:
        rows.append({"series": name, "result": c.label, "period": c.period_days,
                     "tol": round(c.tolerance_days, 1), "on_time": round(c.share_on_time, 2),
                     "confidence": round(c.confidence, 2), "next": c.next_date(sorted(ds)[-1])})
pd.DataFrame(rows)
"""),
md("""
### قدم 5: ضریب اطمینان برای نمونه‌ی کوچک
- ۴ فاصله هرگز مثل ۳۰ فاصله مطمئن نیست.
- `confidence = share × n / (n + 2)`.
"""),
code("""
pd.DataFrame({"n_gaps": [4, 10, 30, 100], "factor n/(n+2)": [round(n / (n + 2), 2) for n in [4, 10, 30, 100]]})
"""),
md("""
### قدم 6: آزمون روی داده‌ای که جوابش را می‌دانیم
- سری‌های منظم (دوره + لرزش + رویداد جاافتاده) و سری‌های تصادفی با همان نرخ می‌سازیم.
- دو عدد مهم: چند درصد منظم‌ها پذیرفته می‌شوند، و چند درصد تصادفی‌ها (false accept).
- با سخت‌تر شدن لرزش، پذیرش پایین می‌آید؛ تصادفی‌ها باید کم بمانند.
"""),
code("""
from ch06_simulation import main as run_simulation
run_simulation()   # 1000 regular + 1000 random series per row
"""),
md("""
### قدم 7: walk-forward
- برای هر رویداد فقط از فاصله‌های **قبلی** پیش‌بینی می‌کنیم، هیچ‌وقت آینده را نمی‌بینیم.
- هر ردیف خروجی: فاصله‌ی واقعی، میانه‌ی گذشته، و سهم «سر وقت».
"""),
code("""
from ch06_walkforward import walk_forward

# Two customers: one regular (~every 14 days), one random
rng2 = np.random.default_rng(1)
day0 = pd.Timestamp("2024-01-01")
reg = day0 + pd.to_timedelta(np.cumsum(14 + rng2.integers(-2, 3, 20)), unit="D")
rnd = day0 + pd.to_timedelta(np.sort(rng2.choice(300, 20, replace=False)), unit="D")
events = pd.concat([pd.DataFrame({"cust": "regular", "day": reg}),
                    pd.DataFrame({"cust": "random", "day": rnd})])

# walk_forward does not return the group key, so run it per customer and tag the rows
wf = pd.concat([walk_forward(g, ["cust"], min_past_gaps=3).assign(cust=name)
                for name, g in events.groupby("cust")], ignore_index=True)
wf.head(8)
"""),
code("""
# Hit = predicted gap within 3 days of the real gap, split by the regularity share
wf["hit"] = (wf.gap - wf.pair_median).abs() <= 3
wf.groupby(wf.share >= 0.6).hit.agg(["mean", "size"]).rename(index={True: "share >= 0.6", False: "share < 0.6"})
"""),
md("""
### 🎯 خودت امتحان کن
- تمرین ۲ فصل: `min_share` را بین `0.5` و `0.9` عوض کن (دوره‌ی ۳۰ روز، لرزش ۲ روز، ۱۰٪ رویداد جاافتاده، ۸ رویداد).
- recall و false accept را کنار هم ببین؛ کدام مقدار را انتخاب می‌کنی؟
"""),
code("""
from ch06_simulation import regular_series, random_series

N = 200
for min_share in [0.5, 0.7, 0.9]:
    rec = fa = 0
    for _ in range(N):
        past, _ = regular_series(period=30, jitter=2.0, skip=0.1, n_events=8)
        # TODO: count how often detect_cadence(past, min_share=min_share) is not None -> rec
        # TODO: do the same on random_series(30, 8) -> fa
    print(f"min_share={min_share}: recall={rec / N:.1%} false-accept={fa / N:.1%}")
"""),
md("""
### جمع‌بندی
- دوره = میانه‌ی فاصله‌ها، تلورانس = از `MAD`؛ نمونه‌ی کوچک را با ضریب اطمینان کم‌اعتبار می‌کنیم.
- آشکارساز را روی داده‌ی شبیه‌سازی‌شده با جواب معلوم می‌آزماییم (recall در برابر false accept).
- ارزیابی همیشه walk-forward است: هیچ نشتی از آینده.

قسمت بعد: [آشکارساز روی داده‌ی واقعی](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/22-cadence-on-real-data.ipynb)
"""),
]
build("notebooks/21-recurring-events-cadence.ipynb", number="21", title="تشخیص رفتار تکرارشونده با تلورانس",
      chapter="فصل ۶، بخش‌های ۱ تا ۳|06-recurring-events.html#cadence-intuition",
      goals=["فاصله‌ی معمول و تلورانس را با میانه و MAD بسازیم", "آشکارساز را روی داده‌ی شبیه‌سازی‌شده با جواب معلوم بیازماییم",
             "پیش‌بینی walk-forward بدون نشت از آینده"],
      packages=[], datasets=[], cells=cells)

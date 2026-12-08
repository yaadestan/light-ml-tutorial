import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
from nbkit import build, md, code

cells = [
md("""### گام ۱: بهترین detector روی داده‌ی واقعی
- detector D (robust z با سطل ماه×ساعت) با آستانه‌ی calibration.
- برچسب نداریم؛ فقط نگاه می‌کنیم و هر alert باید توضیح داشته باشد: چه دیدیم، چه انتظار داشتیم."""),
code("""
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from scipy.stats import median_abs_deviation
from ch04_b_detectors import BUDGET, load, merge_alerts, split

df = load()
fit, calib, test = split(df)
g = fit.groupby("hm").pm25
med, mad = fit.pm25.median(), max(1.0, float(median_abs_deviation(fit.pm25, scale="normal")))  # fallback for an unseen bucket
bmed = g.median()
bmad = g.apply(lambda s: median_abs_deviation(s, scale="normal")).clip(lower=1.0)
z = lambda d: (d.pm25 - d.hm.map(bmed).fillna(med)) / d.hm.map(bmad).fillna(mad)   # signed: + means dirtier than expected
thr = float(np.nanquantile(z(calib).abs(), BUDGET))
test = test.assign(expected=test.hm.map(bmed), z=z(test))
alerts = merge_alerts(test.timestamp[test.z.abs() > thr])
print(f"threshold |z| > {thr:.2f}  ->  {len(alerts)} alerts in {len(test) / 8766:.1f} years")
"""),
md("""### گام ۲: جدول alertها با توضیح
- برای هر alert: شروع، طول، اوج، مقدار مورد انتظار و z.
- به ستون jalali نگاه کن: چند تا در اسفند هستند؟"""),
code("""
rows = []
for a, b in alerts:
    part = test[(test.timestamp >= a) & (test.timestamp <= b)]
    peak = part.loc[part.z.abs().idxmax()]
    rows.append({"start": a, "hours": len(part), "jalali": f"{int(peak.jy)}/{int(peak.jm):02d}/{int(peak.jd):02d}",
                 "peak_pm25": round(peak.pm25), "expected": round(peak.expected), "z": round(peak.z, 1)})
out = pd.DataFrame(rows)
out.reindex(out.z.abs().sort_values(ascending=False).index).head(8)
"""),
md("""### گام ۳: توزیع alertها
- همه «بیش از معمول» هستند، و ۵ از ۹ تا در ماه مارس (اسفند).
- این فرضیه می‌سازد، نه حکم."""),
code("""
out["direction"] = np.where(out.z > 0, "too high", "too low")
print(out.groupby("direction").size().to_string())
out.groupby(out.start.dt.month).size().reindex(range(1, 13), fill_value=0).plot.bar(title="alerts by calendar month", figsize=(6, 2.5))
plt.show()
"""),
md("""### گام ۴: آزمون فرضیه، شب چهارشنبه‌سوری در همه‌ی سال‌ها
- شب سه‌شنبه‌ی قبل از آخرین چهارشنبه‌ی اسفند، ساعت ۱۸ تا ۲۳.
- اگر فقط یک سال بود اتفاق بود؛ اینجا تقریباً هر سال z بالا است (۱۳۹۸ استثناست)."""),
code("""
full = pd.concat([fit, calib, test[fit.columns]]).assign(z=lambda d: (d.pm25 - d.hm.map(bmed).fillna(med)) / d.hm.map(bmad).fillna(mad))
last_wed = full[(full.jm == 12) & (full.dow == 2)].groupby("jy").jd.max()   # dow 2 = Wednesday
last_tue = last_wed - 1
rows = []
for jy, jd in last_tue.items():
    ev = full[(full.jy == jy) & (full.jm == 12) & (full.jd == jd) & (full.hour >= 18)]
    rows.append({"year": jy, "date": ev.timestamp.iloc[0].date(), "max pm25": ev.pm25.max(), "max z": round(ev.z.max(), 1)})
pd.DataFrame(rows).set_index("year")
"""),
md("""### گام ۵: چند ایستگاه، entity یعنی چه؟
- هر ایستگاه سطح عادی خودش را دارد (میانه از ۲۳ تا ۴۲).
- ۱۳ ایستگاه با حداقل ۸۰٪ ساعت‌های موجود."""),
code("""
from ch04_d_stations import station_frame, fit_baseline, MIN_COMPLETE
from ch04_b_detectors import FIT_END, CALIB_END, FIT_START, inject, recall
from ch04_pm25 import load_pm25_stations
from common import SEED

st = load_pm25_stations()
st = st[st.index >= FIT_START]
st = st[st.notna().mean().loc[lambda c: c >= MIN_COMPLETE].index]
frames = {name: station_frame(st[name]) for name in st.columns}
parts = {n: (d[d.timestamp < FIT_END], d[(d.timestamp >= FIT_END) & (d.timestamp < CALIB_END)],
             d[d.timestamp >= CALIB_END].reset_index(drop=True)) for n, d in frames.items()}
print(len(frames), "stations")
pd.Series({n: p[0].pm25.median() for n, p in parts.items()}).sort_values().round(1)
"""),
md("""### گام ۶: یک baseline مشترک یا یکی برای هر ایستگاه؟
- همان detector، همان قاعده‌ی آستانه، spike به اندازه‌ی ۱۲۰ (۴۰ تا برای هر ایستگاه).
- فقط baseline عوض می‌شود: pooled یا per station."""),
code("""
shared = fit_baseline(pd.concat([p[0] for p in parts.values()]))   # ONE baseline for everybody
own = {n: fit_baseline(p[0]) for n, p in parts.items()}            # one baseline PER station

def zs(d, base):
    return ((d.pm25 - d.hm.map(base[0]).fillna(base[0].median())) / d.hm.map(base[1]).fillna(base[1].median())).abs()

results = {}
for label, get_base in [("shared", lambda n: shared), ("per station", lambda n: own[n])]:
    thr = float(np.nanquantile(np.concatenate([zs(p[1], get_base(n)) for n, p in parts.items()]), BUDGET))
    rows = []
    for i, (n, (f, c, t)) in enumerate(parts.items()):
        weeks = (t.timestamp.max() - t.timestamp.min()).days / 7
        fa = len(merge_alerts(t.timestamp[zs(t, get_base(n)) > thr])) / weeks
        inj, spans = inject(t, length=1, size=120, n=40, seed=SEED + i)
        rows.append({"station": n, "median": f.pm25.median(), "false/week": fa,
                     "recall": recall(merge_alerts(inj.timestamp[zs(inj, get_base(n)) > thr]), spans)})
    results[label] = (thr, pd.DataFrame(rows).set_index("station"))
both = results["shared"][1].join(results["per station"][1], suffixes=(" shared", " own")).round(2)
both.sort_values("median shared")
"""),
md("""### گام ۷: نتیجه
- میانگین recall مشترک ۰٫۸۰ و per station ۰٫۷۱؛ یعنی per station همیشه بهتر نیست!
- بدترین ایستگاه را ببین: recall از ۰٫۶۸ به ۰٫۱۰ می‌رسد؛ علتش را در تمرین پایین بررسی کن."""),
code("""
summary = pd.DataFrame({label: {"mean recall": r.recall.mean(), "mean false/week": r["false/week"].mean(),
                                "worst false/week": r["false/week"].max(), "worst recall": r.recall.min()}
                        for label, (_, r) in results.items()}).round(2)
print({k: round(v[0], 2) for k, v in results.items()})
summary
"""),
md("""### 🎯 خودت امتحان کن
- برای بدترین ایستگاه (Farmandari Shar-e-rey) baseline را بررسی کن: MAD سطل‌هایش چقدر است؟
- ایده: ترکیب baseline مشترک و ایستگاهی (مثلاً میانگین دو median)."""),
code("""
# TODO: compare scaled MAD of the worst station with the shared one
worst = "Farmandari Shar-e-rey"
print("own MAD (mean over buckets):", own[worst][1].mean().round(1), " shared:", shared[1].mean().round(1))
"""),
md("""### جمع‌بندی
- detector بدون برچسب فقط alert می‌دهد؛ ارزش آن در توضیح هر alert و آزمون فرضیه‌ها است.
- چند alert اسفند (چهارشنبه‌سوری) واقعی بودند، یعنی «ناهنجاری» ≠ «خطا».
- baseline per entity بدیهی نیست بهتر باشد؛ باید با همان قاعده اندازه گرفت.

قسمت بعد: [NAB، benchmark با برچسب واقعی](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/17-nab-benchmark.ipynb)"""),
]
build("notebooks/16-real-extremes-and-stations.ipynb", number="16", title="ناهنجاری‌های واقعی و baseline هر ایستگاه",
      chapter="فصل 4، ناهنجاری‌های واقعی|04-anomaly-detection.html#sec-6;فصل 4، ایستگاه‌ها|04-anomaly-detection.html#sec-7",
      goals=["توضیح‌دادن هر alert و آزمون فرضیه", "فرضیه‌ی چهارشنبه‌سوری در همه‌ی سال‌ها", "baseline مشترک یا per entity"],
      packages=[], datasets=["tehran-pm25"], cells=cells)

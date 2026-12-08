import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
from nbkit import build, md, code

cells = [
md("""### گام ۱: داده‌ی NAB nyc_taxi با پنجره‌های برچسب‌خورده
- تعداد تاکسی در هر نیم‌ساعت؛ ۵ پنجره‌ی ناهنجاری واقعی (مثل ماراتن، شکرگزاری، برف).
- تقسیم زمانی: fit (تیر تا شهریور)، calibration، test. برچسب‌ها فقط برای اندازه‌گیری‌اند."""),
code("""
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from scipy.stats import median_abs_deviation
from sklearn.ensemble import IsolationForest
from ch04_e_nab_nyc_taxi import load, alerts_from_flags, evaluate, FIT_END, TRAIN_END
from common import SEED

df, windows = load()
train = df[df.timestamp < FIT_END]
calib = df[(df.timestamp >= FIT_END) & (df.timestamp < TRAIN_END)]
test = df[df.timestamp >= TRAIN_END].copy()
print(f"fit rows={len(train)}  calibration rows={len(calib)}  test rows={len(test)}  windows={len(windows)}")
for a, b in windows:
    print(a, "..", b)
"""),
md("""### گام ۲: سری و پنجره‌ها
- چشمی نگاه کن: سری الگوی روزانه‌ی قوی دارد، پس baseline سراسری مناسب نیست."""),
code("""
fig, ax = plt.subplots(figsize=(11, 3))
ax.plot(df.timestamp, df.value, lw=.5)
for a, b in windows: ax.axvspan(a, b, color="red", alpha=.3)
ax.axvline(FIT_END, color="k", ls=":"); ax.axvline(TRAIN_END, color="k", ls=":")
ax.set_ylabel("taxi trips / 30 min"); plt.show()
"""),
md("""### گام ۳: پنج detector
- A و B: z سراسری (کلاسیک و robust)؛ C: robust z با سطل «روزهفته × نیم‌ساعت» (۳۳۶ سطل).
- D و E: IsolationForest روی ویژگی خام، و روی مانده‌ی فصلی."""),
code("""
mu, sd = train.value.mean(), train.value.std()
score_a = lambda d: ((d.value - mu) / sd).abs()
med = train.value.median()
mad = median_abs_deviation(train.value, scale="normal")
score_b = lambda d: ((d.value - med) / mad).abs()
g = train.groupby("slot").value
slot_med = g.median()
slot_mad = g.apply(lambda s: median_abs_deviation(s, scale="normal")).clip(lower=1.0)
score_c = lambda d: ((d.value - d.slot.map(slot_med)) / d.slot.map(slot_mad)).abs()
feats_d = lambda d: d[["value", "hour", "dow"]].to_numpy()
feats_e = lambda d: np.column_stack([(d.value - d.slot.map(slot_med)) / d.slot.map(slot_mad), d.hour, d.dow])
if_d = IsolationForest(n_estimators=200, random_state=SEED).fit(feats_d(train))
if_e = IsolationForest(n_estimators=200, random_state=SEED).fit(feats_e(train))
score_d = lambda d: -if_d.score_samples(feats_d(d))
score_e = lambda d: -if_e.score_samples(feats_e(d))
detectors = {"A global z (mean/std)": score_a, "B global robust z": score_b, "C seasonal robust z": score_c,
             "D IsolationForest raw": score_d, "E IsolationForest + seasonal residual": score_e}
list(detectors)
"""),
md("""### گام ۴: یک قاعده‌ی بدون برچسب برای همه
- آستانه = بزرگ‌ترین امتیاز در calibration؛ alert یعنی چیزی شدیدتر از هرچه قبلاً دیدیم.
- ستون‌ها: چند پنجره از ۵ تا گرفته شد، چند false alert، و تأخیر میانه (ساعت). C بهترین است."""),
code("""
rows = []
for name, fn in detectors.items():
    # label-free rule: max score on the calibration slice (the slice must be clean, see the text)
    thr = float(np.max(fn(calib)))
    alerts = alerts_from_flags(test.loc[fn(test) > thr, "timestamp"])
    det, fa, delay = evaluate(alerts, windows)
    rows.append({"detector": name, "thr": round(thr, 2), "windows": f"{det}/5", "false alerts": fa, "median delay h": round(delay, 1)})
pd.DataFrame(rows).set_index("detector")
"""),
md("""### گام ۵: حساسیت به آستانه
- آستانه‌ی detector C را جارو می‌کنیم: پایین‌تر یعنی همه‌ی پنجره‌ها ولی false alert زیاد.
- هیچ آستانه‌ی جادویی وجود ندارد؛ بودجه‌ی alert تصمیم محصول است."""),
code("""
sc = score_c(test)
rows = []
for thr in [3.5, 5, 8, 10, 15, 20]:
    det, fa, _ = evaluate(alerts_from_flags(test.loc[sc > thr, "timestamp"]), windows)
    rows.append({"thr": thr, "windows": f"{det}/5", "false alerts": fa, "flagged points": int((sc > thr).sum())})
pd.DataFrame(rows).set_index("thr")
"""),
md("""### گام ۶: توضیح‌پذیری
- هر alert با «انتظار X، دیدم Y» می‌آید. شش alert قوی‌تر: همه سال نو (۱ ژانویه) هستند."""),
code("""
top = test.assign(expected=test.slot.map(slot_med), z=((test.value - test.slot.map(slot_med)) / test.slot.map(slot_mad)))
top = top.reindex(top.z.abs().sort_values(ascending=False).index).head(6)
top[["timestamp", "value", "expected", "z"]].round({"expected": 0, "z": 1})
"""),
md("""### گام ۷: چند entity (چند سری NAB)
- یک تابع، برای هر سری baseline غلتان مخصوص خودش (median/MAD از گذشته‌ی همان سری، یک گام شیفت).
- جدول را بخوان: ambient_temperature هیچ پنجره‌ای را نمی‌گیرد. این روش همه‌جا جواب نمی‌دهد."""),
code("""
import json
from common import dataset_file
from ch04_f_nab_entities import SERIES, run
with open(dataset_file("nab", "combined_windows.json"), encoding="utf-8") as fh:
    windows_all = json.load(fh)
rows = []
for name in SERIES:
    det, n, fa, size = run(name, windows_all, window=288, thr=8, k=1)
    rows.append({"entity": name, "points": size, "windows": f"{det}/{n}", "false alerts": fa})
pd.DataFrame(rows).set_index("entity")
"""),
md("""### گام ۸: مورد سخت، machine_temperature
- طول پنجره × آستانه؛ این سلول حدود یک دقیقه طول می‌کشد.
- پنجره‌ی بلندتر یا آستانه‌ی بالاتر پنجره‌ها را از دست می‌دهد، پایین‌تر false alert می‌سازد."""),
code("""
rows = []
for window in [288, 2016]:
    for thr in [6, 10, 20]:
        det, n, fa, _ = run("machine_temperature_system_failure", windows_all, window, thr, k=1)
        rows.append({"window": window, "thr": thr, "windows": f"{det}/{n}", "false alerts": fa})
pd.DataFrame(rows)
"""),
md("""### 🎯 خودت امتحان کن: تمرین ۱ و ۲ فصل
- مثال هشت‌عددی را با آخرین عدد ۶۰ بزن و z کلاسیک و robust را مقایسه کن.
- روی PM2.5: mean/std به جای median/MAD؛ آستانه‌ی ثابت ۴ را هم امتحان کن."""),
code("""
from ch04_exercises import exercise_1, evaluate as eval_pm25
exercise_1(60.0)
# TODO: run eval_pm25("hm", robust=False) and eval_pm25("hm", robust=False, corrupt=True); compare with robust=True
eval_pm25("hm")
"""),
md("""### جمع‌بندی
- روی NAB، robust z فصلی بدون برچسب ۵ از ۵ پنجره را می‌گیرد؛ IsolationForest خام ۰ از ۵.
- آستانه همیشه با بودجه‌ی false alert تعیین می‌شود، نه با عدد جادویی.
- یک تابع برای همه‌ی entityها همیشه کار نمی‌کند؛ باید برای هر سری اندازه گرفت.

قسمت بعد: [پیش‌بینی، baselineها و backtest](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/18-forecasting-baselines-backtest.ipynb)"""),
]
build("notebooks/17-nab-benchmark.ipynb", number="17", title="ناهنجاری روی NAB با برچسب واقعی",
      chapter="فصل 4، NAB|04-anomaly-detection.html#nab;فصل 4، تمرین‌ها|04-anomaly-detection.html#sec-11",
      goals=["مقایسه‌ی پنج detector با یک قاعده‌ی بدون برچسب", "حساسیت به آستانه و توضیح alert", "baseline برای چند entity و موارد شکست"],
      packages=[], datasets=["nab", "tehran-pm25"], cells=cells)

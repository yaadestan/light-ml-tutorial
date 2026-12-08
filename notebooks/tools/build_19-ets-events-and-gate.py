import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
from nbkit import build, md, code

cells = [
md("""### گام ۱: ETS یعنی چه؟
- ETS = میانگین نمایی؛ α کوچک نرم و کند، α بزرگ سریع ولی پرنوسان.
- شکل را ببین، بعد همان را با statsmodels روی log(y) برازش می‌کنیم."""),
code("""
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from IPython.display import Image, display
display(Image(filename=str(ROOT / "figures" / "ch05_ets_alpha.png")))
from ch05_backtest import load, get_cv, wape, CONFIGS
df = load("pm25")
cv = get_cv(df, "pm25")      # cached after the first run; the first run on Colab takes a few minutes
print(len(cv), "forecast rows")
"""),
md("""### گام ۲: سه پیکربندی ETS با statsmodels
- روی log(y)، چون اثر آلودگی ضربی است («×۱٫۵» نه «+۱۵»).
- A,N,N فقط سطح؛ A,N,A با فصل هفتگی؛ A,Ad,A با روند میرا.
- AIC روی آخرین پنجره‌ی آموزش: کمتر بهتر."""),
code("""
from ch05_statsmodels_ets import fit, CONFIGS_ETS
C = CONFIGS["pm25"]
cutoffs = sorted(cv.cutoff.unique())
series = df.set_index("ds").y.asfreq("D")
log_y = np.log(series)
last_train = log_y[log_y.index <= cutoffs[-1]].iloc[-C["INPUT_SIZE"]:]
pd.Series({n: fit(last_train, t, d, s).aic for n, (t, d, s) in CONFIGS_ETS.items()}, name="AIC").round(1)
"""),
md("""### گام ۳: backtest همان سه مدل
- روی همان ۱۲۰ پنجره‌ی statsforecast؛ حدود یک تا دو دقیقه.
- WAPE را با Naive و AutoETS مقایسه کن: مدل پیچیده‌تر الزاماً بهتر نیست."""),
code("""
preds = {name: [] for name in CONFIGS_ETS}
truth = []
for c in cutoffs:
    train = log_y[log_y.index <= c].iloc[-C["INPUT_SIZE"]:]
    truth.append(series[(series.index > c) & (series.index <= c + pd.Timedelta(days=C["H"]))])
    for name, (t, d, s) in CONFIGS_ETS.items():
        preds[name].append(np.exp(fit(train, t, d, s).forecast(C["H"])))
y = pd.concat(truth)
res = {n: wape(y.to_numpy(), pd.concat(p).to_numpy()) for n, p in preds.items()}
res["statsforecast AutoETS"] = wape(cv.y, cv.AutoETS)
res["Naive"] = wape(cv.y, cv.Naive)
pd.Series(res, name="WAPE").round(3)
"""),
md("""### گام ۴: بازه‌ی پارامتریک ۸۰٪ از خود مدل
- برای آخرین پنجره، سه روز اول پیش‌بینی A,N,N با بازه."""),
code("""
r = fit(last_train, None, False, None)
pred = r.get_prediction(start=len(last_train), end=len(last_train) + C["H"] - 1).summary_frame(alpha=0.2)
np.exp(pred[["mean", "pi_lower", "pi_upper"]]).head(3).round(1)
"""),
md("""### گام ۵: رویداد شناخته‌شده، نوروز
- قبل از اینکه به مدل یاد بدهیم، اثر را اندازه می‌گیریم: میانگین ۱۳ روز نوروز نسبت به دوره‌ی کنترل (قبل و بعد).
- ratio کمتر از ۱ یعنی هوا در نوروز تمیزتر است؛ در همه‌ی سال‌ها؟"""),
code("""
from ch04_pm25 import load_pm25_hourly
h = load_pm25_hourly()
h = h[h.timestamp >= "2013-03-21"]
d = h.groupby(h.timestamp.dt.normalize()).agg(pm=("pm25", "mean"), jy=("jy", "first"), jm=("jm", "first"), jd=("jd", "first"))
rows = []
for t in d.index[(d.jm == 1) & (d.jd == 1)]:
    off = (d.index - t).days
    holiday = d.pm[(off >= 0) & (off <= 12)].mean()
    control = d.pm[((off >= -25) & (off <= -12)) | ((off >= 18) & (off <= 30))].mean()
    rows.append({"jalali_year": int(d.jy[t]), "holiday_mean": holiday, "control_mean": control, "ratio": holiday / control})
r = pd.DataFrame(rows).set_index("jalali_year")
print(f"median ratio = {r.ratio.median():.2f}, min = {r.ratio.min():.2f}, max = {r.ratio.max():.2f}, years with ratio < 1: {(r.ratio < 1).sum()} of {len(r)}")
r.round(2)
"""),
md("""### گام ۶: کدام روزها افت را می‌سازند؟
- نسبت میانه‌ی هر روز به میانگین کنترل همان سال، بر حسب فاصله از ۱ فروردین."""),
code("""
ctl = r.control_mean
prof = {}
for t in d.index[(d.jm == 1) & (d.jd == 1)]:
    for o in range(-4, 20):
        day = t + pd.Timedelta(days=o)
        if day in d.index:
            prof.setdefault(o, []).append(d.pm[day] / ctl[int(d.jy[t])])
p = pd.Series({o: float(np.median(v)) for o, v in prof.items()}).sort_index()
p.plot.bar(figsize=(9, 3), title="median ratio to control (0 = 1 Farvardin)"); plt.axhline(1, color="k", lw=.8); plt.show()
"""),
md("""### گام ۷: مدل سبک با و بدون پرچم رویداد
- WAPE روی روزهای نوروز در برابر بقیه‌ی روزها.
- مدل با پرچم باید روی نوروز بهتر شود، نه روی بقیه."""),
code("""
from ch05_light import get_full_cv
from ch05_backtest import wape
df, cvl = get_full_cv("pm25")
ev = cvl.merge(df[["ds", "event"]], on="ds")
rows = []
for m in ["Naive", "AutoETS", "LightNoEvent", "Light"]:
    e, o = ev[ev.event == 1], ev[ev.event == 0]
    rows.append({"model": m, "WAPE Nowruz": wape(e.y, e[m]), "WAPE other days": wape(o.y, o[m]), "n Nowruz": len(e)})
pd.DataFrame(rows).set_index("model").round(3)
"""),
md("""### گام ۸: forecast gate
- پیش‌بینی را فقط وقتی نشان بده که در ۸ پنجره‌ی اخیر (که کامل مشاهده شده‌اند) حداقل ۵٪ از Naive بهتر بوده.
- تصمیم برای origin j فقط از پنجره‌های تمام‌شده استفاده می‌کند، پس نشت آینده ندارد."""),
code("""
from ch05_gate import run_gate, BASELINE, K, MARGIN
for candidate in ["AutoETS", "MSTL", "Light"]:
    g = run_gate(cvl, candidate)
    shown, hidden = g[g.show], g[~g.show]
    print(f"\\n=== {candidate} vs {BASELINE} (K={K}, margin={MARGIN}): windows {len(g)}, shown {len(shown)}, hidden {len(hidden)} (warm-up {int(g.warmup.sum())})")
    for label, part in [("shown", shown), ("hidden", hidden), ("all", g)]:
        if len(part):
            print(f"  {label:7s} WAPE candidate={part.abs_err_candidate.sum()/part.abs_y.sum():.3f}  baseline={part.abs_err_baseline.sum()/part.abs_y.sum():.3f}")
"""),
md("""### گام ۹: مثال دوم، دوچرخه‌های اشتراکی (دو دام)
- فقط دو سال داده: مؤلفه‌ی سالانه را decomposition حفظ می‌کند و باقی‌مانده «مشکوک» کوچک می‌شود.
- تعطیلات رسمی: گذشته را تمیز کن، پیش‌بینی کن، در ضریب تعطیلی ضرب کن."""),
code("""
from ch05_bike_second import clean_holidays, H as H_BIKE
from statsmodels.tsa.seasonal import MSTL
from statsforecast import StatsForecast
from statsforecast.models import AutoETS
import warnings; warnings.filterwarnings("ignore")
bike = load("bike")
y = np.log(bike.set_index("ds").y.asfreq("D"))
print(f"std log(y) {y.std():.3f}, remainder weekly-only {MSTL(y, periods=(7,)).fit().resid.std():.3f}, "
      f"weekly+yearly {MSTL(y, periods=(7, 365)).fit().resid.std():.3f}  # suspiciously small")
"""),
code("""
cvb = get_cv(bike, "bike")
sf = StatsForecast(models=[AutoETS(season_length=7)], freq="D", n_jobs=1)
hol_days = set(bike.loc[bike.event == 1, "ds"])
rows = []
for c in sorted(cvb.cutoff.unique()):
    train = bike[bike.ds <= c]
    truth = bike[(bike.ds > c) & (bike.ds <= c + pd.Timedelta(days=H_BIKE))].set_index("ds").y
    raw = sf.forecast(df=train[["unique_id", "ds", "y"]], h=H_BIKE).set_index("ds").AutoETS
    clean, factor = clean_holidays(train)
    base = sf.forecast(df=clean[["unique_id", "ds", "y"]], h=H_BIKE).set_index("ds").AutoETS
    adj = base.copy()
    for dd in adj.index:
        if dd in hol_days:
            adj[dd] = base[dd] * factor
    rows.append(pd.DataFrame({"y": truth, "raw": raw, "cleaned": base, "cleaned+factor": adj, "is_holiday": [dd in hol_days for dd in truth.index]}))
rb = pd.concat(rows)
pd.DataFrame({v: {"WAPE all": wape(rb.y, rb[v]), "WAPE holidays": wape(rb[rb.is_holiday].y, rb[rb.is_holiday][v]),
                  "WAPE non-holidays": wape(rb[~rb.is_holiday].y, rb[~rb.is_holiday][v])} for v in ["raw", "cleaned", "cleaned+factor"]}).T.round(3)
"""),
md("""### 🎯 خودت امتحان کن: تمرین ۲ فصل
- gate را سخت‌گیرتر یا آسان‌تر کن: K و margin را عوض کن و تعداد پنجره‌های نشان‌داده‌شده را ببین."""),
code("""
for k, margin in [(8, 0.95), (16, 0.95)]:     # TODO: add (8, 1.0) and (8, 0.8)
    g = run_gate(cvl, "Light", k=k, margin=margin)
    s = g[g.show]
    print(f"K={k} margin={margin}: shown {len(s)}/{len(g)}  WAPE on shown = {s.abs_err_candidate.sum()/s.abs_y.sum():.3f}")
"""),
md("""### جمع‌بندی
- رویداد شناخته‌شده را اول اندازه بگیر، بعد وارد مدل کن.
- مدل سبک با پرچم نوروز روی روزهای رویداد بهتر می‌شود.
- forecast gate: فقط وقتی نشان بده که اخیراً از baseline بهتر بوده؛ فقط با پنجره‌های کامل‌شده.

قسمت بعد: [بازه‌ی پیش‌بینی و پوشش واقعی](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/20-prediction-intervals.ipynb)"""),
]
build("notebooks/19-ets-events-and-gate.ipynb", number="19", title="ETS، رویدادها و forecast gate",
      chapter="فصل 5، ETS|05-forecasting.html#sec-5;فصل 5، رویداد شناخته‌شده|05-forecasting.html#known-events;فصل 5، forecast gate|05-forecasting.html#forecast-gate",
      goals=["ETS با statsmodels روی log(y)", "اندازه‌گیری اثر نوروز و افزودن آن به مدل", "forecast gate و مثال دوم دوچرخه"],
      packages=["statsforecast"], datasets=["tehran-pm25", "bike-sharing"], cells=cells)

import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
from nbkit import build, md, code

cells = [
md("""### گام ۱: چرا بازه؟
- پیش‌بینی نقطه‌ای کافی نیست؛ بازه‌ی ۸۰٪ باید در عمل ۸۰٪ پوشش بدهد.
- مدل نقطه‌ای: همان ridge سبک. چهار دستور ساخت بازه را روی پنجره‌های یکسان مقایسه می‌کنیم."""),
code("""
import math, warnings
import numpy as np, pandas as pd
from scipy.stats import norm
from ch05_backtest import CONFIGS, load
from ch05_light import get_full_cv
from ch05_intervals import conformal_quantile, autoets_level_cv, LEVEL, LAG, MIN_FINISHED, RECENT, H
warnings.filterwarnings("ignore")
df, cv = get_full_cv("pm25")        # first run on Colab: a few minutes (cached afterwards)
cutoffs = sorted(cv.cutoff.unique())
print(len(cutoffs), "windows;  nominal level", LEVEL, "%")
"""),
md("""### گام ۲: کوانتیل conformal با دست
- خطاهای نسبی گذشته `|log(y / forecast)|`؛ کوانتیل با تصحیح نمونه‌ی محدود.
- مثال: ۵ خطا و سطح ۸۰٪."""),
code("""
scores = np.array([0.05, 0.30, 0.10, 0.20, 0.15])
print("q (80%) =", conformal_quantile(scores, 0.8))
print("forecast 40 -> interval", round(40 * math.exp(-0.30), 1), "..", round(40 * math.exp(0.30), 1))
"""),
md("""### گام ۳: چهار دستور بازه
- residual: ±z·std خطاهای گذشته؛ conformal: همه‌ی گذشته؛ conformal_recent: فقط ۱۲ پنجره‌ی اخیر.
- parametric: بازه‌ی خود AutoETS. برای پنجره‌ی j فقط پنجره‌های تمام‌شده استفاده می‌شوند (ضد نشت)."""),
code("""
cv_ets = autoets_level_cv(df)
p = LEVEL / 100
z = norm.ppf(0.5 + p / 2)
rel = lambda d: np.abs(np.log(d.y / d.Light)).to_numpy()
rows = []
for j in range(MIN_FINISHED + LAG, len(cutoffs)):
    past = cv[cv.cutoff.isin(cutoffs[: j - LAG + 1])]
    cur = cv[cv.cutoff == cutoffs[j]]
    sd = float((past.y - past.Light).std())
    q = conformal_quantile(rel(past), p)
    recent = cv[cv.cutoff.isin(cutoffs[max(0, j - LAG - RECENT + 1) : j - LAG + 1])]
    q2 = conformal_quantile(rel(recent), p)
    ets = cv_ets[cv_ets.cutoff == cutoffs[j]]
    bounds = {"residual": (cur.Light - z * sd, cur.Light + z * sd),
              "conformal": (cur.Light * np.exp(-q), cur.Light * np.exp(q)),
              "conformal_recent": (cur.Light * np.exp(-q2), cur.Light * np.exp(q2))}
    for name, (lo, hi) in bounds.items():
        rows.append(pd.DataFrame({"method": name, "step": (cur.ds - cur.cutoff).dt.days, "covered": ((cur.y >= lo) & (cur.y <= hi)).astype(float), "width": hi - lo}))
    rows.append(pd.DataFrame({"method": "parametric (AutoETS)", "step": (ets.ds - ets.cutoff).dt.days,
                              "covered": ((ets.y >= ets["AutoETS-lo-80"]) & (ets.y <= ets["AutoETS-hi-80"])).astype(float),
                              "width": ets["AutoETS-hi-80"] - ets["AutoETS-lo-80"]}))
res = pd.concat(rows)
res.groupby("method").agg(coverage=("covered", "mean"), mean_width=("width", "mean")).round(3)
"""),
md("""### گام ۴: پوشش به تفکیک افق
- هدف ۰٫۸۰ است. conformal کلی حدود ۰٫۸۱ و parametric حدود ۰٫۷۷ با عرض بیشتر است.
- روز ۱ و ۲ معمولاً بیش‌پوشش و روز ۳ تا ۵ کم‌پوشش است؛ جدول را بخوان."""),
code("""
res["horizon"] = pd.cut(res.step, [0, 2, 5, 7], labels=["day 1-2", "day 3-5", "day 6-7"])
res.pivot_table(index="method", columns="horizon", values="covered", aggfunc="mean", observed=True).round(3)
"""),
md("""### گام ۵: پوشش در هر فصل، نه فقط میانگین
- زمستان (دسامبر تا فوریه) مقابل بقیه‌ی ماه‌ها برای conformal_recent.
- در زمستان پوشش حدود ۰٫۷۵ است و در بقیه حدود ۰٫۸۳؛ میانگین کل این را پنهان می‌کند."""),
code("""
ds = pd.concat([cv[cv.cutoff == cutoffs[j]].ds for j in range(MIN_FINISHED + LAG, len(cutoffs))]).reset_index(drop=True)
sub = res[res.method == "conformal_recent"].reset_index(drop=True)
winter = ds.dt.month.isin([12, 1, 2]).to_numpy()
print(f"Dec-Feb: {sub.covered[winter].mean():.3f} (n={winter.sum()});  other months: {sub.covered[~winter].mean():.3f} (n={(~winter).sum()})")
"""),
md("""### گام ۶: MAPIE و EnbPI برای پیش‌بینی یک‌روزه
- `TimeSeriesRegressor` با bootstrap بلوکی؛ دو حالت: کالیبره‌ی یک‌بار، یا به‌روزرسانی با هر مقدار مشاهده‌شده.
- آخرین سال تست است؛ حدود یک دقیقه."""),
code("""
from mapie.metrics.regression import regression_coverage_score, regression_mean_width_score
from mapie.regression import TimeSeriesRegressor
from mapie.subsample import BlockBootstrap
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from ch05_mapie_enbpi import build_features, ALPHA, TEST_START
from common import SEED

X, y = build_features(load("pm25"))
train, test = X.index < TEST_START, X.index >= TEST_START
model = make_pipeline(StandardScaler(), Ridge(alpha=1.0))
cvb = BlockBootstrap(n_resamplings=20, n_blocks=10, overlapping=False, random_state=SEED)
y_true = np.exp(y[test].to_numpy())
make = lambda: TimeSeriesRegressor(model, method="enbpi", cv=cvb, agg_function="mean", n_jobs=1)

m = make().fit(X[train], y[train])                      # (a) calibrate once
pred_a, pis_a = m.predict(X[test], confidence_level=1 - ALPHA, ensemble=True)
print(f"train days={train.sum()}  test days={test.sum()}")
"""),
code("""
m = make().fit(X[train], y[train])                      # (b) feed each observed day back
Xt, yt = X[test], y[test]
pred_b, pis_b = np.zeros(len(Xt)), np.zeros((len(Xt), 2, 1))
p0, i0 = m.predict(Xt.iloc[:1], confidence_level=1 - ALPHA, ensemble=True)
pred_b[:1], pis_b[:1] = p0, i0
for step in range(1, len(Xt)):
    m.update(Xt.iloc[step - 1 : step], yt.iloc[step - 1 : step])
    pp, ii = m.predict(Xt.iloc[step : step + 1], confidence_level=1 - ALPHA, ensemble=True)
    pred_b[step : step + 1], pis_b[step : step + 1] = pp, ii
rows = []
for name, pis in [("EnbPI, no update", pis_a), ("EnbPI, with update", pis_b)]:
    iv = np.stack([np.exp(pis[:, 0, 0]), np.exp(pis[:, 1, 0])], axis=1)[:, :, None]
    rows.append({"method": name, "coverage": regression_coverage_score(y_true, iv)[0], "mean width": regression_mean_width_score(iv)[0]})
print(f"MAE ridge = {np.mean(np.abs(y_true - np.exp(pred_a))):.2f}   naive (yesterday) = {np.mean(np.abs(y_true - np.exp(X.loc[test, 'lag1'].to_numpy()))):.2f}")
pd.DataFrame(rows).set_index("method").round(3)
"""),
md("""### 🎯 خودت امتحان کن: تمرین ۳ فصل
- conformal با خطای مطلق به جای نسبی؛ پوشش و عرض را با روش نسبی مقایسه کن."""),
code("""
covered, widths = [], []
for j in range(MIN_FINISHED + LAG, len(cutoffs)):
    past = cv[cv.cutoff.isin(cutoffs[: j - LAG + 1])]
    cur = cv[cv.cutoff == cutoffs[j]]
    q = conformal_quantile((past.y - past.Light).abs().to_numpy(), 0.8)   # TODO: try recent windows only
    covered += list(((cur.y >= cur.Light - q) & (cur.y <= cur.Light + q)))
    widths.append(2 * q)
print(f"absolute-error conformal: coverage={np.mean(covered):.3f}  mean width={np.mean(widths):.1f}")
"""),
md("""### جمع‌بندی
- بازه را با پوشش واقعی روی پنجره‌های بعدی بسنج، نه با ادعای مدل.
- conformal روی خطای نسبی (log) نزدیک‌ترین پوشش به ۸۰٪ را با بازه‌ی باریک‌تر از parametric می‌دهد؛ ولی در زمستان کم‌پوشش است.
- EnbPI با به‌روزرسانی روزانه برای پیش‌بینی یک‌روزه مناسب است.

قسمت بعد: [الگوی خرید و cadence رویدادهای تکرارشونده](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/21-recurring-events-cadence.ipynb)"""),
]
build("notebooks/20-prediction-intervals.ipynb", number="20", title="بازه‌ی پیش‌بینی و پوشش واقعی",
      chapter="فصل 5، بازه‌ی پیش‌بینی|05-forecasting.html#prediction-intervals;فصل 5، EnbPI|05-forecasting.html#enbpi;فصل 5، تمرین‌ها|05-forecasting.html#sec-13",
      goals=["residual و conformal و parametric", "اندازه‌گیری پوشش واقعی به تفکیک افق و فصل", "MAPIE EnbPI"],
      packages=["statsforecast", "mapie"], datasets=["tehran-pm25"], cells=cells)

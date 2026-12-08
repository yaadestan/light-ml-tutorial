import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
from nbkit import build, md, code

cells = [
md("""### گام ۱: داده‌ی روزانه‌ی PM2.5 تهران
- میانگین روزانه از ساعتی‌ها؛ روزی که کمتر از ۱۸ ساعت داده دارد گمشده حساب می‌شود، نه میانگین مغرضانه.
- ستون `event` روزهای نوروز (۱ تا ۱۳ فروردین) است؛ در قسمت بعد استفاده می‌شود."""),
code("""
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from IPython.display import Image, display
from ch05_backtest import load, get_cv, score_table, wape, smape, mase_window, CONFIGS, MODELS

df = load("pm25")
print(f"{len(df)} days: {df.ds.min().date()} .. {df.ds.max().date()}  (mean {df.y.mean():.1f}, min {df.y.min():.1f}, max {df.y.max():.1f} ug/m3)")
df.set_index("ds").y.plot(figsize=(11, 3), lw=.6, ylabel="ug/m3"); plt.show()
"""),
md("""### گام ۲: دو baseline ساده
- Naive: «فردا مثل امروز». SeasonalNaive: «فردا مثل همان روزِ هفته‌ی پیش».
- هر مدلی باید اول از این‌ها بهتر باشد."""),
code("""
y = df.set_index("ds").y
last = y.iloc[-14:-7]; truth = y.iloc[-7:]
naive = pd.Series(y.iloc[-8], index=truth.index)
seasonal = pd.Series(last.to_numpy(), index=truth.index)
print(f"MAE naive={np.abs(truth-naive).mean():.1f}  seasonal naive={np.abs(truth-seasonal).mean():.1f}")
ax = truth.plot(label="actual", marker="o", figsize=(7, 3)); naive.plot(ax=ax, label="naive"); seasonal.plot(ax=ax, label="seasonal naive"); ax.legend(); plt.show()
display(Image(filename=str(ROOT / "figures" / "ch05_baselines.png")))
"""),
md("""### گام ۳: متریک‌ها با دست
- چهار روز، دوره‌ی فصلی ۴: MAE، WAPE، sMAPE، MASE.
- MASE خطا را به خطای seasonal naive درون‌نمونه تقسیم می‌کند؛ زیر ۱ یعنی بهتر از آن."""),
code("""
from ch05_exercises import exercise_1
exercise_1()
display(Image(filename=str(ROOT / "figures" / "ch05_error_metrics.png")))
"""),
md("""### گام ۴: rolling-origin backtest
- ۱۲۰ origin هفتگی؛ هر origin فقط با داده‌ی تا همان روز آموزش می‌بیند و ۷ روز بعد را پیش‌بینی می‌کند.
- اجرای اول روی Colab چند دقیقه طول می‌کشد (statsforecast)؛ نتیجه کش می‌شود."""),
code("""
display(Image(filename=str(ROOT / "figures" / "ch05_rolling_origin.png")))
cv = get_cv(df, "pm25")
cutoffs = sorted(cv.cutoff.unique())
print(f"{len(cutoffs)} windows, first cutoff {pd.Timestamp(cutoffs[0]).date()}, last {pd.Timestamp(cutoffs[-1]).date()}, rows {len(cv)}")
cv.head()
"""),
md("""### گام ۵: جدول امتیاز چهار مدل
- Naive، SeasonalNaive، AutoETS، MSTL با MAE و WAPE و sMAPE و MASE.
- ببین MASE کدام مدل از ۱ کمتر است."""),
code("""
score_table(cv, df).round(3)
"""),
md("""### گام ۶: خطا با افق چطور رشد می‌کند؟
- MAE برای روز ۱، ۳ و ۷ بعد از cutoff.
- پیش‌بینی دورتر سخت‌تر است؛ ولی همه‌ی مدل‌ها به یک اندازه نه."""),
code("""
cv2 = cv.assign(step=(cv.ds - cv.cutoff).dt.days)
by_step = cv2.groupby("step").apply(lambda g: pd.Series({m: np.abs(g.y - g[m]).mean() for m in MODELS}), include_groups=False)
by_step.loc[[1, 3, 7]].round(1)
"""),
md("""### گام ۷: داخل سری چه هست؟ (decomposition)
- MSTL روی log(y): اجزای هفتگی، سالانه، روند و باقی‌مانده.
- مقایسه‌ی std اجزا: سالانه بزرگ‌ترین است، هفتگی کوچک."""),
code("""
from statsmodels.tsa.seasonal import MSTL
ly = np.log(df.set_index("ds").y.asfreq("D"))
res = MSTL(ly, periods=(7, 365)).fit()
print(f"std log(y) {ly.std():.3f} | weekly {res.seasonal['seasonal_7'].std():.3f} | yearly {res.seasonal['seasonal_365'].std():.3f} "
      f"| trend {res.trend.std():.3f} | remainder {res.resid.std():.3f}")
res.plot().set_size_inches(10, 7); plt.show()
names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
wk = np.exp(res.seasonal["seasonal_7"].groupby(ly.index.day_of_week).mean())
print("weekly multiplier:", "  ".join(f"{n} {v:.2f}" for n, v in zip(names, wk)))
print("yearly level (ug/m3):", np.exp(res.trend).resample("YS").mean().round(1).to_dict())
"""),
md("""### گام ۸: مدل سبک، ridge مستقیم چندافقی
- برای هر افق k یک ridge روی log y: دیروز، میانگین ۷ روز، سینوس/کسینوس سالانه، روزهفته، پرچم رویداد.
- بدون بازگشتی؛ همه‌ی ورودی‌ها هنگام پیش‌بینی معلوم‌اند. اجرا چند ده ثانیه."""),
code("""
from ch05_light import get_full_cv
df, cvl = get_full_cv("pm25")
score_table(cvl, df, ["Naive", "SeasonalNaive", "AutoETS", "MSTL", "LightNoEvent", "Light"]).round(3)
"""),
md("""### 🎯 خودت امتحان کن
- تمرین ۴ فصل: تعداد هارمونیک‌های سالانه‌ی مدل سبک را (۰، ۱، ۲، ۴) عوض کن و WAPE را ببین.
- نکته: این سلول چند دقیقه طول می‌کشد؛ اگر وقت نداری فقط ۰ و ۲ را بگذار."""),
code("""
import ch05_light
base = cvl[["unique_id", "ds", "cutoff", "y"]]
for k in (0, 2):          # TODO: try (0, 1, 2, 4)
    ch05_light.K_HARMONICS = k
    out = ch05_light.add_light(base, df, "pm25")
    print(f"yearly harmonics = {k}:  WAPE = {wape(out.y, out.Light):.3f}")
ch05_light.K_HARMONICS = 2
"""),
md("""### جمع‌بندی
- اول baseline ساده؛ مدل پیچیده فقط وقتی ارزش دارد که در backtest از آن بهتر باشد.
- ارزیابی = rolling-origin، هر origin فقط با داده‌ی گذشته، با MAE/WAPE/MASE.
- یک مدل سبک و قابل‌توضیح (ridge + تقویم) رقیب جدی مدل‌های آماده است.

قسمت بعد: [ETS، رویدادها و forecast gate](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/19-ets-events-and-gate.ipynb)"""),
]
build("notebooks/18-forecasting-baselines-backtest.ipynb", number="18", title="پیش‌بینی: baselineها و backtest",
      chapter="فصل 5، baseline و متریک|05-forecasting.html#forecast-baseline;فصل 5، backtest|05-forecasting.html#sec-4;فصل 5، مدل سبک|05-forecasting.html#ridge-light",
      goals=["Naive و SeasonalNaive و متریک‌های خطا", "rolling-origin backtest روی PM2.5 روزانه", "decomposition و مدل ridge سبک"],
      packages=["statsforecast"], datasets=["tehran-pm25"], cells=cells)

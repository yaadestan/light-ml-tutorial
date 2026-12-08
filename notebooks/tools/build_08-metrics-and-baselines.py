import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
from nbkit import build, md, code, COLAB

NEXT = f"{COLAB}/09-ngram-text-classification.ipynb"

cells = [
md("""
### قدم ۱: دقت (accuracy) می‌تواند دروغ بگوید
- در SMS فقط حدود ۱۳٪ پیام‌ها spam هستند.
- ببین: مدلی که همیشه «ham» می‌گوید، دقت بالا دارد ولی هیچ spam‌ای پیدا نمی‌کند.
"""),
code("""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from IPython.display import Image, display
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (average_precision_score, confusion_matrix, f1_score,
                             mean_absolute_error, precision_score, recall_score,
                             roc_auc_score, root_mean_squared_error)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from ch01_common import SEED, load_bike_day, load_sms, load_telco

sms = load_sms()
print(f"spam share={sms.y.mean():.3f}; 'always say ham' accuracy={(sms.y == 0).mean():.3f}, spam found=0")
"""),
md("""
### قدم ۲: confusion matrix
- TP، FP، FN، TN را با دست و با sklearn حساب می‌کنیم.
- precision = «از آنچه گفتم spam، چقدر درست بود»؛ recall = «از spamها چقدر پیدا کردم».
"""),
code("""
y_true = np.array([1, 1, 1, 1, 0, 0, 0, 0, 0, 0])
y_pred = np.array([1, 1, 0, 0, 1, 0, 0, 0, 0, 0])
tn, fp, fn, tp = confusion_matrix(y_true, y_pred).ravel()
print(f"TP={tp} FP={fp} FN={fn} TN={tn}")
print(f"precision = TP/(TP+FP) = {tp}/{tp + fp} = {tp / (tp + fp):.3f}   (sklearn {precision_score(y_true, y_pred):.3f})")
print(f"recall    = TP/(TP+FN) = {tp}/{tp + fn} = {tp / (tp + fn):.3f}   (sklearn {recall_score(y_true, y_pred):.3f})")
p, r = tp / (tp + fp), tp / (tp + fn)
print(f"F1 = 2PR/(P+R) = {2 * p * r / (p + r):.3f}   (sklearn {f1_score(y_true, y_pred):.3f})")
display(Image(ROOT / "figures" / "ch01_confusion_matrix.png"))
"""),
md("""
### قدم ۳: baseline و مدل روی Telco
- baseline: همیشه کلاس اکثریت.
- مدل لجستیک؛ با ROC-AUC و PR-AUC مقایسه می‌کنیم.
- ببین: PR-AUC یک مدل تصادفی برابر نرخ churn است.
"""),
code("""
telco = load_telco()
X = telco[["tenure", "MonthlyCharges", "TotalCharges", "SeniorCitizen"]].fillna(0.0)
y = (telco["Churn"] == "Yes").astype(int)
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, stratify=y, random_state=SEED)
base = DummyClassifier(strategy="most_frequent").fit(Xtr, ytr)
print(f"majority-class baseline: accuracy={base.score(Xte, yte):.3f} recall={recall_score(yte, base.predict(Xte)):.3f}")
model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)).fit(Xtr, ytr)
proba = model.predict_proba(Xte)[:, 1]
print(f"ROC-AUC={roc_auc_score(yte, proba):.3f}  PR-AUC(average precision)={average_precision_score(yte, proba):.3f}  "
      f"(PR-AUC of a random model = churn rate = {yte.mean():.3f})")
"""),
md("""
### قدم ۴: threshold
- آستانه‌ی تصمیم را تغییر می‌دهیم: precision و recall جابه‌جا می‌شوند.
- این یک تصمیم کسب‌وکاری است: خطای کدام نوع گران‌تر است؟
"""),
code("""
rows = []
for t in [0.2, 0.3, 0.5, 0.7]:
    pred = (proba >= t).astype(int)
    rows.append({"threshold": t, "precision": precision_score(yte, pred), "recall": recall_score(yte, pred),
                 "F1": f1_score(yte, pred), "flagged": int(pred.sum())})
thr_df = pd.DataFrame(rows).round(3)
thr_df
"""),
code("""
thr_df.set_index("threshold")[["precision", "recall", "F1"]].plot(marker="o", figsize=(6, 3), title="Threshold trade-off")
"""),
md("""
### قدم ۵: معیارهای خطای عددی
- روی ۴ عدد با دست: MAE، RMSE، MAPE، WAPE، MASE.
- تله‌ی MAPE: وقتی مقدار واقعی کوچک است، خطای درصدی منفجر می‌شود.
"""),
code("""
actual = np.array([100.0, 120.0, 80.0, 110.0])
forecast = np.array([90.0, 130.0, 85.0, 100.0])
err = forecast - actual
print("errors:", err)
print(f"MAE  = mean|e|          = {np.abs(err).mean():.2f}  (sklearn {mean_absolute_error(actual, forecast):.2f})")
print(f"RMSE = sqrt(mean(e^2))  = {np.sqrt((err ** 2).mean()):.2f}  (sklearn {root_mean_squared_error(actual, forecast):.2f})")
print(f"MAPE = mean(|e|/actual) = {(np.abs(err) / actual).mean() * 100:.2f}%")
print(f"WAPE = sum|e|/sum(actual) = {np.abs(err).sum() / actual.sum() * 100:.2f}%")
naive_scale = np.abs(np.diff(actual)).mean()   # in-sample error of 'repeat the previous value'
print(f"MASE = MAE / naive MAE = {np.abs(err).mean():.2f} / {naive_scale:.2f} = {np.abs(err).mean() / naive_scale:.3f}")
print("MAPE trap: actual=1, forecast=11 gives", f"{abs(11 - 1) / 1 * 100:.0f}% while actual=1000, forecast=1010 gives {abs(1010 - 1000) / 1000 * 100:.0f}%")
"""),
md("""
### قدم ۶: baseline برای سری زمانی
- ۶۰ روز آخر دوچرخه‌ها test است.
- naive = دیروز؛ seasonal naive = همان روز هفته‌ی قبل.
- ببین: baseline فصلی معمولاً بهتر است و حد پایین هر مدل بعدی است.
"""),
code("""
bike = load_bike_day()
y_all = bike["cnt"].to_numpy(dtype=float)
train, test = y_all[:-60], y_all[-60:]
history = np.concatenate([train, test])
naive = history[len(train) - 1:-1]       # one-day-ahead: yesterday's value
seasonal = history[len(train) - 7:-7]    # one-day-ahead: same weekday last week
scale = np.abs(np.diff(train)).mean()
rows = []
for name, f in [("naive (yesterday)", naive), ("seasonal naive (7 days ago)", seasonal)]:
    mae = mean_absolute_error(test, f)
    rows.append({"baseline": name, "MAE": mae, "WAPE": np.abs(test - f).sum() / test.sum(), "MASE": mae / scale})
pd.DataFrame(rows).round(3)
"""),
md("""
### قدم ۷: seasonality و trend
- الگوی هفتگی، روند سالانه و الگوی ماهانه.
"""),
code("""
bike["weekday_name"] = bike["dteday"].dt.day_name()
order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
wk = bike.groupby("weekday_name")["cnt"].mean().reindex(order).round(0)
by_year = bike.groupby(bike["dteday"].dt.year)["cnt"].mean().round(0)
by_month = bike.groupby(bike["dteday"].dt.month)["cnt"].mean().round(0)
fig, axes = plt.subplots(1, 3, figsize=(12, 3))
wk.plot.bar(ax=axes[0], title="Mean rentals by weekday")
by_year.plot.bar(ax=axes[1], title="Mean rentals by year")
by_month.plot.bar(ax=axes[2], title="Mean rentals by month")
fig.tight_layout()
plt.show()
"""),
md("""
### 🎯 خودت امتحان کن
- تمرین ۳ فصل: پایین‌ترین threshold که precision ≥ ۰٫۷۰ دارد را روی Telco پیدا کن.
- تمرین ۴: baseline سوم، میانگین ۷ روز آخر، را برای دوچرخه‌ها اضافه کن و با naive مقایسه کن.
"""),
code("""
for t in np.arange(0.30, 0.801, 0.05):
    pred = (proba >= t).astype(int)
    p = precision_score(yte, pred, zero_division=0)
    print(f"t={t:.2f} precision={p:.3f} flagged={pred.sum()}")
    # TODO: stop at the first threshold with precision >= 0.70
"""),
code("""
# TODO: baseline 3 = mean of the last 7 days
avg7 = np.array([history[i - 7:i].mean() for i in range(len(train), len(history))])
# print its MAE and MASE next to the naive baseline
"""),
md(f"""
### جمع‌بندی
- accuracy تنها گمراه‌کننده است؛ precision، recall و PR-AUC را ببین و threshold را آگاهانه انتخاب کن.
- هر پروژه با baseline شروع می‌شود (naive، فصلی)؛ مدل باید از آن بهتر باشد.
- قسمت بعد: [دسته‌بندی متن با n-gram]({NEXT})
"""),
]

build("notebooks/08-metrics-and-baselines.ipynb", number="8", title="معیارهای ارزیابی، baseline و seasonality",
      chapter="فصل 1، بخش هـ|01-stats-ml-fundamentals.html#sec-5",
      goals=["confusion matrix، precision، recall، F1 و threshold", "MAE، RMSE، MAPE، WAPE و MASE", "baseline و seasonality در سری زمانی"],
      packages=[], datasets=["sms-spam", "telco-churn", "bike-sharing"], cells=cells)

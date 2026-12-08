import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
from nbkit import build, md, code, COLAB

NEXT = f"{COLAB}/08-metrics-and-baselines.ipynb"

cells = [
md("""
### قدم ۱: داده‌ی Telco churn
- مشتریانی که رفته‌اند (`Churn=Yes`) را از ویژگی‌های عددی پیش‌بینی می‌کنیم.
- ببین: نرخ churn (کلاس نامتعادل).
"""),
code("""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from IPython.display import SVG, Image, display
from sklearn.ensemble import RandomForestRegressor
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import (KFold, StratifiedKFold, TimeSeriesSplit,
                                     cross_val_score, train_test_split)
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler
from sklearn.tree import DecisionTreeClassifier
from ch01_common import SEED, load_bike_day, load_telco

telco = load_telco()
num_cols = ["tenure", "MonthlyCharges", "TotalCharges", "SeniorCitizen"]
X = telco[num_cols].fillna(0.0)
y = (telco["Churn"] == "Yes").astype(int)
print(f"telco rows={len(X)}  churn rate={y.mean():.3f}")
"""),
md("""
### قدم ۲: train / validation / test
- ۶۰/۲۰/۲۰ با `stratify` تا نرخ churn در هر بخش یکسان بماند.
- test را فقط یک‌بار و آخر سر لمس می‌کنیم.
"""),
code("""
display(SVG(filename=str(ROOT / "figures" / "ch01_split.svg")))
X_tmp, X_test, y_tmp, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=SEED)
X_train, X_val, y_train, y_val = train_test_split(X_tmp, y_tmp, test_size=0.25, stratify=y_tmp, random_state=SEED)
pd.DataFrame({"n": [len(y_train), len(y_val), len(y_test)],
              "churn_rate": [y_train.mean(), y_val.mean(), y_test.mean()]},
             index=["train", "val", "test"]).round(3)
"""),
md("""
### قدم ۳: overfitting با عمق درخت
- هرچه درخت عمیق‌تر، دقت train بالا می‌رود ولی val نه.
- ببین: فاصله‌ی train و val.
"""),
code("""
rows = []
for depth in [1, 2, 4, 8, 16, None]:
    tree = DecisionTreeClassifier(max_depth=depth, random_state=SEED).fit(X_train, y_train)
    rows.append({"depth": str(depth), "train_acc": tree.score(X_train, y_train), "val_acc": tree.score(X_val, y_val)})
depth_df = pd.DataFrame(rows).round(3)
depth_df.set_index("depth").plot(marker="o", figsize=(6, 3), title="Tree depth: train vs validation accuracy")
depth_df
"""),
md("""
### قدم ۴: همان ماجرا با چندجمله‌ای
- ۲۰ نقطه‌ی نویزی از یک سینوس؛ درجه‌ی ۱ و ۳ و ۱۵.
- ببین: درجه‌ی ۱۵ خطای train را صفر می‌کند ولی از «حقیقت» دور می‌شود.
- bias و variance را در شکل ببین.
"""),
code("""
rng = np.random.default_rng(SEED)
xs = np.sort(rng.uniform(0, 1, 20))[:, None]
ys = np.sin(2 * np.pi * xs[:, 0]) + rng.normal(0, 0.25, 20)
xv = np.linspace(0.02, 0.98, 200)[:, None]
yv = np.sin(2 * np.pi * xv[:, 0])   # the noise-free truth

fig, axes = plt.subplots(1, 3, figsize=(12, 3), sharey=True)
for ax, degree in zip(axes, [1, 3, 15]):
    m = make_pipeline(PolynomialFeatures(degree), StandardScaler(), LinearRegression()).fit(xs, ys)
    tr_err = mean_absolute_error(ys, m.predict(xs))
    va_err = mean_absolute_error(yv, m.predict(xv))
    ax.scatter(xs[:, 0], ys, s=15)
    ax.plot(xv[:, 0], m.predict(xv), "r")
    ax.set_ylim(-1.6, 1.6)
    ax.set_title(f"degree={degree}: train {tr_err:.2f}, vs truth {va_err:.2f}")
fig.tight_layout()
plt.show()
display(Image(ROOT / "figures" / "ch01_bias_variance.png"))
"""),
md("""
### قدم ۵: cross-validation
- ۵ بخش؛ میانگین و std دقت نشان می‌دهد نتیجه چقدر پایدار است.
- `StratifiedKFold` نسبت کلاس‌ها را در هر fold حفظ می‌کند.
"""),
code("""
model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
for name, cv in [("KFold", KFold(5, shuffle=True, random_state=SEED)),
                 ("StratifiedKFold", StratifiedKFold(5, shuffle=True, random_state=SEED))]:
    scores = cross_val_score(model, X, y, cv=cv, scoring="accuracy")
    print(f"{name:16s} folds={np.round(scores, 3)} mean={scores.mean():.3f} std={scores.std():.3f}")
"""),
md("""
### قدم ۶: leakage، انتخاب ویژگی قبل از split
- ۲۰۰۰ ستون نویز خالص و برچسب تصادفی؛ هیچ‌چیز قابل یادگیری نیست (دقت درست = ۰٫۵).
- روش غلط: ویژگی‌ها را با همه‌ی داده انتخاب کن، بعد CV بزن؛ دقت دروغین بالا می‌رود.
- روش درست: انتخاب ویژگی داخل `Pipeline`.
"""),
code("""
Xn = rng.normal(size=(100, 2000))   # 2000 columns of pure noise
yn = rng.integers(0, 2, 100)         # random labels
cv = StratifiedKFold(5, shuffle=True, random_state=SEED)
lm = LogisticRegression(max_iter=1000)
Xsel = SelectKBest(f_classif, k=20).fit_transform(Xn, yn)   # WRONG: sees the labels of every fold
wrong = cross_val_score(lm, Xsel, yn, cv=cv).mean()
right = cross_val_score(make_pipeline(SelectKBest(f_classif, k=20), lm), Xn, yn, cv=cv).mean()
print(f"leaky selection accuracy={wrong:.3f}  honest pipeline accuracy={right:.3f}  (truth: 0.5)")
"""),
md("""
### قدم ۷: split زمانی
- برای سری زمانی نباید آینده در train باشد.
- ببین: `KFold` شافل‌شده خطا را خوش‌بینانه نشان می‌دهد؛ `TimeSeriesSplit` واقعی‌تر است.
- (RandomForest با ۲۰۰ درخت؛ چند ثانیه طول می‌کشد.)
"""),
code("""
bike = load_bike_day()
feats = ["instant", "temp", "hum", "windspeed", "weekday", "workingday"]
Xb, yb = bike[feats], bike["cnt"]
rf = RandomForestRegressor(n_estimators=200, random_state=SEED, n_jobs=1)
shuffled = cross_val_score(rf, Xb, yb, cv=KFold(5, shuffle=True, random_state=SEED), scoring="neg_mean_absolute_error")
ts = cross_val_score(rf, Xb, yb, cv=TimeSeriesSplit(5), scoring="neg_mean_absolute_error")
print(f"random KFold MAE={-shuffled.mean():.0f}   TimeSeriesSplit MAE={-ts.mean():.0f}")
print("TimeSeriesSplit folds (train rows -> test rows):")
for tr, te in TimeSeriesSplit(5).split(Xb):
    print(f"  train 0..{tr[-1]:3d} -> test {te[0]}..{te[-1]}")
"""),
md("""
### 🎯 خودت امتحان کن
- در قدم ۶ مقدار `k` را از ۲۰ به ۵ و ۲۰۰ تغییر بده. دقت «غلط» چطور تغییر می‌کند؟
- چرا پاسخ درست همیشه نزدیک ۰٫۵ می‌ماند؟
"""),
code("""
for k in [5, 20, 200]:
    # TODO: compute the leaky accuracy for this k (SelectKBest on all data, then cross_val_score)
    pass
"""),
md(f"""
### جمع‌بندی
- فقط روی داده‌ای که مدل ندیده ارزیابی کن؛ هر مرحله‌ی یادگیرنده (حتی انتخاب ویژگی) داخل pipeline و داخل fold.
- train خوب و val بد یعنی overfitting؛ برای سری زمانی split زمانی بزن.
- قسمت بعد: [معیارهای ارزیابی و baseline]({NEXT})
"""),
]

build("notebooks/07-split-leakage-overfitting.ipynb", number="7", title="Split، leakage، overfitting و cross-validation",
      chapter="فصل 1، بخش د|01-stats-ml-fundamentals.html#sec-4",
      goals=["train/validation/test و split زمانی", "overfitting با درخت و چندجمله‌ای", "cross-validation و leakage"],
      packages=[], datasets=["telco-churn", "bike-sharing"], cells=cells)

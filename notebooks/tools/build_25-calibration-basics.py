import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
from nbkit import build, md, code

cells = [
md("""
### قدم 1: چرا calibration؟
- مدل می‌گوید «۸۰٪ ریزش»؛ آیا از هر ۱۰۰ مشتری با این عدد واقعاً ۸۰ نفر می‌روند؟
- اگر عدد را در تصمیم (هزینه، آستانه) به کار ببریم، باید **صادق** باشد.
- داده: ریزش مشتری مخابرات (Telco).
"""),
code("""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from IPython.display import Image
from ch08_data import load_telco, make_preprocessor, split_three
from common import SEED

X, y = load_telco()
X_train, X_cal, X_test, y_train, y_cal, y_test = split_three(X, y)
print(f"rows: train={len(X_train)} cal={len(X_cal)} test={len(X_test)}")
print(f"churn rate: train={y_train.mean():.3f} cal={y_cal.mean():.3f} test={y_test.mean():.3f}")
"""),
md("""
### قدم 2: سه بخش، نه دو بخش
- train برای مدل، **cal** فقط برای calibrator، test دست‌نخورده برای نمره.
- اگر calibrator همان ردیف‌های آموزش مدل را ببیند، خودش را فریب می‌دهد.
"""),
md("""
### قدم 3: دو امتیاز احتمال، Brier و log loss
- Brier = میانگین `(p - y)²`؛ log loss وقتی مدل مطمئنِ اشتباه است بسیار سخت‌گیر است.
- شکل: جریمه بر حسب احتمالی که مدل به کلاس درست داده.
"""),
code("""
from sklearn.metrics import brier_score_loss, log_loss
Image(str(ROOT / "figures" / "ch08_brier_logloss.png"))
"""),
code("""
# Same idea by hand on 3 predictions for a true churner (y = 1)
p = np.array([0.9, 0.5, 0.1])
print("Brier   :", ((p - 1) ** 2).round(3))
print("logloss :", (-np.log(p)).round(3))
"""),
md("""
### قدم 4: دو مدل، یکی همیشه خوش‌کالیبره و یکی نه
- رگرسیون لجستیک معمولاً خوب است.
- جنگل تصادفی با درخت‌های کاملاً رشدکرده، احتمال‌ها را به ۰ و ۱ هل می‌دهد (بیش‌ازحد مطمئن).
"""),
code("""
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

prep = make_preprocessor(X)
logreg = make_pipeline(prep, LogisticRegression(max_iter=1000))
forest = make_pipeline(prep, RandomForestClassifier(n_estimators=300, min_samples_leaf=1, random_state=SEED, n_jobs=1))
logreg.fit(X_train, y_train)
forest.fit(X_train, y_train)
print("both fitted on the train slice only")
"""),
md("""
### قدم 5: ECE و گزارش کامل
- `ECE` = میانگین وزنی فاصله‌ی «نرخ واقعی» و «احتمال پیش‌بینی‌شده» در هر سطل.
- خط پایه‌ی «همیشه نرخ ریزش آموزش» را هم بگذار؛ مدل باید از آن بهتر باشد.
"""),
code("""
from sklearn.metrics import average_precision_score, roc_auc_score

def ece(y_true, p, n_bins=10):
    # weighted mean |observed rate - mean prediction| per bin
    bins = np.linspace(0, 1, n_bins + 1)
    idx = np.clip(np.digitize(p, bins[1:-1]), 0, n_bins - 1)
    return float(sum((idx == b).mean() * abs(y_true[idx == b].mean() - p[idx == b].mean())
                     for b in range(n_bins) if (idx == b).any()))

yt = y_test.to_numpy()
scores = {}

def report(name, p):
    scores[name] = {"brier": brier_score_loss(yt, p), "logloss": log_loss(yt, p), "ece": ece(yt, p),
                    "roc_auc": roc_auc_score(yt, p), "pr_auc": average_precision_score(yt, p)}
    return p

base = np.full(len(yt), y_train.mean())
scores["constant (base rate)"] = {"brier": brier_score_loss(yt, base), "logloss": log_loss(yt, base)}
probs = {"logreg": report("logreg", logreg.predict_proba(X_test)[:, 1]),
         "forest (raw)": report("forest (raw)", forest.predict_proba(X_test)[:, 1])}
pd.DataFrame(scores).T.round(4)
"""),
md("""
### قدم 6: جنگل را calibrate کن
- `FrozenEstimator` = مدل دست نمی‌خورد؛ فقط یک نگاشت روی خروجی‌اش یاد می‌گیریم، روی بخش cal.
- `sigmoid` (دو پارامتر)، `isotonic` (پله‌ای، انعطاف‌پذیر)، `temperature` (یک پارامتر).
- ببین Brier و log loss چقدر پایین می‌آیند، و ROC AUC تقریباً ثابت می‌ماند.
"""),
code("""
from sklearn.calibration import CalibratedClassifierCV
from sklearn.frozen import FrozenEstimator

for method in ["sigmoid", "isotonic", "temperature"]:
    cal = CalibratedClassifierCV(FrozenEstimator(forest), method=method)
    cal.fit(X_cal, y_cal.to_numpy())    # numpy y: sklearn 1.9.1 'temperature' fails on a Series with a shifted index
    probs[f"forest + {method}"] = report(f"forest + {method}", cal.predict_proba(X_test)[:, 1])
pd.DataFrame(scores).T.round(4)
"""),
md("""
### قدم 7: نمودار reliability
- محور افقی: احتمال پیش‌بینی‌شده؛ عمودی: نرخ واقعی. خط‌چین = کامل.
- منحنی جنگل خام S‌شکل است؛ بعد از calibration به قطر نزدیک می‌شود.
"""),
code("""
from sklearn.calibration import calibration_curve

fig, ax = plt.subplots(figsize=(6, 6))
ax.plot([0, 1], [0, 1], "k--", label="perfect")
for name, p in probs.items():
    frac_pos, mean_pred = calibration_curve(yt, p, n_bins=10, strategy="quantile")
    ax.plot(mean_pred, frac_pos, marker="o", label=name)
ax.set_xlabel("mean predicted probability"); ax.set_ylabel("observed churn rate"); ax.legend()
plt.show()
"""),
code("""
# The same idea as a table, raw forest, 5 equal-count bins
frac_pos, mean_pred = calibration_curve(yt, probs["forest (raw)"], n_bins=5, strategy="quantile")
pd.DataFrame({"mean predicted": mean_pred.round(3), "observed": frac_pos.round(3)})
"""),
code("""
Image(str(ROOT / "figures" / "ch08_reliability_methods.png"))
"""),
md("""
### 🎯 خودت امتحان کن
- تمرین ۳ فصل: به‌جای بخش cal جدا، `CalibratedClassifierCV(forest, method="isotonic", cv=5)` روی train+cal.
- Brier و log loss را با نسخه‌ی جدا مقایسه کن.
"""),
code("""
X_fit = pd.concat([X_train, X_cal])
y_fit = pd.concat([y_train, y_cal]).to_numpy()
# TODO: cv_cal = CalibratedClassifierCV(forest, method="isotonic", cv=5).fit(X_fit, y_fit)
# TODO: p = cv_cal.predict_proba(X_test)[:, 1]; compare brier_score_loss(yt, p) and log_loss(yt, p)
"""),
md("""
### جمع‌بندی
- ROC AUC فقط ترتیب را می‌سنجد؛ برای «عدد صادق» باید Brier، log loss و reliability را دید.
- calibrator را روی بخشی جدا از آموزش مدل بساز و فقط یک بار روی test امتحان کن.
- جنگل معمولاً نیاز به calibration دارد؛ لجستیک معمولاً نه.

قسمت بعد: [آستانه، shadow mode و calibration روی متن فارسی](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/26-calibration-threshold-shadow.ipynb)
"""),
]
build("notebooks/25-calibration-basics.ipynb", number="25", title="احتمال‌هایی که بشود به آن‌ها اعتماد کرد",
      chapter="فصل ۸، بخش‌های ۱ تا ۲ و داده‌ی Telco|08-calibration.html#sec-1;فصل ۸، Telco|08-calibration.html#telco",
      goals=["Brier، log loss، ECE و نمودار reliability", "جنگل تصادفی بیش‌ازحد مطمئن و calibration با sigmoid، isotonic و temperature",
             "جدا کردن بخش calibration از آموزش و آزمون"],
      packages=[], datasets=["telco-churn"], cells=cells)

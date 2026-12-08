import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
from nbkit import build, md, code

cells = [
md("""
### یادداشت داده
- داده‌ی اسنپ‌فود حدود **۰٫۵ گیگابایت** است؛ اولین اجرا روی Colab دانلود و cache می‌شود (چند دقیقه).
- برای سرعت، از هر بازه‌ی زمانی یک نمونه‌ی تصادفی می‌گیریم (۱۵۰ هزار آموزش، ۵۰ هزار calibration، ۱۰۰ هزار آزمون).
"""),
md("""
### قدم 1: مسئله و برچسب
- پیش‌بینی «مشتری ناراضی» (`feeling = SAD`) از متن نظر فارسی.
- ستون `rating` را **ویژگی نمی‌کنیم**: برچسب تقریباً کامل از آن می‌آید (نشت).
"""),
code("""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from IPython.display import Image
from ch08_snapp_data import load_labeled, time_split

df = load_labeled()
print(f"labeled reviews (HAPPY/SAD with text): {len(df):,}")
print(pd.crosstab(df.rating.round().astype(int), df.y.map({0: "HAPPY", 1: "SAD"})))
"""),
code("""
# Unhappy share by year: the world drifts, which is why we split by TIME
df.groupby(df.created.dt.year).y.agg(["mean", "size"]).round(3).T
"""),
md("""
### قدم 2: تقسیم زمانی
- مدل روی قدیمی‌ترین‌ها، calibration روی سال بعد، آزمون روی جدیدترین‌ها.
- این دقیقاً شبیه زندگی واقعی است: مدل امروز را با داده‌ی دیروز می‌سازیم.
"""),
code("""
parts = time_split(df)
for name, part in parts.items():
    print(f"{name:<5} {part.created.min().date()} .. {part.created.max().date()}  n={len(part):,}  unhappy share={part.y.mean():.3f}")
X = {k: v.text.to_numpy() for k, v in parts.items()}
y = {k: v.y.to_numpy() for k, v in parts.items()}
"""),
md("""
### قدم 3: سه مدل خطی روی n-gram حرف
- `HashingVectorizer` با n-gram حرفی ۲ تا ۴: بدون واژگان، و غلط املایی هم بیشتر n-gramهایش را حفظ می‌کند.
- لجستیک، لجستیک `balanced` (احتمال‌ها را باد می‌کند) و SVM خطی (اصلاً احتمال ندارد).
"""),
code("""
from sklearn.feature_extraction.text import HashingVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.svm import LinearSVC

def make(clf):
    return make_pipeline(
        HashingVectorizer(analyzer="char_wb", ngram_range=(2, 4), n_features=2**18, alternate_sign=False, norm="l2"),
        clf)

models = {
    "logistic": make(LogisticRegression(C=3.0, max_iter=300)),
    "logistic balanced": make(LogisticRegression(C=3.0, max_iter=300, class_weight="balanced")),
    "linear SVM": make(LinearSVC(C=0.3)),
}
for m in models.values():
    m.fit(X["train"], y["train"])
print("fitted:", list(models))
"""),
md("""
### قدم 4: امتیازها قبل و بعد از calibration
- هر مدل را خام و با سه روش calibration (روی بخش ۲۰۲۳) می‌سنجیم.
- به `mean p` نگاه کن: باید به نرخ واقعی ناراضی‌ها در آزمون نزدیک باشد.
- `balanced` در حالت خام بد است؛ SVM خام اصلاً احتمال ندارد.
"""),
code("""
from sklearn.calibration import CalibratedClassifierCV, calibration_curve
from sklearn.frozen import FrozenEstimator
from sklearn.metrics import average_precision_score, brier_score_loss, log_loss, roc_auc_score

def ece(y_true, p, n_bins=10):
    idx = np.clip(np.digitize(p, np.linspace(0, 1, n_bins + 1)[1:-1]), 0, n_bins - 1)
    return float(sum((idx == b).mean() * abs(y_true[idx == b].mean() - p[idx == b].mean())
                     for b in range(n_bins) if (idx == b).any()))

scores, probs = {}, {}
def report(name, p):
    probs[name] = p
    yt = y["test"]
    scores[name] = {"brier": brier_score_loss(yt, p), "logloss": log_loss(yt, p), "ece": ece(yt, p),
                    "roc_auc": roc_auc_score(yt, p), "pr_auc": average_precision_score(yt, p), "mean p": p.mean()}

print(f"real unhappy share on test: {y['test'].mean():.3f}")
for mname, model in models.items():
    if hasattr(model, "predict_proba"):
        report(f"{mname} raw", model.predict_proba(X["test"])[:, 1])
    for method in ["sigmoid", "isotonic", "temperature"]:
        cal = CalibratedClassifierCV(FrozenEstimator(model), method=method)
        cal.fit(X["cal"], y["cal"])    # numpy y on purpose (see sklearn 1.9.1 note in the chapter)
        report(f"{mname} + {method}", cal.predict_proba(X["test"])[:, 1])
pd.DataFrame(scores).T.round(4)
"""),
md("""
### قدم 5: reliability قبل و بعد
- جدول: ۸ سطل هم‌تعداد برای مدل `balanced`، خام و با isotonic.
- نمودار: چپ لجستیک‌ها؛ راست SVM با سه روش.
"""),
code("""
for key in ["logistic balanced raw", "logistic balanced + isotonic"]:
    frac, mean_pred = calibration_curve(y["test"], probs[key], n_bins=8, strategy="quantile")
    print(key); print(pd.DataFrame({"mean predicted": mean_pred.round(3), "observed": frac.round(3)}).T.to_string(), "\\n")
"""),
code("""
fig, axes = plt.subplots(1, 2, figsize=(11, 5))
for ax, keys in zip(axes, [["logistic raw", "logistic balanced raw", "logistic balanced + isotonic"],
                           ["linear SVM + sigmoid", "linear SVM + isotonic", "linear SVM + temperature"]]):
    ax.plot([0, 1], [0, 1], "k--", label="perfect")
    for name in keys:
        f, m = calibration_curve(y["test"], probs[name], n_bins=10, strategy="quantile")
        ax.plot(m, f, marker="o", label=name)
    ax.set_xlabel("mean predicted probability"); ax.set_ylabel("observed unhappy share"); ax.legend(loc="upper left")
plt.show()
"""),
md("""
### قدم 6: آستانه از روی هزینه
- هر نظری که مدل علامت بزند، یک کارمند پشتیبانی می‌خواند (هزینه ۱) و اگر ناراضی بود به‌موقع می‌رسیم (ارزش ۸).
- سود هر `TP` = `7`، زیان هر `FP` = `1` ← آستانه‌ی نظری `p* = FP/(FP+TP) = 0.125`.
- اعداد هزینه **ساختگی** هستند؛ در کار واقعی اعداد خودت را بگذار.
"""),
code("""
from sklearn.metrics import confusion_matrix, make_scorer, precision_score, recall_score
from sklearn.model_selection import TunedThresholdClassifierCV
from common import SEED

model = models["logistic"]           # same pipeline the chapter's threshold script fits
ROUTE_COST, SAVE_VALUE = 1.0, 8.0    # invented numbers, made explicit
GAIN_TP = SAVE_VALUE - ROUTE_COST
LOSS_FP = ROUTE_COST
print(f"gain per caught unhappy review = {GAIN_TP:.0f}, loss per wasted routing = {LOSS_FP:.0f}")
print(f"theoretical threshold p* = {LOSS_FP / (LOSS_FP + GAIN_TP):.3f}")

def profit(y_true, y_pred):
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()
    return float(tp * GAIN_TP - fp * LOSS_FP)
"""),
md("""
### قدم 7: تنظیم آستانه روی بخش calibration
- `TunedThresholdClassifierCV` با `cv="prefit"`: مدل ثابت می‌ماند، فقط آستانه‌ی بیشینه‌کننده‌ی سود پیدا می‌شود.
- روی cal تنظیم می‌کنیم، نه روی test.
"""),
code("""
tuned = TunedThresholdClassifierCV(model, scoring=make_scorer(profit), cv="prefit", refit=False, thresholds=200
                                   ).fit(X["cal"], y["cal"])
thr = float(tuned.best_threshold_)
print(f"tuned threshold on the calibration slice: {thr:.3f}")
"""),
md("""
### قدم 8: سیاست‌ها روی آزمون
- پنج سیاست: هیچ‌کس، همه، `0.5`، آستانه‌ی نظری، آستانه‌ی تنظیم‌شده.
- ستون `profit` را ببین: آستانه‌ی `0.5` پیش‌فرض است نه بهینه.
"""),
code("""
x_te, y_te = X["test"], y["test"]
p_te = model.predict_proba(x_te)[:, 1]
print(f"test: {len(y_te):,} reviews, {y_te.sum():,} unhappy")
policies = [("route nobody", None), ("route everyone", 0.0), ("threshold 0.50", 0.5),
            ("threshold 0.125 (theory)", LOSS_FP / (LOSS_FP + GAIN_TP)), (f"threshold {thr:.3f} (tuned)", thr)]
rows = []
for name, t in policies:
    pred = np.zeros_like(y_te) if t is None else (p_te >= t).astype(int)
    rows.append({"policy": name, "routed": int(pred.sum()), "precision": precision_score(y_te, pred, zero_division=0),
                 "recall": recall_score(y_te, pred, zero_division=0), "profit": profit(y_te, pred)})
pd.DataFrame(rows).round(3)
"""),
md("""
### قدم 9: shadow mode
- champion (آستانه‌ی `0.5`، سیستم فعلی) تصمیم می‌گیرد؛ challenger (آستانه‌ی تنظیم‌شده) فقط **ثبت** می‌شود.
- وقتی برچسب‌ها رسید، سود challenger را بازپخش می‌کنیم.
- bootstrap زوجی: اختلاف پایدار است یا شانس؟ فقط اگر کران پایین بازه > ۰ باشد ارتقا می‌دهیم.
"""),
code("""
champ = (p_te >= 0.5).astype(int)
chall = (p_te >= thr).astype(int)
print(f"the two policies decide the same on {(champ == chall).mean():.1%} of reviews")

def row_profit(y_true, pred):
    return np.where(pred == 1, np.where(y_true == 1, GAIN_TP, -LOSS_FP), 0.0)

diff = row_profit(y_te, chall) - row_profit(y_te, champ)
print(f"challenger - champion profit on the replayed stream: {diff.sum():.0f}")
rng = np.random.default_rng(SEED)
boots = np.array([diff[rng.integers(0, len(diff), len(diff))].sum() for _ in range(2000)])   # paired bootstrap
lo, hi = np.percentile(boots, [2.5, 97.5])
print(f"95% paired-bootstrap interval: [{lo:.0f}, {hi:.0f}] -> {'promote' if lo > 0 else 'do not promote yet'}")
"""),
md("""
### قدم 10: آیا مدل در هر فصل هنوز صادق است؟
- برای هر سه‌ماهه‌ی آزمون: نرخ واقعی، میانگین احتمال پیش‌بینی‌شده و Brier.
- اگر این دو از هم دور شوند، زمان calibration دوباره (پایش در زمان) است.
"""),
code("""
q = parts["test"].created.dt.to_period("Q").astype(str).to_numpy()
rows = [{"quarter": quarter, "n": int((q == quarter).sum()), "real": y_te[q == quarter].mean(),
         "predicted": p_te[q == quarter].mean(), "brier": brier_score_loss(y_te[q == quarter], p_te[q == quarter])}
        for quarter in sorted(set(q))]
pd.DataFrame(rows).round(3)
"""),
code("""
# Where does the model struggle? Recall for unhappy stars (2, 4) and false-positive rate for happy ones
pred = (p_te >= thr).astype(int)
stars = parts["test"].rating.round().astype(int).to_numpy()
pd.DataFrame([{"rating": s, "kind": "unhappy (recall)" if s <= 4 else "happy (false positive rate)",
               "n": int((stars == s).sum()), "routed share": pred[stars == s].mean()} for s in [2, 4, 6, 8, 10]]).round(3)
"""),
md("""
### قدم 11: همین منطق روی داده‌ی جدولی (Telco)
- ریزش مشتری: پیشنهاد نگه‌داشت ۲۰ واحد هزینه دارد، ۴۰٪ پذیرفته می‌شود و ارزش نگه‌داشتن ۲۰۰ است.
- اینجا تقسیم تصادفی داریم؛ آستانه را با cross-validation روی train+cal تنظیم می‌کنیم.
"""),
code("""
from ch08_data import load_telco, make_preprocessor, split_three

Xt, yt = load_telco()
Xt_train, Xt_cal, Xt_test, yt_train, yt_cal, yt_test = split_three(Xt, yt)
Xt_fit = pd.concat([Xt_train, Xt_cal]); yt_fit = pd.concat([yt_train, yt_cal]).to_numpy()
yt_te = yt_test.to_numpy()

OFFER_COST, SAVE, ACCEPT = 20.0, 200.0, 0.40
GAIN_T = ACCEPT * SAVE - OFFER_COST     # +60 per contacted churner
LOSS_F = OFFER_COST                     # -20 per contacted non-churner
print(f"gain per TP = {GAIN_T:.0f}, loss per FP = {LOSS_F:.0f}, theoretical threshold = {LOSS_F / (LOSS_F + GAIN_T):.3f}")

def profit_t(y_true, y_pred):
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()
    return float(tp * GAIN_T - fp * LOSS_F)

tuned_t = TunedThresholdClassifierCV(make_pipeline(make_preprocessor(Xt), LogisticRegression(max_iter=1000)),
                                     scoring=make_scorer(profit_t), cv=5, thresholds=200, random_state=SEED).fit(Xt_fit, yt_fit)
p_t = tuned_t.estimator_.predict_proba(Xt_test)[:, 1]
rows = []
for name, t in [("contact nobody", None), ("contact everyone", 0.0), ("0.50 (default)", 0.5), ("0.25 (theory)", 0.25),
                (f"{tuned_t.best_threshold_:.2f} (tuned)", tuned_t.best_threshold_)]:
    pred = np.zeros_like(yt_te) if t is None else (p_t >= t).astype(int)
    rows.append({"policy": name, "contacted": int(pred.sum()), "precision": precision_score(yt_te, pred, zero_division=0),
                 "recall": recall_score(yt_te, pred, zero_division=0), "profit": profit_t(yt_te, pred)})
pd.DataFrame(rows).round(3)
"""),
md("""
### 🎯 خودت امتحان کن
- تمرین ۱ فصل: اگر رسیدن به‌موقع فقط ۳ واحد ارزش داشته باشد (خواندن نظر ۱ واحد)، آستانه‌ی نظری چقدر می‌شود؟
- تمرین ۲ (Telco): فقط ۲۰٪ پیشنهادها پذیرفته شود؛ آستانه‌ی نظری چه می‌شود و تنظیم‌شده چه؟
"""),
code("""
# Exercise 1 (SnappFood): the theoretical threshold is LOSS_FP / (LOSS_FP + GAIN_TP)
save_value = 3.0
gain_tp = None   # TODO: save_value - ROUTE_COST
if gain_tp is not None:
    print("p* =", round(LOSS_FP / (LOSS_FP + gain_tp), 3))

# Exercise 2 (Telco): ACCEPT = 0.20 -> gain/loss and p*
accept = 0.20
# TODO: gain = accept * SAVE - OFFER_COST ; loss = OFFER_COST ; p* = loss / (loss + gain)
"""),
md("""
### جمع‌بندی
- مدل متن فارسی هم باید calibrate شود: `balanced` و SVM بدون calibration احتمال صادق نمی‌دهند؛ calibrator روی بازه‌ی زمانی بعدی ساخته می‌شود.
- آستانه از هزینه می‌آید (`p* = FP / (FP + TP)`)، روی cal تنظیم می‌شود و روی test فقط یک بار دیده می‌شود.
- قبل از ارتقا، shadow mode و bootstrap زوجی؛ و پایش calibration در هر فصل.

قسمت بعد: [نسخه‌بندی و ارتقای مدل](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/27-versioning-and-promotion.ipynb)
"""),
]
build("notebooks/26-calibration-threshold-shadow.ipynb", number="26", title="آستانه از روی هزینه، shadow mode و پایش calibration",
      chapter="فصل ۸، نظرهای اسنپ‌فود|08-calibration.html#sec-3;فصل ۸، کد ۲: آستانه و shadow mode|08-calibration.html#cost-threshold-shadow",
      goals=["calibration مدل متن فارسی روی تقسیم زمانی", "آستانه از روی هزینه‌ی کسب‌وکار", "shadow mode با bootstrap زوجی و پایش در زمان"],
      packages=[], datasets=["snappfood-comments", "telco-churn"], cells=cells)

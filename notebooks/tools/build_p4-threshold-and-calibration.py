import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
from nbkit import build, md, code

cells = [
md("""
### آماده‌سازی (prepare)
- به `split_sample.parquet` نیاز داریم؛ اگر نیست، قسمت‌های قبلی خودکار اجرا می‌شوند.
"""),
code("""
# PREPARE: rebuild earlier project outputs only if they are missing (fresh runtime)
sys.path.insert(0, str(ROOT / "code" / "project"))
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from IPython.display import Image, display
from sklearn.calibration import CalibratedClassifierCV
from sklearn.frozen import FrozenEstimator
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, log_loss
import plib

def ensure(artifact, *scripts):
    if not (plib.OUT / artifact).exists():
        for s in scripts:
            r = subprocess.run([sys.executable, str(ROOT / "code" / "project" / s)], capture_output=True, text=True, encoding="utf-8")
            print(s, "->", "ok" if r.returncode == 0 else r.stderr[-800:])
            r.check_returncode()
    print(artifact, "ready")

ensure("split_sample.parquet", "p00_prepare.py", "p01_clean.py", "p03_split_baselines.py")
sp = pd.read_parquet(plib.OUT / "split_sample.parquet")
tr, va, te = (sp[sp.split == k] for k in ("train", "val", "test"))
va, te = va[va.rating != 6], te[te.rating != 6]            # evaluate on rows with a clear label
Xtr, Xva, Xte = (plib.featurize(d.norm) for d in (tr, va, te))
yv, yt = va.y.to_numpy(), te.y.to_numpy()
model = LogisticRegression(C=4, max_iter=300).fit(Xtr, tr.y)
pv, pt = model.predict_proba(Xva)[:, 1], model.predict_proba(Xte)[:, 1]
print("model trained;", len(va), "validation rows,", len(te), "test rows")
"""),
md("""
### ماتریس هزینه
- اعداد ساختگی‌اند ولی منطق واقعی: شکایت از دست‌رفته ۸ برابر هشدار الکی گران است.
- تئوری: با احتمال‌های صادق، بهترین threshold برابر `c_fp / (c_fp + c_fn)` است.
"""),
code("""
C_FP, C_FN = 1.0, 8.0     # a support agent reads a harmless comment: 1 | a real complaint is never seen: 8
print(f"cost of a false alarm {C_FP}, cost of a missed complaint {C_FN} (invented; replace with your own)")
print(f"theory: best threshold = c_fp/(c_fp+c_fn) = {C_FP / (C_FP + C_FN):.3f}")

def total_cost(y, flag):
    return float(C_FP * ((flag == 1) & (y == 0)).sum() + C_FN * ((flag == 0) & (y == 1)).sum())
"""),
md("""
### انتخاب threshold از روی هزینه (نه F1)
- روی validation دو threshold می‌یابیم: کمترین هزینه و بهترین F1.
- جدول test: هزینه در هر ۱۰۰۰ نظر و سهمی که به پشتیبانی می‌رسد.
"""),
code("""
grid = np.linspace(0.02, 0.98, 97)
t_val = float(grid[int(np.argmin([total_cost(yv, (pv >= t).astype(int)) for t in grid]))])
f1_t = float(grid[int(np.argmax([plib.prf(yv, (pv >= t).astype(int))[2] for t in grid]))])
print(f"lowest cost on validation: {t_val:.2f} | best F1 on validation: {f1_t:.2f}")
rows = []
for name, t in (("default 0.50", 0.5), (f"best F1 ({f1_t:.2f})", f1_t), ("theory 1/9 = 0.11", 1 / 9), (f"cost-optimal on val ({t_val:.2f})", t_val)):
    flag = (pt >= t).astype(int)
    P, R, _ = plib.prf(yt, flag)
    rows.append((name, total_cost(yt, flag) / len(yt) * 1000, flag.mean(), P, R))
table = pd.DataFrame(rows, columns=["threshold", "cost/1000", "flagged", "precision", "recall"]).set_index("threshold").round(3)
display(table)
"""),
code("""
# Cost curve on validation (same idea as the chapter figure)
costs = [total_cost(yv, (pv >= t).astype(int)) / len(yv) * 1000 for t in grid]
plt.figure(figsize=(7, 3.5)); plt.plot(grid, costs)
for t, lab in ((f1_t, "best F1"), (t_val, "min cost")):
    plt.axvline(t, ls="--", color="gray"); plt.text(t, max(costs) * 0.9, lab)
plt.xlabel("threshold"); plt.ylabel("cost per 1000 comments"); plt.title("Cost vs threshold (validation)"); plt.tight_layout(); plt.show()
display(Image(filename=str(ROOT / "figures" / "p04_cost_threshold.png")))
"""),
md("""
### calibration: آیا احتمال‌ها راست می‌گویند؟
- جدول reliability: هر سطل احتمال پیش‌بینی‌شده در برابر نرخ واقعی.
- نزدیک قطر یعنی صادق؛ دور از قطر یعنی تصمیم با تئوری `1/9` قابل اعتماد نیست.
"""),
code("""
bins = np.minimum((pt * 10).astype(int), 9)
rel = pd.DataFrame([(f"[{b / 10:.1f},{(b + 1) / 10:.1f})", int((bins == b).sum()), pt[bins == b].mean(), yt[bins == b].mean())
                    for b in range(10) if (bins == b).any()], columns=["bin", "n", "mean predicted", "observed"]).round(3)
display(rel)
plt.figure(figsize=(4.5, 4.5)); plt.plot([0, 1], [0, 1], "--", color="gray")
plt.plot(rel["mean predicted"], rel["observed"], "o-"); plt.xlabel("mean predicted"); plt.ylabel("observed negative rate")
plt.title("Reliability (test)"); plt.tight_layout(); plt.show()
"""),
md("""
### اصلاح calibration
- sigmoid و isotonic روی validation برازش می‌شوند (مدل اصلی ثابت می‌ماند) و روی test سنجیده.
- معیارها: Brier، log-loss و ECE؛ کمتر بهتر.
"""),
code("""
def ece(y, p, bins=10):
    \"\"\"Expected calibration error: average |observed rate - mean predicted probability| per bin.\"\"\"
    idx = np.minimum((p * bins).astype(int), bins - 1)
    return float(sum((idx == b).mean() * abs(y[idx == b].mean() - p[idx == b].mean()) for b in range(bins) if (idx == b).any()))

rows = [("raw model", brier_score_loss(yt, pt), log_loss(yt, pt), ece(yt, pt))]
fitted = {}
for method in ("sigmoid", "isotonic"):
    cal = CalibratedClassifierCV(FrozenEstimator(model), method=method).fit(Xva, yv)   # fitted on validation only
    p = cal.predict_proba(Xte)[:, 1]
    fitted[method] = p
    rows.append((method, brier_score_loss(yt, p), log_loss(yt, p), ece(yt, p)))
pd.DataFrame(rows, columns=["method", "Brier", "log-loss", "ECE"]).set_index("method").round(4)
"""),
md("""
### آیا calibration تصمیم را عوض می‌کند؟
- هزینه در هر ۱۰۰۰ نظر در threshold تئوری `1/9`: مدل خام، isotonic، و threshold پیداشده روی validation.
"""),
code("""
iso, t_iso = fitted["isotonic"], 1 / 9
per1000 = lambda flag: total_cost(yt, flag) / len(yt) * 1000
print(f"cost per 1000 test comments at t=1/9: raw {per1000((pt >= t_iso).astype(int)):.0f}"
      f" | isotonic-calibrated {per1000((iso >= t_iso).astype(int)):.0f}"
      f" | raw with the threshold found on validation {per1000((pt >= t_val).astype(int)):.0f}")
"""),
md("""
### 🎯 خودت امتحان کن
اگر هزینه‌ی شکایت از دست‌رفته فقط ۳ باشد، threshold بهینه چقدر می‌شود و چند درصد نظرها به پشتیبانی می‌رسد؟
"""),
code("""
# TODO: set c_fn = 3.0, find the threshold on `grid` with the lowest cost on validation,
# then print the share of test rows flagged ((pt >= t).mean()). Theory says 1/(1+c_fn).
c_fn = 3.0
"""),
md("""
### جمع‌بندی
- threshold را هزینه‌ی کسب‌وکار تعیین می‌کند، نه F1؛ و روی validation انتخاب می‌شود.
- احتمال‌ها باید راست بگویند: reliability بکش و با isotonic/sigmoid اصلاح کن.
- calibration فقط وقتی مهم است که از خود احتمال یا threshold تئوری استفاده کنیم.

[قسمت بعد: تحلیل خطا و drift (Colab)](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/p5-errors-and-drift.ipynb)
"""),
]
build("notebooks/p4-threshold-and-calibration.ipynb", number="P4", title="پروژه‌ی واقعی: threshold از روی هزینه و calibration",
      chapter="چالش ۴: threshold و calibration|project/04-threshold-and-calibration.html",
      goals=["threshold را از ماتریس هزینه بسازیم", "reliability را بکشیم", "calibration را اصلاح و تاثیرش را بسنجیم"],
      packages=[], datasets=["snappfood-comments"], cells=cells)

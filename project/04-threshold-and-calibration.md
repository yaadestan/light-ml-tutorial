<div dir="rtl">

# چالش 4 — threshold را هزینه تعیین می‌کند، و احتمال‌ها باید راست بگویند

</div>

<div dir="rtl">

> **هدف:** به‌جای انتخاب [threshold](../12-glossary.md#term-threshold) «به‌حس» یا با 0.5، آن را از هزینه‌ی واقعی خطاها محاسبه کنیم، و بررسی کنیم که احتمال‌هایی که مدل می‌دهد معنای درستی دارند ([calibration](../12-glossary.md#term-calibration)).

[برگشت به نقشه‌ی پروژه](README.md) · [چالش قبل: تقسیم و baseline](03-split-and-baselines.md)

<a id="sec-1"></a>

## ماجرا

مدل آماده است و مدیر پشتیبانی می‌پرسد: «از کدام احتمال به بالا نظر را برای ما بفرستید؟». اگر 0.5 بگذاریم، «همه‌ی نظرهایی که بیشتر شبیه منفی‌اند» می‌آیند. ولی آیا برای پشتیبانی بهتر است نظر مشکوک را هم ببیند، یا یک شکایت را از دست بدهد؟ این سؤال جواب ریاضی ندارد، جواب هزینه‌ای دارد.

<a id="concepts"></a>

## مفاهیم این فصل

- **[ماتریس هزینه](../12-glossary.md#term-cost-matrix) (cost matrix):** برای هر نوع خطا یک عدد. اینجا دو خطا داریم:
  - *[false alarm](../12-glossary.md#term-false-alarm)*: نظر بی‌خطر را برای پشتیبانی بفرستیم. یک agent چند ثانیه وقت تلف می‌کند.
  - *missed complaint*: شکایت واقعی را نفرستیم. مشتری ناراضی بی‌پاسخ می‌ماند.
  - **هزینه‌های این فصل ساختگی‌اند:** 1 واحد برای false alarm و 8 واحد برای شکایت از دست‌رفته. در شرکت واقعی، این دو عدد را تیم کسب‌وکار باید بدهد.
- **هزینه‌ی مورد انتظار و threshold نظری.** در این پروژه «منفی» یعنی نظر شکایت‌دار (برچسب 1). مدل برای هر نظر عددی به نام `p` می‌دهد: احتمال اینکه آن نظر منفی باشد. تصور کن 100 نظرِ مشابه داریم که مدل برای هرکدام `p = 0.2` (20٪) داده؛ یعنی حدود 20 تایشان شکایت واقعی‌اند و 80 تایشان بی‌خطر:
  - اگر هر 100 تا را بفرستیم، 80 هشدار اشتباه داریم با هزینه‌ی `80 × 1 = 80` (میانگین `0.8` برای هر نظر، یعنی `(1-p) × 1`).
  - اگر هیچ‌کدام را نفرستیم، 20 شکایت را از دست می‌دهیم با هزینه‌ی `20 × 8 = 160` (میانگین `1.6` برای هر نظر، یعنی `p × 8`).
  - پس در `p = 0.2` فرستادن (`0.8`) نصفِ نفرستادن (`1.6`) هزینه دارد و باید بفرستیم. به این میانگینِ بلندمدت «هزینه‌ی مورد انتظار» می‌گویند.
  - در کل، فرستادن وقتی ارزان‌تر است که `(1-p) × 1 < p × 8` باشد. این یعنی `1 < 9p`، یعنی `p > 1/9`، که تقریباً 0.111 است.
  - فرمول کلی: `p > c_fp / (c_fp + c_fn)`. اینجا `c_fp` هزینه‌ی false alarm و `c_fn` هزینه‌ی شکایت از دست‌رفته است.
  - این فرمول فقط وقتی درست است که احتمال‌ها راست بگویند.
- **calibration (درست‌بودن احتمال‌ها):** یعنی وقتی مدل می‌گوید «0.8»، تقریباً 80 نظر از هر 100 نظرِ این‌چنینی واقعاً منفی باشند. مثل پیش‌بینی هوا: اگر ایستگاه برای 100 روز مختلف «80٪ احتمال باران» گفته، باید حدود 80 روز باران آمده باشد. جزئیات: [فصل 8](../08-calibration.md).
- **جدول reliability:** نظرها را بر پایه‌ی احتمال پیش‌بینی‌شده در 10 [سطل](../12-glossary.md#term-bin) (bin) می‌ریزیم. در هر سطل دو عدد را مقایسه می‌کنیم: «[میانگین](../12-glossary.md#term-mean) احتمال» و «نسبت واقعی منفی‌ها». اگر مدل راست بگوید، این دو برابرند.
- **[Brier score](../12-glossary.md#term-brier-score):** میانگین مربع اختلاف احتمال و نتیجه‌ی واقعی (0 یا 1). کمتر بهتر است.
  - مثال: پیش‌بینی 0.9 برای نظر منفی خطای `(0.9-1)² = 0.01` دارد، و پیش‌بینی 0.4 برای همان نظر خطای `0.36`.
  - برای داشتن یک مقیاس: اگر مدل برای همه‌ی نظرها فقط همان نسبت کلی شکایت‌ها (حدود 0.2) را بگوید، Brier حدود 0.16 می‌شود. پس 0.04 مدل ما خیلی بهتر است.
- **[log-loss](../12-glossary.md#term-log-loss):** معیار دیگری برای کیفیت احتمال که خطاهای مطمئن را بسیار سخت‌تر جریمه می‌کند. تابع `-ln(p)` یک رفتار ساده دارد: اگر جواب واقعی منفی است و مدل `p = 1` بگوید (کاملاً درست)، جریمه صفر است؛ اما هرچه `p` به صفر نزدیک‌تر شود (یعنی با اطمینان اشتباه بگوید)، جریمه به‌سرعت سر به فلک می‌کشد.
  - مثال: برای نظری که واقعاً منفی است، احتمال 0.01 داده‌ایم. جریمه‌ی log-loss برابر `-ln(0.01) ≈ 4.6` است. (`ln` لگاریتم طبیعی است و در Python با `math.log` حساب می‌شود.)
  - برای احتمال 0.4 جریمه `-ln(0.4) ≈ 0.92` است. این حدود 5 برابر کمتر است.
  - در Brier همین دو حالت 0.98 و 0.36 می‌شوند، یعنی فقط حدود 2.7 برابر فرق دارند.
- **[ECE](../12-glossary.md#term-ece) (expected calibration error):** میانگین وزنی اختلاف «احتمال پیش‌بینی‌شده» و «نسبت واقعی» در سطل‌ها. هرچه به صفر نزدیک‌تر، calibration بهتر. مثلاً ECE برابر 0.014 یعنی احتمال گفته‌شده به‌طور میانگین حدود 1.4 درصدواحد با نسبت واقعی فاصله دارد.
  - مثال محاسبه (عددهای فرضی): 1,000 نظر در سه سطل. سطل اول 500 نظر، میانگین احتمال 0.10 و نسبت واقعی 0.12 (فاصله 0.02). سطل دوم 300 نظر، 0.50 در برابر 0.45 (فاصله 0.05). سطل سوم 200 نظر، 0.90 در برابر 0.80 (فاصله 0.10). هر فاصله در سهم سطل ضرب و جمع می‌شود: `0.5×0.02 + 0.3×0.05 + 0.2×0.10 = 0.045`.
  - محدودیت: ECE به تعداد و مرز سطل‌ها حساس است و سطل‌های کم‌نمونه نویزی‌اند؛ آن را کنار Brier و جدول reliability بخوان، نه تنها.
- **روش‌های calibration:** هر دو روش یک تابع تبدیل ساده هستند که بعد از مدل می‌نشینند، امتیاز خام را می‌گیرند و یک احتمال «راستگوتر» پس می‌دهند:
  - [sigmoid](../12-glossary.md#term-sigmoid): یک منحنی نرم Sشکل را روی داده‌ها تنظیم می‌کند (فقط 2 پارامتر دارد).
  - [isotonic](../12-glossary.md#term-isotonic): یک تابع پله‌ای صعودی می‌سازد که از داده یاد گرفته می‌شود.
  - کِی کدام: sigmoid پارامتر کم دارد و با داده‌ی کم هم پایدار است؛ ولی فقط شکل S را می‌تواند بسازد. isotonic انعطاف‌پذیرتر است و هر انحنای صعودی را یاد می‌گیرد، اما با چند صد نمونه به‌راحتی نویز را حفظ می‌کند (overfit). قاعده‌ی تجربی: با داده‌ی calibration کم، sigmoid؛ با هزاران نمونه، هر دو را امتحان کن و روی داده‌ی جدا مقایسه کن.
  - خطای رایج: calibrator را روی همان داده‌ای تنظیم نکن که مدل با آن آموزش دیده؛ احتمال‌ها روی آن بیش‌ازحد مطمئن‌اند.
  - هر دو را با `CalibratedClassifierCV` روی **[validation](../12-glossary.md#term-train-val-test)** می‌آموزیم. این کلاسی از [scikit-learn](../12-glossary.md#term-scikit-learn) است که یک مدل را calibrate می‌کند.
  - مدل اصلی را با `FrozenEstimator` ثابت نگه می‌داریم تا دوباره آموزش نبیند.

</div>

<!-- data-box: snappfood-comments -->

<div dir="rtl">

**داده‌ها.** دانلود و بررسی [SHA-256](../12-glossary.md#term-sha-256) با یک دستور انجام می‌شود (اسکریپت‌ها خودشان هم در صورت نبودن داده آن را می‌گیرند). جزئیات هر مجموعه‌داده:

</div>

| `snappfood-comments` | SnappFood comments and vendors (fa) |
|---|---|
| Source page | <https://huggingface.co/datasets/fibonacciai/SnappFood-comments-vendors> |
| Direct file URL | <https://huggingface.co/datasets/fibonacciai/SnappFood-comments-vendors/resolve/main/comments.csv><br><https://huggingface.co/datasets/fibonacciai/SnappFood-comments-vendors/resolve/main/vendors.csv> |
| Licence | Apache-2.0 (per Hugging Face card metadata) - <https://huggingface.co/datasets/fibonacciai/SnappFood-comments-vendors> |
| Size | 476.3 MB download, 476.3 MB on disk (LARGE) |
| Command | `uv run python code/get_data.py snappfood-comments` |
| Manual download | save as `data/snappfood-comments/comments.csv`<br>save as `data/snappfood-comments/vendors.csv` |
| Offline copy | none (the licence does not clearly allow redistribution, so the data is only downloaded) |

<div dir="rtl">

اگر دانلود خودکار جواب نداد (فیلتر، proxy، آفلاین)، فایل‌ها را با مرورگر از «Direct file URL» بگیر و دقیقاً در مسیر `data/<name>/` بگذار؛ بعد `uv run python code/get_data.py --verify` را اجرا کن تا هش فایل‌ها چک شود.

</div>

<!-- /data-box -->

```python
"""Project chapter 4: choose the threshold from a business cost, and check that the probabilities are honest.

Run: uv run python code/project/p04_threshold_calibration.py     (needs p03_split_baselines.py first)
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.calibration import CalibratedClassifierCV
from sklearn.frozen import FrozenEstimator
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, log_loss

sys.path.insert(0, str(Path(__file__).resolve().parent))
import plib  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
sp = pd.read_parquet(plib.OUT / "split_sample.parquet")
tr, va, te = (sp[sp.split == k] for k in ("train", "val", "test"))
va, te = va[va.rating != 6], te[te.rating != 6]            # evaluate on rows with a clear label
Xtr, Xva, Xte = (plib.featurize(d.norm) for d in (tr, va, te))
yv, yt = va.y.to_numpy(), te.y.to_numpy()
model = LogisticRegression(C=4, max_iter=300).fit(Xtr, tr.y)
pv, pt = model.predict_proba(Xva)[:, 1], model.predict_proba(Xte)[:, 1]


def ece(y, p, bins=10):
    """Expected calibration error: average |observed rate - mean predicted probability| per bin."""
    idx = np.minimum((p * bins).astype(int), bins - 1)
    return float(sum((idx == b).mean() * abs(y[idx == b].mean() - p[idx == b].mean()) for b in range(bins) if (idx == b).any()))


# ---- 1) a cost matrix (invented numbers, in "agent minutes") ---------------------------------------
C_FP, C_FN = 1.0, 8.0     # a support agent reads a harmless comment: 1 | a real complaint is never seen: 8
print(f"[1] cost of a false alarm {C_FP}, cost of a missed complaint {C_FN} (invented; replace with your own)")
print(f"    theory: with honest probabilities the best threshold is c_fp/(c_fp+c_fn) = {C_FP / (C_FP + C_FN):.3f}")


def total_cost(y, flag):
    return float(C_FP * ((flag == 1) & (y == 0)).sum() + C_FN * ((flag == 0) & (y == 1)).sum())


grid = np.linspace(0.02, 0.98, 97)
t_val = float(grid[int(np.argmin([total_cost(yv, (pv >= t).astype(int)) for t in grid]))])
f1_t = float(grid[int(np.argmax([plib.prf(yv, (pv >= t).astype(int))[2] for t in grid]))])
print(f"    threshold with the lowest cost on validation: {t_val:.2f} | threshold with the best F1 on validation: {f1_t:.2f}")
print("\n    test rows, cost per 1000 comments and what support sees")
print(f"    {'threshold':26s} {'cost/1000':>9s} {'flagged':>8s} {'precision':>9s} {'recall':>7s}")
for name, t in (("default 0.50", 0.5), (f"best F1 ({f1_t:.2f})", f1_t), ("theory 1/9 = 0.11", 1 / 9), (f"cost-optimal on val ({t_val:.2f})", t_val)):
    flag = (pt >= t).astype(int)
    P, R, _ = plib.prf(yt, flag)
    print(f"    {name:26s} {total_cost(yt, flag) / len(yt) * 1000:9.0f} {flag.mean():8.3f} {P:9.3f} {R:7.3f}")

# ---- 2) calibration: do the probabilities mean what they say? -----------------------------------------------
print("\n[2] reliability table on test rows: predicted probability bin -> observed negative rate")
bins = np.minimum((pt * 10).astype(int), 9)
for b in range(10):
    m = bins == b
    print(f"    p in [{b / 10:.1f},{(b + 1) / 10:.1f})  n={int(m.sum()):6d}  mean predicted {pt[m].mean():.3f}  observed {yt[m].mean():.3f}")
print(f"\n    {'method':22s} {'Brier':>7s} {'log-loss':>9s} {'ECE':>7s}")
print(f"    {'raw model':22s} {brier_score_loss(yt, pt):7.4f} {log_loss(yt, pt):9.4f} {ece(yt, pt):7.4f}")
fitted = {}
for method in ("sigmoid", "isotonic"):
    cal = CalibratedClassifierCV(FrozenEstimator(model), method=method).fit(Xva, yv)   # fitted on validation only
    p = cal.predict_proba(Xte)[:, 1]
    fitted[method] = p
    print(f"    {method:22s} {brier_score_loss(yt, p):7.4f} {log_loss(yt, p):9.4f} {ece(yt, p):7.4f}")

# ---- 3) does calibration change the decision? -------------------------------------------------------------------
iso = fitted["isotonic"]
t_iso = 1 / 9
print(f"\n[3] cost per 1000 test comments at the theoretical threshold 1/9: raw {total_cost(yt, (pt >= t_iso).astype(int)) / len(yt) * 1000:.0f}"
      f" | isotonic-calibrated {total_cost(yt, (iso >= t_iso).astype(int)) / len(yt) * 1000:.0f}"
      f" | raw with the threshold found on validation {total_cost(yt, (pt >= t_val).astype(int)) / len(yt) * 1000:.0f}")
```

<div dir="rtl">

چند نکته برای خواندن کد:

- `va.rating != 6` نظرهای با امتیاز مبهم 6 را کنار می‌گذارد. دلیلش در [چالش 2](02-labels-and-leakage.md) آمده: عدد اصلی فقط روی ردیف‌های با برچسب روشن گزارش می‌شود.
- `plib.featurize` متن را به ویژگی‌های hashed تبدیل می‌کند و `plib.prf` سه عدد [precision](../12-glossary.md#term-precision)، [recall](../12-glossary.md#term-recall) و [F1](../12-glossary.md#term-f1) برمی‌گرداند. هر دو در `code/project/plib.py` هستند و در چالش‌های قبل دیدیم.
- `total_cost(y, flag)` هزینه‌ی کل یک تصمیم است. به هر false alarm مقدار `C_FP` و به هر شکایت از دست‌رفته مقدار `C_FN` می‌دهد و جمع می‌زند.
- `grid` فهرست 97 threshold از 0.02 تا 0.98 است. `np.argmin` همان threshold را پیدا می‌کند که کمترین هزینه را دارد.
- `ece` هر احتمال را در سطل خودش می‌ریزد (`idx`). برای هر سطل قدر مطلق اختلاف نسبت واقعی و میانگین احتمال را حساب می‌کند و به‌وزن سهم آن سطل از کل نظرها جمع می‌زند.
- `CalibratedClassifierCV(FrozenEstimator(model), ...).fit(Xva, yv)` فقط [calibrator](../12-glossary.md#term-calibrator) را روی validation برازش می‌کند. خود `model` دست‌نخورده می‌ماند.
- `y` همه‌جا 1 یعنی «منفی».

خروجی:

</div>

```text
[1] cost of a false alarm 1.0, cost of a missed complaint 8.0 (invented; replace with your own)
    theory: with honest probabilities the best threshold is c_fp/(c_fp+c_fn) = 0.111
    threshold with the lowest cost on validation: 0.14 | threshold with the best F1 on validation: 0.43

    test rows, cost per 1000 comments and what support sees
    threshold                  cost/1000  flagged precision  recall
    default 0.50                     282    0.188     0.874   0.836
    best F1 (0.43)                   226    0.203     0.847   0.876
    theory 1/9 = 0.11                121    0.286     0.676   0.982
    cost-optimal on val (0.14)       117    0.274     0.701   0.978

[2] reliability table on test rows: predicted probability bin -> observed negative rate
    p in [0.0,0.1)  n= 37623  mean predicted 0.009  observed 0.004
    p in [0.1,0.2)  n=  1891  mean predicted 0.145  observed 0.117
    p in [0.2,0.3)  n=  1243  mean predicted 0.247  observed 0.232
    p in [0.3,0.4)  n=  1148  mean predicted 0.348  observed 0.386
    p in [0.4,0.5)  n=  1184  mean predicted 0.449  observed 0.504
    p in [0.5,0.6)  n=  1015  mean predicted 0.548  observed 0.616
    p in [0.6,0.7)  n=  1138  mean predicted 0.652  observed 0.723
    p in [0.7,0.8)  n=  1364  mean predicted 0.752  observed 0.808
    p in [0.8,0.9)  n=  1958  mean predicted 0.853  observed 0.907
    p in [0.9,1.0)  n=  4510  mean predicted 0.962  observed 0.975

    method                   Brier  log-loss     ECE
    raw model               0.0398    0.1321  0.0138
    sigmoid                 0.0394    0.1301  0.0052
    isotonic                0.0394    0.1322  0.0041

[3] cost per 1000 test comments at the theoretical threshold 1/9: raw 121 | isotonic-calibrated 116 | raw with the threshold found on validation 117
```

<div dir="rtl">

<a id="sec-3"></a>

## تحلیل نتیجه‌ها

### هزینه، نه F1

> **یادآوری: threshold، precision و recall در این فصل**
>
> **چیست؟** threshold عددی است که تصمیم می‌گیرد کدام نظر برای پشتیبانی فرستاده شود. precision یعنی از نظرهای فرستاده‌شده چند درصد واقعاً شکایت‌اند. recall یعنی از شکایت‌های واقعی چند درصد را فرستاده‌ایم. در فصل قبل threshold را با F1 انتخاب کردیم. اینجا می‌خواهیم آن را با هزینه انتخاب کنیم.
>
> **چرا اینجا؟** F1 فرض می‌کند دو خطا (هشدار اشتباه و شکایت از دست‌رفته) به یک اندازه بدند. ولی یک شکایت از دست‌رفته 8 برابر یک هشدار اشتباه هزینه دارد (هزینه‌های ساختگی این فصل). اگر باز هم آستانه را با F1 بگیریم، مدل را در نقطه‌ای می‌گذاریم که برای کسب‌وکار ارزان‌ترین نیست.
>
> **چطور؟** در جدول زیر هر ردیف یک threshold است. مثال با آستانه‌ی 0.50 برای هر 1000 نظر test (میانگین دقیق روی 53,074 ردیف): 188.1 نظر فرستاده می‌شود. از این‌ها 164.3 تا شکایت واقعی‌اند و 23.8 تا هشدار اشتباه. 32.2 شکایت هم از دست می‌رود. هزینه: `23.8 × 1 + 32.2 × 8 = 281.6` که گردشده‌اش 282 است، همان عدد جدول. با آستانه‌ی 0.14 (recall برابر 0.978) فقط 4.4 شکایت از 1000 نظر از دست می‌رود و هزینه به 116.9 (گردشده 117) می‌رسد. بهایش precision پایین‌تر است (0.701) و پشتیبانی نظر بیشتری می‌خواند. دام رایج: «recall بالاتر همیشه بهتر است». هر وقت ظرفیت پشتیبانی محدود است، هشدار اشتباه هم هزینه دارد.
>
> برای جزئیات بیشتر: [فصل 1، threshold و ROC-AUC](../01-stats-ml-fundamentals.md#roc-pr) و [precision و recall](../01-stats-ml-fundamentals.md#precision-recall)
>
> **خودآزمایی:** اگر هزینه‌ی شکایت از دست‌رفته از 8 به 1 برسد (برابر با false alarm)، آستانه‌ی نظری `c_fp / (c_fp + c_fn)` چقدر می‌شود؟ (`c_fp` هزینه‌ی هشدار اشتباه است که 1 مانده.)
>
> <details>
> <summary dir="rtl">جواب</summary>
>
> <div dir="rtl">
>
> `1 / (1 + 1)` یعنی 0.5. وقتی دو خطا هزینه‌ی برابر دارند، همان آستانه‌ی معمولی درست است.
>
> </div>
>
> </details>

روی ردیف‌های test با [برچسب](../12-glossary.md#term-label) روشن:

| threshold | هزینه برای هر 1000 نظر | سهم نظرهای ارسالی به پشتیبانی | [precision](../12-glossary.md#term-precision) | recall |
|---|---|---|---|---|
| پیش‌فرض 0.50 | 282 | 0.188 | 0.874 | 0.836 |
| بهترین [F1](../12-glossary.md#term-f1) روی validation (0.43) | 226 | 0.203 | 0.847 | 0.876 |
| فرمول نظری (0.111) | 121 | 0.286 | 0.676 | 0.982 |
| کمترین هزینه روی validation (0.14) | 117 | 0.274 | 0.701 | 0.978 |

</div>

![هزینه‌ی کل بر حسب threshold؛ کمترین هزینه نزدیک 1/9 است نه 0.5](../figures/p04_cost_threshold.png)

<div class="lab" data-lab="cost-threshold"></div>

<div dir="rtl">

با threshold برابر 0.50 هزینه بیش از دو برابر حالت 0.14 است (282 در برابر 117). «بهترین [F1](../12-glossary.md#term-f1)» (226) هم تقریباً دو برابر 117 است، چون F1 فرض می‌کند دو خطا هزینه‌ی برابر دارند. آنچه معنا دارد این است که threshold از **هزینه** می‌آید.

جالب این است که threshold نظری (0.111) و threshold پیدا شده روی validation (0.14) نتیجه‌ی تقریباً یکسانی روی test می‌دهند (121 و 117). هر دو راه در این مسئله خوب جواب داده‌اند.

بهای این انتخاب را هم باید صادقانه گفت: با threshold 0.14، پشتیبانی باید 27.4٪ نظرها را بخواند (در برابر 18.8٪ با 0.5)، و [precision](../12-glossary.md#term-precision) از 0.874 به 0.701 می‌رسد. اگر ظرفیت پشتیبانی کمتر است، هزینه‌ی خطای از دست‌رفته را کمتر بگیر یا صف را بر اساس احتمال مرتب کن. این تصمیم کسب‌وکاری است، نه آماری.

### calibration

جدول reliability را این‌طور بخوان:

- در بازه‌ی 0.3 تا 0.9 مدل کمی **کم‌اعتماد** است، یعنی احتمال را کمتر از واقعیت می‌گوید. وقتی می‌گوید 0.548، نسبت واقعی 0.616 است. وقتی می‌گوید 0.853، واقعیت 0.907 است.
- در سطل‌های پایین (زیر 0.3) برعکس است: کمی بیش از واقعیت احتمال می‌دهد. مثلاً 0.145 در برابر 0.117، و 0.009 در برابر 0.004.

> **یادآوری: sigmoid و احتمال در این فصل**
>
> **چیست؟** sigmoid تابعی است که هر عدد را به بازه‌ی 0 تا 1 می‌برد. `LogisticRegression` وزن ویژگی‌های حاضر را جمع می‌کند تا یک «امتیاز» بسازد و sigmoid امتیاز را به احتمال تبدیل می‌کند. امتیاز 0 احتمال 0.5 می‌دهد. امتیاز 2 احتمال حدود 0.88 و امتیاز منفی 4 احتمال حدود 0.02.
>
> **چرا اینجا؟** آستانه‌ی هزینه‌محور فقط وقتی کار می‌کند که احتمال‌ها راست بگویند. پس باید بدانیم احتمال از کجا می‌آید و چرا ممکن است به‌طور سیستماتیک کمی کج باشد. بدون این شناخت، جدول reliability فقط یک جدول عدد است.
>
> **چطور؟** با این نگاه، فرضیه‌ی ما درباره‌ی کم‌اعتمادی مدل معنا پیدا می‌کند: منظم‌سازی وزن‌ها را کوچک نگه می‌دارد، پس امتیازها به 0 نزدیک‌تر می‌مانند و sigmoid احتمال را به 0.5 نزدیک‌تر می‌کند. در جدول reliability هم همین دیده می‌شود: وقتی مدل 0.548 می‌گوید، واقعیت 0.616 است، یعنی احتمال کمی کوچک‌تر از واقعیت است. روش calibration به نام sigmoid همین منحنی S را دوباره، با دو پارامتر، روی validation تنظیم می‌کند و ECE را از 0.0138 به 0.0052 می‌رساند. نکته: sigmoid بودن یک منحنی راستگو بودن احتمال را تضمین نمی‌کند. برای همین جدول reliability را می‌خوانیم.
>
> برای جزئیات بیشتر: [فصل 1، sigmoid و log-odds](../01-stats-ml-fundamentals.md#sigmoid)
>
> **خودآزمایی:** اگر امتیاز یک نظر 0 باشد، sigmoid چه احتمالی می‌دهد؟
>
> <details>
> <summary dir="rtl">جواب</summary>
>
> <div dir="rtl">
>
> 0.5. تابع در امتیاز صفر دقیقاً وسط بازه‌ی 0 تا 1 است.
>
> </div>
>
> </details>

علت‌های احتمالی (فرضیه، چون جداگانه آزمایش نکرده‌ایم):

- در سطل‌های میانی و بالا، منظم‌سازی ([regularization](../12-glossary.md#term-regularization)) وزن‌های مدل را کوچک‌تر نگه می‌دارد؛ در نتیجه مجموع وزن‌ها کوچک‌تر می‌شود و خروجی sigmoid کمتر به 0 و 1 نزدیک می‌شود و کمی به سمت 0.5 (میانه) می‌ماند.
- در سطل‌های بسیار پایین، سهم نظرهای منفی در داده‌ی آموزش حدود 21.5٪ بود ولی در ردیف‌های test با برچسب روشن حدود 19.7٪ است (هر دو عدد را در چالش 3 دیدیم). این فاصله‌ی سهم کلاس‌ها احتمال‌ها را کمی به سمت منفی جابه‌جا می‌کند.

| روش | Brier | log-loss | ECE |
|---|---|---|---|
| مدل خام | 0.0398 | 0.1321 | 0.0138 |
| [sigmoid](../12-glossary.md#term-sigmoid) | 0.0394 | 0.1301 | 0.0052 |
| [isotonic](../12-glossary.md#term-isotonic) | 0.0394 | 0.1322 | 0.0041 |

هر دو روش ECE را به کمتر از 40٪ مقدار قبلی می‌رسانند، ولی Brier و log-loss فقط کمی بهتر می‌شوند؛ چون مدل از ابتدا نسبتاً درست بود (`LogisticRegression` به‌طور طبیعی تا حدی calibrated است).

</div>

![منحنی reliability مدل خام در برابر sigmoid و isotonic روی داده‌ی test اسنپ‌فود](../figures/p04_reliability.png)

<div dir="rtl">

### آیا calibration تصمیم را عوض می‌کند؟

در threshold نظری `1/9` هزینه از 121 (مدل خام) به 116 (isotonic) می‌رسد. مدل خام با threshold پیدا شده روی validation هزینه‌ی 117 دارد. یعنی در این مسئله فایده‌ی calibration برای تصمیم **کوچک** است (حدود 4٪).

به همین دلیل در [چالش 6](06-package-and-serve.md) مدل **خام** (calibrate نشده) با threshold پیداشده روی validation (0.14) صادر می‌شود. calibration فقط سنجیده شد و به سرویس نرفت. پس عددی که سرویس برمی‌گرداند یک امتیاز مرتب‌کننده است، نه احتمال قابل‌اتکا.

calibration جایی مهم‌تر می‌شود که **خود احتمال** را به کسی نشان دهیم، مثلاً در یک قرارداد («با اطمینان 90٪ منفی»). همچنین وقتی چند مدل را با هم ترکیب کنیم.

<a id="sec-4"></a>

## اشتباهات رایج

- **threshold 0.5 به‌عنوان قانون طبیعت.** عدد 0.5 فقط وقتی بهینه است که دو خطا هزینه‌ی برابر داشته باشند و احتمال‌ها درست (calibrated) باشند.
- **برازش [calibrator](../12-glossary.md#term-calibrator) روی همان داده‌ی train.** احتمال‌های train بیش‌ازحد خوش‌بینانه‌اند. calibrator را روی validation (داده‌ای که مدل ندیده) برازش کن.
- **اعتماد به یک معیار.** ECE، Brier و log-loss هر کدام چیز دیگری را می‌سنجند؛ هیچ‌کدام تنها کافی نیست.
- **نگفتن اینکه هزینه‌ها فرضی‌اند.** یک شکایت از دست‌رفته 8 برابر یک false alarm است؟ شاید 3 برابر، شاید 50 برابر. این عدد را با تیم کسب‌وکار تعیین کن و در گزارش بنویس.

<a id="sec-5"></a>

## تمرین‌ها

**تمرین 1.** اگر هزینه‌ی شکایت از دست‌رفته فقط 3 باشد، threshold بهینه چقدر می‌شود و چند درصد نظرها به پشتیبانی می‌رسد؟ (راهنما: در `p04_threshold_calibration.py` مقدار `C_FN` را 3.0 بگذار و دوباره اجرا کن؛ پاسخ آماده در `p09_exercises.py` هم هست.)

<details>
<summary dir="rtl">حل</summary>

<div dir="ltr">

```text
c_fn=8: best threshold 0.14 (theory 0.111), test flagged share 0.274
c_fn=3: best threshold 0.25 (theory 0.250), test flagged share 0.243
```

</div>

threshold نظری برای هزینه‌ی 3 برابر `1/(1+3) = 0.25` است و روی validation هم دقیقاً 0.25 پیدا شد. سهم نظرهای ارسالی از 0.274 به 0.243 کم می‌شود: هزینه‌ی کمتر برای از دست دادن یک شکایت، یعنی صف کوتاه‌تر.

</details>

**تمرین 2.** چرا در جدول reliability سطل 0.9 تا 1.0 بیش از 4500 نظر دارد ولی سطل 0.4 تا 0.5 فقط 1184؟ چه چیزی را از مدل نشان می‌دهد؟

<details>
<summary dir="rtl">حل</summary>

بیشتر نظرها یا کاملاً مثبت‌اند یا کاملاً منفی؛ مدل برای نظرهای واضح احتمال‌های افراطی (نزدیک 0 یا 1) می‌دهد و فقط برای نظرهای مبهم عددهای میانی. پس تعداد زیادی از ردیف‌ها در دو سطل انتهایی‌اند. چون ECE میانگین وزنی است، این دو سطل بیشترین وزن را در آن دارند؛ برای همین باید سطل‌های میانی را هم جداگانه ببینیم، نه فقط یک عدد ECE را.

</details>

**تمرین 3 (فکری).** اگر نسبت هزینه‌ها 1 به 8 است و ظرفیت پشتیبانی روزانه فقط 15٪ نظرهاست، چه می‌کنی؟

<details>
<summary dir="rtl">حل</summary>

threshold بهینه‌ی هزینه 27٪ نظرها را می‌فرستد، پس ظرفیت کافی نیست. دو راه معقول است:

- نظرهای ارسالی را بر اساس احتمال مرتب کنیم تا پشتیبانی از بالاترین احتمال‌ها شروع کند و به ظرفیتش که رسید بایستد.
- درباره‌ی ظرفیت یا هزینه‌ها دوباره با تیم کسب‌وکار صحبت کنیم.

در هر دو حالت، احتمال‌های calibrated کمک می‌کنند، چون ترتیب و اندازه‌ی احتمال معنا دارد. (فقط برای «مرتب کردن»، همان امتیاز خام هم کافی است؛ calibration وقتی لازم می‌شود که اندازه‌ی احتمال، مثلاً «حدود 70٪ شکایت»، مهم باشد.)

</details>

</div>

<a id="sec-6"></a>

<div dir="rtl">

## منابع

</div>

<div dir="rtl">

- scikit-learn — [`CalibratedClassifierCV`](https://scikit-learn.org/stable/modules/generated/sklearn.calibration.CalibratedClassifierCV.html) و [`FrozenEstimator`](https://scikit-learn.org/stable/modules/generated/sklearn.frozen.FrozenEstimator.html)
- scikit-learn — [Probability calibration](https://scikit-learn.org/stable/modules/calibration.html)
- scikit-learn — [`brier_score_loss`](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.brier_score_loss.html)، [`log_loss`](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.log_loss.html)
- scikit-learn — [Tuning the decision threshold](https://scikit-learn.org/stable/modules/classification_threshold.html)

</div>

<!-- nav-footer -->
---

<div dir="rtl">

قبلی: [چالش 3 — تقسیم زمانی و baseline‌هایی که شکستشان سخت است](03-split-and-baselines.md) · [فهرست دوره](../README.md) · بعدی: [چالش 5 — تحلیل خطا و drift: مدل کجا اشتباه می‌کند و آیا زمان آن را خراب می‌کند؟](05-errors-and-drift.md)

<sub>[یادستان](https://yaadestan.com) — <bdi>https://yaadestan.com</bdi></sub>

</div>
<!-- /nav-footer -->

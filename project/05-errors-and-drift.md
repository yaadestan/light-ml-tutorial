<div dir="rtl">

# چالش 5 — تحلیل خطا و drift: مدل کجا اشتباه می‌کند و آیا زمان آن را خراب می‌کند؟

</div>

<div dir="rtl">

> **هدف:** به‌جای نگاه‌کردن به یک عدد کلی، بفهمیم مدل در کدام نوع نظرها ضعیف است و آن «اشتباه‌ها» واقعاً اشتباه‌اند یا نه. بعد بررسی کنیم که با گذشت زمان، رفتار مدل تغییر می‌کند یا نه.

[برگشت به نقشه‌ی پروژه](README.md) · [چالش قبل: threshold و calibration](04-threshold-and-calibration.md)

<a id="sec-1"></a>

## ماجرا

[F1](../12-glossary.md#term-f1) روی [test](../12-glossary.md#term-train-val-test) برابر 0.861 است و همه راضی‌اند. ولی یک عدد کلی نمی‌گوید **کدام** نظرها را از دست می‌دهیم. پشتیبانی می‌پرسد: «نظری که نوشته *غذا خوب بود ولی سرد رسید* را می‌گیرید؟». برای جواب‌دادن باید خطاها را دسته‌بندی کنیم. کار دوم: شش ماه بعد باید بدانیم آیا مدل هنوز به همان خوبی کار می‌کند.

<a id="concepts"></a>

## مفاهیم این فصل

- **تحلیل خطا ([error analysis](../12-glossary.md#term-error-analysis)):** خطاهای مدل را فهرست می‌کنیم، به دسته‌های معنادار تقسیم می‌کنیم و برای هر دسته نرخ خطا را جدا اندازه می‌گیریم. اینجا دو نوع خطا داریم:
  - *missed complaint*: شکایتی که مدل نگرفت (برچسب واقعی «شکایت» است ولی مدل آن را نفرستاد). همان false negative است ([ماتریس درهم‌ریختگی](../01-stats-ml-fundamentals.md#confusion-matrix)).
  - *[false alarm](../12-glossary.md#term-false-alarm)*: نظری که مدل «شکایت» حساب کرد و فرستاد، ولی برچسب واقعی‌اش «مثبت و بی‌خطر» است. همان false positive است. در این فصل «مثبت» یعنی نظر راضی‌کننده و «منفی» یعنی شکایت.
- **کلمه‌ی نفی (negator):** کلماتی مثل «نبود»، «نمی»، «بدون». «سرد بود» منفی است ولی «سرد نبود» مثبت. مدل‌های مبتنی بر شمارش کلمه با نفی مشکل دارند.
- **کلمه‌ی تضاد (contrast word):** «ولی»، «اما»، «فقط». جمله‌ی «غذا خوب بود ولی سرد رسید» دو نیمه‌ی مخالف دارد و شکایت در نیمه‌ی دوم است.
- **حروف لاتین:** گاهی فارسی را با حروف لاتین می‌نویسند («khob bood»). مدل ما این نوشته‌ها را مثل هر کلمه‌ی دیگر می‌بیند، ولی در آموزش بسیار کم دیده است.
- **[drift](../12-glossary.md#term-data-drift) (رانش داده):** تغییر داده با گذشت زمان. دو نوع داریم:
  - *data drift*: ورودی‌ها عوض می‌شوند. مثلاً مشتری‌ها کلمه‌های جدید می‌نویسند.
  - *[concept drift](../12-glossary.md#term-concept-drift)*: رابطه‌ی ورودی و جواب عوض می‌شود. مثلاً همان جمله حالا معنای دیگری دارد.
  - توضیح بیشتر: [فصل 9](../09-model-lifecycle.md).
- **[PSI](../12-glossary.md#term-psi) (Population Stability Index):** عددی که می‌گوید توزیع یک مقدار (اینجا احتمال‌هایی که مدل می‌دهد) چقدر نسبت به دوره‌ی مرجع جابه‌جا شده.
  - مثال: روزی که مدل را آموزش دادیم، امتیازها در 10 [سطل](../12-glossary.md#term-bin) (bin) با تعداد برابر پخش شده بودند. اگر حالا همه‌ی امتیازها در یک سطل بیفتند، PSI بزرگ می‌شود.
  - فرمول: برای هر سطل، `r` سهم داده‌ها در دوره‌ی مرجع و `c` سهم آن در دوره‌ی تازه است. PSI مجموع `(c - r) × ln(c / r)` روی همه‌ی سطل‌هاست (`ln` لگاریتم طبیعی است).
  - چرا این فرمول؟ دو خاصیت دارد: اول اینکه `c - r` و `ln(c / r)` همیشه هم‌علامت‌اند (اگر سهم زیاد شده هر دو مثبت و اگر کم شده هر دو منفی‌اند، چون لگاریتمِ عدد کمتر از 1 منفی است)، پس حاصل‌ضربشان همیشه مثبت است و تغییرات سطل‌ها همدیگر را خنثی نمی‌کنند. دوم اینکه وقتی یک سطل خیلی خالی یا خیلی پر شود، لگاریتم جریمه‌اش را خیلی بیشتر از یک اختلاف ساده بالا می‌برد. اگر هیچ سهمی عوض نشده باشد، PSI صفر است.
  - مثال عددی با دو سطل: سهم‌های مرجع `0.5` و `0.5` بوده‌اند و حالا `0.8` و `0.2` شده‌اند. سطل اول `0.3 × ln(1.6) ≈ 0.141` اضافه می‌کند و سطل دوم `-0.3 × ln(0.4) ≈ 0.275`. مجموع حدود 0.416 است، یعنی تغییر بزرگ.
  - در کد ما سطل‌ها از دهک‌های دوره‌ی مرجع ساخته می‌شوند (دهک یعنی مرزهایی که داده‌ی مرتب‌شده را به 10 بخش هم‌اندازه تقسیم می‌کنند): مرزها طوری‌اند که در دوره‌ی مرجع هر سطل دقیقاً 10٪ داده داشته باشد.
  - قاعده‌ی تجربی: زیر 0.1 پایدار، 0.1 تا 0.25 هشدار، بالای 0.25 تغییر بزرگ.
- **[OOV](../12-glossary.md#term-oov) (out of [vocabulary](../12-glossary.md#term-vocabulary)):** سهم کلمه‌هایی که در داده‌ی آموزش هرگز ندیده‌ایم. اگر ناگهان زیاد شود، مردم دارند جور دیگری می‌نویسند.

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
"""Project chapter 5: error analysis (what kind of comment fails?) and drift (does time hurt the model?).

Run: uv run python code/project/p05_error_analysis_drift.py     (needs p03_split_baselines.py first)
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

sys.path.insert(0, str(Path(__file__).resolve().parent))
import plib  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
sp = pd.read_parquet(plib.OUT / "split_sample.parquet")
tr, va, te = (sp[sp.split == k] for k in ("train", "val", "test"))
te6 = te[te.rating == 6].copy()             # the ambiguous 6-star comments: read in part [2b], never used for the main numbers
va, te = va[va.rating != 6].copy(), te[te.rating != 6].copy()
T = 0.43                                    # the F1-best threshold found on validation in p03

m1 = LogisticRegression(C=4, max_iter=300).fit(plib.featurize(tr.norm), tr.y)
te["p"] = m1.predict_proba(plib.featurize(te.norm))[:, 1]
te["pred"] = (te.p >= T).astype(int)
P, R, F = plib.prf(te.y, te.pred)
print(f"model v1 on test: precision {P:.3f} recall {R:.3f} F1 {F:.3f} (n={len(te)})")

# ---- 1) which kinds of comment fail? --------------------------------------------------------------------------
GROUPS = {"has a negator (نبود / نمی / نه / بدون)": r"\bنبود|\bنمی|\bنه\b|بدون",
          "talks about delivery (پیک / ارسال / دیر / تاخیر)": r"\bپیک|\bارسال|\bدیر\b|\bتاخیر|\bتحویل",
          "has a contrast word (ولی / اما / فقط)": r"\bولی\b|\bاما\b|\bفقط\b",
          "has Latin letters": r"[a-z]"}
fn_rate = lambda d: float((d[d.y == 1].pred == 0).mean())
fp_rate = lambda d: float((d[d.y == 0].pred == 1).mean())
print(f"\n[1] error rates by kind of comment (all rows: missed complaints {fn_rate(te):.3f}, false alarms {fp_rate(te):.3f})")
for name, pat in GROUPS.items():
    s = te[te.norm.str.contains(pat)]
    print(f"  {name:52s} share {len(s) / len(te):.3f} | missed {fn_rate(s):.3f} | false alarms {fp_rate(s):.3f} | F1 {plib.prf(s.y, s.pred)[2]:.3f}")
te["len_bin"] = pd.cut(te.norm.str.len(), [0, 10, 30, 80, 200, 500])
print("  F1 by length (characters):", {str(k): round(plib.prf(g.y, g.pred)[2], 3) for k, g in te.groupby("len_bin", observed=True)})

fp, fn = te[(te.y == 0) & (te.pred == 1)], te[(te.y == 1) & (te.pred == 0)]
print(f"\n[2] false alarms: {len(fp)}; by star rating {fp.rating.value_counts().sort_index().to_dict()}")
print("    a sample of 10 false alarms (normalized text, stars, score):")
for r in fp.sample(10, random_state=plib.SEED).itertuples():
    print(f"    {int(r.rating):2d} stars  p={r.p:.2f}  {r.norm[:95]}")
print(f"    missed complaints: {len(fn)}; sample of 6:")
for r in fn.sample(6, random_state=plib.SEED).itertuples():
    print(f"    {int(r.rating):2d} stars  p={r.p:.2f}  {r.norm[:95]}")

# ---- 2b) the ambiguous 6-star comments that challenge 2 set aside: what does the model think of them? --------
te6["p"] = m1.predict_proba(plib.featurize(te6.norm))[:, 1]
te6["pred"] = (te6.p >= T).astype(int)
neg_words = GROUPS["has a negator (نبود / نمی / نه / بدون)"]
print(f"\n[2b] {len(te6)} test comments with 6 stars (official label 0, never used above)")
print(f"    flagged as negative: {te6.pred.mean():.3f} at T={T} and {(te6.p >= 0.5).mean():.3f} at 0.50 "
      f"| for comparison 8-star rows {te[te.rating == 8].pred.mean():.3f}, 4-star rows {te[te.rating == 4].pred.mean():.3f}")
print(f"    share with a negator word: {te6.norm.str.contains(neg_words).mean():.3f} "
      f"(8-star rows {te[te.rating == 8].norm.str.contains(neg_words).mean():.3f}, 4-star rows {te[te.rating == 4].norm.str.contains(neg_words).mean():.3f})")
for title, part in (("flagged (p >= T)", te6[te6.pred == 1]), ("not flagged", te6[te6.pred == 0])):
    print(f"    sample of 5 {title}:")
    for r in part.sample(5, random_state=plib.SEED).itertuples():
        print(f"      p={r.p:.2f}  {r.norm[:95]}")

# ---- 2) a fix for contrast sentences: extra features for the words after the contrast word ----------
contrast = te.norm.str.contains(GROUPS["has a contrast word (ولی / اما / فقط)"])
m2 = LogisticRegression(C=4, max_iter=300).fit(plib.featurize(tr.norm, version=2), tr.y)
te["p2"] = m2.predict_proba(plib.featurize(te.norm, version=2))[:, 1]
te["pred2"] = (te.p2 >= T).astype(int)
print("\n[3] features v2 = v1 + 'words after the last contrast word' (same model, same threshold)")
for name, mask in (("all test rows", np.ones(len(te), bool)), ("contrast-word rows", contrast.to_numpy())):
    s = te[mask]
    a, b = plib.prf(s.y, s.pred), plib.prf(s.y, s.pred2)
    print(f"  {name:20s} v1: P {a[0]:.3f} R {a[1]:.3f} F1 {a[2]:.3f} | v2: P {b[0]:.3f} R {b[1]:.3f} F1 {b[2]:.3f}")

# ---- 3) drift: does the deployed model (trained on 2020-2022) get worse later? ----------------------------
pool = sp[(sp.split != "train") & (sp.rating != 6)].copy()
pool["p"] = m1.predict_proba(plib.featurize(pool.norm))[:, 1]
pool["half"] = pool.ts.dt.year.astype(str) + "H" + ((pool.ts.dt.month > 6) + 1).astype(str)
ref = pool[pool.split == "val"].p.to_numpy()
train_vocab = {w for s in tr.norm for w in s.split()}
print("\n[4] monitoring table per half year (reference = 2023 validation scores)")
print(f"  {'period':7s} {'n':>6s} {'neg share':>9s} {'mean score':>10s} {'PSI':>6s} {'OOV words':>9s} {'F1 @0.43':>8s}")
for h, g in pool.groupby("half"):
    toks = [w for s in g.norm for w in s.split()]
    oov = float(np.mean([w not in train_vocab for w in toks]))
    print(f"  {h:7s} {len(g):6d} {g.y.mean():9.3f} {g.p.mean():10.3f} {plib.psi(ref, g.p.to_numpy()):6.3f} {oov:9.3f} "
          f"{plib.prf(g.y, (g.p >= T).astype(int))[2]:8.3f}")
```

<div dir="rtl">

چند نکته برای خواندن کد:

- `T = 0.43` همان threshold بهترین F1 در چالش 3 است، نه threshold هزینه‌ی چالش 4 (0.14). اینجا فقط می‌خواهیم نوع خطاها را ببینیم و با عددهای F1 چالش 3 (0.861) مقایسه کنیم. با 0.14 شکایت‌های از دست‌رفته کمتر و false alarmها بیشتر می‌شدند، پس اعداد جدول زیر با آن threshold فرق می‌کنند.
- `va.rating != 6` نظرهای با امتیاز مبهم 6 را کنار می‌گذارد ([چالش 2](02-labels-and-leakage.md)). به همین دلیل در `rating` فقط 2، 4، 8 و 10 می‌بینیم (2 و 4: منفی؛ 8 و 10: مثبت).
- ستون `y` برچسب واقعی است (1 یعنی شکایت، 0 یعنی مثبت) و `pred` تصمیم مدل (1 یعنی فرستاده شد). `p` احتمالی است که مدل برای شکایت‌بودن داده و `pred` از مقایسه‌ی `p` با `T` می‌آید.
- هر دسته با یک **[regex](../12-glossary.md#term-regex)** (الگوی جست‌وجو در متن) تعریف شده است.
  - `|` یعنی «یا». پس `r"ولی|اما"` نظرهایی را می‌گیرد که «ولی» یا «اما» دارند.
  - `\b` مرز کلمه است تا مثلاً «نه» در وسط یک کلمه‌ی دیگر پیدا نشود. برای «دیر» هم `\bدیر\b` گذاشتیم: `\b` اول جلوی «مدیر» و «مدیریت» را می‌گیرد (که «دیر» در وسطشان است) و `\b` آخر جلوی «دیروز» را. بدون آن‌ها این کلمه‌ها هم «درباره‌ی ارسال» حساب می‌شدند (همان درسی که تمرین 1 چالش 3 نشان داد).
  - حرف `r` قبل از رشته یعنی بک‌اسلش‌ها همان‌طور که هستند به regex برسند.
- `lambda d: ...` تابع کوتاه بی‌نام است: `fn_rate(s)` نسبت شکایت‌های واقعی (`y == 1`) را حساب می‌کند که مدل نفرستاد (`pred == 0`)، و `fp_rate(s)` نسبت نظرهای مثبت (`y == 0`) را که مدل اشتباهاً فرستاد (`pred == 1`).
- در `{'(0, 10]': 0.845, ...}` نماد `(0, 10]` یعنی «بیشتر از 0 و حداکثر 10 نویسه». این بازه‌ها را `pd.cut` از روی طول متن می‌سازد و `groupby` برای هر بازه جدا F1 را حساب می‌کند.
- `fp.sample(10, random_state=...)` ده false alarm تصادفی (ولی تکرارپذیر) برمی‌دارد و `itertuples()` آن‌ها را ردیف‌به‌ردیف برای چاپ می‌دهد.
- `plib.psi` همان فرمول بالاست: مرزهای سطل‌ها از دهک‌های امتیازهای مرجع می‌آیند، و سهم‌های خیلی کوچک را برای اینکه `ln` صفر نشود به 0.0001 می‌رسانیم (`eps` در `plib.py`).

خروجی:

</div>

```text
model v1 on test: precision 0.847 recall 0.876 F1 0.861 (n=53074)

[1] error rates by kind of comment (all rows: missed complaints 0.124, false alarms 0.039)
  has a negator (نبود / نمی / نه / بدون)               share 0.094 | missed 0.092 | false alarms 0.193 | F1 0.878
  talks about delivery (پیک / ارسال / دیر / تاخیر)     share 0.088 | missed 0.141 | false alarms 0.094 | F1 0.826
  has a contrast word (ولی / اما / فقط)                share 0.131 | missed 0.221 | false alarms 0.057 | F1 0.780
  has Latin letters                                    share 0.002 | missed 0.308 | false alarms 0.017 | F1 0.750
  F1 by length (characters): {'(0, 10]': 0.845, '(10, 30]': 0.818, '(30, 80]': 0.856, '(80, 200]': 0.898, '(200, 500]': 0.898}

[2] false alarms: 1647; by star rating {8.0: 1162, 10.0: 485}
    a sample of 10 false alarms (normalized text, stars, score):
     8 stars  p=0.67  سیب زمینی ها مونده و سفت بود
     8 stars  p=0.87  نان و قاشق گذاشته نشده بود بااین که داخل توضیحات هم تاکید کرده بودم
     8 stars  p=0.60  ابتدا سفارش کامل ارسال نشده بود ولی با پیگیری خوب پشتیبانی و پاسخگویی فروشگاه بسته تکمیلی ارسال
     8 stars  p=0.57  بعیدمیدونم به گردوی ارسالی بشه گفت ممتاز خیلی خیلی معمولی و البته به این قیمت نمیارزه
     8 stars  p=0.79  نان به نازکی لواش بود وسبوس آرد کم نسبت به قیمت کوچک وبسیار نازک نان بعنوان پرکنجد گرفتم ولی خی
     8 stars  p=0.66  ماست ترش سفارش دادم ولی کاملا شیرین بود
    10 stars  p=0.47  برای اولین بار بهتون سفارش دادم و میخوام بگم حیلی راضی بودم هم نازه بود اصلا هم خشک نبود من تاک
    10 stars  p=0.44  از پاکت به جای پلاستیک استفاده شود
    10 stars  p=0.87  هیچ وقت نا راضی نبودم
     8 stars  p=0.77  جوجه خیلی خیلی شور بود
    missed complaints: 1293; sample of 6:
     4 stars  p=0.21  سیب زمبنی اصلا خوب نبود خوراک گردن خوب نبود فقط قیمه لا پلو خوب بود
     2 stars  p=0.38  کیک کج شده بود
     4 stars  p=0.38  کباب ها به نسبت خوب بود ولی برنج افتضاح مشتری داره قیمت بالا پرداخت میکنه از کیفیت خوب استفاده 
     2 stars  p=0.12  یک مورد از فاکتور در زمان تحویل کسری داشت
     2 stars  p=0.36  گوشتش نچخته بود
     4 stars  p=0.27  کیفیت کم شده

[2b] 6926 test comments with 6 stars (official label 0, never used above)
    flagged as negative: 0.555 at T=0.43 and 0.487 at 0.50 | for comparison 8-star rows 0.170, 4-star rows 0.806
    share with a negator word: 0.261 (8-star rows 0.170, 4-star rows 0.292)
    sample of 5 flagged (p >= T):
      p=0.81  بوی زهم میداد و تند بود از گرسنگی مجبور شدیم بخوریم
      p=0.68  سفارش قبلی من با ن خمیر نان ساده بود مثل همیشه ولی متاسفانه به سلیقه خودشان بدون نظرسنجی خمیر ن
      p=0.44  این اقدام مصداق کم فروشی و برخلاف حقوق شهروندی است که ممکن است برای اسنب فود و فروشنده موجب تشک
      p=0.61  عدم توجه به توضیحات نذاشتن قاشق و چنگال
      p=0.80  کتلت اصلا خوب نبود
    sample of 5 not flagged:
      p=0.14  همه سفارش خوب بودولی چغندر3عددبزرگ گذاشته بودندکه موردانتظارنبودبرای یک کیلومیتوانستندچندین چغن
      p=0.38  ماهی با سر و دم و تیغ بود در انتخاب و هم در توضیحات چندبار ذکر کردم که لطفا ماهی فیله شود
      p=0.02  مقدار غذا کم بود ولی بسیار خوشمز
      p=0.11  هر بار مدل نوشیدنی ها متفاوت میشه درسته کیفیت خوبه ولی یکبار یخ فراموش میشه یکبار شات اضافه روی
      p=0.05  کیفیت خوب بسته بندی خوب ولی خورشت اصلا خوشمزه نبود

[3] features v2 = v1 + 'words after the last contrast word' (same model, same threshold)
  all test rows        v1: P 0.847 R 0.876 F1 0.861 | v2: P 0.847 R 0.875 F1 0.861
  contrast-word rows   v1: P 0.781 R 0.779 F1 0.780 | v2: P 0.790 R 0.775 F1 0.782

[4] monitoring table per half year (reference = 2023 validation scores)
  period       n neg share mean score    PSI OOV words F1 @0.43
  2023H1   19767     0.209      0.207  0.000     0.009    0.860
  2023H2   24186     0.202      0.201  0.000     0.010    0.857
  2024H1   23182     0.204      0.199  0.001     0.010    0.869
  2024H2   28846     0.192      0.187  0.004     0.010    0.856
  2025H1    1046     0.160      0.155  0.037     0.011    0.832
```

<div dir="rtl">

<a id="sec-3"></a>

## تحلیل نتیجه‌ها

<a id="error-analysis"></a>

### 1. کدام نوع نظر سخت‌تر است؟

> **یادآوری: confusion matrix و نرخ خطا در این فصل**
>
> **چیست؟** هر پیش‌بینی یکی از چهار حالت است: شکایت را گرفتیم (TP)، شکایت را گم کردیم (FN یا missed)، نظر بی‌خطر را اشتباهاً فرستادیم (FP یا false alarm)، نظر بی‌خطر را درست نفرستادیم (TN). این چهار شمارش «ماتریس درهم‌ریختگی» را می‌سازند. نرخ missed یعنی چه سهمی از شکایت‌های واقعی گم شد. نرخ false alarm یعنی چه سهمی از نظرهای بی‌خطر (واقعاً مثبت) اشتباهاً فرستاده شد. recall یعنی چه سهمی از شکایت‌های واقعی را گرفتیم، پس missed و recall مکمل‌اند.
>
> **چرا اینجا؟** یک عدد کلی مثل F1 برابر 0.861 نمی‌گوید خطا کجاست. اگر نرخ‌ها را جدا برای هر نوع نظر حساب کنیم، می‌بینیم مدل در کدام دسته ضعیف است و چه چیزی را باید بهتر کنیم.
>
> **چطور؟** در کد برای هر دسته (کلمه‌ی نفی، کلمه‌ی تضاد و ...) همین دو نرخ را جدا حساب می‌کنیم. روی کل test نرخ missed برابر 0.124 است. این همان `1 - recall` است، چون recall برابر 0.876 بود. نرخ false alarm برابر 0.039 است، یعنی از هر 1000 نظر بی‌خطر حدود 39 تا اشتباهاً فرستاده می‌شود. مثال: در دسته‌ی کلمه‌ی تضاد نرخ missed برابر 0.221 است، یعنی از هر 100 شکایتِ دارای «ولی» یا «اما» حدود 22 تا گم می‌شود، تقریباً 1.8 برابر میانگین. محاسبه: `0.221 / 0.124` حدود 1.8. دام رایج: نرخ false alarm را با «سهم هشدارهای اشتباه از همه‌ی هشدارها» (یعنی `1 - precision`) اشتباه می‌گیرند. این دو عدد فرق دارند، چون مخرج اولی همه‌ی نظرهای بی‌خطر است و مخرج دومی فقط نظرهای فرستاده‌شده.
>
> برای جزئیات بیشتر: [فصل 1، ماتریس درهم‌ریختگی](../01-stats-ml-fundamentals.md#confusion-matrix) و [precision و recall](../01-stats-ml-fundamentals.md#precision-recall)
>
> **خودآزمایی:** اگر recall برابر 0.90 باشد، نرخ missed چقدر است؟
>
> <details>
> <summary dir="rtl">جواب</summary>
>
> <div dir="rtl">
>
> `1 - 0.90` یعنی 0.10. از هر 100 شکایت واقعی، 10 تا گم می‌شود.
>
> </div>
>
> </details>

روی کل test، 12.4٪ از شکایت‌ها را از دست می‌دهیم (missed) و 3.9٪ از نظرهای مثبت را اشتباهاً منفی می‌دانیم (false alarm). حالا همین نرخ‌ها را برای دسته‌های مختلف می‌بینیم:

| دسته | سهم از test | missed | false alarm | F1 |
|---|---|---|---|---|
| همه | 1.000 | 0.124 | 0.039 | 0.861 |
| کلمه‌ی نفی | 0.094 | 0.092 | 0.193 | 0.878 |
| درباره‌ی ارسال و تحویل | 0.088 | 0.141 | 0.094 | 0.826 |
| کلمه‌ی تضاد | 0.131 | 0.221 | 0.057 | 0.780 |
| حروف لاتین | 0.002 | 0.308 | 0.017 | 0.750 |

</div>

![توزیع خطاهای missed و false alarm در گروه‌های متنی و نرخ ارجاع نظرهای ۶ستاره](../figures/p05_error_groups.png)

<div dir="rtl">

بزرگ‌ترین ضعف **کلمه‌ی تضاد** است. 13.1٪ نظرها «ولی»، «اما» یا «فقط» دارند و در آن‌ها 22.1٪ شکایت‌ها را از دست می‌دهیم. این حدود 1.8 برابر [میانگین](../12-glossary.md#term-mean) (0.124) است. مثال واقعی از شکایت‌های از دست‌رفته: «کباب ها به نسبت خوب بود ولی برنج افتضاح…» (در نمونه‌ی چاپ‌شده) و «حمص عالی بادمجان افتضاح» (در همین test است ولی در نمونه‌ی شش‌تایی چاپ نشده). مدل نیمه‌ی مثبت جمله را بیشتر وزن می‌دهد.

نکته‌ی دوم: در نظرهایی که کلمه‌ی نفی دارند، false alarm برابر 19.3٪ است، یعنی حدود پنج برابر میانگین. مثلاً «اصلاً هم خشک نبود» یا «هیچ وقت ناراضی نبودم» مثبت‌اند، ولی مدل «ناراضی» و «خشک» را می‌بیند.

دسته‌ی لاتین فقط حدود 0.2٪ ردیف‌ها (حدود 100 ردیف) است. با این تعداد نتیجه‌گیری قطعی نمی‌شود.

بر پایه‌ی طول، F1 برای نظرهای کوتاه (تا 30 نویسه) از میانگین پایین‌تر است (0.845 و 0.818) و برای نظرهای بلندتر از 80 نویسه بالاتر (0.898)؛ چون متن بلند شواهد بیشتری دارد.

### 2. در نمونه‌ی ما بیشتر «false alarm»ها واقعاً false alarm نیستند

1,647 false alarm داریم و همه‌شان امتیاز 8 (1162 مورد) یا 10 (485 مورد) دارند. [برچسب](../12-glossary.md#term-label) «مثبت» فقط از ستاره می‌آید، ولی ستاره‌ی 8 هم می‌تواند با یک شکایت همراه باشد.

ما ده نمونه‌ی چاپ‌شده را خودمان خواندیم:

- **شش** مورد شکایت روشن بودند: «سیب‌زمینی مونده و سفت»، «نان و قاشق گذاشته نشده بود»، «ماست ترش سفارش دادم ولی کاملاً شیرین بود»، «جوجه خیلی شور بود» و مانند آن.
- یک مورد شکایتی بود که با پیگیری حل شده بود.
- یک مورد پیشنهاد بود: «از پاکت به جای پلاستیک استفاده شود».
- **دو** مورد واقعاً اشتباه مدل بودند: «هیچ وقت ناراضی نبودم» و «اصلاً هم خشک نبود». در هر دو، یک کلمه‌ی منفی («ناراضی»، «خشک») با کلمه‌ی نفی خنثی شده است.

این قضاوت دستی روی ده نمونه است و نباید به کل 1647 مورد تعمیم داده شود. ولی جهت آن روشن است: «خطای مدل» اغلب خطای برچسب است. همین موضوع پشتیبانی را خوشحال می‌کند، چون شکایت‌های پنهان را می‌بیند.

شکایت‌های از دست‌رفته (1,293 مورد) بیشتر جمله‌های کوتاه و بدون کلمه‌ی منفی آشکارند: «کیک کج شده بود»، «کیفیت کم شده»، «یک مورد از فاکتور در زمان تحویل کسری داشت». هیچ‌کدام کلمه‌ای مثل «افتضاح» ندارند.

### نظرهای امتیاز 6: وعده‌ی چالش‌های 2 و 3

در [چالش 2](02-labels-and-leakage.md) و [چالش 3](03-split-and-baselines.md) قول دادیم نظرهای امتیاز 6 را جدا بخوانیم. بخش `[2b]` خروجی همین کار است: مدل v1 را (که روی ردیف‌های امتیاز 6 آموزش ندیده) روی 6926 نظر امتیاز 6 در test اجرا می‌کنیم.

- مدل با threshold این فصل (0.43) 55.5٪ از آن‌ها را منفی می‌داند (با 0.50 برابر 48.7٪). برچسب رسمی همه‌شان «مثبت» (0) است.
- برای مقایسه: همین نرخ برای ردیف‌های امتیاز 8 برابر 17.0٪ و برای امتیاز 4 برابر 80.6٪ است. یعنی امتیاز 6 تقریباً وسط دو دنیاست، نه مثبت و نه منفی.
- سهم نظرهایی که کلمه‌ی نفی دارند هم همین را می‌گوید: 26.1٪ (امتیاز 8: 17.0٪، امتیاز 4: 29.2٪).

ده نمونه‌ی چاپ‌شده را خودمان خواندیم. هر ده تا دست‌کم یک شکایت دارند:

- پنج نمونه‌ی «flagged» شکایت روشن‌اند: «بوی زهم می‌داد»، «کتلت اصلاً خوب نبود»، «قاشق و چنگال نگذاشتن» و مانند آن.
- پنج نمونه‌ی «not flagged» نظرهای مخلوط‌اند: «کیفیت خوب، بسته‌بندی خوب، ولی خورشت اصلاً خوشمزه نبود». مدل نیمه‌ی مثبت را بیشتر وزن می‌دهد (همان ضعف کلمه‌ی تضاد) و شکایت را نمی‌فرستد.

نتیجه (روی ده نمونه، پس قطعی نیست): ستاره‌ی 6 اغلب «راضی، ولی با یک ایراد» است و برچسب «مثبت» برایش درست نیست. بنابراین تصمیم چالش 2 درست بود: این ردیف‌ها نه در آموزش می‌آیند و نه در عدد اصلی ارزیابی. ولی برای پشتیبانی ارزش دارند، چون بخش بزرگی‌شان شکایت واقعی است. در تولید باید تصمیم گرفت با آن‌ها چه کنیم (مثلاً صف جداگانه)؛ این تصمیم کسب‌وکاری است و اینجا نمی‌گیریم.

### 3. یک اصلاح که جواب نداد

برای ضعف کلمه‌ی تضاد یک [ویژگی](../12-glossary.md#term-feature) اضافه کردیم (نسخه‌ی v2): کلمه‌های بعد از **آخرین** کلمه‌ی تضاد را با پیشوند `a:` دوباره به مدل می‌دهیم، با این فرض که شکایت معمولاً بعد از «ولی» است. نتیجه:

| مجموعه | v1: F1 | v2: F1 |
|---|---|---|
| همه‌ی test | 0.861 | 0.861 |
| فقط نظرهای با کلمه‌ی تضاد | 0.780 | 0.782 |

بهبود در حد 0.002 است، یعنی در محدوده‌ی نویز. تصمیم: **v2 را رها می‌کنیم** و v1 را نگه می‌داریم؛ مدل ساده‌تر است و لازم نیست [سرویس TypeScript](../12-glossary.md#term-typescript) هم تغییر کند. این نمونه نشان می‌دهد چرا هر «اصلاح خوش‌فکر» را باید قبل از انتشار اندازه گرفت. کد `analyzer_v2` در `plib.py` مانده است تا بتوانی با ایده‌های دیگر تمرین کنی.

<a id="does-time-hurt"></a>

### 4. آیا زمان مدل را خراب می‌کند؟

> **یادآوری: توزیع، دهک و OOV در مانیتورینگ این فصل**
>
> **چیست؟** توزیع یعنی مقدارها چطور پخش شده‌اند. اگر مقدارها را از کوچک به بزرگ مرتب کنیم و به 10 بخش هم‌اندازه ببریم، مرزها «دهک»‌ها هستند. (صدک 10 مقداری است که 10٪ داده‌ها از آن کوچک‌ترند، صدک 20 مقداری است که 20٪ از آن کوچک‌ترند و همین‌طور تا آخر.) هر بخش 10٪ داده دارد. واژگان یعنی کلمه‌هایی که مدل در آموزش دیده است. OOV سهم کلمه‌های تازه‌ای است که در واژگان نبودند.
>
> **چرا اینجا؟** مدل را یک بار آموزش می‌دهیم ولی نظرها هر ماه تازه می‌آیند. اگر شکل توزیع امتیازها یا کلمه‌ها عوض شود، شاید مدل دیگر مثل روز آموزش کار نکند. برچسب‌ها دیر می‌رسند، ولی امتیاز و کلمه‌ها همان لحظه در دسترس‌اند و می‌توان زود هشدار گرفت.
>
> **چطور؟** مرزهای سطل‌ها را از دهک‌های امتیازهای validation سال 2023 ساختیم. در دوره‌ی مرجع هر سطل 10٪ نظر دارد. هر دوره‌ی تازه را در همین سطل‌ها می‌ریزیم و سهم‌ها را مقایسه می‌کنیم. اگر هیچ چیز عوض نشده باشد، سهم هر سطل باز هم نزدیک 10٪ است و PSI نزدیک صفر. در جدول مانیتورینگ زیر PSI تا 2024H2 حداکثر 0.004 است و OOV نزدیک 0.01 می‌ماند، یعنی از هر 100 کلمه‌ی نظرهای تازه حدود 1 کلمه را مدل قبلاً ندیده. برای 2025H1 هم PSI برابر 0.037 است، کمتر از 0.1. دام: تعداد 1,046 نظر برای قضاوت قطعی کم است.
>
> برای جزئیات بیشتر: [فصل 1، percentile و quantile](../01-stats-ml-fundamentals.md#quantile) و [توزیع‌ها و histogram](../01-stats-ml-fundamentals.md#distributions)
>
> **خودآزمایی:** اگر در دوره‌ی تازه 30٪ نظرها در یک سطلی بیفتند که در مرجع 10٪ بود، این نشانه‌ی چیست؟
>
> <details>
> <summary dir="rtl">جواب</summary>
>
> <div dir="rtl">
>
> نشانه‌ی جابه‌جایی توزیع است. سهم آن سطل سه برابر شده و PSI بالا می‌رود. باید بررسی کنیم چه چیزی در نظرها عوض شده.
>
> </div>
>
> </details>

جدول مانیتورینگ نیم‌سالانه (مرجع: امتیازهای [validation](../12-glossary.md#term-train-val-test) سال 2023):

| دوره | تعداد | سهم منفی | میانگین امتیاز | PSI | OOV | F1 |
|---|---|---|---|---|---|---|
| 2023H1 | 19767 | 0.209 | 0.207 | 0.000 | 0.009 | 0.860 |
| 2023H2 | 24186 | 0.202 | 0.201 | 0.000 | 0.010 | 0.857 |
| 2024H1 | 23182 | 0.204 | 0.199 | 0.001 | 0.010 | 0.869 |
| 2024H2 | 28846 | 0.192 | 0.187 | 0.004 | 0.010 | 0.856 |
| 2025H1 | 1046 | 0.160 | 0.155 | 0.037 | 0.011 | 0.832 |

یک نکته‌ی صادقانه: ردیف‌های validation هم جزو ردیف‌های 2023 این جدول‌اند و هم مرجع PSI. پس PSI سال 2023 تقریباً از قبل صفر است. ردیف‌های 2024 و بعد از آن مقایسه‌ی واقعی‌اند.

در این داده [drift](../12-glossary.md#term-drift) قابل‌توجهی نمی‌بینیم:

- PSI تا 2024H2 حداکثر 0.004 است.
- OOV ثابت است (حدود 0.01).
- F1 بین 0.856 و 0.869 می‌ماند.

تنها نشانه‌ی ملایم، کاهش تدریجی سهم نظرهای منفی از 0.209 به 0.192 است. میانگین امتیاز مدل هم تقریباً همان را دنبال می‌کند (از 0.207 به 0.187).

آخرین ردیف فقط 1,046 نظر دارد (ژانویه‌ی 2025، چون تا همان‌جا داده داریم). این عدد کم است. PSI برابر 0.037 هنوز زیر 0.1 است، و F1 برابر 0.832 با این تعداد نمونه تغییر معناداری نیست.

**نتیجه‌ی مهم:** [retrain](../12-glossary.md#term-retrain) «چون شش ماه گذشته» لازم نیست. در [چالش 7](07-promotion-and-monitoring.md) یک قاعده‌ی روشن برای تصمیم‌گیری می‌نویسیم و نشان می‌دهیم اگر drift واقعی رخ بدهد (مثلاً یک تغییر املای شبیه‌سازی‌شده)، هشدار چطور کار می‌کند.

<a id="sec-4"></a>

## اشتباهات رایج

- **قضاوت فقط با یک عدد کلی.** F1 برابر 0.861 همین‌قدر می‌تواند از 0.78 در یک دسته و 0.90 در دسته‌ی دیگر ساخته شده باشد.
- **«false alarm» را به‌طور خودکار «خطای مدل» دانستن.** وقتی [برچسب نویزی](../12-glossary.md#term-label-noise) است، گاهی مدل درست می‌گوید و برچسب غلط است. حداقل چند ده نمونه را با چشم بخوان.
- **تعمیم از یک نمونه‌ی ده‌تایی.** برای تصمیم‌های بزرگ باید دست‌کم چند صد نمونه را بخوانی و تعداد را گزارش کنی.
- **اضافه‌کردن ویژگی بدون ارزیابی.** v2 منطقی به نظر می‌رسید ولی چیزی اضافه نکرد.
- **retrain زمان‌بندی‌شده بدون شواهد.** اگر مانیتورینگ تغییری نشان نمی‌دهد، retrain فقط ریسک انتشار را اضافه می‌کند.

<a id="sec-5"></a>

## تمرین‌ها

**تمرین 1.** 20 شکایت از دست‌رفته‌ی دیگر را با [seed](../12-glossary.md#term-seed) دیگری نمونه‌گیری کن و بخوان (راهنما: در `p05_error_analysis_drift.py` عدد 6 در `fn.sample(6, ...)` را 20 و `random_state` را 7 کن). چه الگوی دیگری می‌بینی؟ (پاسخ باز است؛ نتیجه را با دوستان مقایسه کن.)

<details>
<summary dir="rtl">حل</summary>

در اجرای ما شکایت‌های از دست‌رفته بیشتر جمله‌های کوتاه درباره‌ی نقص مشخص بودند («کج شده»، «کسری داشت»، «کم شده»). اگر تو هم همین را دیدی، یعنی مدل [n-gram](../12-glossary.md#term-ngram) ما با نقص‌های فیزیکی خاص و کم‌تکرار مشکل دارد. راه‌حل‌های ممکن: داده‌ی بیشتر یا یک مدل که معنای کلمه را بداند ([embedding](../12-glossary.md#term-embedding))، که در [فصل 11](../11-what-next.md) درباره‌اش حرف می‌زنیم.

</details>

**تمرین 2.** از بین 1,647 false alarm، چندتا احتمال بیش از 0.8 دارند و چندتا امتیاز 10؟

<details>
<summary dir="rtl">حل</summary>

<div dir="ltr">

```python
# te: test rows without 6 stars, with the model score in column p (as in p05); T = 0.43
fp = te[(te.y == 0) & (te.p >= T)]
print(f"false alarms {len(fp)}; with p >= 0.8: {(fp.p >= 0.8).sum()}; with 10 stars: {(fp.rating == 10).sum()}")
```

</div>

(نسخه‌ی کامل در `p09_exercises.py`.) خروجی:

<div dir="ltr">

```text
false alarms 1647; with p >= 0.8: 296; with 10 stars: 485
```

</div>

296 مورد احتمال بالای 0.8 دارند و 485 مورد امتیاز 10. نظرهایی که هر دو شرط را دارند (مدل بسیار مطمئن است و مشتری امتیاز 10 داده) اولین گروهی‌اند که باید با چشم بررسی شوند: یا مدل با اطمینان اشتباه می‌کند (مثل نفی یک کلمه‌ی منفی)، یا ستاره با متن فرق جدی دارد.

</details>

**تمرین 3 (فکری).** چرا در جدول مانیتورینگ ستون «سهم منفی» و «میانگین امتیاز» تقریباً برابرند؟ این برای چه خوب است؟

<details>
<summary dir="rtl">حل</summary>

اگر احتمال‌های مدل [calibrated](../12-glossary.md#term-calibration) باشند، میانگین‌شان باید نزدیک سهم واقعی کلاس باشد. مدل ما در تک‌تک سطل‌ها کامل calibrated نیست (چالش 4)، ولی میانگین کل را خوب نگه می‌دارد. این یعنی می‌توانیم **بدون برچسب** (که دیر می‌رسند) میانگین امتیاز را مانیتور کنیم و آن را زودترین نشانه‌ی تغییر سهم شکایت‌ها بدانیم.

</details>

</div>

<a id="sec-6"></a>

<div dir="rtl">

## منابع

</div>

<div dir="rtl">

- scikit-learn — [`LogisticRegression`](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LogisticRegression.html)
- pandas — [`Series.str.contains`](https://pandas.pydata.org/docs/reference/api/pandas.Series.str.contains.html)، [`pandas.cut`](https://pandas.pydata.org/docs/reference/api/pandas.cut.html)
- NumPy — [`numpy.histogram`](https://numpy.org/doc/stable/reference/generated/numpy.histogram.html)
- قاعده‌ی 0.1 و 0.25 برای PSI یک قاعده‌ی تجربی رایج است، نه یک قضیه؛ آستانه‌ها را برای مسئله‌ی خودت با داده‌ی بدون drift calibrate کن (تمرین 1 چالش 7).

</div>

<!-- nav-footer -->
---

<div dir="rtl">

قبلی: [چالش 4 — threshold را هزینه تعیین می‌کند، و احتمال‌ها باید راست بگویند](04-threshold-and-calibration.md) · [فهرست دوره](../README.md) · بعدی: [چالش 6 — مدل را کوچک کنیم و در یک سرویس TypeScript بنشانیم](06-package-and-serve.md)

<sub>[یادستان](https://yaadestan.com) — <bdi>https://yaadestan.com</bdi></sub>

</div>
<!-- /nav-footer -->

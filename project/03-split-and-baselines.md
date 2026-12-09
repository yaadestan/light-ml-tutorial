<div dir="rtl">

# چالش 3 — تقسیم زمانی و baseline‌هایی که شکستشان سخت است

</div>

<div dir="rtl">

> **هدف:** داده را طوری تقسیم کنیم که مثل آینده‌ی واقعی باشد، و قبل از ستایش مدل، ساده‌ترین جایگزین‌ها را اندازه بگیریم تا بدانیم مدل واقعاً چقدر ارزش اضافه می‌آورد.

[برگشت به نقشه‌ی پروژه](README.md) · [چالش قبل: برچسب و نشت داده](02-labels-and-leakage.md)

<a id="sec-1"></a>

## ماجرا

بعد از فصل قبل، نشت ستاره را بستیم و [برچسب‌های مبهم](../12-glossary.md#term-label-noise) را کنار گذاشتیم. حالا باید با یک سؤال صادقانه روبه‌رو شویم: «این مدل ماه‌های آینده چقدر خوب خواهد بود؟». جواب به شکل تقسیم داده بستگی دارد. دو پرسش دیگر هم هست که هر مدیر محصولی می‌پرسد: «ساده‌ترین راه‌حل چه می‌کرد؟» و «آیا مدل ارزشش را دارد؟».

<a id="sec-2"></a>

## مفاهیم این فصل

- **تقسیم تصادفی در برابر تقسیم زمانی:** در تقسیم تصادفی، ردیف‌های 2024 در [train](../12-glossary.md#term-train-val-test) و ردیف‌های 2020 در test قرار می‌گیرند؛ یعنی مدل «آینده» را دیده است. در تقسیم زمانی، train قدیمی‌ترین بخش است و test جدیدترین. جزئیات: [مبانی، split زمانی](../01-stats-ml-fundamentals.md#temporal-split).
- **train، validation و test:** train برای آموزش، validation برای تنظیم تصمیم‌ها (مثل [threshold](../12-glossary.md#term-threshold))، و test یک بار و فقط برای گزارش نهایی. تعریف کامل: [مبانی، train / validation / test](../01-stats-ml-fundamentals.md#train-val-test).
- **threshold (آستانه):** مدل برای هر نظر یک احتمال می‌دهد. threshold عددی است که اگر احتمال از آن بالاتر باشد، نظر را «منفی» اعلام می‌کنیم.
  - مثال: نظری با `p = 0.35`. با `threshold = 0.5` «مثبت» می‌ماند و شکایتش از دست می‌رود؛ با `threshold = 0.3` «منفی» اعلام می‌شود و برای پشتیبانی می‌رود. پایین‌تر آوردن threshold، باعث می‌شود recall بالا برود و false alarm بیشتر شود.
  - چرا روی validation انتخاب می‌شود: اگر آن را روی test تنظیم کنیم، عدد نهایی خوش‌بینانه می‌شود.
- **[baseline](../12-glossary.md#term-baseline):** ساده‌ترین روشی که می‌شود بدون یادگیری ماشین نوشت. اگر مدل نتواند آن را شکست بدهد، ارزشی ندارد. توضیح: [مبانی، baseline](../01-stats-ml-fundamentals.md#baseline).
- **قاعده‌ی کلیدواژه ([rule](../12-glossary.md#term-rule)):** فهرستی از کلمه‌ها مثل «سرد»، «دیر»، «افتضاح»؛ هر نظری که یکی از آن‌ها را داشته باشد «منفی» است.
  - مثال: «غذا سرد رسید» منفی می‌شود (درست)، ولی «غذا سرد نبود، عالی بود» هم به‌خاطر «سرد» منفی می‌شود (غلط)، چون قاعده نفی را نمی‌فهمد.
  - چرا آن را می‌سازیم: ساده، سریع و قابل‌توضیح است و نشان می‌دهد مدل واقعاً چقدر بیشتر از «چند کلمه‌ی بد» می‌فهمد.
- **Naive [Bayes](../12-glossary.md#term-bayes):** مدلی بسیار ساده که برای هر کلمه می‌شمارد در نظرهای منفی چند بار آمده و در نظرهای مثبت چند بار؛ بعد این شواهد را کنار هم می‌گذارد. مثال (با عددهای فرضی): فرض کن 1,000 نظر داریم که 180 تا منفی و 820 تا مثبت‌اند. کلمه‌ی «سرد» در 10٪ نظرهای منفی (18 نظر) و فقط در 1٪ نظرهای مثبت (حدود 8 نظر) آمده است. پس از 26 نظری که «سرد» دارند، 18 تایش منفی است: `18 / (18 + 8) ≈ 69٪` (و به زبان نسبت‌ها: `0.18 × 0.10 = 0.0180` در برابر `0.82 × 0.01 = 0.0082`). اگر کلمه‌های دیگری هم باشد، نسبت‌هایشان همین‌طور در هم ضرب می‌شود. «[Naive](../12-glossary.md#term-naive)» (ساده‌لوح) به این دلیل است که مدل فرض می‌کند کلمه‌ها از هم مستقل‌اند. ما از آن به‌عنوان نماینده‌ی «مدل خیلی ساده‌ی آماری» استفاده می‌کنیم.
- **مدل اصلی:** `LogisticRegression` (مدلی که برای هر [ویژگی](../12-glossary.md#term-feature) یک وزن یاد می‌گیرد؛ توضیح در [چالش 2](02-labels-and-leakage.md)) روی [n-gram](../12-glossary.md#term-ngram)‌های [hashed](../12-glossary.md#term-hash). مفهوم hashing در [فصل 2](../02-text-classification.md) توضیح داده شده: به‌جای نگه‌داشتن فهرست همه‌ی n-gram‌ها، با یک تابع hash هر n-gram را به یکی از 262144 خانه نگاشت می‌کنیم. اندازه‌ی مدل ثابت می‌ماند.

<a id="sec-3"></a>

## داده و تقسیم

> **یادآوری: train، validation، test و تقسیم زمانی در این فصل**
>
> **چیست؟** train بخشی از داده است که مدل از آن یاد می‌گیرد. validation بخشی است که با آن تصمیم‌ها را تنظیم می‌کنیم، مثل انتخاب threshold. test بخشی است که فقط یک بار، برای گزارش نهایی، به آن نگاه می‌کنیم. در تقسیم زمانی، train قدیمی‌ترین بخش و test جدیدترین بخش است.
>
> **یک مثال کوچک.** سه بخش زمانی را مثل سه سال تحصیلی تصور کن. با تمرین‌های سال‌های قبل درس می‌خوانی (train)، با آزمون آزمایشی تنظیم می‌شوی (validation) و در امتحان نهایی سؤال‌های تازه می‌بینی (test).
>
> **چرا اینجا؟** سرویس همیشه نظرهای آینده را می‌بیند، نه گذشته را. اگر ردیف‌ها را تصادفی تقسیم کنیم، مدل ممکن است نظرهای 2024 را در آموزش ببیند و روی 2020 امتحان شود، یعنی از آینده خبر داشته باشد. اگر تصمیم‌ها را روی test بگیریم، test هم دیگر امتحان بی‌طرف نیست، چون برایش بهینه‌سازی کرده‌ایم.
>
> **چطور؟** همین چیدمان را اینجا ساختیم: train از 2020 تا 2022 (150,000 ردیف)، validation از 2023 (50,000 ردیف) و test از 2024 به بعد (60,000 ردیف). سهم نظر منفی در این سه بخش 0.215 و 0.181 و 0.174 است. یعنی نسبت شکایت‌ها با زمان کمی عوض شده است. دلیل اصلی تقسیم زمانی این تغییر نیست؛ دلیلش این است که سرویس واقعی همیشه روی آینده کار می‌کند، پس امتحان هم باید همین شرایط را داشته باشد. در بخش «1. آیا نوع تقسیم نتیجه را عوض می‌کند؟» (پایین‌تر) اندازه گرفتیم که در این داده تقسیم زمانی نتیجه را بدتر نکرد (F1 برابر 0.858)، ولی این یک مشاهده است، نه قانون.
>
> برای جزئیات بیشتر: [فصل 1، train / validation / test](../01-stats-ml-fundamentals.md#train-val-test) و [split زمانی](../01-stats-ml-fundamentals.md#temporal-split)
>
> **خودآزمایی:** چرا threshold را روی validation انتخاب می‌کنیم و نه روی test؟ (راهنما: به «چرا اینجا؟» و به نقش test نگاه کن.)
>
> <details>
> <summary dir="rtl">جواب</summary>
>
> <div dir="rtl">
>
> چون test باید فقط یک بار و برای گزارش نهایی دیده شود. اگر threshold را با نگاه به test انتخاب کنیم، عدد test برای همان انتخاب بهینه شده و خوش‌بینانه می‌شود.
>
> </div>
>
> </details>

داده را به سه بخش زمانی تقسیم می‌کنیم:

- train: نمونه‌ای از 2020 تا 2022 (150,000 ردیف، بدون نظرهای امتیاز 6).
- validation: نمونه‌ای از 2023 (50,000 ردیف).
- test منجمد: نمونه‌ای از 2024 به بعد (60,000 ردیف). «منجمد» یعنی تا لحظه‌ی گزارش نهایی هیچ تصمیمی بر پایه‌ی آن نمی‌گیریم.

چرا فقط 150,000 ردیف و نه همه‌ی ردیف‌ها؟ تا هر اجرا چند دقیقه طول بکشد، نه ساعت‌ها. همین نمونه در فایل `split_sample.parquet` ذخیره می‌شود تا فصل‌های بعد دقیقاً همین ردیف‌ها را بخوانند.

اجرا: `uv run python code/project/p03_split_baselines.py` (بعد از `p01`؛ حدود 2 دقیقه).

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
"""Project chapter 3: a temporal split vs a random split, and baselines that are hard to beat.

Run: uv run python code/project/p03_split_baselines.py      (needs p01_clean.py first)
Writes: outputs/project/split_sample.parquet (the exact rows used later by p04..p07)
"""
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB

sys.path.insert(0, str(Path(__file__).resolve().parent))
import plib  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
df = pd.read_parquet(plib.OUT / "clean.parquet")


def take(mask, n):
    d = df[mask]
    return d.sample(min(n, len(d)), random_state=plib.SEED)


# Time order: train = 2020-2022, validation = 2023, test (frozen) = 2024 and later.
# 6-star rows are ambiguous (challenge 2): never used for training, and reported separately.
tr = take((df.year <= 2022) & (df.rating != 6), 150_000)
va = take(df.year == 2023, 50_000)
te = take(df.year >= 2024, 60_000)
sp = pd.concat([tr.assign(split="train"), va.assign(split="val"), te.assign(split="test")]).reset_index(drop=True)
dest = plib.OUT / "split_sample.parquet"
sp.to_parquet(dest.with_suffix(".parquet.part"), index=False)
os.replace(dest.with_suffix(".parquet.part"), dest)
print(f"train {len(tr)} ({tr.ts.min():%Y-%m} .. {tr.ts.max():%Y-%m}) | val {len(va)} | test {len(te)} "
      f"({te.ts.min():%Y-%m} .. {te.ts.max():%Y-%m}) | negative share {tr.y.mean():.3f} / {va.y.mean():.3f} / {te.y.mean():.3f}")
clear = lambda d: (d.rating != 6).to_numpy()   # evaluation rows with an unambiguous label
print(f"rows with clear labels: val {clear(va).sum()}, test {clear(te).sum()}")

Xtr, Xva, Xte = (plib.featurize(d.norm) for d in (tr, va, te))


def f1_at(y, p, t):
    return plib.prf(y, (p >= t).astype(int))[2]


def best_threshold(y, p):
    ts = np.linspace(0.02, 0.98, 97)
    return float(ts[int(np.argmax([f1_at(y, p, t) for t in ts]))])


# ---- 1) does the split change the conclusion? -----------------------------------------------------
pool = take((df.year >= 2020) & (df.rating != 6), 300_000).reset_index(drop=True)
Xp, yp = plib.featurize(pool.norm), pool.y.to_numpy()
rng = np.random.default_rng(plib.SEED)
splits = {
    "random rows": rng.random(len(pool)) < 0.2,
    "by customer": (pd.util.hash_pandas_object(pool.customer, index=False).to_numpy() % 5) == 0,
    "by time (2024+)": (pool.year >= 2024).to_numpy(),
}
print("\n[1] same model (C=4), same data, three ways of holding out rows")
for name, msk in splits.items():
    m = LogisticRegression(C=4, max_iter=300).fit(Xp[~msk], yp[~msk])
    p = m.predict_proba(Xp[msk])[:, 1]
    P, R, F = plib.prf(yp[msk], p >= 0.5)
    print(f"  {name:16s} test rows {int(msk.sum()):6d} | negative share {yp[msk].mean():.3f} | "
          f"precision {P:.3f} recall {R:.3f} F1 {F:.3f}")

# ---- 2) baselines: majority, a keyword rule, Naive Bayes on words, logistic regression ---------------
KEYWORDS = ["افتضاح", "مزخرف", "بی کیفیت", "بد بود", "سرد", "دیر", "نرسید", "سفت", "بیات", "شور", "خام",
            "کم بود", "نبود", "گرون", "پشیمون", "مونده"]
rule = lambda d: d.norm.map(lambda s: int(any(k in s for k in KEYWORDS))).to_numpy()
cv = CountVectorizer(token_pattern=r"\S+", min_df=2, binary=True)
Ctr, Cva, Cte = cv.fit_transform(tr.norm), cv.transform(va.norm), cv.transform(te.norm)
nb = MultinomialNB(alpha=1.0).fit(Ctr, tr.y)
lr = LogisticRegression(C=4, max_iter=300).fit(Xtr, tr.y)

cv_mask, ct_mask = clear(va), clear(te)
rows = []
prob = {"Naive Bayes (word counts)": (nb.predict_proba(Cva)[:, 1], nb.predict_proba(Cte)[:, 1]),
        "LogisticRegression (hashed n-grams)": (lr.predict_proba(Xva)[:, 1], lr.predict_proba(Xte)[:, 1])}
rows.append(("majority class", 0.0, 0.0, 0.0))
yv, yt = va.y.to_numpy()[cv_mask], te.y.to_numpy()[ct_mask]
rt = rule(te)[ct_mask]
rows.append(("keyword rule (16 words)", *plib.prf(yt, rt)))
for name, (pv, pt) in prob.items():
    t = best_threshold(yv, pv[cv_mask])        # threshold picked on validation only
    rows.append((f"{name}, t={t:.2f}", *plib.prf(yt, pt[ct_mask] >= t)))
print("\n[2] test rows with clear labels (threshold chosen on validation)")
print(f"  {'model':52s} precision recall  F1")
for name, P, R, F in rows:
    print(f"  {name:52s} {P:9.3f} {R:6.3f} {F:5.3f}")
t_lr = best_threshold(yv, prob['LogisticRegression (hashed n-grams)'][0][cv_mask])
p6 = prob['LogisticRegression (hashed n-grams)'][1][~ct_mask]
print(f"  6-star test rows ({int((~ct_mask).sum())}): the model calls {np.mean(p6 >= t_lr):.1%} of them negative (label says 0%)")

# ---- 3) a threshold promise made on one period, kept (or not) in the next ----------------------------
pv = prob["LogisticRegression (hashed n-grams)"][0][cv_mask]
ts = np.linspace(0.05, 0.95, 91)
t85 = next(t for t in ts if plib.prf(yv, pv >= t)[0] >= 0.85)
print(f"\n[3] smallest threshold with precision >= 0.85 on the 2023 validation rows: {t85:.2f}")
tt = te[ct_mask]
ptc = prob["LogisticRegression (hashed n-grams)"][1][ct_mask]
for yr in sorted(tt.year.unique()):
    m = (tt.year == yr).to_numpy()
    P, R, _ = plib.prf(tt.y.to_numpy()[m], ptc[m] >= t85)
    print(f"  {yr}: negative share {tt.y.to_numpy()[m].mean():.3f} | precision {P:.3f} recall {R:.3f} (n={int(m.sum())})")
```

<div dir="rtl">

چند نکته برای خواندن کد:

- `take(mask, n)` از ردیف‌های انتخاب‌شده با `mask` یک نمونه‌ی تصادفی `n` تایی می‌گیرد.
- `pd.concat([...])` سه جدول train و validation و test را زیر هم می‌گذارد. `assign(split=...)` به هر کدام ستونی با نام بخش اضافه می‌کند. همین جدول در `split_sample.parquet` ذخیره می‌شود.
- `f1_at(y, p, t)` یعنی «اگر هر نظری که احتمالش از `t` کمتر نیست را منفی بدانیم، [F1](../12-glossary.md#term-f1) چند می‌شود».
- `best_threshold` همه‌ی `t`‌های 0.02 تا 0.98 (با گام 0.01) را امتحان می‌کند و آن را که بیشترین F1 را می‌دهد برمی‌گرداند. `np.argmax(فهرست)` جایگاه بزرگ‌ترین مقدار فهرست را می‌دهد و `np.argmin` جایگاه کوچک‌ترین را. این کار **فقط روی validation** انجام می‌شود.
- `CountVectorizer(token_pattern=r"\S+", min_df=2, binary=True)` سه کار می‌کند. متن را به کلمه‌ها می‌شکند (هر تکه‌ی بدون فاصله یک کلمه است). کلمه‌هایی را که در کمتر از دو نظر آمده‌اند کنار می‌گذارد، چون کلمه‌ی تک‌بار چیزی برای تعمیم به نظر تازه نمی‌دهد و فقط واژگان را بزرگ می‌کند. و فقط «هست یا نیست» را ثبت می‌کند.
- `MultinomialNB(alpha=1.0)` همان Naive Bayes است. `alpha=1` یعنی به شمارش هر کلمه یک واحد اضافه می‌کنیم تا کلمه‌ی ندیده احتمال صفر نگیرد (چون در Naive Bayes احتمال کلمه‌ها در هم ضرب می‌شوند، اگر حتی یک کلمه‌ی تازه احتمال صفر بگیرد کل حاصل‌ضرب را صفر می‌کند و بقیه‌ی کلمه‌های نظر را خراب می‌کند).
- `next(t for t in ts if شرط)` در بخش 3 اولین `t` از فهرست `ts` را برمی‌گرداند که شرط برایش برقرار است. چون `ts` صعودی است، کوچک‌ترین threshold را می‌دهد.
- `*plib.prf(...)` سه عدد [precision](../12-glossary.md#term-precision) و [recall](../12-glossary.md#term-recall) و F1 را در همان ردیف جدول می‌گذارد.

خروجی:

</div>

```text
train 150000 (2020-01 .. 2022-12) | val 50000 | test 60000 (2024-01 .. 2025-01) | negative share 0.215 / 0.181 / 0.174
rows with clear labels: val 43953, test 53074

[1] same model (C=4), same data, three ways of holding out rows
  random rows      test rows  59969 | negative share 0.208 | precision 0.862 recall 0.853 F1 0.858
  by customer      test rows  60545 | negative share 0.207 | precision 0.854 recall 0.852 F1 0.853
  by time (2024+)  test rows 102438 | negative share 0.202 | precision 0.878 recall 0.840 F1 0.858

[2] test rows with clear labels (threshold chosen on validation)
  model                                                precision recall  F1
  majority class                                           0.000  0.000 0.000
  keyword rule (16 words)                                  0.607  0.547 0.575
  Naive Bayes (word counts), t=0.39                        0.766  0.897 0.826
  LogisticRegression (hashed n-grams), t=0.43              0.847  0.876 0.861
  6-star test rows (6926): the model calls 55.5% of them negative (label says 0%)

[3] smallest threshold with precision >= 0.85 on the 2023 validation rows: 0.46
  2024: negative share 0.197 | precision 0.860 recall 0.860 (n=52028)
  2025: negative share 0.160 | precision 0.840 recall 0.820 (n=1046)
```

<div dir="rtl">

<a id="sec-4"></a>

## تحلیل نتیجه‌ها

### 1. آیا نوع تقسیم نتیجه را عوض می‌کند؟ اینجا نه

همان مدل و همان داده را با سه روش تقسیم کردیم. داده یک نمونه‌ی 300,000 ردیفی از سال 2020 به بعد است، بدون نظرهای امتیاز 6. سه روش این‌ها بودند:

- ردیف تصادفی.
- تقسیم بر پایه‌ی مشتری: هر مشتری فقط در یک سمت است.
- تقسیم زمانی: test از 2024 به بعد.

[F1](../12-glossary.md#term-f1) به‌ترتیب 0.858 و 0.853 و 0.858 شد. فرق‌ها در حد 0.005 است، یعنی در این داده تقسیم زمانی نتیجه را بدتر نکرد.

چرا «بر پایه‌ی مشتری»؟ چون یک مشتری ممکن است عادت نوشتاری خودش را داشته باشد و متن‌های مشابه را بارها بفرستد. اگر او هم در train باشد هم در test، آزمون خوش‌بینانه می‌شود.

این یک یافته‌ی واقعی و مهم است، حتی اگر هیجان‌انگیز نباشد. ممکن بود زمان مدل را خراب کند؛ اندازه گرفتیم و خراب نکرد. «تقسیم زمانی را انجام بده» یک عادت است، نه یک پیش‌بینی مطمئن درباره‌ی نتیجه. سهم کلاس منفی هم در تقسیم زمانی کمی کمتر است (0.202 در برابر حدود 0.207). این تفاوت کوچک را در بخش 3 و در [چالش 5](05-errors-and-drift.md) دوباره می‌بینیم.

</div>

![تقسیم زمانی داده‌های پروژه‌ی اسنپ‌فود به train، val و test](../figures/p03_temporal_split.svg)

<div dir="rtl">

### 2. baseline‌ها

> **یادآوری: threshold در این فصل**
>
> **چیست؟** مدل برای هر نظر یک احتمال بین 0 و 1 می‌دهد. threshold (آستانه) عددی است که تصمیم می‌گیرد: اگر احتمال از آن بیشتر شد، نظر را «منفی» اعلام می‌کنیم و برای پشتیبانی می‌فرستیم. نظری با احتمال 0.35 با آستانه‌ی 0.5 «مثبت» می‌ماند و با آستانه‌ی 0.3 «منفی» می‌شود.
>
> **چرا اینجا؟** عدد 0.5 فقط یک عادت است و هیچ دلیلی ندارد برای کار ما بهترین باشد. هزینه‌ی از دست‌دادن یک شکایت و هزینه‌ی یک هشدار اشتباه یکی نیست. بدون انتخاب آگاهانه‌ی threshold، مدل خوب هم در نقطه‌ی بدی کار می‌کند. پایین‌تر آوردن آستانه recall را بالا می‌برد و هشدار اشتباه را زیاد می‌کند. بالاتر بردنش برعکس.
>
> **چطور؟** تابع `best_threshold` روی validation آستانه‌ای را پیدا می‌کند که بیشترین F1 را بدهد. برای Naive Bayes شد 0.39 و برای `LogisticRegression` شد 0.43. در بخش 3 قاعده‌ای متفاوت هم گذاشتیم: کوچک‌ترین آستانه‌ای که precision را دست‌کم 0.85 نگه دارد، که 0.46 شد. چرا کوچک‌ترین؟ چون از میان آستانه‌هایی که precision را بالای 0.85 نگه می‌دارند، کمترینشان نظر بیشتری می‌فرستد و recall بالاتر می‌رود. همه‌ی این آستانه‌ها روی validation انتخاب شدند و فقط یک بار روی test امتحان شدند.
>
> برای جزئیات بیشتر: [فصل 1، threshold و ROC-AUC](../01-stats-ml-fundamentals.md#roc-pr)
>
> **خودآزمایی:** اگر آستانه را از 0.43 به 0.30 ببریم، به‌طور معمول recall و precision چه می‌شوند؟
>
> <details>
> <summary dir="rtl">جواب</summary>
>
> <div dir="rtl">
>
> recall معمولاً بالا می‌رود، چون نظرهای بیشتری «منفی» اعلام می‌شوند. precision معمولاً پایین می‌آید، چون هشدارهای اشتباه بیشتر می‌شوند.
>
> </div>
>
> </details>

جدول زیر روی ردیف‌های test با [برچسب](../12-glossary.md#term-label) روشن است. threshold مدل‌های احتمالی روی validation انتخاب شده است، نه روی test. همان `best_threshold` بالا را به‌کار بردیم، یعنی آستانه‌ای که روی validation بیشترین F1 را می‌دهد. برای Naive Bayes شد 0.39 و برای `LogisticRegression` شد 0.43. پس «0.5 همیشه درست است» فقط یک عادت است.

| روش | [precision](../12-glossary.md#term-precision) | recall | F1 |
|---|---|---|---|
| همیشه «مثبت» | 0.000 | 0.000 | 0.000 |
| قاعده‌ی 16 کلیدواژه | 0.607 | 0.547 | 0.575 |
| Naive Bayes (شمارش کلمه) | 0.766 | 0.897 | 0.826 |
| [LogisticRegression](../12-glossary.md#term-logistic-regression) روی n-gram‌های hashed | 0.847 | 0.876 | 0.861 |

</div>

![مقایسه‌ی Precision، Recall و F1 چهار خط پایه‌ی پروژه روی test با برچسب روشن](../figures/p03_baselines.png)

<div dir="rtl">

> **یادآوری: baseline و Naive Bayes در این فصل**
>
> **چیست؟** baseline ساده‌ترین روشی است که بدون یادگیری ماشین یا با کمترین تلاش می‌شود نوشت. مدل ما فقط وقتی ارزش دارد که از baseline بهتر باشد. Naive Bayes برای هر کلمه می‌شمارد در نظرهای منفی چند بار آمده و در نظرهای مثبت چند بار، و این شواهد را کنار هم می‌گذارد. اسم «ساده‌لوح» از این است که فرض می‌کند کلمه‌ها از هم مستقل‌اند.
>
> **چرا اینجا؟** اگر بگوییم «F1 مدل ما 0.861 است»، این عدد تنها معنایی ندارد. شاید یک روش ساده هم 0.83 بگیرد و مدل پیچیده ارزشش را نداشته باشد. اشتباه رایج: مقایسه‌ی مدل با «هیچ» به‌جای مقایسه با baseline.
>
> **چطور؟** چهار ردیف جدول یک نردبان‌اند: «همیشه مثبت» 0.000، قاعده‌ی 16 کلیدواژه 0.575، Naive Bayes 0.826 و LogisticRegression 0.861. محاسبه‌ی فاصله: `0.861 - 0.826` برابر 0.035 است. یعنی فقط حدود 0.035 بالاتر از یک Naive Bayes ساده هستیم. قاعده‌ی کلیدواژه recall برابر 0.547 دارد، پس حدود نیمی از شکایت‌ها هیچ‌کدام از 16 کلمه را ندارند.
>
> برای جزئیات بیشتر: [فصل 1، baseline](../01-stats-ml-fundamentals.md#baseline) و [Naive Bayes](../01-stats-ml-fundamentals.md#bayes)
>
> **خودآزمایی:** چرا مقایسه‌ی «مدل ما در برابر همیشه مثبت» برای تصمیم‌گیری کافی نیست؟
>
> <details>
> <summary dir="rtl">جواب</summary>
>
> <div dir="rtl">
>
> چون «همیشه مثبت» baseline ضعیفی است و هر مدلی از آن بهتر می‌شود. باید با سخت‌ترین روش ساده مقایسه کنیم، اینجا Naive Bayes با F1 برابر 0.826.
>
> </div>
>
> </details>

چند نکته از جدول:

- قاعده‌ی کلیدواژه با 16 کلمه‌ی دست‌ساز فقط به F1 برابر 0.575 می‌رسد. [recall](../12-glossary.md#term-recall) برابر 0.547 یعنی حدود نیمی از شکایت‌ها هیچ‌کدام از این 16 کلمه را ندارند.
- Naive Bayes که جز آستانه‌اش (روی validation) هیچ تنظیم خاصی ندارد، به 0.826 می‌رسد.
- بنابراین baseline آماری واقعاً سخت است و `LogisticRegression` فقط حدود 0.035 بالاتر از آن است.

یک پرسش طبیعی: در چالش 2 مدل فقط‌متن F1 برابر 0.717 داشت، حالا 0.861؟ مدل عوض نشده، **سؤال** عوض شده. فاصله‌ی 0.717 تا 0.861 از سه جا می‌آید:

- **نظرهای امتیاز 6.** در چالش 2 این نظرها (برچسب «مثبت» ولی با متنی که اغلب شکایت است) هم در آموزش بودند و هم در ارزیابی. هر بار که مدل درست می‌فهمید «این شکایت است»، عدد جریمه‌اش می‌کرد. همان آزمایش چالش 2 نشان داد فقط با ارزیابی روی ردیف‌های با برچسب روشن، F1 به 0.777 می‌رسد. با کنارگذاشتن امتیاز 6 از آموزش هم به 0.840 می‌رسد.
- **آستانه.** استفاده از 0.43 به‌جای 0.5 بخشی از بقیه‌ی راه است.
- **دوره‌ی داده.** آموزش روی 2020 تا 2022 و آزمون روی 2024 به بعد بخش دیگری است.

سهم آستانه و دوره‌ی داده را جدا اندازه نگرفته‌ایم.

نتیجه: دو عدد F1 فقط وقتی قابل‌مقایسه‌اند که **مجموعه‌ی ارزیابی و تعریف برچسب** یکی باشد.

آیا فاصله‌ی مدل با baseline ارزش دارد؟ بله، چون هر یک صدم F1 یعنی شکایت‌های بیشتری که به دست پشتیبانی می‌رسد. ولی خوب است بدانیم قبل از رفتن سراغ مدل‌های سنگین‌تر، فاصله‌ی مدل ما با یک روش ساده فقط چند صدم F1 است.

نکته‌ی آخر: 6,926 نظر امتیاز 6 در test هستند که از ارزیابی اصلی بیرون گذاشته شده‌اند، و مدل 55.5٪ از آن‌ها را «منفی» می‌داند. برچسب رسمی‌شان صفر است. بسیاری از این‌ها احتمالاً «شکایت پنهان»اند (نه حتماً همه‌شان) و در [چالش 5](05-errors-and-drift.md) بیشتر سراغشان می‌رویم.

### 3. وعده‌ای که روی یک دوره داده شد و در دوره‌ی بعد نگه داشته شد

فرض کن به پشتیبانی قول می‌دهیم: «از هر 100 نظری که برایتان می‌فرستیم، دست‌کم 85 تا واقعاً منفی است.» یعنی [precision](../12-glossary.md#term-precision) حداقل 0.85.

کوچک‌ترین threshold که روی validation سال 2023 این شرط را برآورده می‌کند 0.46 است. چرا کوچک‌ترین؟ چون threshold کمتر یعنی نظرهای بیشتری فرستاده می‌شود و recall بالاتر می‌رود. از میان آستانه‌هایی که وعده را نگه می‌دارند، کم‌ترینشان بیشترین شکایت را می‌گیرد.

حالا همان threshold را روی داده‌ی بعدی اعمال می‌کنیم:

- در 2024 precision برابر 0.860 است (با recall برابر 0.860).
- در 2025 precision برابر 0.840 است (با recall برابر 0.820).

برای 2025 فقط 1,046 ردیف داریم (ژانویه) که فقط حدود 167 تای آن‌ها شکایت واقعی است؛ پس جابه‌جا شدن فقط 3 یا 4 نظر، precision را 1 تا 2 درصد بالا و پایین می‌برد و نباید 0.840 را «شکست وعده» خواند.

درس: این کنترل (تعیین threshold روی گذشته و سنجش روی آینده) یک تمرین ارزان است که هر بار باید تکرار شود. این بار وعده نگه داشته شد؛ بار دیگر ممکن است نشود، و [چالش 7](07-promotion-and-monitoring.md) نشان می‌دهد چطور هشدارش را زود بگیریم.

<a id="sec-5"></a>

## اشتباهات رایج

- **انتخاب threshold روی test.** اگر threshold را روی test تنظیم کنی، test دیگر test نیست.
- **مقایسه‌ی مدل با «هیچ»، نه با baseline.** گفتن «مدل ما F1 برابر 0.86 دارد» بدون این‌که بدانیم یک Naive Bayes ساده 0.83 می‌گیرد، خوش‌بینی بی‌پایه است.
- **تعمیم از یک نتیجه‌ی تقسیم.** این‌که در این داده تقسیم زمانی تفاوتی نساخت، دلیل نمی‌شود که در داده‌ی دیگر هم نسازد. دوباره اندازه بگیر.

<a id="sec-6"></a>

## تمرین‌ها

**تمرین 1.** برای هر یک از 16 کلیدواژه‌ی قاعده، روی validation بشمار چند نظر را می‌گیرد و precision آن چقدر است. کدام کلمه‌ها بدترین‌اند؟

<details>
<summary dir="rtl">حل</summary>

<div dir="ltr">

```python
for k in KEYWORDS:   # KEYWORDS is defined in p03; va = validation rows without 6-star rows (p09: va = va[va.rating != 6])
    hit = va.norm.str.contains(k)                       # substring
    whole = va.norm.map(lambda s: f" {k} " in f" {s} ")   # whole word
    print(k, hit.sum(), va.y[hit].mean(), whole.sum(), va.y[whole].mean())
```

</div>

(کد کامل و مرتب‌شده در `code/project/p09_exercises.py` است؛ خروجی آن:)

<div dir="ltr">

```text
افتضاح     substring:   923 comments, precision 0.974 | whole word:   892 comments, precision 0.974
مزخرف      substring:    29 comments, precision 1.000 | whole word:    28 comments, precision 1.000
بی کیفیت   substring:   835 comments, precision 0.945 | whole word:   797 comments, precision 0.949
بد بود     substring:   446 comments, precision 0.881 | whole word:   432 comments, precision 0.889
سرد        substring:  1446 comments, precision 0.574 | whole word:  1399 comments, precision 0.575
دیر        substring:   674 comments, precision 0.218 | whole word:   306 comments, precision 0.317
نرسید      substring:    39 comments, precision 0.564 | whole word:    11 comments, precision 0.455
سفت        substring:   464 comments, precision 0.716 | whole word:   448 comments, precision 0.732
بیات       substring:   294 comments, precision 0.830 | whole word:   286 comments, precision 0.832
شور        substring:   489 comments, precision 0.562 | whole word:   400 comments, precision 0.600
خام        substring:   474 comments, precision 0.629 | whole word:   283 comments, precision 0.767
کم بود     substring:   559 comments, precision 0.322 | whole word:   547 comments, precision 0.322
نبود       substring:  2675 comments, precision 0.579 | whole word:  2395 comments, precision 0.563
گرون       substring:   177 comments, precision 0.277 | whole word:   104 comments, precision 0.260
پشیمون     substring:    42 comments, precision 0.571 | whole word:    35 comments, precision 0.514
مونده      substring:   769 comments, precision 0.858 | whole word:   763 comments, precision 0.858
```

</div>

دو ستون را این‌طور بخوان:

- در ستون substring هر نظری که آن تکه را در خودش داشته باشد حساب شده. مثلاً «دیر» داخل «دیروز» یا «مدیریت» هم پیدا می‌شود.
- در ستون whole word فقط وقتی حساب می‌شود که کلمه‌ی کامل باشد.

بدترین‌ها «گرون» (0.277)، «دیر» (0.218) و «کم بود» (0.322) هستند. این‌ها کلمه‌هایی‌اند که در جمله‌های مثبت هم می‌آیند (مثلاً «گرون ولی عالی بود») و قاعده را خراب می‌کنند. «دیر» با تطبیق کلمه‌ی کامل از 0.218 به 0.317 می‌رسد، ولی هنوز ضعیف است. بهبود قاعده یعنی حذف یا دقیق‌تر کردن همین‌ها؛ ولی هر اصلاحی را روی validation امتحان کن، نه test.

</details>

**تمرین 2.** threshold بهترین F1 را روی 20 زیرنمونه‌ی 2,000 تایی از validation حساب کن. چقدر تغییر می‌کند؟

<details>
<summary dir="rtl">حل</summary>

<div dir="ltr">

```python
# yv, pv: labels and model probabilities of the clear-label validation rows (as in p03)
rng = np.random.default_rng(42)
best = []
for _ in range(20):
    idx = rng.choice(len(yv), 2000, replace=False)   # 2000 validation rows, no repeats
    best.append(best_threshold(yv[idx], pv[idx]))     # best_threshold is defined in p03
print(min(best), np.median(best), max(best))
```

</div>

(کد کامل در `p09_exercises.py`.)

<div dir="ltr">

```text
best-F1 threshold over 20 samples of 2000 comments: min 0.30, median 0.43, max 0.55
```

</div>

threshold بهینه روی نمونه‌های کوچک بین 0.30 و 0.55 پراکنده است. یعنی یک validation کوچک threshold را به‌شدت ناپایدار می‌کند.

قاعده‌ی عملی: threshold را روی هزاران نظر (نه صدها) تعیین کن. بهتر است همراهش یک بازه‌ی عدم قطعیت هم گزارش کنی، مثلاً با [bootstrap](../12-glossary.md#term-bootstrap). bootstrap یعنی نمونه‌گیری مکرر با جایگزینی از همان داده؛ در [چالش 7](07-promotion-and-monitoring.md) توضیح داده می‌شود.

</details>

**تمرین 3 (فکری).** فرض کن test منجمد تو 100 بار برای «یک ایده‌ی دیگر» استفاده شده است. چه چیزی خراب می‌شود؟

<details>
<summary dir="rtl">حل</summary>

با هر بار تصمیم‌گرفتن بر پایه‌ی عدد test، اطلاعات آن به مدل نشت می‌کند. بعد از صد بار، عدد test دیگر تخمین بی‌طرفانه‌ی آینده نیست، بلکه عددی است که صد بار برایش بهینه‌سازی کرده‌ای. راه‌حل: test را فقط برای گزارش نهایی، و برای تصمیم‌های میانی از validation (یا یک بخش دیگر از زمان) استفاده کن.

</details>

</div>

<a id="sec-7"></a>

<div dir="rtl">

## منابع

</div>

<div dir="rtl">

- scikit-learn — [`MultinomialNB`](https://scikit-learn.org/stable/modules/generated/sklearn.naive_bayes.MultinomialNB.html)، [`CountVectorizer`](https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.CountVectorizer.html)، [`LogisticRegression`](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LogisticRegression.html)
- scikit-learn — [`TimeSeriesSplit`](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.TimeSeriesSplit.html)
- NumPy — [`numpy.random.default_rng`](https://numpy.org/doc/stable/reference/random/generator.html)

</div>

<!-- nav-footer -->
---

<div dir="rtl">

قبلی: [چالش 2 — برچسب از کجا آمده؟ نشت داده، تکراری‌ها و برچسب نویزی](02-labels-and-leakage.md) · [فهرست دوره](../README.md) · بعدی: [چالش 4 — threshold را هزینه تعیین می‌کند، و احتمال‌ها باید راست بگویند](04-threshold-and-calibration.md)

<sub>[یادستان](https://yaadestan.com) — <bdi>https://yaadestan.com</bdi></sub>

</div>
<!-- /nav-footer -->

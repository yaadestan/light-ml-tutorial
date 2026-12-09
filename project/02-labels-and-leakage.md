<div dir="rtl">

# چالش 2 — برچسب از کجا آمده؟ نشت داده، تکراری‌ها و برچسب نویزی

</div>

<div dir="rtl">

> **هدف:** وقتی اولین مدل «خیلی خوب» جواب می‌دهد، به‌جای جشن‌گرفتن بفهمیم چرا. در این فصل یک [نشت داده](../12-glossary.md#term-leakage) (leakage) واقعی را پیدا می‌کنیم، اثر متن‌های تکراری را اندازه می‌گیریم، با عدم توازن کلاس‌ها ([class imbalance](../12-glossary.md#term-class-imbalance)) روبه‌رو می‌شویم و می‌بینیم بخشی از [برچسب](../12-glossary.md#term-label)‌ها نویزی‌اند.

[برگشت به نقشه‌ی پروژه](README.md) · [چالش قبل: داده‌ی کثیف](01-messy-data.md)

<a id="sec-1"></a>

## ماجرا

فایل تمیز آماده است. سریع‌ترین مدل ممکن را می‌سازیم: متن نظر و ستون‌های دیگر فایل را به یک مدل `LogisticRegression` می‌دهیم. نتیجه: **[F1](../12-glossary.md#term-f1) برابر 0.991**. تیم پشتیبانی خوشحال است ولی یک مهندس باتجربه به چنین عددی اعتماد نمی‌کند. تشخیص نظر منفی از روی متن فارسی، حتی برای آدم‌ها هم این‌قدر ساده نیست. پس به‌جای ارسال خبر خوب، مدل را بازجویی می‌کنیم.

<a id="concepts"></a>

## مفاهیم این فصل (هر کدام با یک مثال کوچک)

- **برچسب (label):** جوابی که می‌خواهیم مدل پیش‌بینی کند. اینجا `y = 1` یعنی نظر منفی (ستون `feeling` برابر `SAD`) و `y = 0` یعنی `HAPPY`.
- **[ویژگی](../12-glossary.md#term-feature) (feature):** ورودی‌هایی که مدل برای پیش‌بینی می‌بیند. اینجا ویژگی‌ها [n-gram](../12-glossary.md#term-ngram)‌های متن‌اند، یعنی تکه‌های پشت‌سرهم از متن. n تعداد نویسه‌های هر تکه است. مثال: `3-gram`‌های نویسه‌ای کلمه‌ی «کتاب» عبارت‌اند از «کتا» و «تاب». وجود یا نبود هر تکه در نظر یک ویژگی است. توضیح کامل: [مبانی، n-gram](../01-stats-ml-fundamentals.md#ngram).
- **`LogisticRegression` ([رگرسیون لجستیک](../12-glossary.md#term-logistic-regression)):** مدلی که برای هر ویژگی یک وزن دارد. وزن ویژگی‌های حاضر در نظر را جمع می‌کند و نتیجه را به یک احتمال بین 0 و 1 تبدیل می‌کند. مثال: اگر کلمه‌ی «سرد» وزن مثبت بزرگی داشته باشد، هر نظری که «سرد» دارد احتمال «منفی» بیشتری می‌گیرد. آموزش مدل یعنی پیدا کردن این وزن‌ها. در [چالش 6](06-package-and-serve.md) از نزدیک می‌بینیمش. در کد دو تنظیم آن را می‌بینی:
  - `C=4.0` میزان سخت‌گیری روی اندازه‌ی وزن‌ها ([regularization](../12-glossary.md#term-regularization)) را تعیین می‌کند. اگر مدل آزاد باشد به هر کلمه‌ی نادر وزن خیلی بزرگی بدهد، ممکن است تصادف‌های داده‌ی آموزش را حفظ کند (overfitting). عدد `C` کوچک‌تر وزن‌ها را کوچک و محتاط نگه می‌دارد، و `C` بزرگ‌تر آزادی بیشتری به مدل می‌دهد.
  - `max_iter=300` حداکثر تعداد گام‌های آموزش است.
  - ما همه‌جا `C=4` می‌گذاریم. مقدار پیش‌فرض 1 است و عدد 4 یک انتخاب ساده است، نه نتیجه‌ی تنظیم دقیق. هدف این پروژه تنظیم مدل نیست. ثابت ماندن `C` باعث می‌شود تفاوت نتیجه‌ها فقط از تصمیم‌های مربوط به داده و ارزیابی بیاید.
- **نشت داده (leakage):** وقتی ویژگی‌ای در آموزش هست که در لحظه‌ی استفاده‌ی واقعی وجود ندارد یا خودش جوابِ پنهان است. مثال روزمره: امتحانی که برگه‌ی پاسخش را کنار سؤال چاپ کرده‌اند. نمره عالی می‌شود، ولی یاد نگرفته‌ای. توضیح بیشتر: [مبانی، leakage](../01-stats-ml-fundamentals.md#leakage).
- **[accuracy](../12-glossary.md#term-accuracy):** درصد نظرهایی که درست حدس زده شده‌اند؛ در داده‌ی نامتوازن گمراه‌کننده است (پایین‌تر می‌بینیم).
- **[precision](../12-glossary.md#term-precision)، [recall](../12-glossary.md#term-recall) و F1:**
  - precision: از هر 100 نظری که مدل «منفی» اعلام کرد، چندتا واقعاً منفی بود.
  - recall: از هر 100 نظر واقعاً منفی، چندتا را مدل پیدا کرد.
  - F1: ترکیب precision و recall ([میانگین](../12-glossary.md#term-mean) هماهنگ). مثل میانگین معمولی نیست: اگر حتی یکی از دو عدد خیلی پایین باشد، F1 را به‌شدت پایین می‌کشد (مثلاً با precision=1 و recall=0، میانگین معمولی 0.5 است که گول می‌زند، ولی F1 صفر می‌شود).
  - مثال با عدد: از 1,000 نظر، 180 تا واقعاً منفی‌اند. مدل 150 نظر را «منفی» اعلام می‌کند که 120 تایشان درست است (30 هشدار اشتباه) و 60 منفی واقعی را از دست می‌دهد. آن‌وقت `precision = 120/150 = 0.80`، `recall = 120/180 = 0.667` و `F1 = 2 × 0.80 × 0.667 / (0.80 + 0.667) = 0.727`. ولی accuracy برابر `(120 + 790)/1000 = 0.91` است و خوب به نظر می‌رسد. مدلی که همیشه «مثبت» بگوید accuracy برابر 0.82 و recall برابر صفر دارد.
  - اگر کلاس منفی کمیاب باشد، F1 به‌مراتب صادق‌تر از accuracy است. توضیح: [مبانی، precision و recall](../01-stats-ml-fundamentals.md#precision-recall).
- **عدم توازن کلاس‌ها (class imbalance):** وقتی یک کلاس خیلی کمیاب‌تر است. اینجا فقط حدود 18٪ نظرها منفی‌اند. مدلی که همیشه بگوید «مثبت» (یعنی `y = 0`) 82٪ accuracy می‌گیرد و هیچ کاری نکرده است.
- **تکراری در تقسیم داده:** اگر یک متن هم در [train](../12-glossary.md#term-train-val-test) باشد هم در test، مدل فقط آن را به خاطر آورده و امتحان واقعی نشده.
- **تقسیم گروهی (group [split](../12-glossary.md#term-split)):** تقسیمی که ردیف‌های هم‌گروه را همیشه در یک سمت نگه می‌دارد. اینجا گروه همان متن است؛ با [hash](../12-glossary.md#term-hash) متن تصمیم می‌گیریم هر ردیف به train برود یا test، پس متن یکسان هیچ‌وقت در هر دو سمت نمی‌افتد.

</div>

![یک متن تکراری در split تصادفی هم در train و هم در test می‌افتد؛ split گروهی همه‌ی نسخه‌هایش را به یک سمت می‌برد](../figures/p02_leakage.svg)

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

<div dir="rtl">

<a id="plib"></a>

## فایل کمکی `plib.py`: ویژگی‌ها و معیارها

اسکریپت‌های این پروژه چند تابع مشترک دارند که در `code/project/plib.py` جمع شده‌اند. این‌ها را تا اینجا فقط اسم بردیم؛ چون از همین چالش به بعد همه‌جا استفاده می‌شوند، یک بار با هم نگاه‌شان می‌کنیم. فایل کامل پایین‌تر (در بخش تاشو) هست و لازم نیست هر خطش را بخوانی؛ این سه تابع را بشناس:

**`prepare(text)`** همان خط لوله‌ی متن چالش 1 است (ارقام و حروف یکدست، حذف علامت‌ها، کاهش حرف‌های کشیده، برش به 400 نویسه) و ستون `norm` را می‌سازد.

**`featurize(texts)`** متن نرمال‌شده را به یک ردیف عدد برای مدل تبدیل می‌کند. دو مرحله دارد.

**مرحله‌ی اول: شکستن نظر به ویژگی‌های متنی.** تابع `analyzer` هر نظر را به فهرستی از ویژگی‌ها می‌شکند. سه نوع ویژگی می‌سازد:

- تکه‌های 2 تا 4 نویسه‌ای داخل هر کلمه، با پیشوند `c:`. اول و آخر کلمه یک فاصله می‌گذاریم تا شروع و پایان کلمه هم دیده شود.
- خود کلمه‌ها، با پیشوند `w:`.
- جفت کلمه‌های پشت‌سرهم، که آن‌ها هم پیشوند `w:` دارند.

برای نظر «بد بود» این 18 ویژگی ساخته می‌شود:

<div dir="ltr">

```text
['c: ب', 'c:بد', 'c:د ', 'c: بد', 'c:بد ', 'c: بد ', 'c: ب', 'c:بو', 'c:ود', 'c:د ', 'c: بو',
 'c:بود', 'c:ود ', 'c: بود', 'c:بود ', 'w:بد', 'w:بود', 'w:بد بود']
```

</div>

فاصله‌ها داخل کوتیشن دیده می‌شوند: `'c: ب'` یعنی «فاصله و ب» و `'c:د '` یعنی «د و فاصله».

چرا هم تکه‌های حرفی و هم کلمه؟

- تکه‌های حرفی غلط املایی و نیم‌فاصله را تحمل می‌کنند. مثلاً «افتضاح» و «افتظاح» تکه‌های مشترک دارند.
- کلمه و جفت‌کلمه معنای عبارت‌هایی مثل «بد بود» را کامل‌تر می‌گیرند.

**مرحله‌ی دوم: hashing.** همین ویژگی‌ها با [hashing trick](../12-glossary.md#term-hashing-trick) (کلاس [HashingVectorizer](../12-glossary.md#term-hashingvectorizer)) هر کدام به یکی از 262144 ستون می‌روند. این عدد 2 به توان 18 است. چرا این عدد؟ همان اندازه‌ای است که در [فصل 2](../02-text-classification.md) برای مدل اصلی گذاشتیم. به‌اندازه‌ی کافی بزرگ است که collision تقریباً اثری روی کیفیت نگذارد، و به‌اندازه‌ی کافی کوچک که وزن‌ها در حدود 2 مگابایت جا شوند.

دو نکته‌ی مهم دارد:

- هر ویژگی با علامت مثبت یا منفی وارد ستون می‌شود (علامت از خود عدد hash می‌آید). اگر دو ویژگی مختلف در یک ستون بیفتند ([collision](../12-glossary.md#term-collision))، اثرشان تا حدی همدیگر را خنثی می‌کند و همیشه جمع نمی‌شود.
- در پایان همه‌ی عددهای هر نظر را به یک مقیاس واحد می‌بریم تا نظر بلندتر فقط به‌خاطر تعداد کلماتش امتیاز بزرگ‌تری نگیرد (نرمال L2: هر عدد بر جذر مجموع مربع‌ها، مثل قضیه‌ی فیثاغورس؛ مثلاً بردار `[3, 4]` طولش `√(3²+4²)=5` است و بعد از تقسیم می‌شود `[0.6, 0.8]`).

برای «بد بود» از 18 ویژگی، 16 ستون غیرصفر می‌ماند، چون `c: ب` و `c:د ` هر کدام دو بار آمده‌اند و روی هم جمع می‌شوند. خروجی یک ماتریس [sparse](../12-glossary.md#term-sparse) است، یعنی فقط خانه‌های غیرصفر ذخیره می‌شوند. `featurize` فقط کار را با چند پردازه موازی می‌کند، چون `analyzer` کد خالص Python و کند است.

**`prf(y, pred)`** سه عدد [precision](../12-glossary.md#term-precision)، [recall](../12-glossary.md#term-recall) و F1 را برای کلاس «منفی» (برچسب 1) حساب می‌کند. اول سه شمارش را می‌سازد:

- `tp`: منفی‌هایی که درست گرفتیم.
- `fp`: نظرهای راضی که اشتباهاً منفی اعلام کردیم.
- `fn`: منفی‌هایی که از دست دادیم.

بعد از آن‌ها این سه عدد را می‌سازد:

<div dir="ltr">

```text
precision = tp / (tp + fp)
recall    = tp / (tp + fn)
F1        = 2 * precision * recall / (precision + recall)
```

</div>

تابع‌های `psi` و `analyzer_v2` را در [چالش 5](05-errors-and-drift.md) می‌بینیم.

بقیه‌ی فایل جزئیات همان سه تابع است:

- `normalize` و `collapse_repeats` مرحله‌های 1 تا 5 چالش 1 را اجرا می‌کنند.
- `CHAR_MAP` جدول تبدیل حرف‌هاست: «ي» و «ك» عربی به «ی» و «ک» فارسی، و نیم‌فاصله به فاصله.
- `DIGITS` ارقام فارسی و عربی را به لاتین برمی‌گرداند.
- `JUNK` اعراب و کشیده را پیدا می‌کند.
- `NOT_WORD` هر نویسه‌ای را پیدا می‌کند که حرف فارسی، رقم، حرف کوچک لاتین یا فاصله نباشد.
- `make_hasher` همان `HashingVectorizer` را با تنظیم‌های بالا می‌سازد.
- `ANALYZERS` نسخه‌ی ویژگی‌ها (1 یا 2) را به تابعش وصل می‌کند.

<details>
<summary dir="rtl">فایل کامل plib.py</summary>

<div dir="ltr">

```python
"""Shared helpers of the review-triage project: paths, Persian normalization, hashed features, metrics.

The feature recipe (normalize -> char 2-4 grams inside words + word 1-2 grams -> murmur3 hashing
with alternate sign -> L2 norm) is deliberately the same recipe the TypeScript service re-implements.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import numpy as np
from joblib import Parallel, delayed
from scipy import sparse
from sklearn.feature_extraction.text import HashingVectorizer

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # code/ -> `import common`
import common  # noqa: E402

SEED = common.SEED
N_FEATURES = 2 ** 18
OUT = common.out_dir() / "project"
OUT.mkdir(exist_ok=True)

# ---------------------------------------------------------------------------------------------
# Persian normalization (plain Python). Arabic yeh/kaf -> Persian, ZWNJ -> space, digits -> ASCII.
# ---------------------------------------------------------------------------------------------
CHAR_MAP = {"ي": "ی", "ى": "ی", "ك": "ک", "\u200c": " ", "\u200d": " "}
DIGITS = {ord(c): str(i) for i, c in enumerate("۰۱۲۳۴۵۶۷۸۹")}
DIGITS.update({ord(c): str(i) for i, c in enumerate("٠١٢٣٤٥٦٧٨٩")})
JUNK = re.compile("[ً-ْـ]")  # harakat (diacritics) and tatweel
NOT_WORD = re.compile("[^ء-غف-يپچژکگی0-9a-z ]")


def normalize(text: str) -> str:
    text = text.translate(DIGITS).lower()
    text = "".join(CHAR_MAP.get(ch, ch) for ch in text)
    text = JUNK.sub("", text)
    text = NOT_WORD.sub(" ", text)  # punctuation, emoji, anything unknown -> space
    return re.sub(r" +", " ", text).strip()


def collapse_repeats(text: str) -> str:
    """'عالیییی' -> 'عالیی': a letter repeated 3+ times is cut to 2 (done AFTER normalize)."""
    return re.sub(r"(.)\1{2,}", r"\1\1", text)


def prepare(text: str) -> str:
    """The full text pipeline of the project (the TypeScript service repeats exactly this)."""
    return collapse_repeats(normalize(text))[:400]


# ---------------------------------------------------------------------------------------------
# Features
# ---------------------------------------------------------------------------------------------
def analyzer(norm: str) -> list[str]:
    words = norm.split(" ") if norm else []
    feats: list[str] = []
    for w in words:
        padded = f" {w} "
        for n in (2, 3, 4):
            feats += ["c:" + padded[i:i + n] for i in range(len(padded) - n + 1)]
    feats += ["w:" + w for w in words]
    feats += ["w:" + a + " " + b for a, b in zip(words, words[1:])]
    return feats


# Words that turn a sentence around: "the food was good BUT the delivery was cold".
CONTRAST = ("ولی", "اما", "فقط", "متاسفانه", "ولیکن", "لیکن")


def analyzer_v2(norm: str) -> list[str]:
    """v1 features + the words after the LAST contrast word, marked with their own prefix 'a:'."""
    feats = analyzer(norm)
    words = norm.split(" ") if norm else []
    cut = max((i for i, w in enumerate(words) if w in CONTRAST), default=-1)
    feats += ["a:" + w for w in words[cut + 1:]] if cut >= 0 else []
    return feats


ANALYZERS = {1: analyzer, 2: analyzer_v2}


def make_hasher(n_features: int = N_FEATURES, version: int = 1) -> HashingVectorizer:
    return HashingVectorizer(analyzer=ANALYZERS[version], n_features=n_features, alternate_sign=True,
                             norm="l2", lowercase=False)


def _chunk(texts, n_features, version):
    return make_hasher(n_features, version).transform(texts)


def featurize(texts, n_features: int = N_FEATURES, n_jobs: int = 8, version: int = 1) -> sparse.csr_matrix:
    """Hash many texts in parallel (the analyzer is pure Python, so processes help)."""
    texts = list(texts)
    size = max(1, len(texts) // (n_jobs * 4))
    parts = Parallel(n_jobs=n_jobs)(delayed(_chunk)(texts[i:i + size], n_features, version)
                                    for i in range(0, len(texts), size))
    return sparse.vstack(parts).tocsr()


# ---------------------------------------------------------------------------------------------
# Metrics
# ---------------------------------------------------------------------------------------------
def prf(y, pred) -> tuple[float, float, float]:
    """precision, recall, F1 of the positive class (1 = negative review, the class we route)."""
    y, pred = np.asarray(y), np.asarray(pred)
    tp = int(((y == 1) & (pred == 1)).sum())
    fp = int(((y == 0) & (pred == 1)).sum())
    fn = int(((y == 1) & (pred == 0)).sum())
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    return p, r, (2 * p * r / (p + r) if p + r else 0.0)


def psi(ref, cur, bins: int = 10, eps: float = 1e-4) -> float:
    """Population Stability Index of a numeric feature: bins come from the reference quantiles."""
    edges = np.unique(np.quantile(ref, np.linspace(0, 1, bins + 1)))
    edges[0], edges[-1] = -np.inf, np.inf
    r = np.clip(np.histogram(ref, edges)[0] / len(ref), eps, None)
    c = np.clip(np.histogram(cur, edges)[0] / len(cur), eps, None)
    return float(np.sum((c - r) * np.log(c / r)))
```

</div>

</details>

<a id="sec-3"></a>

## کد

اجرا: `uv run python code/project/p02_labels_leakage.py` (بعد از `p01`). اسکریپت 5 آزمایش دارد (A تا E) روی یک نمونه‌ی تصادفی 200,000 ردیفی. نمونه‌گیری با [seed](../12-glossary.md#term-seed) ثابت است تا هر بار همان ردیف‌ها انتخاب شوند.

</div>

```python
"""Project chapter 2: where the label comes from, a too-good score (leakage), duplicates, imbalance, label noise.

Run: uv run python code/project/p02_labels_leakage.py     (needs p01_clean.py first)
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import sparse
from sklearn.linear_model import LogisticRegression

sys.path.insert(0, str(Path(__file__).resolve().parent))
import plib  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
df = pd.read_parquet(plib.OUT / "clean.parquet")

# ---- A) the label is a function of the star rating --------------------------------------------
print("[A] rows per (rating, label); label 1 = SAD (negative)")
print(pd.crosstab(df.rating, df.y).to_string())

# A random 200k sample keeps the experiments fast. Seeded, so every run uses the same rows.
s = df.sample(200_000, random_state=plib.SEED).reset_index(drop=True)
X = plib.featurize(s.norm)
y = s.y.to_numpy()
print(f"\nsample: {len(s)} rows, negative share {y.mean():.3f}")


def fit_eval(Xtr, ytr, Xte, yte, **kw):
    m = LogisticRegression(C=kw.pop("C", 4.0), max_iter=300, **kw).fit(Xtr, ytr)
    pred = m.predict(Xte)
    return m, float((pred == yte).mean()), plib.prf(yte, pred)


def line(name, acc, prf):
    return f"  {name:34s} accuracy {acc:.3f} | precision {prf[0]:.3f} recall {prf[1]:.3f} F1 {prf[2]:.3f}"


# ---- B) a too-good score: the rating column is the label in disguise ---------------------------
rng = np.random.default_rng(plib.SEED)
test = rng.random(len(s)) < 0.2                                    # plain random 80/20 split of rows
levels = [0, 2, 4, 6, 8, 10]
R = sparse.csr_matrix((s.rating.to_numpy()[:, None] == np.array(levels)[None, :]).astype(float))
print("\n[B] random 80/20 split, 'what features are allowed?' experiment")
maj = np.zeros(test.sum(), dtype=int)
print(line("majority class (always 'positive')", float((maj == y[test]).mean()), plib.prf(y[test], maj)))
_, a, p = fit_eval(R[~test], y[~test], R[test], y[test]); print(line("rating only", a, p))
m_text, a, p = fit_eval(X[~test], y[~test], X[test], y[test]); print(line("text only", a, p))
_, a, p = fit_eval(sparse.hstack([X, R * 3]).tocsr()[~test], y[~test], sparse.hstack([X, R * 3]).tocsr()[test], y[test])
print(line("text + rating (the leak)", a, p))
print("  rating 0 is the only level that is not decisive:",
      {int(k): round(float(v), 3) for k, v in s.groupby("rating").y.mean().items()})

# ---- C) duplicates across the split --------------------------------------------------------------
seen = s.norm[~test].unique()
in_train = s.norm[test].isin(set(seen)).to_numpy()
pred = m_text.predict(X[test])
print(f"\n[C] test rows whose exact text is also in train: {in_train.mean():.1%}")
for name, mask in (("text seen in train", in_train), ("text NOT seen in train", ~in_train)):
    print(f"  {name:24s} n={int(mask.sum()):6d}  accuracy {(pred[mask] == y[test][mask]).mean():.3f}  "
          f"F1 {plib.prf(y[test][mask], pred[mask])[2]:.3f}")
bucket = (pd.util.hash_pandas_object(s.norm, index=False).to_numpy() % 5) == 0   # same text -> same side
mg, a, p = fit_eval(X[~bucket], y[~bucket], X[bucket], y[bucket])
print(line("group split (text never shared)", a, p))
print(line("random split (as above)", float((pred == y[test]).mean()), plib.prf(y[test], pred)))

# ---- D) class imbalance -------------------------------------------------------------------------------
print("\n[D] imbalance: negative share", f"{y.mean():.3f}", "-> accuracy of 'always positive' =", f"{1 - y.mean():.3f}")
_, a, p = fit_eval(X[~bucket], y[~bucket], X[bucket], y[bucket], class_weight="balanced")
print(line("class_weight='balanced'", a, p))

# ---- E) label noise: stars 6 are labelled HAPPY, but what does the text say? --------------
proba = mg.predict_proba(X[bucket])[:, 1]
sb = s[bucket].assign(p=proba)
print("\n[E] mean model probability of 'negative' by star rating (group-split test rows):")
print(sb.groupby("rating").p.agg(["mean", "count"]).round(3).to_string())
hid = sb[(sb.y == 0) & (sb.p > 0.9)]
print(f"[E] labelled HAPPY but the text model is >90% sure it is negative: {len(hid)} rows "
      f"({len(hid) / (sb.y == 0).sum():.2%} of HAPPY rows); by rating:", hid.rating.value_counts().sort_index().to_dict())
for t in hid[hid.rating == 6].norm.head(4):
    print("   ", t[:110])
conf = df.groupby("norm").y.nunique()
print(f"[E] texts that carry BOTH labels: {int((conf > 1).sum())} of {len(conf)} unique texts")

amb = (s.rating == 6).to_numpy()
tr_ok = ~bucket & ~amb
m2, _, _ = fit_eval(X[tr_ok], y[tr_ok], X[bucket], y[bucket])
print("\n[E] train without the ambiguous 6-star rows (evaluate on rows with clear labels / on the 6-star rows)")
for name, model in (("trained on everything", mg), (f"trained without 6 stars", m2)):
    clear = bucket & ~amb
    pc = model.predict(X[clear])
    pa = model.predict(X[bucket & amb])
    print(f"  {name:26s} clear rows F1 {plib.prf(y[clear], pc)[2]:.3f} | 6-star rows predicted negative: {pa.mean():.3f}")
```

<div dir="rtl">

چند نکته برای خواندن کد:

- `test = rng.random(len(s)) < 0.2` به هر ردیف یک عدد تصادفی بین 0 و 1 می‌دهد و ردیف‌هایی را که عددشان کمتر از 0.2 است «test» می‌کند (حدود 20٪). `X[~test]` یعنی ردیف‌های غیر test.
- `R` ستاره را به شش ستون صفر و یک تبدیل می‌کند، یکی برای هر مقدار 0، 2، 4، 6، 8، 10. به این کار [one-hot](../12-glossary.md#term-one-hot) می‌گویند. با آن مدل می‌تواند برای هر مقدار ستاره یک وزن جدا یاد بگیرد.
- ضرب در 3 فقط ستاره را کمی پررنگ‌تر از ویژگی‌های متن می‌کند.
- `sparse.hstack([X, R * 3])` ستون‌های متن و ستاره را کنار هم می‌چسباند تا مدل هر دو را ببیند.
- `fit_eval(..., **kw)` تنظیم‌های اضافه (مثل `class_weight`) را مستقیم به مدل می‌دهد.
- `bucket` همان ایده‌ی تقسیم گروهی است. عدد hash متن را بر 5 تقسیم می‌کنیم و اگر باقی‌مانده 0 بود، ردیف به test می‌رود. چون hash یک متن همیشه یکی است، متن یکسان همیشه در یک سمت می‌ماند.

خروجی:

</div>

```text
[A] rows per (rating, label); label 1 = SAD (negative)
y            0       1
rating                
0.0       8100    3199
2.0          0  143343
4.0          0   67690
6.0     129909       0
8.0     148385       0
10.0    661524       0

sample: 200000 rows, negative share 0.184

[B] random 80/20 split, 'what features are allowed?' experiment
  majority class (always 'positive') accuracy 0.816 | precision 0.000 recall 0.000 F1 0.000
  rating only                        accuracy 0.997 | precision 1.000 recall 0.983 F1 0.991
  text only                          accuracy 0.902 | precision 0.760 recall 0.678 F1 0.717
  text + rating (the leak)           accuracy 0.997 | precision 1.000 recall 0.983 F1 0.991
  rating 0 is the only level that is not decisive: {0: 0.276, 2: 1.0, 4: 1.0, 6: 0.0, 8: 0.0, 10: 0.0}

[C] test rows whose exact text is also in train: 28.0%
  text seen in train       n= 11199  accuracy 0.973  F1 0.694
  text NOT seen in train   n= 28806  accuracy 0.874  F1 0.718
  group split (text never shared)    accuracy 0.896 | precision 0.741 recall 0.681 F1 0.710
  random split (as above)            accuracy 0.902 | precision 0.760 recall 0.678 F1 0.717

[D] imbalance: negative share 0.184 -> accuracy of 'always positive' = 0.816
  class_weight='balanced'            accuracy 0.860 | precision 0.579 recall 0.922 F1 0.711

[E] mean model probability of 'negative' by star rating (group-split test rows):
         mean  count
rating              
0.0     0.184    376
2.0     0.690   4961
4.0     0.519   2327
6.0     0.334   4652
8.0     0.133   5718
10.0    0.023  21440
[E] labelled HAPPY but the text model is >90% sure it is negative: 90 rows (0.28% of HAPPY rows); by rating: {6.0: 65, 8.0: 17, 10.0: 8}
    اسفنج کیک سفت و و مونده بود کیک بسیار بیات و خامه ی شل و بد مزه
    بعد از حدود دو ساعت با اعلام سه بار تاخیر یه غذای خورشتی حاضر و بدون نیاز به معطلی رو کاملن سرد رو تحویل دادن 
    نان سنگگ بسیار بد بود مونده بود سفت
    خرمالو شیرین نبود وخرمالوی کن نبود که به این قیمت گرون بنام کن میدن شلیلها سفت وقابل خوردن نبود انجیرسایزکوچک 
[E] texts that carry BOTH labels: 3308 of 818638 unique texts

[E] train without the ambiguous 6-star rows (evaluate on rows with clear labels / on the 6-star rows)
  trained on everything      clear rows F1 0.777 | 6-star rows predicted negative: 0.263
  trained without 6 stars    clear rows F1 0.840 | 6-star rows predicted negative: 0.509
```

<div dir="rtl">

<a id="sec-4"></a>

## تحلیل نتیجه‌ها

### A و B — برچسب در واقع یک تابع از ستاره‌هاست

> **یادآوری: نشت داده در این فصل**
>
> **چیست؟** نشت داده یعنی مدل در آموزش چیزی را می‌بیند که در کار واقعی نخواهد داشت، یا چیزی که خودش پاسخ پنهان است. مثل امتحانی که برگه‌ی پاسخ کنار سؤال چاپ شده: نمره عالی می‌شود ولی چیزی یاد نگرفته‌ای.
>
> **یک مثال کوچک.** فرض کن فقط ستاره را به مدل بدهیم. نظری با ستاره‌ی 2 را «منفی» و نظری با ستاره‌ی 10 را «مثبت» می‌گوید و تقریباً هیچ‌وقت اشتباه نمی‌کند، بدون اینکه کلمه‌ای بخواند.
>
> **چرا اینجا؟** عدد F1 برابر 0.991 برای فهمیدن شکایت از روی متن فارسی باورنکردنی بود. اگر نشت را نشناسیم، همین عدد را به تیم پشتیبانی گزارش می‌دهیم و بعد از راه‌اندازی مدل خیلی بدتر عمل می‌کند.
>
> **چطور؟** ستاره (`rating`) برچسب را تقریباً کامل می‌سازد: امتیاز 2 و 4 همیشه منفی‌اند و امتیاز 6 و 8 و 10 همیشه مثبت. مدلی که فقط ستاره را می‌بیند F1 برابر 0.991 می‌گیرد و مدل فقط‌متن 0.717. روش تشخیص: هر ویژگی را تنها به مدل بده و نمره‌اش را ببین. اگر یکی به‌تنهایی تقریباً کل نمره را ساخت، مشکوک شو. اشتباه رایج این است که نشت را فقط «تکرار داده» بدانیم. ستونی که برچسب از روی آن ساخته شده (اینجا ستاره) هم نشت است، چون جواب را لو می‌دهد.
>
> برای جزئیات بیشتر: [فصل 1، data leakage](../01-stats-ml-fundamentals.md#leakage)
>
> **خودآزمایی:** چرا ستاره در سرویس واقعی نمی‌تواند ورودی مدل باشد، حتی اگر در فایل آموزش باشد؟
>
> <details>
> <summary dir="rtl">جواب</summary>
>
> <div dir="rtl">
>
> چون سرویس باید متن‌هایی را هم بگیرد که ستاره ندارند، مثل چت پشتیبانی. ویژگی‌ای که در لحظه‌ی استفاده نیست، نباید در آموزش باشد.
>
> </div>
>
> </details>

جدول A همه‌چیز را رو می‌کند. امتیاز 2 و 4 همیشه `y = 1` است، و امتیاز 6 و 8 و 10 همیشه `y = 0`. استثنا فقط امتیاز 0 (یعنی «امتیاز ثبت نشده») است که 8,100 نظر مثبت و 3,199 نظر منفی دارد. یعنی ستون `feeling` عملاً از روی ستاره ساخته شده است.

</div>

![سهم برچسب بر حسب ستاره: فقط امتیاز 0 مخلوط است و بقیه‌ی سطح‌ها 100 درصد یک برچسب‌اند](../figures/p02_label_from_stars.png)

<div dir="rtl">

آزمایش B همین را در عدد نشان می‌دهد:

| ویژگی‌ها | accuracy | precision | recall | F1 |
|---|---|---|---|---|
| همیشه «مثبت» | 0.816 | 0.000 | 0.000 | 0.000 |
| فقط ستاره (`rating`) | 0.997 | 1.000 | 0.983 | 0.991 |
| فقط متن | 0.902 | 0.760 | 0.678 | 0.717 |
| متن + ستاره | 0.997 | 1.000 | 0.983 | 0.991 |

مدلی که فقط ستاره را می‌بیند همان 0.991 را می‌گیرد و افزودن متن چیزی به آن اضافه نمی‌کند. پس آن F1 درخشان هیچ ربطی به فهمیدن فارسی نداشت. **تشخیص:** این روش کلی است: هر ویژگی را تنها به مدل بده. اگر یک ویژگی به‌تنهایی تقریباً کل امتیاز را می‌سازد، یا نشت است یا برچسب را از همان ساخته‌اند.

**چرا استفاده از ستاره اشتباه است؟** دو دلیل دارد. اول، این سرویس قرار است متن نظرهایی را هم بگیرد که ستاره ندارند (چت پشتیبانی، شبکه‌های اجتماعی). دوم، اگر ستاره هست، قانونی به سادگی «ستاره کمتر از 5 یعنی منفی» بدون هیچ مدلی کار را تمام می‌کند. چیزی که ارزش دارد فهمیدن شکایت **از روی متن** است. **اصلاح:** فهرست ویژگی‌های مجاز را صریحاً می‌نویسیم و فقط متن را به مدل می‌دهیم. ستون‌های `rating`، `rate` و `status` از این پس فقط برای ارزیابی و تحلیل خطا استفاده می‌شوند، نه ورودی مدل. (در تمرین 1 می‌بینی که ستون `rate` دقیقاً مساوی `rating` است و `status` همیشه یک مقدار دارد.)

### C — متن‌های تکراری

> **یادآوری: تقسیم train و test و نشت از تکراری‌ها در این فصل**
>
> **چیست؟** داده را دو قسمت می‌کنیم: train برای آموزش و test برای امتحان. امتحان فقط وقتی درست است که سؤال‌هایش را مدل قبلاً ندیده باشد. در تقسیم تصادفی هر ردیف شانسی به یکی از دو قسمت می‌رود. اگر یک متن در داده چند بار باشد، نسخه‌های آن ممکن است در هر دو قسمت بیفتند.
>
> **یک مثال کوچک.** متن «عالی» ده‌ها هزار بار در فایل هست. اگر هزار نسخه‌اش در test بیفتد و هزاران نسخه در train، آن هزار پرسش امتحان بدون زحمت درست جواب داده می‌شوند.
>
> **چرا اینجا؟** 25.8٪ ردیف‌های فایل خام تکراری بودند. اگر تقسیم تصادفی باشد، مدل بخشی از امتحان را «حفظ‌شده» می‌بیند و نمره خوش‌بین می‌شود. بدون این بررسی، نمی‌دانیم عدد test واقعاً توانایی مدل است یا حافظه‌اش.
>
> **چطور؟** در کد، `bucket` باقی‌مانده‌ی عدد hash متن را بر 5 حساب می‌کند و ردیف‌های با باقی‌مانده‌ی 0 را test می‌کند (حدود یک‌پنجم داده). چون hash یک متن همیشه یکی است، همه‌ی نسخه‌های آن متن یک سمت می‌مانند (تقسیم گروهی). در تقسیم تصادفی 28.0٪ از ردیف‌های test متنی داشتند که در train هم بود. accuracy روی آن‌ها 0.973 و روی متن‌های دیده‌نشده 0.874 بود. مثال عددی: از هر 100 ردیف test، حدود 28 ردیف را مدل قبلاً دیده است. تکراری‌ها احتمالاً نظرهای کوتاه و آسان‌اند (فرضیه، جدا اندازه نگرفتیم)، پس همه‌ی این فاصله حافظه نیست؛ F1 دو گروه تقریباً برابر بود (0.694 و 0.718). با تقسیم گروهی F1 از 0.717 به 0.710 رسید. یعنی اثر تکراری‌ها روی F1 اینجا کوچک بود، ولی اندازه‌گیری‌اش لازم بود.
>
> برای جزئیات بیشتر: [فصل 1، train / validation / test](../01-stats-ml-fundamentals.md#train-val-test) و [overfitting](../01-stats-ml-fundamentals.md#overfitting)
>
> **خودآزمایی:** اگر متنی 3 بار در داده باشد و تقسیم تصادفی دو نسخه را در train و یکی را در test بگذارد، مدل در test چه می‌بیند؟
>
> <details>
> <summary dir="rtl">جواب</summary>
>
> <div dir="rtl">
>
> همان متنی را که در train دیده است. پاسخ درست را می‌تواند از حافظه بدهد و این نشان‌دهنده‌ی توانایی روی متن تازه نیست. تقسیم گروهی هر سه نسخه را به یک سمت می‌برد.
>
> </div>
>
> </details>

در یک تقسیم تصادفی ردیف‌ها، 28.0٪ از ردیف‌های test متنی دارند که عیناً در train هم هست. دقت روی آن‌ها بالاتر است: accuracy برابر 0.973 در برابر 0.874 برای متن‌های دیده‌نشده.

ولی این اختلاف را نباید همه‌اش «حافظه‌ی مدل» دانست. متن‌های تکراری بیشتر عبارت‌های کوتاه و ساده‌ی مثبت‌اند (مثل «عالی») و ذاتاً آسان‌ترند. نشانه‌اش این است که F1 این دو گروه تقریباً برابر است (0.694 و 0.718)، چون کلاس منفی در تکراری‌ها کمیاب است.

حالا تقسیم گروهی را ببین، که در آن هیچ متنی در هر دو سمت نیست. F1 از 0.717 به 0.710 می‌رسد. این دو تقسیم ردیف‌های test متفاوتی دارند، پس بخشی از این اختلاف کوچک می‌تواند نویز باشد. ولی جهتش همان است که انتظار داریم، و تقسیم گروهی صادق‌تر است.

در این داده اثر تکراری‌ها روی F1 کوچک بود (حدود 0.007). در داده‌ی دیگر ممکن است بزرگ باشد، پس همیشه اندازه بگیر.

### D — عدم توازن

> **یادآوری: precision، recall و F1 در این فصل**
>
> **چیست؟** precision یعنی از نظرهایی که مدل «منفی» اعلام کرد، چند درصد واقعاً منفی بودند. recall یعنی از شکایت‌های واقعی، چند درصد را مدل پیدا کرد. F1 ترکیب این دو است و اگر یکی از آن‌ها خیلی پایین باشد، F1 هم پایین می‌شود. accuracy این تفاوت را نشان نمی‌دهد.
>
> **چرا اینجا؟** فقط 18.4٪ نظرها منفی‌اند. مدلی که همیشه «مثبت» بگوید accuracy برابر 0.816 دارد ولی recall صفر. برای تیم پشتیبانی دو سؤال مهم است: چند شکایت را گم نکردیم (recall) و چند هشدار الکی نفرستادیم (precision). یک عدد accuracy به هیچ‌کدام جواب نمی‌دهد.
>
> **چطور؟** با `class_weight="balanced"` به خطا روی کلاس کمیاب (شکایت‌ها) وزن بیشتری می‌دهیم، یعنی مدل را مجبور می‌کنیم از دست‌دادن یک شکایت را جدی‌تر بگیرد. recall از 0.681 به 0.922 می‌رود و precision از 0.741 به 0.579 می‌آید. معنایش: اگر مدل 100 نظر را به پشتیبانی بفرستد، حدود 58 تا واقعاً شکایت‌اند. و از هر 100 شکایت واقعی حدود 92 تا گرفته می‌شود. محاسبه‌ی F1 با عددهای جدید: `2 × 0.579 × 0.922 / (0.579 + 0.922)` تقریباً 0.711 می‌شود، یعنی تقریباً همان 0.710 قبلی. مدل باهوش‌تر نشده، فقط معامله جابه‌جا شده.
>
> برای جزئیات بیشتر: [فصل 1، precision، recall و F1](../01-stats-ml-fundamentals.md#precision-recall) و [confusion matrix](../01-stats-ml-fundamentals.md#confusion-matrix)
>
> **خودآزمایی:** مدلی 10 نظر را «منفی» اعلام کرده و 8 تایش درست بوده و از 20 شکایت واقعی 8 تا را گرفته. precision و recall چقدر است؟
>
> <details>
> <summary dir="rtl">جواب</summary>
>
> <div dir="rtl">
>
> precision برابر 8 تقسیم بر 10 یعنی 0.80، و recall برابر 8 تقسیم بر 20 یعنی 0.40.
>
> </div>
>
> </details>

فقط 18.4٪ نظرها منفی‌اند. آموزش با `class_weight="balanced"` یعنی خطا روی کلاس کمیاب وزن بیشتری دارد. نتیجه:

- recall از 0.681 به 0.922 می‌رسد.
- precision از 0.741 به 0.579 پایین می‌آید.
- F1 تقریباً ثابت می‌ماند (0.710 و 0.711).

یعنی `class_weight="balanced"` مدل را باهوش‌تر نکرد؛ فقط معامله‌ی بین precision و recall را جابه‌جا کرد: شکایت‌های بیشتری می‌گیرد (recall بالاتر) ولی هشدار اشتباه بیشتری هم می‌فرستد (precision پایین‌تر). اینکه کدام نقطه خوب است، سؤال تجاری است و در [چالش 4](04-threshold-and-calibration.md) با هزینه جواب داده می‌شود.

<a id="ambiguous-labels"></a>

### E — برچسب‌های مبهم

به برچسب‌هایی که کاملاً درست یا قطعی نیستند، [برچسب نویزی](../12-glossary.md#term-label-noise) (label noise) می‌گویند؛ مثلاً نظری که امتیاز 6 دارد و برچسبش «راضی» است، ولی متنش گله دارد. چنین برچسب‌هایی سقف کیفیت هر مدل را پایین می‌آورند.

میانگین احتمال «منفی» که مدل متنی به نظرهای هر امتیاز می‌دهد، رتبه‌بندی منظمی دارد:

- امتیاز 2: حدود 0.690
- امتیاز 4: حدود 0.519
- امتیاز 6: حدود 0.334
- امتیاز 8: حدود 0.133
- امتیاز 10: فقط 0.023

نظرهای امتیاز 6 در وسط‌اند: برچسبشان «مثبت» است، ولی متنشان اغلب شکایت دارد. 90 نظر با برچسب `HAPPY` هست که مدل بیش از 90٪ مطمئن است منفی‌اند، و 65 تای آن‌ها امتیاز 6 دارند. نمونه‌ی متن‌هایشان («کیک سفت و مونده»، «غذا کاملاً سرد») واقعاً شکایت‌اند. همچنین 3,308 متن یکتا وجود دارد که با هر دو برچسب دیده شده است.

**اصلاح:** نظرهای امتیاز 6 را از آموزش کنار می‌گذاریم. نتیجه‌ی آزمایش:

- آموزش روی همه‌ی ردیف‌ها و ارزیابی روی همه: **0.710**
- همان مدل قبلی، اما ارزیابی فقط روی ردیف‌های با برچسب روشن (بدون امتیاز 6): **0.777** (این پرش فقط به‌خاطر حذف سؤال‌های مبهم از امتحان است)
- آموزش **بدون** امتیاز 6 و ارزیابی روی ردیف‌های روشن: **0.840** (پس اثر واقعیِ تمیز کردن داده‌ی آموزش همان پرش `0.777 -> 0.840` است)
- مدل جدید 50.9٪ از نظرهای امتیاز 6 را «منفی» اعلام می‌کند (قبلاً 26.3٪). یعنی خیلی بیشتر از آن‌ها را شکایت می‌داند.

این لزوماً «بهتر» نیست. فقط وقتی بهتر است که این نظرها واقعاً شکایت باشند. در چالش 5 چند نمونه را با چشم می‌خوانیم. از این پس در ارزیابی هم همین قاعده را داریم: **عدد اصلی روی ردیف‌های با برچسب روشن گزارش می‌شود و نظرهای امتیاز 6 جداگانه بررسی می‌شوند.**

<a id="label-quality"></a>

### برچسب‌ها چقدر خوب‌اند و ساختنشان چقدر خرج دارد؟

برچسب «حقیقت» نیست؛ کار یک آدم یا یک قاعده است و خطا دارد. مدل بیشتر از کیفیت برچسب‌هایش خوب نمی‌شود، و عدد ارزیابی هم همین‌طور: اگر برچسب test غلط باشد، حتی مدل درست «اشتباه» حساب می‌شود.

**برچسب‌های این پروژه از کجا می‌آیند؟** هیچ آدمی نخوانده است «این متن شکایت است». ستون `feeling` را پلتفرم گذاشته و جدول A نشان داد عملاً تابعی از ستاره است. ستاره نظر مشتری درباره‌ی کل سفارش است (غذا، پیک، قیمت)، نه فقط متن. پس گاهی با متن نمی‌خواند. نشانه‌های همین فصل: نظرهای امتیاز 6، 90 نظر `HAPPY` که مدل بیش از 90٪ مطمئن است منفی‌اند، و 3,308 متن یکتا (0.40٪ از 818,638 متن یکتا) که یک بار با برچسب `HAPPY` و بار دیگر با `SAD` آمده‌اند.

**اندازه‌گیری توافق.** برای سنجیدن کیفیت برچسب، دو نفر همان 100 نظر را جدا از هم برچسب می‌زنند. دو عدد حساب می‌کنیم:

- **[توافق](../12-glossary.md#term-annotator-agreement) (agreement):** سهم نظرهایی که هر دو یک جواب داده‌اند.
- **[ضریب کاپای کوهن](../12-glossary.md#term-cohens-kappa) ([Cohen's kappa](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.cohen_kappa_score.html)):** توافق را بعد از کم‌کردن توافق تصادفی می‌سنجد. فرمول: `kappa = (po - pe) / (1 - pe)`. در آن `po` همان توافق است و `pe` توافقی است که اگر هرکس فقط با همان نرخ خودش «شکایت» می‌گفت، اتفاقی هم پیش می‌آمد. چون شکایت‌ها کمیاب‌اند، دو نفر که هر دو بیشتر نظرها را «بی‌خطر» بدانند، حتی بدون خواندن هم زیاد با هم موافق‌اند. کاپا همین را کم می‌کند.

مثال کوچک (**ساختگی**؛ دو برچسب‌زن خیالی، عددها با `p10_label_quality.py` بازبینی شده‌اند). فرض کن در 100 نظر، هر دو نفر 20 نظر را «شکایت» دانسته‌اند، فقط نفر اول 5 نظر دیگر را، فقط نفر دوم 5 نظر دیگر را، و هر دو 70 نظر را «بی‌خطر»:

- `po = (20 + 70) / 100 = 0.90`.
- هر نفر 25 نظر از 100 را شکایت دانسته، پس `pe = 0.25 × 0.25 + 0.75 × 0.75 = 0.625`.
- `kappa = (0.90 - 0.625) / (1 - 0.625) = 0.733`.

حالا دو نفر دیگر که فقط 5 شکایت می‌بینند و روی 2 تایش توافق دارند: توافق `0.94` بالاتر است، ولی `pe = 0.905` و کاپا فقط `0.368` می‌شود. توافق بالا با کاپای پایین یعنی بیشتر توافق از کمیابی شکایت‌ها آمده، نه از فهم مشترک. قاعده‌ی سرانگشتی رایج: کاپای زیر 0.4 ضعیف، 0.4 تا 0.6 متوسط، 0.6 تا 0.8 خوب و بالای 0.8 عالی است. این فقط قاعده‌ی تجربی است. با 100 نظر و 20 شکایت هم خود کاپا نوسان دارد: با [bootstrap](../12-glossary.md#term-bootstrap) (در [چالش 7](07-promotion-and-monitoring.md) توضیح داده می‌شود) بازه‌ی 95٪ برای مثال اول `[0.56, 0.87]` شد. پس یک کاپای 0.73 از 100 نظر را «دقیقاً 0.73» نخوان.

همین حساب را می‌شود بین مدل و برچسب هم کرد. روی ردیف‌های test با برچسب روشن توافق مدل (با آستانه‌ی 0.43) و برچسب 0.945 و کاپا 0.827 است. این عدد نمی‌گوید برچسب درست است؛ فقط می‌گوید مدل از روی متن همان قاعده‌ی ستاره را خوب تقلید می‌کند. نکته‌ی عملی: از مدل نباید توافقی بیشتر از توافق خود آدم‌ها با هم انتظار داشت.

**با اختلاف‌ها چه کنیم؟** اختلاف‌ها را میانگین نگیر؛ بخوان‌شان، همان‌طور که در چالش 5 ده نمونه را خواندیم. معمولاً سه علت دارند: دستورالعمل مبهم (آیا «غذا خوب بود ولی سرد رسید» شکایت است؟)، نظر واقعاً مخلوط، یا بی‌دقتی. چند راه:

- برای هر سؤال مبهم یک قاعده‌ی صریح با مثال بنویس (مثلاً «اگر بخشی از نظر شکایت دارد، شکایت است») و دوباره برچسب بزن.
- نفر سوم برای اختلاف‌های باقی‌مانده داوری کند.
- برای نظرهای واقعاً مبهم یک برچسب «نامطمئن» بگذار و آن‌ها را از آموزش و از عدد اصلی ارزیابی بیرون نگه دار. ما با امتیاز 6 همین کار را کردیم.
- نرخ اختلاف را گزارش کن؛ سقف معقول کیفیت مدل است.

**برچسب چقدر می‌ارزد؟** هر برچسب انسانی وقت می‌خرد. فرض ساختگی: یک نفر در دقیقه 3 نظر کوتاه را می‌خواند و برچسب می‌زند. آن‌وقت 100 نظر برای دو نفر حدود 67 نفر-دقیقه، یعنی کمی بیش از یک ساعت است. برای دانستن اینکه برچسب بیشتر چه می‌خرد، باید منحنی یادگیری کشید: فقط n ردیف اول آموزش را بردار و F1 را روی همان test ثابت اندازه بگیر. این ردیف‌ها در پروژه‌ی ما رایگان‌اند (برچسبشان آماده است)، پس ستون ساعت فقط «اگر آدم‌ها باید برچسب می‌زدند» را نشان می‌دهد و با همان فرض ساختگی حساب شده است:

| تعداد ردیف برچسب‌دار | ساعت برچسب‌زنی (فرض ساختگی) | F1 روی test |
|---|---|---|
| 2,000 | 11.1 | 0.791 |
| 5,000 | 27.8 | 0.813 |
| 15,000 | 83.3 | 0.835 |
| 50,000 | 277.8 | 0.853 |
| 150,000 | 833.3 | 0.861 |

از 2,000 به 15,000 ردیف (حدود 72 ساعت بیشتر) F1 حدود 0.044 بالا می‌رود. از 15,000 به 150,000 ردیف، با ده برابر هزینه، فقط 0.026. در مقابل، کنارگذاشتن نظرهای امتیاز 6 از آموزش F1 روی ردیف‌های روشن را از 0.777 به 0.840 رساند (0.063) و تقریباً هزینه‌ای نداشت. درس: قبل از خرید برچسب بیشتر، برچسب‌های موجود را بسنج و تمیز کن، و منحنی یادگیری بکش. اگر منحنی تقریباً تخت شده است، برچسب بیشتر کمک نمی‌کند ولی برچسب بهتر ممکن است. این منحنی مال همین داده و همین مدل است. در مسئله‌ی تو شکلش فرق می‌کند، پس دوباره اندازه بگیر.

<div dir="ltr">

```text
[1] toy: two annotators, 100 comments each (invented)
  A: 20 both, 5 + 5 one-sided    agreement 0.90 | expected by chance 0.625 | kappa 0.733 (sklearn 0.733)
  B: 2 both, 3 + 3 one-sided     agreement 0.94 | expected by chance 0.905 | kappa 0.368 (sklearn 0.368)
  toy A, bootstrap 95% interval of kappa over 1000 resamples of the 100 comments: [0.56, 0.87]

[2] texts that carry both labels: 3308 of 818638 unique texts (0.40%)

[3] model (T=0.43) vs the label on 53074 test rows: agreement 0.945, kappa 0.827

[4] test F1 (T=0.43) when only the first n training rows are labelled (random order, seed 42)
  n=   2000  F1 0.791
  n=   5000  F1 0.813
  n=  15000  F1 0.835
  n=  50000  F1 0.853
  n= 150000  F1 0.861
```

</div>

اجرا: `uv run python code/project/p10_label_quality.py` (بعد از `p01` و `p03`).

<a id="sec-5"></a>

## اشتباهات رایج

- **اعتماد به عدد بسیار خوب.** F1 برابر 0.99 در یک مسئله‌ی متنی سخت، زنگ خطر است، نه خبر خوش.
- **ندانستن منشأ برچسب.** قبل از هر مدل بپرس: برچسب را چه کسی یا چه فرایندی ساخته؟ اگر از یکی از ستون‌های ورودی مشتق شده، آن ستون ممنوع است.
- **تقسیم تصادفی بدون توجه به تکراری‌ها.** هرچه داده تکراری بیشتر باشد، عدد test خوش‌بین‌تر است.
- **گزارش accuracy در داده‌ی نامتوازن.** عدد 0.816 برای «هیچ‌کاری نکردن» یادت باشد.

<a id="sec-6"></a>

## تمرین‌ها

**تمرین 1.** نشان بده ستون `rate` با `rating` یکی است و ستون `status` هیچ اطلاعاتی ندارد.

<details>
<summary dir="rtl">حل</summary>

<div dir="ltr">

```python
import pandas as pd
clean = pd.read_parquet("outputs/project/clean.parquet")
print(f"rows where rate == rating: {(clean.rate == clean.rating).mean():.4f} | distinct values of status: {clean.status.nunique()}")
```

```text
rows where rate == rating: 1.0000 | distinct values of status: 1
```

</div>

(نسخه‌ی کامل در `code/project/p09_exercises.py`.)

`rate` در تمام ردیف‌ها با `rating` برابر است، و `status` فقط یک مقدار دارد؛ پس هیچ‌کدام ویژگی مفیدی نیستند. (تازه، اگر `rate` را به مدل بدهیم همان نشت قبلی است با نام دیگر.)

</details>

**تمرین 2.** چرا در بخش C accuracy روی متن‌های تکراری بالاتر است ولی F1 بالاتر نیست؟

<details>
<summary dir="rtl">حل</summary>

متن‌های تکراری بیشتر عبارت‌های کوتاه و ساده‌ی مثبت‌اند («عالی»). پیش‌بینی «مثبت» روی آن‌ها تقریباً همیشه درست است، پس accuracy بالا می‌رود. ولی F1 فقط به کلاس منفی نگاه می‌کند، و آسانیِ پیش‌بینی «مثبت» به آن کمکی نمی‌کند. شکایت‌های این گروه (که کمیاب‌اند) به همان اندازه‌ی گروه دیگر سخت پیدا می‌شوند، پس F1 بالاتر نمی‌رود. این مثال خوبی است که یک معیار تنها همه‌ی ماجرا را نمی‌گوید.

</details>

**تمرین 3 (فکری).** یک ستون دیگر را تصور کن: «زمان پاسخ پشتیبانی به این نظر». آیا این ویژگی مجاز است؟

<details>
<summary dir="rtl">حل</summary>

نه. پشتیبانی فقط به نظرهایی که قبلاً به آن‌ها رسیدگی کرده پاسخ می‌دهد؛ این ستون بعد از تصمیم ساخته می‌شود و در لحظه‌ی پیش‌بینی وجود ندارد. قاعده‌ی کلی: ویژگی باید دقیقاً در لحظه‌ای که سرویس تصمیم می‌گیرد در دسترس باشد.

</details>

</div>

<a id="sec-7"></a>

<div dir="rtl">

## منابع

</div>

<div dir="rtl">

- scikit-learn — [`LogisticRegression`](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LogisticRegression.html)، [`HashingVectorizer`](https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.HashingVectorizer.html)
- pandas — [`hash_pandas_object`](https://pandas.pydata.org/docs/reference/api/pandas.util.hash_pandas_object.html)
- scikit-learn — [Common pitfalls: data leakage](https://scikit-learn.org/stable/common_pitfalls.html#data-leakage)

</div>

<!-- nav-footer -->
---

<div dir="rtl">

قبلی: [چالش 1 — داده‌ی خام همیشه کثیف است](01-messy-data.md) · [فهرست دوره](../README.md) · بعدی: [چالش 3 — تقسیم زمانی و baseline‌هایی که شکستشان سخت است](03-split-and-baselines.md)

<sub>[یادستان](https://yaadestan.com) — <bdi>https://yaadestan.com</bdi></sub>

</div>
<!-- /nav-footer -->

<div dir="rtl">

# فصل 10: پروژه‌ی پایانی، مسیریاب نظرات فارسی (Review Router)

</div>

<div dir="rtl">

> **هدف:** همه‌ی تکه‌هایی که یاد گرفتی را در یک [pipeline](12-glossary.md#term-pipeline) کنار هم بگذاری. pipeline یعنی زنجیره‌ی مرحله‌ها از داده‌ی خام تا خروجی نهایی. مرحله‌های ما:
>
> - [نرمال‌سازی](12-glossary.md#term-normalization) فارسی و [ویژگی](12-glossary.md#term-feature)‌های [hashed](12-glossary.md#term-hash)؛
> - مدل خطی و [calibration](12-glossary.md#term-calibration) (راست‌گو کردن احتمال‌ها)؛
> - [آستانه](12-glossary.md#term-threshold)‌ی «نمی‌دانم» ([abstain](12-glossary.md#term-abstain))؛
> - مقایسه‌ی [rule](12-glossary.md#term-rule) (قاعده‌ی دست‌نویس) و مدل؛
> - کنترل نشت داده و بررسی [drift](12-glossary.md#term-data-drift) (رانش داده)؛
> - export به [JSON](12-glossary.md#term-json) و اجرای همان مدل در [TypeScript](12-glossary.md#term-typescript).
>
> هر کدام را در همان بخش خودش دوباره توضیح می‌دهیم.

<a id="sec-1"></a>

## سناریو

یک فروشگاه آنلاین نظرات کاربران (مثل دیجی‌کالا و اسنپ‌فود) را دریافت می‌کند و می‌خواهد خودکار مسیرشان بدهد: نظر **منفی** برود به صف پشتیبانی، **مثبت** و **خنثی** خودکار بسته شود، و هر نظری که مدل مطمئن نیست برود به **بررسی انسانی** (`human_review`). نیازهای محصول: مدل کوچک باشد (داخل سرویس Node اجرا شود)، قابل‌توضیح باشد، و عددی که می‌دهیم صادقانه باشد.

**داده:** [Digikala/SnappFood comments sentiment](https://huggingface.co/datasets/hezarai/sentiment-dksf) از `hezarai` روی Hugging Face؛ 28602 نظر [train](12-glossary.md#term-train-val-test) و 2315 نظر test با سه [برچسب](12-glossary.md#term-label): negative، positive، neutral. مجوز در صفحه‌ی مجموعه‌داده **ذکر نشده**؛ بنابراین از آن فقط برای یادگیری و تمرین استفاده کن و آن را جای دیگری منتشر نکن (پوشه‌ی `data/` هم در `.gitignore` است). فایل‌ها در قالب parquet (یک قالب فشرده‌ی جدول که `pandas` مستقیم می‌خواند) هستند. دانلود وقتی کد به آن‌ها نیاز دارد خودکار انجام می‌شود (تابع `common.dataset_file` در کد) و فایل‌ها در `data/dksf-sentiment/` می‌مانند.

<a id="sec-2"></a>

## پیش‌نیازها

این فصل فرض می‌کند فصل‌های [1 (مبانی)](01-stats-ml-fundamentals.md)، [2 (طبقه‌بندی متن، hashing و threshold)](02-text-classification.md)، [8 (calibration)](08-calibration.md) و [9 (benchmark منجمد، drift)](09-model-lifecycle.md) را خوانده‌ای. هرچه اینجا استفاده می‌شود کوتاه یادآوری شده است.

<a id="sec-3"></a>

## فایل‌ها

</div>

<!-- data-box: dksf-sentiment -->

<div dir="rtl">

**داده‌ها.** دانلود و بررسی [SHA-256](12-glossary.md#term-sha-256) با یک دستور انجام می‌شود (اسکریپت‌ها خودشان هم در صورت نبودن داده آن را می‌گیرند). جزئیات هر مجموعه‌داده:

</div>

| `dksf-sentiment` | Digikala/SnappFood comments sentiment (hezarai/sentiment-dksf) (fa) |
|---|---|
| Source page | <https://huggingface.co/datasets/hezarai/sentiment-dksf> |
| Direct file URL | <https://huggingface.co/datasets/hezarai/sentiment-dksf/resolve/main/data/train-00000-of-00001.parquet><br><https://huggingface.co/datasets/hezarai/sentiment-dksf/resolve/main/data/test-00000-of-00001.parquet> |
| Licence | Not stated on the dataset card - <https://huggingface.co/datasets/hezarai/sentiment-dksf> |
| Size | 3.7 MB download, 3.7 MB on disk |
| Command | `uv run python code/get_data.py dksf-sentiment` |
| Manual download | save as `data/dksf-sentiment/train.parquet`<br>save as `data/dksf-sentiment/test.parquet` |
| Offline copy | none (the licence does not clearly allow redistribution, so the data is only downloaded) |

<div dir="rtl">

اگر دانلود خودکار جواب نداد (فیلتر، proxy، آفلاین)، فایل‌ها را با مرورگر از «Direct file URL» بگیر و دقیقاً در مسیر `data/<name>/` بگذار؛ بعد `uv run python code/get_data.py --verify` را اجرا کن تا هش فایل‌ها چک شود.

</div>

<!-- /data-box -->

<div dir="rtl">

| فایل | نقش |
|---|---|
| `code/ch10_text.py` | normalize، analyzer، hasher، [ECE](12-glossary.md#term-ece)، [PSI](12-glossary.md#term-psi)، لود و [split](12-glossary.md#term-split) داده |
| `code/ch10_pipeline.py` | کل pipeline، گزارش و export |
| `code/ch10_score.ts` | همتای TypeScript (normalize، hash، امتیاز، abstain) |
| `code/ch10_explain.py` | توضیح یک نظر: سهم هر ویژگی در تصمیم (بخش 6) |
| `code/ch10_exercises.py` | حل تمرین‌ها |
| `code/ch10_normalize_demo.py` | نمایش normalize و analyzer |

</div>

<div dir="rtl">

اول پایتون را اجرا کن (فایل‌های مدل را در `outputs/ch10/` می‌سازد)، بعد TypeScript را (Node.js نسخه‌ی 24 یا بالاتر؛ [راه‌اندازی](00-setup.md)). اجرای کامل پایتون چند دقیقه طول می‌کشد.

</div>

```bash
uv run python code/ch10_pipeline.py
node code/ch10_score.ts
uv run python code/ch10_explain.py
```

---

<a id="fa-normalization-capstone"></a>

<div dir="rtl">

## 1. نرمال‌سازی فارسی

</div>

<div dir="rtl">

یک کلمه در متن فارسی اینترنتی چند شکل دارد. اگر مدل این شکل‌ها را «چند کلمه‌ی مختلف» ببیند، یادگیری سخت‌تر می‌شود، چون داده‌ی هر شکل کمتر است. پس قبل از هر چیز یک شکل استاندارد می‌سازیم:

- **ی و ک عربی در برابر فارسی:** `ي` (U+064A) و `ى` به `ی` (U+06CC)، و `ك` (U+0643) به `ک` (U+06A9). روی صفحه‌کلیدهای عربی این حروف رایج‌اند ولی با کدهای متفاوت.
- **[نیم‌فاصله](12-glossary.md#term-zwnj) (ZWNJ، U+200C):** مردم «می‌خوام» (با نیم‌فاصله) و «می خوام» (با فاصله) را قاطی می‌نویسند. ما نیم‌فاصله را به فاصله تبدیل می‌کنیم تا هر دو یکی شوند ([مبانی، ZWNJ](01-stats-ml-fundamentals.md#zwnj)).
- **ارقام:** ارقام فارسی (`۱۲۳`) و عربی (`١٢٣`) به [ASCII](12-glossary.md#term-ascii).
- **اعراب و کشیده (tatweel):** حذف.
- **هر چیز دیگر** (علائم، ایموجی): فاصله. حروف لاتین کوچک می‌شوند.

مثال واقعی (خروجی `ch10_normalize_demo.py`):

</div>

```text
'كيفيت عالي بود!!!' -> 'کیفیت عالی بود'
'می\u200cخوام  ۱۲۳ تا' -> 'می خوام 123 تا'
'محصول؛ Great 👍' -> 'محصول great'
['c: ع', 'c:عا', 'c:ال', 'c:لی', 'c:ی ', 'c: عا', 'c:عال', 'c:الی', 'c:لی ', 'c: عال', 'c:عالی', 'c:الی ', 'c: ب', 'c:بو', 'c:ود', 'c:د ', 'c: بو', 'c:بود', 'c:ود ', 'c: بود', 'c:بود ', 'w:عالی', 'w:بود', 'w:عالی بود']
```

<div dir="rtl">

(در خط دوم، `\u200c` همان نیم‌فاصله‌ی ورودی است که در `repr` پایتون این‌طور نمایش داده می‌شود. خط چهارم فهرست ویژگی‌های همان نظر «عالی بود» است: `c:` یعنی تکه‌ی کاراکتری و `w:` یعنی کلمه یا جفت‌کلمه.)

> **یادآوری: نرمال‌سازی متن در این فصل**
>
> **چیست؟** نرمال‌سازی یعنی نوشته‌های هم‌معنا را به یک شکل یکسان تبدیل کنیم. مثال: «می‌خوام» با نیم‌فاصله و «می خوام» با فاصله دو رشته‌ی متفاوت‌اند، ولی برای یک آدم یک کلمه‌اند.
>
> **چرا اینجا؟** مدل رشته‌ها را با هم مقایسه می‌کند و نه معنا را. اگر یک کلمه چند املا داشته باشد، مدل آن‌ها را چند ویژگی جدا می‌بیند و داده‌ی هر ویژگی کم‌تر می‌شود. این همان مشکلی است که در متن نظرهای کاربران فارسی زیاد دیده می‌شود.
>
> **چطور؟** تابع `normalize` در `code/ch10_text.py` هر نظر را قبل از ساخت ویژگی‌ها پاک می‌کند. روی دو املای بالا، هر دو به «می خوام» تبدیل می‌شوند، یعنی دو شکل به یک شکل می‌رسند. همین‌طور «كيفيت» با ی و ک عربی به «کیفیت» می‌رسد. دام رایج: نرمال‌سازی همیشه دقت را بالا نمی‌برد. در تمرین 3 دقت val بدون normalize برابر 0.740 بود و با normalize برابر 0.738، یعنی تفاوتی که در حد نویز است. دلیل نگه‌داشتن آن پایداری است، نه سود قابل اندازه‌گیری.
>
> برای جزئیات بیشتر: [فصل 1، فارسی، ZWNJ و نرمال‌سازی](01-stats-ml-fundamentals.md#zwnj)
>
> **خودآزمایی:** اگر کاربری «عالي» را با ی عربی بنویسد، بعد از `normalize` چه می‌شود؟

<details>
<summary dir="rtl">جواب</summary>

<div dir="rtl">

به «عالی» با ی فارسی تبدیل می‌شود، پس با نوشته‌ی عادی «عالی» یک ویژگی مشترک پیدا می‌کند.

</div>

</details>

> **تصمیم طراحی:** کاراکترهای مجاز را با محدوده‌ی صریح کد یونیکد تعریف کردیم (و نه `\w`)، چون رفتار `\w` در پایتون و جاوااسکریپت ممکن است فرق کند. وقتی دو زبان باید *دقیقاً* یک نتیجه بدهند، قاعده را صریح بنویس. نرمال‌سازی NFKC (استاندارد یونیکد برای یکی‌کردن شکل‌های هم‌معنای نویسه‌ها) و املای دقیق‌تر (مثلاً «ة»، «أ») را عمداً ساده گرفته‌ایم؛ برای محصول واقعی بررسی‌شان کن.

</div>

<a id="hashing-trick"></a>

<div dir="rtl">

## 2. ویژگی‌ها: hashing trick

</div>

<div dir="rtl">

[مدل خطی](12-glossary.md#term-linear-model) (مدلی که برای هر ویژگی یک وزن دارد و امتیاز را با جمع وزن‌دار می‌سازد؛ [فصل 2](02-text-classification.md)) به یک بردار عددی نیاز دارد، نه متن. پس هر نظر را به **[n-gram](12-glossary.md#term-ngram)** تبدیل می‌کنیم؛ n-gram یعنی تکه‌ی پشت‌سرهم از متن ([مبانی](01-stats-ml-fundamentals.md#ngram)):

- **[char n-gram](12-glossary.md#term-char-ngram)** با طول 2 تا 4 داخل مرز هر کلمه (با فاصله‌ی padding دو طرف)، مثلاً «عالی» → `" ع"`, `"عا"`, `"ال"`, `"لی"`, `"ی "`, ... این‌ها غلط املایی و ریشه‌ی کلمه (مثل «خوب‌تر» ≈ «خوب») را تحمل می‌کنند.
- **کلمه‌ی منفرد و جفت‌کلمه** (word unigram و bigram) برای عبارت‌هایی مثل «اصلاً خوب نبود».

> **یادآوری: n-gram در این فصل**
>
> **چیست؟** n-gram تکه‌ی n نویسه‌ای (یا n کلمه‌ای) پشت‌سرهم از متن است. مثال: کلمه‌ی «بود» با یک فاصله در هر طرف (« بود ») چهار تکه‌ی 2 نویسه‌ای دارد: «&nbsp;ب»، «بو»، «ود» و «د&nbsp;».
>
> **چرا اینجا؟** مدل خطی عدد می‌خواهد و نظر ما رشته است. تکه‌ها به ما ویژگی‌هایی می‌دهند که هم کلمه‌های کامل را نگه می‌دارند و هم در برابر غلط املایی کمی مقاوم‌اند. اگر فقط کلمه‌ی کامل بگیریم، «عالیه» و «عالی» دو چیز بی‌ربط می‌شوند.
>
> **چطور؟** ما دو نوع ویژگی می‌سازیم: تکه‌های 2 تا 4 نویسه‌ای داخل مرز هر کلمه (ویژگی‌های `c:`) و کلمه‌ی تکی و جفت‌کلمه (ویژگی‌های `w:`). برای «عالی بود» شمارش این است: «عالی» دارای 5 تکه‌ی 2 نویسه‌ای، 4 تکه‌ی 3 نویسه‌ای و 3 تکه‌ی 4 نویسه‌ای است، یعنی 12 تکه. «بود» می‌شود 4 و 3 و 2، یعنی 9 تکه. کلمه‌ها «عالی»، «بود» و «عالی بود» هم 3 ویژگی `w:` می‌دهند. جمع: 12 به‌علاوه‌ی 9 به‌علاوه‌ی 3، یعنی 24 ویژگی (همین 24 مورد در خروجی `ch10_normalize_demo.py` دیده می‌شود). دام رایج: n-gram بیشتر یعنی ویژگی بیشتر و بیشتر ویژگی‌ها کم‌تکرارند؛ برای همین بعد از آن از hashing استفاده می‌کنیم.
>
> برای جزئیات بیشتر: [فصل 1، n-gram](01-stats-ml-fundamentals.md#ngram)
>
> **خودآزمایی:** از « بود » (با دو فاصله) چند تکه‌ی 4 نویسه‌ای می‌سازیم؟

<details>
<summary dir="rtl">جواب</summary>

<div dir="rtl">

دو تکه: «&nbsp;بود» و «بود&nbsp;». رشته 5 نویسه دارد و تعداد تکه‌های 4 نویسه‌ای برابر 5 منهای 4 به‌علاوه‌ی 1 است، یعنی 2.

</div>

</details>

به‌جای ساختن فرهنگ لغت ([vocabulary](12-glossary.md#term-vocabulary))، هر n-gram را با یک تابع hash به یکی از **65536** [سطل](12-glossary.md#term-bucket) (`2**16`) می‌فرستیم. تابع hash هر متن را به یک عدد ثابت تبدیل می‌کند. به این کار [hashing trick](12-glossary.md#term-hashing-trick) می‌گویند. مزیت: فرهنگ لغتی برای ذخیره نداریم و کلمه‌ی جدید هم مشکلی ایجاد نمی‌کند.

هزینه: دو n-gram ممکن است در یک سطل بیفتند (**[collision](12-glossary.md#term-collision)**). با اندازه‌ی کافی سطل‌ها این بی‌ضرر است (تمرین 2 همین را اندازه می‌گیرد).

از **signed hashing** هم استفاده می‌کنیم: علامت (`±1`) از مثبت یا منفی بودن همان عدد hash می‌آید. چرا بهتر از `+1` ساده است؟ چون اگر همه‌ی ویژگی‌ها همیشه `+1` اضافه کنند، هر برخورد باعث می‌شود مقدار آن سطل الکی بزرگ‌تر شود (سوگیری به سمت بالا)؛ اما با علامت `±1`، برخوردها در کل داده یکدیگر را خنثی می‌کنند و میانگین خطا صفر می‌ماند. در آخر هر بردار را بر طولش (نرم L2) تقسیم می‌کنیم تا طول نظر روی مقیاس اثر نگذارد.

برای دیدن مکانیک، فرض کن فقط **8 سطل** داریم (نه 65536) و نظر «عالی بود» شش ویژگی می‌دهد. تابع hash (در scikit-learn: `murmurhash3_32`) برای هر ویژگی یک عدد صحیح علامت‌دار می‌دهد؛ باقی‌مانده‌ی قدر مطلقش بر 8 شماره‌ی سطل و علامتش `±1` است:

</div>

```text
feature        bucket  sign
w:عالی           2      -1
w:بود            0      +1
c:ال             1      -1
c:لی             2      +1     <- same bucket as w:عالی
c:بو             7      +1
w:عالی بود       1      +1     <- same bucket as c:ال

bucket:  0   1   2   3   4   5   6   7
value : +1   0   0   0   0   0   0  +1      (bucket 1: -1 + 1 = 0, bucket 2: -1 + 1 = 0, both cancelled)
```

<div dir="rtl">

شش ویژگی فقط دو سطل غیرصفر ساختند و دو جفت collision همدیگر را خنثی کردند: یعنی اطلاعات از دست رفت. با 8 سطل این وضع طبیعی است؛ با `2**16` سطل و چند ده تا چند صد ویژگی در هر نظر، برخورد دو ویژگی یک نظر نادر است و علامت‌ها جلوی سوگیریِ باقی‌مانده را می‌گیرند. قاعده‌ی کاربردی: اگر دقت با بزرگ‌تر کردن `N_FEATURES` بهتر شد، collision مشکل بوده است (تمرین 2 همین آزمایش را می‌کند).

پیاده‌سازی با [`HashingVectorizer`](12-glossary.md#term-hashingvectorizer) از [scikit-learn](12-glossary.md#term-scikit-learn) با یک `analyzer` سفارشی است. هر ویژگی پیشوند `c:` (char) یا `w:` (word) می‌گیرد تا هر دو نوع قاطی نشوند. چند نکته درباره‌ی کد زیر:

- عبارت‌های منظم `re.compile(...)` فقط می‌گویند کدام نویسه‌ها بمانند و کدام به فاصله تبدیل شوند؛ لازم نیست جزئیاتشان را حفظ کنی.
- تابع `ece` همان خطای calibration فصل 8 است، این بار روی بزرگ‌ترین احتمال هر نظر (چندکلاسه).
- `psi` همان شاخص فصل 9 است.
- `load_splits` را در بخش 3 توضیح می‌دهیم.

</div>

```python
"""Chapter 10 helpers: Persian normalization, hashed features, metrics, data loading and splitting."""
import hashlib
import re

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import HashingVectorizer

import common

N_FEATURES = 2 ** 16

# ----------------------------------------------------------------------------------
CHAR_MAP = {"\U0000064a": "\U000006cc", "\U00000649": "\U000006cc",   # Arabic yeh / alef maqsura -> Persian yeh
            "\U00000643": "\U000006a9",                         # Arabic kaf -> Persian keheh
            "\U0000200c": " ", "\U0000200d": " "}               # ZWNJ / ZWJ -> space (people mix both)
DIGITS = {ord(c): str(i) for i, c in enumerate("۰۱۲۳۴۵۶۷۸۹")}
DIGITS.update({ord(c): str(i) for i, c in enumerate("٠١٢٣٤٥٦٧٨٩")})
JUNK = re.compile("[\U0000064b-\U00000652\U00000640]")             # diacritics (harakat) and tatweel
# allowed: Arabic-script letters, 0-9, a-z, space; everything else becomes a space
NOT_WORD = re.compile("[^\U00000621-\U0000063a\U00000641-\U0000064a\U0000067e\U00000686\U00000698\U000006a9\U000006af\U000006cc0-9a-z ]")


def normalize(text: str) -> str:
    text = text.translate(DIGITS).lower()
    text = "".join(CHAR_MAP.get(ch, ch) for ch in text)
    text = JUNK.sub("", text)
    text = NOT_WORD.sub(" ", text)       # punctuation, emoji, anything unknown -> space
    return re.sub(r" +", " ", text).strip()


# ----------------------------------------------------------------------------------
# 2) Features: char_wb 2-4 grams + word 1-2 grams, hashed into 2**16 buckets
# ----------------------------------------------------------------------------------
def analyzer(norm: str) -> list[str]:
    words = norm.split(" ") if norm else []
    feats = []
    for w in words:                       # char n-grams inside word boundaries
        padded = f" {w} "
        for n in (2, 3, 4):
            feats += ["c:" + padded[i:i + n] for i in range(len(padded) - n + 1)]
    feats += ["w:" + w for w in words]
    feats += ["w:" + a + " " + b for a, b in zip(words, words[1:])]
    return feats


def make_hasher(n_features: int = N_FEATURES) -> HashingVectorizer:
    # lowercase=False: normalize() already lowercased
    return HashingVectorizer(analyzer=analyzer, n_features=n_features, alternate_sign=True,
                             norm="l2", lowercase=False)


def ece(y, proba, bins=10):
    """Expected calibration error on the top-label confidence."""
    conf, pred = proba.max(axis=1), proba.argmax(axis=1)
    edges = np.linspace(0, 1, bins + 1)
    total = 0.0
    for lo, hi in zip(edges[:-1], edges[1:]):
        m = (conf > lo) & (conf <= hi)
        if m.any():
            total += m.mean() * abs((pred[m] == y[m]).mean() - conf[m].mean())
    return float(total)


def psi(ref, cur, bins=10, eps=1e-4):
    edges = np.quantile(ref, np.linspace(0, 1, bins + 1))
    edges[0], edges[-1] = -np.inf, np.inf
    edges = np.unique(edges)
    r = np.clip(np.histogram(ref, edges)[0] / len(ref), eps, None)
    c = np.clip(np.histogram(cur, edges)[0] / len(cur), eps, None)
    return float(np.sum((c - r) * np.log(c / r)))


def load_splits():
    """Return (fit, val, test, info). Dedupes, drops test rows that also occur in train, splits by text hash."""
    raw_tr = pd.read_parquet(common.dataset_file("dksf-sentiment", "train.parquet"))
    raw_te = pd.read_parquet(common.dataset_file("dksf-sentiment", "test.parquet"))
    for d in (raw_tr, raw_te):
        d["norm"] = d.text.map(normalize)
    raw_tr, raw_te = (d[d.norm != ""] for d in (raw_tr, raw_te))  # nothing left after normalization
    n_dup = int(raw_tr.norm.duplicated().sum())
    tr_all = raw_tr.drop_duplicates("norm", keep="first")
    leak = raw_te.norm.isin(set(tr_all.norm))
    te = raw_te[~leak].drop_duplicates("norm").reset_index(drop=True)  # the FROZEN benchmark
    # No timestamps in this dataset -> cannot split by time. A hash of the text gives a split that is
    # stable across runs and cannot put the same text on both sides.
    bucket = tr_all.norm.map(lambda s: int(hashlib.sha256(s.encode()).hexdigest()[:8], 16) % 5)
    fit, val = tr_all[bucket != 0].reset_index(drop=True), tr_all[bucket == 0].reset_index(drop=True)
    info = {"train_rows": len(raw_tr), "dups": n_dup, "test_rows": len(raw_te), "leak": int(leak.sum()),
            "raw_test_neutral": int((raw_te.label == 2).sum()),
            "bench_sha": hashlib.sha256(chr(10).join(te.norm).encode()).hexdigest()[:16]}  # chr(10) = newline
    return fit, val, te, info
```

<a id="sec-6"></a>

<div dir="rtl">

## 3. داده: انضباط به‌جای خوش‌بینی

</div>

<div dir="rtl">

قبل از مدل، «فاصله‌ی ما با واقعیت» را در داده صاف می‌کنیم:

1. **نظرهای خالی:** بعد از normalize از بعضی نظرها چیزی نمی‌ماند (مثلاً فقط `....` یا `،` نوشته شده بود): 32 نظر از 28602 نظر train و 1 نظر از 2315 نظر test. این‌ها حذف می‌شوند و 28570 و 2314 نظر می‌مانند (اعداد خط اول خروجی بخش بعد).
2. **تکراری‌ها:** بعد از normalize، 393 نظر train تکراری دقیق بود (اولی می‌ماند).
3. **نشت از train به test:** 654 نظر از test (از 2314 نظر باقی‌مانده بعد از normalize) عیناً در train هم بود. اگر نگه می‌داشتیم، مدل کافی بود نظر را حفظ کند. این‌ها را از test حذف کردیم. [benchmark منجمد](12-glossary.md#term-frozen-benchmark) **1660** نظر شد و hash آن ثبت می‌شود (`16a837644586e4d5`). اگر روزی این عدد فرق کرد، یعنی test عوض شده و مقایسه‌ها معتبر نیستند.

   در این مجموعه‌داده زمان نداریم، پس [split زمانی](12-glossary.md#term-temporal-split) ممکن نیست. به‌جایش val را با hash متن می‌سازیم (یک پنجم train). این روش پایدار است و یک متن هرگز در دو طرف نمی‌افتد.
4. **یک کشف مهم:** از 175 نظر neutral در فایل test خام، پس از حذف نشت فقط **1** نظر ماند. یعنی تقریباً کل کلاس neutral در test تکرار train بود. نتیجه: روی [benchmark](12-glossary.md#term-benchmark) تمیز نمی‌توانیم neutral را ارزیابی کنیم (و باید در گزارش بنویسیم). اگر نشت را کنترل نکرده بودی، [recall](12-glossary.md#term-recall) روی neutral را «عالی» می‌دیدی، و آن عدد قطعاً گمراه‌کننده بود.


> **یادآوری: نشت داده و split در این فصل**
>
> **چیست؟** نشت یعنی جواب امتحان در داده‌ی آموزش باشد. مثال: نظر «عالی بود» هم در train هست و هم در test. مدل فقط آن را به یاد می‌آورد. split یعنی داده را به سه بخش تقسیم کنیم: fit برای آموزش، val برای انتخاب تنظیم‌ها و test برای گزارش نهایی.
>
> **چرا اینجا؟** چون این مجموعه‌داده زمان ندارد، نمی‌شود train را «قدیمی‌ها» و test را «جدیدها» گرفت. پس باید خودمان مطمئن شویم test واقعاً چیز تازه است. بدون این کنترل، دقت test بزرگ‌تر از واقعیت می‌شود و recall کلاس neutral هم بی‌دلیل عالی به نظر می‌رسد.
>
> **چطور؟** قدم 1: از 28602 نظر train بعد از حذف نظرهای خالی 28570 ماند و بعد از حذف 393 تکراری 28177. قدم 2: val را با hash متن می‌سازیم (یک پنجم): fit برابر 22576 و val برابر 5601. قدم 3: از 2314 نظر test تعداد 654 نظر عیناً در train بود و حذف شد، پس 1660 نظر می‌ماند. قدم 4: از 175 نظر neutral در test خام فقط 1 ماند. دام رایج: ظاهر یک مجموعه‌داده‌ی بزرگ و آماده کافی نیست؛ نشت را خودت اندازه بگیر.
>
> برای جزئیات بیشتر: [فصل 1، data leakage](01-stats-ml-fundamentals.md#leakage) و [train / validation / test](01-stats-ml-fundamentals.md#train-val-test)
>
> **خودآزمایی:** اگر 654 نظر تکراری را در test نگه می‌داشتیم، دقت test معمولاً بالاتر می‌رفت یا پایین‌تر؟

<details>
<summary dir="rtl">جواب</summary>

<div dir="rtl">

بالاتر. مدل آن نظرها را در آموزش دیده بود و فقط حفظشان کرده بود، پس عدد از کیفیت واقعی روی نظرهای تازه بهتر نشان داده می‌شد.

</div>

</details>

</div>

<a id="sec-7"></a>

<div dir="rtl">

## 4. مدل، calibration، abstain، rule و گزارش نهایی

</div>

![پاک‌سازی و تقسیم داده‌ی فصل 10: fit، val با نیمه‌ی A برای calibrator و نیمه‌ی B برای tau، و benchmark منجمد با 1660 نظر](figures/ch10_data_roles.svg)

<div dir="rtl">

- **مدل:** `LogisticRegression` چندکلاسه ([softmax](12-glossary.md#term-softmax)). softmax چند امتیاز را به احتمال‌هایی تبدیل می‌کند که جمعشان 1 است؛ در [فصل 1](01-stats-ml-fundamentals.md#sigmoid) دیدیم نمره‌های `[2, 1, 0]` می‌شوند حدود `[0.67, 0.24, 0.09]`. softmax حالت چندکلاسه‌ی sigmoid است: sigmoid یک امتیاز را به احتمال بین 0 و 1 می‌برد و softmax چند امتیاز را هم‌زمان. ما به احتمال نیاز داریم چون `tau` (آستانه‌ی «نمی‌دانم»؛ چند خط پایین‌تر تعریف می‌شود) و calibration روی احتمال تعریف می‌شوند، نه روی امتیاز خام.
  - `C` سخت‌گیری مدل در برابر وزن‌های بزرگ است، یعنی [regularization](12-glossary.md#term-regularization). `C` کوچک‌تر سخت‌گیرتر است.
  - `C` را از میان 1، 3، 10 و 30 با **[log-loss](12-glossary.md#term-log-loss) روی val** انتخاب می‌کنیم.
- **Calibration:** احتمال مدل باید با فراوانی واقعی بخواند ([فصل 8](08-calibration.md)).
  - روش `temperature` در `CalibratedClassifierCV` (از scikit-learn 1.8) فقط یک عدد دارد: `softmax(beta * logits)`. `logits` یعنی امتیازهای خام مدل پیش از تبدیل به احتمال؛ در scikit-learn خروجی `decision_function`.
  - این همان `T` فصل 8 است با `beta = 1/T`: به‌جای تقسیم بر `T`، در `beta` ضرب می‌کنیم.
  - مدل را با `FrozenEstimator` منجمد می‌کنیم تا refit نشود، و [calibrator](12-glossary.md#term-calibrator) را روی **نیمه‌ی A** از val می‌گذاریم.
  - `temperature` برای مسئله‌ی چندکلاسه مناسب است. چون [sigmoid](12-glossary.md#term-sigmoid) و [isotonic](12-glossary.md#term-isotonic) در حالت چندکلاسه هر کلاس را در برابر بقیه ([one-vs-rest](12-glossary.md#term-one-vs-rest)) جداگانه calibrate می‌کنند: مثلاً منفی `0.6`، مثبت `0.5` و خنثی `0.2` می‌شود که جمعشان دیگر `1` نیست (`1.3`) و مجبوری همه را بر `1.3` تقسیم کنی، و خود این کار دوباره calibration را کمی به‌هم می‌ریزد. اما `temperature` همه‌ی کلاس‌ها را با یک `beta` و یک `softmax` تنظیم می‌کند تا جمعشان خودبه‌خود `1` بماند.
  - ضریب `beta` در `calibrators[0].beta_` است. این ویژگی در مستندات صفحه‌ی کلاس نیامده، ولی با آزمایش دیدیم `predict_proba` دقیقاً برابر `softmax(beta * decision_function)` است. همین را در کد با `assert` بررسی کرده‌ایم (دستوری که اگر شرطش درست نباشد برنامه را با خطا متوقف می‌کند)، تا اگر در نسخه‌ای عوض شد، کد بشکند و متوجه شویم.
- **آستانه‌ی abstain (`tau`):** روی **نیمه‌ی B** از val (که calibrator ندیده) کمترین confidence را می‌گیریم که دقت روی پیش‌بینی‌های پذیرفته‌شده <bdi>≥ 0.85</bdi> شود. confidence یعنی بزرگ‌ترین احتمالی که مدل به یک کلاس می‌دهد.
  - عدد 0.85 هدف محصول است نه قانون طبیعت. هدف سخت‌گیرانه‌تر یعنی `tau` بالاتر و نظرهای بیشتر برای انسان.
  - val را به دو نیمه تقسیم می‌کنیم تا calibration و انتخاب آستانه از یک داده نباشند.
  - زیر `tau` نظر به `human_review` می‌رود.
- **Rule در برابر مدل:** قاعده‌ای ساده و دست‌نویس: «اگر یکی از کلمه‌های منفی (افتضاح، مزخرف، ...) در متن بود، نظر منفی است». تصمیم با [precision](12-glossary.md#term-precision) اندازه‌گیری‌شده روی val گرفته می‌شود، نه با سلیقه: روی نظرهایی که rule و مدل با هم اختلاف دارند، هر کدام چند درصد درست می‌گویند؟
- **گزارش نهایی** یک بار روی benchmark منجمد.

**مثال عددی temperature (`beta`).** برای سه کلاس با امتیاز خام `[2, 1, 0]`، `softmax(beta * logits)` با سه `beta` این می‌شود:

</div>

```text
beta = 0.5  ->  [0.506, 0.307, 0.186]   top-class probability 0.51  (less sure)
beta = 1.0  ->  [0.665, 0.245, 0.090]   top-class probability 0.67  (as the model says)
beta = 2.0  ->  [0.867, 0.117, 0.016]   top-class probability 0.87  (more sure)
```

<div dir="rtl">

`beta` ترتیب کلاس‌ها را عوض نمی‌کند، فقط «اطمینان» را کم یا زیاد می‌کند. در این پروژه `beta = 1.025` درآمد، یعنی تقریباً هیچ تغییری لازم نبود.

</div>

![softmax با beta‌های مختلف روی امتیازهای 2، 1 و 0](figures/ch10_temperature.png)

<div dir="rtl">

**مثال عددی انتخاب `tau`.** فرض کن روی ده نظر val، مدل با این confidence جواب داده و درست (1) یا غلط (0) بوده است. هدف دقت پذیرفته‌شده‌ی <bdi>≥ 0.85</bdi> است. در جدول، accepted تعداد نظرهای پذیرفته‌شده است و coverage (در اینجا: سهم نظرهایی که سیستم خودکار جواب می‌دهد) همان accepted تقسیم بر 10 است:

</div>

```text
confidence  0.95 0.90 0.85 0.80 0.70 0.65 0.60 0.55 0.50 0.45
correct       1    1    1    1    1    0    1    0    0    1

tau    accepted   coverage   accuracy on accepted
0.70      5         0.50        5/5 = 1.000
0.65      6         0.60        5/6 = 0.833   <- below 0.85
0.60      7         0.70        6/7 = 0.857   <- lowest tau that passes
0.55      8         0.80        6/8 = 0.750
```

![پوشش و دقت روی نظرهای پذیرفته‌شده بر حسب tau برای ده نظر نمونه، با خط هدف 0.85 و tau برابر 0.60 به‌عنوان کمترین آستانه‌ی قابل قبول](figures/ch10_abstain_tau.png)

![tau از 0.70 به 0.65 و 0.60 و 0.55 پایین می‌آید؛ در 0.60 دقت پذیرفته‌شده‌ها 0.857 است و این کمترین tau قابل قبول است](figures/ch10_tau_sweep_anim.svg)

<div dir="rtl">

`tau = 0.60` کمترین آستانه‌ای است که دقت پذیرفته‌شده را به 0.85 می‌رساند. تا اینجا 70٪ نظرها خودکار تصمیم گرفته می‌شوند و 30٪ به انسان می‌روند. دقت بر حسب `tau` لزوماً یکنوا نیست (در 0.65 پایین و در 0.60 دوباره بالا رفت)، و با ده نمونه این نویز بزرگ است؛ برای همین در پروژه از 2800 نظر val B استفاده شد و `tau = 0.61` با پوشش 0.70 درآمد. اگر هدف را به 0.95 ببری، `tau` بالا می‌رود (اینجا 0.70) و بیشتر نظرها (50٪) به انسان می‌رسند: هزینه‌ی انسانی را با دقت معاوضه می‌کنی.

tau و هدف دقت را عوض کن و coverage را در برابر دقت ببین.

</div>

<div class="lab" data-lab="abstain"></div>

<div dir="rtl">

> **یادآوری: آستانه، accuracy و coverage در این فصل**
>
> **چیست؟** threshold (آستانه) عددی است که با آن تصمیم می‌گیریم. اینجا `tau` کمترین confidence است که یک جواب خودکار را می‌پذیرد. accuracy یعنی از پیش‌بینی‌ها چند درصد درست بود. coverage یعنی چند درصد نظرها را خودکار جواب دادیم. مثال (همان ده نظر جدول بالا با `tau` برابر 0.60): از 10 نظر، 7 تا را پذیرفتیم و 6 تا درست بود. coverage برابر 0.70 و accuracy روی پذیرفته‌شده‌ها 6 تقسیم بر 7 است، یعنی 0.857.
>
> **چرا اینجا؟** اگر مدل هر نظر را جواب بدهد، نظرهای مبهم هم جواب می‌گیرند و خطای زیادی می‌سازند. با `tau` نظرهای مبهم را به انسان می‌دهیم. بدون `tau` دقت کل روی test فقط 0.805 است.
>
> **چطور؟** روی val B، کمترین confidence را می‌گیریم که accuracy روی پذیرفته‌شده‌ها حداقل 0.85 شود. نتیجه `tau = 0.61` با coverage برابر 0.70 و accuracy برابر 0.853 بود. روی test منجمد همین `tau` به coverage برابر 0.773 و accuracy برابر 0.888 رسید. دام رایج: بالا بردن `tau` معمولاً (نه همیشه؛ جدول ده‌نمونه‌ای بالا یک استثنا دارد) accuracy را بهتر می‌کند ولی کار انسان را بیشتر می‌کند. هدف 0.85 یک تصمیم محصولی است.
>
> برای جزئیات بیشتر: [فصل 1، threshold](01-stats-ml-fundamentals.md#roc-pr) و [accuracy](01-stats-ml-fundamentals.md#accuracy)
>
> **خودآزمایی:** اگر `tau` را بالاتر ببریم، coverage چه می‌شود؟

<details>
<summary dir="rtl">جواب</summary>

<div dir="rtl">

کمتر می‌شود. فقط نظرهایی می‌مانند که مدل از آن‌ها مطمئن‌تر است و بقیه به `human_review` می‌روند.

</div>

</details>


</div>

![مسیر یک نظر از نرمال‌سازی و مدل و calibration تا abstain و مقصد نهایی](figures/ch10_router.svg)

![سه نظر نمونه از نرمال‌سازی و مدل و calibration می‌گذرند؛ اگر اطمینان دست‌کم tau باشد خودکار مسیرشان تعیین می‌شود وگرنه به human_review می‌روند](figures/ch10_router_anim.svg)

```python
"""Chapter 10 capstone: a review router for Persian text (negative / positive / neutral).

Pipeline: normalize -> hashed char+word n-grams -> multinomial logistic regression
-> temperature calibration -> abstain below a threshold -> rules vs model -> drift check
-> prune + export to JSON for a TypeScript scorer.
Run: uv run python code/ch10_pipeline.py        (then: node code/ch10_score.ts)
"""
import json
import sys

import joblib
import numpy as np
from scipy import sparse
from scipy.special import softmax
from scipy.stats import ks_2samp
from sklearn.calibration import CalibratedClassifierCV
from sklearn.frozen import FrozenEstimator
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, log_loss

import common
from ch10_text import N_FEATURES, ece, load_splits, make_hasher, normalize, psi

sys.stdout.reconfigure(encoding="utf-8")  # Persian output on Windows consoles
LABELS = ["negative", "positive", "neutral"]
hasher = make_hasher()

# ----------------------------------------------------------------------------------
# 1) Data discipline: dedupe, leakage control, deterministic split, frozen benchmark
# ----------------------------------------------------------------------------------
fit, val, te, info = load_splits()
print(f"train rows {info['train_rows']} | exact duplicates dropped {info['dups']} | test rows {info['test_rows']} "
      f"| test rows also in train (leak, dropped) {info['leak']} | frozen test {len(te)}")
print("benchmark sha256:", info["bench_sha"])
print(f"fit {len(fit)} | val {len(val)} | test {len(te)}")
for name, d in (("fit", fit), ("val", val), ("test", te)):
    print(f"label share {name:4s} (neg/pos/neu):", np.round(d.label.value_counts(normalize=True).reindex([0, 1, 2], fill_value=0).values, 3).tolist())
print("neutral rows in the raw test file:", info["raw_test_neutral"], "-> after leakage control:", int((te.label == 2).sum()))

X_fit, X_val, X_te = (hasher.transform(d.norm) for d in (fit, val, te))
y_fit, y_val, y_te = (d.label.to_numpy() for d in (fit, val, te))

# ----------------------------------------------------------------------------------
# 2) Model + calibration (temperature scaling fitted on VAL only, model frozen)
# ----------------------------------------------------------------------------------
best = None
for C in (1, 3, 10, 30):
    m = LogisticRegression(C=C, max_iter=2000).fit(X_fit, y_fit)
    ll = log_loss(y_val, m.predict_proba(X_val))
    print(f"C={C:<3} val log-loss={ll:.4f} val acc={accuracy_score(y_val, m.predict(X_val)):.3f}")
    if best is None or ll < best[0]:
        best = (ll, C, m)
_, C, model = best
print("chosen C:", C)

# Calibrate on half of val, choose the abstain threshold on the other half (never the same rows).
half = np.arange(len(val)) % 2 == 0
cal = CalibratedClassifierCV(FrozenEstimator(model), method="temperature").fit(X_val[half], y_val[half])
beta = float(cal.calibrated_classifiers_[0].calibrators[0].beta_)
p_raw, p_cal = model.predict_proba(X_val[~half]), cal.predict_proba(X_val[~half])
# Temperature scaling is just softmax(beta * logits); we re-implement it in TypeScript, so verify it here.
assert np.allclose(softmax(model.decision_function(X_val[~half]) * beta, axis=1), p_cal)
print(f"temperature beta={beta:.3f} | val(B) ECE raw={ece(y_val[~half], p_raw):.3f} -> calibrated="
      f"{ece(y_val[~half], p_cal):.3f} | log-loss {log_loss(y_val[~half], p_raw):.3f} -> {log_loss(y_val[~half], p_cal):.3f}")

# ----------------------------------------------------------------------------------
# 3) Abstain threshold: the lowest confidence whose ACCEPTED accuracy reaches the target
# ----------------------------------------------------------------------------------
TARGET = 0.85
conf_b, hit_b = p_cal.max(axis=1), p_cal.argmax(axis=1) == y_val[~half]
tau = next((t for t in np.arange(0.40, 0.99, 0.01) if hit_b[conf_b >= t].mean() >= TARGET), 0.99)
tau = round(float(tau), 2)  # np.arange gives 0.6100000000000002; store the clean value the product would show
print(f"abstain threshold tau={tau:.2f} (val-B coverage {np.mean(conf_b >= tau):.2f}, "
      f"accepted accuracy {hit_b[conf_b >= tau].mean():.3f})")

# ----------------------------------------------------------------------------------
# 4) Rules vs model, decided by measured precision on VAL (negative class only)
# ----------------------------------------------------------------------------------
NEG_WORDS = ["افتضاح", "مزخرف", "بدترین", "نخرید", "بی کیفیت", "پشیمون", "کلاهبردار", "تقلبی"]
rule_neg = lambda s: any(w in s for w in NEG_WORDS)
pv = cal.predict_proba(X_val)
pred_v, rule_v = pv.argmax(axis=1), val.norm.map(rule_neg).to_numpy()
fires = rule_v & (pred_v != 0)  # disagreement: rule says negative, model says something else
print(f"val: rule fires {int(rule_v.sum())} times; disagreements {int(fires.sum())}; "
      f"rule precision there {np.mean(y_val[fires] == 0):.3f} vs model precision there "
      f"{np.mean(y_val[fires] == pred_v[fires]):.3f}")
RULE_WINS = bool(fires.sum() > 0 and np.mean(y_val[fires] == 0) > np.mean(y_val[fires] == pred_v[fires]))
print("policy: rule overrides model on disagreement ->", RULE_WINS)

# ----------------------------------------------------------------------------------
# 5) Final report on the frozen benchmark (touched once), + drift check
# ----------------------------------------------------------------------------------
pt = cal.predict_proba(X_te)


def decide(proba, norm, rule_wins):
    """Reference decision (label index, confidence). The TypeScript Router.route() must match it exactly.
    Rule policy: when a negative word appears and the model disagrees, the label becomes negative and the
    confidence becomes the model's calibrated probability OF THAT LABEL (never the old, higher max)."""
    pred = proba.argmax(axis=1)
    if rule_wins:
        pred = np.where(np.array([rule_neg(n) for n in norm]) & (pred != 0), 0, pred)
    return pred, proba[np.arange(len(pred)), pred]


pred_t, conf_t = decide(pt, te.norm, RULE_WINS)
accept = conf_t >= tau
print("\n== FROZEN TEST ==")
print(f"accuracy (all, no abstain): {accuracy_score(y_te, pred_t):.3f}")
print(f"coverage at tau: {accept.mean():.3f} | accuracy on accepted: {accuracy_score(y_te[accept], pred_t[accept]):.3f}")
print(f"ECE {ece(y_te, pt):.3f} | log-loss {log_loss(y_te, pt, labels=[0, 1, 2]):.3f}")
for k, name in enumerate(LABELS):
    m = y_te == k
    if m.sum() < 30:  # too few rows to say anything: the cleaned benchmark has no real neutral class
        print(f"  {name:8s}: only {int(m.sum())} row(s) in the benchmark -> not evaluated "
              f"(but the model predicts it for {np.mean(pred_t == k):.1%} of rows)")
        continue
    print(f"  recall {name:8s}: {np.mean(pred_t[m] == k):.3f} (n={int(m.sum())}) | "
          f"predicted share {np.mean(pred_t == k):.3f} vs true share {m.mean():.3f}")

print("\n== DRIFT fit vs test ==")
print(f"length PSI={psi(fit.norm.str.len(), te.norm.str.len()):.3f} "
      f"KS p={ks_2samp(fit.norm.str.len(), te.norm.str.len()).pvalue:.3g}")
print(f"score  PSI(val vs test)={psi(pv.max(axis=1), pt.max(axis=1)):.3f}")
print("label share fit vs test shifted a lot: that is the benchmark itself, not production drift")

# ----------------------------------------------------------------------------------
# 6) Prune + export (the file a Node service loads) and a Python reference scorer
# ----------------------------------------------------------------------------------
W = model.coef_.T                                  # (n_features, 3)
intercept = np.round(model.intercept_, 6)


def pruned(min_abs):
    keep = np.where(np.abs(W).max(axis=1) >= min_abs)[0]
    Wp = np.zeros_like(W)
    Wp[keep] = np.round(W[keep], 4)
    return keep, Wp


def exported_proba(X, Wp):
    z = ((X @ sparse.csr_array(Wp)).toarray() + intercept) * beta
    z -= z.max(axis=1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=1, keepdims=True)


# Choose how hard to prune using VAL only: the biggest pruning that costs <= 0.002 accuracy.
base_acc = accuracy_score(y_val, pv.argmax(axis=1))
chosen = 0.0
for min_abs in (0.02, 0.05, 0.1, 0.2, 0.3):
    keep, Wp = pruned(min_abs)
    acc = accuracy_score(y_val, exported_proba(X_val, Wp).argmax(axis=1))
    print(f"prune |w|<{min_abs:<4}: features kept {len(keep):6d}, val acc {acc:.3f} (full {base_acc:.3f})")
    if base_acc - acc <= 0.002:
        chosen = min_abs
keep, Wp = pruned(chosen)
art = {"version": "dksf-hash-lr-1", "nFeatures": N_FEATURES, "labels": LABELS, "beta": beta,
       "tau": float(tau), "ruleWins": RULE_WINS, "negWords": NEG_WORDS,
       "intercept": intercept.tolist(), "index": keep.tolist(),
       "weights": [[float(x) for x in Wp[i]] for i in keep]}
out = common.out_dir() / "ch10"
out.mkdir(exist_ok=True)
(out / "router_model.json").write_text(json.dumps(art, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
print(f"\nprune threshold {chosen}: exported {len(keep)} of {N_FEATURES} features, file {(out / 'router_model.json').stat().st_size / 1024:.0f} KB")

pe = exported_proba(X_te, Wp)
print(f"pruned model vs full: test accuracy {accuracy_score(y_te, pe.argmax(axis=1)):.3f} vs "
      f"{accuracy_score(y_te, pt.argmax(axis=1)):.3f} | max prob diff {np.abs(pe - pt).max():.4f}")

# Golden samples: probabilities AND decisions. Two policies are recorded: the exported one (RULE_WINS) and
# "rule wins" forced on, so the rule path is tested in TypeScript even while the exported policy is "model wins".
rule_cases = ["محصول عالی بود ولی بدترین بسته‌بندی را داشت", "کیفیت خوب، فقط نخرید اگر عجله دارید", "ارسال سریع بود، مزخرف نبود"]
golden = ["محصول عالی بود، ممنون!", "افتضاح بود؛ اصلاً نخرید", "كيفيت متوسط ۱۲۳", "", "ok"] + rule_cases + list(te.text.head(200))
g_norm = [normalize(t) for t in golden]
gp = exported_proba(hasher.transform(g_norm), Wp)
d_exp, c_exp = decide(gp, g_norm, RULE_WINS)
d_rule, c_rule = decide(gp, g_norm, True)
records = [{"text": t, "p": [float(x) for x in p], "label": LABELS[a], "confidence": float(b),
            "ruleLabel": LABELS[c], "ruleConfidence": float(d)}
           for t, p, a, b, c, d in zip(golden, gp, d_exp, c_exp, d_rule, c_rule)]
(out / "router_golden.json").write_text(json.dumps(records, ensure_ascii=False), encoding="utf-8")
print(f"golden: rule policy changes the label for {sum(r['label'] != r['ruleLabel'] for r in records)} of {len(records)} samples")
joblib.dump({"model": model, "cal": cal}, out / "router_sklearn.joblib")
print("golden samples:", len(golden))
```

<div dir="rtl">

چند ساختار پایتون این فایل که شاید برایت تازه باشد:

- `next((t for t in ... if شرط), 0.99)`: اولین مقداری را برمی‌گرداند که شرط را برقرار کند، و اگر هیچ‌کدام نکرد، مقدار پیش‌فرض `0.99` را (مثل `arr.find(...) ?? 0.99` در جاوااسکریپت).
- `lambda s: ...`: تابع بی‌نام است (مثل arrow function).
- `X_val[half]` که `half` آرایه‌ای از `True/False` است: فقط ردیف‌های `True` را برمی‌دارد (مثل `filter` با ماسک).
- `X @ W`: ضرب ماتریسی است.
- `sparse.csr_array`: ماتریسی است که فقط درایه‌های غیرصفر را نگه می‌دارد (بردار hashed تقریباً همه‌اش صفر است).
- `.T`: ماتریس را ترانهاده می‌کند، یعنی ردیف‌ها و ستون‌ها جا عوض می‌کنند.
- `any(w in s for w in NEG_WORDS)`: اگر دست‌کم یکی از کلمه‌ها در `s` باشد `True` می‌دهد.
- میانگینِ آرایه‌ای از `True/False` (مثل `hit_b[...].mean()` یا `np.mean(conf_b >= tau)`) سهم `True`ها است، چون `True` مثل 1 و `False` مثل 0 شمرده می‌شود.
- `joblib.dump(...)`: شیء مدل را روی دیسک می‌نویسد ([فصل 9](09-model-lifecycle.md)). `sys.stdout.reconfigure(encoding="utf-8")` فقط برای این است که فارسی در کنسول ویندوز درست چاپ شود.

### خروجی واقعی

</div>

```text
train rows 28570 | exact duplicates dropped 393 | test rows 2314 | test rows also in train (leak, dropped) 654 | frozen test 1660
benchmark sha256: 16a837644586e4d5
fit 22576 | val 5601 | test 1660
label share fit  (neg/pos/neu): [0.358, 0.335, 0.307]
label share val  (neg/pos/neu): [0.357, 0.339, 0.305]
label share test (neg/pos/neu): [0.481, 0.518, 0.001]
neutral rows in the raw test file: 175 -> after leakage control: 1
C=1   val log-loss=0.6277 val acc=0.734
C=3   val log-loss=0.6130 val acc=0.738
C=10  val log-loss=0.6223 val acc=0.737
C=30  val log-loss=0.6680 val acc=0.731
chosen C: 3
temperature beta=1.025 | val(B) ECE raw=0.026 -> calibrated=0.026 | log-loss 0.603 -> 0.602
abstain threshold tau=0.61 (val-B coverage 0.70, accepted accuracy 0.853)
val: rule fires 319 times; disagreements 45; rule precision there 0.378 vs model precision there 0.444
policy: rule overrides model on disagreement -> False

== FROZEN TEST ==
accuracy (all, no abstain): 0.805
coverage at tau: 0.773 | accuracy on accepted: 0.888
ECE 0.029 | log-loss 0.499
  recall negative: 0.841 (n=799) | predicted share 0.469 vs true share 0.481
  recall positive: 0.772 (n=860) | predicted share 0.431 vs true share 0.518
  neutral : only 1 row(s) in the benchmark -> not evaluated (but the model predicts it for 10.0% of rows)

== DRIFT fit vs test ==
length PSI=0.030 KS p=0.00829
score  PSI(val vs test)=0.061
label share fit vs test shifted a lot: that is the benchmark itself, not production drift
prune |w|<0.02: features kept  63327, val acc 0.738 (full 0.738)
prune |w|<0.05: features kept  56576, val acc 0.738 (full 0.738)
prune |w|<0.1 : features kept  42638, val acc 0.738 (full 0.738)
prune |w|<0.2 : features kept  22667, val acc 0.739 (full 0.738)
prune |w|<0.3 : features kept  12937, val acc 0.738 (full 0.738)

prune threshold 0.3: exported 12937 of 65536 features, file 379 KB
pruned model vs full: test accuracy 0.810 vs 0.805 | max prob diff 0.0872
golden: rule policy changes the label for 6 of 208 samples
golden samples: 208
```

<div dir="rtl">

### تفسیر

- **انتخاب `C`:** 3 با log-loss برابر 0.6130 روی val. دقت سه‌کلاسه‌ی val حدود 0.738 است؛ neutral کلاس سخت و مبهمی است و سقف دقت را پایین می‌آورد.
- **Calibration:** `beta = 1.025`، یعنی مدل از قبل تقریباً calibrated بود ([ECE](12-glossary.md#term-ece) قبل و بعد از calibration هر دو 0.026 است و log-loss از 0.603 به 0.602 رسید). [logistic regression](12-glossary.md#term-logistic-regression) با regularization معمولاً همین‌طور است؛ همه‌ی مدل‌ها این‌قدر خوش‌رفتار نیستند (فصل 8). سود این مرحله اینجا کوچک است و صادقانه همین را می‌گوییم.
- **Abstain:** `tau = 0.61`؛ روی val B پوشش 0.70 با دقت پذیرفته‌شده‌ی 0.853. روی test: پوشش **0.773** و دقت روی پذیرفته‌شده‌ها **0.888**؛ دقت کل بدون abstain **0.805**. یعنی مدل با کنار گذاشتن حدود 23٪ مبهم‌ها، دقت را از 0.805 به 0.888 می‌رساند. این یک تصمیم محصولی است: چه سهمی از نظرها را انسان ببیند؟ دقت test در عمل فقط روی دو کلاس (منفی و مثبت) است، پس مستقیماً با دقت سه‌کلاسه‌ی val (0.738) قابل مقایسه نیست.
- **Rule شکست خورد:** rule 319 بار روی val روشن شد؛ در 45 مورد اختلاف با مدل، precision قانون 0.378 و مدل 0.444 بود. پس **مدل می‌ماند** و rule فقط به‌عنوان نشانه (feature) یا هشدار قابل‌استفاده است. اگر معکوس بود، rule اجازه‌ی override پیدا می‌کرد (`RULE_WINS` در پایتون؛ `ruleWins` و `negWords` در artifact و `Router.route()` در TS؛ تابع `decide` در پایتون قاعده‌ی مرجع است).
  - **قاعده‌ی ایمنی override:** اگر قانون بگوید «منفی» ولی مدل به «مثبت» خیلی مطمئن بوده باشد (مثلاً `0.90`) و به «منفی» فقط احتمال `0.05` بدهد، نباید با اطمینان 90٪ آن را منفی اعلام کنیم. پس برچسب «منفی» می‌شود ولی confidence برابر احتمال calibrated *همان برچسب* (`0.05`) می‌ماند؛ چون `0.05 < tau` است، نظر به‌جای ارسال مستقیم به پشتیبانی به `human_review` می‌رود؛ دقیقاً همان جایی که وقتی قانون و مدل اختلاف دارند باید برود.
- **recall:** منفی 0.841 و مثبت 0.772. neutral ارزیابی نمی‌شود (1 نمونه)، ولی مدل برای 10٪ از ردیف‌های test پیش‌بینی neutral می‌دهد، در حالی که تقریباً هیچ نمونه‌ی neutral در benchmark نیست؛ این اشتباه‌ها در دقت کل حساب شده‌اند.
- **[Drift](12-glossary.md#term-drift) (رانش داده):** برای طول متن، [PSI](12-glossary.md#term-psi) برابر 0.030 است (قاعده‌ی فصل 9: زیر 0.1 یعنی پایدار). [p-value](12-glossary.md#term-p-value) آزمون [KS](12-glossary.md#term-ks-test) برابر 0.00829 است، یعنی از نظر آماری تفاوتی دیده می‌شود. ولی با نمونه‌های بزرگ، تفاوت‌های کوچک هم «معنادار» می‌شوند. پس عدد PSI، که اندازه‌ی تفاوت را می‌سنجد، مهم‌تر است. PSI امتیاز اطمینان val در برابر test هم 0.061 است؛ یعنی توزیع‌ها تقریباً پایدارند. تغییر بزرگ توزیع برچسب‌ها بین fit و test نتیجه‌ی ساختار benchmark (حذف نشت) است نه drift در تولید.
- **[Pruning](12-glossary.md#term-pruning) (هرس):** هر ویژگی سه وزن دارد، یکی برای هر کلاس. ویژگی‌ای که بزرگ‌ترین قدر مطلق وزنش از آستانه کمتر باشد حذف می‌شود، یعنی وزنش صفر می‌شود.
  - شدت حذف را با val انتخاب کردیم: بیشترین pruning که دقت val را بیش از 0.002 کم نکند.
  - آستانه‌ی 0.3 بزرگ‌ترین مقدار از پنج مقدار آزمایش‌شده بود (شاید بیشتر هم می‌شد).
  - با این آستانه 12937 ویژگی از 65536 نگه داشته شد (52599 ویژگی حذف شد) و فایل JSON فقط **379 KB** شد.
  - روی test دقت 0.810 شد، در برابر 0.805 برای مدل کامل (تفاوت در حد نویز).

> **یادآوری: precision و recall در این فصل**
>
> **چیست؟** precision یعنی از نظرهایی که یک روش «منفی» خوانده، چند درصد واقعاً منفی بود. recall یعنی از نظرهای واقعاً منفی، چند درصد را گرفتیم. مثال: اگر 100 نظر منفی داشته باشیم و 80 تا را بگیریم، recall برابر 0.80 است.
>
> **چرا اینجا؟** باید بین قانون دست‌نویس و مدل یکی را انتخاب کنیم، و روی بعضی نظرها این دو جواب متفاوت می‌دهند. انتخاب با سلیقه خطرناک است و باید با عدد انجام شود. precision نشان می‌دهد وقتی روش حرف می‌زند چقدر می‌شود به آن اعتماد کرد.
>
> **چطور؟** روی val در 45 مورد اختلاف، precision قانون 0.378 و precision مدل 0.444 بود. پس مدل می‌ماند. روی test، recall منفی 0.841 است: از 799 نظر منفی حدود 672 تا گرفته شد (672 تقسیم بر 799 می‌شود 0.841). recall مثبت 0.772 است. دام رایج: precision و recall دو سؤال جدا هستند؛ یکی را بدون دیگری گزارش نکن.
>
> برای جزئیات بیشتر: [فصل 1، precision، recall و F1](01-stats-ml-fundamentals.md#precision-recall)
>
> **خودآزمایی:** قانونی که فقط وقتی کلمه‌ی «افتضاح» دیده شود «منفی» می‌گوید، معمولاً precision بالا و recall پایین دارد یا برعکس؟

<details>
<summary dir="rtl">جواب</summary>

<div dir="rtl">

معمولاً precision بالا و recall پایین. وقتی این کلمه هست احتمالاً درست می‌گوید، ولی بسیاری از نظرهای منفی آن را ندارند و از دست می‌روند.

</div>

</details>

> **محدودیت شناخته‌شده:** بیشینه‌ی تفاوت احتمال بین مدل کامل و مدل هرس‌شده روی test برابر **0.0872** بود. دقت تغییر نکرد، ولی `tau` روی احتمال‌های مدل *کامل* انتخاب شد و روی مدل pruned اعمال می‌شود. روش درست‌تر: اول prune کن، بعد calibrate و `tau` را روی همان مدل pruned انتخاب کن. (یک تمرین بزرگ‌تر برای تو.)

</div>

<a id="ts-twin"></a>

<div dir="rtl">

## 5. همتای TypeScript

</div>

<div dir="rtl">

اجزایی که باید دقیقاً با پایتون یکی باشند:

1. normalize.
2. analyzer.
3. **[MurmurHash3](12-glossary.md#term-murmurhash) 32 بیتی** با [seed](12-glossary.md#term-seed) صفر (همان تابع hash که scikit-learn استفاده می‌کند) روی بایت‌های UTF-8 هر ویژگی.
4. `abs(hash) % nFeatures` برای اندیس، و علامت از مثبت یا منفی بودن hash.
5. نرمال‌سازی L2.
6. ضرب وزن‌ها، `beta` و softmax.

normalize و analyzer را قدم‌به‌قدم از پایتون به TypeScript ترجمه کرده‌ایم؛ تنها تکه‌ی تازه MurmurHash است. آن را در حدود 30 خط TS نوشتیم (با `Math.imul` برای ضرب 32 بیتی) و درستی‌اش را *تجربی* سنجیدیم. ریزه‌کاری‌های شیفت بیتی (`<<` و `>>>`) در آن را لازم نیست حفظ کنی؛ فقط باید با نمونه‌های طلایی تست شود. برای این کار 208 نمونه‌ی «طلایی» (golden) داریم: ورودی‌هایی که خروجی درستشان را از پایتون ذخیره کرده‌ایم، شامل نظرهای واقعی test، نمونه‌های دستی با ارقام فارسی و حروف عربی، و رشته‌ی خالی. این نمونه‌ها در TypeScript هم اجرا و با پایتون مقایسه شدند.

</div>

```ts
// TypeScript twin of ch10_pipeline.py: normalize -> hashed n-grams -> linear scores -> softmax -> abstain.
// Run: node code/ch10_score.ts   (Node >= 24; needs outputs/ch10/*.json from the Python script)
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

type Artifact = {
  nFeatures: number; labels: string[]; beta: number; tau: number; ruleWins: boolean;
  negWords: string[]; intercept: number[]; index: number[]; weights: number[][];
};

// ---- 1) normalization (same rules, same order as Python) ----
const CHAR_MAP: Record<string, string> = {
  "\u{064a}": "\u{06cc}", "\u{0649}": "\u{06cc}", "\u{0643}": "\u{06a9}", "\u{200c}": " ", "\u{200d}": " ",
};
const toAsciiDigit = (ch: string): string => {
  const p = "۰۱۲۳۴۵۶۷۸۹".indexOf(ch);
  if (p >= 0) return String(p);
  const a = "٠١٢٣٤٥٦٧٨٩".indexOf(ch);
  return a >= 0 ? String(a) : ch;
};
const JUNK = /[\u{064b}-\u{0652}\u{0640}]/gu;
const NOT_WORD = /[^\u{0621}-\u{063a}\u{0641}-\u{064a}\u{067e}\u{0686}\u{0698}\u{06a9}\u{06af}\u{06cc}0-9a-z ]/gu;

export function normalize(text: string): string {
  // Array.from(string) iterates CODE POINTS, like a Python str. Plain text[i] / text.length count UTF-16
  // code units, so an emoji or any character above U+FFFF would count as two "characters" and the n-grams
  // (and hashes) would differ from Python. All Persian letters are single code units, but the rule is
  // applied everywhere so the twin cannot drift on exotic input.
  let t = Array.from(text).map(toAsciiDigit).join("").toLowerCase();
  t = Array.from(t).map((ch) => CHAR_MAP[ch] ?? ch).join("");
  t = t.replace(JUNK, "").replace(NOT_WORD, " ").replace(/ +/g, " ");
  return t.trim();
}

// ---- 2) features ----
function analyzer(norm: string): string[] {
  const words = norm ? norm.split(" ") : [];
  const feats: string[] = [];
  for (const w of words) {
    const padded = Array.from(` ${w} `); // code points (not UTF-16 units), like Python str indexing
    for (const n of [2, 3, 4]) {
      for (let i = 0; i + n <= padded.length; i++) feats.push("c:" + padded.slice(i, i + n).join(""));
    }
  }
  for (const w of words) feats.push("w:" + w);
  for (let i = 0; i + 1 < words.length; i++) feats.push("w:" + words[i] + " " + words[i + 1]);
  return feats;
}

// ---- 3) MurmurHash3 x86 32-bit, seed 0, returns a SIGNED int32 (what scikit-learn's hasher uses) ----
const encoder = new TextEncoder(); // one shared instance: murmur3 runs once per n-gram, tens of thousands of times

export function murmur3(str: string, seed = 0): number {
  const data = encoder.encode(str);
  let h = seed >>> 0;
  const nblocks = data.length >> 2;
  for (let i = 0; i < nblocks; i++) {
    let k = data[4 * i] | (data[4 * i + 1] << 8) | (data[4 * i + 2] << 16) | (data[4 * i + 3] << 24);
    k = Math.imul(k, 0xcc9e2d51);
    k = (k << 15) | (k >>> 17);
    k = Math.imul(k, 0x1b873593);
    h ^= k;
    h = (h << 13) | (h >>> 19);
    h = (Math.imul(h, 5) + 0xe6546b64) | 0;
  }
  let k1 = 0;
  const tail = nblocks * 4;
  switch (data.length & 3) {
    case 3: k1 ^= data[tail + 2] << 16; // falls through
    case 2: k1 ^= data[tail + 1] << 8; // falls through
    case 1:
      k1 ^= data[tail];
      k1 = Math.imul(k1, 0xcc9e2d51);
      k1 = (k1 << 15) | (k1 >>> 17);
      k1 = Math.imul(k1, 0x1b873593);
      h ^= k1;
  }
  h ^= data.length;
  h ^= h >>> 16;
  h = Math.imul(h, 0x85ebca6b);
  h ^= h >>> 13;
  h = Math.imul(h, 0xc2b2ae35);
  h ^= h >>> 16;
  return h | 0;
}

const NEGATIVE = 0; // index of "negative" in labels (LABELS = [negative, positive, neutral])

export class Router {
  private readonly a: Artifact;
  private readonly rows = new Map<number, number[]>(); // feature index -> weights per class
  constructor(a: Artifact) {
    this.a = a;
    a.index.forEach((idx, r) => this.rows.set(idx, a.weights[r]));
  }

  proba(text: string): number[] {
    const norm = normalize(text);
    const x = new Map<number, number>();
    for (const f of analyzer(norm)) {
      const h = murmur3(f);
      const idx = Math.abs(h) % this.a.nFeatures;       // abs() of the signed hash, like scikit-learn
      x.set(idx, (x.get(idx) ?? 0) + (h >= 0 ? 1 : -1)); // alternate_sign
    }
    let sq = 0;
    for (const v of x.values()) sq += v * v;
    const norm2 = Math.sqrt(sq) || 1;
    const z = this.a.intercept.slice();
    for (const [idx, v] of x) {
      const w = this.rows.get(idx);
      if (w) for (let c = 0; c < z.length; c++) z[c] += (v / norm2) * w[c];
    }
    const s = z.map((v) => v * this.a.beta);
    const m = Math.max(...s);
    const e = s.map((v) => Math.exp(v - m));
    const tot = e.reduce((p, q) => p + q, 0);
    return e.map((v) => v / tot);
  }

  /**
   * Decision for the product: a label, or "human_review" when confidence is below tau.
   * Same policy as `decide()` in ch10_pipeline.py: if ruleWins is on and a negative word is present while
   * the model disagrees, the label becomes "negative" and the confidence is the model's probability of
   * that label. `ruleWins` can be overridden to test the rule path.
   */
  route(text: string, ruleWins: boolean = this.a.ruleWins): { label: string; confidence: number } {
    const p = this.proba(text);
    let best = p.indexOf(Math.max(...p));
    if (ruleWins && best !== NEGATIVE) {
      const norm = normalize(text);
      if (this.a.negWords.some((w) => norm.includes(w))) best = NEGATIVE;
    }
    return p[best] >= this.a.tau
      ? { label: this.a.labels[best], confidence: p[best] }
      : { label: "human_review", confidence: p[best] };
  }
}

type Golden = { text: string; p: number[]; label: string; confidence: number; ruleLabel: string; ruleConfidence: number };

function main(): void {
  const dir = join(dirname(fileURLToPath(import.meta.url)), "..", "outputs", "ch10");
  const artifact: Artifact = JSON.parse(readFileSync(join(dir, "router_model.json"), "utf8"));
  const router = new Router(artifact);
  const tau = artifact.tau;
  const golden: Golden[] = JSON.parse(readFileSync(join(dir, "router_golden.json"), "utf8"));

  let maxDiff = 0;
  let decisionMismatches = 0;
  const same = (a: { label: string; confidence: number }, label: string, conf: number): boolean =>
    a.label === label && Math.abs(a.confidence - conf) < 1e-9;
  for (const g of golden) {
    const p = router.proba(g.text);
    for (let c = 0; c < p.length; c++) maxDiff = Math.max(maxDiff, Math.abs(p[c] - g.p[c]));
    // Python stores the label before the abstain step; apply tau here exactly like route() does.
    const exp = (label: string, conf: number) => (conf >= tau ? label : "human_review");
    if (!same(router.route(g.text), exp(g.label, g.confidence), g.confidence)) decisionMismatches++;
    if (!same(router.route(g.text, true), exp(g.ruleLabel, g.ruleConfidence), g.ruleConfidence)) decisionMismatches++;
  }
  console.log(`samples: ${golden.length}, max |ts - python| = ${maxDiff.toExponential(2)}, decision mismatches (both policies) = ${decisionMismatches}`);
  for (const t of ["محصول عالی بود، ممنون!", "افتضاح بود؛ اصلاً نخرید", "ارسال شد"]) {
    console.log(t, "->", JSON.stringify(router.route(t)));
  }
  if (maxDiff > 1e-9 || decisionMismatches > 0) {
    console.error("PARITY FAILED");
    process.exit(1);
  }
}

// Run the parity test only when this file is the entry point, so other modules can import Router.
const isMain = process.argv[1] !== undefined && fileURLToPath(import.meta.url) === process.argv[1];
if (isMain) main();
```

```text
samples: 208, max |ts - python| = 8.88e-16, decision mismatches (both policies) = 0
محصول عالی بود، ممنون! -> {"label":"positive","confidence":0.998622438612193}
افتضاح بود؛ اصلاً نخرید -> {"label":"negative","confidence":0.9997806838234432}
ارسال شد -> {"label":"negative","confidence":0.7496022794302589}
```

<div dir="rtl">

بیشینه‌ی اختلاف TS و پایتون: **8.88e-16**، یعنی عملاً یکی. تصمیم‌ها هم یکی‌اند (0 اختلاف): برای هر نمونه‌ی golden، برچسب و confidence هر دو سیاست ذخیره شده است، هم سیاست ذخیره‌شده در artifact (`ruleWins = false`) و هم حالتی که rule را به‌زور روشن می‌کنیم؛ پس مسیر rule هم تست می‌شود، حتی وقتی در تولید خاموش است. در 6 نمونه از 208 نمونه rule برچسب را عوض می‌کند. اگر TS این مسیر را نداشت، این تست بلند خطا می‌داد.

سه خط آخر خروجی نشان می‌دهد یک endpoint واقعی چطور تصمیم می‌گیرد. endpoint یعنی نشانیِ سرویس که درخواست می‌گیرد و جواب می‌دهد.

توجه کن نمونه‌ی سوم، یعنی جمله‌ی کوتاه **«ارسال شد»**، با اطمینان 0.75 منفی خوانده شد. چون 0.75 بالاتر از `tau = 0.61` است، به human_review نرفت. این همان ضعف مدل ساده است. احتمالاً جمله‌ی کوتاه و بی‌احساس را شبیه چیزی می‌بیند که در داده بیشتر منفی بوده (حدس ما؛ بخش 6 نشان می‌دهد کدام ویژگی‌ها این تصمیم را ساخته‌اند). قبل از انتشار واقعی، چنین نمونه‌هایی را در یک مجموعه‌ی «موارد مرزی» جمع کن و جداگانه بسنج.

**چرا `Array.from(text)`؟** در پایتون `text[i]` و `len(text)` کاراکتر (code point) می‌شمارند. در جاوااسکریپت `text[i]` و `text.length` واحدهای UTF-16 را می‌شمارند و کاراکتری مثل ایموجی که بالاتر از `U+FFFF` است دو واحد حساب می‌شود. `Array.from(text)` رشته را code point به code point می‌شکند، پس n-gramها و hash آن‌ها مثل پایتون می‌شوند. حروف فارسی تک‌واحدی‌اند و تفاوتی نمی‌بینند؛ ولی نظر کاربر ممکن است ایموجی یا نویسه‌ی نادر داشته باشد و همین قاعده را همه‌جا می‌گذاریم.

یک نکته‌ی کوچک: `tau` را با `round(..., 2)` ذخیره می‌کنیم، چون `np.arange` عددی مثل `0.6100000000000002` می‌دهد که در JSON و گزارش بد به‌نظر می‌رسد. `TextEncoder` هم یک بار بیرون از `murmur3` ساخته می‌شود، چون `murmur3` برای هر n-gram (ده‌ها هزار بار) صدا زده می‌شود. فایل مثل بقیه‌ی فایل‌های Node این کتاب شرط `isMain` دارد: فقط وقتی مستقیم اجرا شود تست را اجرا می‌کند و کلاس `Router` را می‌شود import کرد.

</div>

<a id="explain-one"></a>

<div dir="rtl">

## 6. چرا این جواب؟ توضیح یک نظر

</div>

<div dir="rtl">

`Router.route()` فقط برچسب و confidence برمی‌گرداند (`{ label, confidence }`) و هیچ دلیلی برای تصمیم نمی‌دهد. اگر کارمند پشتیبانی بپرسد «چرا این نظر منفی شد؟» جوابی نداریم. خوشبختانه مدل خطی توضیح‌پذیر است: امتیاز هر کلاس جمع وزن‌دار ویژگی‌هاست، پس سهم هر ویژگی در امتیاز را می‌شود جدا کرد:

</div>

```text
contribution(f) = beta * x_f * w_f,c    (x_f: feature value after L2 normalisation, w_f,c: its weight for class c)
```

<div dir="rtl">

مشکل: بردار hashed ستون‌هایش اسم ندارد؛ از شماره‌ی ستون نمی‌شود به n-gram برگشت. راه‌حل: همان نظر را دوباره normalize و با همان `analyzer` و همان hash (`murmurhash3_32`) به ستون‌ها می‌فرستیم و برای هر ستون یادمان می‌ماند کدام n-gramهای **همین نظر** در آن افتاده‌اند. بعد وزن آن ستون را از `router_model.json` (همان فایلی که سرویس Node می‌خواند) برمی‌داریم. اسکریپت زیر کوچک است و بعد از `ch10_pipeline.py` اجرا می‌شود:

</div>

```python
"""Chapter 10 / part 2: why did the router say that? Top contributing features for ONE review.

Reads the exported artifact (outputs/ch10/router_model.json), so it explains exactly what the Node
service computes. For a linear model the score of class c is  z_c = beta * (b_c + sum_f x_f * w_fc),
where x is the L2-normalised hashed vector. So the contribution of one feature is  beta * x_f * w_fc.
Run (after ch10_pipeline.py): uv run python code/ch10_explain.py
"""
import json
import sys
from collections import defaultdict

import numpy as np
from sklearn.utils import murmurhash3_32

import common
from ch10_text import analyzer, normalize

sys.stdout.reconfigure(encoding="utf-8")
art = json.loads((common.out_dir() / "ch10" / "router_model.json").read_text(encoding="utf-8"))
rows = dict(zip(art["index"], art["weights"]))  # pruned: only these columns have non-zero weights
N, BETA, LABELS, TAU = art["nFeatures"], art["beta"], art["labels"], art["tau"]


def explain(text: str, top: int = 5) -> None:
    norm = normalize(text)
    # Re-hash this review's n-grams: a column index cannot be turned back into text, but we can
    # remember which of THIS review's features landed in which column (collisions share a column).
    value, names = defaultdict(float), defaultdict(list)
    for f in analyzer(norm):
        h = int(murmurhash3_32(f, seed=0, positive=False))
        col = abs(h) % N
        value[col] += 1.0 if h >= 0 else -1.0
        names[col].append(f)
    l2 = np.sqrt(sum(v * v for v in value.values())) or 1.0
    z = np.array(art["intercept"], dtype=float)
    for col, v in value.items():
        if col in rows:
            z += (v / l2) * np.array(rows[col])
    z *= BETA
    p = np.exp(z - z.max())
    p /= p.sum()
    k = int(p.argmax())
    print(f"\nreview: {text!r}\nnormalised: {norm!r}")
    print("probabilities:", {LABELS[i]: round(float(p[i]), 3) for i in range(len(LABELS))},
          "->", LABELS[k] if p[k] >= TAU else "human_review", f"(tau={TAU})")
    contrib = [(BETA * (v / l2) * rows[c][k], c) for c, v in value.items() if c in rows]
    contrib.sort(key=lambda t: -abs(t[0]))
    print(f"top {top} features for '{LABELS[k]}' (contribution = beta * value * weight):")
    for s, c in contrib[:top]:
        print(f"  {s:+.3f}  {' | '.join(repr(n) for n in names[c])}")
    print(f"  intercept contribution: {BETA * art['intercept'][k]:+.3f}")


for review in ["افتضاح بود؛ اصلاً نخرید", "ارسال شد"]:
    explain(review)
```

```text
review: 'افتضاح بود؛ اصلاً نخرید'
normalised: 'افتضاح بود اصلا نخرید'
probabilities: {'negative': 1.0, 'positive': 0.0, 'neutral': 0.0} -> negative (tau=0.61)
top 5 features for 'negative' (contribution = beta * value * weight):
  +0.345  'c:صلا '
  +0.303  'c:فت'
  +0.287  'c:لا '
  +0.269  'c: ن'
  +0.269  'c:د ' | 'c:د '
  intercept contribution: -0.405

review: 'ارسال شد'
normalised: 'ارسال شد'
probabilities: {'negative': 0.75, 'positive': 0.213, 'neutral': 0.037} -> negative (tau=0.61)
top 5 features for 'negative' (contribution = beta * value * weight):
  +0.427  'c:رسا'
  +0.267  'c:شد'
  -0.229  'c:ال'
  +0.226  'c: شد'
  +0.221  'c:د '
  intercept contribution: -0.405
```

<div dir="rtl">

چطور بخوانیمش:

- احتمال‌ها (0.75 برای «ارسال شد») دقیقاً همان‌هایی است که TypeScript چاپ کرد (0.7496)، پس توضیح با همان مدل صادرشده است.
- **«ارسال شد»** با confidence برابر 0.75 منفی خوانده شد. بزرگ‌ترین سهم‌ها از تکه‌ی `رسا` (از «ارسال») و تکه‌های `شد` است، نه از کلمه‌ی منفی. یعنی مدل از شکل نوشتار کوتاه و بی‌احساس به «منفی» می‌رسد. اینکه چرا این تکه‌ها در داده به منفی نزدیک‌اند را بررسی نکرده‌ایم (حدس: پیام‌های مربوط به ارسال و تحویل در نظرهای شکایت زیاد دیده می‌شوند).
- در نظر «افتضاح بود؛ اصلاً نخرید» سهم‌ها از تکه‌هایی مثل `فت` (از «افتضاح») و `صلا` و `لا` (از «اصلا») می‌آیند. یک ستون می‌تواند دو n-gram داشته باشد (یا یک n-gram دو بار): در خروجی `'c:د '` دو بار در یک ستون آمده و سهمش یک بار حساب شده است.
- `intercept contribution` سهم عدد ثابت کلاس است. جمعِ همه‌ی سهم‌های ویژگی‌ها (نه فقط پنج‌تای بالا) به‌علاوه‌ی این عدد برابر امتیاز خام کلاس است (`beta` ضرب در `decision_function`). اینجا منفی است، یعنی پیش از دیدن متن این کلاس کمی عقب است و ویژگی‌های نظر باید آن را جبران کنند. این عدد فقط در مقایسه با عدد ثابت کلاس‌های دیگر معنا دارد، چون softmax با جابه‌جایی یکسان همه‌ی امتیازها عوض نمی‌شود.
- سهم منفی (مثل `c:ال` برابر <bdi>-0.229</bdi>) یعنی آن ویژگی مدل را از کلاس پیش‌بینی‌شده دور می‌کند.

محدودیت‌ها را صادقانه بگوییم: تکه‌های کاراکتری برای آدم خوانا نیستند (`صلا` یعنی چه؟)، پس برای کاربر نهایی بهتر است فقط ویژگی‌های `w:` (کلمه و جفت‌کلمه) را نشان بدهی یا تکه‌ها را به کلمه‌ی اصلی‌شان برگردانی. وزن‌ها بعد از pruning ساخته شده‌اند. این توضیح فقط درباره‌ی کلاس پیش‌بینی‌شده است و علت «چرا نه مثبت؟» را نمی‌گوید. و اگر rule فعال باشد (`ruleWins`)، دلیل واقعی تصمیم خود rule است، نه این فهرست.

</div>

---

<a id="sec-9"></a>

<div dir="rtl">

## چک‌لیست انتشار (چیزهایی که این پروژه رعایت کرد)

</div>

<div dir="rtl">

- normalize واحد در آموزش و سرویس، با تست golden.
- نشت و تکراری شمرده و حذف شد؛ benchmark با hash ثبت شد.
- همه‌ی انتخاب‌ها (C، tau، pruning، rule) با val؛ test فقط یک بار برای گزارش.
- احتمال‌ها calibrate شدند و بعد از آن تصمیم «نمی‌دانم» گرفته شد.
- rule و مدل با precision اندازه‌گیری‌شده مقایسه شدند.
- drift پایه (PSI/KS) اندازه گرفته شد تا بعداً مقایسه کنیم.
- مدل 379 کیلوبایتی با JSON و تست parity.

</div>

<a id="sec-10"></a>

<div dir="rtl">

## اشتباهات رایج

</div>

<div dir="rtl">

1. گزارش دقت روی test **قبل** از حذف نشت (عدد قشنگ ولی دروغ).
2. انتخاب `tau` و calibration روی یک داده‌ی مشترک.
3. بی‌توجهی به اینکه کلاسی (neutral) در benchmark عملاً وجود ندارد و ادعا درباره‌ی آن.
4. نوشتن normalize دو بار با دو قاعده‌ی کمی متفاوت (پایتون در آموزش، TS در سرویس) و نداشتن تست parity.
5. مقایسه‌ی دقت کل بین سه‌کلاسه‌ی val و تقریباً دوکلاسه‌ی test.
6. فراموش‌کردن نسخه‌ی artifact (`version`) و حفظ نکردن hash داده و کد برای بازتولید.

</div>

<a id="sec-11"></a>

<div dir="rtl">

## تمرین‌ها

</div>

<div dir="rtl">

خروجی اجرای واقعی `code/ch10_exercises.py` (همه با val، نه test):

</div>

```text
baseline (chars+words, 2**16)      0.738
E1 words only                      0.728
E1 chars only                      0.733
E2 n_features=2**10              0.693
E2 n_features=2**12              0.725
E2 n_features=2**16              0.738
E3 no normalization                0.740
```

<details>
<summary dir="rtl">کد کامل حل تمرین‌ها (<bdi>code/ch10_exercises.py</bdi>)</summary>

```python
"""Chapter 10 exercise solutions: ablations measured on VAL (never on the frozen test)."""
import sys

import numpy as np
from sklearn.feature_extraction.text import HashingVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score

from ch10_text import analyzer, load_splits

sys.stdout.reconfigure(encoding="utf-8")
fit, val, _, _ = load_splits()


def val_accuracy(texts_fit, texts_val, n_features=2 ** 16, feature_filter=None):
    f = analyzer if feature_filter is None else (lambda s: [x for x in analyzer(s) if feature_filter(x)])
    hv = HashingVectorizer(analyzer=f, n_features=n_features, alternate_sign=True, norm="l2", lowercase=False)
    m = LogisticRegression(C=3, max_iter=2000).fit(hv.transform(texts_fit), fit.label)
    return accuracy_score(val.label, m.predict(hv.transform(texts_val)))


print("baseline (chars+words, 2**16)      %.3f" % val_accuracy(fit.norm, val.norm))
# Exercise 1: which part of the feature set matters?
print("E1 words only                      %.3f" % val_accuracy(fit.norm, val.norm, feature_filter=lambda x: x[0] == "w"))
print("E1 chars only                      %.3f" % val_accuracy(fit.norm, val.norm, feature_filter=lambda x: x[0] == "c"))
# Exercise 2: how many buckets can we afford?
for nf in (2 ** 10, 2 ** 12, 2 ** 16):
    print(f"E2 n_features=2**{int(np.log2(nf)):<2}              %.3f" % val_accuracy(fit.norm, val.norm, n_features=nf))
# Exercise 3: is normalization worth it? (feed raw lowercase text to the same analyzer)
print("E3 no normalization                %.3f" % val_accuracy(fit.text.str.lower(), val.text.str.lower()))
```

</details>

<div dir="rtl">

**تمرین 1.** فقط ویژگی‌های کلمه (`w:`) یا فقط char (`c:`) استفاده کن. کدام مهم‌تر است؟

<details>
<summary dir="rtl">حل</summary>

با فیلتر کردن خروجی `analyzer` بر اساس پیشوند. نتیجه: فقط کلمه 0.728، فقط char 0.733، هر دو 0.738. هیچ‌کدام تنها فاصله‌ی چشمگیر ندارد و ترکیب کمی بهتر است. خطای استاندارد دقت روی val (5601 نمونه) حدود 0.6 درصد است (`sqrt(0.74 × 0.26 / 5601) ≈ 0.006`)، پس این تفاوت‌ها کوچک‌اند و نباید زیاد تفسیر شوند.

</details>

**تمرین 2.** تعداد سطل‌ها را از `2**16` به `2**12` و `2**10` کم کن. چقدر دقت از دست می‌دهیم؟

<details>
<summary dir="rtl">حل</summary>

با 3 اندازه‌ی مختلف دقت val این شد:

- `2**10`: دقت 0.693.
- `2**12`: دقت 0.725.
- `2**16`: دقت 0.738.

سطل کمتر یعنی collision بیشتر و دقت کمتر. به همین دلیل `2**16` را انتخاب کردیم؛ بیشتر از آن هزینه‌ی ذخیره و export بیشتر دارد.

</details>

**تمرین 3.** اگر normalize را برداری (فقط حروف کوچک لاتین) چه می‌شود؟

<details>
<summary dir="rtl">حل</summary>

دقت val برابر 0.740 شد، در برابر 0.738 با normalize؛ یعنی اینجا **اثر قابل‌اندازه‌گیری نداشت** (در حد نویز). صادقانه بگوییم: normalize در این داده‌ی خاص سودی ندارد. دلیل نگه‌داشتنش پایداری است: داده‌ی [production](12-glossary.md#term-production) ممکن است املای عربی بیشتری داشته باشد، و بدون normalize این تغییر به یکی از خطاهای بی‌صدای drift تبدیل می‌شود. تصمیم را با اندازه‌گیری روی داده‌ی خودت بگیر و ادعای «حتماً کمک می‌کند» نکن.

</details>

**تمرین 4 (فکری).** چرا 654 نظر test را حذف کردیم و چرا از 175 نظر neutral فقط 1 ماند؟ این به ما درباره‌ی مجموعه‌داده چه می‌گوید؟

<details>
<summary dir="rtl">حل</summary>

آن نظرها بعد از normalize عیناً در train بودند. نگه‌داشتنشان یعنی امتحانِ حافظه‌ی مدل، نه یادگیری آن. تقریباً همه‌ی neutral‌های test تکرار train بودند، که نشان می‌دهد neutral در این مجموعه‌داده احتمالاً حاوی عبارت‌های کوتاه و پرتکرار است (و شاید فرایند ساخت مجموعه‌داده test را از همان توزیع نمونه‌گیری کرده). نتیجه‌ی عملی: در گزارش بنویس neutral ارزیابی‌نشده است و اگر برایت مهم است، داده‌ی neutral جدید و مستقل جمع کن.

</details>

</div>

<a id="sec-12"></a>

<div dir="rtl">

## منابع

</div>

<div dir="rtl">

- scikit-learn: [CalibratedClassifierCV](https://scikit-learn.org/stable/modules/generated/sklearn.calibration.CalibratedClassifierCV.html) (گزینه‌ی `temperature`، افزوده‌شده در 1.8)، [FrozenEstimator](https://scikit-learn.org/stable/modules/generated/sklearn.frozen.FrozenEstimator.html)، [HashingVectorizer](https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.HashingVectorizer.html)، [FeatureHasher](https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.FeatureHasher.html)، [murmurhash3_32](https://scikit-learn.org/stable/modules/generated/sklearn.utils.murmurhash3_32.html)، [LogisticRegression](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LogisticRegression.html)، [Probability calibration](https://scikit-learn.org/stable/modules/calibration.html) (نسخه‌ی 1.9.1)
- SciPy: [`ks_2samp`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.ks_2samp.html)
- MurmurHash: [توضیح الگوریتم](https://en.wikipedia.org/wiki/MurmurHash)
- Node.js: [Running TypeScript natively](https://nodejs.org/api/typescript.html)
- داده: [Digikala/SnappFood comments sentiment (hezarai)](https://huggingface.co/datasets/hezarai/sentiment-dksf): مجوز در صفحه ذکر نشده؛ فقط استفاده‌ی آموزشی

</div>

<!-- nav-footer -->
---

<div dir="rtl">

قبلی: [فصل 9: چرخه‌ی عمر مدل در production](09-model-lifecycle.md) · [فهرست دوره](README.md) · بعدی: [پروژه‌ی واقعی: سرویس triage برای نظرهای مشتریان](project/README.md)

<sub>[یادستان](https://yaadestan.com) — <bdi>https://yaadestan.com</bdi></sub>

</div>
<!-- /nav-footer -->

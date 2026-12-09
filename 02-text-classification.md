<a id="top"></a>

<div dir="rtl">

# فصل 2: طبقه‌بندی متن فارسی با n-gramهای هش‌شده و یک مدل خطی

</div>

<div dir="rtl">

**هدف این فصل:** یک [classifier](12-glossary.md#term-classifier) کوچک و سریع برای متن فارسی بسازیم. classifier مدلی است که برای هر ورودی، یک [برچسب](12-glossary.md#term-label) (label) را از میان چند گزینه‌ی ثابت انتخاب می‌کند. مدل ما عنوان خبرها را در دسته‌هایی مثل «ورزش» و «اقتصاد» قرار می‌دهد، چند مگابایت بیشتر جا نمی‌گیرد، توضیح‌پذیر است و مهم‌تر از همه **می‌داند کجا نمی‌داند**: وقتی مطمئن نیست جواب نمی‌دهد و کار را به آدم می‌سپارد. به این رفتار «کنار گذاشتن پاسخ» یا همان [abstain](12-glossary.md#term-abstain) می‌گوییم.

در پایان این فصل می‌توانی:

- متن را با [`HashingVectorizer`](12-glossary.md#term-hashingvectorizer) به بردار (فهرستی از عددها) تبدیل کنی، بدون [vocabulary](12-glossary.md#term-vocabulary) (فهرست ثابتی از [n-gramها](12-glossary.md#term-ngram)) و بدون ذخیره‌ی هیچ چیزی،
- با [`SGDClassifier`](12-glossary.md#term-sgd) و `LogisticRegression` مدل بسازی و دلیل انتخاب هرکدام را بدانی،
- متن فارسی را درست [normalize](12-glossary.md#term-normalization) کنی و اثرش را اندازه بگیری،
- [آستانه](12-glossary.md#term-threshold)‌ی تصمیم (`threshold`) را روی داده‌ی [validation](12-glossary.md#term-train-val-test) (بخشی از داده که برای تنظیم مدل کنار می‌گذاریم) انتخاب کنی و یک ناحیه‌ی «نامطمئن» بسازی،
- [نشت داده](12-glossary.md#term-leakage) (leakage) را در داده‌های واقعی پیدا کنی،
- بین یک قانون دستی و مدل، با [precision](12-glossary.md#term-precision) اندازه‌گیری‌شده تصمیم بگیری.

پیش‌نیاز: [فصل 1](01-stats-ml-fundamentals.md) ([n-gram](01-stats-ml-fundamentals.md#ngram)، [ZWNJ](01-stats-ml-fundamentals.md#zwnj)، [train/validation/test](01-stats-ml-fundamentals.md#train-val-test)، [precision و recall](01-stats-ml-fundamentals.md#precision-recall)). هر مفهومی که اینجا لازم است، سر جای خودش دوباره کوتاه توضیح داده می‌شود.

</div>

<!-- data-box: pn-summary,dksf-sentiment,sms-spam -->

<div dir="rtl">

**داده‌ها.** دانلود و بررسی [SHA-256](12-glossary.md#term-sha-256) با یک دستور انجام می‌شود (اسکریپت‌ها خودشان هم در صورت نبودن داده آن را می‌گیرند). جزئیات هر مجموعه‌داده:

</div>

| `pn-summary` | PnSummary (Persian news with categories) (fa) |
|---|---|
| Source page | <https://huggingface.co/datasets/HooshvareLab/pn_summary> |
| Direct file URL | <https://huggingface.co/datasets/HooshvareLab/pn_summary/resolve/main/data/pn_summary.zip> |
| Licence | MIT (per Hugging Face card metadata) - <https://huggingface.co/datasets/HooshvareLab/pn_summary> |
| Size | 89.6 MB download, 350.1 MB on disk |
| Command | `uv run python code/get_data.py pn-summary` |
| Manual download | save as `data/pn-summary/pn_summary.zip`; then unzip it inside `data/pn-summary/` and delete the zip, so that these files exist: `pn_summary/dev.csv`, `pn_summary/train.csv`, `pn_summary/test.csv` |
| Offline copy | none (the licence does not clearly allow redistribution, so the data is only downloaded) |

| `dksf-sentiment` | Digikala/SnappFood comments sentiment (hezarai/sentiment-dksf) (fa) |
|---|---|
| Source page | <https://huggingface.co/datasets/hezarai/sentiment-dksf> |
| Direct file URL | <https://huggingface.co/datasets/hezarai/sentiment-dksf/resolve/main/data/train-00000-of-00001.parquet><br><https://huggingface.co/datasets/hezarai/sentiment-dksf/resolve/main/data/test-00000-of-00001.parquet> |
| Licence | Not stated on the dataset card - <https://huggingface.co/datasets/hezarai/sentiment-dksf> |
| Size | 3.7 MB download, 3.7 MB on disk |
| Command | `uv run python code/get_data.py dksf-sentiment` |
| Manual download | save as `data/dksf-sentiment/train.parquet`<br>save as `data/dksf-sentiment/test.parquet` |
| Offline copy | none (the licence does not clearly allow redistribution, so the data is only downloaded) |

| `sms-spam` | SMS Spam Collection (en) |
|---|---|
| Source page | <https://archive.ics.uci.edu/dataset/228/sms+spam+collection> |
| Direct file URL | <https://archive.ics.uci.edu/static/public/228/sms+spam+collection.zip> |
| Licence | CC BY 4.0 - <https://creativecommons.org/licenses/by/4.0/> |
| Size | 203.4 KB download, 483.8 KB on disk |
| Command | `uv run python code/get_data.py sms-spam` |
| Manual download | save as `data/sms-spam/sms+spam+collection.zip`; then unzip it inside `data/sms-spam/` and delete the zip, so that these files exist: `SMSSpamCollection`, `readme` |
| Offline copy | `datasets/sms-spam/` is tracked in git (the licence allows redistribution), so the scripts also work offline |

<div dir="rtl">

اگر دانلود خودکار جواب نداد (فیلتر، proxy، آفلاین)، فایل‌ها را با مرورگر از «Direct file URL» بگیر و دقیقاً در مسیر `data/<name>/` بگذار (اگر فایل zip است، آن را داخل همان پوشه باز کن)؛ بعد `uv run python code/get_data.py --verify` را اجرا کن تا هش فایل‌ها چک شود. نسخه‌ی آفلاین مجموعه‌داده‌هایی که مجوزشان اجازه می‌دهد در پوشه‌ی `datasets/` هست و اسکریپت‌ها در نبود `data/` خودکار از آن استفاده می‌کنند.

</div>

<!-- /data-box -->

<div dir="rtl">

سه مجموعه‌داده داریم. **داده‌ی اصلی** عنوان خبرهای فارسی است (PnSummary). دومی نظرهای فارسی دیجی‌کالا و اسنپ‌فود است که یک دام مهم درباره‌ی [split](12-glossary.md#term-split) رسمی را نشان می‌دهد. مثال انگلیسی SMS [Spam](12-glossary.md#term-spam-ham) برای بخش‌هایی است که دو کلاس دارند: precision و [recall](12-glossary.md#term-recall)، [class imbalance](12-glossary.md#term-class-imbalance) و مقایسه‌ی قانون با مدل.

</div>

<a id="char-ngrams"></a>

<a id="text-to-numbers"></a>

<div dir="rtl">

## 1. شهود: متن چطور عدد می‌شود؟

</div>

<div dir="rtl">

مدل‌های یادگیری ماشین با عدد کار می‌کنند، نه با رشته. پس باید هر متن را به یک بردار (فهرستی از عددها) تبدیل کنیم. ساده‌ترین راه این است:

1. **n-gram**: تکه‌های پشت‌سرهم از متن. word n-gram یعنی چند کلمه‌ی پشت‌سرهم: از «اخبار ورزشی امروز» دو تکه‌ی دوکلمه‌ای می‌گیریم: «اخبار ورزشی» و «ورزشی امروز». [char n-gram](12-glossary.md#term-char-ngram) یعنی چند حرف پشت‌سرهم: برای «کتاب»، سه‌حرفی‌ها «کتا» و «تاب» هستند.
2. هر n-gram یک **[ویژگی](12-glossary.md#term-feature)** (feature) است و مقدارش می‌گوید آن تکه چند بار در متن آمده است.

یک نکته‌ی مهم درباره‌ی شکل این بردار: مدل اصلی این فصل برای هر نوع n-gram، <bdi>`2**18`</bdi> یعنی 262144 خانه دارد (`**` در Python یعنی توان). ولی یک عنوان خبری کوتاه فقط چند ده n-gram دارد. مثلاً عنوانی با 40 n-gram در بردار 262144 خانه‌ای حداکثر 40 خانه‌ی غیرصفر دارد و بقیه‌ی خانه‌ها صفرند.

چنین بردار یا ماتریسی را [sparse](12-glossary.md#term-sparse) (تُنُک) می‌نامند. [scikit-learn](12-glossary.md#term-scikit-learn) به‌جای ذخیره‌ی صدها هزار صفر، فقط جای خانه‌های غیرصفر و مقدارشان را نگه می‌دارد.

چرا char n-gram؟ چون چند مشکل فارسی را همزمان کم می‌کند. «کتاب»، «کتاب‌ها» و «کتابی» یک ریشه دارند ولی به‌عنوان کلمه سه رشته‌ی متفاوت‌اند؛ char n-gram همان تکه‌های مشترک را می‌بیند. غلط املایی کوچک هم فقط چند تکه را عوض می‌کند، نه کل کلمه را.

برای اینکه تکه‌های ابتدا و انتهای کلمه هم مشخص باشند، از `analyzer="char_wb"` استفاده می‌کنیم. `wb` یعنی word boundary (مرز کلمه): دور هر کلمه یک فاصله می‌گذارد و n-gramها را جدا برای هر کلمه می‌سازد (از روی مرز دو کلمه رد نمی‌شود). در خروجی پایین فاصله را با `_` نشان داده‌ایم.

</div>

![پنجره‌ی سه‌حرفی روی «کتاب»؛ هر بار یک حرف جلو می‌رود و چهار تکه ساخته می‌شود](figures/ch02_ngram_window_anim.svg)

![مسیر متن تا احتمال: نرمال‌سازی، n-gram، hashing، مدل خطی، threshold](figures/ch02_pipeline.svg)

<div dir="rtl">

برای اندازه‌گیری شباهت دو مجموعه از n-gram، از **[Jaccard](12-glossary.md#term-jaccard)** استفاده می‌کنیم: تعداد تکه‌های مشترک تقسیم بر تعداد کل تکه‌های متفاوت. عدد 1 یعنی مجموعه‌ها یکسان‌اند و 0 یعنی هیچ اشتراکی ندارند.

مثال: دو مجموعه هرکدام چهار تکه دارند و دو تکه‌شان مشترک است. تعداد کل تکه‌های متفاوت 6 است، چون دو تکه‌ی مشترک را فقط یک بار می‌شماریم:

</div>

```text
common = 2
all    = 4 + 4 - 2 = 6
Jaccard = 2 / 6 = 0.33
```

![تکه‌های سه‌حرفی «کتاب»، «کتاب‌ها»، «کتابی» و «دفتر» و شباهت Jaccard هرکدام با «کتاب»](figures/ch02_ngram_overlap.svg)

<div dir="rtl">

یعنی حدود یک‌سوم تکه‌ها بین دو مجموعه مشترک است.

قطعه‌ی کد زیر این ایده‌ها را روی «کتاب» نشان می‌دهد. `CountVectorizer` ابزار scikit-learn برای شمردن n-gramهاست. اینجا فقط برای فهرست‌کردن آن‌ها استفاده شده و `ngram_range=(3, 3)` یعنی فقط سه‌حرفی‌ها. `ch02_common` فایل کمکی مشترک فصل است که در بخش 2 کامل می‌بینی.

کد سه چیز دیگر هم نشان می‌دهد که در ادامه لازم می‌شوند:

- رفتار [نیم‌فاصله](12-glossary.md#term-zwnj) (ZWNJ)،
- فرق کیبورد عربی و فارسی،
- محاسبه‌ی دستی شماره‌ی ستون ([bucket](12-glossary.md#term-bucket)) در [hashing trick](12-glossary.md#term-hashing-trick).

</div>

```python
"""Chapter 02 / part A: char n-grams, ZWNJ, the hashing trick and the sigmoid, on tiny Persian examples."""
import math

from sklearn.feature_extraction.text import CountVectorizer, HashingVectorizer
from sklearn.utils import murmurhash3_32

# ch02_common.py is the shared helper file of this chapter (shown in section 2).
from ch02_common import ZWNJ, normalize_fa, to_arabic_keyboard


def char_grams(text: str, n: int = 3) -> list[str]:
    """The char_wb n-grams of one text (each word is padded with one space on both sides).

    CountVectorizer counts n-grams; here we only use it to list them.
    """
    cv = CountVectorizer(analyzer="char_wb", ngram_range=(n, n), lowercase=False)
    cv.fit([text])
    return sorted(cv.get_feature_names_out())


def jaccard(a: set, b: set) -> float:
    """Share of n-grams that two texts have in common: |A and B| / |A or B|."""
    return len(a & b) / len(a | b)  # a & b = items in both sets, a | b = items in either


# 1) The 3-grams of one word. The spaces are the "word boundary" markers of char_wb.
print("3-grams of 'کتاب':", [g.replace(" ", "_") for g in char_grams("کتاب")])

# 2) Why char n-grams help: related forms of one word share many pieces.
pairs = [("کتاب", "کتاب" + ZWNJ + "ها"), ("کتاب", "کتابی"), ("کتاب", "دفتر")]
print("\nJaccard overlap of 3-gram sets (1 = identical, 0 = nothing shared):")
for a, b in pairs:
    print(f"  {a} vs {b}: {jaccard(set(char_grams(a)), set(char_grams(b))):.2f}")

# 3) ZWNJ and spelling variants: same word, different bytes.
word = "می" + ZWNJ + "خواهم"
print("\nsplit() keeps the word whole:", word.split())
# token_pattern is a regular expression: \w+ means "a run of letters or digits"
vec_words = CountVectorizer(analyzer="word", token_pattern=r"(?u)\b\w+\b").fit([word])
print("regex \\w+ cuts it at the ZWNJ:", list(vec_words.get_feature_names_out()))
print("after normalize_fa:", repr(normalize_fa(word)))

arabic = to_arabic_keyboard("کتاب فارسی")
print("\nsame text, Arabic keyboard:", len("کتاب فارسی"), "chars each, equal?", arabic == "کتاب فارسی")
raw_overlap = jaccard(set(char_grams("کتاب فارسی")), set(char_grams(arabic)))
norm_overlap = jaccard(set(char_grams("کتاب فارسی")), set(char_grams(normalize_fa(arabic))))
print(f"3-gram Jaccard without normalization: {raw_overlap:.2f}, with normalization: {norm_overlap:.2f}")

# 4) The hashing trick: bucket = |murmurhash3_32(gram)| mod n_features. No vocabulary needed.
n_features = 2**10
hv = HashingVectorizer(analyzer="char_wb", ngram_range=(3, 3), n_features=n_features,
                       alternate_sign=False, norm=None)
row = hv.transform(["کتاب"])
buckets_sklearn = sorted(int(i) for i in row.indices)  # the columns that hold a non-zero value
# murmurhash3_32 is the hash function scikit-learn uses; it can return a negative number, hence abs()
buckets_manual = sorted(abs(murmurhash3_32(g, seed=0, positive=False)) % n_features for g in char_grams("کتاب"))
print("\nbuckets chosen by sklearn:", buckets_sklearn)
print("buckets computed by hand :", buckets_manual, "| equal:", buckets_sklearn == buckets_manual)

# 5) The model: score = bias + sum of weights of the present n-grams; sigmoid turns it into a probability.
for score in (-4, -1, 0, 1, 4):
    print(f"score {score:+d} -> probability {1 / (1 + math.exp(-score)):.3f}")
```

<div dir="rtl">

اجرا:

</div>

```bash
uv run python code/ch02_a_ngram_basics.py
```

<div dir="rtl">

خروجی واقعی (ترتیب حرف‌ها در ترمینال ممکن است برعکس دیده شود، ولی ترتیب منطقی همان است که نوشته شده):

</div>

```text
3-grams of 'کتاب': ['_کت', 'اب_', 'تاب', 'کتا']

Jaccard overlap of 3-gram sets (1 = identical, 0 = nothing shared):
  کتاب vs کتاب‌ها: 0.38
  کتاب vs کتابی: 0.50
  کتاب vs دفتر: 0.00

split() keeps the word whole: ['می\u200cخواهم']
regex \w+ cuts it at the ZWNJ: ['خواهم', 'می']
after normalize_fa: 'می خواهم'

same text, Arabic keyboard: 10 chars each, equal? False
3-gram Jaccard without normalization: 0.38, with normalization: 1.00

buckets chosen by sklearn: [274, 331, 836, 1003]
buckets computed by hand : [274, 331, 836, 1003] | equal: True
score -4 -> probability 0.018
score -1 -> probability 0.269
score +0 -> probability 0.500
score +1 -> probability 0.731
score +4 -> probability 0.982
```

<div dir="rtl">

### خواندن خروجی

- «کتاب» چهار تکه‌ی سه‌حرفی دارد: `_کت` و `اب_` تکه‌های مرزی‌اند و `کتا` و `تاب` تکه‌های داخلی.
- «کتاب» و «کتاب‌ها» با Jaccard برابر 0.38 و «کتاب» و «کتابی» با 0.50 شباهت دارند، ولی «کتاب» و «دفتر» هیچ تکه‌ی مشترکی ندارند (0.00). در سطح کلمه، هر سه جفت کاملاً متفاوت دیده می‌شدند.
- نیم‌فاصله (ZWNJ، یعنی نویسه‌ی نامرئی U+200C که بین دو بخش یک کلمه می‌آید): `split()` کلمه‌ی `می‌خواهم` را یکی نگه می‌دارد ولی عبارت منظم `\w+` آن را سر نیم‌فاصله می‌شکند. پس رفتار [tokenizer](12-glossary.md#term-tokenize) به انتخاب ما بستگی دارد و باید ثابت باشد.
- کیبورد عربی: اگر کسی «کتاب فارسی» را با کیبورد عربی بنویسد، به چشم همان است ولی نویسه‌ها فرق دارند و Jaccard از 1.00 به 0.38 می‌افتد. بعد از normalization دوباره 1.00 می‌شود. تابع normalize را در بخش 2 می‌نویسیم.
- **hashing trick:** هر n-gram با یک تابع hash به شماره‌ی یک خانه (bucket) تبدیل می‌شود، بدون اینکه فهرست n-gramها را ذخیره کنیم. در خروجی دیدی که bucketهای `HashingVectorizer` با محاسبه‌ی دستی دقیقاً یکی بود. گام‌های محاسبه را درست بعد از این فهرست می‌بینی.

</div>

![هر تکه با hash به شماره‌ی یک خانه می‌رود؛ بردار 262144 خانه‌ای فقط چند خانه‌ی غیرصفر دارد و با خانه‌های کمتر برخورد بیشتر می‌شود](figures/ch02_hashing.svg)

<div dir="rtl">

**hashing trick قدم‌به‌قدم.** روش معمول این است که برای هر n-gram یک ستون در یک vocabulary (فهرست ثابت n-gramها) بسازند. این فهرست باید ذخیره شود و با داده‌ی تازه بزرگ‌تر می‌شود. hashing trick این فهرست را حذف می‌کند:

1. هر n-gram را به یک **تابع [hash](12-glossary.md#term-hash)** می‌دهیم. تابع hash هر رشته را به یک عدد صحیح تبدیل می‌کند و ورودی یکسان همیشه همان عدد را می‌دهد. scikit-learn از تابع [`murmurhash3_32`](12-glossary.md#term-murmurhash) استفاده می‌کند. این تابع ممکن است عدد منفی بدهد، برای همین `abs` می‌گیریم.
2. باقی‌مانده‌ی آن عدد بر `n_features` را حساب می‌کنیم (`%` در Python یعنی باقی‌مانده‌ی تقسیم). نتیجه عددی بین 0 و `n_features - 1` است. این عدد شماره‌ی ستون است و **bucket** نام دارد.

مثال با `n_features = 1024` برای n-gramهای «کتاب» (`_` نشان‌دهنده‌ی فاصله است):

</div>

```text
bucket = abs(murmurhash3_32(gram)) % n_features

_کت  ->  331
کتا  ->  1003
تاب  ->  274
اب_  ->  836
```

<div dir="rtl">

این چهار عدد همان `[274, 331, 836, 1003]` است که `HashingVectorizer` در خروجی بالا انتخاب کرد. پارامترهای `alternate_sign` و `norm` را در بخش 2 توضیح می‌دهیم. `norm=None` یعنی مقدارها را همان‌طور که شمرده شده‌اند نگه دار.

ابزار scikit-learn برای این کار `HashingVectorizer` است. در برابرش `CountVectorizer` قرار دارد که vocabulary می‌سازد و می‌شمارد.

مزیت: vocabulary نداریم، حافظه ثابت است و بدون fit کردن روی داده‌ی جدید هم کار می‌کند.

هزینه: دو n-gram مختلف ممکن است در یک bucket بیفتند (**[collision](12-glossary.md#term-collision)**). همچنین از روی bucket نمی‌شود n-gram را برگرداند. اگر `n_features` به‌اندازه‌ی کافی بزرگ باشد، collision تقریباً اثری روی دقت ندارد. اگر خیلی کوچک باشد، دقت افت می‌کند؛ تمرین 1 این را اندازه می‌گیرد.

<a id="linear-model"></a>

### مدل خطی و sigmoid

[مدل خطی](12-glossary.md#term-linear-model) برای هر bucket یک **وزن** ([weight](12-glossary.md#term-weight)) یاد می‌گیرد. وزن مثبت یعنی «وجود این تکه از متن، احتمال این کلاس را بالا می‌برد». مثلاً برای کلاس «ورزش» انتظار داریم تکه‌هایی مثل «فوتبال» وزن مثبت بگیرند و تکه‌هایی مثل «بودجه» وزن منفی.

برای یک عنوان، امتیاز (score) را این‌طور می‌سازیم: وزن bucketهایی را که در عنوان حاضرند جمع می‌کنیم و یک عدد ثابت `b` به آن اضافه می‌کنیم. به `b` می‌گویند bias؛ نمره‌ی شروع وقتی هیچ n-gramی حاضر نباشد. بعد امتیاز را به احتمال تبدیل می‌کنیم. مدلی که این کار را می‌کند **[logistic regression](12-glossary.md#term-logistic-regression)** نام دارد، با اینکه برای دسته‌بندی است و نه پیش‌بینی یک عدد. در فرمول زیر `xi` مقدار i‌امین bucket در بردار عنوان و `wi` وزن آن است:

</div>

```text
score = b + w1*x1 + w2*x2 + ...
P(class) = 1 / (1 + exp(-score))
```

<div dir="rtl">

تابع `1 / (1 + exp(-score))` را **[sigmoid](12-glossary.md#term-sigmoid)** می‌نامند (توضیح کامل‌تر در [فصل 1](01-stats-ml-fundamentals.md#sigmoid)). امتیاز بزرگ مثبت را به احتمال نزدیک 1 و امتیاز بزرگ منفی را به احتمال نزدیک 0 تبدیل می‌کند؛ پنج خط آخر خروجی همین را نشان می‌دهد. امتیاز فقط جمع وزن‌هاست، پس مدل **توضیح‌پذیر** است و کل مدل فقط یک [آرایه](12-glossary.md#term-array) از وزن‌هاست.

**یک مثال با عدد.** فرض کن مدل «ورزش یا نه» فقط سه وزن دارد (این وزن‌ها برای نشان دادن محاسبه ساخته شده‌اند، نه خروجی واقعی مدل). برای ساده‌شدن، «تکه» را همان کلمه گرفته‌ایم: bias برابر `-3.0`، وزن تکه‌ی «فوتبال» برابر `+2.5`، وزن «لیگ» برابر `+1.5` و وزن «بودجه» برابر `-1.8`. سه عنوان را امتیاز می‌دهیم. هر تکه‌ای که در عنوان نیست، در جمع نمی‌آید:

</div>

```text
title                  score                          P(sport) = 1 / (1 + exp(-score))
"فوتبال لیگ"            -3.0 + 2.5 + 1.5  =  +1.0     0.731
"بودجه فوتبال"          -3.0 + 2.5 - 1.8  =  -2.3     0.091
"امروز هوا خوب است"      -3.0 (no known piece)  = -3.0   0.047
```

<div dir="rtl">

دو چیز را ببین. اول، bias منفی یعنی مدل بدون شاهد «ورزش» نمی‌گوید: عنوان بی‌ربط 0.047 می‌گیرد. دوم، کلمه‌ی «بودجه» با وزن منفی اثر «فوتبال» را خنثی می‌کند، پس عنوان دوم با اینکه کلمه‌ی ورزشی دارد فقط 0.091 می‌گیرد. در مدل واقعی همین جمع روی چند ده n-gram انجام می‌شود، با 262144 وزن برای هر کلاس. **کاربرد واقعی:** چون امتیاز فقط یک جمع است، می‌توانی وزن‌های بزرگ مثبت و منفی را بخوانی و بفهمی مدل بر چه چیزی تکیه کرده است. با hashing این کار سخت‌تر است (هر bucket چند n-gram را قاطی کرده)، که در بخش 5 با پرسیدن جمله‌های کوتاه از مدل دورش می‌زنیم. برای توضیح دقیق یک پیش‌بینی هم در بخش 6.1 n-gramهای پیام را دوباره هش می‌کنیم.

**خودآزمایی:** طبق خروجی قطعه‌ی بالا، امتیاز 0 و امتیاز 4+ چه احتمالی می‌دهند؟ و چرا امتیاز خیلی بزرگ هرگز احتمال بیش از 1 نمی‌دهد؟

</div>

<details>
<summary dir="rtl">جواب</summary>

<div dir="rtl">

امتیاز 0 احتمال 0.500 و امتیاز 4+ احتمال 0.982 می‌دهد. sigmoid هر عدد دلخواه را بین 0 و 1 فشرده می‌کند، پس امتیاز بزرگ فقط به 1 نزدیک‌تر می‌شود و از آن رد نمی‌شود.

</div>

</details>

<div dir="rtl">

وقتی بیش از دو کلاس داریم (مثل 10 دسته‌ی خبری)، دو راه رایج هست و دو ابزار پایین هرکدام یکی را می‌رود:

- **multinomial (softmax):** مدل برای هر کلاس یک نمره می‌سازد و [softmax](12-glossary.md#term-softmax) ([فصل 1](01-stats-ml-fundamentals.md#sigmoid)) همه‌ی نمره‌ها را یک‌جا به احتمال‌هایی با جمع 1 تبدیل می‌کند. `LogisticRegression` در scikit-learn 1.9.1 چندکلاسه را همین‌طور حل می‌کند (روی داده‌ی کوچک بررسی کردیم: `predict_proba` برابر softmax نمره‌هاست).
- **[one-vs-rest](12-glossary.md#term-one-vs-rest):** به ازای هر کلاس یک مدل مستقل «این کلاس یا بقیه» می‌آموزیم و بالاترین امتیاز برنده است. `SGDClassifier` این‌طور کار می‌کند.

دو ابزار برای آموزش این مدل داریم؛ هر دو همان مدل خطی را می‌آموزند، فقط روش پیدا کردن وزن‌ها فرق دارد:

**`LogisticRegression`**: وزن‌ها را با یک الگوریتم تکراری (iterative) به نام [`lbfgs`](12-glossary.md#term-lbfgs) پیدا می‌کند. در هر گام همه‌ی داده‌ها را یک‌جا نگاه می‌کند و وزن‌ها را بهتر می‌کند تا تغییر کمتر از حد `tol` شود یا به `max_iter` برسد (اگر زودتر تمام شود، `ConvergenceWarning` می‌گیری و باید `max_iter` را بالا ببری). چون شکل خطای این مدل شبیه یک کاسه‌ی ساده با یک کفِ یکتا است (به اصطلاح محدب یا convex است)، همیشه به همان بهترین جواب یکتا می‌رسد. برای داده‌ی کوچک و متوسط عالی است.

**`SGDClassifier`**: همان مدل logistic regression را با روش دیگری می‌آموزد. این‌طور ساخته می‌شود:

</div>

```python
SGDClassifier(loss="log_loss")
```

<div dir="rtl">

آرگومان `loss="log_loss"` یعنی تابع زیان (loss) همان معیار logistic regression باشد. loss معیاری است که خطای مدل روی داده‌ی آموزش را اندازه می‌گیرد و آموزش می‌کوشد آن را کم کند.

روش آموزش stochastic [gradient descent](12-glossary.md#term-gradient-descent) است: به‌جای مرور کل داده در هر گام، داده را تکه‌تکه می‌بیند و بعد از هر تکه وزن‌ها را کمی اصلاح می‌کند. برای داده‌ی بزرگ خیلی سریع‌تر و کم‌حافظه‌تر است و با `partial_fit` یادگیری تدریجی را هم پشتیبانی می‌کند (وقتی داده‌ی تازه رسید لازم نیست از اول شروع کنی). در مستندات scikit-learn آمده که این کلاس مسئله‌ی چندکلاسه را به روش one-vs-all (همان one-vs-rest) حل می‌کند، پس `coef_` آن برای هر کلاس یک ردیف جدا دارد و احتمال‌ها بعداً نرمال می‌شوند.

هر دو ابزار یک پارامتر **[regularization](12-glossary.md#term-regularization)** دارند. چرا؟ فرض کن کلمه‌ی کم‌تکراری مثل «بندرعباس» در کل داده‌ی آموزش فقط 2 بار آمده و هر دو بار اتفاقاً در خبر ورزشی بوده؛ بدون جریمه، مدل به این کلمه وزن غول‌آسای `+15` می‌دهد و هر خبر اقتصادی درباره‌ی بندرعباس را هم اشتباهاً «ورزش» می‌نامد. regularization به مدل می‌گوید تا شاهد کافی نداری، هیچ وزنی را الکی بزرگ نکن تا مدل عنوان‌های آموزش را حفظ نکند (دچار [overfitting](01-stats-ml-fundamentals.md#overfitting) نشود). نشانه‌ی overfitting این است که نمره‌ی train بالا باشد ولی نمره‌ی داده‌ی ندیده خیلی پایین‌تر. برای همین قدرت جریمه را (در `SGDClassifier` اسمش `alpha` است، چند خط پایین‌تر) روی dev انتخاب می‌کنیم، نه روی train.

اسم این پارامتر در دو ابزار فرق دارد و جهتش برعکس است:

- در `LogisticRegression` اسمش `C` است و `C` بزرگ‌تر یعنی مدل آزادتر.
- در `SGDClassifier` اسمش `alpha` است و `alpha` بزرگ‌تر یعنی مدل ساده‌تر.

**یک گام gradient با اعداد کوچک** (عددها ساخته‌شده‌اند و با Python وارسی شده‌اند). فرض کن فقط دو n-gram داریم. وزن‌ها `w = (0.5, -0.3)` و مقدار n-gramها در یک پیام `x = (1, 2)` است. برچسب این پیام `y = 1` (spam) است و اندازه‌ی گام (learning rate) `0.1` است.

1. نمره: `z = 0.5×1 + (-0.3)×2 = -0.1`. احتمال: `p = 1 / (1 + e^0.1) = 0.475`. مدل کمی به ham می‌گوید، در حالی که جواب spam است.
2. برای loss لجستیک، gradient هر وزن برابر `(p - y) × x` است: `(0.475 - 1) × (1, 2) = (-0.525, -1.050)`.
3. هر وزن خلاف جهت gradient حرکت می‌کند: `w_new = w - 0.1 × gradient = (0.5 + 0.0525, -0.3 + 0.105) = (0.5525, -0.195)`. حالا `z = 0.162` و `p = 0.541`، یعنی احتمال spam از 0.475 به 0.541 رفت. یک گام به درستی کمک کرد.
4. regularization هر گام وزن را کمی به سمت صفر می‌کشد: `w_new = w × (1 - 0.1 × alpha) - 0.1 × gradient`. برای نمایش، `alpha = 0.5` می‌گیریم (عددی بزرگ‌تر از معمول). ضریب `1 - 0.05 = 0.95` است، پس وزن اول `0.5 × 0.95 + 0.0525 = 0.5275` می‌شود، نه `0.5525`، و وزن دوم `-0.3 × 0.95 + 0.105 = -0.180`. یعنی هر وزن 5 درصد به صفر نزدیک‌تر می‌شود. وزنی که شاهد کافی ندارد (gradientش کوچک است) در گام‌های بعد همین‌طور کوچک می‌شود، و وزنی که واقعاً مفید است توسط gradient دوباره بزرگ می‌شود. این همان اثر `alpha` در `SGDClassifier` است.

در این فصل برای داده‌ی خبری از `SGDClassifier` استفاده می‌کنیم، چون 80 هزار عنوان دارد.

</div>

<a id="normalize-fa"></a>

<div dir="rtl">

## 2. نرمال‌سازی متن فارسی

</div>

<div dir="rtl">

فارسی چند دام دارد که n-gramها را خراب می‌کند. «ک» و «ی» فارسی با «ك» و «ي» عربی دو نویسه‌ی مختلف در [Unicode](12-glossary.md#term-unicode) هستند، ولی چشم فرقشان را نمی‌بیند. اگر کاربر با کیبورد عربی تایپ کند، `کتاب` و `كتاب` برای مدل دو کلمه‌ی کاملاً متفاوت‌اند. جدول زیر مهم‌ترین موردها را نشان می‌دهد:

</div>

<div dir="rtl">

| مشکل | نمونه | کد Unicode | کار `normalize_fa` |
|---|---|---|---|
| ي عربی به جای ی | `ي` | U+064A | تبدیل به U+06CC |
| ك عربی به جای ک | `ك` | U+0643 | تبدیل به U+06A9 |
| الف مقصوره | `ى` | U+0649 | تبدیل به U+06CC |
| همزه‌ی عربی روی الف و واو و تای مربوطه | `أ`، `إ`، `ؤ`، `ة` | U+0623، U+0625، U+0624، U+0629 | تبدیل به `ا`، `ا`، `و`، `ه` |
| ZWNJ (نیم‌فاصله) | `می‌خواهم` | U+200C | تبدیل به فاصله |
| ارقام فارسی و عربی | `۱۲۳` و `١٢٣` | U+06F0 تا U+06F9 و U+0660 تا U+0669 | تبدیل به [ASCII](12-glossary.md#term-ascii) (`123`) |
| تطویل و اعراب | `جـالب`، `ً` | U+0640، U+064B تا U+065F | حذف |
| نویسه‌ی خراب | `�` | U+FFFD | تبدیل به فاصله |

</div>

<div dir="rtl">

چرا ZWNJ را به فاصله تبدیل می‌کنیم و حذفش نمی‌کنیم؟ در متن واقعی گاهی نیم‌فاصله و گاهی فاصله‌ی معمولی می‌زنند و می‌خواهیم `می‌خواهم` و `می خواهم` یک شکل شوند. تمرین 3 هر دو انتخاب را روی داده‌ی واقعی مقایسه می‌کند و می‌بینی که در آن داده فرقی ندارد؛ مهم این است که انتخاب ثابت و مستند باشد.

قانون ساده: **همان normalization که روی داده‌ی آموزش اجرا می‌کنی باید در [production](12-glossary.md#term-production) هم روی ورودی اجرا شود.** مثلاً اگر موقع آموزش `كتاب` را به `کتاب` تبدیل کرده‌ای و در production این کار را نکنی، مدل با ورودی‌ای روبه‌رو می‌شود که هیچ‌وقت ندیده است.

بهتر است normalization را یک تابع واحد و تست‌شده کنی. همان تابع را در [سرویس TypeScript](12-glossary.md#term-typescript) هم عیناً بازنویسی کن و با همان نمونه‌ها تست کن (در [فصل 9](09-model-lifecycle.md) می‌بینی).

**چهار تابع normalization در این آموزش.** در طول دوره چهار نسخه‌ی normalization می‌بینی. این تصادفی نیست: هر داده و هر هدف چیزی لازم دارد. جدول فرق‌ها را نشان می‌دهد:

</div>

<div class="lab" data-lab="persian-ngram"></div>

<div dir="rtl">

| تابع | کجا | چه می‌کند | چرا اینجا این‌طور است |
|---|---|---|---|
| `normalize` | `ch00_rule_vs_model.py` | فقط `ي` و `ك` عربی را فارسی می‌کند، ZWNJ را فاصله می‌کند، فاصله‌ها را یکی می‌کند | حداقل کار برای یک قانون ساده‌ی کلمه‌ای؛ اولین آشنایی |
| `normalize_fa` | `ch02_common.py` | همه‌ی جدول بالا: `ي ى ك أ إ ؤ ة`، ارقام به ASCII، اعراب و تطویل حذف، ZWNJ و `�` به فاصله. علامت نگارشی و emoji را **نگه می‌دارد** | مدل n-gram است و نشانه‌ها (مثلاً emoji در نظرها) خودشان سیگنال‌اند؛ `char_wb` علامت چسبیده به کلمه را هم تحمل می‌کند |
| `normalize` | `ch08_snapp_data.py` | `ي ك`، ZWNJ، ارقام، و علاوه بر آن نشانه‌های جهت U+200E و U+200F را به فاصله تبدیل می‌کند؛ اعراب و همزه‌ها را دست نمی‌زند | در نظرهای اپ اسنپ این نشانه‌های نامرئی دیده می‌شوند (22 نظر با U+200E و 17 نظر با U+200F از حدود 1.25 میلیون نظر)؛ کم‌اند، ولی دو متن یکسان را متفاوت نشان می‌دهند |
| `normalize` | `ch10_text.py` و `project/plib.py` | ارقام، حروف کوچک لاتین، `ي ى ك`، ZWNJ و ZWJ به فاصله، اعراب حذف، و بعد **فهرست مجاز**: هرچه حرف عربی-فارسی، رقم، `a-z` یا فاصله نباشد (نشانه‌ها، emoji، نمادها) فاصله می‌شود | همین الگوریتم باید عیناً در سرویس TypeScript بازنویسی شود؛ یک فهرست مجاز کوتاه ساده‌تر و امن‌تر از فهرست بلند حالت‌های ممنوع است |

</div>

<div dir="rtl">

دو نکته. اول، هرکدام باید با داده‌ی خودش و در آموزش و production یکسان به کار برود؛ جابه‌جا کردنشان نتیجه را عوض می‌کند. دوم، فهرست مجاز در نسخه‌ی فصل 10 دو نویسه‌ی کم‌کاربرد را هم فاصله می‌کند: `ۀ` (U+06C0) و همزه‌ی روی حرف (U+0654، که پشت `ه` می‌آید). `خانۀ` به `خان` تبدیل می‌شود و کلمه خراب می‌شود. در داده‌ی نظرهای دیجی‌کالا فقط 6 نظر از 28602 تا `ۀ` دارد (در عنوان خبرها 21 از 81291)، پس اثرش ناچیز است ولی خطای واقعی است. اصلاحش یک خط در `CHAR_MAP` است (`ۀ` را به `ه` ببر) که باید همزمان در Python و TypeScript اعمال شود. در `normalize_fa` فصل 2 این مشکل نیست: بازه‌ی حذف اعراب U+064B تا U+065F است، پس U+0654 حذف می‌شود و `ۀ` دست‌نخورده می‌ماند.

اگر ابزار آماده می‌خواهی، کتابخانه‌ی `hazm` یک `Normalizer` دارد. آن را در آزمایشی جدا امتحان کردیم (`hazm` نسخه‌ی 0.12.1 روی Python 3.14). نتیجه:

- `ك` و `ي` را درست اصلاح کرد و نیم‌فاصله را نگه داشت.
- ارقام را فارسی (`۱۲۳`) کرد، در حالی که ما [ASCII](12-glossary.md#term-ascii) می‌خواهیم.

چون کنترل دقیق می‌خواهیم و نمی‌خواهیم وابستگی اضافه کنیم، در این آموزش normalization را با Python ساده می‌نویسیم و `hazm` را به پروژه اضافه نمی‌کنیم.

حالا فایل مشترک فصل را ببین. load کردن داده، normalization و ساخت feature را یک‌جا نگه می‌دارد تا کد تکراری نداشته باشیم. تابع `load_news` سه ستون خام را فقط یک بار می‌خواند و یک فایل [parquet](12-glossary.md#term-parquet) کوچک در `outputs/` کش می‌کند (نوشتن با فایل موقت و `replace` انجام می‌شود تا اگر دو اجرا هم‌زمان باشند، فایل نیمه‌کاره نماند).

</div>

```python
"""Shared helpers for chapter 02: data loading, Persian normalization, the hashed feature pipeline."""
from __future__ import annotations

import re
import sys

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import HashingVectorizer
from sklearn.pipeline import FeatureUnion

from common import SEED, dataset_dir, dataset_file, out_dir  # noqa: F401  (SEED is re-exported)

# Windows consoles default to cp1252: make printing Persian text safe.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ZWNJ = chr(0x200C)  # zero-width non-joiner (نیم‌فاصله)

# ---------------------------------------------------------------- data loaders


def load_sms() -> pd.DataFrame:
    """SMS Spam Collection -> columns text, y (1 = spam, 0 = ham)."""
    path = dataset_file("sms-spam", "SMSSpamCollection")
    # quoting=3 means "treat quote characters as normal text" (SMS texts contain stray quotes)
    df = pd.read_csv(path, sep="\t", header=None, names=["label", "text"], quoting=3, encoding="utf-8")
    df["y"] = (df["label"] == "spam").astype(int)
    return df[["text", "y"]]


def load_dksf() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Digikala/SnappFood comments: label 0 = negative, 1 = positive, 2 = neutral."""
    train = pd.read_parquet(dataset_file("dksf-sentiment", "train.parquet"))
    test = pd.read_parquet(dataset_file("dksf-sentiment", "test.parquet"))
    return train, test


# The 9 big news topics we want to recognise; every other category is merged into "other".
NEWS_TOPICS = ["Oil-Energy", "Local", "Economy", "International", "Society", "Sports",
               "Science-Technology", "Politics", "Art-Culture"]
NEWS_DROPPED = "Banking-Insurance"  # dropped: this tutorial stays away from banking topics


def load_news() -> dict[str, pd.DataFrame]:
    """PnSummary news titles -> {'train','dev','test'} with columns title, category, y.

    Reading the 350 MB of CSV text takes a while, so the two columns we need are cached
    once as a small parquet file in outputs/ (written atomically).
    """
    cache = out_dir() / "ch02_news_titles.parquet"
    if not cache.exists():
        root = dataset_dir("pn-summary") / "pn_summary"
        parts = []
        for split in ("train", "dev", "test"):
            df = pd.read_csv(root / f"{split}.csv", sep="\t", usecols=["title", "category"])
            df["split"] = split
            parts.append(df)
        tmp = cache.with_suffix(".tmp")
        pd.concat(parts, ignore_index=True).to_parquet(tmp)
        tmp.replace(cache)
    all_df = pd.read_parquet(cache)
    all_df = all_df[all_df.category != NEWS_DROPPED].copy()
    all_df["y"] = np.where(all_df.category.isin(NEWS_TOPICS), all_df.category, "other")
    return {s: g.drop(columns="split").reset_index(drop=True) for s, g in all_df.groupby("split")}


# ---------------------------------------------------------------- Persian normalization
_AR_TO_FA = {
    0x064A: "ی",  # ARABIC LETTER YEH -> Persian yeh
    0x0649: "ی",  # ALEF MAKSURA -> Persian yeh
    0x0643: "ک",  # ARABIC LETTER KAF -> Persian keheh
    0x0623: "ا",  # alef with hamza above -> alef
    0x0625: "ا",  # alef with hamza below -> alef
    0x0624: "و",  # waw with hamza -> waw
    0x0629: "ه",  # teh marbuta -> heh
}
# Persian digits U+06F0..U+06F9 and Arabic-Indic digits U+0660..U+0669 -> ASCII 0..9
_DIGITS = {0x06F0 + i: str(i) for i in range(10)} | {0x0660 + i: str(i) for i in range(10)}
# harakat U+064B..U+065F, superscript alef U+0670 and tatweel U+0640
_DIACRITICS = re.compile("[" + chr(0x064B) + "-" + chr(0x065F) + chr(0x0670) + chr(0x0640) + "]")
_SPACES = re.compile(r"\s+")


def normalize_fa(text: str) -> str:
    """Map Arabic letter variants to Persian, digits to ASCII, ZWNJ to a space, strip marks."""
    text = text.translate(_AR_TO_FA).translate(_DIGITS)
    text = _DIACRITICS.sub("", text)
    text = text.replace(ZWNJ, " ").replace(chr(0xFFFD), " ")  # ZWNJ and broken bytes
    return _SPACES.sub(" ", text).strip()


def to_arabic_keyboard(text: str) -> str:
    """Simulate typing on an Arabic keyboard layout: Persian yeh/kaf become Arabic yeh/kaf."""
    return text.replace("ی", chr(0x064A)).replace("ک", chr(0x0643))


# ---------------------------------------------------------------- features
def hashed_features(n_features: int = 2**18, char: bool = True, word: bool = True) -> FeatureUnion:
    """Char n-grams (3-5, word-bounded) + word 1-2 grams, both hashed into n_features buckets.

    HashingVectorizer is stateless: there is no vocabulary to store or fit.
    alternate_sign=False keeps all values non-negative (easier to read weights).
    `char` / `word` switch each block off (used for the ablation study).
    """
    blocks = []
    if char:
        blocks.append(("char", HashingVectorizer(analyzer="char_wb", ngram_range=(3, 5), lowercase=True,
                                                 n_features=n_features, alternate_sign=False, norm="l2")))
    if word:
        blocks.append(("word", HashingVectorizer(analyzer="word", ngram_range=(1, 2), lowercase=True,
                                                 n_features=n_features, alternate_sign=False, norm="l2",
                                                 token_pattern=r"(?u)\b\w+\b")))
    return FeatureUnion(blocks)


def precision_recall_at(y_true, proba, threshold: float) -> tuple[float, float, int]:
    """Precision/recall of the positive class when predicting positive for proba >= threshold."""
    pred = np.asarray(proba) >= threshold
    y_true = np.asarray(y_true).astype(bool)
    tp = int((pred & y_true).sum())
    fp = int((pred & ~y_true).sum())
    fn = int((~pred & y_true).sum())
    precision = tp / (tp + fp) if tp + fp else float("nan")
    recall = tp / (tp + fn) if tp + fn else float("nan")
    return precision, recall, int(pred.sum())
```

<div dir="rtl">

نکته‌هایی درباره‌ی این فایل:

- `FeatureUnion` دو `HashingVectorizer` را کنار هم می‌گذارد: یکی `char_wb` با n-gramهای 3 تا 5 حرفی و یکی word با 1 تا 2 کلمه. هر بلوک <bdi>`2**18`</bdi> (یعنی 262144) bucket دارد. پارامترهای `char` و `word` یکی از دو بلوک را خاموش می‌کنند تا بتوانیم اثر هرکدام را جدا اندازه بگیریم.
- `alternate_sign=False` یعنی همه‌ی مقدارها نامنفی‌اند و وزن‌ها راحت‌تر خوانده می‌شوند. در حالت پیش‌فرض (`True`)، بعضی تکه‌ها با `+1` و بعضی با `-1` شمرده می‌شوند تا اگر دو تکه‌ی بی‌ربط به یک سطل افتادند، جمعشان به‌جای باد کردن مقدار سطل در کل تا حدی همدیگر را خنثی کنند؛ ما برای سادگی و خواناتر شدن وزن‌ها آن را `False` گذاشتیم.
- `norm="l2"` طول بردار هر متن را 1 می‌کند تا متن‌های بلند فقط به‌خاطر طولشان امتیاز بزرگ نگیرند. توجه: این نرمال‌سازی روی هر بلوک جدا انجام می‌شود، پس بردار char طول 1 دارد و بردار word هم طول 1، و طول کل بردار چسبیده `√2 ≈ 1.414` است (روی یک عنوان نمونه اندازه گرفتیم). برای مدل مشکلی نیست، چون برای همه‌ی متن‌ها یکسان است؛ فقط یادت باشد «طول کل 1» نیست.
- `HashingVectorizer` بی‌حالت ([stateless](12-glossary.md#term-stateless)) است: `fit` فقط پارامترها را چک می‌کند و چیزی یاد نمی‌گیرد.

</div>

```python
precision_recall_at(y_true, proba, threshold)
```

<div dir="rtl">

برای کلاس مثبت می‌شمارد چند پیام درست مثبت (TP)، مثبت اشتباه (FP) و مثبت‌ازدست‌رفته (FN) شده‌اند و از آن‌ها precision و recall را می‌سازد ([فصل 1](01-stats-ml-fundamentals.md#confusion-matrix)). `proba >= threshold` یعنی «اگر احتمال از آستانه کمتر نبود، مثبت بگو». اگر مخرج صفر شود (مثلاً هیچ پیامی مثبت اعلام نشده)، به‌جای خطا `nan` (یعنی «عدد نامعتبر») برمی‌گرداند.


</div>

<a id="pnsummary"></a>

<div dir="rtl">

## 3. داده‌ی اصلی: عنوان خبرهای فارسی (PnSummary)

</div>

<div dir="rtl">

**داده.** `PnSummary` خبرهای شش خبرگزاری فارسی را دارد. هر خبر عنوان، متن، خلاصه و دسته (category) دارد. ما فقط دو ستون `title` و `category` را لازم داریم.

split رسمی سه بخش دارد: train با حدود 82 هزار عنوان، [dev](12-glossary.md#term-dev) با 5.6 هزار و test با 5.6 هزار. بعد از حذف یک دسته که پایین می‌گوییم، در خروجی train را 81291 می‌بینی.

بخش dev همان **validation** ماست: داده‌ای که برای انتخاب تنظیمات مدل استفاده می‌کنیم. test را برای گزارش نهایی دست‌نخورده نگه می‌داریم (به [train/validation/test](01-stats-ml-fundamentals.md#train-val-test) نگاه کن). این فایل تاریخ ندارد، پس نمی‌توانیم [split زمانی](12-glossary.md#term-temporal-split) بسازیم و از split رسمی استفاده می‌کنیم.

</div>

<div dir="rtl">

> **یادآوری: train و validation و test و نشت داده در این فصل**
>
> **چیست؟** فرض کن عنوان‌های خبری مثل سؤال‌های درس‌اند. train تمرین‌هایی است که مدل از روی آن‌ها یاد می‌گیرد. validation (اینجا dev) امتحان آزمایشی است که با آن تنظیم‌ها را انتخاب می‌کنیم. test امتحان نهایی است که فقط یک بار می‌بینیم. نشت داده (leakage) یعنی سؤال امتحان قبلاً در تمرین‌ها بوده است.
>
> **چرا اینجا؟** اگر یک عنوان هم در train باشد و هم در test، مدل آن را حفظ کرده و نمره از حفظ‌کردن می‌آید، نه از یادگرفتن. اگر `alpha` را هم با test انتخاب کنیم، test دیگر قضاوت بی‌طرف نیست و عدد نهایی خوش‌بین می‌شود.
>
> **چطور؟** در `load_news` سه بخش جدا می‌شوند: train با 81291 عنوان، dev با 5542 و test با 5543. `alpha` فقط روی dev انتخاب می‌شود. بعد کد عنوان‌های normalize‌شده را مقایسه می‌کند و می‌یابد که 6 عنوان dev و 5 عنوان test در train هم هستند. این‌ها حذف می‌شوند و اندازه‌ها 81252 و 5536 و 5538 می‌شوند. در بخش 5 همین دام خیلی بزرگ‌تر دیده می‌شود: 653 نمونه از 2315 نمونه‌ی test در train هم هست.
>
> **دام:** تقسیم تصادفی به‌تنهایی جلوی نشت را نمی‌گیرد، چون نسخه‌های تکراری یک متن ممکن است در دو طرف بیفتند.
>
> **خودآزمایی:** چرا `alpha` را با test انتخاب نکردیم؟
>
> برای جزئیات بیشتر: [فصل 1، train/validation/test](01-stats-ml-fundamentals.md#train-val-test) و [فصل 1، data leakage](01-stats-ml-fundamentals.md#leakage)

</div>

<details>
<summary dir="rtl">جواب</summary>

<div dir="rtl">

چون با هر انتخاب روی test، تنظیم‌ها به‌گونه‌ای می‌شوند که روی همین test خوب درآیند. آن‌وقت test دیگر داده‌ی ندیده نیست و نمره‌ی نهایی بیش از واقع می‌شود. dev برای انتخاب است و test برای گزارش.

</div>

</details>

<div dir="rtl">

**تعریف مسئله.** دسته‌ها 18 تا هستند و خیلی نامتوازن‌اند. بعد از ادغام‌هایی که پایین می‌گوییم، سهم کلاس‌ها از 19.5 درصد (`Oil-Energy`) تا 3.6 درصد (`Art-Culture`) تغییر می‌کند. به این وضعیت **class imbalance** می‌گوییم.

مشکلش این است که [accuracy](12-glossary.md#term-accuracy) (نسبت پیش‌بینی‌های درست؛ [توضیح](01-stats-ml-fundamentals.md#accuracy)) گول می‌زند. مدلی که همیشه بگوید «نفت و انرژی»، 19.5 درصد درست می‌گوید بدون اینکه چیزی یاد گرفته باشد. به چنین مدلی **[baseline](12-glossary.md#term-baseline)** (خط پایه‌ی مقایسه) می‌گویند و هر مدلی باید از آن بهتر باشد ([baseline](01-stats-ml-fundamentals.md#baseline)).

</div>

<div dir="rtl">

> **یادآوری: baseline و accuracy روی داده‌ی نامتوازن**
>
> **چیست؟** accuracy یعنی نسبت پیش‌بینی‌های درست. baseline ساده‌ترین مدل ممکن است که هر مدل واقعی باید از آن بهتر باشد. در این فصل baseline همیشه کلاس پرتکرار را می‌گوید.
>
> **چرا اینجا؟** کلاس‌های خبری نامتوازن‌اند. بدون baseline نمی‌دانیم عدد 0.70 خوب است یا بد.
>
> **چطور؟** در کد این بخش (چند خط پایین‌تر)، `majority = train.y.value_counts().idxmax()` پرتکرارترین کلاس را پیدا می‌کند و `(dev.y == majority).mean()` درستی آن را روی dev می‌سنجد. نتیجه 0.195 است. مثال: از هر 1000 عنوان، حدود 195 تا `Oil-Energy` است. مدلی که همیشه همین را بگوید 195 تا را درست می‌گیرد و هیچ چیز نمی‌داند. مدل واقعی ما به 0.704 می‌رسد، یعنی خیلی بالاتر از این خط.
>
> **دام:** accuracy بالا همیشه یعنی مدل خوب است. روی داده‌ی نامتوازن این‌طور نیست.
>
> **خودآزمایی:** در SMS، 13.4 درصد پیام‌ها spam است. مدل «همیشه ham» چند درصد accuracy دارد و چند spam پیدا می‌کند؟
>
> برای جزئیات بیشتر: [فصل 1، accuracy](01-stats-ml-fundamentals.md#accuracy) و [فصل 1، baseline](01-stats-ml-fundamentals.md#baseline)

</div>

<details>
<summary dir="rtl">جواب</summary>

<div dir="rtl">

حدود 86.6 درصد (یعنی 100 منهای 13.4)، ولی هیچ spamی پیدا نمی‌کند. پس accuracy اینجا گول می‌زند.

</div>

</details>

<div dir="rtl">

برای ساده‌تر شدن، تصمیم‌های زیر را گرفتیم:

- 9 دسته‌ی بزرگ را نگه می‌داریم: `Oil-Energy`، `Local`، `Economy`، `International`، `Society`، `Sports`، `Science-Technology`، `Politics` و `Art-Culture`.
- 8 دسته‌ی کوچک (مثل `Health` و `Tourism`) را در یک کلاس `other` ادغام می‌کنیم. کلاس `other` چند موضوع نامرتبط را با هم دارد، پس ذاتاً سخت است.
- دسته‌ی `Banking-Insurance` را حذف می‌کنیم تا این آموزش از موضوع‌های بانکی دور بماند.

اسکریپت زیر این کارها را به‌ترتیب انجام می‌دهد:

1. **baseline** را حساب می‌کند.
2. **نشت داده** را بررسی می‌کند. اگر یک عنوان هم در train و هم در dev یا test باشد، مدل آن را «حفظ» کرده و نمره‌ی ما خوش‌بینانه می‌شود (به [leakage](01-stats-ml-fundamentals.md#leakage) نگاه کن).
3. `alpha` را روی dev انتخاب می‌کند.
4. یک **[ablation](12-glossary.md#term-ablation)** انجام می‌دهد: ویژگی‌ها را یکی‌یکی کم و زیاد می‌کند تا ببیند هرکدام چقدر اثر دارد. حالت‌ها: فقط word، فقط char و هر دو؛ هرکدام با normalization و بدون آن.
5. سه **[stress test](12-glossary.md#term-stress-test)** اجرا می‌کند، یعنی ورودی را عمداً خراب می‌کند تا ببیند مدل کجا می‌شکند: تایپ با کیبورد عربی، حذف یک حرف از 30 درصد کلمه‌ها (غلط تایپی) و حذف نیم‌فاصله.

چند نکته برای خواندن کدِ scikit-learn:

- `make_pipeline(a, b)` مرحله‌ها را پشت‌سرهم می‌چیند. اینجا اول متن را به بردار تبدیل می‌کند و بعد بردار را به مدل می‌دهد.
- `.fit(texts, labels)` مدل را آموزش می‌دهد.
- `.predict(texts)` برچسب پیش‌بینی‌شده را برمی‌گرداند.
- `.predict_proba(texts)` جدولی می‌دهد با یک ردیف برای هر متن و یک ستون برای هر کلاس. هر خانه احتمال همان کلاس است. ترتیب ستون‌ها در `model.classes_` است.

در کد پایین، `SGDClassifier(..., max_iter=20, tol=None, random_state=SEED)` سه چیز می‌گوید:

- `max_iter=20`: حداکثر 20 بار کل داده را مرور کن.
- `tol=None`: به‌خاطر معیار توقف زودتر نایست و همه‌ی 20 دور را برو. با مقدار پیش‌فرض، SGD وقتی بهبود loss چند دور پیاپی کمتر از `tol` باشد می‌ایستد؛ و اگر `max_iter` به آن نرسیده باشد، `ConvergenceWarning` می‌دهد. با `tol=None` این معیار خاموش است و دیگر آن هشدار نمی‌آید. پس بی‌صدا بودنش نشانه‌ی همگرایی (یعنی رسیدن به نقطه‌ای که ادامه‌ی آموزش دیگر خطا را کمتر نمی‌کند) نیست؛ فقط یعنی تعداد دورها را خودمان ثابت کرده‌ایم.
- `random_state=SEED`: تصادف را با [seed](12-glossary.md#term-seed) ثابت کن تا نتیجه تکرارپذیر باشد.

</div>

<div dir="rtl">

> **یادآوری: precision و recall، پیش‌نیاز F1**
>
> **چیست؟** برای یک کلاس، سه شمارش داریم. TP یعنی مدل گفت این کلاس و درست بود. FP یعنی مدل گفت این کلاس و غلط بود. FN یعنی عنوانی از این کلاس بود و مدل پیدایش نکرد. precision برابر `TP / (TP + FP)` است: از آنچه گفتیم، چند درصد درست بود. recall برابر `TP / (TP + FN)` است: از آنچه بود، چند درصد را گرفتیم.
>
> **چرا اینجا؟** یک عدد accuracy نمی‌گوید مدل روی کلاس کوچک (مثل `Art-Culture`) چه می‌کند. precision و recall هر کلاس را جدا نشان می‌دهند و F1 از ترکیب آن دو ساخته می‌شود.
>
> **چطور؟** `f1_score(..., average="macro")` همین دو عدد را برای هر کلاس می‌سازد و از آن‌ها F1 را حساب می‌کند (F1 را در پاراگراف بعد می‌خوانی). مثال از SMS در بخش 6 (خروجی‌اش را همان‌جا می‌بینی): مدل 116 پیام را spam نامید و 113 تا واقعاً spam بود (TP برابر 113، FP برابر 3). در test در کل 131 spam بود، پس 18 تا را از دست داد (FN برابر 18). precision برابر `113 / 116 = 0.974` و recall برابر `113 / 131 = 0.863` است. همین دو عدد در خروجی بخش 6 چاپ شده‌اند.
>
> **دام:** precision بالا یعنی مدل همه‌ی spamها را گرفته. نه، ممکن است فقط محتاط باشد و بیشترشان را از دست بدهد.
>
> **خودآزمایی (مثال ساختگی):** مدلی 10 پیام را spam می‌نامد، 8 تا درست است و 8 spam دیگر را پیدا نکرده. precision و recall چند است؟
>
> برای جزئیات بیشتر: [فصل 1، precision و recall](01-stats-ml-fundamentals.md#precision-recall) و [فصل 1، confusion matrix](01-stats-ml-fundamentals.md#confusion-matrix)

</div>

<details>
<summary dir="rtl">جواب</summary>

<div dir="rtl">

TP برابر 8، FP برابر 2، FN برابر 8. precision برابر `8 / 10 = 0.8` و recall برابر `8 / 16 = 0.5`. مدل محتاط است: وقتی می‌گوید spam معمولاً درست است، ولی نصف spamها را نمی‌گیرد.

</div>

</details>

<div dir="rtl">

معیار مقایسه **[macro-F1](12-glossary.md#term-macro-f1)** است. برای فهمیدنش از [F1](12-glossary.md#term-f1) شروع می‌کنیم. F1 برای هر کلاس میانگین هماهنگ (harmonic mean) precision و recall آن کلاس است. میانگین هماهنگ به عدد کوچک‌تر نزدیک‌تر است، پس F1 فقط وقتی بالاست که هر دو عدد بالا باشند:

</div>

```text
F1 = 2 * P * R / (P + R)

P = 0.9, R = 0.1  ->  F1 = 2 * 0.9 * 0.1 / 1.0 = 0.18
```

<div dir="rtl">

یعنی با precision خوب و recall خیلی بد، F1 فقط 0.18 می‌شود. macro-F1 میانگین ساده‌ی F1 همه‌ی کلاس‌هاست. پس کلاس کوچک (مثل `Art-Culture`) به‌اندازه‌ی کلاس بزرگ (مثل `Oil-Energy`) وزن دارد ([precision و recall](01-stats-ml-fundamentals.md#precision-recall)). برای داده‌ی نامتوازن بهتر از accuracy است.

</div>

```python
"""Chapter 02 / part B: Persian news titles (PnSummary), hashed n-grams, ablation study on the dev split."""
import time

import numpy as np
import pandas as pd
from sklearn.linear_model import SGDClassifier
from sklearn.metrics import accuracy_score, f1_score
from sklearn.pipeline import make_pipeline

from ch02_common import SEED, ZWNJ, hashed_features, load_news, normalize_fa, to_arabic_keyboard

news = load_news()
train, dev, test = news["train"], news["dev"], news["test"]
print("rows train/dev/test:", len(train), len(dev), len(test))
print("share of each class in train:")
print(train.y.value_counts(normalize=True).round(3).to_string())

# 1) Baseline: always answer with the most common class.
majority = train.y.value_counts().idxmax()
print(f"\nmajority baseline ('{majority}') accuracy on dev: {(dev.y == majority).mean():.3f}")

# 2) Leakage check: the same title (after normalization) must not live in two splits.
for df in (train, dev, test):
    df["norm"] = df.title.map(normalize_fa)
print("duplicate titles inside train:", int(train.norm.duplicated().sum()))
# the same title with two different labels is label noise; drop_duplicates below keeps the first label
print("train titles with conflicting labels:", int((train.groupby("norm").y.nunique() > 1).sum()))
train = train.drop_duplicates("norm")
in_train = set(train.norm)
print("dev titles also in train:", int(dev.norm.isin(in_train).sum()),
      "| test titles also in train:", int(test.norm.isin(in_train).sum()))
dev = dev[~dev.norm.isin(in_train)].drop_duplicates("norm").reset_index(drop=True)
# dev and test must not share titles either (dev picks alpha, test gives the final number)
print("duplicates inside dev/test:", int(dev.norm.duplicated().sum()), int(test.norm.duplicated().sum()),
      "| titles in both dev and test:", int(test.norm.isin(set(dev.norm)).sum()))
test = test[~test.norm.isin(in_train | set(dev.norm))].drop_duplicates("norm").reset_index(drop=True)
print("after cleaning, train/dev/test:", len(train), len(dev), len(test))


def make_model(alpha: float, **features):
    clf = SGDClassifier(loss="log_loss", alpha=alpha, max_iter=20, tol=None, random_state=SEED)
    return make_pipeline(hashed_features(2**18, **features), clf)


def score(model, texts, y):
    pred = model.predict(texts)
    return accuracy_score(y, pred), f1_score(y, pred, average="macro")


# 3) Regularization strength alpha, chosen on dev (smaller alpha = freer model).
print("\nalpha     accuracy  macro-F1  (dev, char+word, normalized)")
best_alpha, best_f1 = None, -1.0
for alpha in (1e-5, 1e-6, 1e-7):
    acc, f1 = score(make_model(alpha).fit(train.norm, train.y), dev.norm, dev.y)
    print(f"{alpha:<9g} {acc:8.3f}  {f1:8.3f}")
    if f1 > best_f1:
        best_alpha, best_f1 = alpha, f1
print("chosen alpha:", best_alpha)

# 4) Ablation: which kind of n-gram carries the signal? And does normalization matter?
print("\nfeatures   text        accuracy  macro-F1  fit seconds")
models = {}
for name, kw in [("word only", dict(char=False)), ("char only", dict(word=False)), ("char+word", {})]:
    for text_col in ("title", "norm"):
        t0 = time.perf_counter()
        m = make_model(best_alpha, **kw).fit(train[text_col], train.y)
        acc, f1 = score(m, dev[text_col], dev.y)
        print(f"{name:10s} {text_col:10s} {acc:8.3f}  {f1:8.3f}  {time.perf_counter() - t0:8.1f}")
        models[(name, text_col)] = m

# 5) Stress test: the dev titles typed on an Arabic keyboard (Arabic yeh/kaf instead of Persian).
typed = dev.title.map(to_arabic_keyboard)
print("\nArabic-keyboard stress test (dev, char+word):")
acc, f1 = score(models[("char+word", "title")], typed, dev.y)
print(f"  model trained on raw text, raw input        : macro-F1={f1:.3f}")
acc, f1 = score(models[("char+word", "norm")], typed.map(normalize_fa), dev.y)
print(f"  model trained on normalized, normalized input: macro-F1={f1:.3f}")

# 6) Noise that real users produce: typos (one letter deleted in 30% of the words) and a missing
#    ZWNJ ("می‌خواهم" typed as "میخواهم"). Compare the three feature sets, all trained on clean text.
rng = np.random.default_rng(SEED)


def add_typos(text: str) -> str:
    words = text.split(" ")
    for i, w in enumerate(words):
        if len(w) >= 4 and rng.random() < 0.3:
            j = int(rng.integers(1, len(w) - 1))
            words[i] = w[:j] + w[j + 1:]
    return " ".join(words)


noisy = {"typos": dev.title.map(add_typos), "no ZWNJ": dev.title.str.replace(ZWNJ, "", regex=False)}
print("\nmacro-F1 on noisy dev titles (models trained on clean normalized text):")
print("features   clean   typos   no ZWNJ")
for name in ("word only", "char only", "char+word"):
    m = models[(name, "norm")]
    row = [score(m, dev.norm, dev.y)[1]] + [score(m, s.map(normalize_fa), dev.y)[1] for s in noisy.values()]
    print(f"{name:10s} " + "  ".join(f"{v:6.3f}" for v in row))

# 7) Which classes are hard? Per-class F1 on dev.
pred = models[("char+word", "norm")].predict(dev.norm)
per_class = pd.Series(f1_score(dev.y, pred, average=None, labels=sorted(dev.y.unique())),
                      index=sorted(dev.y.unique())).round(3)
print("\nper-class F1 on dev:")
print(per_class.sort_values().to_string())
```

<div dir="rtl">

اجرا (حدود چند دقیقه طول می‌کشد؛ بار اول خواندن [CSV](12-glossary.md#term-csv) هم اضافه می‌شود):

</div>

```bash
uv run python code/ch02_b_news_baseline.py
```

<div dir="rtl">

خروجی واقعی (ستون fit seconds روی ماشین تو فرق می‌کند):

</div>

```text
rows train/dev/test: 81291 5542 5543
share of each class in train:
y
Oil-Energy            0.195
Local                 0.171
Economy               0.110
International         0.108
Society               0.096
other                 0.089
Sports                0.074
Science-Technology    0.071
Politics              0.050
Art-Culture           0.036

majority baseline ('Oil-Energy') accuracy on dev: 0.195
duplicate titles inside train: 39
train titles with conflicting labels: 17
dev titles also in train: 6 | test titles also in train: 5
duplicates inside dev/test: 0 0 | titles in both dev and test: 0
after cleaning, train/dev/test: 81252 5536 5538

alpha     accuracy  macro-F1  (dev, char+word, normalized)
1e-05        0.699     0.680
1e-06        0.704     0.690
1e-07        0.686     0.670
chosen alpha: 1e-06

features   text        accuracy  macro-F1  fit seconds
word only  title         0.695     0.680       8.3
word only  norm          0.697     0.680      10.5
char only  title         0.692     0.676      26.0
char only  norm          0.689     0.673      39.5
char+word  title         0.704     0.689      45.2
char+word  norm          0.704     0.690      39.0

Arabic-keyboard stress test (dev, char+word):
  model trained on raw text, raw input        : macro-F1=0.564
  model trained on normalized, normalized input: macro-F1=0.690

macro-F1 on noisy dev titles (models trained on clean normalized text):
features   clean   typos   no ZWNJ
word only   0.680   0.611   0.664
char only   0.673   0.619   0.667
char+word   0.690   0.633   0.678

per-class F1 on dev:
other                 0.480
Politics              0.560
Economy               0.594
Society               0.641
Local                 0.674
Science-Technology    0.703
International         0.727
Art-Culture           0.757
Oil-Energy            0.846
Sports                0.915
```

<div dir="rtl">

### خواندن نتیجه

- **baseline:** accuracy برابر 0.195 است. هر عدد بالاتر یعنی مدل چیزی یاد گرفته.
- **نشت داده:** در split رسمی این مجموعه‌داده مشکل کمی هست: 39 عنوان تکراری درون train و 6 عنوان dev و 5 عنوان test که در train هم هستند. این‌ها را حذف کردیم. درون dev و درون test عنوان تکراری نیست و dev و test هم عنوان مشترک ندارند (کد این را چک می‌کند و در صورت وجود حذف می‌کند). 17 عنوان درون train با دو برچسب مختلف آمده‌اند (نویز برچسب)؛ `drop_duplicates` اولین را نگه می‌دارد، که در 81 هزار عنوان ناچیز است ولی در داده‌ی دیگر باید جداگانه بررسی شود. در مجموعه‌داده‌ی بعدی (نظرهای فارسی) وضع خیلی بدتر است، پس همیشه چک کن.
- **alpha:** `1e-6` نماد علمی است و یعنی 0.000001. برای پارامتر regularization معمولاً چند توان 10 را امتحان می‌کنند (اینجا `1e-5` و `1e-6` و `1e-7`) و بعد در اطراف بهترینشان دقیق‌تر می‌شوند. از سه مقدار، `1e-06` روی dev بهترین macro-F1 را داد (0.690). این انتخاب را فقط با dev کردیم، نه با test.
- **ablation:** روی عنوان‌های تمیز، تفاوت‌ها کوچک‌اند: word only برابر 0.680، char only برابر 0.673 و هر دو با هم 0.690. یعنی ترکیب کمی بهتر است (حدود 0.01 یا «یک امتیاز») و normalization روی داده‌ی تمیز اثری ندارد (0.689 در برابر 0.690). این را صادقانه بپذیر: char n-gram جادو نیست.
- **کیبورد عربی:** وقتی همان عنوان‌ها با `ي` و `ك` تایپ شوند، مدلی که روی متن خام آموزش دیده به 0.564 می‌افتد و مدل normalize‌شده روی 0.690 می‌ماند. normalization یک **بیمه** است، نه یک بهبود خودبه‌خود.
- **غلط تایپی و نیم‌فاصله:** با حذف یک حرف از 30 درصد کلمه‌ها، macro-F1 مدل word-only از 0.680 به 0.611 (افت 0.069) و مدل char-only از 0.673 به 0.619 (افت 0.054) می‌رسد. ترکیب هر دو با 0.633 بهترین است. اگر نیم‌فاصله حذف شود، افت‌ها کوچک‌ترند: 0.664 و 0.667 و 0.678. پس char n-gram در برابر نویز کمی مقاوم‌تر است، ولی تفاوتش فقط یکی دو امتیاز است.
- **کلاس‌های سخت:** `Sports` (0.915) و `Oil-Energy` (0.846) راحت‌اند، چون واژگانشان مشخص است. `other` (0.480) سخت‌ترین است، چون مخلوطی از هشت موضوع است. کل accuracy فقط حدود 0.70 است. دلیلش به احتمال زیاد این است که عنوان‌ها کوتاه‌اند (میانگین حدود 50 نویسه) و دسته‌ها هم‌پوشانی دارند (مثلاً `Local` و `Society`). این توضیح یک فرضیه است و ما آن را جداگانه آزمایش نکرده‌ایم.

</div>

<a id="threshold-abstain"></a>

<div dir="rtl">

## 4. threshold و abstain

</div>

<div dir="rtl">

مدل برای هر عنوان یک احتمال می‌دهد. احتمال بیشترین کلاس را «اطمینان» می‌نامیم. مثلاً مدل می‌گوید این عنوان با اطمینان 0.95 «ورزش» است، یا با اطمینان 0.38 «سیاست». ما باید تصمیم بگیریم از چه اطمینانی به بعد جواب بدهیم. این عدد **threshold** (آستانه) است. اگر اطمینان زیر آن باشد، مدل **abstain** می‌کند: جواب نمی‌دهد و عنوان به آدم می‌رسد.

دو عدد را کنار هم گزارش می‌کنیم:

- **[coverage](12-glossary.md#term-coverage)** (در اینجا: سهمی از موارد که مدل خودش جواب می‌دهد، نه اینکه جوابش درست باشد): چه کسری از عنوان‌ها را مدل خودش جواب داد.
- **accuracy روی جواب‌های داده‌شده**: از همان‌ها چند درصد درست بود.

با بالا بردن threshold، coverage کم و accuracy زیاد می‌شود. هیچ threshold «درستی» وجود ندارد؛ یک معامله است و کسب‌وکار باید انتخاب کند. قانون طلایی: **threshold را روی validation انتخاب کن و فقط یک بار روی test گزارش بده.** اگر روی test تنظیمش کنی، test را «سوزانده‌ای» و عدد نهایی خوش‌بینانه می‌شود.

**یک مثال با 10 عنوان.** مدل برای ده عنوان این اطمینان‌ها را داده است و کنارش نوشته‌ایم جوابش درست بوده یا نه (عددها برای نشان دادن محاسبه ساخته شده‌اند):

</div>

```text
confidence: 0.97  0.93  0.90  0.82  0.74  0.66  0.55  0.48  0.41  0.33
correct?     yes   yes   yes   yes   NO    yes   NO    NO    yes   NO

threshold   answered   correct among them   coverage   accuracy on answered
0.00        10         6                    1.00       0.60
0.50         7         5                    0.70       0.71
0.70         5         4                    0.50       0.80
0.75         4         4                    0.40       1.00
```

<div dir="rtl">

اگر هدف «accuracy حداقل 0.85 روی جواب‌های داده‌شده» باشد، از بین ردیف‌های جدول، 0.75 اولین ردیفی است که کافی است (accuracy آن 1.00 است؛ ردیف 0.70 فقط 0.80 دارد): coverage برابر 0.40 می‌شود، یعنی چهار عنوان خودکار جواب می‌گیرند و شش عنوان به آدم می‌رسند. اگر کسب‌وکار 0.70 accuracy را قبول داشت، با threshold برابر 0.50 coverage به 0.70 می‌رسید. این همان «معامله» است. **دام:** با ده نمونه نمی‌شود threshold را انتخاب کرد، چون یک جواب غلط بیشتر یا کمتر نتیجه را عوض می‌کند. در کد اصلی thresholdها را روی هزاران عنوان dev می‌سنجیم. این روش فرض می‌کند اطمینان مدل با درستی‌اش هم‌جهت است؛ اگر نبود، [فصل calibration](08-calibration.md) را ببین.

</div>

<div dir="rtl">

> **یادآوری: threshold در این فصل**
>
> **چیست؟** مدل برای هر عنوان یک احتمال می‌دهد. threshold عددی است که می‌گوید از چه احتمالی به بعد جواب خودکار بدهیم.
>
> **چرا اینجا؟** بدون آن، مدل برای همه‌ی عنوان‌ها جواب می‌دهد، حتی وقتی مطمئن نیست، و خطاهایش با درست‌ها قاطی می‌شوند.
>
> **چطور؟** در جدول ده‌عنوانی بالا، با threshold برابر 0.00 مدل همه‌ی 10 عنوان را جواب می‌دهد و فقط 6 تا درست است (0.60). با 0.75 فقط 4 عنوان را جواب می‌دهد و هر 4 درست است (1.00). هر چه threshold بالاتر، جواب کمتر ولی دقیق‌تر.
>
> **دام:** threshold برابر 0.5 همیشه درست است. نه، آن را باید روی validation و با هدف کسب‌وکار انتخاب کرد.
>
> **خودآزمایی:** در همان جدول، با threshold برابر 0.66 coverage و accuracy روی جواب‌های داده‌شده چند می‌شود؟
>
> برای جزئیات بیشتر: [فصل 1، threshold](01-stats-ml-fundamentals.md#roc-pr)

</div>

<details>
<summary dir="rtl">جواب</summary>

<div dir="rtl">

اطمینان‌های 0.97 و 0.93 و 0.90 و 0.82 و 0.74 و 0.66 جواب می‌گیرند: 6 عنوان. از آن‌ها 5 تا درست است. پس coverage برابر 0.60 و accuracy برابر `5 / 6 = 0.83` است.

</div>

</details>

<div dir="rtl">

اینجا هدف را «accuracy روی جواب‌های داده‌شده حداقل 0.85» گذاشتیم و کم‌ترین threshold روی dev را پیدا می‌کنیم که به آن می‌رسد. چرا «کم‌ترین»؟ چون هر چه threshold پایین‌تر باشد، coverage بیشتر است. کد این‌طور کار می‌کند:

- `grid` فهرست thresholdهای 0.30 تا 0.98 با گام 0.01 است.
- `next(...)` اولین مقدار این فهرست را برمی‌دارد که شرط را برآورده کند.

در انتها دو آزمایش دیگر هست:

- کدام کلاس‌ها بیشتر رد می‌شوند.
- مدل با ورودی بی‌ربط چه می‌کند. برای این کار نظرهای کوتاه مشتریان را به مدل خبری می‌دهیم. این‌ها خبر نیستند و مدل خوب باید بیشترشان را رد کند.

</div>

```python
"""Chapter 02 / part C: confidence threshold and an 'abstain' answer for the news-title classifier."""
import numpy as np
import pandas as pd
from sklearn.linear_model import SGDClassifier
from sklearn.metrics import accuracy_score, classification_report
from sklearn.pipeline import make_pipeline

from ch02_common import SEED, hashed_features, load_dksf, load_news, normalize_fa

ALPHA = 1e-6  # chosen on the dev split in ch02_b_news_baseline.py

news = load_news()
train, dev, test = news["train"], news["dev"], news["test"]
for df in (train, dev, test):
    df["norm"] = df.title.map(normalize_fa)
train = train.drop_duplicates("norm")
in_train = set(train.norm)
dev = dev[~dev.norm.isin(in_train)].drop_duplicates("norm").reset_index(drop=True)
test = test[~test.norm.isin(in_train | set(dev.norm))].drop_duplicates("norm").reset_index(drop=True)

model = make_pipeline(
    hashed_features(2**18),
    SGDClassifier(loss="log_loss", alpha=ALPHA, max_iter=20, tol=None, random_state=SEED),
).fit(train.norm, train.y)


def answers(df):
    """Top class, its probability, and whether the top class is right."""
    proba = model.predict_proba(df.norm)
    top_class = model.classes_[proba.argmax(axis=1)]
    return top_class, proba.max(axis=1), top_class == df.y.to_numpy()


_, conf_dev, ok_dev = answers(dev)

# 1) Choose the threshold on DEV: the lowest one for which the answered titles are >= 85% right.
TARGET = 0.85
grid = np.round(np.arange(0.30, 0.99, 0.01), 2)
t_star = next((float(t) for t in grid if (conf_dev >= t).any() and ok_dev[conf_dev >= t].mean() >= TARGET), None)
if t_star is None:  # no threshold on the grid reaches the target: stop with a clear message
    raise SystemExit(f"no threshold in the grid gives accuracy >= {TARGET} on dev; lower TARGET or improve the model")
print(f"threshold chosen on dev for accuracy >= {TARGET}: {t_star:.2f}")

# 2) Report on TEST, once.
pred_test, conf_test, ok_test = answers(test)
print(f"\nTEST, no abstaining: accuracy={ok_test.mean():.3f} (majority baseline "
      f"{(test.y == train.y.value_counts().idxmax()).mean():.3f})")
print("\nthreshold  coverage  accuracy-on-answered   sent to a human")
for t in (0.0, 0.4, 0.5, 0.6, t_star, 0.8):
    keep = conf_test >= t
    print(f"{t:9.2f}  {keep.mean():8.3f}  {ok_test[keep].mean():20.3f}  {int((~keep).sum()):15d}")

keep = conf_test >= t_star
print(f"\nPer-class report on the answered test titles (threshold {t_star:.2f}):")
print(classification_report(test.y[keep], pred_test[keep], digits=3, zero_division=0))

# 3) Which classes lose most titles to abstaining?
share = pd.DataFrame({"y": test.y, "answered": keep}).groupby("y").answered.mean().round(3)
print("share of titles answered, per true class:")
print(share.sort_values().to_string())

# 4) Look at a few titles the model refuses to answer: they really are ambiguous.
rng = np.random.default_rng(SEED)
refused = np.flatnonzero(~keep)
print("\nrefused titles (true category -> best guess):")
for i in rng.choice(refused, 5, replace=False):
    print(f"  {test.category[i]} -> {pred_test[i]} ({conf_test[i]:.2f}) | {test.title[i]}")

# 5) 'other' as a real class vs abstaining: how often does the model answer 'other'?
print(f"\nanswered 'other': {(pred_test == 'other').mean():.3f} of test titles "
      f"(true share {(test.y == 'other').mean():.3f}); accuracy overall {accuracy_score(test.y, pred_test):.3f}")

# 6) Out-of-scope input: short shop/food reviews are NOT news. A good abstain rule should refuse most of them.
reviews = pd.concat(load_dksf(), ignore_index=True).text
reviews = reviews[reviews.str.len().between(20, 60)].drop_duplicates().sample(2000, random_state=SEED)
conf_reviews = model.predict_proba(reviews.map(normalize_fa)).max(axis=1)
print(f"\nreviews answered at threshold {t_star:.2f}: {(conf_reviews >= t_star).mean():.3f} "
      f"(news titles: {keep.mean():.3f}); median confidence reviews={np.median(conf_reviews):.2f}, "
      f"news={np.median(conf_test):.2f}")
```

```bash
uv run python code/ch02_c_news_abstain.py
```

```text
threshold chosen on dev for accuracy >= 0.85: 0.67

TEST, no abstaining: accuracy=0.700 (majority baseline 0.195)

threshold  coverage  accuracy-on-answered   sent to a human
     0.00     1.000                 0.700                0
     0.40     0.925                 0.730              417
     0.50     0.821                 0.767              991
     0.60     0.687                 0.818             1733
     0.67     0.602                 0.847             2203
     0.80     0.429                 0.909             3162

Per-class report on the answered test titles (threshold 0.67):
                    precision    recall  f1-score   support

       Art-Culture      0.871     0.835     0.853        97
           Economy      0.870     0.720     0.788       325
     International      0.782     0.853     0.816       346
             Local      0.843     0.807     0.824       553
        Oil-Energy      0.866     0.950     0.906       854
          Politics      0.769     0.648     0.703       128
Science-Technology      0.849     0.903     0.875       206
           Society      0.853     0.856     0.854       298
            Sports      0.942     0.994     0.967       343
             other      0.650     0.503     0.567       185

          accuracy                          0.847      3335
         macro avg      0.830     0.807     0.815      3335
      weighted avg      0.844     0.847     0.843      3335

share of titles answered, per true class:
y
other                 0.375
Politics              0.462
Art-Culture           0.492
Science-Technology    0.523
Economy               0.534
Society               0.562
International         0.576
Local                 0.585
Oil-Energy            0.791
Sports                0.833

refused titles (true category -> best guess):
  Art-Culture -> Art-Culture (0.55) | کهن‌ترین انیمیشن جهان
  Education-University -> other (0.64) | جذب کامل سهمیه مسکن خراسان جنوبی نیازمند وحدت رویه است
  Science-Technology -> Society (0.63) | داروی ترک اعتیاد اعتیادآور!
  Sports -> Sports (0.42) | زمین استاندارد برای فوتبال ساحلی ساخته می‌شود
  International -> Politics (0.34) | هشدار خرازی به اروپایی‌ها در خصوص فروپاشی برجام

answered 'other': 0.086 of test titles (true share 0.089); accuracy overall 0.700

reviews answered at threshold 0.67: 0.127 (news titles: 0.602); median confidence reviews=0.44, news=0.75
```

<div dir="rtl">

### خواندن نتیجه

- threshold انتخاب‌شده روی dev برابر 0.67 است. روی test، بدون abstain، accuracy برابر 0.700 است. با threshold برابر 0.67، coverage برابر 0.602 و accuracy روی جواب‌ها 0.847 می‌شود. یعنی به هدف 0.85 تقریباً رسیدیم. روی test کمی کمتر از هدف شد و این طبیعی است: threshold را روی dev انتخاب کردیم و تا حدی با نویز همان داده جور شده است. روی داده‌ی تازه معمولاً کمی بدتر می‌شود.
- گزارش `classification_report`: برای هر کلاس precision و recall و f1-score و `support` (تعداد نمونه‌های واقعی آن کلاس) را می‌دهد. `macro avg` میانگین ساده‌ی کلاس‌هاست و `weighted avg` میانگینی که کلاس پرنمونه‌تر در آن وزن بیشتری دارد.
- هزینه‌اش: 2203 عنوان از 5538 تا (حدود 40 درصد) به آدم می‌رسد. اگر کسب‌وکار دقت 0.909 بخواهد، با threshold برابر 0.80 فقط 42.9 درصد عنوان‌ها خودکار جواب می‌گیرند. این جدول همان چیزی است که باید به تصمیم‌گیر نشان بدهی.
- `Sports` تقریباً همیشه جواب می‌گیرد (83.3 درصد) و F1 برابر 0.967 دارد؛ `other` فقط در 37.5 درصد موارد جواب می‌گیرد و F1 آن 0.567 است. مدل دقیقاً همان‌جا که کمتر مطمئن است، کنار می‌کشد.
- پنج عنوانی که نمونه‌وار رد شدند، واقعاً مبهم‌اند. مثلاً عنوان «داروی ترک اعتیاد اعتیادآور» (در خروجی بالا با علامت تعجب آخرش) در داده‌ی اصلی `Science-Technology` است ولی مدل `Society` حدس زده بود، و هر دو معقول‌اند.
- **ورودی بی‌ربط:** از 2000 نظر کوتاه مشتریان فقط 12.7 درصدشان جواب گرفتند، در حالی که برای عنوان‌های خبری این سهم 60.2 درصد است. [median](12-glossary.md#term-median) اطمینان هم 0.44 در برابر 0.75 است. پس abstain یک سد ساده در برابر ورودی بی‌ربط هم هست، ولی کامل نیست: همان 12.7 درصد با اطمینان بالا جواب غلط می‌گیرند.

> **نکته‌ی طراحی:** در این مسئله، `other` یک کلاس واقعی است (ادغام هشت دسته‌ی کوچک). این با «نمی‌دانم» فرق دارد. «نمی‌دانم» را با threshold روی احتمال می‌سازیم، چون کلاس `other` هرگز نمی‌تواند همه‌ی «بقیه‌ی دنیا» را پوشش دهد. abstain همیشه کار می‌کند و قابل اندازه‌گیری است (coverage در برابر accuracy).

</div>

<a id="dksf-split"></a>

<div dir="rtl">

## 5. نظرهای فارسی دیجی‌کالا و اسنپ‌فود: دام split رسمی

</div>

<div dir="rtl">

مجموعه‌داده `hezarai/sentiment-dksf` نظرهای کاربران را با سه برچسب دارد: منفی (0)، مثبت (1) و خنثی (2). **مجوز:** کارت مجموعه‌داده مجوزی ذکر نکرده، پس فقط برای آموزش استفاده کن و داده را دوباره منتشر نکن.

اینجا چند چیز یاد می‌گیریم:

1. **split رسمی مشکل دارد.** باید همیشه بررسی کنیم که test با train هم‌پوشانی نداشته باشد.
2. راه‌حل: train و test را ادغام می‌کنیم، normalize می‌کنیم، متن‌های تکراری و متن‌هایی را که برچسب متناقض دارند حذف می‌کنیم و خودمان یک split طبقه‌ای ([stratified](12-glossary.md#term-stratified)، یعنی نسبت کلاس‌ها در هر بخش یکسان) 60/20/20 می‌سازیم.
3. اثر normalization را با همان stress test کیبورد عربی نشان می‌دهیم.
4. دوباره abstain: threshold را طوری روی validation انتخاب می‌کنیم که accuracy روی جواب‌ها حداقل 0.90 شود.

</div>

![هم‌پوشانی train و test: 653 نظر مشترک قبل از پاکسازی و صفر بعد از ادغام، normalize و حذف تکراری](figures/ch02_split_overlap.svg)

<div dir="rtl">

در این بخش به‌جای `SGDClassifier` از `LogisticRegression` استفاده می‌کنیم، چون داده کوچک‌تر است (حدود 30 هزار نظر). دو نکته درباره‌ی کد:

- `LogisticRegression(C=5, max_iter=300)` یعنی regularization با `C=5` و حداکثر 300 دور بهینه‌سازی.
- `train_test_split(..., stratify=y)` داده را تصادفی ولی با نسبت یکسان کلاس‌ها در هر بخش تقسیم می‌کند.

</div>

```python
"""Chapter 02 / part D: Persian text (Digikala/SnappFood comments), normalization, leakage, abstaining."""
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, f1_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline

from ch02_common import SEED, hashed_features, load_dksf, normalize_fa

NAMES = ["negative", "positive", "neutral"]

# 1) What does normalization do? Arabic yeh/kaf, ZWNJ, Persian digits, tatweel.
demo = "كتاب\u200cهاي ۱۲۳ جـالب"
print("before:", repr(demo))
print("after :", repr(normalize_fa(demo)))

official_train, official_test = load_dksf()
print("\nofficial split:", len(official_train), "train /", len(official_test), "test")
print("label share train:", official_train.label.value_counts(normalize=True).sort_index().round(3).tolist())
print("label share test :", official_test.label.value_counts(normalize=True).sort_index().round(3).tolist())

# 2) Leakage check on the official split: how many test comments are also in train?
norm_train = set(official_train.text.map(normalize_fa))
dup_mask = official_test.text.map(normalize_fa).isin(norm_train)
print("official test rows that also appear in train:", int(dup_mask.sum()), "of", len(official_test))
print("  ...of the neutral test rows:", int(dup_mask[official_test.label == 2].sum()),
      "of", int((official_test.label == 2).sum()))

# 3) Build our own pool: merge, normalize, drop duplicates and texts with conflicting labels.
pool = pd.concat([official_train, official_test], ignore_index=True)
pool["norm"] = pool.text.map(normalize_fa)
n_before = len(pool)
conflicting = pool.groupby("norm").label.nunique().loc[lambda s: s > 1].index
pool = pool[~pool.norm.isin(conflicting)].drop_duplicates("norm").reset_index(drop=True)
print(f"\npool: {n_before} rows -> {len(pool)} after dedupe + removing {len(conflicting)} conflicting texts")

rest, test = train_test_split(pool, test_size=0.2, stratify=pool.label, random_state=SEED)
train, val = train_test_split(rest, test_size=0.25, stratify=rest.label, random_state=SEED)
print("train/val/test:", len(train), len(val), len(test))


def fit(col: str):
    model = make_pipeline(hashed_features(2**18), LogisticRegression(C=5, max_iter=300))
    return model.fit(train[col], train.label)


raw_model, norm_model = fit("text"), fit("norm")


def macro_f1(model, texts, y):
    return f1_score(y, model.predict(texts), average="macro")


print("\nmacro-F1 on test        raw-model  normalized-model")
print(f"clean test              {macro_f1(raw_model, test.text, test.label):9.3f}  "
      f"{macro_f1(norm_model, test.norm, test.label):16.3f}")

# Stress test: the same comments typed on an Arabic keyboard (Arabic yeh/kaf instead of Persian).
arabic_typed = test.text.str.replace("ی", "ي").str.replace("ک", "ك")
print(f"typed with Arabic yeh/kaf {macro_f1(raw_model, arabic_typed, test.label):9.3f}  "
      f"{macro_f1(norm_model, arabic_typed.map(normalize_fa), test.label):16.3f}")

proba = norm_model.predict_proba(test.norm)
pred = norm_model.classes_[proba.argmax(axis=1)]
print()
print(classification_report(test.label, pred, target_names=NAMES, digits=3))

# 4) Abstain: if the top probability is below a threshold, answer "unsure".
# Choose the threshold on VALIDATION: the lowest one giving >= 90% accuracy on answered comments.
pv = norm_model.predict_proba(val.norm)
top_v, ok_v = pv.max(axis=1), norm_model.classes_[pv.argmax(axis=1)] == val.label.to_numpy()
t_star = next((t for t in np.round(np.arange(0.4, 1.0, 0.01), 2) if (top_v >= t).any() and ok_v[top_v >= t].mean() >= 0.90), None)
if t_star is None:  # no threshold reaches the target: stop with a clear message
    raise SystemExit("no threshold gives >= 90% accuracy on validation; lower the target or improve the model")
print(f"threshold chosen on validation: {t_star:.2f}")

top = proba.max(axis=1)
print("threshold  coverage  accuracy-on-answered   (test)")
for t in (0.0, 0.5, 0.7, round(float(t_star), 2), 0.9):
    keep = top >= t
    acc = (pred[keep] == test.label.to_numpy()[keep]).mean()
    print(f"{t:9.2f}  {keep.mean():8.3f}  {acc:.3f}")

# 5) Probe the model with short phrases (hash buckets cannot be reversed to words).
for phrase in ["عالی بود", "افتضاح بود", "بد نبود ولی معمولی", "تحویل دیر شد"]:
    p = norm_model.predict_proba([normalize_fa(phrase)])[0]
    print(f"{phrase!r:28} ->", {n: round(float(x), 2) for n, x in zip(NAMES, p)})
```

```bash
uv run python code/ch02_d_dksf.py
```

```text
before: 'كتاب\u200cهاي ۱۲۳ جـالب'
after : 'کتاب های 123 جالب'

official split: 28602 train / 2315 test
label share train: [0.357, 0.335, 0.308]
label share test : [0.478, 0.446, 0.076]
official test rows that also appear in train: 653 of 2315
  ...of the neutral test rows: 175 of 176

pool: 30917 rows -> 29887 after dedupe + removing 59 conflicting texts
train/val/test: 17931 5978 5978

macro-F1 on test        raw-model  normalized-model
clean test                  0.747             0.749
typed with Arabic yeh/kaf     0.690             0.749

              precision    recall  f1-score   support

    negative      0.763     0.783     0.773      2176
    positive      0.798     0.746     0.771      2063
     neutral      0.690     0.720     0.705      1739

    accuracy                          0.752      5978
   macro avg      0.750     0.750     0.749      5978
weighted avg      0.754     0.752     0.752      5978

threshold chosen on validation: 0.80
threshold  coverage  accuracy-on-answered   (test)
     0.00     1.000  0.752
     0.50     0.918  0.777
     0.70     0.652  0.858
     0.80     0.516  0.901
     0.90     0.367  0.938
'عالی بود'                   -> {'negative': 0.0, 'positive': 1.0, 'neutral': 0.0}
'افتضاح بود'                 -> {'negative': 0.99, 'positive': 0.0, 'neutral': 0.0}
'بد نبود ولی معمولی'         -> {'negative': 0.02, 'positive': 0.01, 'neutral': 0.97}
'تحویل دیر شد'               -> {'negative': 0.82, 'positive': 0.16, 'neutral': 0.02}
```

<div dir="rtl">

### خواندن نتیجه

- **دام split رسمی:** 653 نمونه از 2315 نمونه‌ی test (حدود 28 درصد) عیناً در train هم هستند، و از 176 نمونه‌ی خنثی در test، 175 تا در train هم وجود دارد. سهم خنثی در train حدود 31 درصد است و در test فقط 7.6 درصد. پس نمره‌ی روی test رسمی گمراه‌کننده است.
- روی داده‌ی تمیز، normalization فرقی نمی‌کند (macro-F1: 0.747 در برابر 0.749). اما وقتی ورودی با کیبورد عربی بیاید، مدل بدون normalization به 0.690 می‌رسد و مدل normalize‌شده روی 0.749 می‌ماند. همان نتیجه‌ی بخش 3.
- `macro-F1` همه‌ی کلاس‌ها را هم‌وزن می‌گیرد، حتی کلاس کم‌نمونه را. کلاس خنثی از دو کلاس دیگر سخت‌تر است (F1 برابر 0.705 در برابر 0.773 و 0.771)، چون مرز «خنثی» ذاتاً مبهم است و این مدل ساده فقط تکه‌های متن را می‌شمارد و ساختار جمله را نمی‌فهمد.
- abstain کار می‌کند: threshold برابر 0.80 (انتخاب‌شده روی validation) روی test، coverage برابر 0.516 و accuracy برابر 0.901 می‌دهد. یعنی نیمی از نظرها را با دقت 90 درصد خودکار جواب می‌دهیم. accuracy کل (0.752) این را نشان نمی‌دهد.
- جمله‌های کوتاه (مثل «افتضاح بود») درست جواب می‌گیرند. «بد نبود ولی معمولی» خنثی شد و «تحویل دیر شد» با اطمینان کمتر منفی. جمله‌های منفی‌شده ([negation](12-glossary.md#term-negation)) مثل «بد نبود»، که معنایشان با کلمه‌ی «بد» برعکس می‌شود، برای مدلی که فقط تکه‌های متن را می‌شمارد دشوارند. اینجا نتیجه درست درآمد، ولی تضمینی نیست.

</div>

<a id="sec-6"></a>

<div dir="rtl">

## 6. مثال انگلیسی: SMS Spam، دو کلاس و class imbalance

</div>

<div dir="rtl">

حالا یک مسئله‌ی دو‌کلاسه می‌گیریم تا precision و recall را روشن‌تر ببینیم. `SMS Spam Collection` از UCI (5574 پیام انگلیسی با برچسب `ham` یا `spam`) با مجوز CC BY 4.0 منتشر شده.

«spam» کلاس مثبت است، یعنی کلاسی که دنبالش می‌گردیم. دو تعریف که لازم داریم ([precision و recall](01-stats-ml-fundamentals.md#precision-recall)):

- **precision**: از پیام‌هایی که spam نامیدیم، چند درصد واقعاً spam بود.
- **recall**: از spamهای واقعی، چند درصد را پیدا کردیم.

مثال کوچک: اگر 10 پیام را spam نامیده باشیم و 9 تا واقعاً spam باشند، precision برابر 0.9 است. اگر در کل 12 spam واقعی بوده باشد، recall برابر <bdi>`9/12 = 0.75`</bdi> است.

</div>

<a id="imbalance-dedupe"></a>

<div dir="rtl">

### 6.1. baseline و دو دام: تکراری‌ها و class imbalance

</div>

<div dir="rtl">

دام اول: پیام‌های تکراری. اگر قبل از split تکراری‌ها را حذف نکنیم، یک پیام هم در train می‌افتد و هم در test. حذف تکراری‌ها را [dedupe](12-glossary.md#term-dedupe) می‌نامند.

دام دوم: فقط 13.4 درصد پیام‌ها spam است. پس accuracy گول می‌زند و باید به precision و recall نگاه کنیم.

`AP` ([average precision](12-glossary.md#term-pr-auc)) عددی است که کل منحنی precision-recall را خلاصه می‌کند و به آستانه بستگی ندارد ([توضیح منحنی](01-stats-ml-fundamentals.md#roc-pr)). در کد، `predict_proba(...)[:, 1]` یعنی ستون کلاس 1 (spam) از جدول احتمال‌ها.

</div>

<div dir="rtl">

> **یادآوری: AP و منحنی precision-recall در این فصل**
>
> **چیست؟** با عوض‌کردن threshold، precision و recall عوض می‌شوند: threshold پایین‌تر spam بیشتری می‌گیرد ولی هشدار غلط بیشتری هم می‌دهد. منحنی precision-recall همه‌ی این حالت‌ها را ثبت می‌کند و AP آن را به یک عدد بین 0 و 1 خلاصه می‌کند (هرچه به 1 نزدیک‌تر، spamها بیشتر بالاتر از پیام‌های عادی رتبه می‌گیرند).
>
> **چرا اینجا؟** می‌خواهیم دو مدل را مقایسه کنیم بدون اینکه نتیجه به یک threshold خاص وابسته باشد.
>
> **چطور؟** در بخش 6.1 (خروجی را همان‌جا می‌بینی)، `class_weight="balanced"` در `LogisticRegression` recall را از 0.863 به 0.901 رساند و precision را از 0.974 به 0.952. ولی AP تقریباً ثابت ماند (0.976 و 0.977). یعنی مدل بهتر نشد؛ فقط نقطه‌ی کارش روی همان منحنی جابه‌جا شد.
>
> **دام:** AP را با accuracy اشتباه نگیر. AP فقط درباره‌ی کلاس مثبت (spam) است و ترتیب امتیازها را می‌سنجد.
>
> **خودآزمایی:** دو مدل AP تقریباً برابر دارند ولی precision و recall‌شان فرق دارد. چرا؟
>
> برای جزئیات بیشتر: [فصل 1، threshold و PR-AUC](01-stats-ml-fundamentals.md#roc-pr)

</div>

<details>
<summary dir="rtl">جواب</summary>

<div dir="rtl">

چون precision و recall در یک threshold مشخص اندازه گرفته می‌شوند، ولی AP کل منحنی را می‌بیند. دو مدل می‌توانند یک منحنی داشته باشند و فقط روی نقاط متفاوتش کار کنند.

</div>

</details>

```python
"""Chapter 02 / part E: a hashed char+word n-gram baseline on SMS spam."""
import time

import numpy as np
from sklearn.linear_model import LogisticRegression, SGDClassifier
from sklearn.metrics import average_precision_score, classification_report
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline

from ch02_common import SEED, hashed_features, load_sms, precision_recall_at

df = load_sms()
print("rows:", len(df), "| spam share:", round(df.y.mean(), 3))
print("exact duplicate texts:", int(df.text.duplicated().sum()))

# 1) Duplicates leak between train and test and make scores look better than reality.
leaky_tr, leaky_te = train_test_split(df, test_size=0.2, stratify=df.y, random_state=SEED)
print("test rows whose text also appears in train (naive split):",
      int(leaky_te.text.isin(leaky_tr.text).sum()), "of", len(leaky_te))

# 2) Deduplicate first, then split. This is the split we use from now on.
df = df.drop_duplicates("text").reset_index(drop=True)
train, test = train_test_split(df, test_size=0.2, stratify=df.y, random_state=SEED)
print("after dedupe:", len(df), "rows ->", len(train), "train /", len(test), "test")


def evaluate(name, model):
    t0 = time.perf_counter()
    model.fit(train.text, train.y)
    fit_s = time.perf_counter() - t0
    proba = model.predict_proba(test.text)[:, 1]
    p, r, n = precision_recall_at(test.y, proba, 0.5)
    ap = average_precision_score(test.y, proba)
    print(f"{name:34s} precision={p:.3f} recall={r:.3f} flagged={n:3d} AP={ap:.3f} fit={fit_s:.2f}s")
    return model


sgd = SGDClassifier(loss="log_loss", alpha=1e-5, max_iter=50, tol=None, random_state=SEED)
sgd_bal = SGDClassifier(loss="log_loss", alpha=1e-5, max_iter=50, tol=None,
                        class_weight="balanced", random_state=SEED)
logreg = LogisticRegression(C=10, max_iter=1000)
logreg_bal = LogisticRegression(C=10, max_iter=1000, class_weight="balanced")

models = {}
for name, clf in [("SGD log_loss", sgd), ("SGD log_loss balanced", sgd_bal),
                  ("LogisticRegression C=10", logreg),
                  ("LogisticRegression C=10 balanced", logreg_bal)]:
    models[name] = evaluate(name, make_pipeline(hashed_features(), clf))

best = models["LogisticRegression C=10"]
pred = (best.predict_proba(test.text)[:, 1] >= 0.5).astype(int)
print()
print(classification_report(test.y, pred, target_names=["ham", "spam"], digits=3))

# 3) How small is the model? Non-zero weights = what you would have to ship.
coef = best[-1].coef_.ravel()
print("hash buckets:", coef.size, "| non-zero weights:", int((coef != 0).sum()),
      "| float32 size if dense: %.1f MB" % (coef.size * 4 / 1e6))
top = np.argsort(np.abs(coef))[-5:][::-1]
print("5 heaviest buckets (index, weight):", [(int(i), round(float(coef[i]), 2)) for i in top])
```

```bash
uv run python code/ch02_e_sms_baseline.py
```

<div dir="rtl">

خروجی واقعی (زمان‌های `fit` روی ماشین تو فرق می‌کند):

</div>

```text
rows: 5574 | spam share: 0.134
exact duplicate texts: 403
test rows whose text also appears in train (naive split): 135 of 1115
after dedupe: 5171 rows -> 4136 train / 1035 test
SGD log_loss                       precision=0.975 recall=0.878 flagged=118 AP=0.980 fit=1.13s
SGD log_loss balanced              precision=0.952 recall=0.901 flagged=124 AP=0.978 fit=1.29s
LogisticRegression C=10            precision=0.974 recall=0.863 flagged=116 AP=0.976 fit=3.12s
LogisticRegression C=10 balanced   precision=0.952 recall=0.901 flagged=124 AP=0.977 fit=2.40s

              precision    recall  f1-score   support

         ham      0.980     0.997     0.988       904
        spam      0.974     0.863     0.915       131

    accuracy                          0.980      1035
   macro avg      0.977     0.930     0.952      1035
weighted avg      0.980     0.980     0.979      1035

hash buckets: 524288 | non-zero weights: 99901 | float32 size if dense: 2.1 MB
5 heaviest buckets (index, weight): [(349037, 3.93), (385559, 3.89), (315997, 3.79), (364501, -3.72), (366226, 3.42)]
```

<div dir="rtl">

- **تکراری‌ها:** از 5574 پیام، 403 متن تکراری است. اگر بدون حذف آن‌ها split کنیم، 135 پیام از 1115 پیام test عیناً در train هم هست. مدل «حفظ» می‌کند و نمره خوش‌بینانه می‌شود. پس **اول dedupe، بعد split**.
- **class imbalance:** اگر همیشه بگوییم `ham`، به حدود 87 درصد accuracy می‌رسیم بدون اینکه یک spam بگیریم.
- با `class_weight="balanced"` به نمونه‌های کلاس کم‌تعداد وزن بیشتر می‌دهیم. recall بالاتر رفت (از 0.863 به 0.901 در `LogisticRegression`) و precision پایین‌تر آمد (از 0.974 به 0.952). یعنی `class_weight="balanced"` مدل را باهوش‌تر نکرد (`AP` تقریباً ثابت ماند: 0.976 و 0.977)؛ فقط باعث شد مدل راحت‌تر برچسب «spam» بزند. این دقیقاً همان کاری که می‌توانیم تمیزتر و کنترل‌شده‌تر با تنظیم threshold انجام دهیم (بخش بعد).
- **flagged** در خروجی یعنی تعداد پیام‌هایی که مدل «spam» نامید. `C=10` را ساده انتخاب کردیم؛ در کار واقعی مثل `alpha` در بخش 3 چند مقدار (مثلاً 1 و 10 و 100) را روی validation امتحان کن و بهترین را بگیر.
- **اندازه‌ی مدل:** از 524288 bucket (دو بلوک char و word، هرکدام 262144) فقط 99901 تا وزن غیرصفر دارند.
- ذخیره‌ی [dense](12-glossary.md#term-dense) (آرایه‌ی کامل، با صفرها) با `float32` (هر عدد 4 بایت) حدود 2.1 مگابایت است.
- ذخیره‌ی فقط وزن‌های غیرصفر به شکل جفت `(index, weight)` حدود 200 هزار عدد لازم دارد، چون هر جفت دو عدد است (99901 ضرب در 2). این به‌جای 524 هزار عدد است، یعنی حدود 62 درصد کوچک‌تر.
- خط آخر خروجی پنج bucket با بزرگ‌ترین وزن (قدرمطلق) را نشان می‌دهد. عدد bucket به‌تنهایی معنایی ندارد، چون از bucket نمی‌شود n-gram را برگرداند. وزن منفی (مثل bucket چهارم با وزن منفی 3.72) یعنی آن تکه به ham اشاره می‌کند.
- در [فصل 9](09-model-lifecycle.md) نشان می‌دهیم چطور این را به [JSON](12-glossary.md#term-json) تبدیل کنیم و در Node اجرا کنیم.

</div>

<div dir="rtl">

#### توضیح یک پیش‌بینی: کدام تکه امتیاز را بالا برد؟

</div>

<div dir="rtl">

مدل خطی یک مزیت بزرگ دارد: امتیاز هر پیام فقط جمع است. `نمره = intercept + جمع (weight × value)` که `value` مقدار همان ستون در بردار ورودی است (در این فصل n-gramها با norm برابر `l2` نرمال شده‌اند، پس مقدارها کوچک‌اند). احتمال spam هم `sigmoid(نمره)` است. پس برای توضیح یک پیام کافی است سهم هر n-gram را حساب کنیم و بزرگ‌ترین‌ها را نشان بدهیم.

مشکل: با `HashingVectorizer` اسم ستون‌ها را نداریم و از شماره‌ی ستون نمی‌شود n-gram را برگرداند (هش یک‌طرفه است). راه‌حل برعکس است: **خود n-gramهای پیام را دوباره هش می‌کنیم.** تابع `build_analyzer()` همان n-gramهایی را می‌سازد که vectorizer ساخته بود. هر n-gram را با همان هش (`murmurhash3_32` با `seed=0`، قدرمطلق، باقی‌مانده بر `n_features`) به شماره‌ی ستون می‌رسانیم. بلوک word در `FeatureUnion` بعد از بلوک char می‌آید، پس شماره‌ی ستون‌هایش با `n_features` جابه‌جا می‌شود. بعد وزن آن ستون را از `coef_` برمی‌داریم و در مقدار همان ستون ضرب می‌کنیم. اگر دو n-gram در یک ستون بیفتند (collision)، سهم آن ستون را فقط یک بار می‌شماریم تا جمع دقیق بماند.

</div>

```python
"""Chapter 02 / part E2: explain ONE prediction of the hashed SMS model (weight x value per n-gram)."""
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.utils import murmurhash3_32

from ch02_common import SEED, hashed_features, load_sms

df = load_sms().drop_duplicates("text").reset_index(drop=True)
train, test = train_test_split(df, test_size=0.2, stratify=df.y, random_state=SEED)
model = make_pipeline(hashed_features(), LogisticRegression(C=10, max_iter=1000))
model.fit(train.text, train.y)
union, clf = model[0], model[-1]
coef, bias = clf.coef_.ravel(), float(clf.intercept_[0])


def explain_one(text: str, top: int = 8):
    """Return (score, rows). Each row: (block, n-gram, column, value, weight, weight*value)."""
    x = union.transform([text]).tocsr()          # 1 x (2 * n_features), the model's real input
    rows, offset = [], 0
    for block, vec in union.transformer_list:
        n = vec.n_features
        for gram in sorted(set(vec.build_analyzer()(text))):   # the same n-grams the vectorizer made
            # Re-hash the n-gram exactly like HashingVectorizer does (murmur3, seed 0, abs, modulo).
            col = offset + abs(murmurhash3_32(gram, seed=0, positive=False)) % n
            value = float(x[0, col])
            rows.append((block, gram, col, value, float(coef[col]), float(coef[col]) * value))
        offset += n
    # Two n-grams can collide in one column; keep each column once (the sum below stays exact).
    seen, uniq = set(), []
    for r in rows:
        if r[2] not in seen:
            seen.add(r[2])
            uniq.append(r)
    uniq.sort(key=lambda r: -abs(r[5]))
    score = bias + sum(r[5] for r in uniq)
    return score, uniq[:top], uniq


if __name__ == "__main__":
    pick = test[(test.y == 1) & (test.text.str.len() < 110)]
    for p, text in zip(model.predict_proba(pick.text)[:, 1], pick.text):
        if 0.9 < p < 0.99:
            break
    print("message:", text)
    score, top, allrows = explain_one(text)
    p_hand = 1 / (1 + np.exp(-score))
    print(f"intercept={bias:+.3f} | sum of weight*value={score - bias:+.3f} | score={score:+.3f} "
          f"| probability(spam) by hand={p_hand:.3f} | predict_proba={model.predict_proba([text])[0, 1]:.3f}")
    print(f"columns hit: {len(allrows)} | check decision_function: {float(model.decision_function([text])[0]):+.3f}")
    print("\nblock  n-gram            column   value   weight  weight*value")
    for block, gram, col, value, w, c in top:
        print(f"{block:5s}  {gram!r:16s} {col:7d}  {value:.3f}  {w:+.3f}  {c:+.3f}")
```

```bash
uv run python code/ch02_explain_one.py
```

<div dir="rtl">

خروجی واقعی (پیام از test همین فصل است):

</div>

```text
message: Text BANNEDUK to 89555 to see! cost 150p textoperator g696ga 18+ XXX
intercept=-5.121 | sum of weight*value=+8.794 | score=+3.673 | probability(spam) by hand=0.975 | predict_proba=0.975
columns hit: 148 | check decision_function: +3.673

block  n-gram            column   value   weight  weight*value
word   'to'              436315  0.400  +3.128  +1.251
word   'text'            479708  0.200  +3.105  +0.621
word   '150p'            342311  0.200  +2.343  +0.469
word   '18'              405318  0.200  +1.898  +0.380
char   'ext'             194851  0.162  +2.097  +0.339
word   'cost'            336742  0.200  +1.461  +0.292
char   'text'            217564  0.162  +1.749  +0.283
char   'tex'              50466  0.162  +1.731  +0.280
```

<div dir="rtl">

- جمع سهم 148 ستون برابر `+8.794` است و `intercept` برابر `-5.121`؛ نمره `+3.673` می‌شود و `sigmoid(3.673) = 0.975`. همان عدد `predict_proba` است. پس توضیح دقیق است، نه تقریبی.
- بزرگ‌ترین سهم از کلمه‌ی `to` می‌آید (`0.400 × 3.128 = +1.251`؛ مقدار 0.400 است چون کلمه‌ی `to` دو بار آمده). بعد `text` و `150p` و `18` و `cost`. به‌همین ترتیب می‌توانی به کاربر یا تیم پشتیبانی بگویی کدام کلمه‌ها پیام را «spam» کردند.
- این توضیح فقط برای مدل خطی ساده است و می‌گوید مدل چرا این نمره را داد، نه اینکه نمره درست است. وزن یک کلمه به کلمه‌های دیگر هم‌بسته با آن وابسته است (مثلاً کلمه‌ی `to` در حدود 63 درصد از spamهای این داده آمده و فقط در حدود 26 درصد از hamها، پس مدل به آن وزن مثبت داده، ولی `to` به‌تنهایی نشانه‌ی spam نیست)، پس آن را «علت واقعی» spam بودن نخوان.

</div>

<div dir="rtl">

### 6.2. threshold و ناحیه‌ی review

</div>

<div dir="rtl">

همان ایده‌ی بخش 4، این بار برای precision. سه کار می‌کنیم:

1. split سه‌تایی: 60 درصد train، 20 درصد validation، 20 درصد test.
2. `t_hi`: کم‌ترین آستانه‌ای که روی validation به precision حداقل 0.99 می‌رسد. بالاتر از آن، پیام را خودکار spam می‌نامیم.
3. `t_lo`: آستانه‌ای که زیرش حداکثر 1 درصد از spamهای validation قرار می‌گیرد. زیر آن خودکار ham می‌گوییم. بین این دو، پیام به آدم (review) می‌رسد.

**یک مثال با 12 پیام** (عددها ساخته‌شده‌اند). پیام‌ها را از بالاترین احتمال spam مرتب کرده‌ایم و برچسب واقعی‌شان را کنارش گذاشته‌ایم. فرض کن `t_hi` برابر 0.90 و `t_lo` برابر 0.10 باشد:

</div>

```text
P(spam)   0.99  0.97  0.95  0.90 | 0.72  0.60  0.45  0.20 | 0.08  0.05  0.03  0.01
truth     spam  spam  spam  spam | spam  ham   spam  ham  | ham   ham   ham   ham
          auto-spam (>= t_hi)    | human review          | auto-ham (< t_lo)

auto-spam : 4 messages, all spam              -> precision 1.00
auto-ham  : 4 messages, no spam among them    -> 0 spam missed
review    : 4 messages (2 spam, 2 ham)        -> 4 / 12 = 33% of the work goes to humans
```

<div dir="rtl">

یعنی دو سوم پیام‌ها بدون خطا خودکار تصمیم گرفته شدند و آدم فقط چهار پیام مرزی را می‌بیند. نزدیک کردن `t_hi` و `t_lo` به هم کار آدم را کم می‌کند ولی خطای خودکار را زیاد. **دام:** `t_hi` و `t_lo` باید روی validation انتخاب شوند، نه روی این‌گونه مثال‌های کوچک.

</div>

![هیستوگرام امتیاز پیام‌های ham و spam با دو آستانه‌ی t_lo و t_hi و سه ناحیه: ham خودکار، بررسی انسانی، spam خودکار](figures/ch02_threshold_band.png)

<div dir="rtl">

تابع `precision_recall_curve` برای هر آستانه‌ی ممکن precision و recall را برمی‌گرداند و `t_hi` را با آن پیدا می‌کنیم. در آخر نشان می‌دهیم خود scikit-learn هم با [`TunedThresholdClassifierCV`](12-glossary.md#term-tuned-threshold) همین کار را می‌کند. دو نکته‌ی API: با `cv="prefit"` باید `refit=False` بدهی، و داده‌ای که به `.fit()` می‌دهی باید غیر از داده‌ی آموزش مدل باشد (اینجا validation).

</div>

```python
"""Chapter 02 / part F: confidence thresholds and an 'abstain / review' band."""
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import fbeta_score, make_scorer, precision_recall_curve
from sklearn.model_selection import TunedThresholdClassifierCV, train_test_split
from sklearn.pipeline import make_pipeline

from ch02_common import SEED, hashed_features, load_sms, precision_recall_at

df = load_sms().drop_duplicates("text").reset_index(drop=True)

# train 60% / validation 20% / test 20%. Thresholds are chosen on validation ONLY.
rest, test = train_test_split(df, test_size=0.2, stratify=df.y, random_state=SEED)
train, val = train_test_split(rest, test_size=0.25, stratify=rest.y, random_state=SEED)
print("train/val/test:", len(train), len(val), len(test))

model = make_pipeline(hashed_features(), LogisticRegression(C=10, max_iter=1000))
model.fit(train.text, train.y)
p_val = model.predict_proba(val.text)[:, 1]
p_test = model.predict_proba(test.text)[:, 1]

# --- 1) precision/recall at a few fixed thresholds (on test, just to look)
print("\nthreshold  precision  recall  flagged")
for t in (0.3, 0.5, 0.7, 0.9):
    p, r, n = precision_recall_at(test.y, p_test, t)
    print(f"{t:9.1f}  {p:9.3f}  {r:6.3f}  {n:7d}")

# --- 2) pick the LOWEST threshold on validation whose precision is >= 0.99
prec, rec, thr = precision_recall_curve(val.y, p_val)
# prec and rec have one more element than thr (a last point with precision=1), hence prec[:-1]
ok = np.where(prec[:-1] >= 0.99)[0]
if ok.size == 0:  # no threshold reaches the precision target on validation
    raise SystemExit("no threshold gives precision >= 0.99 on validation; lower the target or improve the model")
t_hi = float(thr[ok[0]])
p, r, n = precision_recall_at(test.y, p_test, t_hi)
print(f"\nt_hi chosen on validation = {t_hi:.3f}")
print(f"test @ t_hi: precision={p:.3f} recall={r:.3f} flagged={n}")

# --- 3) abstain band: auto-spam above t_hi, auto-ham below t_lo, human review in between
# t_lo: the highest threshold that still lets through at most 1% of validation spam as ham.
spam_scores = np.sort(p_val[val.y == 1])
t_lo = float(spam_scores[int(0.01 * len(spam_scores))])
decision = np.where(p_test >= t_hi, "spam", np.where(p_test < t_lo, "ham", "review"))
print(f"t_lo chosen on validation = {t_lo:.3f}")
for d in ("spam", "ham", "review"):
    m = decision == d
    spam_in = int(test.y[m].sum())
    print(f"{d:7s} n={int(m.sum()):4d}  true spam inside={spam_in:3d}")
auto = decision != "review"
wrong = int(((decision == "spam") & (test.y == 0)).sum() + ((decision == "ham") & (test.y == 1)).sum())
print(f"coverage (decided automatically) = {auto.mean():.3f}, errors among them = {wrong}")

# --- 4) sklearn can tune a threshold for you: cv='prefit' (with refit=False) reuses the already fitted model,
# and the data given to .fit() must differ from the training data (we pass validation).
f_half = make_scorer(fbeta_score, beta=0.5)  # beta<1 weighs precision more than recall
tuned = TunedThresholdClassifierCV(model, scoring=f_half, cv="prefit", refit=False, thresholds=200)
tuned.fit(val.text, val.y)
p, r, n = precision_recall_at(test.y, tuned.predict_proba(test.text)[:, 1], tuned.best_threshold_)
print(f"\nTunedThresholdClassifierCV (F0.5): best_threshold_={tuned.best_threshold_:.3f} "
      f"-> test precision={p:.3f} recall={r:.3f}")
```

```bash
uv run python code/ch02_f_sms_threshold.py
```

```text
train/val/test: 3102 1034 1035

threshold  precision  recall  flagged
      0.3      0.975   0.901      121
      0.5      0.982   0.855      114
      0.7      0.982   0.824      110
      0.9      1.000   0.664       87

t_hi chosen on validation = 0.591
test @ t_hi: precision=0.982 recall=0.832 flagged=111
t_lo chosen on validation = 0.040
spam    n= 111  true spam inside=109
ham     n= 848  true spam inside=  5
review  n=  76  true spam inside= 17
coverage (decided automatically) = 0.927, errors among them = 7

TunedThresholdClassifierCV (F0.5): best_threshold_=0.542 -> test precision=0.982 recall=0.840
```

<div dir="rtl">

- در threshold برابر 0.5، precision برابر 0.982 و recall برابر 0.855 است. با بالا بردن threshold به 0.9، precision به 1.000 می‌رسد ولی recall به 0.664 می‌افتد.
- `t_hi` را روی validation برای precision حداقل 0.99 پیدا کردیم (0.591)، ولی روی test فقط 0.982 شد. این طبیعی است: validation فقط حدود 130 spam دارد و تخمین precision نویز دارد. پس هدف را روی validation کمی سخت‌گیرانه‌تر از نیاز واقعی بگذار و بعد از release در production اندازه بگیر ([فصل 9](09-model-lifecycle.md): [shadow mode](12-glossary.md#term-shadow-mode)، یعنی مدل جدید بی‌صدا کنار مدل فعال اجرا می‌شود و فقط جوابش ثبت می‌شود؛ بعد در [فصل 8](08-calibration.md) و [فصل 9](09-model-lifecycle.md) ادامه می‌دهیم).
- ناحیه‌ی review: 76 پیام از 1035 (حدود 7 درصد) به آدم می‌رسد. بقیه‌ی پیام‌ها، یعنی 92.7 درصد کل، خودکار تصمیم گرفته شد و فقط 7 خطا داشت. 17 spam واقعی داخل review بودند.
- ناحیه‌ی «ham خودکار» 5 spam را از دست داد. این حدود 3.8 درصد از 131 spam در test است و از هدف 1 درصد روی validation بیشتر است. دوباره همان نویز نمونه‌ی کوچک است.
- `TunedThresholdClassifierCV` با معیار امتیازدهی ([scorer](12-glossary.md#term-scorer)) از نوع F0.5 threshold برابر 0.542 پیدا کرد. در `F1`، precision و recall هم‌وزن‌اند؛ اما در `F0.5`، precision مهم‌تر از recall است (یعنی اشتباه گرفتن یک پیام عادی به‌جای spam بدتر از از دست دادن چند spam است). برای همین مدل برای رسیدن به precision بالاتر حاضر است کمی recall را فدا کند و threshold بالاتری انتخاب می‌کند. فرمول عمومی `Fβ = (1 + β²) · P · R / (β² · P + R)` است: با `β = 1` همان F1 می‌شود و با `β = 0.5` برابر `1.25 · P · R / (0.25 · P + R)` (مثلاً برای `P = 0.98` و `R = 0.84`، مقدار F1 برابر 0.905 و F0.5 برابر 0.948 است).

</div>

<a id="rules-vs-model"></a>

<div dir="rtl">

### 6.3. قانون در برابر مدل: وقتی مخالفند، چه کسی درست می‌گوید؟

</div>

<div dir="rtl">

در سیستم‌های واقعی معمولاً هم قانون دستی (مثلاً یک عبارت منظم یا [regex](12-glossary.md#term-regex)، یعنی الگویی برای جست‌وجو در متن) داریم و هم مدل. اشتباه رایج این است که بگوییم «قانون بالاتر است، چون ما نوشتیمش» یا برعکس. تصمیم باید با **اندازه‌گیری** باشد:

1. هر قانون را روی validation بسنج: چند بار fire کرد (یعنی روی چند پیام فعال شد) و precision آن چقدر بود.
2. قانون‌هایی را نگه دار که precision بالا دارند (اینجا حداقل 0.9).
3. جدول «قانون در برابر مدل» را روی validation بساز: در هر خانه چه درصدی spam است؟ در هر خانه برچسب غالب برنده است.
4. فقط یک بار روی test گزارش بده.

قانون‌ها در کد پایین با عبارت منظم (regex) نوشته شده‌اند. نشانه‌های لازم:

- `\b`: مرز کلمه
- `\d`: یک رقم؛ `\d{5}`: پنج رقم پشت‌سرهم؛ `\d{9,}`: حداقل نه رقم
- `\s?`: یک فاصله‌ی اختیاری
- `.*`: هر تعداد نویسه‌ی دلخواه
- `(?:...)`: گروهی که فقط برای دسته‌بندی است
- `a|b`: «a یا b»
- `re.I`: بزرگ و کوچک بودن حروف مهم نیست

دو مثال: `£\s?\d+` مبلغ پوندی مثل `£100` را می‌گیرد و `\b\d{5}\b` عددهای پنج‌رقمی مثل شماره‌ی سرویس پیامکی (`80062`) را.

</div>

```python
"""Chapter 02 / part G: hand-written rules vs the model. Disagreements are settled by MEASURED precision."""
import re

import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline

from ch02_common import SEED, hashed_features, load_sms

df = load_sms().drop_duplicates("text").reset_index(drop=True)
rest, test = train_test_split(df, test_size=0.2, stratify=df.y, random_state=SEED)
train, val = train_test_split(rest, test_size=0.25, stratify=rest.y, random_state=SEED)

RULES = {
    "money_word": re.compile(r"\b(?:free|win|won|prize|claim|cash|guaranteed|urgent)\b", re.I),
    "pound_amount": re.compile(r"£\s?\d+"),
    "short_code": re.compile(r"\b\d{5}\b"),
    "url": re.compile(r"(?:www\.|https?://)", re.I),
    "call_number": re.compile(r"\bcall\b.*\b\d{9,}\b", re.I),
}


def rule_hits(texts: pd.Series) -> pd.DataFrame:
    return pd.DataFrame({name: texts.str.contains(rx) for name, rx in RULES.items()})


# 1) Measure every rule on the validation set (never on test).
hits_val = rule_hits(val.text)
print("rule              fires  precision  recall(spam)")
for name in RULES:
    fired = hits_val[name]
    prec = val.y[fired].mean() if fired.any() else float("nan")
    rec = fired[val.y == 1].mean()
    print(f"{name:16s} {int(fired.sum()):5d}  {prec:9.3f}  {rec:.3f}")

# 2) Combine: a message is 'rule spam' if a rule with precision >= 0.9 on validation fires.
good = [n for n in RULES if hits_val[n].any() and val.y[hits_val[n]].mean() >= 0.9]
print("rules kept (precision >= 0.9 on validation):", good)

model = make_pipeline(hashed_features(), LogisticRegression(C=10, max_iter=1000))
model.fit(train.text, train.y)


def frame(part: pd.DataFrame) -> pd.DataFrame:
    out = part.copy()
    out["rule"] = rule_hits(part.text)[good].any(axis=1).astype(int)
    out["model"] = (model.predict_proba(part.text)[:, 1] >= 0.5).astype(int)
    return out


v, t = frame(val), frame(test)

# 3) Disagreement table on validation: in each (rule, model) cell, what share is really spam?
cells = v.groupby(["rule", "model"]).y.agg(n="size", spam_share="mean")
print("\nvalidation cells (rule, model):\n", cells.round(3))

# Decision per cell = majority label observed on validation (spam_share > 0.5).
verdict = (cells.spam_share > 0.5).astype(int).to_dict()
t["combined"] = [verdict.get((r, m), m) for r, m in zip(t.rule, t.model)]


def report(name: str, pred) -> None:
    tp = int(((pred == 1) & (t.y == 1)).sum())
    fp = int(((pred == 1) & (t.y == 0)).sum())
    fn = int(((pred == 0) & (t.y == 1)).sum())
    print(f"{name:10s} precision={tp / (tp + fp):.3f} recall={tp / (tp + fn):.3f} (tp={tp}, fp={fp}, fn={fn})")


print("\nTEST set:")
report("rules", t.rule)
report("model", t.model)
report("combined", t.combined)
print("\ntest disagreements:", int((t.rule != t.model).sum()), "messages; examples:")
for _, row in t[t.rule != t.model].head(4).iterrows():
    print(f"  rule={row.rule} model={row.model} truth={row.y} | {row.text[:70]!r}")
```

```bash
uv run python code/ch02_g_rules_vs_model.py
```

```text
rule              fires  precision  recall(spam)
money_word          89      0.764  0.523
pound_amount        42      1.000  0.323
short_code          49      1.000  0.377
url                 30      0.967  0.223
call_number         38      1.000  0.292
rules kept (precision >= 0.9 on validation): ['pound_amount', 'short_code', 'url', 'call_number']

validation cells (rule, model):
               n  spam_share
rule model                 
0    0      907       0.007
     1       20       0.900
1    0        9       1.000
     1       98       0.990

TEST set:
rules      precision=0.981 recall=0.779 (tp=102, fp=2, fn=29)
model      precision=0.982 recall=0.855 (tp=112, fp=2, fn=19)
combined   precision=0.967 recall=0.908 (tp=119, fp=4, fn=12)

test disagreements: 28 messages; examples:
  rule=0 model=1 truth=1 | 'FreeMsg Hey U, i just got 1 of these video/pic fones, reply WILD to th'
  rule=0 model=1 truth=1 | 'Tone Club: Your subs has now expired 2 re-sub reply MONOC 4 monos or P'
  rule=0 model=1 truth=1 | 'You will recieve your tone within the next 24hrs. For Terms and condit'
  rule=0 model=1 truth=0 | 'Glad to see your reply.'
```

<div dir="rtl">

- قانون `money_word` (کلماتی مثل free و win) فقط precision برابر 0.764 دارد و کنار گذاشته شد؛ چهار قانون دیگر نگه داشته شدند.
- روی test: قانون‌ها به‌تنهایی precision برابر 0.981 و recall برابر 0.779 دارند، مدل 0.982 و 0.855، و ترکیب 0.967 و 0.908.
- ترکیب recall را از 0.855 به 0.908 رساند (7 spam بیشتر) و در عوض 2 [false positive](12-glossary.md#term-false-positive) بیشتر آورد؛ false positive یعنی پیام عادی که اشتباهاً spam خوانده شد (4 در برابر 2). اینکه این معامله به درد تو بخورد یا نه، به هزینه‌ی خطا بستگی دارد. مهم این است که تصمیم با عدد گرفته شد.
- خواندن جدول: هر ردیف یک ترکیب `(rule, model)` است. مثلاً <bdi>`(0, 1)`</bdi>: قانون چیزی نگرفته ولی مدل «spam» گفته؛ 20 پیام این‌طورند و 90 درصدشان واقعاً spam است، پس در آن خانه مدل درست می‌گوید و جواب ترکیبی spam می‌شود. <bdi>`(0, 0)`</bdi>: 907 پیام با فقط 0.7 درصد spam، پس ham. نتیجه: ترکیب عملاً «قانون یا مدل» است (اگر هرکدام spam بگوید، spam).
- `tp` و `fp` و `fn` همان درست‌مثبت، مثبت‌اشتباه و مثبت‌ازدست‌رفته‌اند ([فصل 1](01-stats-ml-fundamentals.md#confusion-matrix)).
- خانه‌ی `(rule=1, model=0)` فقط 9 نمونه دارد و تخمینش پرنویز است. در پروژه‌ی واقعی با داده‌ی بیشتر یا [cross-validation](12-glossary.md#term-cross-validation) ([فصل 1](01-stats-ml-fundamentals.md#cross-validation)) این جدول را بسنج. cross-validation یعنی داده را چند بخش کنیم و هر بار یک بخش را کنار بگذاریم تا امتحان کند. میانگین چند نمره از یک نمره‌ی شانسی پایدارتر است، و برای خانه‌ی 9 نمونه‌ای همین پایداری لازم است.

</div>

<a id="sec-7"></a>

<div dir="rtl">

## 7. چک‌لیست ارزیابی درست

</div>

<div dir="rtl">

- متن‌های تکراری را قبل از split حذف کن و بین train و test هم هم‌پوشانی را بررسی کن.
- با split سه‌تایی کار کن: threshold و قانون‌ها را روی validation انتخاب کن و فقط یک بار روی test گزارش بده.
- از precision، recall و macro-F1 (یا AP) استفاده کن، نه فقط accuracy.
- همیشه با یک baseline ساده مقایسه کن (کلاس اکثریت یا یک قانون).
- coverage و دقت جواب‌های داده‌شده را کنار هم گزارش بده.
- اگر داده در طول زمان تغییر می‌کند، به‌جای split تصادفی از split زمانی استفاده کن: train را از گذشته و test را از آینده‌ی آن بگیر، چون در production هم مدل با داده‌ی بعد از آموزش روبه‌رو می‌شود ([split زمانی](01-stats-ml-fundamentals.md#temporal-split) و [فصل 9](09-model-lifecycle.md)).
- همان normalization آموزش را در production اجرا کن.

</div>

<a id="sec-8"></a>

<div dir="rtl">

## 8. اشتباه‌های رایج

</div>

<div dir="rtl">

1. **vocabulary را روی کل داده fit کردن** (قبل از split). با `HashingVectorizer` این مشکل اصلاً وجود ندارد، چون vocabulary ندارد. با `TfidfVectorizer` وجود دارد. [TF-IDF](12-glossary.md#term-tf-idf) (در [فصل 3](03-fuzzy-matching.md#similarity-measures) توضیح داده شده) به هر n-gram وزنی می‌دهد که به کمیابی‌اش در کل داده بستگی دارد (n-gram کمیاب وزن بیشتری می‌گیرد). برای حساب این وزن باید کل داده را دید، و اگر test هم در آن باشد، اطلاعات test به آموزش نشت می‌کند.
2. **تنظیم threshold روی test.**
3. **اعتماد به split رسمی** بدون بررسی هم‌پوشانی. در بخش 5 دیدی که چقدر می‌تواند خراب باشد.
4. **اشتباه گرفتن خروجی `predict_proba` با احتمال واقعی.** ممکن است مدل بگوید «80٪ مطمئنم»، اما در عمل فقط 60٪ این پیش‌بینی‌ها درست باشد (به این می‌گویند [calibrated](12-glossary.md#term-calibration) نبودن). خروجی `LogisticRegression` معمولاً خوب است ولی تضمینی نیست؛ و در `SGDClassifier` چندکلاسه احتمال‌ها از نتیجه‌ی one-vs-rest با یک نرمال‌سازی ساده ساخته می‌شوند و غالباً calibrated نیستند (با `class_weight` هم همین‌طور). در [فصل 8](08-calibration.md) یاد می‌گیریم چطور این عددها را راست‌گو کنیم.
5. **normalization متفاوت بین train و production.**
6. **تکیه‌ی بیش‌ازحد به accuracy** در داده‌ی نامتوازن.
7. **انتخاب threshold بدون اندازه‌گیری.** عدد threshold باید از coverage و دقت روی validation بیاید، نه از حدس.

</div>

<a id="sec-9"></a>

<div dir="rtl">

## 9. تمرین‌ها

</div>

<div dir="rtl">

هر تمرین را اول خودت امتحان کن (کد درس‌های بالا را کپی و تغییر بده)، بعد جواب را باز کن. کد کامل همه‌ی جواب‌ها با خروجی‌شان در انتهای این بخش و در `code/ch02_h_exercises.py` هست و تمرین‌های خبری (1 و 4) چند دقیقه طول می‌کشند.

</div>

<div dir="rtl">

**تمرین 1.** `n_features` را روی <bdi>`2**8`</bdi>، <bdi>`2**12`</bdi> و <bdi>`2**16`</bdi> بگذار و macro-F1 عنوان‌های خبری را مقایسه کن. (راهنما: `hashed_features(n)` را با nهای مختلف بساز و برای سرعت فقط 20 هزار عنوان آموزشی بگیر.) چرا کوچک‌ترین مقدار بدتر است؟

</div>

<details>
<summary dir="rtl">راه‌حل</summary>

<div dir="rtl">

macro-F1 برابر 0.365 و 0.543 و 0.621 شد (با 20 هزار عنوان آموزشی). با 256 bucket در هر بلوک، تعداد بسیار زیادی n-gram در هم می‌افتند و مدل نمی‌تواند بین آن‌ها فرق بگذارد. برای فارسی، که n-gramهای متنوع زیادی دارد، تا <bdi>`2**16`</bdi> هنوز بهتر می‌شود. در بخش 3 با <bdi>`2**18`</bdi> و کل داده 0.690 گرفتیم. نکته: این اعداد با 20 هزار عنوان گرفته شده‌اند و با اعداد بخش 3 (81 هزار عنوان) مستقیماً قابل مقایسه نیستند.

</div>

</details>

<div dir="rtl">

**تمرین 2.** مدل SMS را با `partial_fit` و ده [mini-batch](12-glossary.md#term-mini-batch) (تکه‌های کوچکی از داده که یکی‌یکی به مدل داده می‌شوند) بیاموز و AP را بعد از batchهای 1، 5 و 10 ببین. این برای چه سناریویی به درد می‌خورد؟

</div>

<details>
<summary dir="rtl">راه‌حل</summary>

<div dir="rtl">

AP بعد از batch اول 0.921، بعد از پنجم 0.966 و بعد از دهم 0.963 شد. چون `HashingVectorizer` بی‌حالت است، لازم نیست قبل از شروع کل داده را ببینی؛ هر batch جدید که برسد (مثلاً برچسب‌های تازه‌ی انسانی) مدل را به‌روز می‌کنی. نکته: در اولین فراخوانی `partial_fit` باید `classes=[0, 1]` را بدهی (در مستندات آمده که این آرگومان در فراخوانی اول لازم است). به‌روزرسانی تدریجی به ترتیب داده حساس است و آخرین batch بیشترین اثر را دارد؛ پس همیشه روی یک test ثابت بسنج.

</div>

</details>

<div dir="rtl">

**تمرین 3.** در `normalize_fa` نیم‌فاصله (ZWNJ) را به‌جای فاصله حذف کن و macro-F1 نظرهای فارسی را مقایسه کن. نتیجه چه می‌گوید؟

</div>

<details>
<summary dir="rtl">راه‌حل</summary>

<div dir="rtl">

در هر دو حالت macro-F1 برابر 0.744 شد؛ در این داده فرقی نیست، چون char n-gramها هر دو شکل را تا حدی پوشش می‌دهند. ولی انتخاب باید **ثابت و مستند** باشد: مهم نیست کدام، فقط باید train و production یکی باشند. توجه: این تمرین با یک split ساده‌تر (فقط حذف تکراری‌ها بر اساس متن خام) اجرا شده، پس عدد با بخش 5 فرق دارد.

</div>

</details>

<div dir="rtl">

**تمرین 4.** بازه‌ی n-gramهای char را عوض کن: <bdi>`(2, 3)`</bdi>، <bdi>`(3, 5)`</bdi> و <bdi>`(4, 6)`</bdi>. کدام بهتر است؟ (راهنما: `HashingVectorizer(analyzer="char_wb", ngram_range=(lo, hi), ...)` را مستقیم بساز.)

</div>

<details>
<summary dir="rtl">راه‌حل</summary>

<div dir="rtl">

macro-F1 برابر 0.571، 0.597 و 0.604 شد (با 20 هزار عنوان آموزشی و فقط ویژگی‌های char، بدون word). احتمالاً n-gramهای بلندتر کلمه‌های کامل و ترکیب‌های رایج را بهتر می‌گیرند (این توضیح یک فرضیه است و جداگانه آزمایش نشده). تفاوت <bdi>`(3, 5)`</bdi> و <bdi>`(4, 6)`</bdi> کوچک است (حدود 0.007)، پس انتخاب پیش‌فرض ما معقول بود. با یک بار اجرا نمی‌شود نتیجه گرفت که <bdi>`(4, 6)`</bdi> همیشه بهتر است.

</div>

</details>

<div dir="rtl">

**تمرین 5 (فکری).** اگر validation فقط 20 پیام spam داشت، چرا انتخاب threshold برای precision برابر 0.99 خطرناک است و چه می‌کنی؟

</div>

<details>
<summary dir="rtl">راه‌حل</summary>

<div dir="rtl">

با 20 نمونه، یک اشتباه precision را حدود 5 درصد تکان می‌دهد و threshold تقریباً تصادفی انتخاب می‌شود. چهار راه‌حل داریم:

1. cross-validation و ساختن پیش‌بینی‌های [out-of-fold](12-glossary.md#term-out-of-fold) (پیش‌بینی هر نمونه با مدلی که آن نمونه را ندیده). این‌طور همه‌ی داده برای انتخاب threshold استفاده می‌شود. `TunedThresholdClassifierCV` با `cv=5` همین کار را می‌کند.
2. گزارش بازه‌ی اطمینان (confidence interval، یعنی یک بازه به‌جای یک عدد تنها) برای precision. مثلاً با [bootstrap](12-glossary.md#term-bootstrap): چند صد بار از همین 20 نمونه‌ی validation **با جایگذاری** (یعنی هر نمونه را بعد از انتخاب دوباره برمی‌گردانی تا شاید تکراری هم انتخاب شود) یک مجموعه‌ی 20تایی جدید بساز، precision هرکدام را حساب کن و ببین عدد چقدر بالا و پایین می‌رود.
3. هدف محافظه‌کارانه‌تر.
4. اندازه‌گیری در production با shadow mode (اجرای بی‌صدای مدل جدید کنار مدل فعال و فقط ثبت جوابش؛ جزئیات در [فصل 8](08-calibration.md) و [فصل 9](09-model-lifecycle.md)).

</div>

</details>

<details>
<summary dir="rtl">کد کامل راه‌حل‌ها و خروجی (code/ch02_h_exercises.py)</summary>

```python
"""Chapter 02: solutions to the exercises (each section is independent)."""
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import HashingVectorizer
from sklearn.linear_model import LogisticRegression, SGDClassifier
from sklearn.metrics import average_precision_score, f1_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline

from ch02_common import SEED, ZWNJ, hashed_features, load_dksf, load_news, load_sms, normalize_fa

# ---- Exercise 1 (Persian news): how many hash buckets do we really need?
# A 20 000-title random sample of the training split keeps the run short.
news = load_news()
train_news = news["train"].sample(20_000, random_state=SEED)
dev_news = news["dev"]
tr_norm, dev_norm = train_news.title.map(normalize_fa), dev_news.title.map(normalize_fa)

print("Exercise 1: n_features vs macro-F1 (news titles, dev, 20k training titles)")
for n in (2**8, 2**12, 2**16):
    m = make_pipeline(hashed_features(n), SGDClassifier(loss="log_loss", alpha=1e-6, max_iter=20,
                                                         tol=None, random_state=SEED))
    m.fit(tr_norm, train_news.y)
    f1 = f1_score(dev_news.y, m.predict(dev_norm), average="macro")
    print(f"  n_features=2**{int(np.log2(n)):2d} (per block)  macro-F1={f1:.3f}")

# ---- Exercise 2 (SMS): online learning. Feed the model in mini-batches with partial_fit.
sms = load_sms().drop_duplicates("text").reset_index(drop=True)
train, test = train_test_split(sms, test_size=0.2, stratify=sms.y, random_state=SEED)

print("\nExercise 2: SGDClassifier.partial_fit in 10 batches (SMS)")
vec = hashed_features(2**18)  # stateless: no fit needed
clf = SGDClassifier(loss="log_loss", alpha=1e-5, random_state=SEED)
rng = np.random.default_rng(SEED)
order = rng.permutation(len(train))
for i, idx in enumerate(np.array_split(order, 10), start=1):
    batch = train.iloc[idx]
    clf.partial_fit(vec.transform(batch.text), batch.y, classes=[0, 1])
    if i in (1, 5, 10):
        ap = average_precision_score(test.y, clf.predict_proba(vec.transform(test.text))[:, 1])
        print(f"  after batch {i:2d}: AP={ap:.3f}")

# ---- Exercise 3 (Persian reviews): ZWNJ -> space or removed?
print("\nExercise 3: ZWNJ replaced by space vs removed (Persian reviews, macro-F1)")
official_train, official_test = load_dksf()
pool = pd.concat([official_train, official_test], ignore_index=True).drop_duplicates("text")
tr, te = train_test_split(pool, test_size=0.2, stratify=pool.label, random_state=SEED)
for name, fn in [("space", normalize_fa),
                 ("removed", lambda s: normalize_fa(s.replace(ZWNJ, "")))]:
    m = make_pipeline(hashed_features(2**18), LogisticRegression(C=5, max_iter=300))
    m.fit(tr.text.map(fn), tr.label)
    f1 = f1_score(te.label, m.predict(te.text.map(fn)), average="macro")
    print(f"  ZWNJ {name:8s} macro-F1={f1:.3f}")

# ---- Exercise 4 (Persian news): which char n-gram sizes work best?
print("\nExercise 4: char n-gram range vs macro-F1 (news titles, dev, 20k training titles)")
for lo, hi in [(2, 3), (3, 5), (4, 6)]:
    hv = HashingVectorizer(analyzer="char_wb", ngram_range=(lo, hi), n_features=2**18,
                           alternate_sign=False, norm="l2")
    clf = SGDClassifier(loss="log_loss", alpha=1e-6, max_iter=20, tol=None, random_state=SEED)
    clf.fit(hv.transform(tr_norm), train_news.y)
    f1 = f1_score(dev_news.y, clf.predict(hv.transform(dev_norm)), average="macro")
    print(f"  char_wb ({lo}, {hi})  macro-F1={f1:.3f}")
```

```text
Exercise 1: n_features vs macro-F1 (news titles, dev, 20k training titles)
  n_features=2** 8 (per block)  macro-F1=0.365
  n_features=2**12 (per block)  macro-F1=0.543
  n_features=2**16 (per block)  macro-F1=0.621

Exercise 2: SGDClassifier.partial_fit in 10 batches (SMS)
  after batch  1: AP=0.921
  after batch  5: AP=0.966
  after batch 10: AP=0.963

Exercise 3: ZWNJ replaced by space vs removed (Persian reviews, macro-F1)
  ZWNJ space    macro-F1=0.744
  ZWNJ removed  macro-F1=0.744

Exercise 4: char n-gram range vs macro-F1 (news titles, dev, 20k training titles)
  char_wb (2, 3)  macro-F1=0.571
  char_wb (3, 5)  macro-F1=0.597
  char_wb (4, 6)  macro-F1=0.604
```

</details>

<a id="sec-10"></a>

<div dir="rtl">

> **قدم بعد:** در این فصل با نرمال‌سازی فارسی و `char_wb n-gram` متن‌ها را دسته‌بندی کردیم. در [فصل 3: تطبیق فازی نام‌ها و خوشه‌بندی](03-fuzzy-matching.md) دقیقاً همین ابزارها (به‌اضافه‌ی معیارهای شباهت رشته‌ای و blocking) را برای پیداکردن نام‌های تکراری و یکسان‌سازی رکوردهای کثیف به کار می‌بریم.

## منابع

</div>

<div dir="rtl">

مستندات و مجموعه‌داده‌هایی که برای نوشتن این فصل با نسخه‌ی فعلی (scikit-learn 1.9.1) بررسی شدند:

- [sklearn: HashingVectorizer](https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.HashingVectorizer.html)
- [sklearn: Text feature extraction (راهنمای کاربر)](https://scikit-learn.org/stable/modules/feature_extraction.html)
- [sklearn: FeatureUnion](https://scikit-learn.org/stable/modules/generated/sklearn.pipeline.FeatureUnion.html)
- [sklearn: LogisticRegression](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LogisticRegression.html)
- [sklearn: SGDClassifier](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.SGDClassifier.html) و [راهنمای SGD](https://scikit-learn.org/stable/modules/sgd.html)
- [sklearn: TunedThresholdClassifierCV](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.TunedThresholdClassifierCV.html) و [راهنمای tuning decision threshold](https://scikit-learn.org/stable/modules/classification_threshold.html)
- [sklearn: precision_recall_curve](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.precision_recall_curve.html)
- [sklearn: f1_score (macro)](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.f1_score.html)
- [sklearn: murmurhash3_32](https://scikit-learn.org/stable/modules/generated/sklearn.utils.murmurhash3_32.html)
- [PnSummary روی Hugging Face](https://huggingface.co/datasets/HooshvareLab/pn_summary)
- [UCI: SMS Spam Collection (CC BY 4.0)](https://archive.ics.uci.edu/dataset/228/sms+spam+collection)
- [Hugging Face: hezarai/sentiment-dksf](https://huggingface.co/datasets/hezarai/sentiment-dksf)
- [hazm روی PyPI](https://pypi.org/project/hazm/)
- [Wikipedia: Zero-width non-joiner](https://en.wikipedia.org/wiki/Zero-width_non-joiner)
- [Unicode: Arabic block (U+0600)](https://www.unicode.org/charts/PDF/U0600.pdf)

</div>

<!-- nav-footer -->
---

<div dir="rtl">

قبلی: [فصل 1: آمار و مبانی ML از صفر](01-stats-ml-fundamentals.md) · [فهرست دوره](README.md) · بعدی: [فصل 3: تطبیق فازی نام‌ها، entity resolution و خوشه‌بندی](03-fuzzy-matching.md)

<sub>[یادستان](https://yaadestan.com) — <bdi>https://yaadestan.com</bdi></sub>

</div>
<!-- /nav-footer -->

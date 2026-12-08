<div dir="rtl">

# فصل 1: آمار و مبانی ML از صفر

> **هدف این فصل:** ابزارهای ذهنی‌ای را که فصل‌های بعد به کار می‌برند یک‌جا و عملی یاد بگیری: [میانگین](12-glossary.md#term-mean) و [median](12-glossary.md#term-median)، [quantile](12-glossary.md#term-percentile)، روش‌های [robust](12-glossary.md#term-robust)، احتمال و [Bayes](12-glossary.md#term-bayes)، تابع [sigmoid](12-glossary.md#term-sigmoid)، [n-gram](12-glossary.md#term-ngram)، جدا کردن داده برای آموزش و آزمون ([split](12-glossary.md#term-split))، [overfitting](12-glossary.md#term-overfitting)، [cross-validation](12-glossary.md#term-cross-validation)، معیارهای ارزیابی (metric) و [baseline](12-glossary.md#term-baseline). هر مفهوم یک مثال کوچک دارد که همان لحظه اجرا می‌کنی.

پیش‌نیاز: [فصل 0 (راه‌اندازی)](00-setup.md) و [فصل 0a (پایتون برای داده)](00a-python-for-data.md) که [numpy](12-glossary.md#term-numpy) و [pandas](12-glossary.md#term-pandas) را یاد می‌دهد. اگر `df["col"].str.len()` برایت آشنا نیست، اول آن فصل را بخوان.

این فصل طولانی است، ولی لازم نیست یک‌نفس بخوانی. پنج بخش دارد و هر بخش یک اسکریپت دارد که کنار متن اجرایش می‌کنی. اگر مفهومی را از قبل بلدی، فقط اسکریپتش را اجرا کن و خروجی را ببین.

| بخش | مفاهیم | اسکریپت |
|---|---|---|
| الف | mean، median، [variance](12-glossary.md#term-standard-deviation)، quantile، آمار robust، توزیع، [correlation](12-glossary.md#term-correlation) | `ch01_a_descriptive.py` |
| ب | احتمال، Bayes، sigmoid | `ch01_b_probability.py` |
| ج | [واژگان](12-glossary.md#term-vocabulary) ML، n-gram و [ZWNJ](12-glossary.md#term-zwnj) | `ch01_c_ngrams.py` |
| د | split، [leakage](12-glossary.md#term-leakage)، overfitting، cross-validation | `ch01_d_splits_overfit.py` |
| هـ | معیارهای ارزیابی، baseline، [seasonality](12-glossary.md#term-seasonality) | `ch01_e_metrics.py` |

</div>

<!-- data-box: dksf-sentiment,sms-spam,bike-sharing,telco-churn -->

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

| `sms-spam` | SMS Spam Collection (en) |
|---|---|
| Source page | <https://archive.ics.uci.edu/dataset/228/sms+spam+collection> |
| Direct file URL | <https://archive.ics.uci.edu/static/public/228/sms+spam+collection.zip> |
| Licence | CC BY 4.0 - <https://creativecommons.org/licenses/by/4.0/> |
| Size | 203.4 KB download, 483.8 KB on disk |
| Command | `uv run python code/get_data.py sms-spam` |
| Manual download | save as `data/sms-spam/sms+spam+collection.zip`; then unzip it inside `data/sms-spam/` and delete the zip, so that these files exist: `SMSSpamCollection`, `readme` |
| Offline copy | `datasets/sms-spam/` is tracked in git (the licence allows redistribution), so the scripts also work offline |

| `bike-sharing` | Bike Sharing (Capital Bikeshare, Washington DC) (en) |
|---|---|
| Source page | <https://archive.ics.uci.edu/dataset/275/bike+sharing+dataset> |
| Direct file URL | <https://archive.ics.uci.edu/static/public/275/bike+sharing+dataset.zip> |
| Licence | CC BY 4.0 - <https://creativecommons.org/licenses/by/4.0/> |
| Size | 280.0 KB download, 1.2 MB on disk |
| Command | `uv run python code/get_data.py bike-sharing` |
| Manual download | save as `data/bike-sharing/bike+sharing+dataset.zip`; then unzip it inside `data/bike-sharing/` and delete the zip, so that these files exist: `Readme.txt`, `day.csv`, `hour.csv` |
| Offline copy | `datasets/bike-sharing/` is tracked in git (the licence allows redistribution), so the scripts also work offline |

| `telco-churn` | Telco Customer Churn (IBM sample data) (en) |
|---|---|
| Source page | <https://github.com/IBM/telco-customer-churn-on-icp4d> |
| Direct file URL | <https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv> |
| Licence | Not stated for the data (the IBM repository itself is Apache-2.0) - <https://github.com/IBM/telco-customer-churn-on-icp4d> |
| Size | 970.5 KB download, 970.5 KB on disk |
| Command | `uv run python code/get_data.py telco-churn` |
| Manual download | save as `data/telco-churn/Telco-Customer-Churn.csv` |
| Offline copy | none (the licence does not clearly allow redistribution, so the data is only downloaded) |

<div dir="rtl">

اگر دانلود خودکار جواب نداد (فیلتر، proxy، آفلاین)، فایل‌ها را با مرورگر از «Direct file URL» بگیر و دقیقاً در مسیر `data/<name>/` بگذار (اگر فایل zip است، آن را داخل همان پوشه باز کن)؛ بعد `uv run python code/get_data.py --verify` را اجرا کن تا هش فایل‌ها چک شود. نسخه‌ی آفلاین مجموعه‌داده‌هایی که مجوزشان اجازه می‌دهد در پوشه‌ی `datasets/` هست و اسکریپت‌ها در نبود `data/` خودکار از آن استفاده می‌کنند.

</div>

<!-- /data-box -->

<div dir="rtl">

### فایل کمکی مشترک: `ch01_common.py`

اسکریپت‌های این فصل داده را با چند تابع کوچک از `code/ch01_common.py` می‌خوانند. کل فایل را پایین ببین؛ لازم نیست جزئیاتش را حفظ کنی. هر تابع یک DataFrame برمی‌گرداند:

- `load_dksf_train()`: نظرهای فارسی (ستون‌های `text` و `label`).
- `load_sms()`: پیامک‌های انگلیسی (ستون `y` برابر 1 یعنی spam).
- `load_bike_day()`: داده‌ی روزانه‌ی دوچرخه (ستون `dteday` تاریخ است).
- `load_telco()`: جدول Telco.

چند نکته درباره‌ی کد:

- در فایل خام Telco ستون `TotalCharges` متن است و برای چند مشتری خالی. `pd.to_numeric(..., errors="coerce")` آن را عدد می‌کند و هر جای خالی را `NaN` می‌گذارد.
- در `load_sms`، `quoting=3` یعنی علامت نقل‌قول را حرف معمولی بخوان (پیامک‌ها گاهی `"` دارند).
- `SEED` همان عدد ثابت 42 از `common.py` است.
- بلوک `sys.stdout.reconfigure` فقط برای چاپ درست فارسی در کنسول ویندوز است ([فصل 0](00-setup.md)).

</div>

```python
"""Small loaders shared by the chapter 01 scripts."""
from __future__ import annotations

import sys

import pandas as pd

from common import SEED, dataset_dir, dataset_file

# Windows consoles default to cp1252: make printing Persian text safe.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def load_dksf_train() -> pd.DataFrame:
    """Digikala/SnappFood comments. label: 0 negative, 1 positive, 2 neutral."""
    path = dataset_file("dksf-sentiment", "train.parquet")
    return pd.read_parquet(path)


def load_sms() -> pd.DataFrame:
    folder = dataset_dir("sms-spam")
    df = pd.read_csv(folder / "SMSSpamCollection", sep="\t", header=None,
                     names=["label", "text"], quoting=3, encoding="utf-8")
    df["y"] = (df["label"] == "spam").astype(int)
    return df


def load_bike_day() -> pd.DataFrame:
    folder = dataset_dir("bike-sharing")
    return pd.read_csv(folder / "day.csv", parse_dates=["dteday"])


def load_telco() -> pd.DataFrame:
    path = dataset_file("telco-churn", "Telco-Customer-Churn.csv")
    df = pd.read_csv(path)
    df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce")
    return df
```

---

<div dir="rtl">

<a id="sec-1"></a>

## بخش الف: توصیف داده با آمار

داده‌ی این بخش نظرهای فارسی مشتری‌های دیجی‌کالا و اسنپ‌فود است (`hezarai/sentiment-dksf`؛ حدود 28 هزار نظر در بخش آموزشی). فعلاً فقط طول نظرها، یعنی تعداد کلمه‌های هر نظر، را بررسی می‌کنیم. مجوز این مجموعه‌داده در صفحه‌اش ذکر نشده است، پس فقط برای آموزش استفاده می‌شود.

<a id="mean-vs-median"></a>

### میانگین در برابر median

**میانگین** (mean) مجموع داده‌ها تقسیم بر تعدادشان است. **median** (میانه) مقدار وسطی است که بعد از مرتب‌کردن داده‌ها به دست می‌آید. مثال: زمان پاسخ پنج درخواست، به ثانیه:

</div>

```text
values = [10, 12, 11, 13, 500]
mean   = (10 + 12 + 11 + 13 + 500) / 5 = 109.2
median = sorted -> [10, 11, 12, 13, 500] -> middle = 12
```

![پنج زمان پاسخ: یک مقدار پرت میانگین را به 109 می‌کشد ولی median روی 12 می‌ماند](figures/ch01_mean_median.png)

<div dir="rtl">

یک مقدار پرت ([outlier](12-glossary.md#term-outlier)، یعنی داده‌ی بسیار دور از بقیه) میانگین را به 109 رساند، ولی median هنوز 12 است و وضعیت «معمولی» را درست نشان می‌دهد. (اگر تعداد داده‌ها زوج باشد، median میانگین دو عدد وسطی است؛ در بخش breakdown خروجی همین بخش، median دوازده عدد 10.5 می‌شود.) قاعده‌ی سرانگشتی: اگر توزیع کج است یا outlier داری، median را گزارش کن؛ میانگین فقط برای داده‌های متقارن و تمیز خوب است.

<a id="variance-std"></a>

### Variance و standard deviation

میانگین می‌گوید داده‌ها دور چه عددی جمع شده‌اند؛ variance و std می‌گویند داده‌ها چقدر از آن عدد دورند. دو کلاس را در نظر بگیر که میانگین نمره‌ی هر دو 15 است: در یکی همه بین 14 و 16 گرفته‌اند و در دیگری نمره‌ها از 5 تا 20 پخش‌اند. میانگین این تفاوت را نشان نمی‌دهد، ولی std نشان می‌دهد.

یک مثال واقعی: تیم پشتیبانی تعداد تیکت‌های هر روز را در 8 روز گذشته شمرده است. میانگین 5 تیکت در روز است. مدیر تیم برای برنامه‌ریزی شیفت‌ها فقط میانگین را نمی‌خواهد؛ می‌خواهد بداند در یک روز «معمولی» تعداد تیکت‌ها چقدر بالا و پایین می‌رود. std همین را جواب می‌دهد.

برای حساب کردنش سه قدم برمی‌داریم:

1. فاصله‌ی هر روز از میانگین را حساب کن. روزی که 2 تیکت داشته 3 تا کمتر از میانگین است:

```text
2 - 5 = -3
```

2. هر فاصله را به توان دو برسان. اگر این کار را نکنیم، فاصله‌های منفی و مثبت همدیگر را خنثی می‌کنند و جمعشان صفر می‌شود:

```text
(-3)² = 9
```

3. از این مربع‌ها میانگین بگیر. حاصل **[variance](12-glossary.md#term-standard-deviation)** (واریانس) است.

ایراد variance این است که واحدش هم به توان دو رفته است: اینجا واحدش «تیکت به توان دو» است که معنای روشنی ندارد. برای همین از آن جذر می‌گیریم. حاصل **standard deviation** (std یا انحراف معیار) است. واحدش همان «تیکت» است و تقریباً می‌گوید هر روز معمولاً چقدر با میانگین فرق دارد:

</div>

```text
tickets  = [2, 4, 4, 4, 5, 5, 7, 9]      mean = 5
distance = [-3, -1, -1, -1, 0, 0, 2, 4]  (value - mean)
squares  = [9, 1, 1, 1, 0, 0, 4, 16]     sum  = 32
variance = 32 / 8 = 4                    std  = 2
```

![چپ: دو کلاس با میانگین یکسان و پراکندگی متفاوت. راست: تیکت‌های هر روز، فاصله‌شان از میانگین و نوار یک std](figures/ch01_std.png)

<div dir="rtl">

یعنی روزهای معمولی حدود 3 تا 7 تیکت دارند (5 منهای 2 تا 5 به‌علاوه‌ی 2). اگر فردا 15 تیکت بیاید، خیلی بیرون از این بازه است و ارزش بررسی دارد. فصل [تشخیص ناهنجاری](04-anomaly-detection.md) دقیقاً روی همین ایده ساخته شده است.

#### تقسیم بر 8 یا بر 7؟

در قدم سوم بر 8 (تعداد روزها) تقسیم کردیم. این فقط وقتی درست است که همین 8 روز تمام چیزی باشد که برایت مهم است؛ مثلاً گزارشی که فقط درباره‌ی همین هفته است.

ولی معمولاً هدف چیز دیگری است: می‌خواهیم از این 8 روز درباره‌ی **همه‌ی روزهای آینده** نتیجه بگیریم. در این حالت این 8 روز فقط یک **نمونه** است و بر 7 (یعنی تعداد منهای یک) تقسیم می‌کنیم:

</div>

```text
variance = 32 / 7 ≈ 4.57      std ≈ 2.14
```

<div dir="rtl">

چرا بر 7؟ میانگین 5 را از همین 8 روز حساب کردیم، پس دقیقاً وسط همین 8 عدد قرار گرفته و فاصله‌ها از آن کمترین مقدار ممکن‌اند. میانگین واقعی همه‌ی روزها شاید 6 باشد، نه 5. اگر فاصله‌ها را از 6 حساب کنیم، جمع مربع‌ها به‌جای 32 می‌شود 40. پس تقسیم بر 8 پراکندگی واقعی را کمی کمتر از واقع نشان می‌دهد و تقسیم بر 7 این کمبود را جبران می‌کند. وقتی داده زیاد است (مثلاً 1000 روز)، فرق تقسیم بر 1000 و 999 ناچیز است؛ این نکته فقط برای داده‌های کم مهم است.

در کتابخانه‌ها این «منهای چند» با پارامتر `ddof` تعیین می‌شود: تقسیم بر تعداد منهای `ddof`. دام رایج این است که numpy و pandas پیش‌فرض متفاوتی دارند و روی یک داده دو جواب می‌دهند:

</div>

```python
import numpy as np, pandas as pd
x = [2, 4, 4, 4, 5, 5, 7, 9]
np.std(x)            # 2.0   numpy: ddof=0, divides by 8
pd.Series(x).std()   # 2.14  pandas: ddof=1, divides by 7
```

<div dir="rtl">

برای اینکه غافلگیر نشویم، در کدهای این آموزش هرجا std نمونه لازم است `ddof=1` را صریح می‌نویسیم.

<a id="quantile"></a>

### Percentile و quantile

**Percentile** (صدک) یعنی «چند درصد داده‌ها از این مقدار کوچک‌ترند». p50 مقداری است که نیمی از داده‌ها از آن کوچک‌ترند (همان median) و p90 مقداری است که 90٪ داده‌ها از آن کوچک‌ترند.

مثال: زمان پاسخ یک API را برای 1000 درخواست اندازه گرفته‌ای. اگر p90 برابر 2 ثانیه باشد، 900 درخواست زودتر از 2 ثانیه جواب گرفته‌اند و 100 درخواست دیرتر. برای همین p90 و p99 را برای تعیین سقف سرعت یا ظرفیت به کار می‌برند.

**quantile** همان مفهوم است، فقط با مقیاس 0 تا 1 به‌جای 0 تا 100. پس quantile برابر 0.5 همان median است.

مثال محاسبه: برای ده عدد 1 تا 10، p25 چند است؟ ده عدد دقیقاً روی نقطه‌ی 25٪ نمی‌افتند، پس باید بین دو عدد درون‌یابی (interpolation) کرد. `numpy` به‌طور پیش‌فرض درون‌یابی خطی می‌کند. اول جایگاه p25 را پیدا می‌کنیم (شمارش جایگاه‌ها از صفر شروع می‌شود):

</div>

```text
position = 0.25 * (10 - 1) = 2.25
```

<div dir="rtl">

جایگاه 2 مقدار 3 دارد و جایگاه 3 مقدار 4. عدد 2.25 یعنی یک‌چهارم راه بین این دو:

</div>

```text
p25 = 3 + 0.25 * (4 - 3) = 3.25
```

<div dir="rtl">

روش‌های دیگری هم هست که در [فصل 7](07-quantile-suggestions.md) مقایسه شده‌اند.

p25 و p50 و p75 را **چارک** ([quartile](12-glossary.md#term-quartile)) می‌گویند (Q1 و Q2 و Q3). **[IQR](12-glossary.md#term-iqr)** فاصله‌ی p75 تا p25 است و نیمه‌ی میانیِ داده‌ها را می‌پوشاند. p90 و p99 برای «دُم» توزیع مهم‌اند؛ مثلاً برای تعیین سقف سرعت یا ظرفیت.

</div>

![عددهای 1 تا 10 روی یک خط با P25، P50، P75 و IQR](figures/ch01_percentile.png)

<div dir="rtl">

<a id="robust-statistics"></a>

### آمار robust: MAD، IQR، trimmed mean و breakdown point

روشی را **robust** (مقاوم) می‌گوییم که با چند داده‌ی خراب یا پرت زود از کار نیفتد. مثال: زمان حل تیکت‌های پشتیبانی معمولاً 1 تا 3 ساعت است، ولی یک تیکت فراموش‌شده 500 ساعت باز مانده. میانگین با همان یک تیکت خراب می‌شود، ولی median تقریباً تکان نمی‌خورد. سه ابزار اصلی:

- **[MAD](12-glossary.md#term-mad)** (median absolute deviation): جایگزین robust برای std است. توضیح و مثالش بعد از این فهرست آمده.
- **IQR**: همان‌طور که گفتیم.
- **[trimmed mean](12-glossary.md#term-winsorizing)**: میانگین، بعد از دور انداختن مثلاً 10٪ بالایی و 10٪ پایینی داده‌ها. از 100 داده یعنی 10 تای بزرگ‌ترین و 10 تای کوچک‌ترین را دور می‌ریزیم.

**MAD** را در سه قدم حساب می‌کنیم: median داده‌ها، فاصله‌ی هر داده از آن median (بدون علامت)، و بعد median این فاصله‌ها. مثال برای پنج عدد که یکی پرت است:

</div>

```text
data      = [1, 2, 3, 4, 100]
median    = 3
distances = [2, 1, 0, 1, 97]
MAD       = median(distances) = 1
```

<div dir="rtl">

مقدار پرت 100 تقریباً اثری روی MAD نگذاشت، در حالی که std را خیلی بزرگ می‌کرد. اگر MAD را در 1.4826 ضرب کنیم، با std یک توزیع نرمال قابل‌مقایسه می‌شود (در scipy با `scale="normal"`).

**Breakdown point** یعنی چند درصد از داده را می‌شود خراب کرد تا آماره کاملاً بی‌معنی شود. برای mean و std این عدد صفر است، چون یک داده‌ی پرت کافی است. برای median و MAD حدود 50٪ است. کد پایین همین را نشان می‌دهد: یازده عدد معمولی و یک 100000.

<a id="distributions"></a>

### توزیع‌ها و histogram

**[Histogram](12-glossary.md#term-histogram)** (هیستوگرام) یعنی شمردن داده‌ها در بازه‌های پشت‌سرهم. برای هر بازه یک میله می‌کشیم که ارتفاعش تعداد داده‌های همان بازه است. به هر بازه یک **[bin](12-glossary.md#term-bin)** («سطل») می‌گویند و به تقسیم داده به این بازه‌ها binning. مثلاً طول متن نظرها را در binهای 0 تا 5، 5 تا 10، 10 تا 20 و ... می‌شماریم. شکل کلی میله‌ها «توزیع» داده را نشان می‌دهد. سه شکل رایج را باید بشناسی:

- **نرمال** (زنگی و متقارن): mean و median تقریباً برابرند و حدود 68٪ داده‌ها در فاصله‌ی یک std از میانگین قرار دارند.
- **کج با دُم بلند** (right-skewed): مثل طول متن، مبلغ پرداخت یا زمان پاسخ. بیشتر داده‌ها کوچک‌اند و تعداد کمی خیلی بزرگ. mean از median بزرگ‌تر است. معمولاً با تبدیل `log1p` تقریباً نرمال می‌شود. `log1p` یعنی `log(1 + x)`؛ «1 +» برای این است که `log(0)` تعریف‌نشده نباشد. معیار اندازه‌گیری کجی، **[skewness](12-glossary.md#term-skewness)** است و نزدیک صفر یعنی متقارن.
- **شمارشی** (count) مثل «چند علامت تعجب در هر نظر» یا «چند تیکت در هر ساعت». توزیع **Poisson** مدل شمارش رویدادهای مستقل است و در آن mean و variance برابرند. اگر variance خیلی بزرگ‌تر از mean باشد (به این حالت [overdispersion](12-glossary.md#term-overdispersion) می‌گویند)، یعنی رویدادها دسته‌دسته می‌آیند و مدل Poisson ساده کافی نیست. مثلاً بعد از یک قطعی سرور، تیکت‌ها پشت‌سرهم می‌رسند.

</div>

![سه شکل رایج توزیع: نرمال، کج با دم بلند و شمارشی، با mean و median هرکدام](figures/ch01_distributions.png)

<div dir="rtl">

<a id="correlation"></a>

### همبستگی (correlation)

**[Pearson](12-glossary.md#term-spearman)** میزان رابطه‌ی خطی دو متغیر را با عددی بین `-1` و `1` می‌سنجد:

- `1` یعنی هر دو با هم بالا و پایین می‌روند.
- `-1` یعنی وقتی یکی بالا برود، دیگری پایین می‌آید.
- نزدیک `0` یعنی رابطه‌ی خطی نیست.

مثال: دمای هوا و فروش بستنی همبستگی مثبت دارند.

**Spearman** همان Pearson است که روی رتبه‌ی داده‌ها حساب می‌شود. رتبه یعنی جایگاه در فهرست مرتب‌شده: برای `[10, 50, 30]` رتبه‌ها `[1, 3, 2]` است. پس Spearman هر رابطه‌ی یکنوا را می‌گیرد. رابطه‌ی یکنوا یعنی همیشه فقط بالا برود یا همیشه فقط پایین بیاید، حتی اگر منحنی باشد. Spearman در برابر outlier هم مقاوم‌تر است.

</div>

![چهار نمودار پراکندگی با مقدار Pearson و Spearman هرکدام](figures/ch01_correlation.png)

<div dir="rtl">

یادت باشد: **همبستگی ([correlation](12-glossary.md#term-correlation)) به معنای علّیت (causation) نیست.** فروش بستنی و غرق‌شدن هر دو در تابستان زیاد می‌شوند، ولی یکی علت دیگری نیست. همبستگی فقط برای پیدا کردن [ویژگی](12-glossary.md#term-feature)‌های مفید و مشکوک شدن به داده خوب است و علت را ثابت نمی‌کند. ویژگی یا feature یعنی هر عددی که از داده برای مدل می‌سازیم، مثل «تعداد کلمه‌های نظر». در بخش «ج» دقیق‌تر تعریفش می‌کنیم.

### اجرا کن: بخش الف

</div>

```python
"""Chapter 01, part A: descriptive statistics on Persian review lengths."""
import numpy as np
import pandas as pd
from scipy import stats

from ch01_common import SEED, load_dksf_train

df = load_dksf_train()
df["words"] = df["text"].str.split().str.len()
print("rows:", len(df))
print("label counts:\n", df["label"].value_counts().sort_index().to_string())

x = df["words"].to_numpy()
print("\n--- mean vs median (words per review) ---")
print(f"mean={x.mean():.2f} median={np.median(x):.1f} max={x.max()}")

print("\n--- spread ---")
print(f"variance={x.var(ddof=1):.1f} std={x.std(ddof=1):.2f}")
q1, q2, q3 = np.percentile(x, [25, 50, 75])
print(f"quartiles: {q1} {q2} {q3}  IQR={q3 - q1}")
print("p90 / p99:", np.percentile(x, [90, 99]))
mad = stats.median_abs_deviation(x)
print(f"MAD (raw)={mad}  MAD scaled for normal={stats.median_abs_deviation(x, scale='normal'):.2f}")
print(f"10% trimmed mean={stats.trim_mean(x, 0.1):.2f}")

print("\n--- breakdown point: one wild value ---")
rng = np.random.default_rng(SEED)
small = rng.integers(8, 14, size=11).astype(float)  # eleven typical values
dirty = np.append(small, 100000.0)
for name, arr in [("clean", small), ("with one 100000", dirty)]:
    print(f"{name:16s} mean={arr.mean():10.1f} median={np.median(arr):5.1f} "
          f"std={arr.std(ddof=1):10.1f} MAD={stats.median_abs_deviation(arr):4.1f}")

print("\n--- shape: skewness ---")
print(f"skew(words)={stats.skew(x):.2f}  skew(log1p(words))={stats.skew(np.log1p(x)):.2f}")
counts, edges = np.histogram(x, bins=[0, 5, 10, 20, 40, 80, 160, 10_000])
for c, lo, hi in zip(counts, edges[:-1], edges[1:]):
    print(f"{int(lo):>5}-{int(hi):<6} {'#' * int(60 * c / counts.max()):60s} {c}")

print("\n--- a normal sample for comparison ---")
n = rng.normal(100, 15, 10000)
print(f"mean={n.mean():.1f} median={np.median(n):.1f} skew={stats.skew(n):.2f}")
within = np.mean(np.abs(n - n.mean()) < n.std())
print(f"share within 1 std: {within:.3f} (theory 0.683)")

print("\n--- counts: Poisson-like (exclamation marks per review) ---")
ex = df["text"].str.count("!")
print(f"mean={ex.mean():.3f} var={ex.var():.3f}  (Poisson would have mean ~ var)")
pz = rng.poisson(ex.mean(), len(ex))
print(f"a true Poisson sample with the same mean: mean={pz.mean():.3f} var={pz.var(ddof=1):.3f}")
print("-> variance >> mean means 'overdispersed': a few reviews scream a lot")

print("\n--- correlation: Pearson vs Spearman ---")
df["chars"] = df["text"].str.len()
print(f"words vs chars   pearson={df.words.corr(df.chars):.3f} spearman={df.words.corr(df.chars, method='spearman'):.3f}")
a = np.arange(1, 31, dtype=float)
b = np.exp(a / 5)  # perfectly monotonic but curved
print(f"monotonic curve  pearson={np.corrcoef(a, b)[0, 1]:.3f} spearman={stats.spearmanr(a, b).statistic:.3f}")
b2 = b.copy(); b2[-1] = -500.0   # one corrupted point
print(f"curve + 1 outlier pearson={np.corrcoef(a, b2)[0, 1]:.3f} spearman={stats.spearmanr(a, b2).statistic:.3f}")
print("length vs label (0 neg, 1 pos, 2 neu), mean words:")
print(df.groupby("label")["words"].mean().round(2).to_string())
```

```text
rows: 28602
label counts:
 label
0    10206
1     9587
2     8809

--- mean vs median (words per review) ---
mean=25.77 median=17.0 max=586

--- spread ---
variance=978.9 std=31.29
quartiles: 9.0 17.0 32.0  IQR=23.0
p90 / p99: [ 54. 150.]
MAD (raw)=10.0  MAD scaled for normal=14.83
10% trimmed mean=20.28

--- breakdown point: one wild value ---
clean            mean=      10.2 median= 10.0 std=       1.8 MAD= 2.0
with one 100000  mean=    8342.7 median= 10.5 std=   28864.6 MAD= 1.5

--- shape: skewness ---
skew(words)=5.37  skew(log1p(words))=0.06
    0-5      #####################                                        2798
    5-10     ######################################                       5138
   10-20     ############################################################ 7954
   20-40     ########################################################     7490
   40-80     ##############################                               4044
   80-160    #######                                                      928
  160-10000  #                                                            250

--- a normal sample for comparison ---
mean=99.9 median=99.8 skew=-0.00
share within 1 std: 0.682 (theory 0.683)

--- counts: Poisson-like (exclamation marks per review) ---
mean=0.148 var=0.623  (Poisson would have mean ~ var)
a true Poisson sample with the same mean: mean=0.148 var=0.147
-> variance >> mean means 'overdispersed': a few reviews scream a lot

--- correlation: Pearson vs Spearman ---
words vs chars   pearson=0.996 spearman=0.993
monotonic curve  pearson=0.821 spearman=1.000
curve + 1 outlier pearson=0.269 spearman=0.806
length vs label (0 neg, 1 pos, 2 neu), mean words:
label
0    25.94
1    22.71
2    28.90
```

<div dir="rtl">

**چه می‌بینیم:**

- میانگین طول نظرها 25.77 کلمه است و median برابر 17. نظرها کج‌اند و skewness برابر 5.37 است. بعد از `log1p` به 0.06 می‌رسد، یعنی تقریباً متقارن می‌شود.
- std برابر 31.29 است، ولی MAD خام فقط 10 است (ضرب‌شده در 1.4826 می‌شود 14.83). چند نظر خیلی طولانی std را باد کرده‌اند ولی MAD را نه.
- p99 برابر 150 است، یعنی فقط 1٪ نظرها از 150 کلمه بلندترند.
- trimmed mean (20.28) نسبت به mean (25.77) به median نزدیک‌تر است.
- در آزمایش breakdown، یک مقدار 100000 میانگین را از 10.2 به 8342.7 و std را از 1.8 به 28864.6 رساند؛ median فقط از 10.0 به 10.5 رفت.
- تعداد `!` در هر نظر: mean برابر 0.148 ولی variance برابر 0.623 است. یک نمونه‌ی Poisson واقعی با همان mean تقریباً همان variance را دارد. پس این داده overdispersed است.
- Pearson روی منحنی یکنوا 0.821 است ولی Spearman دقیقاً 1.000. با یک نقطه‌ی خراب، Pearson به 0.269 می‌افتد و Spearman هنوز 0.806 است.
- طول متن و [برچسب](12-glossary.md#term-label): نظرهای خنثی از همه بلندترند (میانگین 28.90 کلمه) و نظرهای مثبت از همه کوتاه‌تر (22.71). برچسب‌ها: 0 منفی، 1 مثبت، 2 خنثی. تفاوت میانگین‌ها (حدود 6 کلمه) در برابر std برابر 31 کوچک است؛ پس طول متن یک ویژگی ضعیف اما غیرصفر است.

</div>

---

<div dir="rtl">

<a id="sec-2"></a>

## بخش ب: احتمال، Bayes و sigmoid

<a id="probability"></a>

### احتمال، احتمال شرطی و independence

**احتمال** یک رویداد (event) یعنی چه نسبتی از موارد آن رویداد اتفاق می‌افتد. مثال با پیامک‌ها: `P(spam)` یعنی چند درصد پیامک‌ها [spam](12-glossary.md#term-spam-ham) هستند. spam پیام تبلیغاتی ناخواسته است و بقیه، یعنی پیام‌های عادی، ham نام دارند.

**[احتمال شرطی](12-glossary.md#term-probability)** `P(A | B)` یعنی «احتمال A، به شرط اینکه B را دیده باشیم». یعنی از میان موردهایی که B دارند، چند درصدشان A هم دارند. مثال: `P(spam | free)` یعنی «از میان پیامک‌هایی که کلمه‌ی free دارند، چند درصد spam‌اند؟» فرمولش:

</div>

```text
P(A | B) = P(A and B) / P(B)
```

<div dir="rtl">

دو رویداد **مستقل** (independent) هستند اگر دانستن یکی چیزی درباره‌ی دیگری نگوید. در این حالت:

</div>

```text
P(A and B) = P(A) * P(B)
```

<div dir="rtl">

مثال: نتیجه‌ی دو پرتاب سکه مستقل است. ولی کلمه‌های `free` و `call` در پیامک‌ها مستقل نیستند؛ اندازه‌اش را در «چه می‌بینیم» پایین بخش ب می‌بینی.

<a id="bayes"></a>

### قضیه‌ی Bayes

معمولاً `P(word | spam)` را می‌شود از داده شمرد. یعنی «چند درصد پیام‌های spam این کلمه را دارند». ولی چیزی که واقعاً می‌خواهیم `P(spam | word)` است: «پیامی که این کلمه را دارد، با چه احتمالی spam است؟» قضیه‌ی Bayes این دو را به هم وصل می‌کند:

</div>

```text
P(spam | word) = P(word | spam) * P(spam) / P(word)
```

<div dir="rtl">

نکته‌ی مهم **[prior](12-glossary.md#term-prior)** است، یعنی همان `P(spam)` پیش از دیدن کلمه. اگر سهم spam در ترافیک تو بیشتر باشد، پیامی که آن کلمه را دارد با احتمال بیشتری spam است و احتمال نهایی بزرگ‌تر می‌شود. در اجرای پایین همین را می‌بینی.

مثال عددی از همین بخش: `P(free | spam) = 0.2664`، `P(spam) = 0.134` و `P(free) = 0.0475`. جایگذاری در فرمول:

</div>

```text
P(spam | free) = 0.2664 * 0.134 / 0.0475 = 0.75 (approximately)
```

<div dir="rtl">

یعنی پیامکی که کلمه‌ی free دارد، با احتمال حدود 75٪ spam است، با اینکه فقط 13.4٪ کل پیامک‌ها spam‌اند.

Naive Bayes نام روشی است که فرض می‌کند کلمه‌ها از هم مستقل‌اند. این فرض درست نیست، ولی غالباً نتیجه‌ی خوبی می‌دهد.

<a id="sigmoid"></a>

### تابع sigmoid و log-odds

[مدل خطی](12-glossary.md#term-linear-model) یک «نمره» می‌سازد. سه قدم دارد:

1. برای هر ورودی (feature) یک وزن دارد و ورودی را در وزنش ضرب می‌کند.
2. حاصل‌ضرب‌ها را جمع می‌کند.
3. یک مقدار ثابت ([bias](12-glossary.md#term-weight)) به جمع می‌افزاید. bias نمره‌ی شروع است، وقتی هیچ ویژگی‌ای فعال نیست.

این نمره می‌تواند هر عددی بین منفی بی‌نهایت و مثبت بی‌نهایت باشد، ولی ما احتمالی بین 0 و 1 می‌خواهیم. **sigmoid** (تابع logistic) نمره را به احتمال تبدیل می‌کند. در فرمول زیر `e` عدد ثابت 2.718 است و `ln` لگاریتم طبیعی (معکوس `e^x`). لازم نیست حفظشان کنی؛ فقط ببین خروجی همیشه بین 0 و 1 است:

</div>

```text
sigmoid(z) = 1 / (1 + e^(-z))
odds       = p / (1 - p)
log-odds   = ln(odds)  = z      (sigmoid is the inverse of log-odds)
```

![نمودار sigmoid: نمره‌ی z به احتمالی بین 0 و 1 تبدیل می‌شود](figures/ch01_sigmoid.png)

<div dir="rtl">

در نمودار بالا، نمره‌ی `0` دقیقاً احتمال 0.5 می‌دهد، نمره‌ی `3` احتمال 0.953 و نمره‌ی `-3` احتمال 0.047. هرچه نمره از صفر دورتر شود، احتمال به 0 یا 1 نزدیک‌تر می‌شود ولی هیچ‌وقت به خودشان نمی‌رسد.

**[odds](12-glossary.md#term-log-odds)** یعنی «شانس». مثلاً `p=0.9` یعنی 9 به 1. **log-odds** لگاریتم همین شانس است و روی کل محور اعداد حقیقی تعریف می‌شود.

مدل **[logistic regression](12-glossary.md#term-logistic-regression)** دقیقاً همین است. دو قدم دارد:

</div>

```text
z = bias + w1*x1 + w2*x2 + ...
p = sigmoid(z)
```

<div dir="rtl">

هر وزنِ مثبت یعنی «این ویژگی احتمال را بالا می‌برد». بزرگی وزن هم مهم است: نمره‌ی z را به‌اندازه‌ی وزن بالا می‌برد و sigmoid آن را به احتمال تبدیل می‌کند. مثال: در تشخیص spam، وزن کلمه‌ی `free` مثبت و بزرگ است و وزن کلمه‌ای مثل `meeting` منفی. این مدل کوچک و قابل‌توضیح، قلب [فصل 2](02-text-classification.md) و [فصل 8](08-calibration.md) است.

sigmoid برای دو گزینه (مثبت یا منفی) است. وقتی گزینه‌ها بیشتر از دو تا باشند (مثلاً خبر ورزشی، سیاسی یا اقتصادی)، مدل برای هر گزینه یک نمره می‌سازد. تابعی به نام **[softmax](12-glossary.md#term-softmax)** همه‌ی نمره‌ها را یک‌جا به احتمال تبدیل می‌کند. هر احتمال بین 0 و 1 است و جمعشان دقیقاً 1 می‌شود. نمره‌ی بزرگ‌تر، احتمال بزرگ‌تر. مثال: نمره‌های `[2, 1, 0]` می‌شوند حدود `[0.67, 0.24, 0.09]`. softmax همان sigmoid است که برای چند گزینه تعمیم یافته؛ در [فصل 10](10-capstone.md) از آن استفاده می‌کنیم.

### اجرا کن: بخش ب

</div>

```python
"""Chapter 01, part B: probability, Bayes on SMS spam, sigmoid and log-odds, n-grams."""
import numpy as np

from ch01_common import load_sms

sms = load_sms()
n = len(sms)
spam = sms["y"] == 1
free = sms["text"].str.contains("free", case=False)

print("--- events and probability ---")
p_spam = spam.mean()
print(f"messages={n}  P(spam)={p_spam:.4f}")
p_free = free.mean()
print(f"P(contains 'free')={p_free:.4f}")

print("\n--- conditional probability: P(A | B) = P(A and B) / P(B) ---")
p_free_given_spam = (free & spam).sum() / spam.sum()
p_free_given_ham = (free & ~spam).sum() / (~spam).sum()
print(f"P(free | spam)={p_free_given_spam:.4f}   P(free | ham)={p_free_given_ham:.4f}")
direct = (free & spam).sum() / free.sum()
print(f"P(spam | free) counted directly = {direct:.4f}")

print("\n--- Bayes: flip the condition ---")
bayes = p_free_given_spam * p_spam / p_free
print(f"P(spam | free) = P(free|spam) * P(spam) / P(free) = {bayes:.4f}")
print("with a bigger prior (half of traffic is spam), the same word means more:")
prior2 = 0.5
post2 = p_free_given_spam * prior2 / (p_free_given_spam * prior2 + p_free_given_ham * (1 - prior2))
print(f"P(spam | free, prior=0.5) = {post2:.4f}")

print("\n--- independence: P(A and B) == P(A) * P(B) ? ---")
call = sms["text"].str.contains("call", case=False)
print(f"P(free and call)={(free & call).mean():.4f} vs P(free)*P(call)={free.mean() * call.mean():.4f}")
print("(not equal -> the two words are not independent; Naive Bayes pretends they are)")

print("\n--- sigmoid and log-odds ---")
def sigmoid(z):
    return 1.0 / (1.0 + np.exp(-z))

for z in [-6, -2, 0, 2, 6]:
    print(f"z={z:>3}  sigmoid={sigmoid(z):.4f}")
for p in [0.01, 0.5, 0.9, 0.99]:
    odds = p / (1 - p)
    print(f"p={p:<5} odds={odds:8.3f} log-odds={np.log(odds):7.3f}  back={sigmoid(np.log(odds)):.2f}")

print("\n--- a logistic model by hand: score = bias + sum(weight * feature) ---")
w = {"free": 2.5, "call": 0.8}
bias = -3.0
for has_free, has_call in [(0, 0), (1, 0), (1, 1)]:
    z = bias + w["free"] * has_free + w["call"] * has_call
    print(f"free={has_free} call={has_call} -> z={z:+.1f} -> P(spam)={sigmoid(z):.3f}")
```

```text
--- events and probability ---
messages=5574  P(spam)=0.1340
P(contains 'free')=0.0475

--- conditional probability: P(A | B) = P(A and B) / P(B) ---
P(free | spam)=0.2664   P(free | ham)=0.0137
P(spam | free) counted directly = 0.7509

--- Bayes: flip the condition ---
P(spam | free) = P(free|spam) * P(spam) / P(free) = 0.7509
with a bigger prior (half of traffic is spam), the same word means more:
P(spam | free, prior=0.5) = 0.9512

--- independence: P(A and B) == P(A) * P(B) ? ---
P(free and call)=0.0165 vs P(free)*P(call)=0.0054
(not equal -> the two words are not independent; Naive Bayes pretends they are)

--- sigmoid and log-odds ---
z= -6  sigmoid=0.0025
z= -2  sigmoid=0.1192
z=  0  sigmoid=0.5000
z=  2  sigmoid=0.8808
z=  6  sigmoid=0.9975
p=0.01  odds=   0.010 log-odds= -4.595  back=0.01
p=0.5   odds=   1.000 log-odds=  0.000  back=0.50
p=0.9   odds=   9.000 log-odds=  2.197  back=0.90
p=0.99  odds=  99.000 log-odds=  4.595  back=0.99

--- a logistic model by hand: score = bias + sum(weight * feature) ---
free=0 call=0 -> z=-3.0 -> P(spam)=0.047
free=1 call=0 -> z=-0.5 -> P(spam)=0.378
free=1 call=1 -> z=+0.3 -> P(spam)=0.574
```

<div dir="rtl">

**چه می‌بینیم:**

- در SMS Spam Collection (پیامک‌های انگلیسی؛ 5574 پیام) `P(spam)` برابر 0.1340 است و کلمه‌ی `free` در 4.75٪ پیام‌ها هست. این جستجو بر اساس زیررشته است، پس `freemsg` را هم می‌گیرد. ham هم یعنی پیام عادی و غیر spam.
- `P(free | spam)` برابر 0.2664 است ولی `P(free | ham)` فقط 0.0137. با Bayes به `P(spam | free) = 0.7509` می‌رسیم و شمارش مستقیم همان عدد را می‌دهد.
- اگر نصف ترافیک spam بود، همان کلمه ما را به 0.9512 می‌رساند: prior مهم است. در کد، `P(free)` با prior تازه دوباره حساب می‌شود، چون سهم spam عوض شده است: `P(free|spam)*prior + P(free|ham)*(1-prior)`.
- `free` و `call` مستقل نیستند: `P(free and call) = 0.0165` ولی حاصل‌ضرب احتمال‌ها 0.0054 می‌شود.
- جدول sigmoid: `z=0` یعنی 0.5 و `z=6` یعنی 0.9975. در مدل دستی، `free` به‌تنهایی `z=-0.5` و احتمال 0.378 می‌دهد و با `call` هم 0.574 می‌شود. وزن‌ها اینجا ساختگی‌اند و فقط سازوکار را نشان می‌دهند؛ مدل واقعی آن‌ها را از داده یاد می‌گیرد. bias منفی یعنی بدون هیچ نشانه‌ای، پیام احتمالاً spam نیست: `sigmoid(-3) = 0.047`.

</div>

---

<div dir="rtl">

<a id="sec-3"></a>

## بخش ج: n-gram، متن را عدد کنیم

<a id="vocabulary"></a>

### واژگان ML: model، feature، label، parameter، hyperparameter

مدل یادگیری ماشین تابعی است که از **featureها** یک خروجی می‌سازد. feature ورودی عددی است، مثلاً تعداد `!` در یک پیام یا مدت مشتری‌بودن یک مشتری (در مجموعه‌داده‌ی Telco با نام `tenure`). اصطلاح‌های اصلی:

- **[supervised](12-glossary.md#term-supervised) learning** (یادگیری با ناظر): برای هر نمونه یک **label** (برچسب، یعنی پاسخ درست؛ مثل spam یا ham) داریم و مدل یاد می‌گیرد پاسخ را حدس بزند.
- **unsupervised learning**: برچسب نداریم و به‌دنبال ساختار در داده می‌گردیم، مثل خوشه‌بندی یا تشخیص [ناهنجاری](12-glossary.md#term-anomaly-detection).
- **[Parameter](12-glossary.md#term-parameter)** (پارامتر): چیزی که مدل از داده یاد می‌گیرد، یعنی وزن‌ها و bias.
- **[Hyperparameter](12-glossary.md#term-hyperparameter)**: چیزی که تو پیش از آموزش تنظیم می‌کنی و باید با [validation](12-glossary.md#term-train-val-test) انتخاب شود. مثل `max_depth` (بیشینه‌ی عمق یک درخت تصمیم) یا `C` (قدرت تنظیم logistic regression).
- **Training** (آموزش): پیدا کردن parameterها از روی داده.
- **inference** (استنتاج): استفاده از مدل آموزش‌دیده برای پیش‌بینی روی داده‌های تازه.

<a id="ngram"></a>

### n-gram

مدل فقط عدد می‌فهمد، پس متن را به شمارش تکه‌هایش تبدیل می‌کنیم. **n-gram** یعنی n تکه‌ی پشت‌سرهم از متن. مقدار n را خودمان انتخاب می‌کنیم:

- `n=1`: تک‌تک تکه‌ها (unigram)
- `n=2`: جفت‌های کنار هم (bigram)
- `n=3`: سه‌تایی‌های کنار هم (trigram)

تکه‌ها دو جور می‌توانند باشند:

- **word n-gram**: تکه‌ها کلمه‌اند. از «این کتاب خوب است»، `2-gram`های کلمه‌ای «این کتاب»، «کتاب خوب» و «خوب است» ساخته می‌شوند.
- **[char n-gram](12-glossary.md#term-char-ngram)**: تکه‌ها نویسه‌اند. `3-gram`های «کتاب» دو تا هستند: «کتا» و «تاب».

char n-gram روی فارسی خوب کار می‌کند: غلط املایی، جمع (`کتاب‌ها`)، پیشوند و پسوند فقط چند تکه را عوض می‌کنند و بقیه سر جایشان می‌مانند.

بعداً این تکه‌ها را با ابزارهایی مثل `CountVectorizer`، `TfidfVectorizer` یا `HashingVectorizer` شمارش می‌کنیم و به بردار عددی تبدیل می‌کنیم. نتیجه جدولی است که هر سطرش یک متن و هر ستونش یک تکه (n-gram) است و خانه‌ها شمارش‌اند. فعلاً فقط از `CountVectorizer` در انتهای اسکریپت زیر استفاده می‌کنیم. لازم نیست جزئیات خطِ `shared = ...` را بفهمی؛ فقط می‌شمارد چند ستون در هر دو متن غیرصفر است.

<a id="zwnj"></a>

### فارسی، ZWNJ و نرمال‌سازی

**[ZWNJ](12-glossary.md#term-zwnj)** (نیم‌فاصله، `U+200C`) نویسه‌ای نامرئی است که دو حرف را بدون چسباندن کنار هم نگه می‌دارد، مثل «می‌خواهم». هر نویسه در یونیکد یک شماره‌ی کد دارد و شماره‌ی نیم‌فاصله `U+200C` نوشته می‌شود.

پایتون آن را فاصله حساب نمی‌کند، پس `split()` متن را در آن نقطه نمی‌شکند. بنابراین باید تصمیم بگیری آن را به فاصله تبدیل کنی یا حذفش کنی. مثال: یک مشتری ممکن است «می‌شود» یا «می شود» یا «میشود» بنویسد؛ برای مدل این سه کلمه‌ی متفاوت‌اند.

کارهای دیگری که پیش از مدل برای یکدست‌کردن متن ([نرمال‌سازی](12-glossary.md#term-normalization)) انجام می‌دهیم:

- تبدیل `ي` عربی به `ی` و `ك` عربی به `ک`
- تبدیل رقم‌های فارسی و عربی (`۱۲۳` و `١٢٣`) به [ASCII](12-glossary.md#term-ascii)
- حذف اعراب و کشیده

پیاده‌سازی کامل در [فصل 2](02-text-classification.md) است.

### اجرا کن: بخش ج

</div>

```python
"""Chapter 01, part C: word and character n-grams, with Persian and ZWNJ."""
from sklearn.feature_extraction.text import CountVectorizer

import ch01_common  # noqa: F401  (configures UTF-8 stdout)

ZWNJ = "\u200c"  # the invisible zero-width non-joiner character
text = "می" + ZWNJ + "خواهم کتاب"  # "mi-khaham ketab" (I want a book), written with a ZWNJ

print("text:", text, "| length in code points:", len(text))
print("code points:", [f"U+{ord(c):04X}" for c in text[:3]])
print("split() tokens:", text.split(), "<- ZWNJ is NOT whitespace, so the verb stays one token")
print("with ZWNJ -> space:", text.replace(ZWNJ, " ").split())

def ngrams(s: str, n: int) -> list[str]:
    return [s[i:i + n] for i in range(len(s) - n + 1)]

print("\n--- char 3-grams of a short word ---")
print(ngrams("کتاب", 3))
print("--- word bigrams ---")
words = "این کتاب خیلی خوب است".split()
print([" ".join(words[i:i + 2]) for i in range(len(words) - 1)])

print("\n--- why char n-grams like typos and inflection ---")
a, b = "کتابها", "کتابهای"   # 'books' vs 'books of'
va = set(ngrams(f" {a} ", 3))
vb = set(ngrams(f" {b} ", 3))
print("word-level overlap:", len({a} & {b}))
print(f"char 3-gram Jaccard: {len(va & vb) / len(va | vb):.2f} ({len(va & vb)} shared of {len(va | vb)})")

print("\n--- the same with scikit-learn ---")
docs = ["کتاب خوب", "کتابهای خوب"]
for analyzer, rng in [("word", (1, 1)), ("char_wb", (3, 3))]:
    cv = CountVectorizer(analyzer=analyzer, ngram_range=rng)
    m = cv.fit_transform(docs)
    shared = int(((m[0] > 0).multiply(m[1] > 0)).sum())
    print(f"{analyzer:8s} features={m.shape[1]:2d} shared by both docs={shared}")
```

```text
text: می‌خواهم کتاب | length in code points: 13
code points: ['U+0645', 'U+06CC', 'U+200C']
split() tokens: ['می\u200cخواهم', 'کتاب'] <- ZWNJ is NOT whitespace, so the verb stays one token
with ZWNJ -> space: ['می', 'خواهم', 'کتاب']

--- char 3-grams of a short word ---
['کتا', 'تاب']
--- word bigrams ---
['این کتاب', 'کتاب خیلی', 'خیلی خوب', 'خوب است']

--- why char n-grams like typos and inflection ---
word-level overlap: 0
char 3-gram Jaccard: 0.62 (5 shared of 8)

--- the same with scikit-learn ---
word     features= 3 shared by both docs=1
char_wb  features=11 shared by both docs=6
```

<div dir="rtl">

**چه می‌بینیم:**

- وقتی فهرست توکن‌ها را چاپ می‌کنیم، ZWNJ به‌صورت `\u200c` دیده می‌شود. همان نویسه‌ی نامرئی است.
- طول رشته 13 نویسه است و `split()` فعل را یک توکن (تکه‌ی جداشده) نگه می‌دارد.
- دو کلمه‌ی `کتابها` و `کتابهای` در سطح کلمه هیچ اشتراکی ندارند. با char `3-gram` از 8 تکه‌ی متفاوت، 5 تکه مشترک است. (دور هر کلمه یک فاصله می‌گذاریم تا ابتدا و انتهای کلمه هم به چشم بیاید.)
- معیار شباهتی که حساب کردیم **[Jaccard](12-glossary.md#term-jaccard)** است: تعداد تکه‌های مشترک تقسیم بر تعداد کل تکه‌های متفاوت، یعنی `5/8 = 0.625`. با دو رقم اعشار `0.62` چاپ می‌شود. در [فصل 3](03-fuzzy-matching.md) بیشتر با آن کار می‌کنیم.
- در `scikit-learn` هم دو سند «کتاب خوب» و «کتابهای خوب» با `analyzer="word"` فقط یک feature مشترک دارند، ولی با `char_wb` (n-gramهای نویسه‌ای که از مرز کلمه‌ها رد نمی‌شوند) شش feature مشترک.

</div>

---

<div dir="rtl">

<a id="sec-4"></a>

## بخش د: Split، leakage، overfitting، cross-validation

<a id="train-val-test"></a>

### train / validation / test

اگر مدل را روی همان داده‌ای امتحان کنی که با آن آموزش دیده، مثل این است که سؤال‌های امتحان را قبلاً به دانش‌آموز داده باشی؛ نمره‌اش خوب می‌شود ولی چیزی را ثابت نمی‌کند. پس داده را سه قسمت می‌کنیم:

- **train**: مدل از این بخش یاد می‌گیرد (مثلاً 60٪ داده).
- **validation**: برای انتخاب hyperparameter و [threshold](12-glossary.md#term-threshold) استفاده می‌شود (20٪). (threshold یعنی آستانه‌ی تصمیم؛ در بخش «هـ» همین فصل توضیح داده می‌شود.)
- **test**: فقط یک بار و در پایان کار، برای عدد نهایی صادقانه (20٪). اگر چندبار روی نتیجه‌ی test تصمیم بگیری، دیگر test نیست.

وقتی برچسب‌ها [نامتوازن](12-glossary.md#term-class-imbalance)‌اند (مثلاً 13٪ spam و 87٪ ham) از split طبقه‌ای (**[stratified](12-glossary.md#term-stratified)**، با `stratify=y`) استفاده کن، تا نسبت کلاس‌ها در هر قسمت یکسان بماند. همیشه `random_state` را به یک عدد دلخواه ثابت کن (در کدها `SEED`) تا تقسیم تصادفی هر بار یکسان باشد و نتیجه تکرارپذیر.

<a id="temporal-split"></a>

### Split زمانی

وقتی داده زمان دارد (فروش، لاگ، رفتار کاربر)، آینده‌ای که پیش‌بینی می‌کنی همیشه بعد از گذشته است. پس باید train را از قدیمی‌ترین داده‌ها و test را از جدیدترین‌ها بسازی. split تصادفی روزهای همسایه را بین train و test پخش می‌کند (مدل فردا را می‌بیند و دیروز را «پیش‌بینی» می‌کند) و خطا را کمتر از واقعیت نشان می‌دهد. `TimeSeriesSplit` همین کار را در قالب چند پنجره‌ی پیاپی انجام می‌دهد.

</div>

![train، validation و test در split تصادفی و split زمانی](figures/ch01_split.svg)

<div dir="rtl">

<a id="leakage"></a>

### Data leakage

**[Leakage](12-glossary.md#term-leakage)** (نشت داده) یعنی اطلاعاتی از test یا از آینده ناخواسته وارد آموزش شود. انواع رایج:

- انتخاب ویژگی یا مقیاس‌بندی (scaling؛ یکسان‌کردن بازه‌ی عددی ستون‌ها) روی کل داده پیش از split.
- ردیف‌های تکراری که هم در train هستند و هم در test.
- ویژگی‌ای که بعد از رخ‌دادن اتفاق ساخته شده. مثلاً «تاریخ لغو اشتراک» برای پیش‌بینی لغو اشتراک: این ستون فقط بعد از لغو پر می‌شود، پس مدل جواب را از قبل می‌داند.

قاعده این است: هر مرحله‌ای که از داده چیزی یاد می‌گیرد (scaler، انتخاب ویژگی، vectorizer) باید داخل یک [pipeline](12-glossary.md#term-pipeline) باشد. `Pipeline` ابزاری در [scikit-learn](12-glossary.md#term-scikit-learn) است که چند مرحله را پشت‌سرهم می‌چیند. تضمین می‌کند آن مرحله‌ها در هر دور آموزش فقط روی بخش train آموزش ببینند (به آموزش دادن یک مرحله fit می‌گویند).

در کد پایین، 2000 ستون نویز و برچسب‌های تصادفی می‌سازیم. چون هیچ الگویی وجود ندارد، هیچ روش درستی نباید [accuracy](12-glossary.md#term-accuracy) بیشتر از حدود 50٪ بگیرد.

<a id="overfitting"></a>

### Overfitting و underfitting

- **Underfitting**: مدل آن‌قدر ساده است که الگو را نمی‌گیرد؛ خطا هم در train بالاست و هم در validation.
- **Overfitting**: مدل به‌جای الگو، نویز train را حفظ می‌کند؛ روی train عالی است و روی validation بد. مثل دانش‌آموزی که جواب سؤال‌های تمرین را حفظ کرده و در امتحان با سؤال تازه می‌ماند.

این همان تعادل **[bias-variance](12-glossary.md#term-bias-variance)** است. (این bias غیر از مقدار ثابتِ مدل خطی در بخش «ب» است؛ اینجا یعنی «خطای سیستماتیک ناشی از سادگی بیش از حد».)

- مدل ساده bias بالا دارد: همیشه کمی اشتباه می‌کند.
- مدل پیچیده variance بالا دارد: با عوض‌شدن داده‌ی آموزشی، خیلی تغییر می‌کند.

هدف، نقطه‌ی میانی است.

برای اندازه‌گیری «خطا» در مثال‌های این بخش از دو معیار ساده استفاده می‌کنیم که در بخش «هـ» کامل تعریف می‌شوند: accuracy (درصد پیش‌بینی‌های درست در طبقه‌بندی) و [MAE](12-glossary.md#term-mae) (میانگینِ فاصله‌ی پیش‌بینی از مقدار واقعی در پیش‌بینی عددی). تصویر زیر یک منحنی sin را با 20 نقطه‌ی نویزی و سه مدل چندجمله‌ای نشان می‌دهد (`code/ch01_f_figure.py`):

</div>

![bias variance](figures/ch01_bias_variance.png)

<div dir="rtl">

<a id="cross-validation"></a>

### Cross-validation

اگر فقط یک بار داده را تقسیم کنیم، عددی که به دست می‌آید به شانسِ همان تقسیم بستگی دارد. در **k-fold cross-validation** این‌طور عمل می‌کنیم:

1. داده را به k قسمت ([fold](12-glossary.md#term-fold)) می‌شکنیم.
2. k بار مدل را آموزش می‌دهیم و هر بار یکی از قسمت‌ها را برای امتحان کنار می‌گذاریم.
3. در پایان میانگین و پراکندگی نمره‌ها را می‌گیریم.

مثال: با `k=5` و 1000 نمونه، هر بار 800 نمونه برای آموزش و 200 نمونه برای امتحان است و در پایان 5 نمره داریم.

انواع رایج:

- `KFold`: تقسیم تصادفی.
- `StratifiedKFold`: حفظ نسبت کلاس‌ها.
- `TimeSeriesSplit`: برای داده‌های زمانی؛ همیشه train قبل از test است.

cross-validation برای **مقایسه‌ی مدل‌ها** و **انتخاب hyperparameter** است؛ عدد نهایی را همچنان روی test جدا گزارش کن.

### اجرا کن: بخش د

کد این بخش از چند مدل آماده استفاده می‌کند: درخت تصمیم (DecisionTree)، جنگل تصادفی (RandomForest، مجموعه‌ای از درخت‌ها)، رگرسیون خطی و logistic regression. جزئیات درونی این مدل‌ها در این فصل مهم نیست؛ فقط به این نگاه کن که چطور آن‌ها را درست ارزیابی می‌کنیم. چند نکته برای خواندن کد:

- `X` جدول ویژگی‌ها و `y` برچسب است.
- `.fit(X, y)` یعنی آموزش دادن و `.score(X, y)` یعنی accuracy.
- `.fillna(0.0)` جای خالی را با 0 پر می‌کند (در Telco فقط 11 مشتری تازه‌وارد با `tenure` صفر `TotalCharges` خالی دارند).
- split `60/20/20` در دو مرحله انجام می‌شود: اول 20٪ برای test کنار می‌رود، بعد از 80٪ باقی‌مانده، یک‌چهارم (`test_size=0.25`) می‌شود validation، یعنی 20٪ کل.
- ستون `instant` در داده‌ی دوچرخه شماره‌ی روز است (1 تا 731)؛ `hum` رطوبت و `windspeed` سرعت باد است.

</div>

```python
"""Chapter 01, part D: splits, leakage, overfitting, cross-validation."""
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import (KFold, StratifiedKFold, TimeSeriesSplit,
                                     cross_val_score, train_test_split)
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler
from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeClassifier

from ch01_common import SEED, load_bike_day, load_telco

telco = load_telco()
num_cols = ["tenure", "MonthlyCharges", "TotalCharges", "SeniorCitizen"]
X = telco[num_cols].fillna(0.0)
y = (telco["Churn"] == "Yes").astype(int)
print(f"telco rows={len(X)}  churn rate={y.mean():.3f}")

print("\n--- train / validation / test (60/20/20), stratified ---")
X_tmp, X_test, y_tmp, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=SEED)
X_train, X_val, y_train, y_val = train_test_split(X_tmp, y_tmp, test_size=0.25, stratify=y_tmp, random_state=SEED)
for name, part in [("train", y_train), ("val", y_val), ("test", y_test)]:
    print(f"{name:5s} n={len(part):4d} churn rate={part.mean():.3f}")

print("\n--- overfitting: tree depth vs accuracy ---")
print("depth  train_acc  val_acc")
for depth in [1, 2, 4, 8, 16, None]:
    tree = DecisionTreeClassifier(max_depth=depth, random_state=SEED).fit(X_train, y_train)
    print(f"{str(depth):>5}  {tree.score(X_train, y_train):9.3f}  {tree.score(X_val, y_val):7.3f}")

print("\n--- overfitting, polynomial version: 20 noisy points of a sine ---")
rng = np.random.default_rng(SEED)
xs = np.sort(rng.uniform(0, 1, 20))[:, None]
ys = np.sin(2 * np.pi * xs[:, 0]) + rng.normal(0, 0.25, 20)
xv = np.linspace(0.02, 0.98, 200)[:, None]
yv = np.sin(2 * np.pi * xv[:, 0])  # the noise-free truth
for degree in [1, 3, 15]:
    m = make_pipeline(PolynomialFeatures(degree), StandardScaler(), LinearRegression()).fit(xs, ys)
    tr = mean_absolute_error(ys, m.predict(xs))
    va = mean_absolute_error(yv, m.predict(xv))
    print(f"degree={degree:2d} train MAE={tr:.3f}  error vs truth={va:.3f}")

print("\n--- cross-validation: 5 folds ---")
model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
for name, cv in [("KFold", KFold(5, shuffle=True, random_state=SEED)),
                 ("StratifiedKFold", StratifiedKFold(5, shuffle=True, random_state=SEED))]:
    scores = cross_val_score(model, X, y, cv=cv, scoring="accuracy")
    print(f"{name:16s} folds={np.round(scores, 3)} mean={scores.mean():.3f} std={scores.std():.3f}")

print("\n--- leakage: choosing features on ALL data before splitting ---")
Xn = rng.normal(size=(100, 2000))     # 2000 columns of pure noise
yn = rng.integers(0, 2, 100)           # random labels: nothing can be learned
cv = StratifiedKFold(5, shuffle=True, random_state=SEED)
lm = LogisticRegression(max_iter=1000)
Xsel = SelectKBest(f_classif, k=20).fit_transform(Xn, yn)   # WRONG: sees the labels of every fold
wrong = cross_val_score(lm, Xsel, yn, cv=cv).mean()
right = cross_val_score(make_pipeline(SelectKBest(f_classif, k=20), lm), Xn, yn, cv=cv).mean()
print(f"leaky selection accuracy={wrong:.3f}  honest pipeline accuracy={right:.3f}  (truth: 0.5)")

print("\n--- temporal split on a time series (daily bike rentals) ---")
bike = load_bike_day()
feats = ["instant", "temp", "hum", "windspeed", "weekday", "workingday"]
Xb, yb = bike[feats], bike["cnt"]
rf = RandomForestRegressor(n_estimators=200, random_state=SEED, n_jobs=1)
shuffled = cross_val_score(rf, Xb, yb, cv=KFold(5, shuffle=True, random_state=SEED),
                           scoring="neg_mean_absolute_error")
ts = cross_val_score(rf, Xb, yb, cv=TimeSeriesSplit(5), scoring="neg_mean_absolute_error")
print(f"random KFold MAE={-shuffled.mean():.0f}   TimeSeriesSplit MAE={-ts.mean():.0f}")
print("TimeSeriesSplit folds (train rows -> test rows):")
for tr, te in TimeSeriesSplit(5).split(Xb):
    print(f"  train 0..{tr[-1]:3d} -> test {te[0]}..{te[-1]}")
```

```text
telco rows=7043  churn rate=0.265

--- train / validation / test (60/20/20), stratified ---
train n=4225 churn rate=0.265
val   n=1409 churn rate=0.265
test  n=1409 churn rate=0.265

--- overfitting: tree depth vs accuracy ---
depth  train_acc  val_acc
    1      0.735    0.735
    2      0.782    0.783
    4      0.793    0.784
    8      0.833    0.761
   16      0.958    0.725
 None      0.992    0.708

--- overfitting, polynomial version: 20 noisy points of a sine ---
degree= 1 train MAE=0.361  error vs truth=0.369
degree= 3 train MAE=0.141  error vs truth=0.063
degree=15 train MAE=0.128  error vs truth=0.117

--- cross-validation: 5 folds ---
KFold            folds=[0.806 0.795 0.781 0.785 0.788] mean=0.791 std=0.009
StratifiedKFold  folds=[0.809 0.785 0.803 0.773 0.778] mean=0.790 std=0.014

--- leakage: choosing features on ALL data before splitting ---
leaky selection accuracy=0.870  honest pipeline accuracy=0.480  (truth: 0.5)

--- temporal split on a time series (daily bike rentals) ---
random KFold MAE=466   TimeSeriesSplit MAE=957
TimeSeriesSplit folds (train rows -> test rows):
  train 0..125 -> test 126..246
  train 0..246 -> test 247..367
  train 0..367 -> test 368..488
  train 0..488 -> test 489..609
  train 0..609 -> test 610..730
```

<div dir="rtl">

**چه می‌بینیم** (مجموعه‌داده‌ی Telco [churn](12-glossary.md#term-churn) شامل 7043 مشتری یک شرکت مخابراتی؛ churn یعنی مشتری ریزش کرده و سرویس را قطع کرده است. نرخ churn برابر 0.265 است):

- هر سه قسمت نرخ churn برابر 0.265 دارند، یعنی stratify کار کرده است.
- با افزایش عمق درخت تصمیم، accuracy روی train تا 0.992 بالا می‌رود ولی روی validation از 0.784 (عمق 4) به 0.708 می‌افتد: overfitting. `None` یعنی درخت بدون محدودیت عمق رشد می‌کند و تقریباً همه‌ی train را حفظ می‌کند.
- عمق 1 با 0.735 زیر بهترین نتیجه است: underfitting. این عدد دقیقاً همان accuracy «همیشه نه بگو» است، چون `1 - 0.265 = 0.735`.
- در چندجمله‌ای، درجه‌ی 1 یک خط راست است، درجه‌ی 3 یک منحنی ملایم و درجه‌ی 15 منحنی‌ای بسیار پیچ‌وتاب. «train MAE» خطا روی همان 20 نقطه‌ی نویزی است و «error vs truth» خطا نسبت به منحنی sin بدون نویز. نتیجه: درجه‌ی 1 خطای 0.369 دارد (underfit)، درجه‌ی 3 خطای 0.063 و درجه‌ی 15 خطای واقعی 0.117. خطای train درجه‌ی 15 با این حال از درجه‌ی 3 هم کمتر است (0.128 در برابر 0.141): مدل نویز را حفظ کرده است.
- cross-validation پنج‌تایی: میانگین حدود 0.79 با std حدود 0.01 است. یعنی تفاوت‌های زیر 1 درصد معمولاً نویزند.
- leakage: انتخاب ویژگی روی کل داده accuracy برابر 0.870 داد، آن هم روی داده‌ای که هیچ الگویی ندارد. pipeline صادقانه 0.480 گرفت، و نزدیک 0.5 درست همان چیزی است که برای داده‌ی بی‌الگو انتظار داریم. دلیل عدد بالا: از میان 2000 ستون نویز، 20 ستونی را انتخاب کردیم که به‌طور اتفاقی بیشتر با برچسب‌ها هم‌خوانند. برای این انتخاب برچسب‌های همه‌ی ردیف‌ها را دیده بودیم، از جمله fold‌های امتحان.
- روی داده‌ی دوچرخه (bike sharing) با random KFold مقدار MAE برابر 466 شد ولی با `TimeSeriesSplit` برابر 957. یعنی split تصادفی خطا را نصف نشان داد. دلیل اصلی: در split تصادفی، روزهای همسایه‌ی هر روز آزمون داخل train هستند. دلیل دوم: در `TimeSeriesSplit` داده‌ی آموزشی کمتر است و مدل درختی رشد سال 2012 را از گذشته نمی‌تواند حدس بزند.
- هر fold حدود 121 ردیف (`731 // 6`) آزمون دارد و train همیشه از ردیف 0 تا قبل از آن ادامه دارد.

</div>

---

<div dir="rtl">

<a id="sec-5"></a>

## بخش هـ: معیارهای ارزیابی، baseline و seasonality

<a id="confusion-matrix"></a>

### ماتریس درهم‌ریختگی (confusion matrix)

در طبقه‌بندی دودویی (دو کلاس) هر پیش‌بینی یکی از چهار حالت است. مثال با spam:

- **TP**: spam بود و spam گفتیم.
- **[FP](12-glossary.md#term-false-positive)**: ham بود و اشتباهاً spam گفتیم.
- **FN**: spam بود و آن را از دست دادیم.
- **TN**: ham بود و ham گفتیم.

معیارهای طبقه‌بندی (accuracy، precision، recall، F1) از همین چهار عدد ساخته می‌شوند. در `sklearn` ترتیبِ `confusion_matrix(...).ravel()` همین است: `tn, fp, fn, tp`.

</div>

![ماتریس درهم‌ریختگی یک فیلتر spam روی 1000 پیام؛ precision ستون چپ و recall ردیف بالا را می‌خواند](figures/ch01_confusion_matrix.png)

<div dir="rtl">

<a id="accuracy"></a>

### Accuracy و چرا گاهی دروغ می‌گوید

**Accuracy** یعنی درصد پیش‌بینی‌های درست. وقتی 87٪ پیام‌ها ham هستند، مدلی که همیشه «ham» می‌گوید accuracy برابر 0.866 دارد و هیچ spam را نمی‌گیرد. پس وقتی کلاس‌ها نامتوازن‌اند، accuracy به‌تنهایی کافی نیست.

<a id="precision-recall"></a>

### Precision، recall و F1

</div>

```text
precision = TP / (TP + FP)   # of everything we flagged, how much was really positive
recall    = TP / (TP + FN)   # of everything really positive, how much did we find
F1        = 2 * P * R / (P + R)   # harmonic mean: both P and R must be high
```

<div dir="rtl">

**[Precision](12-glossary.md#term-precision)** یعنی از میان چیزهایی که «مثبت» اعلام کردیم، چند درصد واقعاً مثبت بودند. **[Recall](12-glossary.md#term-recall)** یعنی از میان همه‌ی مثبت‌های واقعی، چند درصد را پیدا کردیم.

مثال: فیلتر spam، 10 پیام را spam اعلام کرد و 8 تایشان واقعاً spam بودند؛ پس precision برابر 0.8 است. اگر در کل 40 پیام spam وجود داشت، فقط 8 تا را گرفتیم و recall برابر 0.2 است.

**[F1](12-glossary.md#term-f1)** میانگین هماهنگ این دو است و فقط وقتی بالاست که هر دو بالا باشند. مثلاً precision برابر 1 و recall برابر 0.01 فقط F1 حدود 0.02 می‌دهد، نه میانگین 0.5.

Precision وقتی مهم‌تر است که «هشدار اشتباه» گران تمام شود (مثلاً مسدودکردن یک کاربر بی‌گناه)، و recall وقتی که «از دست دادن» گران باشد. این دو با هم در تضادند: اگر **threshold** (آستانه‌ی تصمیم) را پایین بیاوری، recall بالا می‌رود و precision معمولاً پایین می‌آید.

<a id="roc-pr"></a>

### Threshold، ROC-AUC و PR-AUC

بیشتر مدل‌ها (از جمله logistic regression) برای هر نمونه یک احتمال، یعنی عددی بین 0 و 1، می‌دهند. **Threshold** تصمیم می‌گیرد از چه عددی به بعد بگوییم «مثبت». مثلاً با threshold برابر 0.5، پیامکی که احتمال spam بودنش 0.7 است spam اعلام می‌شود.

**[ROC-AUC](12-glossary.md#term-pr-auc)** کیفیت رتبه‌بندی نمونه‌ها را مستقل از threshold می‌سنجد. معنایش این است: اگر یک نمونه‌ی مثبت و یک نمونه‌ی منفی را تصادفی برداریم، با چه احتمالی مدل به نمونه‌ی مثبت نمره‌ی بالاتری می‌دهد؟ مقدار 0.5 یعنی شانسی و 1 یعنی کامل.

**PR-AUC** (که `average_precision_score` آن را تخمین می‌زند) خلاصه‌ای از رابطه‌ی precision و recall در همه‌ی thresholdهاست. وقتی کلاس مثبت کمیاب است آموزنده‌تر است. مقدار پایه‌ی آن برابر نرخ کلاس مثبت است.

<a id="regression-metrics"></a>

### خطای پیش‌بینی عددی: MAE، RMSE، MAPE، WAPE، MASE

برای چهار عدد زیر، خطا یعنی پیش‌بینی منهای مقدار واقعی:

</div>

```text
actual   = [100, 120, 80, 110]
forecast = [90, 130, 85, 100]
errors   = [-10, 10, 5, -10]
```

<div dir="rtl">

پنج معیار رایج از این خطاها ساخته می‌شود:

- **MAE** (میانگین قدرمطلق خطا): `8.75`. همان واحد داده.
- **RMSE** (جذر میانگین مربع خطا): `9.01`. خطاها را اول به توان دو می‌رساند، پس خطاهای بزرگ را بیشتر جریمه می‌کند.
- **MAPE** (میانگین خطای درصدی): 8.42٪. مشکل: اگر مقدار واقعی نزدیک صفر باشد منفجر می‌شود.
- **[WAPE](12-glossary.md#term-mase)** (مجموع قدرمطلق خطا تقسیم بر مجموع مقدار واقعی): `35 / 410`، یعنی 8.54٪. نسخه‌ی پایدار MAPE.
- **MASE**: MAE تقسیم بر MAE روش [naive](12-glossary.md#term-naive). naive یعنی تکرار مقدار قبلی؛ همان baseline ساده‌ای که در بخش بعد می‌گوییم، و معمولاً روی داده‌های آموزشی حساب می‌شود. کمتر از 1 یعنی از naive بهتری. MASE واحد ندارد و برای مقایسه‌ی سری‌های مختلف عالی است.

مثال برای همان چهار عدد: naive به‌جای 120 و 80 و 110 مقدار قبلی، یعنی 100 و 120 و 80، را می‌گوید:

</div>

```text
naive errors = [20, 40, 30]    ->  MAE of naive = 30
MASE = 8.75 / 30 = 0.29
```

<div dir="rtl">


<a id="baseline"></a>

### Baseline: هر پروژه از اینجا شروع می‌شود

**Baseline** ساده‌ترین روش معقول است:

- برای طبقه‌بندی: «همیشه کلاس اکثریت را بگو».
- برای سری زمانی: **naive** (مقدار دیروز) یا **seasonal naive** (مقدار همان روز هفته‌ی پیش).

مثال: برای پیش‌بینی تعداد تیکت‌های فردا، naive می‌گوید «همان تعداد دیروز» و seasonal naive می‌گوید «همان تعداد همین روز هفته‌ی پیش». اگر مدل پیچیده‌ات baseline را نبرد، به درد نمی‌خورد؛ و اگر ببرد، حالا می‌دانی دقیقاً چقدر ارزش دارد. این ایده در [فصل 5](05-forecasting.md) به «[forecast gate](12-glossary.md#term-forecast-gate)» تبدیل می‌شود، یعنی قاعده‌ای که پیش‌بینی را فقط وقتی نشان می‌دهد که از baseline بهتر باشد.

<a id="seasonality"></a>

### Seasonality و trend

**[Trend](12-glossary.md#term-seasonality)** (روند) جهت بلندمدت داده است، یعنی رشد یا افت. **Seasonality** (فصلی‌بودن) الگوی تکرارشونده با دوره‌ی ثابت است، مثل الگوی هفتگی یا سالانه. مثال: فروش یک کافه هر جمعه بیشتر از روزهای دیگر است (seasonality هفتگی) و سال‌به‌سال هم رشد می‌کند (trend). ساده‌ترین راه دیدنشان این است که داده را با `groupby` بر اساس روز هفته یا ماه گروه کنی و میانگین بگیری. در کد پایین هر دو را روی داده‌های دوچرخه می‌بینیم.

### اجرا کن: بخش هـ

</div>

```python
"""Chapter 01, part E: classification and regression metrics, baselines, seasonality."""
import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (average_precision_score, confusion_matrix, f1_score,
                             mean_absolute_error, precision_score, recall_score,
                             roc_auc_score, root_mean_squared_error)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from ch01_common import SEED, load_bike_day, load_sms, load_telco

print("--- accuracy lies under imbalance (SMS spam) ---")
sms = load_sms()
print(f"spam share={sms.y.mean():.3f}; 'always say ham' accuracy={(sms.y == 0).mean():.3f}, spam found=0")

print("\n--- a tiny confusion matrix, by hand and by sklearn ---")
y_true = np.array([1, 1, 1, 1, 0, 0, 0, 0, 0, 0])
y_pred = np.array([1, 1, 0, 0, 1, 0, 0, 0, 0, 0])
tn, fp, fn, tp = confusion_matrix(y_true, y_pred).ravel()
print(f"TP={tp} FP={fp} FN={fn} TN={tn}")
print(f"precision = TP/(TP+FP) = {tp}/{tp + fp} = {tp / (tp + fp):.3f}   (sklearn {precision_score(y_true, y_pred):.3f})")
print(f"recall    = TP/(TP+FN) = {tp}/{tp + fn} = {tp / (tp + fn):.3f}   (sklearn {recall_score(y_true, y_pred):.3f})")
p, r = tp / (tp + fp), tp / (tp + fn)
print(f"F1 = 2PR/(P+R) = {2 * p * r / (p + r):.3f}   (sklearn {f1_score(y_true, y_pred):.3f})")

print("\n--- Telco churn: baseline vs logistic regression ---")
telco = load_telco()
X = telco[["tenure", "MonthlyCharges", "TotalCharges", "SeniorCitizen"]].fillna(0.0)
y = (telco["Churn"] == "Yes").astype(int)
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, stratify=y, random_state=SEED)
base = DummyClassifier(strategy="most_frequent").fit(Xtr, ytr)
print(f"majority-class baseline: accuracy={base.score(Xte, yte):.3f} recall={recall_score(yte, base.predict(Xte)):.3f}")
model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)).fit(Xtr, ytr)
proba = model.predict_proba(Xte)[:, 1]
print(f"ROC-AUC={roc_auc_score(yte, proba):.3f}  PR-AUC(average precision)={average_precision_score(yte, proba):.3f}  "
      f"(PR-AUC of a random model = churn rate = {yte.mean():.3f})")
print("threshold  precision  recall   F1   flagged")
for t in [0.2, 0.3, 0.5, 0.7]:
    pred = (proba >= t).astype(int)
    print(f"{t:9.1f}  {precision_score(yte, pred):9.3f}  {recall_score(yte, pred):6.3f}  "
          f"{f1_score(yte, pred):.3f}  {pred.sum():6d}")

print("\n--- regression metrics on 4 numbers, by hand ---")
actual = np.array([100.0, 120.0, 80.0, 110.0])
forecast = np.array([90.0, 130.0, 85.0, 100.0])
err = forecast - actual
print("errors:", err)
print(f"MAE  = mean|e|          = {np.abs(err).mean():.2f}  (sklearn {mean_absolute_error(actual, forecast):.2f})")
print(f"RMSE = sqrt(mean(e^2))  = {np.sqrt((err ** 2).mean()):.2f}  (sklearn {root_mean_squared_error(actual, forecast):.2f})")
print(f"MAPE = mean(|e|/actual) = {(np.abs(err) / actual).mean() * 100:.2f}%")
print(f"WAPE = sum|e|/sum(actual) = {np.abs(err).sum() / actual.sum() * 100:.2f}%")
naive_scale = np.abs(np.diff(actual)).mean()  # in-sample error of 'repeat the previous value'
print(f"MASE = MAE / naive MAE = {np.abs(err).mean():.2f} / {naive_scale:.2f} = {np.abs(err).mean() / naive_scale:.3f}")
print("MAPE trap: actual=1, forecast=11 gives", f"{abs(11 - 1) / 1 * 100:.0f}% while actual=1000, forecast=1010 gives {abs(1010 - 1000) / 1000 * 100:.0f}%")

print("\n--- baselines for a time series (daily bike rentals, last 60 days as test) ---")
bike = load_bike_day()
y_all = bike["cnt"].to_numpy(dtype=float)
train, test = y_all[:-60], y_all[-60:]
history = np.concatenate([train, test])
naive = history[len(train) - 1:-1]       # one-day-ahead: yesterday's value
seasonal = history[len(train) - 7:-7]    # one-day-ahead: same weekday last week
scale = np.abs(np.diff(train)).mean()
for name, f in [("naive (yesterday)", naive), ("seasonal naive (7 days ago)", seasonal)]:
    mae = mean_absolute_error(test, f)
    print(f"{name:28s} MAE={mae:7.1f} WAPE={np.abs(test - f).sum() / test.sum():.3f} MASE={mae / scale:.3f}")

print("\n--- seasonality and trend ---")
bike["weekday_name"] = bike["dteday"].dt.day_name()
order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
wk = bike.groupby("weekday_name")["cnt"].mean().reindex(order).round(0)
print("mean rentals by weekday:\n" + wk.to_string())
by_year = bike.groupby(bike["dteday"].dt.year)["cnt"].mean().round(0)
print("mean rentals by year:\n" + by_year.to_string())
by_month = bike.groupby(bike["dteday"].dt.month)["cnt"].mean().round(0)
print("mean rentals by month:", by_month.astype(int).tolist())
```

```text
--- accuracy lies under imbalance (SMS spam) ---
spam share=0.134; 'always say ham' accuracy=0.866, spam found=0

--- a tiny confusion matrix, by hand and by sklearn ---
TP=2 FP=1 FN=2 TN=5
precision = TP/(TP+FP) = 2/3 = 0.667   (sklearn 0.667)
recall    = TP/(TP+FN) = 2/4 = 0.500   (sklearn 0.500)
F1 = 2PR/(P+R) = 0.571   (sklearn 0.571)

--- Telco churn: baseline vs logistic regression ---
majority-class baseline: accuracy=0.735 recall=0.000
ROC-AUC=0.820  PR-AUC(average precision)=0.600  (PR-AUC of a random model = churn rate = 0.265)
threshold  precision  recall   F1   flagged
      0.2      0.449   0.876  0.594     910
      0.3      0.514   0.709  0.596     644
      0.5      0.643   0.452  0.531     328
      0.7      0.792   0.122  0.212      72

--- regression metrics on 4 numbers, by hand ---
errors: [-10.  10.   5. -10.]
MAE  = mean|e|          = 8.75  (sklearn 8.75)
RMSE = sqrt(mean(e^2))  = 9.01  (sklearn 9.01)
MAPE = mean(|e|/actual) = 8.42%
WAPE = sum|e|/sum(actual) = 8.54%
MASE = MAE / naive MAE = 8.75 / 30.00 = 0.292
MAPE trap: actual=1, forecast=11 gives 1000% while actual=1000, forecast=1010 gives 1%

--- baselines for a time series (daily bike rentals, last 60 days as test) ---
naive (yesterday)            MAE=  789.6 WAPE=0.175 MASE=1.090
seasonal naive (7 days ago)  MAE= 1488.6 WAPE=0.330 MASE=2.055

--- seasonality and trend ---
mean rentals by weekday:
weekday_name
Monday       4338.0
Tuesday      4511.0
Wednesday    4549.0
Thursday     4667.0
Friday       4690.0
Saturday     4551.0
Sunday       4229.0
mean rentals by year:
dteday
2011    3406.0
2012    5600.0
mean rentals by month: [2176, 2655, 3692, 4485, 5350, 5772, 5564, 5664, 5767, 5199, 4247, 3404]
```

<div dir="rtl">

**چه می‌بینیم:**

- مثال کوچک: `TP=2`، `FP=1`، `FN=2` و `TN=5`. precision برابر 0.667، recall برابر 0.500 و F1 برابر 0.571 است و دقیقاً با sklearn یکی است.
- Telco: baseline اکثریت accuracy برابر 0.735 دارد ولی recall صفر، یعنی هیچ مشتری ریزشی را پیدا نمی‌کند. مدل logistic روی چهار ویژگی عددی ROC-AUC برابر 0.820 و PR-AUC برابر 0.600 دارد. مقدار پایه برای مدل شانسی 0.265 است.
- جدول threshold: ستون flagged تعداد مشتری‌هایی است که با آن آستانه «ریزشی» علامت می‌خورند. در test جمعاً 1761 نفر هستند. با بالا رفتن threshold از 0.2 تا 0.7، precision از 0.449 به 0.792 می‌رسد و recall از 0.876 به 0.122 می‌افتد. بهترین F1 حوالی 0.2 تا 0.3 است. هیچ threshold «درست» مطلقی وجود ندارد؛ انتخابش به هزینه‌ی خطاها بستگی دارد (در [فصل 8](08-calibration.md)).
- در MAPE: خطای 10 روی مقدار 1 می‌شود 1000٪، ولی همان خطای 10 روی مقدار 1000 فقط 1٪ می‌شود.
- [سری زمانی](12-glossary.md#term-time-series) (60 روز آخر دوچرخه): naive با MAE برابر 789.6 و MASE برابر 1.090 از seasonal naive (MAE برابر 1488.6) بهتر درآمد. در این داده‌ی روزانه الگوی هفتگی ضعیف است (میانگین روزهای هفته بین 4229 و 4690). احتمالاً آب‌وهوا اثر بیشتری دارد، ولی این فرض را آزمایش نکرده‌ایم. نتیجه‌ی مهم این است که seasonal naive همیشه برنده نیست؛ برای همین هر دو baseline را حساب می‌کنیم.
- MASE خودِ naive دقیقاً 1 نیست، چون مقیاس MASE از دوره‌ی train حساب شده و دوره‌ی test نوسان بیشتری دارد.
- trend و seasonality: میانگین سال 2011 برابر 3406 و سال 2012 برابر 5600 است (رشد). میانگین ماهانه از 2176 در ژانویه تا 5772 در ژوئن می‌رود (فصلی‌بودن).

</div>

---

<div dir="rtl">

<a id="sec-6"></a>

## اشتباه‌های رایج

1. گزارش accuracy روی داده‌ی نامتوازن، بدون baseline و بدون recall.
2. انتخاب threshold یا hyperparameter روی test. test فقط برای عدد نهایی است.
3. split تصادفی روی داده‌ی زمان‌دار، یا آموزش دادن scaler و انتخاب ویژگی پیش از split.
4. ردیف‌های تکراری بین train و test. (در همین مجموعه‌داده‌ی فارسی، [فصل 2](02-text-classification.md) نشان می‌دهد که چنین چیزی واقعاً رخ داده است.)
5. استفاده از میانگین و std روی داده‌ی کج و پر از outlier، به‌جای median و MAD.
6. باور اینکه correlation بالا یعنی علت.
7. تفسیر تفاوت‌های کوچک بین دو مدل، بدون در نظر گرفتن پراکندگی نتیجه‌های cross-validation.
8. فراموش کردن `ddof` در variance و std.

<a id="sec-7"></a>

## تمرین‌ها

راه‌حل هر تمرین بخشی از فایل `code/ch01_g_exercises.py` است. اول خودت امتحان کن، بعد راه‌حل را باز کن یا کل فایل را اجرا کن: `uv run python code/ch01_g_exercises.py`.

**تمرین 1.** طول نظرها را به‌جای کلمه با نویسه (`chars`) بسنج و برای هر برچسب mean، median و MAD را حساب کن. کدام برچسب بلندترین median را دارد؟ چرا mean و median با هم فرق دارند؟

</div>

<details>
<summary dir="rtl">راه‌حل</summary>

```python
# excerpt from code/ch01_g_exercises.py (imports at the top of that file)
print("=== Exercise 1: review length (chars) per label ===")
df = load_dksf_train()
df["chars"] = df["text"].str.len()
names = {0: "negative", 1: "positive", 2: "neutral"}
for label, g in df.groupby("label"):
    v = g["chars"].to_numpy()
    print(f"{names[label]:9s} n={len(v):5d} mean={v.mean():6.1f} median={np.median(v):5.1f} "
          f"MAD={stats.median_abs_deviation(v):5.1f}")
```

```text
=== Exercise 1: review length (chars) per label ===
negative  n=10206 mean= 126.3 median= 96.0 MAD= 51.0
positive  n= 9587 mean= 110.2 median= 71.0 MAD= 40.0
neutral   n= 8809 mean= 141.2 median= 83.0 MAD= 57.0
```

<div dir="rtl">

برچسب negative بلندترین median را دارد (96) و در هر سه برچسب mean از median بزرگ‌تر است (توزیع دُم‌بلند). neutral بیشترین mean (141.2) را دارد ولی median آن از negative کمتر است (83): چند نظر خیلی طولانی mean را بالا برده‌اند. فاصله‌ی mean و median خودش نشانه‌ی کجی توزیع است.

</div>

</details>

<div dir="rtl">

**تمرین 2.** با Bayes و شمارش، `P(spam | urgent)` را در SMS حساب کن. آیا با شمارش مستقیم یکی است؟

</div>

<details>
<summary dir="rtl">راه‌حل</summary>

```python
# excerpt from code/ch01_g_exercises.py (imports at the top of that file)
print("\n=== Exercise 2: Bayes for the word 'urgent' in SMS ===")
sms = load_sms()
has = sms["text"].str.contains("urgent", case=False)
spam = sms["y"] == 1
prior = spam.mean()
like_spam = (has & spam).sum() / spam.sum()
like_ham = (has & ~spam).sum() / (~spam).sum()
post = like_spam * prior / (like_spam * prior + like_ham * (1 - prior))
print(f"P(urgent|spam)={like_spam:.4f} P(urgent|ham)={like_ham:.4f}")
print(f"Bayes P(spam|urgent)={post:.4f}  direct count={(has & spam).sum() / has.sum():.4f}  (n with 'urgent'={has.sum()})")
```

```text
=== Exercise 2: Bayes for the word 'urgent' in SMS ===
P(urgent|spam)=0.0830 P(urgent|ham)=0.0015
Bayes P(spam|urgent)=0.8986  direct count=0.8986  (n with 'urgent'=69)
```

<div dir="rtl">

هر دو راه 0.8986 می‌دهند، چون فرمول Bayes فقط بازآرایی همان شمارش است. توجه: فقط 69 پیام این کلمه را دارند، پس عدد نسبتاً نامطمئن است.

</div>

</details>

<div dir="rtl">

**تمرین 3.** در Telco، پایین‌ترین threshold را (با گام 0.05، از 0.30 به بالا) پیدا کن که precision آن دست‌کم 0.70 باشد. آیا precision همیشه با بالا رفتن threshold بالا می‌رود؟

</div>

<details>
<summary dir="rtl">راه‌حل</summary>

```python
# excerpt from code/ch01_g_exercises.py (imports at the top of that file)
print("\n=== Exercise 3: the lowest threshold with precision >= 0.70 (Telco) ===")
telco = load_telco()
X = telco[["tenure", "MonthlyCharges", "TotalCharges", "SeniorCitizen"]].fillna(0.0)
y = (telco["Churn"] == "Yes").astype(int)
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, stratify=y, random_state=SEED)
proba = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)).fit(Xtr, ytr).predict_proba(Xte)[:, 1]
for t in np.arange(0.30, 0.801, 0.05):
    pred = (proba >= t).astype(int)
    p = precision_score(yte, pred, zero_division=0)
    print(f"t={t:.2f} precision={p:.3f} flagged={pred.sum()}")
    if p >= 0.70:
        print(f"-> first threshold on this grid with precision >= 0.70: {t:.2f}")
        break
```

```text
=== Exercise 3: the lowest threshold with precision >= 0.70 (Telco) ===
t=0.30 precision=0.514 flagged=644
t=0.35 precision=0.532 flagged=577
t=0.40 precision=0.563 flagged=487
t=0.45 precision=0.606 flagged=398
t=0.50 precision=0.643 flagged=328
t=0.55 precision=0.682 flagged=267
t=0.60 precision=0.694 flagged=183
t=0.65 precision=0.680 flagged=122
t=0.70 precision=0.792 flagged=72
-> first threshold on this grid with precision >= 0.70: 0.70
```

<div dir="rtl">

روی این جدول گام‌به‌گام، اولین threshold که precision آن دست‌کم 0.70 است همان 0.70 است (precision برابر 0.792 و 72 مشتری علامت‌خورده). precision یکنوا نیست: از threshold برابر 0.60 (precision برابر 0.694) به 0.65 (برابر 0.680) پایین آمد. احتمالاً دلیلش این است که با بالا رفتن threshold تعداد نمونه‌های باقی‌مانده کم می‌شود و precision نوسان بیشتری پیدا می‌کند. به همین دلیل threshold را باید روی یک validation به‌اندازه‌ی کافی بزرگ انتخاب کرد.

</div>

</details>

<div dir="rtl">

**تمرین 4.** یک baseline سوم بساز: میانگین 7 روز گذشته. آیا از naive بهتر است؟

</div>

<details>
<summary dir="rtl">راه‌حل</summary>

```python
# excerpt from code/ch01_g_exercises.py (imports at the top of that file)
print("\n=== Exercise 4: a third baseline, mean of the last 7 days (bike, last 60 days) ===")
bike = load_bike_day()
y_all = bike["cnt"].to_numpy(dtype=float)
train, test = y_all[:-60], y_all[-60:]
hist = np.concatenate([train, test])
avg7 = np.array([hist[i - 7:i].mean() for i in range(len(train), len(hist))])
naive = hist[len(train) - 1:-1]
scale = np.abs(np.diff(train)).mean()
for name, f in [("naive", naive), ("mean of last 7 days", avg7)]:
    mae = mean_absolute_error(test, f)
    print(f"{name:20s} MAE={mae:7.1f} MASE={mae / scale:.3f}")
```

```text
=== Exercise 4: a third baseline, mean of the last 7 days (bike, last 60 days) ===
naive                MAE=  789.6 MASE=1.090
mean of last 7 days  MAE=  961.6 MASE=1.327
```

<div dir="rtl">

نه: MASE برابر 1.327 است در برابر 1.090 برای naive. در این پنجره‌ی 60 روزه، «دیروز» از «میانگین هفته‌ی گذشته» بهتر است. نتیجه به همین پنجره وابسته است؛ برای نتیجه‌گیری قطعی باید چند پنجره‌ی آزمون پیاپی ([backtest](12-glossary.md#term-backtest)) بگیری ([فصل 5](05-forecasting.md)).

</div>

</details>

<div dir="rtl">

<a id="sec-8"></a>

## چک‌لیست قبل از رفتن به فصل بعد

- می‌دانم چرا median و MAD از mean و std مقاوم‌ترند.
- می‌توانم `P(A | B)` را بشمارم و با Bayes برگردانم.
- می‌دانم sigmoid چه می‌کند و log-odds چیست.
- فرق train، validation و test را می‌دانم و می‌دانم چرا به pipeline نیاز داریم.
- precision، recall، F1 و MASE را روی چهار عدد با دست حساب می‌کنم.
- هر پروژه را با یک baseline شروع می‌کنم.

فصل بعد: [فصل 2: طبقه‌بندی متن](02-text-classification.md). واژه‌های این فصل در [فصل 12: واژه‌نامه](12-glossary.md) هم جمع شده‌اند.

<a id="sec-9"></a>

## منابع

</div>

- scikit-learn, Cross-validation: <https://scikit-learn.org/stable/modules/cross_validation.html>
- scikit-learn, Metrics and scoring: <https://scikit-learn.org/stable/modules/model_evaluation.html>
- scikit-learn, `TimeSeriesSplit`: <https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.TimeSeriesSplit.html>
- scikit-learn, `StratifiedKFold`: <https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.StratifiedKFold.html>
- scikit-learn, `root_mean_squared_error`: <https://scikit-learn.org/stable/modules/generated/sklearn.metrics.root_mean_squared_error.html>
- scikit-learn, `average_precision_score`: <https://scikit-learn.org/stable/modules/generated/sklearn.metrics.average_precision_score.html>
- scikit-learn, `DummyClassifier`: <https://scikit-learn.org/stable/modules/generated/sklearn.dummy.DummyClassifier.html>
- scikit-learn, `CountVectorizer`: <https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.CountVectorizer.html>
- scikit-learn, Common pitfalls (leakage, pipelines): <https://scikit-learn.org/stable/common_pitfalls.html>
- scikit-learn, Underfitting vs overfitting example: <https://scikit-learn.org/stable/auto_examples/model_selection/plot_underfitting_overfitting.html>
- SciPy, `median_abs_deviation`: <https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.median_abs_deviation.html>
- SciPy, `trim_mean`: <https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.trim_mean.html>
- SciPy, `spearmanr`: <https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.spearmanr.html>
- NumPy, `percentile`: <https://numpy.org/doc/stable/reference/generated/numpy.percentile.html>
- Hyndman and Athanasopoulos, Forecasting: Principles and Practice, forecast accuracy (MAE, MAPE, MASE): <https://otexts.com/fpp3/accuracy.html>
- Unicode General Punctuation chart (U+200C ZWNJ): <https://www.unicode.org/charts/PDF/U2000.pdf>
- Datasets: SMS Spam Collection (CC BY 4.0) <https://archive.ics.uci.edu/dataset/228/sms+spam+collection>; Bike Sharing (CC BY 4.0) <https://archive.ics.uci.edu/dataset/275/bike+sharing+dataset>; Digikala/SnappFood comments (no licence stated, educational use) <https://huggingface.co/datasets/hezarai/sentiment-dksf>; Telco churn (IBM repo, data licence not stated) <https://github.com/IBM/telco-customer-churn-on-icp4d>

<!-- nav-footer -->
---

<div dir="rtl">

قبلی: [فصل 0a: پایتون برای داده، مخصوص برنامه‌نویس TypeScript](00a-python-for-data.md) · [فهرست دوره](README.md) · بعدی: [فصل 2: طبقه‌بندی متن فارسی با n-gramهای هش‌شده و یک مدل خطی](02-text-classification.md)

<sub>[یادستان](https://yaadestan.com) — <bdi>https://yaadestan.com</bdi></sub>

</div>
<!-- /nav-footer -->

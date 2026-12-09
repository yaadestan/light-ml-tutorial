<div dir="rtl">

# چالش 1 — داده‌ی خام همیشه کثیف است

</div>

<div dir="rtl">

> **هدف:** پیش از آموزش هر مدل، فایل خام را «بازجویی» کنیم: چه نوع خطاهایی دارد، هر خطا چند ردیف را خراب می‌کند و بعد از پاک‌سازی چند ردیف برایمان می‌ماند. خروجی این فصل یک فایل تمیز است که همه‌ی فصل‌های بعدی از آن استفاده می‌کنند.

[برگشت به نقشه‌ی پروژه](README.md)

<a id="sec-1"></a>

## ماجرا

دوشنبه صبح است. تیم پشتیبانی یک شرکت سفارش غذا می‌گوید: «روزی هزاران نظر منفی می‌آید و ما فقط چند ده تایش را می‌خوانیم. یک نفر یا چیزی باید نظرهای ناراضی را جدا کند و بفرستد برای ما.» داده‌ای که داریم، یک فایل `comments.csv` با حدود 1.3 میلیون نظر واقعی کاربران است، از اکتبر 2015 تا ژانویه‌ی 2025 (حدود 1394 تا 1403 شمسی). تاریخ‌های فایل میلادی‌اند، پس از اینجا به بعد سال‌ها را میلادی می‌نویسیم.

وسوسه‌ی اول این است که فایل را باز کنیم و مستقیم مدل بسازیم. ولی هر فایل واقعی چند خطای پنهان دارد، و هر خطا بی‌سروصدا عدد نهایی را خراب می‌کند. در این فصل فقط بازجویی می‌کنیم و برای هر خطا سه چیز می‌نویسیم: **علامت** (چه دیدیم)، **علت** و **اصلاح**.

<a id="sec-2"></a>

## مفاهیم این فصل

- **معنای `y` در این پروژه (مهم، با فصل‌های قبلی فرق دارد):** در فصل‌های آموزشی قبل، `y = 1` معمولاً «نظر مثبت» بود. در این پروژه برعکس است: **`y = 1` یعنی نظر منفی (ناراضی)** و `y = 0` یعنی مثبت. مثل آزمایش پزشکی است: «جواب مثبت» یعنی بیماری پیدا شده، نه اینکه خبر خوبی باشد. اینجا هم هدف جست‌وجوی ما (`1`) شکایت است. پس در همه‌ی چالش‌ها precision و recall و F1 را برای شکایت‌ها می‌خوانیم، «flagged» یعنی «به پشتیبانی فرستاده‌شده» و «missed» یعنی شکایتی که گم شد.
- **نوع داده ([dtype](../12-glossary.md#term-dtype)):** هر ستون یک نوع دارد، مثل عدد، متن یا تاریخ. اگر در ستونی که باید عدد باشد یک تکه متن بیفتد، کتابخانه‌ی خواندن فایل کل ستون را «متن» فرض می‌کند و محاسبات بعدی خراب می‌شوند. آشنایی بیشتر: [فصل 0a](../00a-python-for-data.md).
- **مقدار گمشده (missing):** سلولی که خالی است. در [pandas](../12-glossary.md#term-pandas) با `NaN` یا `NA` نشان داده می‌شود. مثال: نظری که فقط فاصله یا یک رشته‌ی خالی است برای pandas «گمشده» نیست مگر اینکه خودمان آن را به `NA` تبدیل کنیم؛ پس هم `isna()` و هم بررسی متن خالی لازم است. اگر گمشده‌ها را بی‌صدا نادیده بگیریم، میانگین‌ها و شمارش‌ها روی ردیف‌های کمتری حساب می‌شوند و کسی متوجه نمی‌شود.
- **تکراری (duplicate):** ردیف‌هایی که متنشان عیناً مثل ردیف دیگری است. مثال: «عالی» را 47,314 بار کاربران مختلف نوشته‌اند.
- **[نرمال‌سازی](../12-glossary.md#term-normalization) (normalization):** یکدست‌کردن شکل نوشتن. مثلاً «كيفيت» (با ي و ك عربی) و «کیفیت» (با ی و ک فارسی) برای چشم یکی هستند ولی برای کامپیوتر دو کلمه‌ی متفاوت‌اند. «نیم‌فاصله» ([ZWNJ](../12-glossary.md#term-zwnj)) نویسه‌ی نامرئی‌ای است که حرف‌ها را بدون چسباندن از هم جدا می‌کند، مثل فاصله‌ی وسط «می‌روم». جزئیات این کار در [مبانی، بخش ZWNJ و نرمال‌سازی](../01-stats-ml-fundamentals.md#zwnj) آمده است.
- **[Parquet](../12-glossary.md#term-parquet):** یک فرمت فایل ستونی و فشرده. خواندن آن معمولاً از [CSV](../12-glossary.md#term-csv) سریع‌تر است و نوع ستون‌ها را هم نگه می‌دارد (عدد، متن و تاریخ دوباره حدس زده نمی‌شوند).
- **[hash](../12-glossary.md#term-hash):** تابعی که هر متن را به یک رشته‌ی کوتاه و ثابت تبدیل می‌کند. از رشته‌ی نتیجه نمی‌شود به متن اصلی برگشت. مثال: شناسه‌ی 3311560 همیشه به همان رشته‌ی 12 حرفی می‌رسد، ولی از آن رشته نمی‌شود شناسه را بازسازی کرد.
  - یک نکته: شناسه‌ها عددهای کوتاه‌اند. کسی که salt را بداند می‌تواند همه‌ی شناسه‌های ممکن را امتحان کند. salt رشته‌ی ثابتی است که پیش از hash به ورودی اضافه می‌کنیم.
  - پس این کار «نام مستعارسازی» ([pseudonymization](../12-glossary.md#term-pseudonymization)) است و ناشناس‌سازی کامل نیست. برای محافظت جدی‌تر، salt را باید مخفی نگه داشت.
- **[seed](../12-glossary.md#term-seed):** عدد ثابتی که انتخاب‌های تصادفی را تکرارپذیر می‌کند. وقتی از «نمونه‌ی تصادفی» حرف می‌زنیم، با seed ثابت همیشه همان ردیف‌ها انتخاب می‌شوند (در این آموزش همه‌جا 42).
- **حریم خصوصی و [PII](../12-glossary.md#term-pii):** اطلاعاتی که بتواند یک آدم را مشخص کند (PII) باید محافظت شود. ستون `sender` نام کوچک مشتری است و `customerId` شناسه‌ی او. ما `sender` را اصلاً نمی‌خوانیم و `customerId` را بلافاصله با یک hash یک‌طرفه به «نام مستعار» تبدیل می‌کنیم. هیچ‌جای این پروژه شناسه‌ی اصلی چاپ نمی‌شود.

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

<div dir="rtl">

نکته: `vendors.csv` هم دانلود می‌شود ولی در این پروژه نمی‌خوانیمش (دلیل در [نقشه‌ی پروژه](README.md)). از `comments.csv` فقط ستون `code` را به‌عنوان `vendor` نگه می‌داریم.

</div>

<div dir="rtl">

<a id="pii-hash"></a>

## قدم صفر: خواندن فایل و پنهان‌کردن اطلاعات شخصی

اجرا (از ریشه‌ی پروژه، بعد از دانلود داده): `uv run python code/project/p00_prepare.py`. این اسکریپت فقط ستون‌های لازم را از CSV می‌خواند، شناسه‌ی مشتری را به یک نام مستعار 12 حرفی تبدیل می‌کند و نتیجه را در `outputs/project/reviews_raw.parquet` می‌نویسد. نوشتن به‌صورت اتمیک است: ابتدا در فایل موقت `.part` می‌نویسیم و بعد با `os.replace` نامش را عوض می‌کنیم؛ پس اگر اسکریپت وسط کار قطع شود، فایل نیمه‌کاره‌ای باقی نمی‌ماند که بعداً کسی آن را «سالم» فرض کند.

یک نکته‌ی کوچک ولی واقعی: بار اول که فایل را خواندیم، pandas هشدار داد که ستون `commentId` «انواع مختلف دارد». دلیلش این است که همین ستون در دو ردیف به‌جای عدد متن دارد (پایین‌تر می‌بینیم). برای همین نوعش را صریحاً `string` گذاشتیم.

چرا فقط 12 حرف از hash؟ 12 حرف در مبنای 16 یعنی 48 بیت. فایل خام حدود 354 هزار مشتری متمایز دارد. به دلیل «مسئله‌ی تولد» (هر مشتری با همه‌ی مشتری‌های دیگر مقایسه می‌شود، یعنی حدود `354000 × 354000 / 2` جفت، و هر جفت با احتمال `1 / 2^48` یکسان از آب درمی‌آید)، احتمال اینکه دست‌کم یک جفت تصادفاً نام مستعار یکسان بگیرند حدود 0.02٪ است که برای گروه‌بندی مشتری‌ها کاملاً ناچیز است و در هر ردیف رشته‌ی کوتاه‌تری ذخیره می‌شود. اگر کار به شمارش دقیق هویت‌ها می‌رسید، رشته‌ی بلندتر می‌گذاشتیم.

</div>

```python
"""Project step 0: load the raw SnappFood comments once, drop/hash personal fields, cache a compact parquet.

Run: uv run python code/project/p00_prepare.py
Output: outputs/project/reviews_raw.parquet  (atomic write; later scripts reuse it)
"""
import hashlib
import os
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # make `import common` work
import common  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")

USE = ["commentId", "createdDate", "customerId", "commentText", "rating", "rate", "feeling", "status",
       "expeditionType", "code"]
SALT = "light-ml-tutorial"  # a fixed salt: the hash only has to be stable, not secret


def pseudonym(x) -> str:
    """Stable pseudonym of a customer id. The raw id never leaves this function."""
    if pd.isna(x):
        return ""
    return hashlib.sha256(f"{SALT}:{int(x)}".encode()).hexdigest()[:12]


def main() -> Path:
    out = common.out_dir() / "project"
    out.mkdir(exist_ok=True)
    dest = out / "reviews_raw.parquet"
    if dest.exists():
        print(f"cached: {dest.name} ({dest.stat().st_size / 1e6:.0f} MB)")
        return dest
    src = common.dataset_file("snappfood-comments", "comments.csv")
    # Only the columns we need; `sender` (a first name) is never read at all.
    df = pd.read_csv(src, usecols=USE, dtype={"commentId": "string", "commentText": "string", "feeling": "string",
                                              "expeditionType": "string", "code": "string"})
    df["customer"] = df.pop("customerId").map(pseudonym)       # hash, then the raw id is gone
    df["createdDate"] = pd.to_datetime(df["createdDate"], errors="coerce")
    tmp = dest.with_suffix(".parquet.part")
    df.to_parquet(tmp, index=False)
    os.replace(tmp, dest)                                         # atomic: no half-written cache
    print(f"rows: {len(df)}  columns: {list(df.columns)}  -> {dest.name} ({dest.stat().st_size / 1e6:.0f} MB)")
    return dest


if __name__ == "__main__":
    main()
```

<div dir="rtl">

کد را خط‌به‌خط لازم نیست حفظ کنی؛ سه چیز را بدان:

- `usecols` یعنی فقط همین ستون‌ها را بخوان، و `dtype` یعنی نوع این ستون‌ها را خودم تعیین می‌کنم.
- `.map(pseudonym)` تابع `pseudonym` را روی هر شناسه‌ی ستون اجرا می‌کند.
- `hexdigest()[:12]` فقط 12 حرف اول رشته‌ی hash را نگه می‌دارد.

دو خط `sys.path.insert` و `import common` فقط برای این‌اند که پایتون فایل کمکی `code/common.py` را پیدا کند. این فایل مسیر پوشه‌ی داده و خروجی را می‌دهد.

خروجی:

</div>

```text
rows: 1290549  columns: ['commentId', 'createdDate', 'commentText', 'rating', 'rate', 'feeling', 'status', 'expeditionType', 'code', 'customer']  -> reviews_raw.parquet (94 MB)
```

<div dir="rtl">

<a id="sec-4"></a>

## قدم اول: بازجویی و پاک‌سازی

اجرا: `uv run python code/project/p01_clean.py`. اسکریپت سه کار می‌کند: اول یک مثال کوچک نشان می‌دهد که نرمال‌سازی چه می‌کند، بعد خطاها را می‌شمارد و در آخر یک «آبشار ردیف‌ها» (waterfall) چاپ می‌کند. آبشار نشان می‌دهد بعد از هر مرحله‌ی پاک‌سازی چند ردیف باقی می‌ماند.

این جدول مهم‌ترین ابزار شفافیت است. اگر کسی بپرسد «چرا فقط 1.16 میلیون ردیف از 1.29 میلیون ردیف خام را به‌کار بردید؟»، جوابش در همین جدول است. در چالش‌های بعد برای سرعت از یک نمونه‌ی تصادفی همین فایل تمیز آموزش می‌دهیم، ولی منبع نمونه همیشه همین 1.16 میلیون ردیف است.

در کد بارها `plib.prepare(...)` می‌بینی. `plib.py` فایل کمکی مشترک پروژه است (`code/project/plib.py`؛ در [چالش 2](02-labels-and-leakage.md#plib) کامل چاپ شده و بخش به بخش توضیح داده شده است) و `prepare` «خط لوله‌ی متن» ما است که هر نظر را به ترتیب این مراحل می‌گذراند:

1. ارقام فارسی و عربی (۱۲۳، ١٢٣) را به ارقام لاتین (123) تبدیل می‌کند و حرف‌های لاتین را کوچک می‌کند؛
2. «ي» و «ى» عربی را به «ی» و «ك» عربی را به «ک» فارسی تبدیل می‌کند؛
3. نیم‌فاصله را به فاصله‌ی معمولی تبدیل می‌کند («می‌روم» می‌شود «می روم»)، و اعراب و کشیده (ـ) را حذف می‌کند؛
4. هر چیزی که حرف یا رقم نیست (علامت نگارشی، ایموجی، ...) را به فاصله تبدیل می‌کند و فاصله‌های پشت‌سرهم را یکی می‌کند؛
5. حرفی را که 3 بار یا بیشتر پشت‌سرهم آمده به 2 بار کاهش می‌دهد («عاااالیییی» به «عاالیی»)؛
6. متن را به 400 نویسه می‌برد.

نتیجه‌ی این مراحل را ستون `norm` (متن نرمال‌شده) می‌نامیم. مثال کوچکش همان `before/after` اول خروجی پایین است.

> **یادآوری: نرمال‌سازی و نیم‌فاصله در این فصل**
>
> **چیست؟** نرمال‌سازی یعنی چند شکل نوشتنِ یک کلمه را به یک شکل برسانیم. نیم‌فاصله (ZWNJ) نویسه‌ای نامرئی است که حرف‌ها را از هم جدا می‌کند ولی فاصله نیست. دو شکل «می‌روم» (با نیم‌فاصله) و «می روم» (با فاصله) برای ما یکی‌اند، ولی برای کامپیوتر دو رشته‌ی متفاوت‌اند.
>
> **یک مثال کوچک.** در آموزش نظر «كيفيت عالی» (با ك و ي عربی) و نظر «کیفیت عالی» دو رشته‌ی متفاوت‌اند. بعد از نرمال‌سازی هر دو «کیفیت عالی» می‌شوند و مدل یک ویژگی می‌بیند.
>
> **چرا اینجا؟** مدل متن هر کلمه (و هر تکه‌ی کوتاه از کلمه) را یک [ویژگی](../12-glossary.md#term-feature) جدا می‌بیند. ویژگی یعنی یک ورودی که مدل می‌تواند برایش وزن یاد بگیرد. اگر یک کلمه با پنج املا نوشته شود، مدل پنج ویژگی جدا می‌بیند و باید هر کدام را از صفر یاد بگیرد. بدون نرمال‌سازی، تعداد ویژگی‌ها بی‌دلیل زیاد می‌شود و آموزش ضعیف‌تر می‌شود.
>
> **چطور؟** تابع `plib.prepare` همین کار را روی هر نظر می‌کند و نتیجه را در ستون `norm` می‌گذارد. جمله‌ی آزمایشی کد را ببین (اولین خروجی `before/after` پایین). ورودی «كيفيت غذا ۱۲۳ عاااالیییی بود» است که چهار ناهمواری دارد: «ك» و «ي» عربی، رقم‌های فارسی «۱۲۳»، حرف‌های تکراری در «عاااالیییی» و دو علامت تعجب آخرش. خروجی «کیفیت غذا 123 عاالیی بود» است. هر مرحله یک تغییر کوچک است: «ي» و «ك» عربی فارسی می‌شوند، «۱۲۳» به «123» لاتین می‌شود، حرف‌هایی که سه بار یا بیشتر پشت‌سرهم آمده‌اند به دو بار می‌رسند و علامت‌ها حذف می‌شوند. اثر کل کار را روی 300,000 نظر اندازه گرفتیم: کلمه‌های متمایز از 94,430 به 45,763 رسیدند، یعنی 51.5٪ کمتر. نیمی از «کلمه‌های متفاوت» فقط املای متفاوت بودند. (منظور از «کلمه‌ی متمایز» هر رشته‌ی متفاوت است که با فاصله از بقیه جدا شده باشد.) نرمال‌سازی غلط املایی را درست نمی‌کند. فقط شکل نوشتن را یکدست می‌کند.
>
> برای جزئیات بیشتر: [فصل 1، ZWNJ و نرمال‌سازی](../01-stats-ml-fundamentals.md#zwnj)
>
> **خودآزمایی:** اگر سرویس بعداً نظری با «ي» عربی بگیرد و نرمال‌سازی نکند، مدل چه می‌بیند؟
>
> <details>
> <summary dir="rtl">جواب</summary>
>
> <div dir="rtl">
>
> مدل رشته‌ای می‌بیند که در آموزش هرگز ندیده است، چون در آموزش همه‌ی «ي»ها قبلاً به «ی» فارسی تبدیل شده بودند. پس کلمه‌ای که با «ي» عربی نوشته شده برای مدل تقریباً «ناشناس» است (فقط تکه‌هایی از آن که «ي» ندارند هنوز وزن دارند) و اثر معنایی‌اش روی تصمیم گم می‌شود. برای همین نرمال‌سازی باید در آموزش و در سرویس یکسان باشد.
>
> </div>
>
> </details>


</div>

```python
"""Project chapter 1: messy raw data. Audit the raw file, then clean it step by step (with a row waterfall).

Run: uv run python code/project/p01_clean.py     (needs p00_prepare.py first; it runs it if missing)
Output: outputs/project/clean.parquet
"""
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import plib  # noqa: E402
import p00_prepare  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
raw = pd.read_parquet(p00_prepare.main())
print(f"raw rows: {len(raw)}")

# A tiny worked example of the text pipeline used everywhere in this project:
demo = "كيفيت غذا ۱۲۳ عاااالیییی بود!!"      # Arabic yeh/kaf, Persian digits, stretched letters, punctuation
print("before:", repr(demo))
print("after: ", repr(plib.prepare(demo)))

# ---- 1) wrong types: ids that are not numbers, timestamps that do not parse --------------------
bad_id = pd.to_numeric(raw.commentId, errors="coerce").isna()
print(f"\n[types] commentId that is not a number: {int(bad_id.sum())} rows (the id column contains a piece of comment text)")
print(f"[types] createdDate that failed to parse: {int(raw.createdDate.isna().sum())} rows | rating missing: {int(raw.rating.isna().sum())}")

# ---- 2) letters, ZWNJ, digits: how inconsistent is the writing? ------------------------------
t = raw.commentText.dropna()
share = lambda pat: float(t.str.contains(pat, regex=True).mean())
print("\n[writing] share of comments containing ...")
print(f"  Arabic yeh (ي)  {share('ي'):.3f} | Arabic kaf (ك) {share('ك'):.3f} | ZWNJ {share(chr(0x200c)):.3f}")
print(f"  Persian digits  {share('[۰-۹]'):.3f} | Arabic digits   {share('[٠-٩]'):.3f} | ASCII digits {share('[0-9]'):.3f}")
sample = t.sample(300_000, random_state=plib.SEED)
vocab_raw = len({w for s in sample for w in s.split()})
vocab_norm = len({w for s in sample for w in plib.normalize(s).split()})
print(f"[writing] distinct words in a 300000-comment sample: raw {vocab_raw} -> normalized {vocab_norm} "
      f"({1 - vocab_norm / vocab_raw:.1%} fewer)")

# ---- 3) missing, empty, extreme lengths -------------------------------------------------------
n_miss = int(raw.commentText.isna().sum())
n_blank = int((raw.commentText.fillna("x").str.strip() == "").sum())
ln = t.str.len()
print(f"\n[text] missing {n_miss} ({n_miss / len(raw):.1%}), blank {n_blank}")
print(f"[text] length: median {int(ln.median())}, p99 {int(ln.quantile(.99))}, p99.9 {int(ln.quantile(.999))}, max {int(ln.max())}")
print(f"[text] one or two characters only: {int((ln <= 2).sum())}")
print("[text] missing share by year:", {int(y): round(float(g.commentText.isna().mean()), 3)
                                         for y, g in raw.groupby(raw.createdDate.dt.year) if y >= 2020})

# ---- 4) duplicates and repeats ------------------------------------------------------------------
print(f"\n[dups] comment texts that already appeared earlier (exact): {int(t.duplicated().sum())} ({t.duplicated().mean():.1%})")
top = t.value_counts().head(3)
print("[dups] most frequent texts:", [(k, int(v)) for k, v in top.items()])
rep = raw.dropna(subset=["commentText"]).groupby(["customer", "commentText"]).size()
print(f"[dups] one customer sending the same text 3+ times: {int((rep >= 3).sum())} (customer, text) pairs, max {int(rep.max())} times")

# ---- 5) the scale of `rating` changed (this decides which years we can use) ----------------
print("\n[scale] rating values by year (share of rows):")
tab = pd.crosstab(raw.createdDate.dt.year, raw.rating, normalize="index").round(2)
print(tab.loc[2018:2024].to_string())

# ---- 6) the cleaning pipeline with a waterfall ----------------------------------------------------
steps = [("raw", len(raw))]
df = raw[~bad_id & raw.createdDate.notna()].copy()
steps.append(("drop broken rows (type errors)", len(df)))
df = df[df.commentText.notna()]
steps.append(("drop missing text", len(df)))
df = df[df.feeling.isin(["HAPPY", "SAD"])]
steps.append(("keep only HAPPY / SAD labels", len(df)))
df = df[df.createdDate >= "2020-01-01"]
steps.append(("keep 2020-01-01 onward (stable rating scale)", len(df)))
df["norm"] = [plib.prepare(s) for s in df.commentText]
df = df[df.norm.str.len() >= 2]
steps.append(("drop texts that are empty after normalization", len(df)))
print("\n[waterfall]")
prev = None
for name, n in steps:
    print(f"  {name:48s} {n:8d}" + ("" if prev is None else f"  ({n - prev:+d})"))
    prev = n

df = df.rename(columns={"createdDate": "ts", "commentText": "text", "code": "vendor"})
df["y"] = (df.feeling == "SAD").astype("int8")            # 1 = negative review (what support wants)
df["year"] = df.ts.dt.year.astype("int16")
df = df.sort_values("ts", kind="stable").reset_index(drop=True)
df["seen_before"] = df.duplicated("norm").astype("int8")      # same normalized text appeared earlier
print(f"\n[clean] rows {len(df)} | negative share {df.y.mean():.3f} | unique normalized texts {df.norm.nunique()} "
      f"| rows whose text already appeared before {int(df.seen_before.sum())} ({df.seen_before.mean():.1%})")
print("[clean] negative share by year:", {int(y): round(float(v), 3) for y, v in df.groupby("year").y.mean().items()})

cols = ["commentId", "ts", "year", "customer", "text", "norm", "y", "rating", "rate", "status", "vendor", "seen_before"]
dest = plib.OUT / "clean.parquet"
tmp = dest.with_suffix(".parquet.part")
df[cols].to_parquet(tmp, index=False)
os.replace(tmp, dest)
print("saved", dest.name)
```

<div dir="rtl">

در کد چند ابزار هست که در فصل 0a نیامده‌اند. هر کدام یک خط:

- `raw[mask]` فقط ردیف‌هایی را نگه می‌دارد که `mask` برایشان درست است. `~mask` معکوس آن است.
- `.dt.year` سالِ یک ستون تاریخ را می‌دهد.
- `.astype("int8")` نوع ستون را عوض می‌کند.
- `rename(columns={...})` اسم ستون‌ها را عوض می‌کند.
- `{w for s in ... for w in ...}` یک «مجموعه» (set) می‌سازد که هر کلمه را فقط یک بار نگه می‌دارد. پس `len` آن تعداد کلمه‌های متمایز است.
- `isna()` یعنی «خالی است؟».
- `pd.to_datetime(..., errors="coerce")` متن تاریخ را به نوع تاریخ تبدیل می‌کند و هر چه نشد را خالی می‌گذارد.
- `.sample(n, random_state=...)` یک نمونه‌ی تصادفی `n` تایی می‌گیرد. با `random_state` ثابت (همان seed) هر بار همان ردیف‌ها می‌آیند.
- `sort_values("ts", kind="stable")` ردیف‌ها را بر پایه‌ی زمان مرتب می‌کند و ردیف‌های هم‌زمان ترتیب قبلی‌شان را نگه می‌دارند. `df.pop("customerId")` ستون را بیرون می‌کشد و از جدول حذف می‌کند.
- `pd.to_numeric(..., errors="coerce")` یعنی «به عدد تبدیل کن و هرچه نشد را خالی بگذار».
- `value_counts()` می‌شمارد هر مقدار چند بار آمده.
- `duplicated()` برای هر ردیف می‌گوید «این مقدار قبلاً در یک ردیف بالاتر آمده؟».
- [`groupby`](../12-glossary.md#term-groupby)`(...).size()` ردیف‌ها را گروه‌گروه می‌شمارد.
- `pd.crosstab(a, b)` جدول شمارش «هر مقدار a با هر مقدار b» را می‌سازد. `normalize="index"` شمارش را به سهم هر سطر تبدیل می‌کند.
- `isin([...])` می‌پرسد «مقدار در این فهرست هست؟».
- `lambda s: ...` یک تابع کوچک بی‌نام است. `share = lambda pat: ...` یعنی `share` تابعی است که یک الگو می‌گیرد.

یک اصطلاح هم در خروجی هست: `p99` یعنی مقداری که 99٪ نظرها از آن کوتاه‌ترند. به آن [صدک](../12-glossary.md#term-percentile) نود و نهم هم می‌گویند.

> **یادآوری: میانه و صدک در این فصل**
>
> **چیست؟** میانه عددِ وسطِ فهرست مرتب‌شده است. صدک 99 (p99) مقداری است که 99٪ داده‌ها از آن کوچک‌ترند. اگر طول پنج نظر 3، 5، 8، 9 و 200 نویسه باشد، عدد وسط (سومی) 8 است، پس میانه 8 است. میانگین 45 است (چون جمع‌شان 225 است و 225 تقسیم بر 5 می‌شود 45). یک نظر خیلی بلند میانگین را کشیده است، ولی میانه تکان نخورده.
>
> **چرا اینجا؟** طول نظرها «دُم بلند» است: بیشترشان کوتاه‌اند و تعداد کمی خیلی بلندند. برای تصمیم‌گرفتن که متن را از کدام طول ببریم، باید بدانیم چند درصد نظرها بلندند. میانگین به‌خاطر نظرهای بسیار بلند گمراه‌کننده است و بیشینه (1,736، طولانی‌ترین نظر) فقط یک نظر استثنایی را نشان می‌دهد.
>
> **چطور؟** در کد `ln.median()` میانه‌ی طول را می‌دهد (38 نویسه) و `ln.quantile(.99)` و `ln.quantile(.999)` صدک‌ها را (276 و 481). پس نیمی از نظرها از 38 نویسه کوتاه‌ترند و فقط 1٪ از 276 نویسه بلندترند. حتی صدک 99.9 فقط 481 است. با این اعداد برش 400 نویسه‌ای را انتخاب کردیم که تقریباً چیزی از دست نمی‌دهد. دقت کن: میانه «طول نظر بزرگ» را نشان نمی‌دهد. دنباله‌ی دراز را باید با صدک‌ها دید.
>
> برای جزئیات بیشتر: [فصل 1، میانگین در برابر median](../01-stats-ml-fundamentals.md#mean-vs-median) و [percentile و quantile](../01-stats-ml-fundamentals.md#quantile)
>
> **خودآزمایی:** اگر 1,000,000 نظر داشتیم و p99 برابر 276 بود، حدوداً چند نظر از 276 نویسه بلندتر بودند؟
>
> <details>
> <summary dir="rtl">جواب</summary>
>
> <div dir="rtl">
>
> حدود 10,000 نظر، یعنی 1٪ از یک میلیون.
>
> </div>
>
> </details>

خروجی کامل:

</div>

```text
cached: reviews_raw.parquet (94 MB)
raw rows: 1290549
before: 'كيفيت غذا ۱۲۳ عاااالیییی بود!!'
after:  'کیفیت غذا 123 عاالیی بود'

[types] commentId that is not a number: 2 rows (the id column contains a piece of comment text)
[types] createdDate that failed to parse: 2 rows | rating missing: 2

[writing] share of comments containing ...
  Arabic yeh (ي)  0.077 | Arabic kaf (ك) 0.046 | ZWNJ 0.050
  Persian digits  0.031 | Arabic digits   0.004 | ASCII digits 0.006
[writing] distinct words in a 300000-comment sample: raw 94430 -> normalized 45763 (51.5% fewer)

[text] missing 39624 (3.1%), blank 9
[text] length: median 38, p99 276, p99.9 481, max 1736
[text] one or two characters only: 484
[text] missing share by year: {2020: 0.0, 2021: 0.007, 2022: 0.04, 2023: 0.041, 2024: 0.039, 2025: 0.035}

[dups] comment texts that already appeared earlier (exact): 322447 (25.8%)
[dups] most frequent texts: [('عالی', 47314), ('عالی بود', 17354), ('مثل همیشه عالی', 14993)]
[dups] one customer sending the same text 3+ times: 10999 (customer, text) pairs, max 289 times

[scale] rating values by year (share of rows):
rating       0.0   1.0   2.0   3.0   4.0   5.0   6.0   8.0   9.0   10.0
createdDate                                                            
2018.0       1.00   0.0  0.00   0.0  0.00   0.0  0.00  0.00   0.0  0.00
2019.0       0.49   0.0  0.09   0.0  0.04   0.0  0.06  0.09   0.0  0.22
2020.0       0.08   0.0  0.17   0.0  0.07   0.0  0.11  0.14   0.0  0.44
2021.0       0.03   0.0  0.14   0.0  0.06   0.0  0.10  0.14   0.0  0.53
2022.0       0.00   0.0  0.12   0.0  0.06   0.0  0.11  0.14   0.0  0.57
2023.0       0.00   0.0  0.14   0.0  0.06   0.0  0.12  0.12   0.0  0.55
2024.0       0.00   0.0  0.14   0.0  0.06   0.0  0.12  0.11   0.0  0.57

[waterfall]
  raw                                               1290549
  drop broken rows (type errors)                    1290547  (-2)
  drop missing text                                 1250925  (-39622)
  keep only HAPPY / SAD labels                      1248236  (-2689)
  keep 2020-01-01 onward (stable rating scale)      1162308  (-85928)
  drop texts that are empty after normalization     1162150  (-158)

[clean] rows 1162150 | negative share 0.184 | unique normalized texts 818638 | rows whose text already appeared before 343512 (29.6%)
[clean] negative share by year: {2020: 0.258, 2021: 0.21, 2022: 0.162, 2023: 0.182, 2024: 0.177, 2025: 0.143}
saved clean.parquet
```

<div dir="rtl">

<a id="sec-5"></a>

## خواندن خروجی: هفت یافته

**1. نوع داده خراب است (2 ردیف).** در دو ردیف، ستون `commentId` به‌جای عدد یک تکه متن فارسی دارد، و تاریخ هم در دو ردیف خوانده نمی‌شود. این‌ها ردیف‌های شکسته‌ی خود فایل‌اند. اصلاح: این دو ردیف را کنار می‌گذاریم، چون قابل اعتماد نیستند. تعدادشان ناچیز است، ولی اگر کدی فرض کند `commentId` همیشه عدد است، روی همین دو ردیف می‌ترکد.

**2. حدود 3٪ نظرها متن ندارند (39,624 ردیف).** نکته‌ی جالب این است که این مشکل ثابت نیست: تا سال 2020 تقریباً صفر بود (2021 هم کمتر از 1٪) و از 2022 به حدود 4٪ رسید. احتمالاً از زمانی که کاربر می‌تواند فقط امتیاز بدهد و نظر ننویسد. این فقط یک فرضیه است و در داده راهی برای تأییدش نداریم. چیزی که می‌دانیم: مدل متنی این ردیف‌ها را نمی‌تواند ببیند و باید حذفشان کنیم.

**3. نوشتن فارسی یکدست نیست.** حدود 7.7٪ نظرها «ي» عربی دارند، 4.6٪ «ك» عربی، 5٪ نیم‌فاصله (ZWNJ) و ارقام هم سه شکل دارند: فارسی، عربی و لاتین. اثرش را اندازه گرفتیم: در یک نمونه‌ی 300,000 نظری، تعداد کلمه‌های متمایز از 94,430 به 45,763 می‌رسد، یعنی بعد از نرمال‌سازی 51.5٪ کمتر. یعنی نیمی از «کلمه‌های متفاوت» فقط املای متفاوت یک کلمه بودند. هر املای جدید برای مدل یک [ویژگی](../12-glossary.md#term-feature) (feature) جداست که باید از صفر یاد بگیرد.

**4. بیشتر نظرها کوتاه‌اند، ولی تعداد کمی خیلی بلندند (توزیعِ دُم‌بلند).** اگر نمودار طول نظرها را بکشی، بیشتر نظرها سمت چپ جمع شده‌اند و یک دنباله‌ی دراز و باریک به سمت راست کشیده شده است: [میانه](../12-glossary.md#term-median)‌ی طول 38 نویسه است (نیمی از نظرها کوتاه‌تر از 38 نویسه‌اند) ولی طولانی‌ترین نظر 1,736 نویسه دارد؛ p99 برابر 276 یعنی فقط 1٪ نظرها از 276 نویسه بلندترند. 484 نظر فقط یک یا دو نویسه‌اند. برای جلوگیری از کندشدن، متن نرمال‌شده را به 400 نویسه می‌بریم (این برش دقیقاً در [سرویس TypeScript](../12-glossary.md#term-typescript) هم تکرار می‌شود). 99.9٪ نظرها کوتاه‌تر از 481 نویسه‌اند و پس از نرمال‌سازی فقط حدود 0.2٪ ردیف‌ها از 400 نویسه بلندترند، پس تقریباً چیزی از دست نمی‌دهیم.

**5. تکراری‌ها بسیارند: 25.8٪ ردیف‌ها.** «عالی» به‌تنهایی 47,314 بار آمده است. بعد از نرمال‌سازی و حذف ردیف‌های خالی، 29.6٪ ردیف‌ها متنی دارند که قبلاً هم دیده شده است. این تکراری‌ها قضاوت ما را در فصل بعد خراب می‌کنند ([نشت داده](../12-glossary.md#term-leakage) از طریق متن تکراری). نشت یعنی مدل پاسخ را پیش‌تر دیده است: اگر «عالی» هم در train باشد و هم در test، مدل فقط حفظ‌شده‌اش را پس می‌دهد و نمره‌ی test بیش از حد خوب می‌شود. جزئیات: [مبانی، leakage](../01-stats-ml-fundamentals.md#leakage). فعلاً فقط ستون `seen_before` را می‌سازیم تا بعداً بشود با آن کار کرد.

**6. یک مشتری گاهی یک جمله را بارها می‌فرستد.** 10,999 جفت (مشتری، متن) وجود دارد که سه بار یا بیشتر تکرار شده است، و بیشترینش 289 بار. این لزوماً هرزنامه نیست؛ بسیاری از مشتری‌های ثابت هر بار همان «متشکرم» را می‌نویسند. ما این ردیف‌ها را حذف نمی‌کنیم، ولی بعداً که داده را تقسیم می‌کنیم، به آن‌ها حواس داریم.

**7. مقیاس امتیاز در سال 2019 عوض شده است.** از این پس ستون `rating` را «امتیاز» یا «ستاره» می‌نامیم. مقدارهای بعد از 2019 (جز صفر، یعنی «امتیاز ثبت نشده») فقط 2، 4، 6، 8 و 10 هستند. احتمالاً این یک مقیاس پنج‌ستاره‌ی دوبرابرشده است؛ این فقط فرضیه‌ی ماست و مستندی برایش نداریم.

جدول «scale» را این‌طور بخوان:

- تا 2018 همه‌ی امتیازها صفرند (یعنی ثبت نشده).
- در 2019 نیمی صفر و نیمی از مقیاس جدید است.
- از 2020 به بعد تقریباً همه‌چیز در مقیاس جدید است. می‌گوییم «تقریباً» چون در 2020 هنوز 8٪ و در 2021 حدود 3٪ ردیف‌ها امتیاز صفر دارند.

اگر نظرهای 2018 را هم نگه می‌داشتیم، [برچسب](../12-glossary.md#term-label)‌هایی با معنای دیگر وارد آموزش می‌شدند. پس فقط از 1 ژانویه‌ی 2020 به بعد را نگه می‌داریم. ردیف‌های امتیاز صفر بعد از 2020 را (11,299 ردیف در فایل تمیز) حذف نمی‌کنیم؛ چون برچسب ما از ستون `feeling` ساخته می‌شود نه از `rating`، این ردیف‌ها هنوز برچسب معتبر `HAPPY`/`SAD` دارند (در چالش 2 می‌بینیم رابطه‌ی امتیاز و برچسب دقیقاً چیست).

</div>

![تغییر مقیاس امتیازهای اسنپ‌فود در سال‌های ۲۰۱۸ تا ۲۰۲۴](../figures/p01_rating_scale_by_year.png)

<div dir="rtl">

<a id="sec-6"></a>

## نتیجه: آبشار ردیف‌ها

از 1,290,549 ردیف خام به 1,162,150 ردیف تمیز رسیدیم. بزرگ‌ترین کاهش‌ها از حذف نظرهای بدون متن (39,622 ردیف) و حذف سال‌های قبل از 2020 (85,928 ردیف) آمد. (چرا 39,622 و نه 39,624 که بالاتر دیدیم؟ دو ردیف از آن‌ها در مرحله‌ی قبلی، «ردیف‌های شکسته»، پیش‌تر حذف شده بودند.) سهم نظرهای منفی 0.184 است، یعنی حدود هر پنجمین نظر؛ این عدد در فصل‌های بعد مهم می‌شود («عدم توازن کلاس‌ها»).

</div>

![آبشار پاک‌سازی: از 1,290,549 ردیف خام به 1,162,150 ردیف تمیز؛ دو مرحله بیشتر ردیف‌ها را حذف می‌کنند](../figures/p01_row_waterfall.png)

<div dir="rtl">

> **یادآوری: accuracy و عدم توازن کلاس در این فصل**
>
> **چیست؟** accuracy سهم پیش‌بینی‌های درست از کل است. اگر از 100 نظر فقط 18 تا منفی باشد و مدلی همه را «مثبت» (یعنی `y = 0`) بگوید، 82 تا از 100 را درست گفته است، یعنی accuracy برابر 82٪، ولی حتی یک شکایت را پیدا نکرده است.
>
> **چرا اینجا؟** در داده‌ی ما سهم نظرهای منفی 0.184 است. پس هر مدل تنبلی که همه را «مثبت» بگوید accuracy تقریباً 81.6٪ می‌گیرد. اگر فقط به accuracy نگاه کنیم، مدل بی‌فایده خوب به نظر می‌رسد و ما کارِ اصلی (پیدا کردن شکایت) را نمی‌سنجیم.
>
> **چطور؟** با `df.y.mean()` سهم کلاس 1 را حساب کردیم: 0.184. از همین‌جا می‌دانیم عدد accuracy در چالش‌های بعد باید با 0.816 مقایسه شود و برای شکایت‌ها precision و recall را جدا می‌خوانیم.
>
> برای جزئیات بیشتر: [فصل 1، accuracy](../01-stats-ml-fundamentals.md#accuracy)
>
> **خودآزمایی:** مدلی همه‌ی نظرهای سال 2020 را «مثبت» می‌گوید. سهم منفی 2020 برابر 0.258 بود (آخرین خط خروجی بالا، `negative share by year`). accuracy آن مدل چقدر است؟
>
> <details>
> <summary dir="rtl">جواب</summary>
>
> <div dir="rtl">
>
> 1 منهای 0.258 یعنی 0.742. در سال 2020 مدل تنبل 74.2٪ accuracy دارد و باز هم هیچ شکایتی را نمی‌گیرد.
>
> </div>
>
> </details>

برچسب هر ردیف (ستون `y`) را از ستون `feeling` ساختیم: **1 یعنی `SAD` (نظر منفی، همان کلاسی که پیدا می‌کنیم) و 0 یعنی `HAPPY`.** یادآوری: این برعکسِ قرارداد فصل‌های قبلی است که `1` را «مثبت» می‌گرفتند.

دو گروه ردیف را کنار گذاشتیم، چون نه مثبت‌اند نه منفی:

- ردیف‌های `NOTHING` (1,893 ردیف، همه بدون امتیاز و مربوط به 2016 تا 2018)
- ردیف‌هایی که `feeling` ندارند (798 ردیف)

این دو گروه با هم 2,691 ردیف‌اند. 2 ردیف از آن‌ها پیشتر در مرحله‌های قبلی آبشار حذف شده بود؛ پس کاهش این مرحله 2,689 ردیف است.

آخرین مرحله‌ی آبشار (158 ردیف) نظرهایی را کنار می‌گذارد که بعد از نرمال‌سازی کمتر از 2 نویسه می‌مانند. مثلاً نظری که فقط «ا»، یک رقم، چند نقطه یا یک ایموجی بوده است. برای مدل متنی چیزی در آن‌ها نیست.

<a id="sec-7"></a>

## اشتباهات رایج

- **حذف ردیف‌ها بدون ثبت تعداد.** اگر آبشار ردیف‌ها را ننویسی، بعد از دو هفته خودت هم یادت نمی‌آید چرا عدد با فایل خام نمی‌خواند.
- **فرض‌کردن نوع ستون.** `commentId` در نگاه اول عدد است، ولی دو ردیف آن متن‌اند. همیشه نوع را صریح بگذار یا بشمار که چند ردیف تبدیل‌شدنی نیستند.
- **نرمال‌سازی فقط برای مدل، نه برای سرویس.** نرمال‌سازی بخشی از مدل است. اگر سرویس نظر را بدون همین مراحل بگیرد، مدل ورودی‌ای می‌بیند که هرگز در آموزش ندیده است.
- **چاپ شناسه‌ی مشتری برای دیباگ.** نام مستعار کافی است؛ شناسه‌ی اصلی را حتی در لاگ هم ننویس.

<a id="sec-8"></a>

## تمرین‌ها

**تمرین 1.** سهم نظرهای منفی را در دو گروه حساب کن: ردیف‌هایی که متنشان قبلاً دیده شده (`seen_before = 1`) و ردیف‌هایی که نه. به نظرت چرا این دو سهم با هم فرق دارند؟

<details>
<summary dir="rtl">حل</summary>

<div dir="ltr">

```python
import pandas as pd
clean = pd.read_parquet("outputs/project/clean.parquet")
for flag, g in clean.groupby("seen_before"):
    print(f"seen_before={flag}: rows {len(g):7d}, negative share {g.y.mean():.3f}")
```

```text
seen_before=0: rows  818638, negative share 0.240
seen_before=1: rows  343512, negative share 0.053
```

</div>

(همین کد، همراه با جواب بقیه‌ی تمرین‌ها، در `code/project/p09_exercises.py` هم هست.)

نظرهای تکراری بیشتر عبارت‌های کوتاه و مثبت‌اند («عالی»، «خوب بود»)؛ شکایت‌ها معمولاً جزئیات خاص خودشان را دارند و کمتر عیناً تکرار می‌شوند. بنابراین ردیف‌های تکراری سهم منفی کمتری دارند.

</details>

**تمرین 2.** در `plib.py` تابع `prepare` را پیدا کن (همان که `[:400]` دارد) و طول برش را از 400 به 100 نویسه کاهش بده؛ بعد `p01_clean.py` را دوباره اجرا کن (فایل `clean.parquet` را دوباره می‌نویسد؛ آخر کار برش را به 400 برگردان و دوباره اجرا کن). فکر می‌کنی چه تغییری در آبشار ردیف‌ها و ستون‌های خروجی می‌بینی؟ (راهنما: به این فکر کن که برش متن روی تعداد ردیف‌ها اثر می‌گذارد یا روی محتوای متن و تعداد تکراری‌ها.)

<details>
<summary dir="rtl">حل</summary>

با برش 100 نویسه، آبشار ردیف‌ها همان می‌ماند، چون برش فقط ستون `norm` را کوتاه می‌کند و ردیفی را حذف نمی‌کند (ردیف خالی‌شده‌ی آخر آبشار هم عوض نمی‌شود، چون هیچ متنی با برش کوتاه‌تر از 2 نویسه نمی‌شود). ولی محتوای ستون `norm` عوض می‌شود: حدود 13.7٪ ردیف‌ها بلندتر از 100 نویسه‌اند و بقیه‌ی متنشان بریده می‌شود. چون `seen_before` هم از روی `norm` ساخته می‌شود، شمار «تکراری‌ها» هم بالاتر می‌رود (دو نظر بلند که فقط در ادامه‌شان فرق دارند یکی حساب می‌شوند). اثرش روی کیفیت مدل را باید در فصل‌های بعد با اندازه‌گیری دید، نه با حدس.

</details>

</div>

<a id="sec-9"></a>

<div dir="rtl">

## منابع

</div>

<div dir="rtl">

- pandas — [`read_csv`](https://pandas.pydata.org/docs/reference/api/pandas.read_csv.html) و [`to_parquet`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.to_parquet.html)
- Python — [`hashlib`](https://docs.python.org/3/library/hashlib.html) و [`os.replace`](https://docs.python.org/3/library/os.html#os.replace)
- داده: [SnappFood comments and vendors](https://huggingface.co/datasets/fibonacciai/SnappFood-comments-vendors) (مجوز Apache-2.0 طبق کارت مجموعه‌داده)

</div>

<!-- nav-footer -->
---

<div dir="rtl">

قبلی: [پروژه‌ی واقعی: سرویس triage برای نظرهای مشتریان](README.md) · [فهرست دوره](../README.md) · بعدی: [چالش 2 — برچسب از کجا آمده؟ نشت داده، تکراری‌ها و برچسب نویزی](02-labels-and-leakage.md)

<sub>[یادستان](https://yaadestan.com) — <bdi>https://yaadestan.com</bdi></sub>

</div>
<!-- /nav-footer -->

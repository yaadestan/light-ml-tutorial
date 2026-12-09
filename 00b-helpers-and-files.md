<div dir="rtl">

# فصل 0b: راهنمای کامل توابع کمکی و فایل‌های مشترک پروژه

> **هدف این فصل:** قبل از اینکه وسط فصل‌ها به دستورهایی مثل `import common`، `from ch02_common import normalize_fa` یا `import plib` برسی و بپرسی «این فایل از کجا آمد و چطور ساخته شده؟»، اینجا تمام فایل‌های کمکی دوره، نقش هر تابع و روش ساختشان از صفر را کامل می‌بینی.
>
> **چطور این فصل را بخوانی؟** فقط بخش‌های 1 تا 3 را الان بخوان تا بدانی `common.py` و دانلود داده‌ها چطور کار می‌کنند. بخش‌های 4 تا 6 یک **فهرست مرجع** برای کل دوره هستند؛ لازم نیست اصطلاحاتی مثل `PSI`، `MAD` یا «کوانتیزه‌کردن» را الان بفهمی؛ هر وقت در فصل‌های بعدی به یکی از این فایل‌های کمکی رسیدی، به این جدول برگرد.

[فهرست دوره](README.md) · فصل قبل: [پایتون برای داده، مخصوص برنامه‌نویس TypeScript](00a-python-for-data.md) · فصل بعد: [آمار و مبانی ML از صفر](01-stats-ml-fundamentals.md)

---

<a id="why-helpers"></a>

## 1. چرا توابع کمکی را جدا کرده‌ایم؟

اگر کد بارگذاری داده، نرمال‌سازی فارسی یا محاسبه‌ی `PSI` (شاخصی که می‌گوید توزیع داده‌ی تازه چقدر با داده‌ی قبلی فرق کرده؛ در فصل 9 می‌آید) را در همه‌ی اسکریپت‌های دوره (بیش از 80 فایل) کپی می‌کردیم، دو اتفاق بد می‌افتاد:

1. **اسکریپت‌های آموزشی شلوغ می‌شدند** و منطق اصلی هر فصل زیر 50 خط کد تکراریِ خواندن فایل گم می‌شد.
2. **تغییر یک جزئیات کوچک** (مثلاً اصلاح یک باگ در نرمال‌سازی نیم‌فاصله) باعث می‌شد نصف اسکریپت‌ها نسخه‌ی قدیم و نصف دیگر نسخه‌ی جدید را اجرا کنند و اعداد با هم نخوانند.

این همان قاعده‌ی «یک پوشه‌ی `utils/` یا یک پکیج مشترک» در پروژه‌ی TypeScript است: منطق تکراری یک بار نوشته می‌شود و همه از آن `import` می‌کنند. به همین دلیل در این دوره، دقیقاً مثل یک پروژه‌ی واقعیِ TypeScript یا Python، کدها در **سه لایه** چیده شده‌اند:

| لایه | فایل‌ها | وظیفه |
|---|---|---|
| **لایه‌ی 1: هسته‌ی مشترک کل دوره** | `code/common.py`، `code/datasets_registry.py`، `code/get_data.py`، `code/snapp_common.py` | مقدار ثابت `SEED = 42`، مسیر پوشه‌های `data/` و `outputs/`، دانلود خودکار و بررسی `SHA-256` داده‌ها |
| **لایه‌ی 2: کمکی‌های هر فصل** | `code/ch01_common.py` تا `code/ch10_text.py` | بارگذاری داده‌ی همان فصل، نرمال‌سازی فارسی، ساخت ویژگی‌های هش‌شده، معیارهای ارزیابی |
| **لایه‌ی 3: کمکی‌های پروژه‌ی واقعی** | `code/project/plib.py`، `code/project/served.py` | پایپ‌لاین مشترک متن و ویژگی که سرویس `TypeScript` هم دقیقاً همان را تکرار می‌کند، و بارگذاری `model.json` |

---

<a id="common-py"></a>

## 2. ساخت `code/common.py` از صفر (قلب همه‌ی اسکریپت‌ها)

تقریباً تمام اسکریپت‌های دوره با `import common` شروع می‌شوند. این فایل فقط 74 خط است و پنج کار ساده ولی حیاتی انجام می‌دهد:

1. **`SEED = 42`:** عدد شروعِ ثابت برای تولیدکننده‌ی اعداد تصادفی در کل دوره؛ مثل این است که هر بار ورق‌ها را دقیقاً به یک شکل بُر بزنی تا تقسیم داده و نتیجه‌ی اجرای تو با اعداد داخل متن مو نزند.
2. **`ROOT`، `DATA_DIR` و `OUT_DIR`:** مسیرها را نسبت به خود فایل `common.py` با `Path(__file__).resolve().parent.parent` حساب می‌کند؛ پس فرقی ندارد دستور را از ریشه‌ی پروژه بزنی یا از پوشه‌ی `code/`. (`__file__` مسیر خود `common.py` است. یک `parent` پوشه‌ی `code/` را می‌دهد و `parent` دوم ریشه‌ی پروژه را.)
3. **`out_dir()`:** پوشه‌ی `outputs/` را اگر وجود نداشته باشد می‌سازد و برمی‌گرداند. (تابع کوچک `_ensure` در کد پایین همین «اگر نبود بساز» را انجام می‌دهد و چند تابع دیگر هم از آن استفاده می‌کنند.)
4. **`dataset_dir(name)` و `dataset_file(name, filename)`:** مسیر پوشه یا یک فایل خاص از یک مجموعه‌داده را برمی‌گرداند. اگر داده روی دیسک نباشد، خودش `get_data.py` را صدا می‌زند تا دانلود و با `SHA-256` راستی‌آزمایی شود.
5. **`download(url, name)` و `download_zip(url, folder)`:** دانلود تک‌باره با کش در `data/` برای فایل‌های ساده.

کد کامل `code/common.py`:

</div>

```python
"""Shared helpers: dataset download/cache under ../data and a fixed seed."""
from __future__ import annotations

import io
import sys
import zipfile
from pathlib import Path

import requests

SEED = 42
ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
OUT_DIR = ROOT / "outputs"  # figures / exported artifacts (git-ignored too)


def _ensure(p: Path) -> Path:
    p.mkdir(parents=True, exist_ok=True)
    return p


def download(url: str, name: str, timeout: int = 120) -> Path:
    """Download `url` once into data/<name>; later calls reuse the cached file."""
    dest = _ensure(DATA_DIR) / name
    if dest.exists() and dest.stat().st_size > 0:
        return dest
    resp = requests.get(url, timeout=timeout)
    resp.raise_for_status()
    dest.write_bytes(resp.content)
    return dest


def download_zip(url: str, folder: str, timeout: int = 300) -> Path:
    """Download a zip and extract it into data/<folder>/ (cached)."""
    dest = _ensure(DATA_DIR) / folder
    if dest.exists() and any(dest.iterdir()):
        return dest
    resp = requests.get(url, timeout=timeout)
    resp.raise_for_status()
    dest.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(io.BytesIO(resp.content)) as zf:
        zf.extractall(dest)
    return dest


def out_dir() -> Path:
    return _ensure(OUT_DIR)


# ---------------------------------------------------------------------------
# Registry-based datasets (see code/datasets_registry.py and code/get_data.py)
# ---------------------------------------------------------------------------
def dataset_dir(name: str) -> Path:
    """Folder with the verified files of dataset `name` (SHA-256 checked).

    Order: data/<name>/ (complete + hash ok) -> datasets/<name>/ (tracked offline copy, if the
    licence allows one) -> download into data/<name>/. Set LIGHTML_OFFLINE=1 to forbid the
    network. Progress messages go to stderr so a script's stdout stays clean.
    """
    import get_data  # sibling module in code/

    get_data.LOG = sys.stderr
    try:
        return get_data.ensure_dataset(name, prefer_bundled=True, quiet=True)
    finally:
        get_data.LOG = None


def dataset_file(name: str, filename: str) -> Path:
    """Path of one file inside dataset `name` (downloads the dataset first if needed)."""
    p = dataset_dir(name) / filename
    if not p.is_file():
        raise FileNotFoundError(f"{filename!r} is not part of dataset {name!r}: see code/datasets_registry.py")
    return p
```

<div dir="rtl">

**چرا `get_data.LOG = sys.stderr`؟** هر برنامه دو مسیر خروجی دارد: `stdout` برای نتیجه‌ی اصلی و `stderr` برای پیام‌های جانبی مثل وضعیت و خطا. در ترمینال هر دو را می‌بینی، ولی می‌شود جدا از هم ذخیره‌شان کرد. حالا دلیل: وقتی اسکریپت دارد جدول نتایجش را در `stdout` چاپ می‌کند، پیام‌های دانلود نباید وسط جدول قاطی شوند. فرستادن پیام‌های وضعیت به `stderr` یک عادت مهندسی خوب است.

</div>

<details>
<summary dir="rtl">جواب</summary>

<div dir="rtl">

**خودآزمایی:** اسکریپتی را با `uv run python code/x.py > result.txt` اجرا می‌کنی و داده باید دانلود شود. پیام‌های دانلود در `result.txt` می‌روند یا در ترمینال دیده می‌شوند؟

**جواب:** در ترمینال. علامت `>` فقط `stdout` را به فایل می‌برد و پیام‌های دانلود به `stderr` می‌روند. پس `result.txt` فقط جدول نتایج را دارد.

</div>

</details>

<div dir="rtl">

---

<a id="data-engine"></a>

## 3. موتور دانلود و راستی‌آزمایی داده (`datasets_registry.py` و `get_data.py`)

وقتی در هر فصلی می‌نویسی `common.dataset_file("sms-spam", "SMSSpamCollection")`، پشت صحنه این دو فایل کار می‌کنند:

1. **`code/datasets_registry.py` (فقط داده، بدون منطق):** یک دیکشنری به نام `REGISTRY` دارد که برای هر مجموعه‌داده مشخص می‌کند:
   - آدرس اصلی دانلود (`url`) و آدرس جایگزین (`mirror_url`)
   - نام فایل‌ها، اندازه‌ی دقیق به بایت (`size_bytes`) و اثر انگشت **`sha256`**
   - مجوز و توضیح منبع داده
2. **`code/get_data.py` (موتور دانلود امن):**
   - اول چک می‌کند آیا فایل‌ها در `data/<name>/` هست و هش `SHA-256` درست است یا نه.
   - اگر نبود، پوشه‌ی `datasets/<name>/` (کپی‌های آفلاین کوچک داخل مخزن) را چک می‌کند.
   - اگر مجاز به استفاده از شبکه باشد (`LIGHTML_OFFLINE=1` نباشد)، فایل را در `<file>.part` دانلود می‌کند (با قابلیت ادامه‌ی دانلود در صورت قطع اینترنت و چند بار تلاش مجدد)، `SHA-256` آن را بررسی می‌کند و **فقط در صورت تطابق کامل** به نام اصلی تغییر نام می‌دهد ([نوشتن اتمی](12-glossary.md#term-atomic-write)). اگر هش نخواند، فایل را به `<file>.bad` تغییر نام می‌دهد و با خطای صریح می‌ایستد.

چرا اول `.part`؟ فرض کن دانلود وسط کار قطع شود. اگر فایل همان لحظه با نام نهایی نوشته می‌شد، اجرای بعدی می‌دید فایل هست و نصفه‌اش را سالم فرض می‌کرد. با `.part` نام نهایی فقط برای فایل کامل و تأییدشده وجود دارد.

</div>

![جریان get_data.py: registry، دانلود در part، بررسی sha256، خطا و bad یا نوشتن در cache](figures/ch00b_data_engine.svg)

<details>
<summary dir="rtl">جواب</summary>

<div dir="rtl">

**خودآزمایی:** چرا `get_data.py` فقط به وجود فایل در `data/<name>/` اکتفا نمی‌کند و هش `SHA-256` را هم می‌سنجد؟

**جواب:** وجود فایل ثابت نمی‌کند سالم است. فایل ممکن است ناقص، خراب یا از نسخه‌ی دیگری باشد. هش اثر انگشت محتواست و فقط وقتی برابر مقدار ثبت‌شده باشد، عددهای متن با اجرای تو یکی می‌شوند.

</div>

</details>

<div dir="rtl">

اگر بخواهی یک مجموعه‌داده‌ی جدید برای خودت اضافه کنی، کافی است یک کلید جدید با `url`، `filename`، `size_bytes` و `sha256` به `REGISTRY` در `code/datasets_registry.py` اضافه کنی و بعد با `uv run python code/get_data.py my-dataset` آن را دانلود و بررسی کنی.

---

<a id="chapter-helpers"></a>

## 4. فهرست کامل فایل‌های کمکی فصل‌ها

در جدول زیر، هر فایل کمکی که وسط فصل‌ها `import` می‌شود همراه با توابع اصلی‌اش آمده است. برای دیدن کد کامل هر فایل می‌توانی مستقیم فایلش را در پوشه‌ی `code/` باز کنی:

| فایل | فصل‌های مصرف‌کننده | توابع و کلاس‌های صادرشده | چه کاری انجام می‌دهد؟ |
|---|---|---|---|
| `code/snapp_common.py` | فصل‌های 6 و 8 | `load_reviews` | خواندن سریع و یکدست فایل نظرات اسنپ‌فود و پارس‌کردن تاریخ |
| `code/ch01_common.py` | فصل 1 | `load_dksf_train`, `load_sms`, `load_bike_day`, `load_telco` | بارگذاری چهار مجموعه‌داده‌ی فصل 1 به‌شکل `DataFrame` تمیز |
| `code/ch02_common.py` | فصل 2 | `load_sms`, `load_dksf`, `load_news`, `normalize_fa`, `to_arabic_keyboard`, `hashed_features`, `precision_recall_at` | نرمال‌سازی فارسی، شبیه‌سازی کیبورد عربی، ساخت `FeatureUnion` از n-gramهای حرفی و کلمه‌ای، و محاسبه‌ی precision/recall در یک آستانه |
| `code/ch03_common.py` | فصل 3 | `pair_metrics`, `load_arman_names`, `make_variant`, `Split`, `build_benchmark`, `load_abt_buy`, `normalize_name`, `model_codes`, `cluster_pair_metrics` | ساخت بنچمارک نام‌های فارسی کثیف (تزریق غلط املایی، جابه‌جایی کلمه و حروف عربی)، بارگذاری `Abt-Buy` و ارزیابی جفتی خوشه‌ها |
| `code/ch04_pm25.py` | فصل‌های 4 و 5 | `load_pm25_hourly`, `load_pm25_stations` | بارگذاری سری ساعتی PM2.5 تهران همراه با ستون‌های تاریخ شمسی (`jy`, `jm`, `jd`) و داده‌ی تفکیک‌شده‌ی ایستگاه‌ها |
| `code/ch06_cadence.py` | فصل 6 | `Cadence`, `label_period`, `cadence_stats`, `detect_cadence` | محاسبه‌ی دوره (میانه)، تلورانس (با MAD و کف/سقف)، `share_on_time`، `confidence` و دروازه‌ی پذیرش/رد |
| `code/ch06_walkforward.py` | فصل 6 | `predict_gap`, `walk_forward` | ارزیابی زمانی (walk-forward) پیش‌بینی فاصله‌ی بعدی روی هر جدول رویداد |
| `code/ch07_nice.py` | فصل 7 | `nice_ceiling`, `checked_quantile` | گرد کردن سقف به اعداد رُندِ انسان‌فهم (همیشه به سمت بالا) و محاسبه‌ی امن صدک با رد کردن `NaN` و اسلایس خالی |
| `code/ch07_pm25.py` | فصل 7 | `load_daily` | تجمیع ساعتی به روزانه‌ی PM2.5 تهران فقط برای روزهای معتبر (حداقل 18 ساعت اندازه‌گیری‌شده) |
| `code/ch07_weekly.py` | فصل 7 | `build_weekly`, `rolling_p` | ساخت سری هفتگی مصرف برق خانگی (با شرط پوشش 95٪) و صدک متحرک زمانی |
| `code/ch08_data.py` | فصل 8 | `load_telco`, `split_three`, `make_preprocessor` | بارگذاری Telco، تقسیم سه‌بخشی `train/cal/test` و ساخت پیش‌پردازنده‌ی ستون‌های عددی و دسته‌ای |
| `code/ch08_snapp_data.py` | فصل 8 | `normalize`, `load_labeled`, `time_split` | بارگذاری نظرات برچسب‌خورده‌ی اسنپ‌فود و تقسیم زمانی برای آزمایش calibration |
| `code/ch09_lib.py` | فصل 9 | `load_sms`, `sha256_file`, `write_shards`, `write_manifest`, `verify_manifest`, `load_split`, `psi` | ساخت shardهای فقط‌خواندنی (`0o444`)، نوشتن و بررسی `manifest.json` با `SHA-256` و محاسبه‌ی `PSI` |
| `code/ch10_text.py` | فصل 10 | `normalize`, `analyzer`, `make_hasher`, `ece`, `psi`, `load_splits` | همه‌ی ابزارهای مشترک پروژه‌ی جمع‌بندی فصل 10 (متن فارسی، هش، ECE و PSI) |

---

<a id="project-helpers"></a>

## 5. فایل‌های کمکی پروژه‌ی پایانی (`plib.py` و `served.py`)

در پوشه‌ی `code/project/` دو فایل مشترک داریم که ستون فقرات کل پروژه هستند:

1. **`code/project/plib.py`** (توضیح کامل در [چالش 2 پروژه](project/02-labels-and-leakage.md#plib)):
   - `normalize(text)`، `collapse_repeats(text)` و `prepare(text)`: دقیقاً همان مراحلی که در سرویس `TypeScript` (`router.ts`) پیاده‌سازی می‌شوند تا هیچ ناهماهنگی‌ای بین آموزش و سرویس نباشد.
   - `analyzer(text)` و `featurize(texts)`: تولید n-gramهای حرفی `c:` و کلمه‌ای `w:` و نگاشت موازی آن‌ها به `2^18` ستون با `HashingVectorizer`.
   - `prf(y, pred)` و `psi(ref, cur)`: محاسبه‌ی Precision/Recall/F1 و شاخص رانش `PSI`.
2. **`code/project/served.py`** (23 خط):
   - کلاس `ServedModel` فقط فایل نهایی **`outputs/project/model.json`** (وزن‌های هرس‌شده و کوانتیزه‌شده به `int8` + آستانه‌ی تصمیم) را می‌خواند و `predict_proba(X)` می‌دهد.
   - چرا مهم است؟ چون در چالش 7 (`p07_promotion.py` و `p08_monitoring.py`) باید قهرمان فعلی را **دقیقاً همان‌طور که در سرویس زنده اجرا می‌شود** بسنجیم، نه نسخه‌ی سنگینِ هرس‌نشده‌ی `scikit-learn` را.

---

<a id="build-your-own"></a>

## 6. الگوی پیشنهادی برای پروژه‌ی شخصی خودت

وقتی می‌خواهی برای پروژه‌ی واقعی خودت یک ساختار سبک و تمیز بسازی، همین الگوی 3فایلی کافی است:

</div>

```text
my-ml-service/
  ml/
    lib.py          # normalize(), featurize(), metrics, SEED=42 (یک منبع واحد حقیقت)
    train.py        # بارگذاری داده -> تقسیم زمانی -> آموزش -> هرس -> export model.json + golden.json
    evaluate.py     # خواندن model.json -> ارزیابی روی test منجمد و گزارش خطاها
  service/
    scorer.ts       # خواندن model.json و تکرار دقیق normalize() و featurize()
    scorer.test.ts  # تست برابری با golden.json (اختلاف < 1e-9)
```

<div dir="rtl">

**قاعده‌ی طلایی طراحی فایل‌های کمکی:** هر تابعی که هم موقع **آموزش** و هم موقع **سرویس‌دهی** اجرا می‌شود (مثل `normalize` و `analyzer`) باید خالص (pure)، بدون وابستگی به کتابخانه‌های سنگین، و همراه با `golden.json` (فایلی از ورودی‌های نمونه و خروجی‌های درستشان که با پایتون ساخته می‌شود) تست‌شده باشد تا انتقالش به هر زبان دیگری (TypeScript، Go، Rust) بدون دردسر و بی‌خطا انجام شود.

</div>

<!-- nav-footer -->
---

<div dir="rtl">

قبلی: [فصل 0a: پایتون برای داده، مخصوص برنامه‌نویس TypeScript](00a-python-for-data.md) · [فهرست دوره](README.md) · بعدی: [فصل 1: آمار و مبانی ML از صفر](01-stats-ml-fundamentals.md)

<sub>[یادستان](https://yaadestan.com) — <bdi>https://yaadestan.com</bdi></sub>

</div>
<!-- /nav-footer -->

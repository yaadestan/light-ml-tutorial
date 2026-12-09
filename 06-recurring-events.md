<div dir="rtl">

# فصل 6: تشخیص رفتار تکرارشونده با تلورانس

> **هدف این فصل:** از فهرست تاریخ‌های یک رویداد (خرید، نظر، تیکت، پرداخت) تشخیص بدهیم «این رویداد منظم تکرار می‌شود یا نه»، دوره‌اش چند روز است و نوبت بعدی کِی می‌رسد. مهم‌تر از آن، یاد می‌گیریم اعتماد به این تشخیص را **اندازه بگیریم**، نه اینکه فقط آن را باور کنیم.

این فصل مدل آموزش‌دیده ندارد؛ فقط آمار ساده است: [median](12-glossary.md#term-median)، [MAD](12-glossary.md#term-mad) و یک [تلورانس](12-glossary.md#term-tolerance) (tolerance، یعنی چند روز انحراف را هنوز «سر وقت» بدانیم). نتیجه یک «مدل سبک» کاملاً قابل‌توضیح است، بدون مرحله‌ی آموزش ([train](12-glossary.md#term-train-val-test)) و بدون فایل وزن‌ها.

**پیش‌نیاز:** اگر `median` و `MAD` را فراموش کرده‌ای، یک نگاه به [آمار robust در فصل 1](01-stats-ml-fundamentals.md#robust-statistics) بینداز. برای سنجش روی «آینده» هم [split زمانی](01-stats-ml-fundamentals.md#temporal-split) را ببین.

</div>

<!-- data-box: snappfood-comments,online-retail-ii -->

<div dir="rtl">

**داده‌ها.** دانلود و بررسی [checksum](12-glossary.md#term-checksum) ([SHA-256](12-glossary.md#term-sha-256)) با یک دستور انجام می‌شود (اسکریپت‌ها خودشان هم در صورت نبودن داده آن را می‌گیرند). جزئیات هر مجموعه‌داده:

</div>

| `snappfood-comments` | SnappFood comments and vendors (fa) |
|---|---|
| Source page | <https://huggingface.co/datasets/fibonacciai/SnappFood-comments-vendors> |
| Direct file URL | <https://huggingface.co/datasets/fibonacciai/SnappFood-comments-vendors/resolve/main/comments.csv><br><https://huggingface.co/datasets/fibonacciai/SnappFood-comments-vendors/resolve/main/vendors.csv> |
| Licence | Apache-2.0 (per Hugging Face card metadata) - <https://huggingface.co/datasets/fibonacciai/SnappFood-comments-vendors> |
| Size | 476.3 MB download, 476.3 MB on disk (LARGE) |
| Command | `uv run python code/get_data.py snappfood-comments` |
| Manual download | save as `data/snappfood-comments/comments.csv`<br>save as `data/snappfood-comments/vendors.csv` |
| Offline copy | none (too large for git; downloaded automatically on first run) |

| `online-retail-ii` | Online Retail II (UK gift-ware retailer) (en) |
|---|---|
| Source page | <https://archive.ics.uci.edu/dataset/502/online+retail+ii> |
| Direct file URL | <https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip> |
| Licence | CC BY 4.0 - <https://creativecommons.org/licenses/by/4.0/> |
| Size | 45.6 MB download, 45.6 MB on disk |
| Command | `uv run python code/get_data.py online-retail-ii` |
| Manual download | save as `data/online-retail-ii/online+retail+ii.zip`; then unzip it inside `data/online-retail-ii/` and delete the zip, so that these files exist: `online_retail_II.xlsx` |
| Offline copy | none (too large for git; downloaded automatically on first run) |

<div dir="rtl">

اگر دانلود خودکار جواب نداد (فیلتر، proxy، آفلاین)، فایل‌ها را با مرورگر از «Direct file URL» بگیر و دقیقاً در مسیر `data/<name>/` بگذار (اگر فایل zip است، آن را داخل همان پوشه باز کن)؛ بعد `uv run python code/get_data.py --verify` را اجرا کن تا هش فایل‌ها چک شود.

</div>

<!-- /data-box -->

<div dir="rtl">

<a id="cadence-intuition"></a>

## شهود: چرا نمی‌شود فقط گفت «هر 7 روز»؟

فرض کن مشتری‌ای هر ماه، حوالی اول ماه، از یک رستوران سفارش می‌دهد. فاصله‌ی بین سفارش‌ها می‌شود 31، 28، 31، 30 روز؛ ثابت نیست. «هفتگی» هم وقتی تعطیلی یا آخر هفته وسط بیاید، می‌شود 6 تا 9 روز. پس آشکارساز ([detector](12-glossary.md#term-detector)) خوب باید با این لرزش‌ها کنار بیاید. برای ساختنش به چند اصطلاح نیاز داریم. همه را روی یک مشتری نمونه حساب می‌کنیم.

**مثال این بخش:** یک مشتری 9 بار از یک سوپرمارکت آنلاین سفارش داده است. تاریخ‌ها و فاصله‌ی هر سفارش با سفارش قبل:

</div>

```text
date          2025-01-06  01-13  01-21  01-27  02-03  02-10  02-19  02-26  03-19
gap (days)             -     7      8      6      7      7      9      7     21
```

<div dir="rtl">

مشتری تقریباً هفتگی سفارش می‌دهد، ولی سفارش آخر 21 روز بعد از قبلی آمده (مثلاً سفر رفته بود). می‌خواهیم بدانیم «آیا این مشتری هفتگی است؟» و «سفارش بعدی کِی می‌رسد؟». تاریخ‌های این مثال و آشکارساز کد 1 فقط **روز تقویمی** هستند (نوع `date` در پایتون)، بدون ساعت و بدون منطقه‌ی زمانی؛ فاصله همیشه عدد صحیحِ روز است. اصطلاح‌های این فصل را یکی‌یکی روی همین مشتری حساب می‌کنیم.

#### فاصله (gap) و الگوی تکرار (cadence)

**فاصله** تعداد روزهای بین دو رویداد پشت‌سرهم است. 9 سفارش 8 فاصله می‌دهند: `[7, 8, 6, 7, 7, 9, 7, 21]` (همیشه یکی کمتر از تعداد رویدادها). **[cadence](12-glossary.md#term-cadence)** (الگوی تکرار) ریتم منظم رویداد است، مثل «هفتگی» یا «ماهانه»؛ هدف فصل این است که cadence را فقط از روی تاریخ‌ها پیدا کنیم. کاربردش در کار واقعی: یادآوری «موعد سفارش مجدد» برای مشتری، یا هشدار «این پرداخت ماهانه این ماه نیامد».

#### دوره (period)

**دوره** یک عدد است که فاصله‌ی «معمول» را نشان می‌دهد. `median` فاصله‌ها را برمی‌داریم، نه میانگین:

</div>

```text
sorted gaps = [6, 7, 7, 7, 7, 8, 9, 21]
period = median = (7 + 7) / 2 = 7        (the mean would be 8.1: dragged up by the 21)
```

<div dir="rtl">

فاصله‌ی 21 فقط یکی از هشت فاصله است و median را تکان نمی‌دهد، ولی میانگین را از 7 به 8.1 می‌برد. محدودیتش: median فقط «وسط» را می‌گوید و از لرزش خبر نمی‌دهد. برای لرزش اول با MAD آشنا می‌شویم و بعد تلورانس را می‌سازیم.

<a id="mad-tolerance"></a>

### پیش‌نیاز کوتاه: MAD (انحراف مطلق میانه)

**MAD** (Median Absolute Deviation) پراکندگی را می‌سنجد، ولی با داده‌ی پرت خراب نمی‌شود. سه قدم دارد:

1. median داده را پیدا کن.
2. فاصله‌ی هر عدد از median را حساب کن، بدون علامت منفی (قدرمطلق).
3. از این فاصله‌ها دوباره median بگیر.

مثال: فاصله‌های بین سفارش‌های یک مشتری `[7, 7, 7, 8, 6, 7, 20]` است. یک بار سفارش تا 20 روز عقب افتاده:

</div>

```text
MAD = median(|x - median(x)|)

gaps       = [7, 7, 7, 8, 6, 7, 20]     median = 7
deviations = [0, 0, 0, 1, 1, 0, 13]     MAD    = median of deviations = 0
```

<div dir="rtl">

MAD برابر صفر شد و عدد 20 آن را خراب نکرد. اگر MAD را در `1.4826` ضرب کنیم، برآوردی از [انحراف معیار](12-glossary.md#term-standard-deviation) به دست می‌آید که با [داده‌ی پرت](12-glossary.md#term-outlier) خراب نمی‌شود (در `scipy` با `scale="normal"`؛ عدد 1.4826 ضریبی است که روی داده‌ی نرمال MAD را با انحراف معیار هم‌اندازه می‌کند). ما این برآورد را `sigma` می‌نامیم. (انیمیشن زیر همین مثال کوچک `[7, 7, 7, 8, 6, 7, 20]` را نشان می‌دهد: median برابر 7، تلورانس 2 روز و تاریخ بعدی آخرین خرید به‌اضافه‌ی 7.)

</div>

![خریدها روی محور روز؛ فاصله‌ها مرتب می‌شوند، median برابر 7 است، تلورانس 2 روز است و تاریخ بعدی روز 69 پیش‌بینی می‌شود](figures/ch06_gaps_next_date_anim.svg)

<div dir="rtl">

#### تلورانس (tolerance)

**[تلورانس](12-glossary.md#term-tolerance)** می‌گوید یک فاصله چند روز می‌تواند از دوره دور باشد و هنوز «سر وقت» حساب شود. تلورانس ما `2 × sigma` است (در داده‌ی نرمال حدود 95٪ مقدارها در دو sigma از مرکز می‌افتند) با دو قید ساده: **کف 2 روز** (چون همیشه چند روز لرزش هست) و **سقف 25 درصد دوره** (تا یک سری ماهانه همه‌چیز را قبول نکند). قدم‌ها روی مشتری اصلی فصل با 8 فاصله‌ی `[7, 8, 6, 7, 7, 9, 7, 21]` (نه مثال کوچک MAD بالا؛ برای همین MAD اینجا 0.5 است و آنجا 0):

</div>

```text
deviations from the period 7 = [0, 1, 1, 0, 0, 2, 0, 14]
MAD   = median of deviations  = (0 + 1) / 2 = 0.5    (sorted: 0 0 0 0 1 1 2 14)
sigma = 1.4826 * MAD          = 0.74 days
2 * sigma                     = 1.48 days
floor: at least 2 days        -> max(2, 1.48) = 2
cap:   at most 25% of period  -> 0.25 * 7 = 1.75, but the floor wins for short periods -> 2
tolerance = 2 days            (on time = a gap between 5 and 9 days)
```

<div dir="rtl">

کف 2 روزه برای این است که در زندگی واقعی همیشه چند روز لرزش هست (آخر هفته، تعطیلی)؛ بدون کف، یک مشتری «دقیقاً هفتگی» تلورانس صفر می‌گرفت و هر یک روز تأخیر «خارج از الگو» می‌شد. سقف 25٪ دوره برای وقتی است که داده خیلی نامنظم است. مثال: مشتری‌ای با فاصله‌های `[30, 45, 14, 60, 28, 75, 31, 16]`:

</div>

```text
period = 30.5    MAD = 14.5    sigma = 21.5    2 * sigma = 43 days
without the cap: gaps within 30.5 +- 43  -> 7 of 8 are "on time"   (everything counts: absurd)
with the cap:    tolerance = min(43, 0.25 * 30.5) = 7.6 days
                 gaps within 30.5 +- 7.6 -> 30, 28, 31 only -> 3 of 8
```

<div dir="rtl">

بدون سقف، هر داده‌ی نامنظمی با «تلورانس بزرگ» خودش را منظم نشان می‌داد. با سقف، همین مشتری درست نامنظم دیده می‌شود. تلورانس دو لبه دارد: اگر خیلی تنگ باشد، لرزش عادی را «غلط» می‌شمارد؛ اگر خیلی گشاد باشد، هر چیزی را «منظم» می‌شمارد.

</div>

![نوار فاصله‌ها برای دو مشتری: مشتری اول با بازه‌ی سر وقت 5 تا 9 روز و سهم 7 از 8، و مشتری دوم با بازه‌ی بدون سقف (بسیار پهن) و بازه‌ی با سقف 25 درصد که سهم سر وقتش را از 7 از 8 به 3 از 8 می‌رساند](figures/ch06_tolerance_cap.png)

<div dir="rtl">

#### سهم سر وقت (share_on_time)

**سهم سر وقت** درصد فاصله‌های گذشته است که داخل `period ± tolerance` افتاده‌اند. برای مشتری ما بازه‌ی سر وقت `5` تا `9` روز است:

</div>

```text
gaps    = [7, 8, 6, 7, 7, 9, 7, 21]
on time = [Y, Y, Y, Y, Y, Y, Y, N]       (only 21 is outside 5..9)
share_on_time = 7 / 8 = 0.875
```

<div dir="rtl">

یعنی 87.5٪ از رفتار گذشته با «هفتگی» جور است و یک بار استثنا داشته. کاربردش این است که یک عدد بین 0 و 1 به ما می‌دهد که «چقدر منظم» را می‌سنجد و می‌شود مشتری‌ها را با آن مقایسه و مرتب کرد. محدودیتش این است که تعداد فاصله‌ها را نمی‌بیند: 4 فاصله‌ی کاملاً یکسان هم سهم 1.0 می‌دهد، ولی با 4 فاصله شانسی هم پیش می‌آید. این مشکل را امتیاز اطمینان حل می‌کند.

#### امتیاز اطمینان (confidence)

امتیاز اطمینان همان سهم سر وقت است، کمی کوچک‌شده برای نمونه‌ی کم. `n` تعداد **فاصله‌ها** است، نه رویدادها، چون هرچه فاصله‌ی بیشتری دیده باشیم بیشتر می‌شود به سهم اعتماد کرد:

</div>

```text
confidence = share * n / (n + 2)

our customer:  share = 0.875, n = 8   ->  0.875 * 8 / 10 = 0.70

the same share = 1.0 (perfectly regular), different n:
n = 4   ->   4 / 6   = 0.67
n = 8   ->   8 / 10  = 0.80
n = 30  ->   30 / 32 = 0.94
```

<div dir="rtl">

یعنی مشتری کاملاً منظمی که فقط 4 فاصله دارد، از مشتری‌ای با 30 فاصله و سهم 0.9 (`0.9 × 30/32 = 0.84`) کم‌اعتمادتر است. مخرج `n + 2` یک محافظ ساده است: انگار پیشاپیش دو فاصله‌ی دیده‌نشده را «نامنظم» فرض می‌کنیم تا وقتی `n` کوچک است امتیاز بی‌دلیل به 1 نچسبد، و هرچه `n` بزرگ‌تر شود اثر آن 2 ناچیز می‌شود. کاربردش در کار واقعی: وقتی باید فقط چند مشتری را برای یادآوری انتخاب کنی، به‌جای سهم خام، بر پایه‌ی confidence مرتب می‌کنی تا مشتری‌های تازه‌وارد که «شانسی منظم‌اند» بالا نیایند. این یک امتیاز تقریبی ([heuristic](12-glossary.md#term-heuristic)، یعنی قاعده‌ی سرانگشتی) است، نه احتمال واقعی: یعنی `confidence = 0.80` الزاماً به این معنی نیست که 80٪ پیش‌بینی‌ها درست درمی‌آیند، بلکه فقط برای رتبه‌بندی مشتری‌ها از منظم‌ترین به نامنظم‌ترین خوب است. برای تبدیل آن به احتمال باید [calibrate](12-glossary.md#term-calibration) شود (در [فصل 8](08-calibration.md) می‌بینیم).

#### دروازه (gate) و «نه» گفتن ([abstain](12-glossary.md#term-abstain))

**دروازه** قاعده‌ای است که تصمیم می‌گیرد کدام پیش‌بینی‌ها به کاربر نشان داده شوند. اینجا آشکارساز در سه حالت می‌گوید «الگویی نمی‌بینم»:

</div>

```text
case                                   example gaps                  why it is refused
fewer than 5 events                    [7, 7, 7]  (4 events)         2-3 gaps can match by luck
period shorter than 5 days             [3, 4, 3, 3, 4]  (period 3)   "every 3 days" is not a cadence we announce
share_on_time below 0.6                [20, 35, 10, 50, 28, 70]      period 31.5, tolerance 7.9, share = 2/6 = 0.33
our customer                           [7, 8, 6, 7, 7, 9, 7, 21]     share 0.875 >= 0.6 -> accepted
```

<div dir="rtl">

مشتری ما از دروازه عبور می‌کند و پیش‌بینی بعدی از آخرین سفارش به‌اضافه‌ی دوره است: `2025-03-19 + 7 = 2025-03-26`. داشتن جواب سوم، یعنی «نمی‌دانم»، بسیار ارزشمندتر از پیش‌بینی همیشگی است: یادآوری غلط به مشتری (مثلاً «موعد سفارش شماست» وقتی اصلاً منظم نیست) اعتماد را خراب می‌کند، ولی یادآوری ندادن تقریباً هزینه‌ای ندارد. اعداد 5 و 5 و 0.6 انتخاب خود ما هستند و تنها راهنمایشان اندازه‌گیری است؛ اثر آستانه‌ی 0.6 را در تمرین 2 می‌سنجیم.

**قاعده‌ی سرانگشتی:** اول شمار رویدادها و دوره را بسنج (کم یا خیلی کوتاه: «نه»)؛ بعد تلورانس را از خود داده با کف و سقف بساز؛ سهم سر وقت را حساب کن و با دروازه رد یا قبول کن؛ و در آخر، برای مرتب‌کردن و اولویت‌بندی میان مشتری‌های پذیرفته‌شده، از confidence استفاده کن نه از سهم خام (دروازه‌ی پذیرش/رد در کد با `share` و حداقل `MIN_EVENTS = 5` تصمیم می‌گیرد و `confidence` ترتیب نمایش را مشخص می‌کند).

</div>

![فاصله‌ی بین خریدها با دوره‌ی 7 روز و نوار تلورانس، و ضریب اطمینان بر حسب تعداد فاصله‌ها](figures/ch06_gaps_tolerance.png)

<div dir="rtl">

چند مشتری نمونه را امتحان کن و ببین دروازه چه وقت می‌گوید «نه».

</div>

<div class="lab" data-lab="cadence"></div>

<div dir="rtl">

<a id="sec-2"></a>

## کد 1: خودِ آشکارساز (و چهار مثال دست‌ساز)

چهار سری ساختگی داریم: هفتگی با لرزش، ماهانه (اول هر ماه)، فصلی، و یک سری تصادفی که باید رد شود. فایل را با `uv run python code/ch06_cadence.py` اجرا کن.

</div>

```python
"""Chapter 06 - detect a recurring cadence from a list of event dates.

The detector is plain statistics (median gap + MAD tolerance), no training needed.

Run the toy demo from the project root:  uv run python code/ch06_cadence.py
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

import numpy as np
from scipy import stats

MIN_EVENTS = 5          # fewer dates than this: we refuse to guess
MIN_PERIOD_DAYS = 5     # "every 1-4 days" is not a cadence we want to announce
MIN_TOLERANCE_DAYS = 2  # real life jitters by a couple of days (weekends, holidays)
CADENCES = {"weekly": 7.0, "biweekly": 14.0, "monthly": 30.4, "quarterly": 91.3}


@dataclass(frozen=True)
class Cadence:
    period_days: float      # median gap
    tolerance_days: float   # how far a gap may stray and still count as "on time"
    share_on_time: float    # fraction of past gaps inside the tolerance
    confidence: float       # share_on_time shrunk for small samples, in [0, 1]
    label: str              # weekly / biweekly / monthly / quarterly / every N days
    n_events: int

    def next_date(self, last: date) -> date:
        return last + timedelta(days=round(self.period_days))


def label_period(period: float) -> str:
    """Snap to a human cadence if within 15%, else say 'every N days'."""
    for name, days in CADENCES.items():
        if abs(period - days) <= 0.15 * days:
            return name
    return f"every {round(period)} days"


def cadence_stats(dates: list[date]) -> Cadence | None:
    """Gap statistics for any series with enough events (no acceptance decision yet)."""
    d = sorted(set(dates))  # one event per day
    if len(d) < MIN_EVENTS:
        return None
    gaps = np.diff([x.toordinal() for x in d]).astype(float)
    period = float(np.median(gaps))
    if period < MIN_PERIOD_DAYS:
        return None
    sigma = float(stats.median_abs_deviation(gaps, scale="normal"))  # robust std of the gaps
    tol = min(max(MIN_TOLERANCE_DAYS, 2 * sigma), max(MIN_TOLERANCE_DAYS, 0.25 * period))
    share = float(np.mean(np.abs(gaps - period) <= tol))
    n = len(gaps)
    confidence = share * n / (n + 2)  # 4 gaps -> x0.67, 10 gaps -> x0.83, 30 gaps -> x0.94
    return Cadence(period, tol, share, confidence, label_period(period), len(d))


def detect_cadence(dates: list[date], min_share: float = 0.6) -> Cadence | None:
    """Return a Cadence if the dates look regular, else None."""
    c = cadence_stats(dates)
    return c if c is not None and c.share_on_time >= min_share else None


if __name__ == "__main__":
    start = date(2025, 1, 6)
    rng = np.random.default_rng(42)

    # 1) weekly with +-1 day jitter
    weekly = [start + timedelta(days=7 * i + int(rng.integers(-1, 2))) for i in range(12)]
    # 2) monthly "on the 1st": the gaps are 28, 30, 31... not constant!
    monthly = [date(2025, m, 1) for m in range(1, 11)]
    # 3) quarterly
    quarterly = [date(2023, 1, 15), date(2023, 4, 14), date(2023, 7, 17), date(2023, 10, 16), date(2024, 1, 15), date(2024, 4, 15)]
    # 4) random purchases: should be rejected
    noise = [start + timedelta(days=int(x)) for x in np.sort(rng.choice(365, 10, replace=False))]

    for name, ds in [("weekly", weekly), ("monthly", monthly), ("quarterly", quarterly), ("noise", noise)]:
        gaps = np.diff([x.toordinal() for x in sorted(ds)]).tolist()
        c = detect_cadence(ds)
        print(f"{name:<10} gaps={[int(g) for g in gaps]}")
        if c is None:
            print("           -> no cadence (refused)")
        else:
            print(
                f"           -> {c.label}: period={c.period_days:.0f}d tol=+-{c.tolerance_days:.1f}d "
                f"on_time={c.share_on_time:.2f} confidence={c.confidence:.2f} next={c.next_date(sorted(ds)[-1])}"
            )
```

<div dir="rtl">

اول کد را بخوان:

</div>

```python
@dataclass(frozen=True)
```

<div dir="rtl">

یک کلاس ساده برای نگه‌داشتن چند مقدار کنار هم می‌سازد (`Cadence` شش فیلد دارد و بعد از ساخته‌شدن تغییر نمی‌کند). `Cadence | None` در امضای تابع یعنی «یا یک `Cadence` برمی‌گردد یا هیچ (`None`)». در `next_date`، `timedelta(days=7)` یعنی «یک بازه‌ی زمانی 7 روزه» و جمع‌کردنش با یک `date` همان تاریخِ 7 روز بعد را می‌دهد.

</div>

```python
sorted(set(dates))
```

<div dir="rtl">

تاریخ‌های تکراری را حذف و مرتب می‌کند. `toordinal()` هر تاریخ را به یک عدد صحیح (شماره‌ی روز) تبدیل می‌کند و `np.diff` تفاوت هر عدد با عدد قبلی را می‌دهد؛ همان فاصله‌ها (gap) به روز.

</div>

```python
np.abs(gaps - period) <= tol
```

<div dir="rtl">

برای هر فاصله `True` یا `False` می‌دهد و `np.mean` روی آن‌ها سهمِ `True`ها را حساب می‌کند.

- `CADENCES` اسم‌های آشنا را به روز برمی‌گرداند: 30.4 میانگین طول یک ماه (`365.25 / 12`) و 91.3 میانگین طول یک فصل (`365.25 / 4`) است، چون ماه‌ها طول ثابتی ندارند.
- `label_period` دوره را به نزدیک‌ترین اسم آشنا می‌چسباند، اگر فرقشان بیشتر از 15٪ نباشد (مثلاً 31 روز فقط 0.6 روز با 30.4 فرق دارد، پس «monthly» می‌شود؛ 50 روز به هیچ اسمی نمی‌چسبد و می‌شود «every 50 days»).
- `detect_cadence` همان `cadence_stats` است به‌اضافه‌ی دروازه: اگر `share_on_time` از 0.6 کمتر باشد `None` («نه») برمی‌گرداند.

خروجی واقعی:

</div>

```text
weekly     gaps=[9, 6, 7, 7, 8, 5, 9, 5, 7, 8, 8]
           -> weekly: period=7d tol=+-2.0d on_time=1.00 confidence=0.85 next=2025-04-01
monthly    gaps=[31, 28, 31, 30, 31, 30, 31, 31, 30]
           -> monthly: period=31d tol=+-2.0d on_time=0.89 confidence=0.73 next=2025-11-01
quarterly  gaps=[89, 94, 91, 91, 91]
           -> quarterly: period=91d tol=+-2.0d on_time=0.80 confidence=0.57 next=2024-07-15
noise      gaps=[89, 28, 19, 2, 72, 5, 10, 11, 21]
           -> no cadence (refused)
```

<div dir="rtl">

سری ماهانه با فاصله‌های 31، 28، 31 و 30 به‌درستی «ماهانه» شد، با دوره‌ی 31 روز و تلورانس 2 روز. فقط فاصله‌ی 28 از بازه‌ی `31 ± 2` بیرون است و `on_time` همین را نشان می‌دهد (0.89، یعنی 8 از 9 فاصله).

سری فصلی با `on_time=0.80` و `confidence=0.57` پذیرفته شد. فقط 5 فاصله دارد و همان کوچک‌کردنِ نمونه‌ی کم امتیاز را پایین آورده است. سری تصادفی هم با فاصله‌های `[89, 28, 19, 2, ...]` رد شد. `next=` تاریخ بعدی را نشان می‌دهد: آخرین تاریخ به‌اضافه‌ی دوره.

<a id="sec-3"></a>

## کد 2: آزمودن روی داده‌ای که جوابش را می‌دانیم

آشکارسازی که روی جواب معلوم امتحان نشده باشد، فقط یک حدس است. پس سری‌های ساختگی با **حقیقت معلوم** می‌سازیم: بعضی منظم‌اند (دوره‌ی 7، 14، 30 یا 91 روز، با لرزش و گاهی رویدادِ جاافتاده) و بعضی تصادفی. سه چیز را می‌شماریم:

- **[recall](12-glossary.md#term-recall):** از سری‌های واقعاً منظم، چند درصد را پذیرفت؟
- **false accept** (همان [false positive](12-glossary.md#term-false-positive)): از سری‌های تصادفی، چند درصد را به‌اشتباه منظم نامید؟
- **hit:** وقتی پذیرفت، تاریخ بعدی را درست گفت یا نه؟ (در شبیه‌سازی «درست» یعنی خطا حداکثر `max(tolerance, 3)` روز باشد، یعنی هر کدام از «تلورانس» و «3 روز» که بزرگ‌تر است.)

([توضیح recall و precision](01-stats-ml-fundamentals.md#precision-recall).)

> **یادآوری: recall، false positive و precision در این فصل**
>
> **چیست؟** (عددهای این مثال همان خط اول خروجی پایین‌اند، یعنی آسان‌ترین تنظیم.) فرض کن 1000 سری منظم ساخته‌ایم و آشکارساز 994 تای آن‌ها را پذیرفته است. **recall** یعنی سهم موردهای واقعی که پیدا شدند: `994 / 1000 = 0.994`. حالا 1000 سری تصادفی (بی‌الگو) داریم و آشکارساز 58 تای آن‌ها را هم «منظم» نامیده است. هر کدام از این 58 مورد اشتباه است: آشکارساز «بله، منظم است» گفته ولی سری تصادفی بوده. به چنین اشتباهی **false positive** می‌گویند. ما در این فصل به آن **false accept** می‌گوییم: `58 / 1000 = 0.058`. **precision** هم می‌پرسد از آنچه پذیرفتیم چند درصد واقعاً منظم بود: `994 / (994 + 58) = 0.945` (این فرمول را همین‌جا برای مثال نوشتیم و در کد نیست؛ چون تعداد سری‌های منظم و تصادفی برابر است، جمع پذیرفته‌شده‌ها 994 به‌اضافه‌ی 58 می‌شود).
>
> **چرا اینجا؟** آشکارساز می‌تواند با «همه را بپذیر» recall برابر 1 بگیرد و با «هیچ را نپذیر» false accept برابر صفر. هر کدام از این دو عدد تنها فریبنده است. بدون دیدن هر دو نمی‌فهمیم آشکارساز واقعاً الگو را می‌بیند یا فقط زیاد قبول می‌کند. تله‌ی رایج: فکر کنیم recall بالا یعنی آشکارساز خوب است.
>
> **چطور؟** در کد `acc_reg` شمار سری‌های منظمِ پذیرفته‌شده و `n_reg` شمار همه‌ی سری‌های منظم است، پس `acc_reg / n_reg` همان recall است. `acc_rnd` شمار سری‌های تصادفیِ پذیرفته‌شده است و `acc_rnd / N_SERIES` همان false accept. عدد سوم، `hit`، فقط برای پذیرفته‌شده‌ها می‌پرسد تاریخ بعدی درست بود یا نه. «لرزش» یعنی هر تاریخ چند روز از جای دقیقش جابه‌جا شود و «رویداد جاافتاده» یعنی بعضی نوبت‌ها اصلاً اتفاق نیفتند. در سخت‌ترین تنظیم (لرزش 4 روز و 20٪ رویداد جاافتاده، خط سوم خروجی) recall برابر 0.481 و false accept برابر 0.050 است.
>
> برای جزئیات بیشتر: [فصل 1، precision و recall](01-stats-ml-fundamentals.md#precision-recall)
>
> **خودآزمایی:** در سخت‌ترین تنظیم، آشکارساز بیشتر چه کاری را خراب می‌کند: سری منظم را از دست می‌دهد یا سری تصادفی را می‌پذیرد؟

<details>
<summary dir="rtl">جواب</summary>

<div dir="rtl">

سری منظم را از دست می‌دهد. recall فقط 0.481 است، یعنی بیش از نیمی از سری‌های منظم رد می‌شوند. false accept با 0.050 تقریباً همان مقدار تنظیم‌های آسان‌تر مانده است.

</div>

</details>

</div>

```python
"""Chapter 06 - test the detector on data where we KNOW the truth.

A detector you never tested on known answers is a guess. We generate:
  * regular series: a true period (7, 14, 30 or 91 days), jitter on every date, and some
    events that are simply skipped (the customer forgot / skipped a week);
  * random series: events at random times with the same average rate.
Then we measure: how often is each kind accepted, and how often is the next date right?

Run from the project root:  uv run python code/ch06_simulation.py
"""
from __future__ import annotations

from datetime import date, timedelta

import numpy as np

from ch06_cadence import detect_cadence
from common import SEED

rng = np.random.default_rng(SEED)
START = date(2024, 1, 1)
N_SERIES = 1000


def regular_series(period: int, jitter: float, skip: float, n_events: int):
    """Return (past_dates, true_next_date). Each date = k*period + noise; some k are skipped."""
    ks, k = [], 0
    while len(ks) < n_events + 1:
        k += 1
        if rng.random() >= skip:
            ks.append(k)
    dates = [START + timedelta(days=int(k * period + round(rng.normal(0, jitter)))) for k in ks]
    dates = sorted(set(dates))
    return dates[:-1], dates[-1]


def random_series(mean_gap: float, n_events: int):
    gaps = rng.exponential(mean_gap, n_events + 1)
    t = np.cumsum(gaps)
    dates = [START + timedelta(days=int(x)) for x in t]
    return sorted(set(dates))[:-1], sorted(set(dates))[-1]


def main() -> None:
    for jitter, skip in [(1.0, 0.0), (2.0, 0.1), (4.0, 0.2)]:
        acc_reg = acc_rnd = hit_reg = n_reg = 0
        for i in range(N_SERIES):
            period = int(rng.choice([7, 14, 30, 91]))
            n_ev = int(rng.integers(6, 13))
            past, truth = regular_series(period, jitter, skip, n_ev)
            c = detect_cadence(past)
            n_reg += 1
            if c is not None:
                acc_reg += 1
                hit_reg += abs((c.next_date(past[-1]) - truth).days) <= max(c.tolerance_days, 3)
            past_r, _ = random_series(period, n_ev)
            acc_rnd += detect_cadence(past_r) is not None
        print(
            f"jitter sd={jitter:.0f}d skip={skip:.0%}:  accepted regular={acc_reg / n_reg:.1%}  "
            f"accepted random={acc_rnd / N_SERIES:.1%}  next-date hit among accepted regular="
            f"{hit_reg / max(acc_reg, 1):.1%}"
        )


if __name__ == "__main__":
    main()
```

<div dir="rtl">

نکته‌های کد:

- `regular_series` هر تاریخ را `k × period` به‌اضافه‌ی یک عدد تصادفی نرمال (لرزش، با انحراف معیار `jitter`) می‌گیرد و هر `k` را با احتمال `skip` کنار می‌گذارد (رویداد جاافتاده). آخرین تاریخ را «حقیقت» نگه می‌داریم و بقیه را به آشکارساز می‌دهیم.
- `random_series` فاصله‌ها را از توزیع نمایی با میانگین همان `period` می‌سازد (`rng.exponential`: فاصله‌های تصادفی مثبت که بیشترشان کوتاه‌اند و گاهی یکی خیلی بلند است) و `np.cumsum` آن‌ها را جمع می‌زند تا به تاریخ تبدیل شوند. چرا توزیع نمایی؟ چون اگر مشتری کاملاً بی‌برنامه باشد و هر روز مستقل از دیروز با یک شانس ثابت خرید کند، فاصله‌ی بین خریدهایش به‌طور طبیعی همین شکل را می‌گیرد. یعنی سری تصادفی به‌طور میانگین به همان تندی سری منظم رویداد دارد و فقط الگو ندارد.
- `SEED` از `code/common.py` می‌آید تا هر بار همین اعداد دیده شود.
- هر خط خروجی یک تنظیم از لرزش (`jitter sd`) و رویداد جاافتاده (`skip`) است.

خروجی واقعی:

</div>

```text
jitter sd=1d skip=0%:  accepted regular=99.4%  accepted random=5.8%  next-date hit among accepted regular=97.4%
jitter sd=2d skip=10%:  accepted regular=80.4%  accepted random=5.9%  next-date hit among accepted regular=73.8%
jitter sd=4d skip=20%:  accepted regular=48.1%  accepted random=5.0%  next-date hit among accepted regular=64.2%
```

<div dir="rtl">

- وقتی لرزش کم است (sd برابر 1 روز و بدون رویداد جاافتاده)، 99.4٪ سری‌های منظم پذیرفته شدند و تاریخ بعدی در 97.4٪ موارد درست بود.
- با لرزش بیشتر و رویداد جاافتاده، recall به 80.4٪ و بعد 48.1٪ می‌رسد و دقت تاریخ بعدی هم 73.8٪ و 64.2٪ می‌شود. اما false accept در هر سه حالت حدود 5 تا 6٪ می‌ماند؛ چون سری‌های تصادفی در هر سه حالت یکسان ساخته می‌شوند. آنچه تغییر می‌کند recall است: هرچه سری منظم نامنظم‌تر شود، آشکارساز محتاط‌تر می‌شود و کمتر می‌پذیرد.
- نتیجه: **این ابزار روی داده‌ای که واقعاً منظم است کار می‌کند.** حالا می‌شود سراغ داده‌ی واقعی رفت. اما یک هشدار: همین 5٪ false accept بعداً روی داده‌ی واقعی دردسر درست می‌کند.

<a id="sec-4"></a>

## داده‌ی واقعی 1 (فارسی): نظرهای تکراری مشتری‌ها در اسنپ‌فود

### داده و یک تقریب مهم

مجموعه‌داده‌ی `snappfood-comments` حدود 1.29 میلیون نظر مشتری‌ها درباره‌ی رستوران‌ها را دارد (از 2015 تا ژانویه‌ی 2025). هر نظر یک رویداد است: «چه کسی، درباره‌ی کدام رستوران، کِی». ما هر نظر را **جایگزین ([proxy](12-glossary.md#term-proxy)) یک سفارش** می‌گیریم. این یک تقریب است و باید صادقانه بگوییم: فقط مشتری‌هایی که نظر نوشته‌اند در داده هستند و سفارش‌هایی که نظری نگرفتند دیده نمی‌شوند. پس «فاصله‌ی دو نظر» همان «فاصله‌ی دو سفارش» نیست. اگر هدفت پیش‌بینی سفارش بعدی است، باید جدول سفارش‌ها را داشته باشی؛ اینجا برای یادگرفتن روش، همین تقریب کافی است.

<a id="hash-privacy"></a>

### حریم خصوصی: اول هش کن، بعد کار کن

ستون `customerId` شناسه‌ی واقعی آدم‌هاست و ستون `sender` نام کوچک آن‌هاست. **این دو را هرگز در گزارش، لاگ یا خروجی چاپی نشان نمی‌دهیم.** تابع `load_reviews` در `code/snapp_common.py` برای این کار دو کار می‌کند:

- ستون `sender` را اصلاً نمی‌خواند.
- `customerId` را بلافاصله بعد از خواندن با یک هش کلیددار به یک عدد 64 بیتی تبدیل می‌کند. (هش کلیددار یعنی هشی که علاوه بر مقدار، یک کلید متنی ثابت هم در محاسبه‌اش دخیل است؛ `pandas.util.hash_array` با `hash_key`. کلید در `snapp_common.py` نوشته شده؛ در پروژه‌ی واقعی باید جای امنی بماند، نه داخل کد.)

**هش** ([hash](12-glossary.md#term-hash)) تابعی است که هر مقدار را به یک عدد با طول ثابت تبدیل می‌کند. از روی آن عدد نمی‌شود مقدار اصلی را خواند و دو مقدار برابر همیشه عدد برابر می‌دهند. برای گروه‌بندی فقط به «یکی بودن» دو شناسه نیاز داریم، نه به مقدارشان. (این روش **[pseudonymization](12-glossary.md#term-pseudonymization)** است و ناشناس‌سازی کامل نیست: اگر کسی هم کلید و هم داده‌ی اصلی را داشته باشد، می‌تواند شناسه‌ها را بازسازی کند. در [فصل 9](09-model-lifecycle.md) درباره‌ی حریم خصوصی بیشتر می‌گوییم.)

خروجی `load_reviews` یک جدول با این ستون‌هاست:

- `created`: زمان ثبت نظر، با ساعت و ثانیه ولی **بدون منطقه‌ی زمانی** (مثل `2025-01-06 15:11:22`؛ pandas آن را بدون `tz` می‌خواند). ما فقط **روز** را نگه می‌داریم: `.dt.normalize()` ساعت را به نیمه‌شب همان روز می‌برد، پس ساعت ثبت روی فاصله‌ها اثر ندارد و فاصله‌ها روزِ کامل‌اند. چون منطقه‌ی زمانی در داده نیست، فرض می‌کنیم همه‌ی ساعت‌ها به یک ساعت محلی ثبت شده‌اند؛ اگر این فرض غلط باشد، نظرِ نزدیک نیمه‌شب حداکثر یک روز جابه‌جا می‌شود، که در برابر تلورانس چندروزه‌ی ما ناچیز است.
- `cust`: شناسه‌ی هش‌شده‌ی مشتری (0 یعنی شناسه نداشت).
- `vendor`: کد رستوران.
- `rating`: ستاره.
- `feeling`: برچسب احساس.

با `with_text=True` ستون `text` (متن نظر) هم اضافه می‌شود ([فصل 8](08-calibration.md)).

<a id="eval-question"></a>

### سؤال و روش ارزیابی

برای هر زوج «مشتری و رستوران» که چند بار نظر داده، می‌پرسیم: **از روی فاصله‌های قبلی، فاصله تا نظر بعدی چقدر خواهد بود؟** برای ارزیابی از روش **[walk-forward](12-glossary.md#term-walk-forward)** استفاده می‌کنیم: هر فاصله را فقط از روی فاصله‌های قبل از خودش پیش‌بینی می‌کنیم، انگار هنوز آینده نیامده است. بعد نتیجه را بر اساس **زمانِ هدف** به سه بخش تقسیم می‌کنیم ([split زمانی](01-stats-ml-fundamentals.md#temporal-split)):

- `history`: پیش‌بینی‌هایی که هدفشان قبل از آوریل 2023 است (فقط برای حساب‌کردن [baseline](12-glossary.md#term-baseline)).
- `dev`: هدف بین آوریل 2023 و مارس 2024 است. آستانه‌ی (threshold) gate را اینجا انتخاب می‌کنیم.
- `test`: هدف از آوریل 2024 به بعد است. فقط یک بار به آن نگاه می‌کنیم.

> **یادآوری: train، dev، test، split زمانی و نشت در این فصل**
>
> **چیست؟** برای سنجیدن درست یک روش، داده را به بخش‌هایی تقسیم می‌کنیم که نقش‌های جدا دارند. بخش اول برای ساختن یا آماده‌کردن روش است (اینجا `history`، که فقط برای حساب‌کردن baseline به کار می‌رود). بخش دوم، `dev`، برای انتخاب تنظیم‌ها مثل آستانه است. بخش سوم، `test`، فقط برای نمره‌ی نهایی است. چون رویدادها زمان دارند، تقسیم بر اساس زمان انجام می‌شود: بخش‌های بعدی همیشه بعد از بخش‌های قبلی‌اند. **نشت** (leakage) یعنی اطلاعات آینده یا اطلاعات test به‌طور پنهانی وارد ساختن روش شود و نتیجه را بیش از حد خوب نشان بدهد.
>
> **چرا اینجا؟** ما یک فاصله را پیش‌بینی می‌کنیم. اگر در پیش‌بینی‌اش فاصله‌های بعد از آن هم دیده شوند، مثل این است که جواب امتحان را دیده باشیم. اگر آستانه را هم با نگاه کردن به test انتخاب کنیم، عدد test دیگر آزمون نیست و به نویز همان test عادت داده شده است. تله‌ی رایج: تقسیم تصادفی منصفانه به نظر می‌رسد، ولی گذشته و آینده را قاطی می‌کند.
>
> **چطور؟** walk-forward هر فاصله را فقط از فاصله‌های قبل از خودش پیش‌بینی می‌کند، و بعد پیش‌بینی‌ها بر اساس زمان هدف تقسیم می‌شوند: `history = 32,782`، `dev = 24,768` و `test = 30,763` پیش‌بینی. آستانه‌ی gate را فقط روی dev می‌گردیم: آستانه یعنی کمترین `share` (سهم فاصله‌های سر وقت) که برای پذیرفتن لازم است. اولین آستانه‌ای که روی dev به hit rate برابر 0.5 برسد (با دست‌کم 200 پیش‌بینی) 0.7 است، و hit rate روی dev برابر 0.619 می‌شود. بعد یک بار روی test می‌سنجیم: gate هشت درصد پیش‌بینی‌ها را می‌پذیرد و hit rate همان پذیرفته‌شده‌ها 0.675 می‌شود.
>
> برای جزئیات بیشتر: [فصل 1، train / validation / test](01-stats-ml-fundamentals.md#train-val-test)، [split زمانی](01-stats-ml-fundamentals.md#temporal-split) و [data leakage](01-stats-ml-fundamentals.md#leakage)
>
> **خودآزمایی:** اگر آستانه‌ی 0.7 را با نگاه کردن به test پیدا کرده بودیم، چرا عدد 0.675 قابل اعتماد نبود؟

<details>
<summary dir="rtl">جواب</summary>

<div dir="rtl">

چون آستانه را همان داده‌ای تعیین کرده بود که با آن نمره می‌دهیم. آستانه خودش را با نویز test هماهنگ می‌کرد و عدد نهایی خوش‌بینانه می‌شد. با انتخاب روی dev و سنجش یک‌باره روی test، test برای آستانه «نادیده» می‌ماند.

</div>

</details>

دو معیار داریم: **میانه‌ی خطای مطلق** (median absolute error، برحسب روز) و **[hit rate](12-glossary.md#term-hit-rate)**، یعنی سهم پیش‌بینی‌هایی که حداکثر 7 روز با واقعیت فاصله داشتند. برای مقایسه‌ی منصفانه، دو **baseline** هم داریم ([چرا baseline؟](01-stats-ml-fundamentals.md#baseline)): فاصله‌ی قبلی خودِ همان زوج (`previous gap`) و یک عدد ثابت سراسری (median فاصله‌ها در گذشته‌ی همه‌ی زوج‌ها).

> **یادآوری: baseline در این فصل**
>
> **چیست؟** baseline یک روش بسیار ساده است که فقط برای مقایسه می‌گذاریم. مثلاً «همیشه بگو فاصله‌ی بعدی 19 روز است»، چون 19 median فاصله‌ها در گذشته‌ی همه‌ی زوج‌هاست.
>
> **چرا اینجا؟** بدون baseline نمی‌دانیم hit rate برابر 0.313 خوب است یا بد. hit rate یعنی سهم پیش‌بینی‌هایی که حداکثر 7 روز با واقعیت فاصله دارند. 0.313 کوچک به نظر می‌رسد، ولی وقتی عدد ثابت 19 روز فقط 0.190 می‌گیرد، معنایش عوض می‌شود. تله‌ی رایج: گزارش یک عدد بدون عددی برای مقایسه.
>
> **چطور؟** دو baseline داریم. `global_gap` (در کد، متغیری که median فاصله‌های `history` را نگه می‌دارد) همان عدد ثابت 19 روز است و روی test hit rate برابر 0.190 دارد. `previous gap` فاصله‌ی قبلی همان زوج را تکرار می‌کند و 0.296 می‌گیرد. روش ما، یعنی median فاصله‌های گذشته‌ی خود همان زوج، 0.313 می‌گیرد. این `0.313 / 0.190 ≈ 1.65` برابر baseline ثابت است، ولی فقط کمی بهتر از `previous gap`.
>
> برای جزئیات بیشتر: [فصل 1، baseline](01-stats-ml-fundamentals.md#baseline)
>
> **خودآزمایی:** اگر فقط می‌گفتیم «hit rate برابر 0.313» و baseline را نشان نمی‌دادیم، چه چیزی از دست می‌رفت؟

<details>
<summary dir="rtl">جواب</summary>

<div dir="rtl">

نمی‌دانستیم این عدد چقدر از روش‌های ساده بهتر است. با baseline معلوم می‌شود از عدد ثابت 0.190 خیلی بهتر است، ولی از `previous gap` با 0.296 فقط کمی بهتر.

</div>

</details>

**یک مثال کوچک از walk-forward و دو معیار.** همان مشتری بخش شهود را در نظر بگیر، با فاصله‌های `[7, 8, 6, 7, 7, 9, 7, 21]`. هر فاصله را فقط از فاصله‌های قبل از خودش پیش‌بینی می‌کنیم (حداقل 3 فاصله‌ی قبلی، مثل `MIN_PAST_GAPS = 3` در کد):

</div>

```text
actual gap   past gaps               pair-median prediction   |error|   previous-gap prediction   |error|
7            [7, 8, 6]                         7                  0               6                    1
7            [7, 8, 6, 7]                      7                  0               7                    0
9            [7, 8, 6, 7, 7]                   7                  2               7                    2
7            [7, 8, 6, 7, 7, 9]                7                  0               9                    2
21           [7, 8, 6, 7, 7, 9, 7]             7                  14              7                    14

pair median:   errors [0, 0, 2, 0, 14] -> median |error| = 0,  hit rate (error <= 7) = 4/5 = 0.80
previous gap:  errors [1, 0, 2, 2, 14] -> median |error| = 2,  hit rate = 4/5 = 0.80
```

<div dir="rtl">

دو معیار دو چیز متفاوت می‌گویند. **میانه‌ی خطای مطلق** می‌گوید در حالت معمول چند روز اشتباه می‌کنیم (اینجا 0 روز) و فاصله‌ی 21 آن را خراب نمی‌کند. **hit rate** می‌گوید در چند درصد موارد «به اندازه‌ی کافی نزدیک» بودیم (اینجا 4 از 5). هر دو را با هم گزارش می‌کنیم، چون در مثال بالا دو روش hit rate یکسان دارند ولی میانه‌ی خطایشان فرق دارد. و فقط 5 پیش‌بینی داریم: در این اندازه تفاوت‌ها نویزند و فقط منطق محاسبه را نشان می‌دهند، نه اینکه کدام روش بهتر است.

> **محدودیت مهم این طرح:** فقط فاصله‌هایی را امتحان می‌کنیم که **اتفاق افتاده‌اند**. یعنی می‌پرسیم «اگر نظر بعدی بیاید، کِی می‌آید؟»، نه «آیا اصلاً می‌آید؟». مشتری‌ای که دیگر هرگز نظر نمی‌دهد در این آزمون دیده نمی‌شود. در بخش بعدی (داده‌ی انگلیسی) سؤال را برعکس می‌کنیم و می‌بینیم نتیجه چقدر به شکل سؤال بستگی دارد.

> یک نکته‌ی طراحی: چون هر زوج چند پیش‌بینی دارد، ردیف‌های ارزیابی کاملاً مستقل نیستند؛ مثل این است که به‌جای نظرسنجی از 10 مشتری مختلف، از یک مشتری 10 بار بپرسی؛ در نتیجه فرمول‌های ساده‌ی آمار فکر می‌کنند نمونه‌مان مطمئن‌تر از واقعیت است و «بازه‌ی اطمینان» زیادی خوش‌بینانه درمی‌آید. اینجا فقط تفاوت‌های بزرگ را جدی می‌گیریم.

</div>

```python
"""Chapter 06 - walk-forward cadence predictions for any grouping of an event log.

For every group (for example one customer + one vendor) we look at its sorted event days and
predict each gap from the gaps before it. Nothing from the future is ever used.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats


def predict_gap(past_gaps: np.ndarray) -> tuple[float, float]:
    """Return (typical gap = median, share of past gaps within the tolerance).

    Unlike `cadence_stats` it has no MIN_PERIOD_DAYS rule: the benchmark scores every gap.
    """
    period = float(np.median(past_gaps))
    sigma = float(stats.median_abs_deviation(past_gaps, scale="normal"))
    tol = min(max(2.0, 2 * sigma), max(2.0, 0.25 * period))
    share = float(np.mean(np.abs(past_gaps - period) <= tol))
    return period, share


def walk_forward(events: pd.DataFrame, keys: list[str], min_past_gaps: int = 3) -> pd.DataFrame:
    """One row per predicted gap: target_day, gap, pair_median, prev_gap, share.

    `events` has one row per (group, day) and a datetime column `day`.
    """
    # Time order is part of the contract: sort here so an unsorted log cannot leak the future.
    events = events.sort_values("day", kind="stable")
    # Drop the (many) groups that are too short BEFORE looping: iterating 900k tiny groups is slow.
    long_enough = events.groupby(keys)["day"].transform("size") >= min_past_gaps + 2
    rows = []
    for _, g in events[long_enough].groupby(keys):
        days = g["day"].to_numpy().astype("datetime64[D]")
        gaps = np.diff(days).astype(float)
        for i in range(min_past_gaps, len(gaps)):  # gap i is the target, gaps[:i] is the history
            period, share = predict_gap(gaps[:i])
            rows.append((days[i + 1], gaps[i], period, gaps[i - 1], share))
    out = pd.DataFrame(rows, columns=["target_day", "gap", "pair_median", "prev_gap", "share"])
    out["target_day"] = pd.to_datetime(out["target_day"])
    return out
```

<div dir="rtl">

مثال کوچک از حلقه‌ی `walk_forward`: زوجی که در روزهای 1، 8، 16، 23، 30 و 37 نظر داده، این فاصله‌ها را دارد:

</div>

```text
gaps = [7, 8, 7, 7, 7]
```

<div dir="rtl">

اولین پیش‌بینی (`i = 3`) فقط از سه فاصله‌ی اول استفاده می‌کند و فاصله‌ی چهارم را می‌سنجد:

</div>

```text
history = gaps[:3] = [7, 8, 7]
target  = gaps[3]  = 7
```

<div dir="rtl">

پیش‌بینی بعدی با چهار فاصله‌ی قبلی ساخته می‌شود. به همین دلیل زوجی که کمتر از `min_past_gaps + 2 = 5` «روز نظر» (روزی که دست‌کم یک نظر دارد) داشته باشد اصلاً وارد حلقه نمی‌شود. همین شرط را `groupby(keys)["day"].transform("size")` اعمال می‌کند: `transform` نتیجه‌ی هر گروه (اینجا اندازه‌ی گروه) را به همه‌ی ردیف‌های همان گروه برمی‌گرداند، پس می‌شود با آن ردیف‌ها را فیلتر کرد. `predict_gap` همان منطق تلورانس را دارد که در `cadence_stats` دیدی. فقط شرط `MIN_PERIOD_DAYS = 5` را ندارد: اینجا هر فاصله را می‌سنجیم، حتی اگر دوره‌ی پیش‌بینی‌شده کمتر از 5 روز باشد. `walk_forward` خودش ردیف‌ها را بر اساس `day` مرتب می‌کند، چون `np.diff` فقط روی روزهای مرتب معنا دارد. `.astype("datetime64[D]")` تاریخ‌ها را به نوع «روز» در numpy تبدیل می‌کند، تا `np.diff` فاصله را بر حسب روز بدهد.

</div>

```python
"""Chapter 06 - repeat reviews of the same customer on the same vendor (SnappFood), walk-forward.

A review is a proxy for an order: only customers who wrote a review appear. For every pair
(customer, vendor) with enough history we predict "how many days until the next review" from
the gaps seen so far, and score it when the next review really arrives.

Run from the project root:  uv run python code/ch06_snapp_cadence.py
Dataset: SnappFood comments (Apache-2.0 per the dataset card), see the data box in the chapter.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import snapp_common  # noqa: E402
from ch06_walkforward import walk_forward  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")

TOL_DAYS = 7              # one yardstick for all methods: |predicted gap - real gap| <= 7 days
MIN_PAST_GAPS = 3         # we refuse to guess with fewer past gaps (4 review days)
DEV_START = pd.Timestamp("2023-04-01")   # targets in [DEV_START, TEST_START) pick the gate threshold
TEST_START = pd.Timestamp("2024-04-01")  # targets from here on are the final exam

# ---- 1. load, clean, privacy ------------------------------------------------------------
raw = snapp_common.load_reviews()  # customer id is already a keyed hash here
print(f"reviews: {len(raw):,}   range: {raw.created.min().date()} .. {raw.created.max().date()}")
bad_time = raw.created.isna().sum()
no_customer = (raw.cust == 0).sum()
print(f"rows without a valid timestamp: {bad_time}   rows without a customer id: {no_customer}")
df = raw[raw.created.notna() & (raw.cust != 0)].copy()
df["day"] = df.created.dt.normalize()

# two reviews of the same pair on the same day are one "event day" (a zero gap breaks the median)
before = len(df)
events = df.drop_duplicates(["cust", "vendor", "day"])[["cust", "vendor", "day"]].sort_values("day")
print(f"same-day duplicates collapsed: {before - len(events):,}")
per_pair = events.groupby(["cust", "vendor"]).size()
print("review days per (customer, vendor) pair:")
print(per_pair.clip(upper=6).value_counts().sort_index().rename({6: "6+"}).to_string())
print(f"pairs with >= {MIN_PAST_GAPS + 2} review days (usable): {(per_pair >= MIN_PAST_GAPS + 2).sum():,}")


# ---- 2. walk-forward: predict every gap from the gaps before it (see ch06_walkforward.py) ----
wf = walk_forward(events, ["cust", "vendor"], MIN_PAST_GAPS)
dev = wf[(wf.target_day >= DEV_START) & (wf.target_day < TEST_START)]
test = wf[wf.target_day >= TEST_START]
history = wf[wf.target_day < DEV_START]
print(f"\nwalk-forward predictions: history={len(history):,}  dev={len(dev):,}  test={len(test):,}")

# baseline that needs no per-pair history: the global median gap of the past
global_gap = float(history.gap.median())
print(f"global median gap in the past: {global_gap:.0f} days")


def score(frame: pd.DataFrame, pred) -> tuple[float, float]:
    err = (frame.gap - pred).abs()
    return float(err.median()), float((err <= TOL_DAYS).mean())


print("\nTEST period (median absolute error in days, hit rate within +-7 days):")
for name, pred in [("global median gap", global_gap), ("previous gap", test.prev_gap),
                   ("pair median gap", test.pair_median)]:
    med_err, hit = score(test, pred)
    print(f"  {name:<18} median |error| = {med_err:5.1f}   hit rate = {hit:.3f}")

# ---- 3. does the regularity score (the gate) carry real signal? ---------------------------
print("\nTEST: pair-median method, by share of on-time past gaps:")
bins = pd.cut(test.share, [-0.01, 0.2, 0.4, 0.6, 0.8, 1.0])
for interval, sub in test.groupby(bins, observed=True):
    med_err, hit = score(sub, sub.pair_median)
    hit_global = score(sub, global_gap)[1]
    print(f"  share {str(interval):<12} n={len(sub):>5}  median |error| = {med_err:5.1f}  hit rate = {hit:.3f}"
          f"   (global gap: {hit_global:.3f})")

# ---- 4. choose the gate threshold on DEV only, then look at TEST once -----------------------
target_hit = 0.5
chosen = None
for thr in np.arange(0.3, 1.001, 0.05):
    sub = dev[dev.share >= thr]
    if len(sub) >= 200 and score(sub, sub.pair_median)[1] >= target_hit:
        chosen = round(float(thr), 2)
        break
print(f"\nthreshold chosen on dev (first share with hit rate >= {target_hit} and n >= 200): {chosen}")
if chosen is not None:
    d_sub = dev[dev.share >= chosen]
    t_sub = test[test.share >= chosen]
    print(f"  dev : accepted {len(d_sub) / len(dev):.1%}  hit rate {score(d_sub, d_sub.pair_median)[1]:.3f}")
    print(f"  test: accepted {len(t_sub) / len(test):.1%}  hit rate {score(t_sub, t_sub.pair_median)[1]:.3f}"
          f"   median |error| {score(t_sub, t_sub.pair_median)[0]:.1f} days")
    print(f"  test, rejected: hit rate {score(test[test.share < chosen], test[test.share < chosen].pair_median)[1]:.3f}")
```

<div dir="rtl">

دو نکته‌ی کد:

- خط `sys.path.insert(...)` فقط به پایتون می‌گوید فایل‌های کنار همین اسکریپت (مثل `snapp_common.py` و `ch06_walkforward.py`) را هم import کند.
- `pd.cut(test.share, [...])` مقدارهای پیوسته‌ی `share` را در بازه‌هایی مثل `(0.2, 0.4]` می‌ریزد تا بتوانیم برای هر بازه جدا hit rate بگیریم (همان کاری که در فصل 5 دیدی).

اجرای اول چند دقیقه طول می‌کشد، چون فایل 476 مگابایتی تکه‌تکه خوانده می‌شود و یک نسخه‌ی کوچک ([parquet](12-glossary.md#term-parquet)، فرمت فشرده و سریع برای جدول) کنارش ذخیره می‌شود؛ اجراهای بعدی از همان نسخه می‌خوانند و سریع‌اند.

خروجی واقعی:

</div>

```text
reviews: 1,290,549   range: 2015-10-17 .. 2025-01-08
rows without a valid timestamp: 2   rows without a customer id: 2
same-day duplicates collapsed: 3,978
review days per (customer, vendor) pair:
1     775528
2      96624
3      30657
4      13457
5       7011
6+     13909
pairs with >= 5 review days (usable): 20,920

walk-forward predictions: history=32,782  dev=24,768  test=30,763
global median gap in the past: 19 days

TEST period (median absolute error in days, hit rate within +-7 days):
  global median gap  median |error| =  16.0   hit rate = 0.190
  previous gap       median |error| =  22.0   hit rate = 0.296
  pair median gap    median |error| =  18.0   hit rate = 0.313

TEST: pair-median method, by share of on-time past gaps:
  share (-0.01, 0.2] n= 8661  median |error| =  24.0  hit rate = 0.217   (global gap: 0.200)
  share (0.2, 0.4]   n=12417  median |error| =  20.5  hit rate = 0.278   (global gap: 0.198)
  share (0.4, 0.6]   n= 4444  median |error| =  14.0  hit rate = 0.372   (global gap: 0.204)
  share (0.6, 0.8]   n= 4171  median |error| =  11.0  hit rate = 0.437   (global gap: 0.160)
  share (0.8, 1.0]   n= 1070  median |error| =   2.0  hit rate = 0.766   (global gap: 0.093)

threshold chosen on dev (first share with hit rate >= 0.5 and n >= 200): 0.7
  dev : accepted 7.2%  hit rate 0.619
  test: accepted 8.0%  hit rate 0.675   median |error| 3.0 days
  test, rejected: hit rate 0.281
```

<div dir="rtl">

### این اعداد چه می‌گویند؟

1. **داده تمیز نیست، ولی خرابی‌ها کوچک‌اند.** دو ردیف زمان نامعتبر و دو ردیف بدون مشتری حذف شدند. 3,978 نظرِ تکراریِ همان روز برای همان زوج به یک «روز رویداد» تبدیل شد؛ بدون این کار فاصله‌ی صفر پیدا می‌شود و median را خراب می‌کند. اکثر زوج‌ها (775,528 زوج) فقط یک نظر دارند و برای ما بی‌فایده‌اند. فقط 20,920 زوج دست‌کم 5 روز نظر دارند.
2. **baseline سراسری و فاصله‌ی قبلی:** عدد ثابتِ 19 روز فقط 19٪ پیش‌بینی‌ها را در `±7` روز درست می‌گوید. «فاصله‌ی قبلی» 29.6٪ و median فاصله‌های خودِ زوج 31.3٪ را درست می‌گوید.
3. **یک تناقض ظاهری و درس آن:** median خطای مطلق «عدد ثابت» (16 روز) از «median خود زوج» (18 روز) کمتر است، ولی hit rate برعکس است. دلیلش این است که این دو معیار چیز متفاوتی می‌سنجند: مثلاً اگر خطاهای روش اول `[1, 2, 20, 25, 30]` باشد (میانه=20، ولی 2 تا از 5 تا زیر 7 روز) و خطاهای روش دوم `[14, 15, 16, 17, 18]` (میانه=16، ولی هیچ‌کدام زیر 7 روز نیست)، روش اول در hit rate برنده است و روش دوم در میانه. برای زوج‌های نامنظم، عدد سراسری کم‌خطرتر است؛ ولی برای زوج‌های منظم، median خود زوج دقیق‌تر است. هیچ‌کدام از دو معیار به‌تنهایی کافی نیست؛ به همین دلیل به gate نیاز داریم.
4. **امتیاز منظم‌بودن واقعاً سیگنال دارد.** هرچه `share` بالاتر باشد، hit rate هم بالاتر است: از 0.22 (سهم تا 0.2) تا 0.77 (سهم بالای 0.8). برای همان بالاترین سطل، baseline سراسری فقط 0.09 بود. یعنی روی داده‌ی واقعی، آشکارساز چیزی می‌داند که baseline نمی‌داند. ([سطل](12-glossary.md#term-bucket) آخر، یعنی آخرین بازه‌ی `share`، 1,070 پیش‌بینی دارد؛ به‌اندازه‌ی کافی بزرگ است. نماد `(0.8, 1.0]` یعنی «بیشتر از 0.8 و حداکثر 1».)
5. **آستانه را روی [dev](12-glossary.md#term-dev) انتخاب کردیم، نه روی test.** اولین آستانه‌ای که روی dev به hit rate ‏0.5 می‌رسد (با دست‌کم 200 پیش‌بینی، تا سطل کوچک نویز نباشد)، 0.7 بود. خودِ 0.5 و 200 انتخاب ماست؛ در محصول، هدف کسب‌وکار (چقدر دقت لازم است) آن‌ها را تعیین می‌کند. روی dev، 7.2٪ پیش‌بینی‌ها پذیرفته شدند، با hit rate ‏0.62. روی test، 8.0٪ پذیرفته شدند و hit rate ‏0.675 شد، با median خطای 3 روز. پیش‌بینی‌های ردشده فقط hit rate ‏0.28 داشتند. یعنی gate کار کرد و روی داده‌ی نادیده هم تعمیم پیدا کرد.

> **جمع‌بندی صادقانه:** فقط حدود 8٪ پیش‌بینی‌ها «قابل اعتماد» هستند. برای 92٪ بقیه بهتر است به کاربر نگوییم «نوبت بعدی‌ات فلان روز است»؛ فقط یک حدس کلی نشان بدهیم یا چیزی نشان ندهیم.

</div>


<div dir="rtl">

<a id="sec-5"></a>

## داده‌ی دوم (انگلیسی): خریدهای تکراری در Online Retail II

### سؤال را برعکس می‌کنیم

در بخش قبل پرسیدیم «اگر نظر بعدی بیاید، کِی می‌آید؟». حالا سؤال دیگری می‌پرسیم که در محصول هم رایج است: **«در 60 روز آینده، آیا این مشتری این کالا را دوباره می‌خرد؟ و اگر بله، در تاریخ پیش‌بینی‌شده؟»** این بار از **[cutoff](12-glossary.md#term-cutoff)** استفاده می‌کنیم: یک تاریخ ثابت را «امروز» فرض می‌کنیم، فقط داده‌ی قبل از آن را می‌بینیم و بعد آینده را با واقعیت مقایسه می‌کنیم.

مجموعه‌داده‌ی **UCI Online Retail II** تراکنش‌های یک فروشگاه آنلاین هدایای بریتانیایی است (از 1 دسامبر 2009 تا 9 دسامبر 2011، حدود 1.067 میلیون ردیف). طبق توضیح خود UCI، بسیاری از مشتری‌ها عمده‌فروش‌اند. مجوز آن **CC BY 4.0** است.

فایل یک Excel حدود 45 مگابایتی است. **اجرای اول حدود 2 تا 3 دقیقه** برای خواندن Excel با `openpyxl` طول می‌کشد؛ بعد یک [CSV](12-glossary.md#term-csv) تمیز کنار داده ذخیره می‌شود و اجراهای بعدی چند ثانیه‌ای می‌شوند.

پاک‌سازی:

- ردیف‌های بدون `Customer ID` حذف می‌شوند.
- فاکتورهای شروع‌شده با `C` (برگشتی یا لغو) حذف می‌شوند.
- فقط `Quantity > 0` و `Price > 0` می‌ماند.
- فقط کالاهای واقعی نگه داشته می‌شوند (کد کالا با 5 رقم شروع شود، چون کدهایی مثل `POST` هزینه‌ی ارسال‌اند).

بعد هر زوج (مشتری، محصول) را در سطح **روز** جمع می‌کنیم. ستون `InvoiceDate` ساعت و دقیقه دارد و منطقه‌ی زمانی ندارد؛ با `.dt.normalize()` (ساعت را به نیمه‌شب می‌برد) فقط روز می‌ماند. پس چند فاکتورِ همان روز یک «روز خرید» حساب می‌شوند و ساعت فاکتور روی فاصله‌ها اثری ندارد.

**ارزیابی:**

1. زوج‌هایی را انتخاب می‌کنیم که تا `2011-06-30` دست‌کم 5 روز خرید داشته‌اند و median فاصله‌هایشان دست‌کم 5 روز است (همان دو قاعده‌ی `MIN_EVENTS` و `MIN_PERIOD_DAYS` در `cadence_stats`).
2. تاریخ بعدی را این‌طور می‌گیریم: `last_purchase + median(gaps)`، یعنی آخرین خرید به‌اضافه‌ی median فاصله‌ها.
3. فقط زوج‌هایی را می‌شماریم که تاریخ پیش‌بینی‌شده‌شان در 60 روز بعد از cutoff می‌افتد.
4. «Hit» یعنی اولین خرید واقعی بعد از cutoff حداکثر 7 روز با تاریخ پیش‌بینی‌شده فاصله دارد.

برای انصاف، همه‌ی روش‌ها با همین یک معیار سنجیده می‌شوند و **تاریخ پیش‌بینی برای همه یکسان است**؛ تفاوت فقط در این است که آشکارساز بعضی زوج‌ها را «قابل اعتماد» اعلام می‌کند.

> مقایسه‌ی [pandas](12-glossary.md#term-pandas) و [polars](12-glossary.md#term-polars): برای محاسبه‌ی «فاصله‌ی بین دو خرید متوالی هر زوج»، در pandas از `groupby(...)["day"].diff()` و در polars از `pl.col("day").diff().over([...])` استفاده می‌کنیم (`over` یک **window function** است: برخلاف `groupby().mean()` که همه‌ی ردیف‌های یک مشتری را در یک ردیف جمع می‌کند، اینجا تعداد ردیف‌ها کم نمی‌شود؛ فقط جلوی هر خرید، فاصله‌اش تا خرید قبلی همان مشتری نوشته می‌شود). کد زیر هر دو را اجرا می‌کند و مجموع فاصله‌ها را مقایسه می‌کند تا معلوم شود معادل‌اند.

</div>

```python
"""Chapter 06 - recurring purchases in UCI Online Retail II, evaluated on a held-out period.

Run from the project root:  uv run python code/ch06_retail_cadence.py
The first run parses a 45 MB Excel file (about 2-3 minutes) and caches a CSV next to it.
Dataset: UCI "Online Retail II" (CC BY 4.0), a UK online gift-ware wholesaler, 2009-2011.
"""
from __future__ import annotations

from datetime import date, timedelta

import numpy as np
import pandas as pd
import polars as pl

from ch06_cadence import cadence_stats
from common import dataset_dir

FOLDER = dataset_dir("online-retail-ii")  # data/online-retail-ii/ (downloaded + SHA-256 checked)
CACHE = FOLDER / "events_clean.csv"
CUTOFF = pd.Timestamp("2011-06-30")  # we "stand" here and look only at the past
HORIZON_DAYS = 60                    # predictions whose date falls in the next 60 days are scored


def load_events() -> pd.DataFrame:
    """One row per (customer, product, day) with the total quantity bought that day."""
    if CACHE.exists():
        return pd.read_csv(CACHE, parse_dates=["day"])
    xlsx = FOLDER / "online_retail_II.xlsx"
    sheets = pd.read_excel(xlsx, sheet_name=None, engine="openpyxl", dtype={"Invoice": str, "StockCode": str})
    df = pd.concat(sheets.values(), ignore_index=True)
    df = df.dropna(subset=["Customer ID"])
    df = df[~df["Invoice"].str.startswith("C")]               # cancellations / returns
    df = df[(df["Quantity"] > 0) & (df["Price"] > 0)]
    df = df[df["StockCode"].str.match(r"^\d{5}")]             # real products (drop POST, M, DOT...)
    df["customer"] = df["Customer ID"].astype(int)
    df["day"] = df["InvoiceDate"].dt.normalize()
    ev = (
        df.groupby(["customer", "StockCode", "day"], as_index=False)["Quantity"].sum()
        .rename(columns={"StockCode": "product", "Quantity": "qty"})
    )
    ev.to_csv(CACHE, index=False)
    return ev


events = load_events()
print(f"events (customer x product x day): {len(events):,}   "
      f"customers: {events.customer.nunique():,}   products: {events['product'].nunique():,}")
print(f"date range: {events.day.min().date()} .. {events.day.max().date()}")

# Optional detour: the same 'gap between purchases' computation in polars, to show both give
# the same numbers (polars 2.x: group_by + diff over a sorted column).
pl_gaps = (
    pl.from_pandas(events)
    .sort(["customer", "product", "day"])
    .with_columns((pl.col("day").diff().over(["customer", "product"]).dt.total_days()).alias("gap"))
    .drop_nulls("gap")["gap"]
    .sum()
)
pd_ev = events.sort_values(["customer", "product", "day"])
pd_gaps = pd_ev.groupby(["customer", "product"])["day"].diff().dt.days.dropna().sum()
print(f"sum of all gaps: polars={pl_gaps:.0f} pandas={pd_gaps:.0f} equal={int(pl_gaps) == int(pd_gaps)}")

# ---- Detect on the past only ------------------------------------------------------
past = events[events.day <= CUTOFF]
future = events[events.day > CUTOFF]
first_after = future.groupby(["customer", "product"])["day"].min()
qty_after = future.sort_values("day").groupby(["customer", "product"])["qty"].first()

EVAL_TOL = 7  # days: one fixed yardstick for every method, so comparisons are fair

rows = []
for (cust, prod), g in past.groupby(["customer", "product"]):
    days = [d.date() for d in g["day"]]
    c = cadence_stats(days)  # None if < 5 events or median gap < 5 days
    if c is None:
        continue
    last = max(days)
    rows.append(
        {
            "customer": cust, "product": prod, "n_events": c.n_events,
            "has_cadence": c.share_on_time >= 0.6,
            "label": c.label, "period": c.period_days, "share": c.share_on_time,
            "confidence": c.confidence,
            # the date prediction is identical for gated and ungated pairs:
            "pred_date": pd.Timestamp(c.next_date(last)),
            "typ_qty": float(g["qty"].median()),
            "last_qty": float(g.sort_values("day")["qty"].iloc[-1]),
        }
    )
pairs = pd.DataFrame(rows)
print(f"\npairs with >= 5 purchase days and median gap >= 5d before the cutoff: {len(pairs):,}")
print(f"  accepted as recurring (share on time >= 0.6): {pairs.has_cadence.sum():,} ({pairs.has_cadence.mean():.1%})")
print("  labels:", pairs[pairs.has_cadence].label.value_counts().head(6).to_dict())

# ---- Score: only pairs whose predicted date falls inside the evaluation horizon ----
end = CUTOFF + timedelta(days=HORIZON_DAYS)
scored = pairs[pairs.pred_date.between(CUTOFF + timedelta(days=1), end)].copy()
key = list(zip(scored["customer"], scored["product"]))
scored["actual_date"] = [first_after.get(k, pd.NaT) for k in key]
scored["actual_qty"] = [qty_after.get(k, np.nan) for k in key]
scored["err_days"] = (scored.actual_date - scored.pred_date).dt.days
scored["hit"] = scored.err_days.abs() <= EVAL_TOL  # NaN (no purchase yet) compares False

print(f"\nscored pairs (predicted date in the next {HORIZON_DAYS} days): {len(scored):,}")
groups = [
    ("ungated: every pair", scored),
    ("gated: detector said 'recurring'", scored[scored.has_cadence]),
    ("rejected by the detector", scored[~scored.has_cadence]),
]
for name, sub in groups:
    print(f"  {name:<36} n={len(sub):>5}  hit rate (+-{EVAL_TOL}d)={sub.hit.mean():.3f}  "
          f"bought at all={sub.actual_date.notna().mean():.3f}")

print("\nhit rate by share of on-time gaps (the detector's evidence):")
print(scored.groupby(pd.cut(scored.share, [-0.01, 0.2, 0.4, 0.6, 0.8, 1.0]), observed=True)
      .agg(n=("hit", "size"), hit_rate=("hit", "mean")).round(3))
print("hit rate by number of past purchase days:")
print(scored.groupby(pd.cut(scored.n_events, [4, 5, 6, 8, 12, 1000]), observed=True)
      .agg(n=("hit", "size"), hit_rate=("hit", "mean")).round(3))
print("hit rate by median gap (days):")
print(scored.groupby(pd.cut(scored.period, [0, 10, 20, 40, 80, 1000]), observed=True)
      .agg(n=("hit", "size"), hit_rate=("hit", "mean")).round(3))

# Quantity, scored on pairs that did buy in the window: is the typical quantity within 25%?
q = scored[scored.actual_qty.notna()]
within = lambda pred: float(((q.actual_qty - pred).abs() <= 0.25 * q.actual_qty).mean())
print(f"\nquantity (n={len(q)} pairs that bought): within 25% of actual -> "
      f"median-of-history {within(q.typ_qty):.3f}  last-value {within(q.last_qty):.3f}")
```

<div dir="rtl">

خروجی واقعی:

</div>

```text
events (customer x product x day): 759,501   customers: 5,852   products: 4,619
date range: 2009-12-01 .. 2011-12-09
sum of all gaps: polars=27895135 pandas=27895135 equal=True

pairs with >= 5 purchase days and median gap >= 5d before the cutoff: 11,999
  accepted as recurring (share on time >= 0.6): 1,806 (15.1%)
  labels: {'quarterly': 316, 'monthly': 150, 'weekly': 66, 'every 56 days': 46, 'biweekly': 43, 'every 42 days': 41}

scored pairs (predicted date in the next 60 days): 3,773
  ungated: every pair                  n= 3773  hit rate (+-7d)=0.153  bought at all=0.752
  gated: detector said 'recurring'     n=  522  hit rate (+-7d)=0.113  bought at all=0.747
  rejected by the detector             n= 3251  hit rate (+-7d)=0.159  bought at all=0.753

hit rate by share of on-time gaps (the detector's evidence):
                 n  hit_rate
share                       
(-0.01, 0.2]  1067     0.121
(0.2, 0.4]    1207     0.181
(0.4, 0.6]    1156     0.169
(0.6, 0.8]     306     0.105
(0.8, 1.0]      37     0.054
hit rate by number of past purchase days:
               n  hit_rate
n_events                  
(4, 5]      1062     0.100
(5, 6]       737     0.111
(6, 8]       871     0.147
(8, 12]      699     0.203
(12, 1000]   404     0.295
hit rate by median gap (days):
               n  hit_rate
period                    
(0, 10]       54     0.556
(10, 20]     221     0.308
(20, 40]     912     0.207
(40, 80]    1868     0.130
(80, 1000]   718     0.065

quantity (n=2839 pairs that bought): within 25% of actual -> median-of-history 0.561  last-value 0.555
```

<div dir="rtl">

### نتیجه‌ی این بخش: یک نتیجه‌ی منفی (و چرا ارزشمند است)

1. **gate کمکی نکرد.** از 11,999 زوج، 1,806 زوج (15.1٪) «منظم» تشخیص داده شدند. در بین 3,773 زوجی که ارزیابی شدند، hit rate همه‌ی زوج‌ها 0.153 بود؛ برای زوج‌های **تأییدشده** 0.113 (522 زوج) و برای **ردشده‌ها** 0.159. یعنی [برچسب](12-glossary.md#term-label) «منظم» حتی کمی بدتر از «نامنظم» بود.
2. **امتیاز منظم‌بودن (`share`) سیگنال نداشت:** hit rate با آن به‌طور یکنواخت بالا نمی‌رود (از 0.121 به 0.181 می‌رسد، بعد پایین می‌آید) و در بالاترین سطل (0.8 تا 1) به 0.054 می‌رسد (فقط 37 زوج). ولی دو چیز دیگر سیگنال دارند: با **تعداد روزهای خرید قبلی** به‌شدت بالا می‌رود (0.100 با 5 روز تا 0.295 با بیش از 12 روز)، و با **کوتاه بودن دوره** هم (0.556 برای دوره‌های حداکثر 10 روز، تا 0.065 برای بیش از 80 روز).
3. فرضیه‌ی ما (اثبات‌نشده): با 5 یا 6 رویداد، `share` بالا اغلب اتفاقی است (در شبیه‌سازی هم حدود 5٪ سری‌های تصادفی پذیرفته می‌شدند) و رفتار عمده‌فروش‌ها واقعاً «سفارش دوره‌ای دقیق» نیست، بلکه سفارش‌های موردی است. برای آزمودن این فرضیه به داده‌ی بیشتر یا بازه‌ی دیگری نیاز داریم.
4. **مقدار (quantity):** پیش‌بینی «median مقدارهای قبلی» و «آخرین مقدار» تقریباً مثل هم‌اند (0.561 در برابر 0.555 از زوج‌هایی که خریدند، در محدوده‌ی `±25٪` خطا).
5. 75٪ زوج‌ها تا 9 دسامبر 2011 دوباره خریدند (`bought at all`)؛ پس مشکل در **زمان‌بندی** است، نه در اینکه بخرند یا نه.

<a id="sec-6"></a>

## چرا دو داده، دو نتیجه؟

</div>

![مقایسه‌ی hit rate روی اسنپ‌فود (سیگنال واقعی) در برابر Online Retail II (بدون سیگنال)](figures/ch06_snapp_vs_retail.png)

<div dir="rtl">

روی اسنپ‌فود gate کار کرد و روی Online Retail نکرد. این تناقض نیست؛ دو آزمایش چند تفاوت دارند که دست‌کم بخشی از ماجرا را توضیح می‌دهند (اثر هر کدام را جداگانه آزمایش نکرده‌ایم، پس این‌ها فرضیه‌اند):

- **شکل سؤال فرق داشت.** در اسنپ‌فود فقط فاصله‌هایی را امتحان کردیم که اتفاق افتادند؛ در Online Retail هر زوجی را که «باید» می‌خرید امتحان کردیم، حتی اگر هرگز نخرد (25٪ نخریدند).
- **انتخاب آستانه فرق داشت.** در اسنپ‌فود آستانه را روی بخش `dev` جدا انتخاب کردیم و روی `test` نادیده سنجیدیم. در Online Retail همان آستانه‌ی 0.6 بخش شهود را بدون هیچ تنظیمی به کار بردیم.
- **ارزیابی با cutoff ثابت سوگیری انتخاب (selection bias) دارد.** فقط زوج‌هایی شمرده می‌شوند که تاریخ پیش‌بینی‌شده‌شان در 60 روز بعد از cutoff افتاده است؛ یعنی مشتری‌ای که قبلاً هر 10 روز خرید می‌کرد ولی دو ماه است دیگر نیامده، تاریخ پیش‌بینی‌شده‌اش مال قبل از cutoff بوده و اصلاً وارد این آزمون نمی‌شود. از طرف دیگر، فقط زوج‌هایی وارد می‌شوند که تا cutoff دست‌کم 5 روز خرید داشته‌اند، پس مشتری‌های تازه و کم‌خرید هم بیرون می‌مانند. پس عددها فقط برای همین زیرمجموعه‌اند و با یک cutoff دیگر ممکن است کمی عوض شوند.
- **ماهیت داده فرق داشت.** مشتری‌های یک رستوران احتمالاً عادت‌های منظم‌تری دارند؛ مشتری‌های عمده‌فروش بیشتر سفارش موردی می‌دهند.

**درس‌ها:**

- (الف) آشکارسازی که روی داده‌ی شبیه‌سازی‌شده عالی کار می‌کند ممکن است روی داده‌ی واقعی بی‌ارزش باشد؛ فقط ارزیابی روی آینده‌ی واقعی تصمیم می‌گیرد.
- (ب) قبل از فرستادن یک gate به محصول، باید نشان بدهی که نسبت به baseline بهبود واقعی (lift، یعنی چقدر بهتر از baseline) دارد؛ اینجا نداشت.
- (ج) نتیجه‌ی یک مجموعه‌داده را به مجموعه‌داده‌ی دیگر تعمیم نده و همیشه روی داده‌های خودت بسنج.

<a id="sec-7"></a>

## چطور درست ارزیابی کنیم

- **cutoff زمانی یا [walk-forward](12-glossary.md#term-walk-forward):** تشخیص با داده‌ی تا یک تاریخ، ارزیابی با رویدادهای بعد از آن. تقسیم تصادفی نشت اطلاعات از آینده است.
- **یک معیار برای همه‌ی روش‌ها** و **baseline** (اینجا: عدد ثابت سراسری و فاصله‌ی قبلی).
- **سطل‌بندی hit rate بر اساس امتیاز** (مثل جدول `share`) تا ببینی امتیاز اصلاً سیگنال دارد یا نه. اگر امتیاز بالاتر hit بیشتری نمی‌دهد، آن را به کاربر نشان نده.
- **انتخاب آستانه روی بخش جدا (dev)** و سنجش یک‌باره روی test.
- **حجم نمونه:** سطل‌های کوچک (مثل 37 زوج) پر از نویزند.
- **شبیه‌سازی** برای آزمودن درستیِ منطق، **داده‌ی واقعی** برای آزمودن ارزش.

<a id="sec-8"></a>

## اشتباهات رایج

- یکی نکردن رویدادهای هم‌روز (دو نظر در یک روز یعنی فاصله‌ی صفر که median را خراب می‌کند). ما هم‌روزها را یکی می‌کنیم.
- استفاده از دوره‌ی ثابت `30` برای «ماهانه» (فاصله‌ی واقعی 28 تا 31 روز است؛ برای ماهانه‌ی تقویمی باید «همان روز ماه» مدل شود).
- نگرفتن تلورانس از خودِ داده.
- پذیرفتن سری با 3 رویداد («هر دو فاصله یکسان بودند» شانس است).
- ادعای «دقت 90٪» بدون اینکه بدانی baseline چند بود.
- فراموش کردن اینکه رویداد بعدی ممکن است اصلاً رخ ندهد (مثلاً مشتری رفته است). کنار تاریخ باید «احتمال رخ‌دادن» هم داشته باشیم.
- چاپ یا ذخیره‌ی شناسه‌ی واقعی مشتری. اول هش کن، بعد کار کن.

<a id="sec-9"></a>

## تمرین‌ها

**تمرین 1.** آشکارساز را طوری تغییر بده که فاصله‌ی نزدیک به `2 × period` را هم «سر وقت» بداند (یک رویداد جاافتاده). روی سری‌های منظم با 25٪ رویداد جاافتاده (دوره‌ی 14 روز، لرزش 1.5 روز، 10 رویداد؛ سری تصادفی هم با میانگین فاصله‌ی 14 روز، با `regular_series` و `random_series` از کد 2)، recall و false accept را با نسخه‌ی اصلی مقایسه کن.

<details>
<summary>راه‌حل</summary>

در `code/ch06_exercises.py` (اجرا: `uv run python code/ch06_exercises.py`؛ کد این فایل را در متن نیاورده‌ایم) تابع `detect_with_skips` شرط «سر وقت» را به `|gap - period| <= tol` یا `|gap - 2*period| <= tol` تغییر می‌دهد. نتیجه (از خروجی انتهای فصل): recall از 60.2٪ به 81.0٪ می‌رسد، **ولی false accept هم از 2.6٪ به 9.8٪ می‌رسد.** هر تغییری که آشکارساز را «بخشنده‌تر» کند، دقت را قربانی می‌کند؛ این مصالحه را باید با هزینه‌ی هر نوع خطا سنجید.

</details>

**تمرین 2.** آستانه‌ی `min_share` را بین 0.5 و 0.9 تغییر بده (دوره‌ی 30 روز، لرزش 2 روز، 10٪ رویداد جاافتاده، 8 رویداد) و recall و false accept را گزارش کن. کدام مقدار را انتخاب می‌کنی؟

<details>
<summary>راه‌حل</summary>

نتیجه (به‌صورت recall و false accept):

- با 0.5: 99.4٪ و 12.6٪.
- با 0.6: 85.2٪ و 2.6٪.
- با 0.7: 85.4٪ و 1.6٪.
- با 0.8: 57.2٪ و 0.2٪.
- با 0.9: 22.8٪ و 0.0٪.

بین 0.6 و 0.7 تقریباً recall عوض نمی‌شود ولی false accept کمتر می‌شود؛ پس 0.7 در این تنظیم مصالحه‌ی خوبی به نظر می‌رسد. اما این نتیجه روی شبیه‌سازی است؛ آستانه‌ی نهایی را باید روی یک مجموعه‌ی جدا از داده‌ی واقعی خودت انتخاب کنی، همان‌طور که در اسنپ‌فود کردیم.

</details>

**تمرین 3 (مفهومی).** چرا در این فصل تقسیم تصادفی train/test به‌کار نبردیم؟

<details>
<summary>راه‌حل</summary>

چون پیش‌بینی ما رو به آینده است. در تقسیم تصادفی، رویدادهای «بعدیِ» یک زوج می‌توانند در مجموعه‌ی آموزش (و تشخیص دوره) باشند و عملاً آینده را دیده‌ایم (نشت زمانی). cutoff زمانی و walk-forward شرایط واقعی را شبیه‌سازی می‌کنند: در تاریخ T فقط چیزی در دست است که تا T رخ داده باشد.

</details>

**تمرین 4 (داده‌ی فارسی).** در اسنپ‌فود، حداقل تعداد فاصله‌های گذشته (`MIN_PAST_GAPS`) را 2، 3 و 5 بگذار. تعداد پیش‌بینی‌ها، hit rate کلی و عملکرد gate چه می‌شود؟

<details>
<summary>راه‌حل</summary>

اسکریپت `code/ch06_exercise_min_history.py` همین را اجرا می‌کند (خروجی انتهای فصل). gate با آستانه‌ی 0.7 در هر سه حالت کار می‌کند:

- با 2 فاصله: 40,823 پیش‌بینی و hit rate کلی 0.275. gate در این حالت 12.7٪ پیش‌بینی‌ها را با hit rate 0.465 می‌پذیرد.
- با 3 فاصله: 30,763 پیش‌بینی و hit rate کلی 0.313. gate 8.0٪ را با 0.675 می‌پذیرد.
- با 5 فاصله: فقط 19,919 پیش‌بینی، ولی hit rate کلی 0.363. gate 7.8٪ را با 0.781 می‌پذیرد.

مصالحه‌ی کلاسیک: هرچه تاریخچه‌ی بیشتری بخواهی، دقت بالاتر می‌رود ولی تعداد زوج‌هایی که پیش‌بینی می‌گیرند کمتر می‌شود.

</details>

</div>

<div dir="rtl">

خروجی تمرین‌های 1 و 2 (از `code/ch06_exercises.py`):

</div>

```text

--- exercise 1 ---
regular series with 25% skipped events: plain accepts 60.2%, skip-aware accepts 81.0%
random series: plain false-accepts 2.6%, skip-aware 9.8%

--- exercise 2 ---
min_share=0.5: recall=99.4% false-accept=12.6%
min_share=0.6: recall=85.2% false-accept=2.6%
min_share=0.7: recall=85.4% false-accept=1.6%
min_share=0.8: recall=57.2% false-accept=0.2%
min_share=0.9: recall=22.8% false-accept=0.0%
```

<div dir="rtl">

خروجی تمرین 4 (از `code/ch06_exercise_min_history.py`):

</div>

```text
min past gaps=2: test predictions= 40823  hit rate=0.275  gate (share >= 0.7) accepts 12.7%, hit rate 0.465
min past gaps=3: test predictions= 30763  hit rate=0.313  gate (share >= 0.7) accepts 8.0%, hit rate 0.675
min past gaps=5: test predictions= 19919  hit rate=0.363  gate (share >= 0.7) accepts 7.8%, hit rate 0.781
```

<div dir="rtl">

<a id="sec-10"></a>

## منابع

- scipy، `median_abs_deviation` (پارامتر `scale="normal"`): <https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.median_abs_deviation.html>
- polars، `Expr.over`: <https://docs.pola.rs/api/python/stable/reference/expressions/api/polars.Expr.over.html>
- polars، `Expr.diff`: <https://docs.pola.rs/api/python/stable/reference/expressions/api/polars.Expr.diff.html>
- pandas، `Series.diff`: <https://pandas.pydata.org/docs/reference/api/pandas.Series.diff.html>
- pandas، `DataFrame.groupby`: <https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.groupby.html>
- pandas، `util.hash_array` (هش کلیددار برای pseudonymization): <https://pandas.pydata.org/docs/reference/api/pandas.util.hash_array.html>
- pandas، `read_csv` (پارامتر `usecols` و `chunksize`): <https://pandas.pydata.org/docs/reference/api/pandas.read_csv.html>
- داده‌ی اسنپ‌فود (Apache-2.0 طبق کارت مجموعه): <https://huggingface.co/datasets/fibonacciai/SnappFood-comments-vendors>
- داده‌ی Online Retail II: Chen, D. (2019). UCI (CC BY 4.0): <https://doi.org/10.24432/C5CG6D>

</div>

<div dir="rtl">

## جمع‌بندی و قدم بعد

در این فصل یک آشکارساز سبک برای رویدادهای تکرارشونده ساختیم و مهم‌ترین درسش را روی دو داده‌ی واقعی دیدیم: روشی که در شبیه‌سازی و روی یک داده (اسنپ‌فود) خوب جواب می‌دهد، ممکن است روی داده‌ی دیگر (Online Retail II) هیچ سیگنالی نداشته باشد؛ پس دروازه‌ی «نه گفتن» (`abstain`) و آزمون روی آینده‌ی واقعی همیشه حرف آخر را می‌زند.

در [فصل 7: پیشنهاد سقف با quantile](07-quantile-suggestions.md) به‌جای پیش‌بینی «زمانِ تکرار»، یاد می‌گیریم چطور برای مقدارها (مصرف برق، آلودگی هوا) یک **سقف صادقانه** با صدک‌ها و `pinball loss` پیشنهاد بدهیم.

</div>

<!-- nav-footer -->
---

<div dir="rtl">

قبلی: [فصل 5: پیش‌بینی سری زمانی (Time-Series Forecasting)](05-forecasting.md) · [فهرست دوره](README.md) · بعدی: [فصل 7: پیشنهاد سقف و آستانه با quantile](07-quantile-suggestions.md)

<sub>[یادستان](https://yaadestan.com) — <bdi>https://yaadestan.com</bdi></sub>

</div>
<!-- /nav-footer -->

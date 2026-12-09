<div dir="rtl">

# فصل 7: پیشنهاد سقف و آستانه با quantile

> **هدف این فصل:** از تاریخچه‌ی یک اندازه‌گیری، یک «سطح هشدار» یا «بودجه‌ی پیشنهادی» بسازیم که تقریباً در درصد مشخصی از روزها (یا هفته‌ها) از آن عبور شود؛ عدد را گرد و قابل‌فهم کنیم؛ و روی دوره‌ی بعد از تاریخچه بسنجیم که واقعاً همین‌قدر عبور می‌شود یا نه.

**پیش‌نیاز:** [percentile و quantile](01-stats-ml-fundamentals.md#quantile)، [آمار robust](01-stats-ml-fundamentals.md#robust-statistics) و [seasonality (الگوی فصلی)](01-stats-ml-fundamentals.md#seasonality) در فصل 1.

</div>

<!-- data-box: tehran-pm25,household-power -->

<div dir="rtl">

**داده‌ها.** دانلود و بررسی [checksum](12-glossary.md#term-checksum) ([SHA-256](12-glossary.md#term-sha-256)) با یک دستور انجام می‌شود (اسکریپت‌ها خودشان هم در صورت نبودن داده آن را می‌گیرند). جزئیات هر مجموعه‌داده:

</div>

| `tehran-pm25` | Tehran hourly PM2.5 (Tehran-Airnow) (fa) |
|---|---|
| Source page | <https://huggingface.co/datasets/hsn79m/Tehran-Airnow> |
| Direct file URL | <https://huggingface.co/datasets/hsn79m/Tehran-Airnow/resolve/main/PM2.5_Tehran.xlsx> |
| Licence | Not stated (card is empty) - <https://huggingface.co/datasets/hsn79m/Tehran-Airnow> |
| Size | 24.0 MB download, 24.0 MB on disk |
| Command | `uv run python code/get_data.py tehran-pm25` |
| Manual download | save as `data/tehran-pm25/PM2.5_Tehran.xlsx` |
| Offline copy | none (the licence does not clearly allow redistribution, so the data is only downloaded) |

| `household-power` | Individual household electric power consumption (en) |
|---|---|
| Source page | <https://archive.ics.uci.edu/dataset/235/individual+household+electric+power+consumption> |
| Direct file URL | <https://archive.ics.uci.edu/static/public/235/individual+household+electric+power+consumption.zip> |
| Licence | CC BY 4.0 - <https://creativecommons.org/licenses/by/4.0/> |
| Size | 20.6 MB download, 133.0 MB on disk |
| Command | `uv run python code/get_data.py household-power` |
| Manual download | save as `data/household-power/individual+household+electric+power+consumption.zip`; then unzip it inside `data/household-power/` and delete the zip, so that these files exist: `household_power_consumption.txt` |
| Offline copy | none (the licence does not clearly allow redistribution, so the data is only downloaded) |

<div dir="rtl">

اگر دانلود خودکار جواب نداد (فیلتر، proxy، آفلاین)، فایل‌ها را با مرورگر از «Direct file URL» بگیر و دقیقاً در مسیر `data/<name>/` بگذار (اگر فایل zip است، آن را داخل همان پوشه باز کن)؛ بعد `uv run python code/get_data.py --verify` را اجرا کن تا هش فایل‌ها چک شود.

</div>

<!-- /data-box -->

<div dir="rtl">

<a id="why-quantile"></a>

## چرا quantile؟ (و چرا نه «میانگین + دو انحراف معیار»)

سؤال محصولی ساده است: «سقف معقول برای فردا چقدر باشد؟» این سقف می‌تواند سطح هشدار آلودگی هوا باشد، بودجه‌ی مصرف برق یا ظرفیت یک سرور. معمولاً سه چیز را با هم می‌خواهیم:

1. اغلب اوقات از آن عبور نشود (مثلاً در 90٪ روزها یا 80٪ هفته‌ها)؛
2. آن‌قدر گشاد نباشد که بی‌فایده شود؛
3. عدد گرد و قابل‌توضیح باشد («65 میکروگرم»، نه «63.214»).

**[Quantile](12-glossary.md#term-percentile)** دقیقاً همین را جواب می‌دهد. `P90` یعنی عددی که 90٪ مشاهده‌ها کمتر یا برابر آن بوده‌اند. فرمول «[میانگین](12-glossary.md#term-mean) + 2 [انحراف معیار](12-glossary.md#term-standard-deviation)» فرض می‌کند داده تقریباً نرمال (زنگوله‌ای و متقارن) است و یک نقطه‌ی پرت آن را خراب می‌کند. Quantile هیچ فرضی درباره‌ی شکل توزیع نمی‌کند.

</div>

![توزیع میانگین روزانه‌ی PM2.5 تهران با خط‌های P50 و P90](figures/ch07_pm25_quantiles.png)

<div dir="rtl">

نمودار بالا همه‌ی روزهای معتبر داده‌ی همین فصل است (روزهایی که دست‌کم 18 ساعتشان اندازه‌گیری شده). توزیع کج است: بیشتر روزها بین 20 تا 40 هستند ولی دنباله‌ای از روزهای خیلی آلوده تا بیش از 100 کشیده شده است. P50 وسط داده است و P90 مرزی است که 90٪ روزها زیر آن یا روی آن قرار دارند؛ عدد دقیقشان را کد `code/make_figures.py` از همین داده حساب می‌کند.

<a id="quantile-concepts"></a>

## چند مفهوم قبل از شروع

**Percentile و quantile** دو اسم برای یک چیزند: `P80` همان quantile با `q = 0.8` است و `P50` همان [median](12-glossary.md#term-median). مثال: ده عدد مصرف هفتگی داریم (هفته‌ی پنجم تعطیلات بود و خانه خالی). این‌ها را مرتب می‌کنیم و `P80` را حساب می‌کنیم:

</div>

```text
sorted: [ 4, 47, 48, 49, 50, 51, 52, 53, 54, 55 ]   (index 0..9)

P80 with the default method ("linear"):
  position = q * (n - 1) = 0.8 * 9 = 7.2
  between sorted[7] = 53 and sorted[8] = 54 -> 53 + 0.2 * (54 - 53) = 53.2
```

<div dir="rtl">

**روش درون‌یابی** (interpolation method): در مثال بالا `position` برابر 7.2 شد، یعنی بین دو عدد افتاد. باید از بین آن دو یک مقدار را انتخاب کنیم، و روش‌های مختلف این کار را متفاوت انجام می‌دهند. روی داده‌ی کم این تفاوت دیده می‌شود و روی داده‌ی زیاد تقریباً دیده نمی‌شود.

- در **[pandas](12-glossary.md#term-pandas)**: `Series.quantile(q, interpolation=...)` با پنج گزینه‌ی `linear` (پیش‌فرض)، `lower`، `higher`، `midpoint` و `nearest`.
- در **[numpy](12-glossary.md#term-numpy)**: `np.quantile(a, q, method=...)` گزینه‌های بیشتری دارد (پیش‌فرض همان `linear` است). ما در کد پایین چند روش معروف‌تر را امتحان می‌کنیم:

با همان ده عدد بالا (`position = 7.2`، همسایه‌ها `sorted[7] = 53` و `sorted[8] = 54`) هر روش این‌طور به یک عدد می‌رسد (روش `inverted_cdf` کوچک‌ترین عددی را برمی‌دارد که دست‌کم 80٪ داده‌ها کمتر یا مساوی آن باشند، و روش `weibull` فرض می‌کند در آینده ممکن است از کل نمونه‌ی فعلی هم عدد بزرگ‌تر یا کوچک‌تری ببینیم، پس بازه را با `n + 1` کمی بازتر می‌گیرد):

</div>

```text
method        how it picks                                          P80
linear        53 + 0.2 * (54 - 53)  (slide 20% of the way up)       53.2
lower         the lower neighbour                                    53.0
higher        the upper neighbour                                    54.0
nearest       the closer neighbour (7.2 is closer to 7 than to 8)    53.0
midpoint      (53 + 54) / 2                                          53.5
inverted_cdf  smallest value with at least 80% of data at or        53.0
              below it (8 of 10 values are <= 53, and 8/10 = 0.8)
weibull       position q * (n + 1) = 8.8 (counting from 1) ->        53.8
              53 + 0.8 * (54 - 53)
```

<div dir="rtl">

دامنه‌ی کل 53 تا 54 است، یعنی کمتر از 2٪ حول 53.2. روی 10 داده این تفاوت دیده می‌شود، ولی روی هزاران داده همسایه‌ها آن‌قدر به هم نزدیک‌اند که روش‌ها عملاً یک عدد می‌دهند. در کار واقعی دو قاعده کافی است:

- **پیش‌فرض `linear`** برای بیشتر کارها. عددی نرم می‌دهد و همه‌جا (numpy، pandas) همین است.
- **`higher` یا `inverted_cdf`** وقتی عدد باید حتماً یکی از مقدارهای واقعاً دیده‌شده باشد (مثلاً «بودجه برابر مصرف واقعی یک هفته»). `higher` محافظه‌کارانه‌تر است، چون هیچ‌وقت عددی کمتر از نتیجه‌ی `linear` نمی‌دهد. `lower` و `nearest` ممکن است سقف را زیر `linear` بگذارند و نرخ عبور را کمی بالا ببرند.

**خلاصه‌ی مقاوم** ([robust](12-glossary.md#term-robust) summary): آماری که با چند نقطه‌ی پرت خراب نمی‌شود.

توضیح کامل و مثال‌های هرکدام در [فصل 1](01-stats-ml-fundamentals.md#robust-statistics) آمده است. اینجا همه را روی همان ده عدد مصرف هفتگی می‌بینیم، که هفته‌ی پنجمش (مقدار 4) تعطیلات بود:

</div>

```text
sorted = [4, 47, 48, 49, 50, 51, 52, 53, 54, 55]

mean                = 463 / 10 = 46.3          <- dragged down by the 4
std (ddof=1)        = 15.09                    <- inflated by the same 4
median              = (50 + 51) / 2 = 50.5
10% trimmed mean    = drop 4 and 55 -> 404 / 8 = 50.5
10% winsorized mean = replace 4 by 47 and 55 by 54 -> 505 / 10 = 50.5
MAD                 : distances to 50.5 = [46.5, 3.5, 2.5, 1.5, 0.5, 0.5, 1.5, 2.5, 3.5, 4.5]
                      sorted = [0.5, 0.5, 1.5, 1.5, 2.5, 2.5, 3.5, 3.5, 4.5, 46.5]
                      MAD = (2.5 + 2.5) / 2 = 2.5 -> x 1.4826 = 3.71 (robust sigma)
IQR                 : P25 = 48.25, P75 = 52.75 -> IQR = 4.5
```

<div dir="rtl">

- **median**، **[trimmed mean](12-glossary.md#term-winsorizing)** (`scipy.stats.trim_mean`) و **[winsorized mean](12-glossary.md#term-winsorized)** (`scipy.stats.mstats.winsorize`) هر سه روی 50.5 ماندند و فقط mean به 46.3 افتاد. (در جدول بالا `ddof=1` یعنی انحراف معیار نمونه با مخرج `n - 1`، نه `n`.) فرق دو آخر: trimmed mean دو سر را دور می‌ریزد (8 داده می‌ماند) و winsorized آن‌ها را به نزدیک‌ترین مقدار سالم می‌چسباند (10 داده می‌ماند).
- **[MAD](12-glossary.md#term-mad)** و **[IQR](12-glossary.md#term-iqr)** پراکندگی را می‌سنجند: `3.71` (`MAD` ضرب‌شده در `1.4826` تا هم‌مقیاس `std` شود) و `4.5` در برابر `std` برابر `15.09`. در توزیع نرمال (زنگوله‌ای)، اگر از وسط به اندازه‌ی `0.84` انحراف معیار جلو بروی، 80٪ داده‌ها پشت سرت می‌مانند (`stats.norm.ppf(0.8) = 0.84`؛ نیازی به حفظ کردنش نیست). پس «سقف نرمال مقاوم برای P80» برابر `median + 0.84 × 3.71 = 53.62` می‌شود (و اگر همین فرمول را با میانگین و std خراب بزنی می‌شود `46.3 + 0.84 × 15.09 = 58.98`؛ و فرمول معروف‌تر `mean + 2 × std` که برای ~98٪ است عدد پرتِ `76.47` را می‌دهد).
- **کی کدام؟** برای وسط داده median یا trimmed mean؛ برای پراکندگی MAD (وقتی می‌خواهی با std مقایسه کنی) یا IQR (وقتی می‌خواهی بازه‌ی میانی را نشان بدهی). trimmed و winsorized وقتی لازم‌اند که واقعاً «میانگین» بخواهی. هیچ‌کدام جای quantile را نمی‌گیرند: سقف را همان `P80` یا `P90` تعیین می‌کند و این خلاصه‌ها فقط کمک می‌کنند ببینی داده‌ات تمیز است یا نه.

**نرخ عبور** ([exceed rate](12-glossary.md#term-exceed-rate)): فرض کن سطح هشدار آلودگی را برابر `P90` تاریخچه گذاشته‌ای. انتظار داری در آینده حدود 10٪ روزها از آن بالاتر بروند. سهم واقعی روزهایی که از سطح بالاتر رفته‌اند را «exceed rate» می‌نامیم. (`1 - exceed rate` همان [coverage](12-glossary.md#term-coverage) یا پوشش است که در [فصل 5](05-forecasting.md) دیدی.)

برای فهمیدن اینکه این انتظار درست درمی‌آید یا نه، باید روزهای **بعد از** تاریخچه را بشماری. این دوره **[held-out](12-glossary.md#term-held-out)** نام دارد: دوره‌ای که کنار گذاشته‌ایم و موقع ساختن سطح ندیده‌ایم. روی خودِ تاریخچه تقریباً همیشه همان 10٪ درمی‌آید، چون سطح را از همان داده ساخته‌ایم؛ پس چیزی را ثابت نمی‌کند.

**روش [walk-forward](12-glossary.md#term-walk-forward):** فرض کن امروز یکی از روزهای تست است. فقط روزهای **قبل** از امروز را تاریخچه حساب می‌کنیم، چون فردا هنوز نیامده. روزهای قبلیِ خودِ دوره‌ی تست هم بعد از گذشتن جزو تاریخچه می‌شوند. در عمل هم همین‌طور است: آن روزها را دیده‌ایم.

<a id="sec-3"></a>

## کد 1: لوازم پایه روی یک مثال دست‌ساز

</div>

```python
"""Chapter 07 - human-friendly rounding, shared by the chapter scripts."""
import numpy as np


def nice_ceiling(x: float) -> float:
    """Smallest multiple of a friendly step (1, 2 or 5 times a power of ten) that is >= x.

    The step is the largest 1/2/5 * 10^k that is <= x/10, so we overshoot by at most ~10%.
    """
    if not np.isfinite(x):  # NaN would otherwise crash deep inside (empty max()); fail early and clearly
        raise ValueError(f"nice_ceiling needs a finite number, got {x!r}")
    if x <= 0:
        return 0.0
    raw = x / 10
    exp = np.floor(np.log10(raw))
    base = raw / 10**exp  # in [1, 10)
    step = max(m for m in (1, 2, 5) if m <= base + 1e-12) * 10**exp
    return float(np.ceil(x / step - 1e-9) * step)


def checked_quantile(values, q: float) -> float:
    """np.quantile that refuses an empty slice (numpy raises a cryptic IndexError there).

    An empty window happens at the start of a walk-forward run or when a filter removes every row.
    """
    arr = np.asarray(values, dtype=float)
    arr = arr[~np.isnan(arr)]
    if arr.size == 0:
        raise ValueError("no history to take a quantile of (empty window)")
    return float(np.quantile(arr, q))
```

```python
"""Chapter 07 (part 1) - quantiles by hand, interpolation methods, robust summaries.

Run from the project root:  uv run python code/ch07_quantiles_basics.py
No download needed: tiny hand-made numbers.
"""
import numpy as np
import pandas as pd
from scipy import stats
from scipy.stats import mstats

from ch07_nice import nice_ceiling

# Weekly kWh of one household; the 5th value is a holiday week (house empty).
weeks = np.array([52.0, 48.0, 55.0, 50.0, 4.0, 51.0, 49.0, 53.0, 47.0, 54.0])

print("sorted:", np.sort(weeks))
print(f"mean            = {weeks.mean():.2f}")
print(f"median          = {np.median(weeks):.2f}")
print(f"10% trimmed mean= {stats.trim_mean(weeks, 0.1):.2f}")
print(f"winsorized mean = {mstats.winsorize(weeks, limits=(0.1, 0.1)).mean():.2f}")
mad = stats.median_abs_deviation(weeks, scale="normal")  # MAD * 1.4826
print(f"robust sigma (scaled MAD) = {mad:.2f}   plain std = {weeks.std(ddof=1):.2f}")

# P80 by the default method, and what 'method=' changes on a tiny sample.
print("\nP80 with different methods (numpy):")
for m in ["linear", "lower", "higher", "nearest", "midpoint", "inverted_cdf", "weibull"]:
    print(f"  {m:<13} {np.quantile(weeks, 0.8, method=m):.2f}")

# pandas: only 'interpolation' (linear, lower, higher, midpoint, nearest).
s = pd.Series(weeks)
print("\npandas P80 linear:", round(s.quantile(0.8), 2), " higher:", s.quantile(0.8, interpolation="higher"))

# 'mean + 2 sigma' vs P80 on data with an outlier week.
print(f"\nmean + 2*std       = {weeks.mean() + 2 * weeks.std(ddof=1):.2f}")
print(f"median + 0.84*MADs = {np.median(weeks) + 0.8416 * mad:.2f}   (normal P80 with robust sigma)")
print(f"empirical P80      = {np.quantile(weeks, 0.8):.2f}")

# Nice rounding: round UP to a multiple of a friendly 1-2-5 step (see ch07_nice.py).

print("\nnice_ceiling examples:")
for v in [0.87, 3.2, 17.4, 53.2, 61.6, 94.0, 101.0, 1234.0]:
    print(f"  {v:>7} -> {nice_ceiling(v):g}")
```

<div dir="rtl">

خروجی واقعی:

</div>

```text
sorted: [ 4. 47. 48. 49. 50. 51. 52. 53. 54. 55.]
mean            = 46.30
median          = 50.50
10% trimmed mean= 50.50
winsorized mean = 50.50
robust sigma (scaled MAD) = 3.71   plain std = 15.09

P80 with different methods (numpy):
  linear        53.20
  lower         53.00
  higher        54.00
  nearest       53.00
  midpoint      53.50
  inverted_cdf  53.00
  weibull       53.80

pandas P80 linear: 53.2  higher: 54.0

mean + 2*std       = 76.47
median + 0.84*MADs = 53.62   (normal P80 with robust sigma)
empirical P80      = 53.20

nice_ceiling examples:
     0.87 -> 0.9
      3.2 -> 3.2
     17.4 -> 18
     53.2 -> 55
     61.6 -> 65
     94.0 -> 95
    101.0 -> 110
   1234.0 -> 1300
```

<div dir="rtl">

### این خروجی چه می‌گوید؟

- یک هفته‌ی تعطیلات، **میانگین** را به 46.3 کشید و **انحراف معیار** را به 15.09 رساند. اما median، trimmed mean و winsorized mean هر سه 50.5 ماندند و سیگمای مقاوم (MAD مقیاس‌شده، که در خروجی `robust sigma` نام دارد) فقط 3.71 است.
- نتیجه: فرمول «میانگین + 2 انحراف معیار» عدد 76.47 داد که خیلی گشاد است. `P80` برابر 53.2 است. تقریب نرمالِ مقاوم هم (`median + 0.84 × robust sigma`) عدد 53.62 می‌دهد، که به `P80` نزدیک است.
- عدد 0.84 همان [z-score](12-glossary.md#term-z-score) مربوط به P80 است. یعنی در داده‌ی نرمال، 80٪ مقدارها پایین‌تر از «میانگین + 0.84 انحراف معیار» می‌افتند. در کد، `stats.norm.ppf(0.8)` همین عدد را می‌دهد.
- روی همین 10 نقطه، انتخاب `method` عدد `P80` را بین 53 و 54 جابه‌جا می‌کند. با داده‌ی کم این تفاوت واقعی است و با صدها نمونه ناچیز می‌شود.
- **گرد کردن:** تابع `nice_ceiling` عدد را **به بالا** گرد می‌کند، تا نزدیک‌ترین مضرب یک گام «دوست‌داشتنی»؛ یعنی 1 یا 2 یا 5 ضرب در توانی از 10. گام برابر بزرگ‌ترین مقدار 1-2-5 است که از `x / 10` بیشتر نشود. پس حداکثر حدود 10٪ بالاتر می‌رویم (تمرین 3). مثلاً 53.2 می‌شود 55 و 61.6 می‌شود 65. دو عدد کوچک `1e-12` و `1e-9` در کد فقط جلوی خطای اعشاری کامپیوتر را می‌گیرند. **همیشه به بالا** گرد کن، چون گرد کردن به پایین نرخ عبور را بالا می‌برد.

</div>

![ده هفته مصرف با یک هفته‌ی تعطیل؛ سقف P80 برابر 53.2 در برابر میانگین + 2 انحراف معیار برابر 76.5](figures/ch07_mean_sd_vs_quantile.png)

![ده هفته مصرف مرتب می‌شوند؛ خط P80 در 53.2 دو هفته را بالای خود می‌گذارد و میانگین به‌علاوه‌ی دو انحراف معیار 76.47 است که هیچ هفته‌ای به آن نمی‌رسد](figures/ch07_quantile_p80_anim.svg)

<div dir="rtl">

q را بالا و پایین ببر و نرخ عبور را روی هفته‌های بعدی ببین.

</div>

<div class="lab" data-lab="quantile"></div>

<div dir="rtl">

<a id="sec-4"></a>

## داده‌ی فارسی: آلودگی هوای تهران (PM2.5)

**PM2.5** ذره‌های معلق ریزتر از 2.5 میکرومتر هستند و با «میکروگرم بر مترمکعب» (µg/m³) سنجیده می‌شوند. مجموعه‌داده‌ی `tehran-pm25` اندازه‌گیری **ساعتی** این شاخص را برای تهران دارد، از 21 مارس 2011 تا 3 دسامبر 2022 (تحلیل ما فقط تا پایان 2021 را می‌گیرد؛ سال 2022 فقط 79 روز معتبر دارد). ستون `Tehran` میانگین ایستگاه‌هاست و ما از همین استفاده می‌کنیم. مجوز داده در صفحه‌ی آن اعلام نشده است، پس فقط برای آموزش از آن استفاده می‌کنیم.

**آماده‌سازی** (در `ch07_pm25.py`): خواندن فایل Excel حدود یک دقیقه طول می‌کشد و فقط یک بار انجام می‌شود؛ بعد یک [parquet](12-glossary.md#term-parquet) کوچک کنار داده ذخیره می‌شود (با [نوشتن اتمی](12-glossary.md#term-atomic-write): اول فایل موقت، بعد تغییر نام). ساعت‌های تکراری میانگین‌گیری می‌شوند و میانگین روزانه فقط وقتی معتبر است که دست‌کم 18 ساعت از آن روز اندازه‌گیری شده باشد؛ چون روزی که فقط 2 ساعت اندازه‌گیری دارد تصویر درستی از آن روز نمی‌دهد.

**سؤال:** سطحی پیشنهاد کن که میانگین روزانه‌ی PM2.5 در حدود 10٪ روزها از آن بالاتر برود. **تقسیم زمانی:** تاریخچه 2011 تا 2017، تست 2018 تا 2021. در کد، هم نرخ عبور کلی را می‌بینیم و هم **بدترین ماه تقویمی** را، چون نرخ کلی می‌تواند یک الگوی فصلی شدید را پنهان کند.

> **یادآوری: split زمانی و نشت در این فصل**
>
> **چیست؟** تاریخچه (`train`) را برای ساختن سطح هشدار به کار می‌بریم و دوره‌ی بعدی (`test`) را فقط برای سنجیدن نگه می‌داریم. **نرخ عبور** (exceed rate) سهم روزهایی است که مقدار آن‌ها از سطح بالاتر رفته است؛ برای سطح `P90` انتظار داریم حدود 0.10 باشد. چون داده زمان دارد، دوره‌ی سنجش باید بعد از تاریخچه باشد. **نشت** یعنی اطلاعاتی از دوره‌ی سنجش وارد ساختن سطح شود.
>
> **چرا اینجا؟** سطح `P90` را از همان داده‌ای که می‌سازیم، تقریباً همیشه حدود 10٪ روزها رد می‌کنند. این نتیجه ثابت نمی‌کند سطح برای فردا هم درست است. تله‌ی رایج: روزها را تصادفی بین ساختن و سنجش پخش کنیم. آن‌وقت سطح روزهای آینده را «دیده» است و نرخ عبور بیش از حد خوب درمی‌آید.
>
> **چطور؟** `train = pm[:"2017-12-31"]` دارای 2,413 روز معتبر است و `test` از 2018 تا 2021 دارای 1,434 روز. سطح از train ساخته می‌شود و نرخ عبور فقط روی test شمرده می‌شود. نتیجه با هدف 0.10 فرق دارد: برای روش `mean + 1.28 sd` (میانگین train به‌اضافه‌ی 1.28 برابر انحراف معیار؛ 1.28 همان ضریب `P90` در توزیع نرمال است) نرخ عبور روی test برابر 0.062 است، یعنی کمتر از هدف. دلیلش تغییر سطح است: هوا در 2018 تا 2020 تمیزتر شد و `P90` سالانه از 48.6 در 2017 به 42.1 در 2018 افتاد (در 2021 دوباره بالا رفت)، پس سطح ساخته‌شده از train برای test بالا بود.
>
> برای جزئیات بیشتر: [فصل 1، split زمانی](01-stats-ml-fundamentals.md#temporal-split) و [data leakage](01-stats-ml-fundamentals.md#leakage)
>
> **خودآزمایی:** اگر نرخ عبور را روی همان train حساب کنیم، چرا تقریباً 0.10 درمی‌آید و چرا این عدد چیزی ثابت نمی‌کند؟

<details>
<summary dir="rtl">جواب</summary>

<div dir="rtl">

چون سطح `P90` را همان داده ساخته است، پس طبیعتاً حدود 10٪ همان داده از آن بالاترند. این فقط تعریف `P90` است، نه آزمون. آزمون واقعی روی روزهایی است که موقع ساختن سطح ندیده‌ایم.

</div>

</details>

> **یادآوری: seasonality (الگوی فصلی) در این فصل**
>
> **چیست؟** seasonality الگویی است که با ریتم ثابت تکرار می‌شود. مثلاً هر زمستان هوا آلوده‌تر می‌شود. برای دیدنش داده را بر اساس ماه گروه می‌کنیم و برای هر ماه یک عدد می‌گیریم.
>
> **چرا اینجا؟** یک سطح هشدار ثابت برای کل سال به همه‌ی ماه‌ها یک‌جور نگاه می‌کند. اگر ماه‌ها خیلی فرق داشته باشند، نرخ عبور کلی خوب به نظر می‌آید ولی زمستان پر از هشدار و بهار بدون هشدار می‌شود. تله‌ی رایج: به نرخ کلی اکتفا کنیم.
>
> **چطور؟** `P90` هر ماه در سال‌های train: دسامبر 71.7 و آوریل 45.9. اختلافشان 25.8 میکروگرم بر مترمکعب است. برای روش `P90 all days` (یک `P90` از همه‌ی روزهای train، بدون توجه به ماه) نرخ عبور کلی روی test برابر 0.060 است، ولی در دسامبر 0.26 و در آوریل صفر (جدول کامل را کمی پایین‌تر می‌بینی). برای همین کد بدترین ماه را هم گزارش می‌کند، و روش `same_season` برای هر روز فقط روزهای train را به کار می‌برد که ماهشان همان ماه یا یک ماه قبل یا بعد است (برای یک روز دسامبر: نوامبر، دسامبر و ژانویه).
>
> برای جزئیات بیشتر: [فصل 1، seasonality و trend](01-stats-ml-fundamentals.md#seasonality)
>
> **خودآزمایی:** اگر نرخ عبور کلی 0.060 است، چرا هنوز نمی‌شود گفت سطح هشدار در همه‌ی ماه‌ها یک‌جور کار می‌کند؟

<details>
<summary dir="rtl">جواب</summary>

<div dir="rtl">

چون نرخ کلی میانگین ماه‌هاست. در دسامبر نرخ 0.26 و در آوریل صفر است، پس بعضی ماه‌ها خیلی بیشتر و بعضی هرگز عبور دارند.

</div>

</details>

</div>

```python
"""Chapter 07 - daily PM2.5 of Tehran (shared loader).

Source: hourly PM2.5 of Tehran (Tehran-Airnow dataset, the `Tehran` column is the city
aggregate). Reading the 24 MB Excel file takes about a minute, so the first run caches a
small parquet next to it (written atomically).
"""
from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402

MIN_HOURS = 18  # a day is trusted only if at least 18 of its 24 hours were measured


def load_daily() -> pd.DataFrame:
    """Daily mean PM2.5 (ug/m3) with the number of measured hours; NaN mean if < MIN_HOURS."""
    folder = common.dataset_dir("tehran-pm25")
    cache = folder / "ch07_daily.parquet"
    if cache.exists():
        return pd.read_parquet(cache)
    raw = pd.read_excel(folder / "PM2.5_Tehran.xlsx", usecols=["date", "Tehran"], engine="openpyxl")
    raw["t"] = pd.to_datetime(raw["date"], format="%d/%m/%Y %H:%M:%S")
    hourly = raw.groupby("t")["Tehran"].mean()  # a few timestamps appear twice: average them
    daily = hourly.resample("D").agg(["mean", "count"]).rename(columns={"mean": "pm25", "count": "hours"})
    daily.loc[daily["hours"] < MIN_HOURS, "pm25"] = float("nan")
    fd, tmp = tempfile.mkstemp(suffix=".part", dir=folder)
    os.close(fd)
    try:
        daily.to_parquet(tmp)
        os.replace(tmp, cache)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
    return daily
```

```python
"""Chapter 07 - an "alert level" for Tehran's daily PM2.5, suggested from quantiles.

Goal: a threshold that should be exceeded on about 10% of the days. We fit on 2011-2017 and
judge on 2018-2021 (held out, later in time). We look at the overall exceed rate AND at the
worst calendar month, because the overall number can hide a strong seasonal pattern.

Run from the project root:  uv run python code/ch07_pm25_alert.py
Dataset: Tehran-Airnow hourly PM2.5 (licence not stated: educational use), see the data box.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ch07_nice import checked_quantile, nice_ceiling  # noqa: E402
from ch07_pm25 import MIN_HOURS, load_daily  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")

TARGET = 0.90  # we want a level that ~10% of days exceed
daily = load_daily()
pm = daily["pm25"]
print(f"days: {len(daily)}   usable (>= {MIN_HOURS} measured hours): {pm.notna().sum()}   "
      f"missing: {pm.isna().mean():.1%}")
train = pm[:"2017-12-31"].dropna()
test = pm["2018-01-01":"2021-12-31"].dropna()
print(f"train 2011-2017: {len(train)} days   test 2018-2021: {len(test)} days")

print("\nlevel (mean daily PM2.5, ug/m3) per year and P90 per year:")
by_year = pm.dropna().groupby(pm.dropna().index.year)
print(pd.DataFrame({"mean": by_year.mean(), "P90": by_year.quantile(TARGET), "days": by_year.size()}).round(1).T.to_string())

print("\nP90 per calendar month over the train years (the seasonality):")
month_p90 = train.groupby(train.index.month).quantile(TARGET)
print(month_p90.round(1).to_frame("P90").T.to_string())


def month_distance(a: int, b: int) -> int:
    d = abs(a - b)
    return min(d, 12 - d)


def same_season(hist: pd.Series, month: int, q: float) -> float:
    """Quantile of the history days that lie within +-1 calendar month of `month`."""
    near = hist[[month_distance(m, month) <= 1 for m in hist.index.month]]
    return checked_quantile(near, q)


def rolling_level(day: pd.Timestamp, window_days: int, seasonal: bool) -> float:
    """Walk-forward: only days strictly BEFORE `day`, from the last `window_days` days."""
    hist = pm[(pm.index < day) & (pm.index >= day - pd.Timedelta(days=window_days))].dropna()
    return same_season(hist, day.month, TARGET) if seasonal else checked_quantile(hist, TARGET)


z = stats.norm.ppf(TARGET)
levels = {
    "mean + 1.28 sd (train)": np.full(len(test), train.mean() + z * train.std(ddof=1)),
    "P90 all days (train)": np.full(len(test), np.quantile(train, TARGET)),
    "P90 same season (train)": np.array([same_season(train, m, TARGET) for m in test.index.month]),
    "P90 rolling last 365 days": np.array([rolling_level(d, 365, False) for d in test.index]),
    "P90 same season, last 3 years": np.array([rolling_level(d, 3 * 365, True) for d in test.index]),
}

rows = []
for name, level in levels.items():
    exceed = pd.Series(test.to_numpy() > level, index=test.index)
    monthly = exceed.groupby(exceed.index.month).mean()
    rows.append({"method": name, "exceed_rate": exceed.mean(),
                 "worst_month": f"{monthly.idxmax()} ({monthly.max():.2f})",
                 "best_month": f"{monthly.idxmin()} ({monthly.min():.2f})",
                 "avg_level": float(np.mean(level))})
res = pd.DataFrame(rows)
print(f"\nTarget exceed rate = {1 - TARGET:.0%}; the test has {len(test)} days, so the "
      f"standard error of an exceed rate is about {np.sqrt(TARGET * (1 - TARGET) / len(test)):.3f}")
pd.set_option("display.width", 160)
print(res.round(3).to_string(index=False))

# The chosen method, rounded UP to a friendly number so people can remember it.
print("\nFriendly alert level for the first test days (P90 same season, last 3 years):")
chosen = levels["P90 same season, last 3 years"]
for day, raw_level, actual in list(zip(test.index, chosen, test))[:4]:
    print(f"  {day.date()}: P90 {raw_level:5.1f} -> alert at {nice_ceiling(raw_level):g} (actual {actual:.1f})")
nice_level = np.array([nice_ceiling(v) for v in chosen])
print(f"exceed rate with the rounded levels: {np.mean(test.to_numpy() > nice_level):.3f}   "
      f"(raw: {np.mean(test.to_numpy() > chosen):.3f})")
```

<div dir="rtl">

راهنمای کد:

- `train` و `test` دو برش زمانی از همان سری‌اند. مثلاً `pm[:"2017-12-31"]` یعنی «از اول تا آخر 2017».
- `same_season` فقط روزهای تاریخچه را نگه می‌دارد که حداکثر یک ماه تقویمی (`±1`) با ماهِ روز موردنظر فاصله دارند، و از آن‌ها `P90` می‌گیرد. `month_distance` فاصله‌ی دو ماه را دایره‌ای حساب می‌کند، پس دسامبر و ژانویه همسایه‌اند.
- `rolling_level` برای هر روزِ تست فقط روزهای **قبل** از آن را در پنجره‌ی آخر برمی‌دارد (walk-forward).
- `sd` در نام روش‌ها یعنی انحراف معیار. `z = stats.norm.ppf(0.9)` همان 1.28 است (برای P80 عدد 0.84 بود).
- `standard error` (خطای استاندارد) در سطر چاپی بالای جدول، یعنی اندازه‌ی «لرزش تصادفی» یک نرخ؛ توضیحش بعد از جدول، در بخش خطای استاندارد، آمده است.
- `groupby(...).quantile` و `by_year.size()` فقط گروه‌بندی ساده‌اند: روزها را بر اساس سال یا ماه دسته می‌کنند و برای هر دسته یک عدد می‌گیرند.
- در جدول نتیجه، `exceed_rate` نرخ عبور روی کل 1,434 روز تست است. `worst_month` و `best_month` شماره‌ی ماه و نرخ عبور آن ماه را نشان می‌دهند.
- ستون `avg_level` میانگین سطحی است که هر روش در کل دوره‌ی تست پیشنهاد داده. روشی که کمتر عبور می‌کند معمولاً سطح بالاتری دارد؛ همین «گشادی» را در بخش بعد با `slack_pct` هم می‌سنجیم.
- حرف `t` بالای جدول‌های سال و ماه فقط اسم ایندکس است و معنای خاصی ندارد.
- خط `sys.path.insert(...)` را در فصل 6 توضیح دادیم: اجازه می‌دهد اسکریپت فایل‌های کنار خودش را import کند.

خروجی واقعی:

</div>

```text
days: 4276   usable (>= 18 measured hours): 3926   missing: 8.2%
train 2011-2017: 2413 days   test 2018-2021: 1434 days

level (mean daily PM2.5, ug/m3) per year and P90 per year:
t      2011   2012   2013   2014   2015   2016   2017   2018   2019   2020   2021  2022
mean   39.3   37.6   38.4   37.0   34.9   32.9   33.1   29.5   28.8   28.7   31.9  33.2
P90    56.0   54.5   54.5   56.7   56.8   50.3   48.6   42.1   44.8   43.7   55.2  56.5
days  257.0  330.0  365.0  365.0  365.0  366.0  365.0  365.0  365.0  366.0  338.0  79.0

P90 per calendar month over the train years (the seasonality):
t      1     2     3     4     5     6     7     8     9     10    11    12
P90  60.5  53.4  44.1  45.9  44.4  52.7  49.8  50.5  45.2  49.0  56.1  71.7

Target exceed rate = 10%; the test has 1434 days, so the standard error of an exceed rate is about 0.008
                       method  exceed_rate worst_month best_month  avg_level
       mean + 1.28 sd (train)        0.062   12 (0.27)   4 (0.00)     53.995
         P90 all days (train)        0.060   12 (0.26)   4 (0.00)     54.450
      P90 same season (train)        0.035   12 (0.11)   4 (0.00)     53.382
    P90 rolling last 365 days        0.107   12 (0.38)   4 (0.00)     45.690
P90 same season, last 3 years        0.084   12 (0.16)   4 (0.03)     45.076

Friendly alert level for the first test days (P90 same season, last 3 years):
  2018-01-01: P90  62.6 -> alert at 65 (actual 63.5)
  2018-01-02: P90  62.7 -> alert at 65 (actual 33.9)
  2018-01-03: P90  62.7 -> alert at 65 (actual 20.3)
  2018-01-04: P90  62.7 -> alert at 65 (actual 42.2)
exceed rate with the rounded levels: 0.067   (raw: 0.084)
```

<div dir="rtl">

### این اعداد چه می‌گویند؟

1. **حدود 8٪ روزها اندازه‌گیری معتبر ندارند.** از 4,276 روز، 3,926 روز دست‌کم 18 ساعت داده داشتند. این مقدار گم‌شده را نباید نادیده گرفت: آن را شمردیم و به‌جای حدس‌زدن، روزهای ناقص را کنار گذاشتیم.
2. **سطح PM2.5 در طول سال‌ها تغییر کرده است.** میانگین سالانه از 39.3 در 2011 به 28.7 در 2020 رسید و در 2021 دوباره به 31.9 برگشت. `P90` هم از حدود 56 به 42 تا 45 در 2018 تا 2020 رسید و در 2021 دوباره به 55.2 رفت. داده‌ی ما علت این تغییرها را نمی‌گوید و ما هم ادعایی نمی‌کنیم؛ فقط تغییر سطح را اندازه گرفتیم.
3. **فصل‌ها قوی‌اند.** `P90` در سال‌های تاریخچه برای ماه‌های 12 و 1 (دسامبر و ژانویه) بالاترین است (71.7 و 60.5) و برای ماه‌های بهاری حدود 44 تا 46.
4. **روش‌های ثابت زیر هدف می‌مانند و عبورها یکنواخت پخش نمی‌شوند.** سه روش ثابت (`mean + 1.28 sd`، `P90 all days` و `P90 same season`) نرخ عبور کلی 0.062، 0.060 و 0.035 دارند، در حالی که هدف 0.10 بود. دلیل اول احتمالاً کاهش سطح آلودگی بعد از 2017 است: سطحی که از گذشته ساخته شده برای آینده گشاد است. دلیل دوم را در خروجی می‌بینیم: بیشتر عبورها در ماه 12 جمع می‌شوند (0.27 و 0.26 برای دو روش اول، و 0.11 برای `same season` که همان ماه را جدا حساب می‌کند) و در ماه 4 هرگز عبوری نیست. یعنی سطح هشدار تقریباً فقط در زمستان فعال می‌شود.
5. **پنجره‌ی 365 روزه‌ی اخیر نرخ کلی را درست می‌کند، ولی فصلی نیست.** نرخ کلی 0.107 شد، اما در ماه 12 نرخ عبور 0.38 است. یعنی نرخ کلیِ خوب می‌تواند زمستان را پر از هشدار کند و بهار را بدون هشدار بگذارد (در ماه 4 نرخ عبور 0.00 است).
6. **ترکیب «همان فصل» و «سه سال اخیر» بهتر پخش می‌شود.** نرخ کلی 0.084 است، بدترین ماه (ماه 12) به 0.16 رسید و بهترین ماه (ماه 4) 0.03 است. هنوز کامل نیست، ولی ناهمگنی خیلی کمتر شد.
7. **گرد کردن به بالا، نرخ عبور را پایین می‌آورد** (از 0.084 به 0.067). مثلاً 62.6 به 65 تبدیل شد. اگر هدف دقیقاً 10٪ است، باید گام گرد کردن را ریزتر بگیری یا quantile را کمی پایین‌تر (مثلاً `P88`) انتخاب کنی.

<a id="standard-error"></a>

> **[خطای استاندارد](12-glossary.md#term-standard-error)** (standard error): با 1,434 روز تست، خطای استاندارد یک نرخ 10٪ حدود 0.008 است؛ یعنی نرخ اندازه‌گیری‌شده معمولاً حدود `±0.01` با نرخ واقعی فاصله دارد. اما این فرمول فرض می‌کند هر روز مستقل از روز قبل است. این فرض درست نیست: روزهای پشت‌سرهم آلودگی مشابهی دارند، چون یک موج آلودگی چند روز می‌ماند. پس عدم‌قطعیت واقعی بزرگ‌تر است. تفاوت‌های کوچک را جدی نگیر.

<a id="sec-5"></a>

## داده‌ی دوم (انگلیسی): بودجه‌ی هفتگی برق یک خانوار

روی داده‌ی فارسی دیدیم که «سطح» و «فصل» هر دو مهم‌اند. حالا همین ایده را روی مجموعه‌داده‌ی دیگری امتحان می‌کنیم تا ببینیم نتیجه تعمیم می‌یابد یا نه: **Individual household electric power consumption** (UCI، مجوز CC BY 4.0). این داده مربوط به یک خانه در فرانسه است، از دسامبر 2006 تا نوامبر 2010، با یک اندازه‌گیری در هر دقیقه (2,075,259 ردیف). سه sub-meter (کنتور فرعی) داریم که مصرف را به وات‌ساعت در دقیقه ثبت می‌کنند: آشپزخانه (`kitchen`)، رختشویی‌خانه (`laundry`: ماشین لباسشویی، خشک‌کن و یخچال)، آبگرمکن و تهویه‌ی مطبوع (`water_heater_ac`)؛ و `other` که از مصرف کل منهای سه‌تای بالا محاسبه می‌شود. حدود 1.25٪ دقیقه‌ها مقدار ندارند.

دقیقه‌ها را به **جمع هفتگی بر حسب کیلووات‌ساعت** تبدیل می‌کنیم و یک هفته را فقط وقتی قبول می‌کنیم که دست‌کم 95٪ دقیقه‌هایش اندازه‌گیری شده باشد (چون `sum()` مقدارهای خالی را نادیده می‌گیرد و هفته‌ی ناقص مصرف کمِ جعلی نشان می‌دهد). تاریخچه 2007 تا 2009 (152 هفته) و تست 2010 (42 هفته) است. هدف نرخ عبور 20٪ (`P80`) است و شش روش را با هم مقایسه می‌کنیم:

- `mean`؛
- `mean + 0.84 sd` (فرض نرمال؛ 0.84 همان z مربوط به 80٪ است)؛
- `median + 0.84 MADsigma` (`MADsigma` یعنی MAD مقیاس‌شده، برآورد مقاوم انحراف معیار)؛
- `P80` روی همه‌ی هفته‌های تاریخچه؛
- `P80` فقط از هفته‌هایی که حداکثر یک ماه تقویمی (`±1`) فاصله دارند؛
- `P80` از 52 هفته‌ی اخیر ([walk-forward](12-glossary.md#term-walk-forward)).

</div>

```python
"""Chapter 07 - weekly kWh per category from the household power dataset (shared helpers).

Dataset: UCI "Individual household electric power consumption" (CC BY 4.0).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from ch07_nice import checked_quantile
from common import dataset_dir

FOLDER = dataset_dir("household-power")  # data/household-power/ (downloaded + SHA-256 checked)
CACHE = FOLDER / "ch07_weekly.csv"
TARGET = 0.80  # we want a budget that is exceeded in about 20% of the weeks
CATS = ["kitchen", "laundry", "water_heater_ac", "other"]


def build_weekly() -> pd.DataFrame:
    """Minute readings -> weekly kWh per category. Cached next to the data after the first run."""
    if CACHE.exists():
        return pd.read_csv(CACHE, index_col=0, parse_dates=True)
    raw = pd.read_csv(FOLDER / "household_power_consumption.txt", sep=";", na_values="?", low_memory=False)
    raw.index = pd.to_datetime(raw["Date"] + " " + raw["Time"], format="%d/%m/%Y %H:%M:%S")
    # Sub-metering is Wh per minute. Global_active_power is kW (average over the minute),
    # so kW * 1000 / 60 = Wh per minute. "other" = everything not on the 3 sub-meters.
    total_wh = raw["Global_active_power"] * 1000 / 60
    minute = pd.DataFrame(
        {
            "kitchen": raw["Sub_metering_1"],
            "laundry": raw["Sub_metering_2"],
            "water_heater_ac": raw["Sub_metering_3"],
        }
    )
    minute["other"] = total_wh - minute[["kitchen", "laundry", "water_heater_ac"]].sum(axis=1)
    weekly = minute.resample("W-SUN").sum(min_count=1) / 1000  # kWh
    # A week is only trusted if >= 95% of its minutes were measured (missing minutes are
    # silently skipped by sum(), which would fake a low week).
    coverage = raw["Global_active_power"].notna().resample("W-SUN").sum() / (7 * 24 * 60)
    weekly = weekly[coverage >= 0.95]
    weekly.to_csv(CACHE)
    return weekly


def rolling_p(series: pd.Series, test_index: pd.DatetimeIndex, q: float, window: int) -> np.ndarray:
    """Walk-forward: for each test week use only the `window` weeks BEFORE it
    (earlier test weeks count as history once they have happened)."""
    return np.array([checked_quantile(series[series.index < t].tail(window), q) for t in test_index])
```

```python
"""Chapter 07 (part 2) - weekly kWh 'budget' suggestions, evaluated on a held-out year.

Run from the project root:  uv run python code/ch07_household_budget.py
Dataset: UCI "Individual household electric power consumption" (CC BY 4.0).
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats

from ch07_nice import checked_quantile, nice_ceiling
from ch07_weekly import CATS, TARGET, build_weekly, rolling_p

weekly = build_weekly()
train = weekly[(weekly.index >= "2007-01-01") & (weekly.index <= "2009-12-31")]
test = weekly[weekly.index >= "2010-01-01"]
print(f"complete weeks: train={len(train)} (2007-2009)  test={len(test)} (2010)")
print("\nmean weekly kWh  train vs test")
print(pd.DataFrame({"train": train.mean(), "test": test.mean()}).round(2))


def month_distance(a: int, b: int) -> int:
    d = abs(a - b)
    return min(d, 12 - d)


def p_seasonal(hist: pd.Series, month: int, q: float) -> float:
    """Quantile using only history weeks within +-1 calendar month of `month`."""
    near = hist[[month_distance(m, month) <= 1 for m in hist.index.month]]
    return checked_quantile(near, q)


def methods(hist: pd.Series, test_index: pd.DatetimeIndex) -> dict[str, np.ndarray]:
    """Budget suggestion per test week, one array per method."""
    n = len(test_index)
    mean, sd = hist.mean(), hist.std(ddof=1)
    med = hist.median()
    sigma = stats.median_abs_deviation(hist, scale="normal")
    z = stats.norm.ppf(TARGET)  # 0.8416
    return {
        "mean": np.full(n, mean),
        "mean + 0.84 sd": np.full(n, mean + z * sd),
        "median + 0.84 MADsigma": np.full(n, med + z * sigma),
        "P80 (all weeks)": np.full(n, np.quantile(hist, TARGET)),
        "P80 (same season)": np.array([p_seasonal(hist, m, TARGET) for m in test_index.month]),
    }


rows = []
for cat in CATS:
    sug = methods(train[cat], test.index)
    sug["P80 rolling last 52 weeks"] = rolling_p(weekly[cat], test.index, TARGET, 52)
    actual = test[cat].to_numpy()
    for name, budget in sug.items():
        rows.append(
            {
                "category": cat,
                "method": name,
                "exceed_rate": float((actual > budget).mean()),
                "avg_budget": float(budget.mean()),
                "avg_actual": float(actual.mean()),
            }
        )
res = pd.DataFrame(rows)
res["slack_pct"] = 100 * (res.avg_budget / res.avg_actual - 1)
pd.set_option("display.width", 140)
print(f"\nTarget exceed rate = {1 - TARGET:.0%}; test has {len(test)} weeks "
      f"(standard error of an exceed rate ~ {np.sqrt(TARGET * (1 - TARGET) / len(test)):.2f})")
print(res.round(3).to_string(index=False))

# The chosen method: rolling P80 of the last 52 weeks, then round up to a friendly number.
print("\nFinal budgets, rolling P80 rounded up:")
for cat in CATS:
    raw_b = rolling_p(weekly[cat], test.index, TARGET, 52)
    nice_b = np.array([nice_ceiling(b) for b in raw_b])
    act = test[cat].to_numpy()
    print(f"  {cat:<16} exceed raw={np.mean(act > raw_b):.3f} rounded={np.mean(act > nice_b):.3f} "
          f"avg budget raw={raw_b.mean():.1f} rounded={nice_b.mean():.1f}")

print("\nFirst 5 test weeks, water_heater_ac:")
raw_b = rolling_p(weekly["water_heater_ac"], test.index, TARGET, 52)
for ts, b, a_ in list(zip(test.index, raw_b, test["water_heater_ac"]))[:5]:
    print(f"  week ending {ts.date()}: P80 {b:6.1f} -> budget {nice_ceiling(b):g} kWh (actual {a_:.1f})")
```

<div dir="rtl">

راهنمای کد: `build_weekly` دقیقه‌ها را به هفته (`resample("W-SUN")`، هفته‌ای که یکشنبه تمام می‌شود) جمع می‌زند و هفته‌ی ناقص را کنار می‌گذارد. `rolling_p` برای هر هفته‌ی تست فقط 52 هفته‌ی قبل از آن را برمی‌دارد، پس هفته‌های تستِ گذشته هم کم‌کم وارد تاریخچه می‌شوند. `methods` پنج روش ثابت را از تاریخچه‌ی ثابت 2007 تا 2009 می‌سازد و روش ششم (rolling) جدا اضافه می‌شود. ستون‌های جدول: `exceed_rate` همان نرخ عبور (هدف 0.20)، `avg_budget` میانگین بودجه و `slack_pct` اینکه بودجه چند درصد بالاتر از مصرف واقعی بود (منفی یعنی بودجه از مصرف واقعی کمتر بود).

خروجی واقعی:

</div>

```text
complete weeks: train=152 (2007-2009)  test=42 (2010)

mean weekly kWh  train vs test
                 train   test
kitchen          11.69   9.79
laundry          13.60  11.27
water_heater_ac  62.74  73.16
other            95.41  83.72

Target exceed rate = 20%; test has 42 weeks (standard error of an exceed rate ~ 0.06)
       category                    method  exceed_rate  avg_budget  avg_actual  slack_pct
        kitchen                      mean        0.310      11.695       9.790     19.457
        kitchen            mean + 0.84 sd        0.119      15.907       9.790     62.482
        kitchen    median + 0.84 MADsigma        0.119      15.749       9.790     60.869
        kitchen           P80 (all weeks)        0.119      16.047       9.790     63.911
        kitchen         P80 (same season)        0.095      15.575       9.790     59.088
        kitchen P80 rolling last 52 weeks        0.167      13.762       9.790     40.572
        laundry                      mean        0.214      13.602      11.274     20.650
        laundry            mean + 0.84 sd        0.048      18.205      11.274     61.470
        laundry    median + 0.84 MADsigma        0.048      18.510      11.274     64.178
        laundry           P80 (all weeks)        0.048      17.595      11.274     56.065
        laundry         P80 (same season)        0.048      17.370      11.274     54.068
        laundry P80 rolling last 52 weeks        0.214      14.570      11.274     29.230
water_heater_ac                      mean        0.714      62.738      73.164    -14.249
water_heater_ac            mean + 0.84 sd        0.429      77.606      73.164      6.072
water_heater_ac    median + 0.84 MADsigma        0.333      80.690      73.164     10.287
water_heater_ac           P80 (all weeks)        0.476      75.615      73.164      3.351
water_heater_ac         P80 (same season)        0.524      73.046      73.164     -0.160
water_heater_ac P80 rolling last 52 weeks        0.262      85.771      73.164     17.232
          other                      mean        0.310      95.414      83.717     13.972
          other            mean + 0.84 sd        0.024     125.202      83.717     49.553
          other    median + 0.84 MADsigma        0.000     128.430      83.717     53.409
          other           P80 (all weeks)        0.000     129.290      83.717     54.436
          other         P80 (same season)        0.071     108.776      83.717     29.932
          other P80 rolling last 52 weeks        0.119     110.978      83.717     32.562

Final budgets, rolling P80 rounded up:
  kitchen          exceed raw=0.167 rounded=0.167 avg budget raw=13.8 rounded=14.2
  laundry          exceed raw=0.214 rounded=0.190 avg budget raw=14.6 rounded=15.0
  water_heater_ac  exceed raw=0.262 rounded=0.238 avg budget raw=85.8 rounded=88.6
  other            exceed raw=0.119 rounded=0.071 avg budget raw=111.0 rounded=113.3

First 5 test weeks, water_heater_ac:
  week ending 2010-01-03: P80   80.3 -> budget 85 kWh (actual 77.1)
  week ending 2010-01-10: P80   80.0 -> budget 85 kWh (actual 92.9)
  week ending 2010-01-24: P80   80.3 -> budget 85 kWh (actual 104.9)
  week ending 2010-01-31: P80   80.4 -> budget 85 kWh (actual 114.0)
  week ending 2010-02-07: P80   81.4 -> budget 85 kWh (actual 122.4)
```

<div dir="rtl">

### تحلیل صادقانه‌ی نتیجه

ستون‌ها: `exceed_rate` نرخ عبور در 42 هفته‌ی تست، `avg_budget` میانگین بودجه‌ی پیشنهادی، و `slack_pct` اینکه بودجه چند درصد بالاتر از مصرف واقعی بوده است (گشادی بودجه). فرض کن سکه‌ای داری که دقیقاً 20٪ مواقع شیر می‌آید؛ اگر فقط 42 بار بیندازی، خیلی بعید است دقیقاً `8.4` بار شیر بیاید؛ ممکن است از شانس 5 بار (نرخ 12٪) یا 12 بار (نرخ 29٪) شیر بیاید. خطای استاندارد (`sqrt(p * (1 - p) / n) ≈ 0.06`) اندازه‌ی همین «لرزش تصادفی» را می‌گوید؛ پس نرخ‌هایی بین `0.08` و `0.32` (در فاصله‌ی دو برابر این لرزش از هدف 0.20) همه با هدف سازگارند و بیش از این نمی‌شود ادعا کرد.

**درباره‌ی نام `slack_pct`:** این عدد «گشادی» است، نه «اتلاف». سقفی که با هدف 80٪ ساخته می‌شود روی داده‌ی چوله‌به‌راست (دنباله‌ی بلند سمت بالا) به‌طور طبیعی از میانگین مصرف بالاتر است؛ حتی یک پیش‌بینی کاملِ P80 هم `slack_pct` مثبت دارد، چون سقف باید 80٪ هفته‌ها را بپوشاند و میانگین را نه. پس عدد را با روش‌های دیگر مقایسه کن، نه با صفر.

1. **میانگین به‌عنوان بودجه شکست می‌خورد:** برای `water_heater_ac` در 71.4٪ هفته‌ها از آن عبور می‌شود (بسیار بیشتر از 20٪)؛ برای `kitchen` 31٪ است که مرزی است.
2. **تغییر سطح در 2010:** مصرف `water_heater_ac` از میانگین 62.74 (2007 تا 2009) به 73.16 (2010) رفت و `other` از 95.41 به 83.72 افتاد. روش‌های ثابت در آبگرمکن بیش از حد عبور می‌کنند (`P80 (all weeks)`: 0.476) و در بقیه بیش از حد گشادند (برای `other`: نرخ عبور 0.000 با 54٪ گشادی). این همان **[drift](12-glossary.md#term-data-drift)** است: توزیع آینده با گذشته فرق کرد. همین الگو را روی PM2.5 هم دیدیم.
3. **روش «همان فصل» نتیجه‌ی مخلوط داد:** در `other` گشادی را از 54٪ به 30٪ رساند، ولی در آبگرمکن/AC جلوی تغییر سطح را نگرفت (0.524).
4. **روش rolling (52 هفته‌ی اخیر) بهتر با هدف می‌خواند:** نرخ عبور: آشپزخانه 0.167، رختشویی‌خانه 0.214، آبگرمکن/AC 0.262، سایر 0.119؛ چون خودش را با سطح تازه تطبیق می‌دهد. گشادی‌اش در آشپزخانه و رختشویی‌خانه 41٪ و 29٪ است، در برابر 54 تا 64٪ برای روش‌های ثابتِ مبتنی بر quantile یا انحراف معیار.
5. **گرد کردن** فقط نرخ عبور را کم می‌کند (مثلاً `other` از 0.119 به 0.071) و بودجه‌ی میانگین را کمی بالا می‌برد.

در خروجی آخر (5 هفته‌ی اول تست) هفته‌ی منتهی به 17 ژانویه 2010 نیست، چون کمتر از 95٪ دقیقه‌هایش اندازه‌گیری شده بود و کنار گذاشته شد (فقط 69٪ دقیقه‌هایش مقدار داشت). به همین ترتیب از 48 هفته‌ی 2010 (داده در پایان نوامبر 2010 تمام می‌شود) 6 هفته‌ی ناقص حذف شد و 42 هفته ماند. دقت کن که در همین 5 هفته، از هفته‌ی دوم به بعد مصرف واقعی هر هفته از بودجه‌ی 85 بالاتر است (92.9 و 104.9 و 114.0 و 122.4)؛ نمونه‌ای از تغییر سطح در عمل.

**جمع‌بندی عملی:** (الف) سطح یا بودجه را از یک پنجره‌ی اخیر بساز، نه از کل تاریخچه. (ب) نرخ عبور را همیشه روی داده‌ی بعدی پایش کن، چون اولین نشانه‌ی [drift](12-glossary.md#term-drift) همین است. (ج) گشادی را هم گزارش کن، وگرنه «سقف بی‌نهایت» هم نرخ عبور صفر دارد. (د) اگر فصل‌ها قوی‌اند (مثل PM2.5)، «همان فصل در چند سال اخیر» را امتحان کن.

> **محدودیت:** این فقط یک خانوار است و 42 هفته تست. «rolling بهتر است» یک شاهد است، نه قانون. در پروژه‌ی واقعی چند سری را با هم ارزیابی کن.

<a id="sec-6"></a>

## چطور درست ارزیابی کنیم

- **همیشه روی آینده:** نرخ عبور را هرگز روی همان داده‌ای که quantile از آن ساخته شد حساب نکن.
- **walk-forward** برای روش‌هایی که با زمان به‌روز می‌شوند.
- **دو معیار با هم:** نرخ عبور (کمتر یا بیشتر از هدف؟) و گشادی (آیا گشاد نیست؟). معیار رسمی که این دو را یکجا می‌سنجد **[pinball loss](12-glossary.md#term-pinball-loss)** است (برای مدل‌های quantile)؛ فرمولش پایین همین بخش است.
- **بدترین ماه یا بدترین گروه را هم گزارش کن،** نه فقط نرخ کلی. نرخ کلی خوب می‌تواند الگوی فصلی بد را پنهان کند.
- **عدم‌قطعیت:** با `n` مشاهده‌ی مستقل، خطای استاندارد نرخ تقریباً `sqrt(p * (1 - p) / n)` است. اگر مشاهده‌ها به هم وابسته باشند (مثل روزهای پشت‌سرهم)، بزرگ‌تر است.

</div>

![شکل pinball loss برای q برابر 0.5، 0.8 و 0.9؛ سقفی که میانگین این زیان را کمینه می‌کند همان P80 است](figures/ch07_pinball.png)

<div dir="rtl">

زیان pinball را روی ده هفته‌ی فصل میانگین می‌گیریم و سقف c را می‌کشیم؛ کمینه‌ی منحنی همان quantile است.

</div>

<div class="lab" data-lab="pinball-q"></div>

<div dir="rtl">

pinball loss برای یک پیش‌بینی `p` از سطح `q` و مقدار واقعی `y` این است:

</div>

```text
loss = q * (y - p)        if y >= p   (under-predicted)
loss = (1 - q) * (p - y)  if y < p    (over-predicted)
```

<div dir="rtl">

مثال با `q = 0.8` و `p = 50`: اگر `y = 60` باشد زیان `0.8 * 10 = 8` است، و اگر `y = 40` باشد `0.2 * 10 = 2`. تصور کن برای برق ماهانه بودجه می‌بندی و کم آوردن بودجه 4 برابر دردسرسازتر از اضافه آوردنش است: اگر سقف را خیلی پایین بگذاری زیاد کم می‌آوری و جریمه‌ی سنگین (`0.8`) می‌دهی؛ اگر خیلی بالا بگذاری هر ماه جریمه‌ی کوچکِ «گشادی» (`0.2`) می‌دهی. نقطه‌ی تعادلی که مجموع جریمه را کمینه می‌کند دقیقاً همان P80 است (شکل بالا).

<a id="sec-7"></a>

## اشتباهات رایج

- استفاده از `mean + 2 sd` روی داده‌ی چوله یا دارای پرت.
- گرد کردن به پایین یا به «نزدیک‌ترین» (نرخ عبور را بالا می‌برد).
- تاریخچه‌ی خیلی کوتاه برای quantile بالا (`P95` از 10 نمونه یعنی تقریباً بزرگ‌ترین مقدار).
- اشتباه گرفتن **روز ناقص** با **روز کم‌آلودگی** (اینجا با قانون 18 ساعت و 95٪ پوشش جلویش را گرفتیم).
- نادیده‌گرفتن [seasonality](12-glossary.md#term-seasonality) یا تغییر سطح؛ تغییر سطح را فقط پایش مداوم آشکار می‌کند.

<a id="sec-8"></a>

## تمرین‌ها

**تمرین 1.** بودجه‌ی `P95` (هدف نرخ عبور 5٪) را با پنجره‌ی 52 هفته برای برق خانوار بساز. به 5٪ می‌رسد؟

<details>
<summary dir="rtl">راه‌حل</summary>

در `code/ch07_exercises.py` (اجرا: `uv run python code/ch07_exercises.py`) فقط `0.95` را به `rolling_p` می‌دهیم. نتیجه (انتهای فصل): آشپزخانه 0.048 و سایر 0.048 عالی‌اند، اما رختشویی‌خانه و آبگرمکن/AC هر دو 0.119 هستند. با 42 هفته، خطای استاندارد حدود `sqrt(0.05 * 0.95 / 42) = 0.034` است، پس 0.119 حدود دو خطای استاندارد بالای هدف است: نشانه‌ای از drift در این دو دسته، ولی نه قطعی. quantile بالا به داده‌ی بیشتر و پایش دقیق‌تر نیاز دارد.

</details>

**تمرین 2.** طول پنجره (13، 26، 52 و 104 هفته) را برای `water_heater_ac` مقایسه کن.

<details>
<summary dir="rtl">راه‌حل</summary>

نرخ عبور با پنجره‌ی 13 هفته 0.238 است، با 26 هفته 0.214، با 52 هفته 0.262 و با 104 هفته 0.381؛ و میانگین بودجه از 88.7 به 80.8 می‌افتد. پنجره‌ی بلند دیرتر با سطح تازه سازگار می‌شود و سال‌های قدیمی با مصرف کمتر را هم نگه می‌دارد. پنجره‌ی خیلی کوتاه هم نوسان دارد، چون `P80` از 13 نمونه ناپایدار است. این یک مصالحه‌ی کلاسیک بین پایداری و تطبیق‌پذیری است؛ مقدار را با داده‌ی خودت انتخاب کن.

</details>

**تمرین 3.** تجربی نشان بده که `nice_ceiling` هیچ‌وقت زیر ورودی نمی‌رود، حداکثر 10٪ بالاتر می‌رود و یکنوا است (یعنی ورودی بزرگ‌تر هرگز خروجی کوچک‌تر نمی‌دهد).

<details>
<summary dir="rtl">راه‌حل</summary>

روی 100,000 عدد تصادفی (لگاریتم‌یکنواخت بین `0.001` و `10000`، یعنی اعداد کوچک و بزرگ در هر مرتبه‌ی بزرگی به نسبت مساوی انتخاب می‌شوند) آزمایش شد (خروجی انتهای فصل): هیچ‌وقت زیر ورودی نبود (`True`)، بیشترین اضافه 10.000٪ بود و رفتار یکنوا بود (`True`). دلیل نظری: گام `s` از `x / 10` بزرگ‌تر نیست و گرد کردن به بالا کمتر از یک گام اضافه می‌کند، پس نسبت اضافه حداکثر `s / x` است، یعنی 10٪. (نکته: آزمایش اثبات نیست. این یک property test است، یعنی خاصیتی را روی نمونه‌های تصادفی بررسی می‌کند؛ اطمینان می‌دهد، ولی قطعیت ریاضی نمی‌دهد.)

</details>

**تمرین 4 (داده‌ی فارسی).** برای سطح هشدار PM2.5 با روش «همان فصل»، طول تاریخچه را (1، 2، 3 و 5 سال) مقایسه کن. کدام را انتخاب می‌کنی؟

<details>
<summary dir="rtl">راه‌حل</summary>

اسکریپت `code/ch07_exercise_pm25_window.py` همین را اجرا می‌کند (خروجی انتهای فصل). نرخ عبور کلی با تاریخچه‌ی 1، 2، 3 و 5 ساله به‌ترتیب 0.098، 0.096، 0.084 و 0.063 است و بدترین ماه 0.17، 0.17، 0.16 و 0.13. تاریخچه‌ی کوتاه‌تر به هدف 0.10 نزدیک‌تر است، چون سطح آلودگی بعد از 2017 پایین آمده و تاریخچه‌ی بلند سال‌های آلوده‌تر را هم نگه می‌دارد (میانگین سطح از 43.9 تا 47.5 بالا می‌رود). از طرف دیگر، با یک سال تاریخچه، پنجره‌ی «`±1` ماه» فقط حدود 90 روز نمونه دارد و `P90` ناپایدار است. بدترین ماه با هیچ‌کدام از انتخاب‌ها زیر 0.13 نمی‌رود؛ یعنی طول تاریخچه مشکل اصلی را حل نمی‌کند. اگر مجبور باشم یکی را انتخاب کنم، دو سال را می‌گیرم: نرخ کلی تقریباً روی هدف است و پنجره‌ی «`±1` ماه» حدود 180 روز نمونه دارد.

</details>

</div>

<div dir="rtl">

خروجی تمرین‌های 1 تا 3 (از `code/ch07_exercises.py`):

</div>

```text
--- exercise 1: rolling 52-week P95, expected exceed rate 5% ---
kitchen          exceed=0.048  avg budget=19.3 kWh
laundry          exceed=0.119  avg budget=16.4 kWh
water_heater_ac  exceed=0.119  avg budget=104.8 kWh
other            exceed=0.048  avg budget=119.1 kWh

--- exercise 2: window length for water_heater_ac, P80 ---
last  13 weeks: exceed=0.238 avg budget=88.7
last  26 weeks: exceed=0.214 avg budget=91.6
last  52 weeks: exceed=0.262 avg budget=85.8
last 104 weeks: exceed=0.381 avg budget=80.8

--- exercise 3: nice_ceiling properties on 100000 random numbers ---
never below the input: True
largest overshoot: 10.000%
monotone: True
```

<div dir="rtl">

خروجی تمرین 4 (از `code/ch07_exercise_pm25_window.py`):

</div>

```text
last 1 year(s): exceed rate=0.098  worst month=0.17  best month=0.02  average level=43.9
last 2 year(s): exceed rate=0.096  worst month=0.17  best month=0.04  average level=44.0
last 3 year(s): exceed rate=0.084  worst month=0.16  best month=0.03  average level=45.1
last 5 year(s): exceed rate=0.063  worst month=0.13  best month=0.02  average level=47.5
```

<div dir="rtl">

<a id="sec-9"></a>

## منابع

- pandas، `Series.quantile`: <https://pandas.pydata.org/docs/reference/api/pandas.Series.quantile.html>
- numpy، `numpy.quantile` (فهرست `method`ها): <https://numpy.org/doc/stable/reference/generated/numpy.quantile.html>
- scipy، `median_abs_deviation`: <https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.median_abs_deviation.html>
- scipy، `trim_mean`: <https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.trim_mean.html>
- scipy، `mstats.winsorize`: <https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.mstats.winsorize.html>
- pandas، `DataFrame.resample`: <https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.resample.html>
- pandas، `read_parquet`: <https://pandas.pydata.org/docs/reference/api/pandas.read_parquet.html>
- داده‌ی آلودگی هوای تهران (Tehran-Airnow، مجوز اعلام نشده): <https://huggingface.co/datasets/hsn79m/Tehran-Airnow>
- داده‌ی مصرف برق: Hebrail و Berard، Individual Household Electric Power Consumption، UCI (CC BY 4.0): <https://doi.org/10.24432/C58K54>

</div>

<!-- nav-footer -->
---

<div dir="rtl">

قبلی: [فصل 6: تشخیص رفتار تکرارشونده با تلورانس](06-recurring-events.md) · [فهرست دوره](README.md) · بعدی: [فصل 8: احتمال‌هایی که بشود به آن‌ها اعتماد کرد (Calibration)](08-calibration.md)

<sub>[یادستان](https://yaadestan.com) — <bdi>https://yaadestan.com</bdi></sub>

</div>
<!-- /nav-footer -->

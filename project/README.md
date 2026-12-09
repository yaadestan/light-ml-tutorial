<div dir="rtl">

# پروژه‌ی واقعی: سرویس triage برای نظرهای مشتریان

</div>

<div dir="rtl">

> این آخرین بخش عملی آموزش است. به‌جای یک مثال تمیز، یک مسئله‌ی واقعی با داده‌ی واقعی فارسی (1.29 میلیون نظر مشتریان یک سرویس سفارش غذا) را از فایل خام تا سرویس زنده دنبال می‌کنیم. در هر چالش با یک **مشکل واقعی** روبه‌رو می‌شویم که در همین داده وجود دارد، آن را تشخیص می‌دهیم، اصلاح می‌کنیم و **عدد قبل و بعد** را از اجرای واقعی نشان می‌دهیم.

[برگشت به فهرست آموزش](../README.md)

<a id="sec-1"></a>

## داستان

شرکت فرضی ما یک سرویس سفارش غذا است. مشتری‌ها بعد از هر سفارش یک امتیاز و گاهی یک نظر می‌نویسند. تیم پشتیبانی نمی‌تواند همه‌ی نظرها را بخواند و می‌خواهد یک سرویس کوچک **نظرهای ناراضی را جدا کند و برایش بفرستد**. به این کار [triage](../12-glossary.md#term-triage) می‌گویند: مثل اورژانس بیمارستان، ورودی‌ها را بر اساس فوریت دسته‌بندی می‌کنیم تا نیروی محدود صرف مهم‌ترین‌ها شود. تو مهندسی هستی که باید این سرویس را بسازی؛ بک‌اند شرکت هم با [TypeScript](../12-glossary.md#term-typescript) نوشته شده است.

اگر فقط یک مدل آماده را روی داده‌ی تمیز اجرا می‌کردی، پروژه یک روز طول می‌کشید. ولی مشکل‌های واقعی جای دیگری‌اند. هفت چالش این پروژه همین‌هاست و هر کدام یک فایل جدا دارد:

- **داده‌ی کثیف (چالش 1):** مثلاً نظری که متنش خالی است، یا کلمه‌ای که به دو املا نوشته شده.
- **برچسبی که از جای دیگری آمده (چالش 2):** مثلاً مدلی که امتیاز ستاره را می‌بیند و «تقلب» می‌کند ([leakage](../12-glossary.md#term-leakage)).
- **تقسیم نادرست داده و خط پایه (چالش 3):** مثلاً آموزش روی نظرهای امسال و آزمون روی نظرهای پارسال، و مقایسه با روش‌های ساده.
- **[آستانه](../12-glossary.md#term-threshold) (threshold) که هزینه را نمی‌بیند (چالش 4):** مثلاً شکایتی که نادیده می‌ماند گران‌تر است از هشدار اشتباهی.
- **خطاهایی که فقط با چشم پیدا می‌شوند و پایش اولیه‌ی [drift](../12-glossary.md#term-drift) (چالش 5):** خواندن نمونه‌های غلط و بررسی ثبات مدل در طول زمان.
- **سرویسی که باید کنار کدهای دیگر بنشیند (چالش 6):** مدل Python باید داخل بک‌اند TypeScript کار کند.
- **جایگزینی ایمن مدل ([promotion](../12-glossary.md#term-promotion))، برگشت و مانیتورینگ زنده (چالش 7):** مقایسه با champion/challenger (مدل فعلی در برابر نامزد جدید)، rollback (برگشت به نسخه‌ی قبلی) و هشدار [رانش داده](../12-glossary.md#term-data-drift) وقتی دنیای واقعی عوض می‌شود.

ترتیب چالش‌ها مهم است.

<a id="sec-2"></a>

## نقشه‌ی چالش‌ها

| چالش | مشکلی که می‌بینیم | چیزی که یاد می‌گیریم | یک عدد کلیدی |
|---|---|---|---|
| [1. داده‌ی کثیف](01-messy-data.md) | ID متنی، نظر خالی، متن تکراری، املای ناهمگون، تغییر مقیاس امتیاز | بازرسی داده (audit: شمردن و دیدن مشکل‌ها قبل از هر کار دیگر)، نرمال‌سازی (یکسان‌کردن شکل متن)، آبشار ردیف‌ها (جدولی که نشان می‌دهد هر مرحله چند ردیف را حذف کرد) | 1,290,549 ردیف خام به 1,162,150 ردیف تمیز |
| [2. برچسب و نشت داده](02-labels-and-leakage.md) | [F1](../12-glossary.md#term-f1) (ترکیب دقت و پوشش) برابر 0.991 «بی‌دلیل» | [leakage](../12-glossary.md#term-leakage) (نشت جواب)، تکراری، [imbalance](../12-glossary.md#term-class-imbalance) (کمیاب بودن شکایت‌ها)، [برچسب](../12-glossary.md#term-label) مبهم | فقط متن: F1 برابر 0.717؛ با ستاره: 0.991 |
| [3. تقسیم و baseline](03-split-and-baselines.md) | کدام روش تقسیم؟ آیا مدل ارزش دارد؟ | تقسیم زمانی، [baseline](../12-glossary.md#term-baseline) (ساده‌ترین راه‌حل برای مقایسه)، آستانه روی [validation](../12-glossary.md#term-train-val-test) (بخش تنظیم) | Naive [Bayes](../12-glossary.md#term-bayes) (مدل آماری ساده) 0.826 در برابر مدل 0.861 |
| [4. threshold و calibration](04-threshold-and-calibration.md) | «از چه احتمالی به بالا بفرستیم؟» | [cost matrix](../12-glossary.md#term-cost-matrix) (جدول هزینه‌ی هر نوع اشتباه)، reliability (آیا «70٪ مطمئنم» واقعاً 70٪ درست است؟)، [Brier](../12-glossary.md#term-brier-score)، [ECE](../12-glossary.md#term-ece) | هزینه‌ی 282 با 0.5 در برابر 117 با 0.14 |
| [5. تحلیل خطا و drift](05-errors-and-drift.md) | شکایت‌هایی که گرفته نمی‌شوند؛ «[false alarm](../12-glossary.md#term-false-alarm)»‌هایی که در واقع شکایت‌اند | [error analysis](../12-glossary.md#term-error-analysis) (خواندن دستی خطاها)، [PSI](../12-glossary.md#term-psi) (عددی که میزان تغییر یک توزیع را می‌سنجد)، [OOV](../12-glossary.md#term-oov) (کلمه‌هایی که مدل در آموزش ندیده) | 22٪ شکایت‌های دارای «ولی» از دست می‌روند |
| [6. بسته‌بندی و سرویس](06-package-and-serve.md) | مدل 2 مگابایتی، فقط در Python | [pruning](../12-glossary.md#term-pruning) (حذف وزن‌های کم‌اثر)، int8 (ذخیره‌ی هر وزن در یک بایت)، [parity test](../12-glossary.md#term-parity-test) (تستی که ثابت می‌کند Node و Python جواب یکسان می‌دهند)، سرویس Node | 81 کیلوبایت [JSON](../12-glossary.md#term-json)، اختلاف صفر با Python |
| [7. promotion و مانیتورینگ](07-promotion-and-monitoring.md) | مدل جدید بهتر است؟ اگر دنیا عوض شد؟ | paired [bootstrap](../12-glossary.md#term-bootstrap) (مقایسه‌ی دو مدل روی همان نمونه‌ها با نمونه‌گیری مکرر)، [registry](../12-glossary.md#term-registry) (فهرست نسخه‌های مدل و وضعیت‌شان)، PSI هفتگی | بازه‌ی تفاوت هزینه شامل صفر است: مدل را عوض نکن |

هر چالش همین قالب را دارد: **ماجرا** (مشکل از زبان تیم)، **مفاهیم** (هر چیزی که فصل لازم دارد، در چند جمله)، **کد** و خروجی واقعی آن، **تحلیل** (عدد قبل و بعد، و چرا)، **اشتباهات رایج** و **تمرین‌ها** با پاسخ تاشو. هر فصل خروجی‌ای می‌سازد که فصل بعد می‌خواند؛ پس نباید فصلی را جا بیندازی. اگر یک فصل را فقط ورق بزنی، حتماً «تحلیل نتیجه‌ها» و «اشتباهات رایج» آن را بخوان.

<a id="sec-3"></a>

## پیش‌نیازها

- راه‌اندازی محیط: [فصل 0](../00-setup.md) و ابزار داده: [فصل 0a](../00a-python-for-data.md).
- آمار و مبانی ML: [فصل 1](../01-stats-ml-fundamentals.md).
- مدل متنی [hashed](../12-glossary.md#term-hash) و آستانه (threshold): [فصل 2](../02-text-classification.md)؛ [calibration](../12-glossary.md#term-calibration): [فصل 8](../08-calibration.md)؛ چرخه‌ی عمر مدل: [فصل 9](../09-model-lifecycle.md)؛ پروژه‌ی کوچک قبلی: [فصل 10](../10-capstone.md).
- Node.js برای چالش 6: نسخه‌ی 24 یا بالاتر (ما با 24.21 آزمودیم؛ Node از این نسخه فایل `.ts` را مستقیم اجرا می‌کند، [راه‌اندازی](../00-setup.md)).

در هر چالش مفاهیم لازم را دوباره در چند جمله یادآوری می‌کنیم و برای جزئیات به فصل مربوط لینک می‌دهیم.

<a id="sec-4"></a>

## داده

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

هشدار اندازه: فایل 476 مگابایت است و بار اول دانلود طول می‌کشد. مرحله‌ی `p00_prepare.py` فقط ستون‌های لازم را می‌خواند و یک فایل [Parquet](../12-glossary.md#term-parquet) حدود 94 مگابایتی می‌سازد.

**فایل `vendors.csv`.** این فایل (اطلاعات فروشگاه‌ها: عنوان، نوع، آدرس، امتیاز) هم دانلود می‌شود ولی **در این پروژه استفاده نمی‌شود**، عمداً. سرویس ما فقط متن یک نظر را می‌گیرد و مدل نباید به ویژگی‌ای تکیه کند که در لحظه‌ی درخواست نیست. از ستون `code` فقط به‌عنوان شناسه‌ی فروشگاه در `clean.parquet` (ستون `vendor`) نگه می‌داریم. اگر بخواهی ادامه بدهی، طبیعی‌ترین تمرین این است که با `code` دو جدول را join کنی و خطای مدل را به تفکیک `vendorType` ببینی. یادآوری: تقسیم train/test در چالش 3 بر پایه‌ی زمان است و فروشگاه را نمی‌شناسد.

**حریم خصوصی.** فایل شامل نام کوچک و شناسه‌ی مشتری است. `p00_prepare.py` نام را اصلاً نمی‌خواند و شناسه را بلافاصله با [hash](../12-glossary.md#term-hash) تبدیل به نام مستعار می‌کند. هیچ‌جا در این پروژه شناسه‌ی اصلی چاپ نمی‌شود. متن نظرها (که از کاربران واقعی‌اند) فقط به‌عنوان نمونه‌ی خطا و بدون ارجاع به فرد نمایش داده می‌شوند.

<a id="sec-5"></a>

## اجرای کامل

همه‌ی دستورها را از ریشه‌ی پروژه (پوشه‌ای که `pyproject.toml` در آن است) اجرا کن. زمان‌ها تقریبی‌اند و به ماشین بستگی دارند.

</div>

```bash
# Windows PowerShell only: first run  $env:PYTHONUTF8 = "1"   (otherwise Persian text may print as garbage)
uv run python code/project/p00_prepare.py              # ~15 s after the download
uv run python code/project/p01_clean.py                # ~1 min   -> outputs/project/clean.parquet
uv run python code/project/p02_labels_leakage.py       # ~1 min
uv run python code/project/p03_split_baselines.py      # ~2 min   -> outputs/project/split_sample.parquet
uv run python code/project/p04_threshold_calibration.py  # ~30 s
uv run python code/project/p05_error_analysis_drift.py # ~1 min
uv run python code/project/p06_package.py              # ~45 s    -> model.json, golden.json
node --test code/project/service/router.test.ts        # tests of the TypeScript service
node code/project/service/server.ts 8099               # run the service (stays in the foreground; Ctrl+C stops it — p07/p08 read model.json directly)
uv run python code/project/p07_promotion.py            # ~40 s
uv run python code/project/p08_monitoring.py           # ~50 s
uv run python code/project/p09_exercises.py            # ~2 min  (solutions of the exercises)
uv run python code/project/p10_label_quality.py        # ~1 min  (label quality section of challenge 2; needs p01 and p03)
```

<div dir="rtl">

ترتیب مهم است، چون هر اسکریپت فایلی را می‌خواند که اسکریپت قبلی ساخته است.

همه‌ی نتایج با `seed = 42` ثابت‌اند. اگر اجرا کنی، باید همان اعدادی را ببینی که در متن آمده است. اگر نسخه‌ی کتابخانه‌ها یا سیستم‌عامل با ما فرق داشته باشد، ممکن است رقم سوم اعشار کمی جابه‌جا شود. اگر اختلاف بزرگ‌تر بود، جایی از مسیر را متفاوت اجرا کرده‌ای.

اسکریپت `p09_exercises.py` جواب تمرین‌های همه‌ی چالش‌هاست. بخش چالش 6 آن به خروجی `p06` نیاز دارد:

- اگر `p06` را هنوز اجرا نکرده‌ای، بخش‌های چالش 1 تا 5 درست چاپ می‌شوند و در بخش چالش 6 پیامی می‌بینی که می‌گوید اول `p06_package.py` را اجرا کن.
- اگر `p01` یا `p03` اجرا نشده باشد، اسکریپت از همان اول با پیام روشن می‌ایستد.

<a id="sec-6"></a>

## ساختار فایل‌ها

</div>

```text
code/common.py                 shared by all chapters of the course: seed 42, data and output folders
code/project/
  plib.py                      shared helpers: normalization, hashed features, metrics, PSI
  p00_prepare.py               read CSV, hash customer ids, cache Parquet
  p01_clean.py                 audit + cleaning with a row waterfall
  p02_labels_leakage.py        label analysis, leakage, duplicates, imbalance, label noise
  p03_split_baselines.py       splits, baselines, a threshold promise over time
  p04_threshold_calibration.py cost-based threshold, reliability, calibration
  p05_error_analysis_drift.py  error analysis, a failed fix, drift table
  p06_package.py               prune + int8 + model.json + golden.json
  served.py                    loads model.json in Python (exact parity with the live TS service)
  p07_promotion.py             champion vs challenger, registry, rollback
  p08_monitoring.py            weekly monitor, simulated drift, retrain decision
  p09_exercises.py             solutions of all exercises
  p10_label_quality.py         annotator agreement (toy), model vs label kappa, learning curve
  service/router.ts            scoring core (same output as Python)
  service/server.ts            HTTP service
  service/router.test.ts       parity and HTTP tests (node:test)
  service/bench.ts             timing
```

<div dir="rtl">

<a id="sec-7"></a>

## چه چیزهایی «واقعی» و چه چیزهایی «ساختگی»‌اند

برای صداقت، این‌ها را از اول بگوییم:

- **واقعی:** همه‌ی نظرها، امتیازها، دوره‌های زمانی، اعداد و جدول‌های تحلیل و مشکلات داده (ID متنی، تکراری‌ها، تغییر مقیاس، برچسب مبهم).
- **ساختگی:** هزینه‌ی خطاها در چالش 4 (1 و 8 واحد)؛ drift املایی در چالش 7 (شبیه‌سازی شده و در متن هم گفته شده)؛ نام نسخه‌ها در دموی [registry](../12-glossary.md#term-registry).
- **قضاوت دستی کوچک:** خواندن ده نمونه‌ی false alarm در چالش 5؛ فقط ده مورد است و نباید تعمیم داده شود.
- **محدودیت:** هیچ برچسب انسانی «این نظر شکایت است» نداریم؛ برچسب ما از امتیاز مشتری می‌آید. به همین دلیل بخشی از «خطاهای» مدل در واقع خطای برچسب‌اند (چالش 2 و 5). در [چالش 2](02-labels-and-leakage.md#label-quality) می‌بینی اگر برچسب انسانی داشتیم، کیفیتش را چطور (توافق و کاپا) و هزینه‌اش را چطور می‌سنجیدیم.

<a id="sec-8"></a>

## اشتباهاتی که این پروژه می‌خواهد از آن‌ها جلوگیری کند

اگر فقط یک جمله بخواهیم بگوییم: **قبل از اینکه به یک عدد خوب افتخار کنی، بپرس چرا خوب است.** هر چالش یک نمونه از این پرسش است.

</div>

<a id="sec-9"></a>

<div dir="rtl">

## منابع

</div>

<div dir="rtl">

- داده: [SnappFood comments and vendors](https://huggingface.co/datasets/fibonacciai/SnappFood-comments-vendors) (Apache-2.0 طبق کارت مجموعه‌داده)
- Node.js — [Running TypeScript natively](https://nodejs.org/api/typescript.html)
- scikit-learn — [مستندات نسخه‌ی 1.9](https://scikit-learn.org/stable/)

</div>

<!-- nav-footer -->
---

<div dir="rtl">

قبلی: [فصل 10: پروژه‌ی پایانی، مسیریاب نظرات فارسی (Review Router)](../10-capstone.md) · [فهرست دوره](../README.md) · بعدی: [چالش 1 — داده‌ی خام همیشه کثیف است](01-messy-data.md)

<sub>[یادستان](https://yaadestan.com) — <bdi>https://yaadestan.com</bdi></sub>

</div>
<!-- /nav-footer -->

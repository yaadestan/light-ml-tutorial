<div dir="rtl">

# آموزش عملی مدل‌های سبک یادگیری ماشین

> این آموزش متعلق به وب‌سایت [یادستان](https://yaadestan.com) است (نشانی: <bdi>https://yaadestan.com</bdi>).

یک آموزش قدم‌به‌قدم و کاملاً عملی که یاد می‌دهد چطور مدل‌های کوچک و سریع یادگیری ماشین را از صفر بسازی، درست ارزیابی کنی و داخل یک سرویس واقعی بگذاری. همه‌ی مثال‌ها با داده‌ی عمومی و رایگان‌اند و تا جایی که ممکن بوده، داده‌ی **فارسی** است: نظرهای مشتریان، عنوان خبرها، نام‌های فارسی و آلودگی هوای تهران.

برای رفتن مستقیم به فهرست کامل مطالب، به بخش [فهرست کامل](#toc) برو.

<a id="what"></a>

## این آموزش چیست؟

«مدل سبک» یعنی مدلی که چند کیلوبایت تا چند مگابایت جا می‌گیرد، روی CPU (پردازنده‌ی معمولی کامپیوتر) و در چند میلی‌ثانیه (هزارم ثانیه) جواب می‌دهد، دلیل تصمیمش را می‌شود دید و داخل خود سرویس اجرا می‌شود؛ بدون [GPU](12-glossary.md#term-gpu) و بدون سرور جدا. در این آموزش یاد می‌گیری کجا یک [rule](12-glossary.md#term-rule) (قاعده‌ی دستی ساده، مثل «اگر متن این کلمه را داشت…») یا یک آمار ساده کافی است، کجا یک مدل کوچک لازم است و چطور بفهمی که کدام درست است.

هر فصل همین ساختار را دارد: هدف، شهود با یک مثال کوچک، کدی که همان لحظه اجرا می‌کنی، ارزیابی درست، اشتباه‌های رایج، و تمرین با پاسخ تاشو. عددهایی که در متن می‌بینی خروجی همان کدهایی هستند که کنار متن آمده‌اند ([seed](12-glossary.md#term-seed) ثابت 42).

<a id="who"></a>

## برای چه کسی است؟

مخاطب این دوره یک توسعه‌دهنده‌ی JavaScript/TypeScript است (مثلاً با بک‌اند و [TypeScript](12-glossary.md#term-typescript) کار می‌کند). مقایسه‌ی کنار هم Python و TypeScript در فصل 0a و کد TS در فصل‌های 9 و 10 و پروژه برای همین خواننده نوشته شده‌اند؛ اگر TypeScript نمی‌شناسی، ستون TS را نادیده بگیر. فرض ما این است که برنامه‌نویسی بلدی، ولی ابزارهای داده در پایتون و ریاضیات و آمار پشت یادگیری ماشین را نمی‌دانی. چیزی از قبل لازم نداری: پایتون برای داده، آمار و مبانی ML را همین‌جا از صفر یاد می‌گیری.

<a id="outcome"></a>

## در پایان چه چیزی می‌توانی بسازی؟

- طبقه‌بندی متن فارسی که وقتی مطمئن نیست جواب نمی‌دهد.
- تطبیق فازی و یکی‌کردن نام‌های نوشته‌شده به شکل‌های مختلف.
- تشخیص ناهنجاری و پیش‌بینی عددهای آینده (سری زمانی) همراه با بازه‌ی خطایی که واقعاً مقدار واقعی در آن می‌افتد.
- تشخیص رفتار تکرارشونده، پیشنهاد سقف و بودجه با صدک‌ها (مثل «90٪ روزها زیر این عدد است»)، و احتمال‌های [calibrated](12-glossary.md#term-calibration) (احتمال‌هایی که واقعاً با درصد درست‌بودن مدل می‌خوانند).
- چرخه‌ی عمر مدل: نسخه‌بندی داده، ارتقا و بازگشت مدل، پایش [drift](12-glossary.md#term-data-drift) (افت کیفیت وقتی رفتار کاربران عوض می‌شود) و حفظ حریم خصوصی.
- بردن مدل کوچک به یک سرویس TypeScript/Node با تست.
- یک پروژه‌ی واقعی کامل (دسته‌بندی و اولویت‌بندی خودکار یا [triage](12-glossary.md#term-triage) نظرهای مشتریان) با مشکل‌های واقعی داده و راه‌حل‌شان.

<a id="prereq"></a>

## پیش‌نیازها

- برنامه‌نویسی در حد یک مهندس نرم‌افزار؛ آشنایی با TypeScript/JavaScript کمک می‌کند، چون فصل‌های 0a، 9، 10 و پروژه مقایسه و کد TS دارند (بدون آن هم می‌شود؛ ستون TS را رد کن).
- لازم نیست از قبل پایتون برای داده، آمار یا ریاضیات یادگیری ماشین بلد باشی.
- یک ترمینال، فضای خالی کافی برای داده‌ها (چند صد مگابایت برای داده‌های معمولی و جمعاً حدود 1 تا 1.5 گیگابایت اگر داده‌ی بزرگ را هم بگیری؛ اندازه‌ی دقیق هر داده در `--list` هست)، و اینترنت برای دانلود اولیه.

<a id="setup"></a>

## راه‌اندازی قدم‌به‌قدم

</div>

<div dir="rtl">

ما از [uv](12-glossary.md#term-uv) (<bdi>[مستندات](https://docs.astral.sh/uv/)</bdi>) استفاده می‌کنیم؛ همه‌ی کدها با Python 3.14.7 اجرا و آزمایش شده‌اند. فایل `pyproject.toml` شرط `requires-python >=3.12` دارد، اما ما فقط نسخه‌ی 3.14.7 را آزمایش کرده‌ایم؛ اگر پایتون مناسب نداشته باشی، uv خودش می‌تواند آن را نصب کند.

**1. نصب uv**

Windows (PowerShell):

</div>

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

<div dir="rtl">

Linux و macOS:

</div>

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

<div dir="rtl">

**2. گرفتن پروژه و نصب وابستگی‌ها**

اگر پوشه‌ی آموزش را هنوز نداری، آن را با git بگیر (یا از صفحه‌ی GitHub مخزن، فایل ZIP را دانلود و باز کن) و وارد پوشه شو:

</div>

```bash
git clone https://github.com/yaadestan/light-ml-tutorial.git
cd light-ml-tutorial
```

<div dir="rtl">

بعد، از ریشه‌ی همین پوشه (جایی که `pyproject.toml` هست):

</div>

```bash
uv sync
```

<div dir="rtl">

این دستور یک محیط مجازی `.venv` با همه‌ی کتابخانه‌ها می‌سازد ([scikit-learn](12-glossary.md#term-scikit-learn) 1.9.1، [pandas](12-glossary.md#term-pandas) 3.1.2، [polars](12-glossary.md#term-polars) 2.2.0، statsmodels 0.15.0، statsforecast 2.0.1، [MAPIE](12-glossary.md#term-mapie) 1.6.0 و غیره).

**3. فقط Windows (قبل از اولین اجرا):** بعضی اسکریپت‌ها متن فارسی چاپ می‌کنند. در خود کنسول ویندوز معمولاً مشکلی نیست، ولی وقتی خروجی را به فایل یا pipe می‌فرستی (مثلاً `> out.txt`) یا از ابزار دیگری اجرا می‌کنی، پایتون ممکن است با `UnicodeEncodeError` متوقف شود. برای جلوگیری، در همان پنجره‌ی PowerShell این را بزن (فقط برای همان پنجره اثر دارد):

</div>

```powershell
$env:PYTHONUTF8 = "1"
```

<div dir="rtl">

**4. اجرای اولین اسکریپت**

</div>

```bash
uv run python code/ch00_rule_vs_model.py
```

<div dir="rtl">

همه‌ی اسکریپت‌ها را از ریشه‌ی پوشه‌ی آموزش اجرا کن (`uv run python code/<name>.py`).

**5. اختیاری:** برای بخش‌های TypeScript (فصل‌های 9 و 10 و پروژه) Node.js نسخه‌ی 24 یا بالاتر لازم است؛ این نسخه فایل `.ts` را مستقیم اجرا می‌کند (آزمایش‌شده با Node 24.21). خروجی Python این بخش باید قبلاً ساخته شده باشد، پس اول اسکریپت خروجی گرفتن از مدل را اجرا می‌کنیم.

</div>

```bash
node --version
uv run python code/ch09_06_export.py   # first export the model JSON (outputs/ch09/)
node code/ch09_score.ts
```

<div dir="rtl">

<a id="data"></a>

## دانلود داده‌ها

داده‌ها داخل مخزن نیستند (به‌جز نسخه‌های کوچک و دارای مجوز آزاد در پوشه‌ی `datasets/`). ابزار `code/get_data.py` آن‌ها را از منبع رسمی می‌گیرد، [SHA-256](12-glossary.md#term-sha-256) را بررسی می‌کند، دانلود نیمه‌کاره را ادامه می‌دهد و در صورت خطا راهنمای دانلود دستی را چاپ می‌کند.

</div>

```bash
uv run python code/get_data.py --list                  # datasets with size and licence
uv run python code/get_data.py sms-spam bike-sharing   # only the named datasets
uv run python code/get_data.py all                     # everything except the large ones
uv run python code/get_data.py all --include-large     # everything, including SnappFood (about 476 MB)
uv run python code/get_data.py --verify                # only check the files on disk
```

<div dir="rtl">

لازم نیست از قبل چیزی بگیری: هر اسکریپت اگر داده را نیابد، خودش دانلودش می‌کند. هر فصل هم یک جعبه‌ی «داده‌ها» دارد که آدرس دقیق و روش دانلود دستی را می‌گوید. با `LIGHTML_OFFLINE=1` شبکه کاملاً غیرفعال می‌شود و فقط از `data/` و `datasets/` خوانده می‌شود.

<a id="run"></a>

## کد هر فصل را چطور اجرا کنم؟

کدهای فصل N در `code/chNN_*.py` هستند و داخل متن فصل هم کامل چاپ شده‌اند. اسکریپت‌های پروژه‌ی واقعی در `code/project/` هستند (`uv run python code/project/p00_prepare.py`). بعضی اسکریپت‌ها در اجرای اول چند دقیقه طول می‌کشند (خواندن فایل بزرگ یا آموزش مدل)؛ نتیجه در `data/` یا `outputs/` کش می‌شود و اجراهای بعدی سریع‌اند. تست‌های بخش TypeScript:

</div>

```bash
# first run the Python steps that create outputs/project/model.json
# (p00 ... p06, see project/README.md), then:
cd code/project/service
node --test
```

<div dir="rtl">

<a id="chapters"></a>

## فهرست فصل‌ها و زمان برآوردی

زمان‌ها برآورد است (خواندن، اجرا و تمرین)، نه اندازه‌گیری دقیق.

</div>

| Chapter | Topic (one line) | Hours |
|---|---|---|
| [Introduction](00-introduction.md) | Course map, how to study | 0.5 |
| [0 Setup](00-setup.md) | Environment, light-model mindset, rule vs stats vs model | 1.5 |
| [0a Python for data](00a-python-for-data.md) | numpy, pandas, polars, matplotlib for a TS developer | 3 |
| [0b Helpers and files](00b-helpers-and-files.md) | common.py, data download engine, reference list of helper files | 1.5 |
| [1 Fundamentals](01-stats-ml-fundamentals.md) | Statistics, probability, splits, metrics, baselines | 4 |
| [2 Text classification](02-text-classification.md) | Hashed n-grams + linear model, abstain, Persian normalization | 3.5 |
| [3 Fuzzy matching](03-fuzzy-matching.md) | RapidFuzz, blocking, clustering, entity resolution | 3 |
| [4 Anomaly detection](04-anomaly-detection.md) | Robust z-score, seasonal buckets, IsolationForest | 3.5 |
| [5 Forecasting](05-forecasting.md) | ETS, MSTL, backtest, forecast gate, conformal intervals | 4 |
| [6 Recurring events](06-recurring-events.md) | Cadence detection with tolerance, next-date prediction | 3 |
| [7 Quantile suggestions](07-quantile-suggestions.md) | Percentiles, robust summaries, friendly rounding | 2.5 |
| [8 Calibration](08-calibration.md) | Calibrated probabilities, thresholds for a business cost | 3.5 |
| [9 Model lifecycle](09-model-lifecycle.md) | Versioning, promotion, drift, privacy, export to TS/ONNX | 4 |
| [10 Capstone](10-capstone.md) | End-to-end Persian review router | 3 |
| [Real project](project/README.md) | Review triage service in 7 parts | 8 |
| [11 What next](11-what-next.md) | When light models stop being enough | 1.5 |
| [Glossary](12-glossary.md) | All terms with links to where they are taught | reference |

<div dir="rtl">

مجموع حدود 50 ساعت است؛ با روزی دو ساعت، حدود سه هفته و نیم.

<a id="path"></a>

## مسیر یادگیری

ترتیب فصل‌ها عمدی است: هر فصل فقط از چیزهایی استفاده می‌کند که قبلاً آموزش داده شده یا همان‌جا در یکی دو جمله توضیح داده شده است. پس اگر تازه‌کار هستی، به همین ترتیب جلو برو:

1. مقدمه و راه‌اندازی، 2. پایتون برای داده (0a) و راهنمای توابع کمکی (0b)، 3. آمار و مبانی ML، 4. فصل‌های 2 تا 8 که هرکدام یک نوع مدل سبک را آموزش می‌دهند، 5. چرخه‌ی عمر مدل (فصل 9)، 6. به‌ترتیب: فصل 10 (capstone)، بعد پروژه‌ی واقعی، بعد فصل 11 («بعد از این چه؟») و در پایان فصل 12 (واژه‌نامه)؛ این همان ترتیبی است که پیوندهای «قبلی/بعدی» پایین هر فصل دنبال می‌کنند.

مسیرهای کوتاه‌تر (متن و سرویس Node، سری زمانی و پایش، یا دیدن سریع نتیجه‌ی عملی در [production](12-glossary.md#term-production) و پروژه‌ی واقعی) در [مقدمه](00-introduction.md#sec-7) آمده‌اند. اصطلاحی را نمی‌دانی؟ [واژه‌نامه](12-glossary.md) را باز کن؛ هر اصطلاح به جایی که آموزش داده شده پیوند دارد.

<a id="datasets"></a>

## داده‌های استفاده‌شده، مجوز و منبع

همه‌ی داده‌ها عمومی و رایگان‌اند. مجوزها را همان‌طور که در منبع آمده نوشته‌ایم؛ «not stated» یعنی منبع مجوزی ذکر نکرده و ما آن را فقط برای آموزش استفاده می‌کنیم. هیچ داده‌ی بانکی، اعتباری یا مربوط به تقلب در آموزش نیست.

</div>

| Name | Language | Source | Licence | Download | Chapters | Offline copy in `datasets/` |
|---|---|---|---|---|---|---|
| `dksf-sentiment` | fa | [Hugging Face: hezarai/sentiment-dksf](https://huggingface.co/datasets/hezarai/sentiment-dksf) | not stated (educational use) | 3.7 MB | 0, 0a, 1, 2, 10 | no |
| `pn-summary` | fa | [Hugging Face: HooshvareLab/pn_summary](https://huggingface.co/datasets/HooshvareLab/pn_summary) | MIT (per card) | 89.6 MB | 2, 11 | no |
| `arman-ner` | fa | [GitHub: HaniehP/PersianNER](https://github.com/HaniehP/PersianNER) | academic research use only | 1.9 MB | 3 | no |
| `tehran-pm25` | fa | [Hugging Face: hsn79m/Tehran-Airnow](https://huggingface.co/datasets/hsn79m/Tehran-Airnow) | not stated (educational use) | 24.0 MB | 4, 5, 7 | no |
| `snappfood-comments` | fa | [Hugging Face: fibonacciai/SnappFood-comments-vendors](https://huggingface.co/datasets/fibonacciai/SnappFood-comments-vendors) | Apache-2.0 (per card) | 476.3 MB (large) | 6, 8, project | no |
| `sms-spam` | en | [UCI 228](https://archive.ics.uci.edu/dataset/228/sms+spam+collection) | CC BY 4.0 | 203 KB | 1, 2, 9 | yes |
| `bike-sharing` | en | [UCI 275](https://archive.ics.uci.edu/dataset/275/bike+sharing+dataset) | CC BY 4.0 | 280 KB | 0a, 1, 5 | yes |
| `nab` | en | [GitHub: numenta/NAB](https://github.com/numenta/NAB) | MIT | 1.9 MB | 4 | yes |
| `abt-buy` | en | [Leipzig benchmark datasets](https://dbs.uni-leipzig.de/research/projects/benchmark-datasets-for-entity-resolution) | CC BY 4.0 | 135 KB | 3 | yes |
| `online-retail-ii` | en | [UCI 502](https://archive.ics.uci.edu/dataset/502/online+retail+ii) | CC BY 4.0 | 45.6 MB | 6 | no |
| `household-power` | en | [UCI 235](https://archive.ics.uci.edu/dataset/235/individual+household+electric+power+consumption) | CC BY 4.0 | 20.6 MB | 7 | no |
| `telco-churn` | en | [GitHub: IBM/telco-customer-churn-on-icp4d](https://github.com/IBM/telco-customer-churn-on-icp4d) | not stated (educational use) | 970 KB | 1, 8, 11 | no |

<div dir="rtl">

یادداشت‌های مجوز:

- مخزن فقط نسخه‌ی کوچک داده‌هایی را دارد که مجوزشان صراحتاً اجازه‌ی بازنشر می‌دهد (`datasets/`، هرکدام با `LICENSE.txt` و ارجاع). بقیه فقط از منبع رسمی دانلود می‌شوند و بازنشر نمی‌شوند.
- ArmanPersoNER فقط برای پژوهش و آموزش است. مجوز داده‌های Hugging Face همان است که در کارت هر مجموعه‌داده آمده؛ ممکن است با شرایط منبع اصلی تفاوت داشته باشد.
- نظرهای SnappFood شامل نام و شناسه‌ی مشتری است. کد ما آن‌ها را بلافاصله هش یا حذف می‌کند و هرگز چاپ نمی‌کند.
- اگر از داده‌ها در کار خودت استفاده می‌کنی، مجوز و ارجاع هر منبع را خودت بخوان.

<a id="trouble"></a>

## عیب‌یابی

- **MemoryError یا «paging file is too small»:** فایل‌های بزرگ (SnappFood، Online Retail II) حافظه‌ی زیادی می‌خواهند. برنامه‌های دیگر را ببند و دوباره اجرا کن؛ اجرای دوم معمولاً از کش سریع‌تر و سبک‌تر است. اسکریپت‌ها فقط ستون‌های لازم را می‌خوانند.
- **خطای certificate هنگام دانلود:** ابزار دانلود اگر `truststore` نصب باشد از گواهی‌های سیستم‌عامل استفاده می‌کند (در `uv sync` نصب می‌شود). پشت proxy شرکتی یا VPN هم دانلود دستی را امتحان کن.
- **اجرای اول کند است:** خواندن فایل Excel (xlsx) یا آموزش مدل چند دقیقه طول می‌کشد؛ نتیجه کش می‌شود. حذف کش: پوشه‌ی `data/<name>/` یا `outputs/`.
- **جای کش‌ها:** `data/<dataset>/` (فایل‌های دانلودشده و فایل‌های کش [parquet](12-glossary.md#term-parquet)) و `outputs/` (نمودارها و خروجی مدل). هر دو در `.gitignore` هستند و هر زمان بخواهی می‌توانی پاکشان کنی.
- **دانلود دستی:** اگر `get_data.py` به سایتی نرسید، خودش آدرس هر فایل و نام مقصد را چاپ می‌کند؛ فایل را در `data/<name>/` بگذار و `--verify` بزن.
- **چاپ فارسی در ویندوز خراب است یا `UnicodeEncodeError` می‌گیری:** در PowerShell بزن <bdi>`$env:PYTHONUTF8 = "1"`</bdi> و دوباره اجرا کن (در Git Bash: <bdi>`export PYTHONUTF8=1`</bdi>).

<a id="report"></a>

## گزارش مشکل

اگر خروجی کدی با متن نمی‌خواند، لینکی خراب است یا جمله‌ای مبهم است، در issue tracker مخزن این آموزش یا از طریق فرم تماس وب‌سایت [یادستان](https://yaadestan.com) گزارش کن. بنویس: فصل و عنوان بخش، دستوری که اجرا کردی، خروجی کامل (یا عدد متفاوت)، سیستم‌عامل و نسخه‌ی پایتون.

<a id="toc"></a>

## فهرست کامل

</div>

<div dir="rtl">

- **[مقدمه: این دوره چیست و چطور از آن بیشترین استفاده را ببری](00-introduction.md)**
  - [1. این دوره چیست؟](00-introduction.md#sec-1)
  - [2. «مدل سبک» یعنی چه و چرا مهم است؟](00-introduction.md#sec-2)
  - [3. تا آخر دوره چه می‌توانی بسازی؟](00-introduction.md#sec-3)
  - [4. فصل به فصل، و چرا به این ترتیب](00-introduction.md#sec-4)
  - [5. نقشه‌ی سفر](00-introduction.md#sec-5)
  - [6. داده‌هایی که استفاده می‌کنیم](00-introduction.md#sec-6)
  - [7. چطور مطالعه کنی](00-introduction.md#sec-7)
  - [8. اگر به مشکل خوردی](00-introduction.md#sec-8)
  - [9. شروع کنیم](00-introduction.md#sec-9)
- **[فصل 0: راه‌اندازی و ذهنیت «مدل سبک»](00-setup.md)**
  - [1. راه‌اندازی محیط](00-setup.md#setup-env)
  - [2. ذهنیت «مدل سبک»](00-setup.md#light-mindset)
  - [3. آزمایش: rule، آمار و مدل کوچک روی نظرهای فارسی](00-setup.md#experiment)
  - [4. اشتباه‌های رایج](00-setup.md#sec-4)
  - [5. تمرین‌ها](00-setup.md#sec-5)
  - [6. نقشه‌ی مسیر یادگیری](00-setup.md#sec-6)
  - [منابع](00-setup.md#sec-7)
- **[فصل 0a: پایتون برای داده، مخصوص برنامه‌نویس TypeScript](00a-python-for-data.md)**
  - [1. اسکریپت یا notebook؟](00a-python-for-data.md#script-vs-notebook)
  - [2. پایتون در مقابل TypeScript](00a-python-for-data.md#py-vs-ts)
  - [3. numpy: آرایه‌ها و محاسبه‌ی برداری](00a-python-for-data.md#numpy)
  - [4. DataFrame: pandas و polars کنار هم](00a-python-for-data.md#dataframe)
  - [5. matplotlib: یک نمودار](00a-python-for-data.md#matplotlib)
  - [6. اشتباه‌های رایج](00a-python-for-data.md#sec-6)
  - [7. تمرین‌ها](00a-python-for-data.md#sec-7)
  - [منابع](00a-python-for-data.md#sec-8)
- **[فصل 0b: راهنمای کامل توابع کمکی و فایل‌های مشترک پروژه](00b-helpers-and-files.md)**
  - [1. چرا توابع کمکی را جدا کرده‌ایم؟](00b-helpers-and-files.md#why-helpers)
  - [2. ساخت `code/common.py` از صفر](00b-helpers-and-files.md#common-py)
  - [3. موتور دانلود و راستی‌آزمایی داده](00b-helpers-and-files.md#data-engine)
  - [4. فهرست کامل فایل‌های کمکی فصل‌ها](00b-helpers-and-files.md#chapter-helpers)
  - [5. فایل‌های کمکی پروژه‌ی پایانی](00b-helpers-and-files.md#project-helpers)
  - [6. الگوی پیشنهادی برای پروژه‌ی شخصی خودت](00b-helpers-and-files.md#build-your-own)
- **[فصل 1: آمار و مبانی ML از صفر](01-stats-ml-fundamentals.md)**
  - **[بخش الف: توصیف داده با آمار](01-stats-ml-fundamentals.md#sec-1)**
  - [میانگین در برابر median](01-stats-ml-fundamentals.md#mean-vs-median)
  - [Variance و standard deviation](01-stats-ml-fundamentals.md#variance-std)
  - [Percentile و quantile](01-stats-ml-fundamentals.md#quantile)
  - [آمار robust: MAD، IQR، trimmed mean و breakdown point](01-stats-ml-fundamentals.md#robust-statistics)
  - [توزیع‌ها و histogram](01-stats-ml-fundamentals.md#distributions)
  - [همبستگی (correlation)](01-stats-ml-fundamentals.md#correlation)
  - **[بخش ب: احتمال، Bayes و sigmoid](01-stats-ml-fundamentals.md#sec-2)**
  - [احتمال، احتمال شرطی و independence](01-stats-ml-fundamentals.md#probability)
  - [قضیه‌ی Bayes](01-stats-ml-fundamentals.md#bayes)
  - [تابع sigmoid و log-odds](01-stats-ml-fundamentals.md#sigmoid)
  - **[بخش ج: n-gram، متن را عدد کنیم](01-stats-ml-fundamentals.md#sec-3)**
  - [واژگان ML: model، feature، label، parameter، hyperparameter](01-stats-ml-fundamentals.md#vocabulary)
  - [n-gram](01-stats-ml-fundamentals.md#ngram)
  - [فارسی، ZWNJ و نرمال‌سازی](01-stats-ml-fundamentals.md#zwnj)
  - **[بخش د: Split، leakage، overfitting، cross-validation](01-stats-ml-fundamentals.md#sec-4)**
  - [train / validation / test](01-stats-ml-fundamentals.md#train-val-test)
  - [Split زمانی](01-stats-ml-fundamentals.md#temporal-split)
  - [Data leakage](01-stats-ml-fundamentals.md#leakage)
  - [Overfitting و underfitting](01-stats-ml-fundamentals.md#overfitting)
  - [Cross-validation](01-stats-ml-fundamentals.md#cross-validation)
  - **[بخش هـ: معیارهای ارزیابی، baseline و seasonality](01-stats-ml-fundamentals.md#sec-5)**
  - [ماتریس درهم‌ریختگی (confusion matrix)](01-stats-ml-fundamentals.md#confusion-matrix)
  - [Accuracy و چرا گاهی دروغ می‌گوید](01-stats-ml-fundamentals.md#accuracy)
  - [Precision، recall و F1](01-stats-ml-fundamentals.md#precision-recall)
  - [Threshold، ROC-AUC و PR-AUC](01-stats-ml-fundamentals.md#roc-pr)
  - [خطای پیش‌بینی عددی: MAE، RMSE، MAPE، WAPE، MASE](01-stats-ml-fundamentals.md#regression-metrics)
  - [Baseline: هر پروژه از اینجا شروع می‌شود](01-stats-ml-fundamentals.md#baseline)
  - [Seasonality و trend](01-stats-ml-fundamentals.md#seasonality)
  - **[اشتباه‌های رایج](01-stats-ml-fundamentals.md#sec-6)**
  - **[تمرین‌ها](01-stats-ml-fundamentals.md#sec-7)**
  - **[چک‌لیست قبل از رفتن به فصل بعد](01-stats-ml-fundamentals.md#sec-8)**
  - **[منابع](01-stats-ml-fundamentals.md#sec-9)**
- **[فصل 2: طبقه‌بندی متن فارسی با n-gramهای هش‌شده و یک مدل خطی](02-text-classification.md)**
  - [1. شهود: متن چطور عدد می‌شود؟](02-text-classification.md#text-to-numbers)
  - [2. نرمال‌سازی متن فارسی](02-text-classification.md#normalize-fa)
  - [3. داده‌ی اصلی: عنوان خبرهای فارسی (PnSummary)](02-text-classification.md#pnsummary)
  - [4. threshold و abstain](02-text-classification.md#threshold-abstain)
  - [5. نظرهای فارسی دیجی‌کالا و اسنپ‌فود: دام split رسمی](02-text-classification.md#dksf-split)
  - [6. مثال انگلیسی: SMS Spam، دو کلاس و class imbalance](02-text-classification.md#sec-6)
  - [7. چک‌لیست ارزیابی درست](02-text-classification.md#sec-7)
  - [8. اشتباه‌های رایج](02-text-classification.md#sec-8)
  - [9. تمرین‌ها](02-text-classification.md#sec-9)
  - [منابع](02-text-classification.md#sec-10)
- **[فصل 3: تطبیق فازی نام‌ها، entity resolution و خوشه‌بندی](03-fuzzy-matching.md)**
  - [1. شهود: چرا == کافی نیست](03-fuzzy-matching.md#er-intuition)
  - [2. گام اول: معیارهای شباهت روی مثال‌های کوچک فارسی](03-fuzzy-matching.md#similarity-measures)
  - [3. ساختن benchmark فارسی با truth دقیق](03-fuzzy-matching.md#er-benchmark)
  - [4. گام دوم: وصل کردن query به فهرست master](03-fuzzy-matching.md#linking)
  - [5. گام سوم: dedupe یک ستون کثیف (خوشه‌بندی)](03-fuzzy-matching.md#dedupe-clustering)
  - [6. مثال واقعی انگلیسی: Abt-Buy](03-fuzzy-matching.md#sec-6)
  - [7. چک‌لیست و اشتباه‌های رایج](03-fuzzy-matching.md#sec-7)
  - [8. تمرین‌ها](03-fuzzy-matching.md#sec-8)
  - [منابع](03-fuzzy-matching.md#sec-9)
- **[فصل 4: تشخیص ناهنجاری مقاوم (Robust Anomaly Detection)](04-anomaly-detection.md)**
  - [چیزی که تا آخر فصل می‌سازی](04-anomaly-detection.md#sec-1)
  - [شهود](04-anomaly-detection.md#sec-2)
  - [داده: آلودگی ساعتی هوای تهران](04-anomaly-detection.md#sec-3)
  - [طراحی ارزیابی (قبل از کد)](04-anomaly-detection.md#anomaly-eval)
  - [کد اصلی](04-anomaly-detection.md#sec-5)
  - [ناهنجاری‌های واقعی: فقط نگاه می‌کنیم، حکم صادر نمی‌کنیم](04-anomaly-detection.md#sec-6)
  - [یک baseline برای هر entity: ایستگاه‌ها](04-anomaly-detection.md#sec-7)
  - [مثال دوم: NAB، با برچسب واقعی](04-anomaly-detection.md#nab)
  - [نکات production](04-anomaly-detection.md#sec-9)
  - [اشتباه‌های رایج](04-anomaly-detection.md#sec-10)
  - [تمرین‌ها](04-anomaly-detection.md#sec-11)
  - [جمع‌بندی](04-anomaly-detection.md#sec-12)
  - [منابع](04-anomaly-detection.md#sec-13)
- **[فصل 5: پیش‌بینی سری زمانی (Time-Series Forecasting)](05-forecasting.md)**
  - [چیزی که تا آخر فصل می‌سازی](05-forecasting.md#sec-1)
  - [شهود](05-forecasting.md#sec-2)
  - [داده: PM2.5 روزانه‌ی تهران](05-forecasting.md#sec-3)
  - [1. backtest پایه](05-forecasting.md#sec-4)
  - [2. ETS با statsmodels](05-forecasting.md#sec-5)
  - [3. نوروز: رویداد شناخته‌شده را اول اندازه بگیر](05-forecasting.md#known-events)
  - [4. یک مدل سبک: ridge روی ویژگی‌های تقویمی و سطح اخیر](05-forecasting.md#ridge-light)
  - [5. forecast gate: فقط وقتی نشان بده که می‌ارزد](05-forecasting.md#forecast-gate)
  - [6. بازه‌ی پیش‌بینی و پوشش واقعی](05-forecasting.md#prediction-intervals)
  - [7. مثال دوم: دوچرخه‌های اشتراکی (دو دام)](05-forecasting.md#sec-10)
  - [چک‌لیست تولید](05-forecasting.md#sec-11)
  - [اشتباه‌های رایج](05-forecasting.md#sec-12)
  - [تمرین‌ها](05-forecasting.md#sec-13)
  - [جمع‌بندی](05-forecasting.md#sec-14)
  - [منابع](05-forecasting.md#sec-15)
- **[فصل 6: تشخیص رفتار تکرارشونده با تلورانس](06-recurring-events.md)**
  - [شهود: چرا نمی‌شود فقط گفت «هر 7 روز»؟](06-recurring-events.md#cadence-intuition)
  - [کد 1: خودِ آشکارساز (و چهار مثال دست‌ساز)](06-recurring-events.md#sec-2)
  - [کد 2: آزمودن روی داده‌ای که جوابش را می‌دانیم](06-recurring-events.md#sec-3)
  - [داده‌ی واقعی 1 (فارسی): نظرهای تکراری مشتری‌ها در اسنپ‌فود](06-recurring-events.md#sec-4)
  - [داده‌ی دوم (انگلیسی): خریدهای تکراری در Online Retail II](06-recurring-events.md#sec-5)
  - [چرا دو داده، دو نتیجه؟](06-recurring-events.md#sec-6)
  - [چطور درست ارزیابی کنیم](06-recurring-events.md#sec-7)
  - [اشتباهات رایج](06-recurring-events.md#sec-8)
  - [تمرین‌ها](06-recurring-events.md#sec-9)
  - [منابع](06-recurring-events.md#sec-10)
- **[فصل 7: پیشنهاد سقف و آستانه با quantile](07-quantile-suggestions.md)**
  - [چرا quantile؟ (و چرا نه «میانگین + دو انحراف معیار»)](07-quantile-suggestions.md#why-quantile)
  - [چند مفهوم قبل از شروع](07-quantile-suggestions.md#quantile-concepts)
  - [کد 1: لوازم پایه روی یک مثال دست‌ساز](07-quantile-suggestions.md#sec-3)
  - [داده‌ی فارسی: آلودگی هوای تهران (PM2.5)](07-quantile-suggestions.md#sec-4)
  - [داده‌ی دوم (انگلیسی): بودجه‌ی هفتگی برق یک خانوار](07-quantile-suggestions.md#sec-5)
  - [چطور درست ارزیابی کنیم](07-quantile-suggestions.md#sec-6)
  - [اشتباهات رایج](07-quantile-suggestions.md#sec-7)
  - [تمرین‌ها](07-quantile-suggestions.md#sec-8)
  - [منابع](07-quantile-suggestions.md#sec-9)
- **[فصل 8: احتمال‌هایی که بشود به آن‌ها اعتماد کرد (Calibration)](08-calibration.md)**
  - [چرا این فصل مهم است؟](08-calibration.md#sec-1)
  - [چند مفهوم کوتاه قبل از شروع](08-calibration.md#sec-2)
  - [داده‌ی فارسی: نظرهای اسنپ‌فود](08-calibration.md#sec-3)
  - [کد 1: داده، مدل‌ها و روش‌های calibration](08-calibration.md#sec-4)
  - [کد 2: threshold از روی هزینه، shadow mode و پایش در زمان](08-calibration.md#cost-threshold-shadow)
  - [داده‌ی دوم (جدولی): ریزش مشتری مخابرات (Telco)](08-calibration.md#telco)
  - [چطور درست ارزیابی کنیم (چک‌لیست)](08-calibration.md#sec-7)
  - [اشتباهات رایج](08-calibration.md#sec-8)
  - [تمرین‌ها](08-calibration.md#sec-9)
  - [منابع](08-calibration.md#sec-10)
- **[فصل 9: چرخه‌ی عمر مدل در production](09-model-lifecycle.md)**
  - [نقشه‌ی فصل و ترتیب اجرا](09-model-lifecycle.md#sec-1)
  - [1. نسخه‌بندی داده: shard‌های immutable، manifest و checksum](09-model-lifecycle.md#versioning)
  - [2. split زمانی و benchmark منجمد](09-model-lifecycle.md#sec-3)
  - [3. champion / challenger: چه موقع مدل جدید جای قبلی را بگیرد؟](09-model-lifecycle.md#champion-challenger)
  - [4. Shadow deployment](09-model-lifecycle.md#shadow)
  - [5. مانیتورینگ drift](09-model-lifecycle.md#drift)
  - [6. حریم خصوصی: masking و k-anonymity](09-model-lifecycle.md#privacy)
  - [7. فرستادن مدل به یک سرویس TypeScript](09-model-lifecycle.md#ts-serving)
  - [چک‌لیست ارزیابی درست](09-model-lifecycle.md#sec-9)
  - [اشتباهات رایج](09-model-lifecycle.md#sec-10)
  - [تمرین‌ها](09-model-lifecycle.md#sec-11)
  - [منابع](09-model-lifecycle.md#sec-12)
- **[فصل 10: پروژه‌ی پایانی، مسیریاب نظرات فارسی (Review Router)](10-capstone.md)**
  - [سناریو](10-capstone.md#sec-1)
  - [پیش‌نیازها](10-capstone.md#sec-2)
  - [فایل‌ها](10-capstone.md#sec-3)
  - [1. نرمال‌سازی فارسی](10-capstone.md#fa-normalization-capstone)
  - [2. ویژگی‌ها: hashing trick](10-capstone.md#hashing-trick)
  - [3. داده: انضباط به‌جای خوش‌بینی](10-capstone.md#sec-6)
  - [4. مدل، calibration، abstain، rule و گزارش نهایی](10-capstone.md#sec-7)
  - [5. همتای TypeScript](10-capstone.md#ts-twin)
  - [چک‌لیست انتشار (چیزهایی که این پروژه رعایت کرد)](10-capstone.md#sec-9)
  - [اشتباهات رایج](10-capstone.md#sec-10)
  - [تمرین‌ها](10-capstone.md#sec-11)
  - [منابع](10-capstone.md#sec-12)
- **[پروژه‌ی واقعی: سرویس triage برای نظرهای مشتریان](project/README.md)**
  - [داستان](project/README.md#sec-1)
  - [نقشه‌ی چالش‌ها](project/README.md#sec-2)
  - [پیش‌نیازها](project/README.md#sec-3)
  - [داده](project/README.md#sec-4)
  - [اجرای کامل](project/README.md#sec-5)
  - [ساختار فایل‌ها](project/README.md#sec-6)
  - [چه چیزهایی «واقعی» و چه چیزهایی «ساختگی»‌اند](project/README.md#sec-7)
  - [اشتباهاتی که این پروژه می‌خواهد از آن‌ها جلوگیری کند](project/README.md#sec-8)
  - [منابع](project/README.md#sec-9)
- **[چالش 1 — داده‌ی خام همیشه کثیف است](project/01-messy-data.md)**
  - [ماجرا](project/01-messy-data.md#sec-1)
  - [مفاهیم این فصل](project/01-messy-data.md#sec-2)
  - [قدم صفر: خواندن فایل و پنهان‌کردن اطلاعات شخصی](project/01-messy-data.md#pii-hash)
  - [قدم اول: بازجویی و پاک‌سازی](project/01-messy-data.md#sec-4)
  - [خواندن خروجی: هفت یافته](project/01-messy-data.md#sec-5)
  - [نتیجه: آبشار ردیف‌ها](project/01-messy-data.md#sec-6)
  - [اشتباهات رایج](project/01-messy-data.md#sec-7)
  - [تمرین‌ها](project/01-messy-data.md#sec-8)
  - [منابع](project/01-messy-data.md#sec-9)
- **[چالش 2 — برچسب از کجا آمده؟ نشت داده، تکراری‌ها و برچسب نویزی](project/02-labels-and-leakage.md)**
  - [ماجرا](project/02-labels-and-leakage.md#sec-1)
  - [مفاهیم این فصل (هر کدام با یک مثال کوچک)](project/02-labels-and-leakage.md#concepts)
  - [فایل کمکی `plib.py`: ویژگی‌ها و معیارها](project/02-labels-and-leakage.md#plib)
  - [کد](project/02-labels-and-leakage.md#sec-3)
  - [تحلیل نتیجه‌ها](project/02-labels-and-leakage.md#sec-4)
  - [اشتباهات رایج](project/02-labels-and-leakage.md#sec-5)
  - [تمرین‌ها](project/02-labels-and-leakage.md#sec-6)
  - [منابع](project/02-labels-and-leakage.md#sec-7)
- **[چالش 3 — تقسیم زمانی و baseline‌هایی که شکستشان سخت است](project/03-split-and-baselines.md)**
  - [ماجرا](project/03-split-and-baselines.md#sec-1)
  - [مفاهیم این فصل](project/03-split-and-baselines.md#sec-2)
  - [داده و تقسیم](project/03-split-and-baselines.md#sec-3)
  - [تحلیل نتیجه‌ها](project/03-split-and-baselines.md#sec-4)
  - [اشتباهات رایج](project/03-split-and-baselines.md#sec-5)
  - [تمرین‌ها](project/03-split-and-baselines.md#sec-6)
  - [منابع](project/03-split-and-baselines.md#sec-7)
- **[چالش 4 — threshold را هزینه تعیین می‌کند، و احتمال‌ها باید راست بگویند](project/04-threshold-and-calibration.md)**
  - [ماجرا](project/04-threshold-and-calibration.md#sec-1)
  - [مفاهیم این فصل](project/04-threshold-and-calibration.md#concepts)
  - [تحلیل نتیجه‌ها](project/04-threshold-and-calibration.md#sec-3)
  - [اشتباهات رایج](project/04-threshold-and-calibration.md#sec-4)
  - [تمرین‌ها](project/04-threshold-and-calibration.md#sec-5)
  - [منابع](project/04-threshold-and-calibration.md#sec-6)
- **[چالش 5 — تحلیل خطا و drift: مدل کجا اشتباه می‌کند و آیا زمان آن را خراب می‌کند؟](project/05-errors-and-drift.md)**
  - [ماجرا](project/05-errors-and-drift.md#sec-1)
  - [مفاهیم این فصل](project/05-errors-and-drift.md#concepts)
  - [تحلیل نتیجه‌ها](project/05-errors-and-drift.md#sec-3)
  - [اشتباهات رایج](project/05-errors-and-drift.md#sec-4)
  - [تمرین‌ها](project/05-errors-and-drift.md#sec-5)
  - [منابع](project/05-errors-and-drift.md#sec-6)
- **[چالش 6 — مدل را کوچک کنیم و در یک سرویس TypeScript بنشانیم](project/06-package-and-serve.md)**
  - [ماجرا](project/06-package-and-serve.md#sec-1)
  - [مفاهیم این فصل](project/06-package-and-serve.md#sec-2)
  - [قدم اول: آموزش، هرس، کوانتیزه و خروجی JSON](project/06-package-and-serve.md#prune-quantize)
  - [قدم دوم: کد TypeScript](project/06-package-and-serve.md#sec-4)
  - [اشتباهات رایج](project/06-package-and-serve.md#sec-5)
  - [تمرین‌ها](project/06-package-and-serve.md#sec-6)
  - [منابع](project/06-package-and-serve.md#sec-7)
- **[چالش 7 — مدل جدید بیاید یا نه؟ promotion، rollback و مانیتورینگ](project/07-promotion-and-monitoring.md)**
  - [ماجرا](project/07-promotion-and-monitoring.md#sec-1)
  - [مفاهیم این فصل](project/07-promotion-and-monitoring.md#concepts)
  - [بخش اول: champion در برابر challenger](project/07-promotion-and-monitoring.md#promotion-rule)
  - [بخش دوم: مانیتورینگ و یک drift شبیه‌سازی‌شده](project/07-promotion-and-monitoring.md#sec-4)
  - [جمع‌بندی پروژه](project/07-promotion-and-monitoring.md#sec-5)
  - [اشتباهات رایج](project/07-promotion-and-monitoring.md#sec-6)
  - [تمرین‌ها](project/07-promotion-and-monitoring.md#sec-7)
  - [منابع](project/07-promotion-and-monitoring.md#sec-8)
- **[فصل 11: بعد از این چه؟ کجا مدل سبک کافی نیست](11-what-next.md)**
  - [1. اول سؤال درست](11-what-next.md#sec-1)
  - [2. آزمایش: مدل سبک در برابر دو مدل «سنگین‌تر»](11-what-next.md#light-vs-heavy)
  - [3. جایی که درخت‌ها واقعاً می‌درخشند: داده‌ی جدولی](11-what-next.md#sec-3)
  - [4. نقشه‌ی گام‌های بعدی](11-what-next.md#sec-4)
  - [5. نمودار تصمیم](11-what-next.md#sec-5)
  - [6. چک‌لیست: «باید از مدل سبک فراتر بروم؟»](11-what-next.md#sec-6)
  - [7. اشتباه‌های رایج](11-what-next.md#sec-7)
  - [8. تمرین‌ها](11-what-next.md#sec-8)
  - [9. جمع‌بندی](11-what-next.md#sec-9)
  - [منابع](11-what-next.md#sec-10)
- **[واژه‌نامه](12-glossary.md)**
  - <span dir="ltr">[A](12-glossary.md#letter-a) · [B](12-glossary.md#letter-b) · [C](12-glossary.md#letter-c) · [D](12-glossary.md#letter-d) · [E](12-glossary.md#letter-e) · [F](12-glossary.md#letter-f) · [G](12-glossary.md#letter-g) · [H](12-glossary.md#letter-h) · [I](12-glossary.md#letter-i) · [J](12-glossary.md#letter-j) · [K](12-glossary.md#letter-k) · [L](12-glossary.md#letter-l) · [M](12-glossary.md#letter-m) · [N](12-glossary.md#letter-n) · [O](12-glossary.md#letter-o) · [P](12-glossary.md#letter-p) · [Q](12-glossary.md#letter-q) · [R](12-glossary.md#letter-r) · [S](12-glossary.md#letter-s) · [T](12-glossary.md#letter-t) · [U](12-glossary.md#letter-u) · [V](12-glossary.md#letter-v) · [W](12-glossary.md#letter-w) · [Z](12-glossary.md#letter-z)</span>
  - [فهرست فارسی (الفبایی)](12-glossary.md#fa-index)

</div>

<div dir="rtl">

---

این آموزش متعلق به وب‌سایت [یادستان](https://yaadestan.com) است (نشانی: <bdi>https://yaadestan.com</bdi>).

## مجوز

متن، تصویرها، انیمیشن‌ها، آزمایشگاه‌ها و کدهای این آموزش با مجوز عمومی [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/deed.fa) منتشر شده‌اند. متن کامل مجوز در فایل [LICENSE](LICENSE) است.

یعنی هر کسی، حتی برای کار تجاری، می‌تواند این مطالب را کپی کند، بازنشر کند، ترجمه کند یا تغییر دهد، به شرط اینکه **منبع را ذکر کند**:

- نام منبع: «آموزش یادگیری ماشین سبک، [یادستان](https://yaadestan.com)»
- لینک به همین آموزش یا به <bdi>https://yaadestan.com</bdi>
- اگر مطلب را تغییر داده‌ای، این را هم بگو.

داده‌های پوشه‌ی `datasets/` شامل این مجوز نیستند؛ هرکدام مجوز منبع خودش را دارد (بخش «داده‌های استفاده‌شده، مجوز و منبع» بالا).

</div>

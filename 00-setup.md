<div dir="rtl">

# فصل 0: راه‌اندازی و ذهنیت «مدل سبک»

> **هدف این فصل:** محیط کار را آماده کنیم، اولین اسکریپت را اجرا کنیم و بفهمیم **چرا** اصلاً سراغ مدل‌های سبک می‌رویم. در پایان یک مقایسه‌ی عملی می‌بینی بین سه روش روی نظرهای واقعی فارسی: یک قاعده‌ی دستی ([rule](12-glossary.md#term-rule))، یک آمار ساده و یک مدل کوچک.

[فهرست دوره](README.md) · فصل قبل: [مقدمه](00-introduction.md) · فصل بعد: [00a، پایتون برای داده](00a-python-for-data.md)

</div>

---

<div dir="rtl">

<a id="setup-env"></a>

## 1. راه‌اندازی محیط

همه‌ی دوره با <bdi>[uv](12-glossary.md#term-uv)</bdi> اجرا می‌شود. uv ابزاری برای مدیریت بسته‌ها و پروژه‌های پایتون است. لازم نیست `pip` (ابزار قدیمی‌تر نصب کتابخانه‌های پایتون) یا `venv` را دستی بسازی. `uv` این کارها را خودش می‌کند:

- یک **محیط مجازی** (virtual environment) در پوشه‌ی `.venv` می‌سازد. این پوشه‌ای جداست که کتابخانه‌های همین پروژه را نگه می‌دارد تا با بقیه‌ی برنامه‌های سیستمت قاطی نشود.
- نسخه‌ی دقیق کتابخانه‌ها را از فایل `uv.lock` می‌خواند. کتابخانه یعنی کدِ آماده‌ای که دیگران نوشته‌اند و ما `import` می‌کنیم، مثل numpy یا scikit-learn. چون نسخه‌ها قفل‌اند، همه‌ی ما دقیقاً نسخه‌های یکسانی داریم.

پیش‌نیازها:

- <bdi>uv</bdi> نصب‌شده (نسخه‌ی مورد استفاده‌ی ما `0.13.9` بود). روش نصب برای Windows، Linux و macOS در [فهرست دوره](README.md#setup) آمده است.
- پایتون. ما با پایتون `3.14.7` کار کردیم و **همه‌ی کتابخانه‌های این دوره روی همین نسخه نصب و اجرا شدند**. اگر پایتون مناسبی نداشته باشی، خود `uv` آن را نصب می‌کند. ممکن است روزی برای نسخه‌ی جدید پایتون هنوز بسته‌ی آماده‌ی نصب (wheel) نباشد. wheel یعنی بسته‌ی از پیش ساخته‌شده؛ اگر نباشد، ابزار نصب (`uv`) باید کتابخانه را روی دستگاه خودت کامپایل کند. در این حالت `uv python pin 3.12` را اجرا کن و دوباره `uv sync` بزن. ما به این کار نیاز پیدا نکردیم.

- (اختیاری) <bdi>Node.js</bdi> فقط برای بخش «اجرای مدل داخل [سرویس TypeScript](12-glossary.md#term-typescript)» در فصل‌های [9](09-model-lifecycle.md) و [10](10-capstone.md). ما با نسخه‌ی `v24.21.0` اجرا کردیم؛ نسخه‌ی 24 یا بالاتر لازم است.

**ترمینال:** دستورهای این دوره را در یک ترمینال می‌زنی. در ویندوز PowerShell یا Windows Terminal را باز کن و در macOS برنامه‌ی Terminal را. اول با `cd` وارد پوشه‌ی دوره شو (مثلاً `cd C:\Users\you\light-ml-tutorial`). بعد `ls` را بزن (در PowerShell: `dir`). اگر فایل `pyproject.toml` را در خروجی دیدی، در جای درست هستی. این پوشه «ریشه‌ی پروژه» است و هر دستور بعدی از همین‌جا اجرا می‌شود.

</div>

```bash
# run from the root of the light-ml-tutorial folder
uv sync                       # create .venv and install the locked versions
uv run python --version       # should print 3.14.x (or the version you pinned)
uv run python -c "import sklearn, pandas; print(sklearn.__version__, pandas.__version__)"
```

```text
Python 3.14.7
1.9.1 3.1.2
```

<div dir="rtl">

دستور اول (`uv sync`) در اجرای اول چند دقیقه طول می‌کشد، چون پایتون و کتابخانه‌ها را دانلود می‌کند. در این مدت فقط پیام پیشرفت می‌نویسد. دو خط بالا خروجی دو دستور بعدی‌اند.

چرا `uv run python` و نه فقط `python`؟ دستور ساده‌ی `python` از پایتون و کتابخانه‌های هر چیزی که روی سیستمت نصب است استفاده می‌کند و ممکن است نسخه‌هایش با متن فرق کند. `uv run` همان کار را داخل `.venv` پروژه و با نسخه‌های قفل‌شده انجام می‌دهد. شبیه فرق `node` با `npx` یا `npm run` در پروژه‌ی خودت است: نسخه‌ها از `package-lock.json` می‌آیند، نه از سیستم.

</div>

<details>
<summary dir="rtl">جواب</summary>

<div dir="rtl">

**خودآزمایی:** همکارت اسکریپت را با `python code/ch00_rule_vs_model.py` اجرا کرده و خطای `ModuleNotFoundError` گرفته است. محتمل‌ترین علت چیست و چه کند؟

**جواب:** آن `python` از `.venv` پروژه استفاده نکرده و کتابخانه‌های قفل‌شده را نمی‌بیند. باید از ریشه‌ی پروژه `uv sync` و بعد `uv run python code/...` را بزند.

</div>

</details>

<div dir="rtl">

اگر ترمینال نوشت `uv: command not found`، یعنی `uv` نصب نشده یا ترمینال را بعد از نصب نبسته و دوباره باز نکرده‌ای. نصب را از [فهرست دوره](README.md#setup) انجام بده، ترمینال را ببند و دوباره باز کن.

</div>

<div dir="rtl">

این‌ها نسخه‌هایی هستند که با `uv run` از خود پروژه خواندیم؛ همه‌ی عددهای دوره با همین نسخه‌ها به دست آمده‌اند:

</div>

| Library | Version |
|---|---|
| Python | 3.14.7 |
| [numpy](12-glossary.md#term-numpy) | 2.5.5 |
| [pandas](12-glossary.md#term-pandas) | 3.1.2 |
| [polars](12-glossary.md#term-polars) | 2.2.0 |
| scipy | 1.18.1 |
| scikit-learn | 1.9.1 |
| statsmodels | 0.15.0 |
| statsforecast | 2.0.1 |
| mapie | 1.6.0 |
| rapidfuzz | 3.14.7 |
| river | 0.27.0 |
| skl2onnx | 1.20.0 |
| onnxruntime | 1.32.0 |
| matplotlib | 3.11.2 |

<div dir="rtl">

همه‌ی این‌ها با `uv sync` نصب می‌شوند، ولی بیشترشان را همین الان لازم نداری. معنی هرکدام و اینکه کجا به کار می‌آید:

- **scipy:** کتابخانه‌ی توابع علمی و آماری (توزیع‌ها، آزمون‌های آماری). از [فصل 1](01-stats-ml-fundamentals.md) به بعد.
- **[scikit-learn](12-glossary.md#term-scikit-learn)** (در کد `sklearn`): مجموعه‌ی مدل‌های کلاسیک ML و ابزار ارزیابی. همین فصل از آن استفاده می‌کند.
- **statsmodels** و **statsforecast:** دو کتابخانه برای مدل‌های آماری سری زمانی (مثل ETS). در [فصل 5](05-forecasting.md).
- **mapie:** کتابخانه‌ای که دور یک مدل «بازه‌ی پیش‌بینی» می‌سازد (محدوده‌ای که مقدار واقعی با احتمال مشخص داخل آن می‌افتد؛ به آن [MAPIE](12-glossary.md#term-mapie) هم می‌گویند). در [فصل 5](05-forecasting.md).
- **[rapidfuzz](12-glossary.md#term-rapidfuzz):** محاسبه‌ی سریع شباهت دو رشته برای تطبیق نام‌های نزدیک به هم. در [فصل 3](03-fuzzy-matching.md).
- **[river](12-glossary.md#term-river):** کتابخانه‌ی «یادگیری آنلاین»، یعنی مدلی که با رسیدن هر نمونه‌ی تازه به‌روز می‌شود، و ابزار تشخیص drift روی جریان داده. در [فصل 9](09-model-lifecycle.md).
- **[ONNX](12-glossary.md#term-onnx):** یک فرمت فایل مستقل از زبان برای مدل‌ها. **skl2onnx** مدل sklearn را به این فرمت تبدیل می‌کند و **onnxruntime** فایل ONNX را اجرا می‌کند (مثلاً داخل Node). هر دو در [فصل 9](09-model-lifecycle.md).
- **matplotlib:** رسم نمودار. در [فصل 0a](00a-python-for-data.md#matplotlib).

### اجرای یک اسکریپت

همیشه از **ریشه‌ی پروژه** اجرا کن، با دستور `uv run python code/<نام فایل>.py`. اسکریپت‌ها داخل پوشه‌ی `code/` هستند. همه‌ی اسکریپت‌ها فایل کمکی `common.py` را با `import common` می‌خوانند (این فایل دانلود داده و [seed](12-glossary.md#term-seed) ثابت را انجام می‌دهد؛ ساخت آن از صفر در [فصل 0b](00b-helpers-and-files.md#common-py) آمده است). چون پایتون پوشه‌ی خود اسکریپت را به مسیر جستجوی importها اضافه می‌کند، هیچ تنظیم اضافه‌ای لازم نیست.

**نکته‌ی ویندوز:** کنسول ویندوز گاهی متن فارسی را خراب نشان می‌دهد یا خطای encoding می‌دهد. فقط بعضی از اسکریپت‌ها خودشان `sys.stdout.reconfigure(encoding="utf-8")` را اجرا می‌کنند. بقیه در کنسول درست چاپ می‌کنند، ولی اگر خروجی را به فایل یا دستور دیگری pipe کنی ممکن است خطای `UnicodeEncodeError` بدهند. پس بهتر است متغیر محیطی `PYTHONUTF8=1` را تنظیم کنی. این تنظیم فقط مشکل **کدگذاری** (encoding) ورودی و خروجی را حل می‌کند و فقط برای همان پنجره‌ی ترمینال می‌ماند. در PowerShell و در Git Bash دستورش این است:

</div>

```text
$env:PYTHONUTF8=1       # PowerShell
export PYTHONUTF8=1     # Git Bash
```

<div dir="rtl">

دو چیز را با این مشکل قاطی نکن، چون با `PYTHONUTF8` عوض نمی‌شوند. اول، وقتی یک لیست یا dict چاپ می‌کنی، پایتون هر عضو را با `repr` نشان می‌دهد و نویسه‌های نامرئی را با کد می‌نویسد؛ پس نیم‌فاصله در `print(['می‌شود'])` به شکل `\u200c` دیده می‌شود، ولی `print('می‌شود')` درست چاپ می‌شود. دوم، `json.dumps` به‌طور پیش‌فرض هر حرف غیر ASCII را به `\u062f` تبدیل می‌کند؛ برای فارسی `ensure_ascii=False` بده.

### ساختار پوشه‌ها

</div>

```text
light-ml-tutorial/
  README.md                 index and learning path
  00-setup.md ... 12-glossary.md   one file per chapter
  pyproject.toml, uv.lock   dependencies (uv)
  code/                     every runnable script (chXX_*.py, plus common.py)
  code/get_data.py          downloads + verifies every dataset (SHA-256), see --list
  code/datasets_registry.py the dataset list: URLs, hashes, licences
  code/project/             scripts of the real project (p00_prepare.py ... p08_monitoring.py)
  data/                     downloaded datasets (cache, git-ignored)
  datasets/                 small offline copies whose licence allows it (tracked)
  figures/                  the pictures used in the chapters
  project/                  the real project, one file per challenge
  notebooks/                Colab notebooks of the video series (notebooks/README.md)
  outputs/                  figures and exported artifacts (git-ignored)
```

<div dir="rtl">

داده‌ها را یک‌جا با `uv run python code/get_data.py all` بگیر. فهرست کامل با `--list` دیده می‌شود و مجموعه‌داده‌های خیلی بزرگ فقط با `--include-large` دانلود می‌شوند. اسکریپت دانلود چند کار را برایت انجام می‌دهد:

- هر فایل را با هش [SHA-256](12-glossary.md#term-checksum) بررسی می‌کند، یعنی از سالم‌بودن و تغییرنکردن فایل مطمئن می‌شود.
- دانلود نیمه‌تمام را ادامه می‌دهد.
- اگر سایت اصلی در دسترس نبود، از یک آدرس جایگزین (mirror) استفاده می‌کند.

اگر دانلود را فراموش کنی هم مشکلی نیست: اسکریپت‌ها خودشان با `common.dataset_dir` مجموعه‌داده‌ی لازم را می‌گیرند. اگر نمی‌خواهی هیچ دانلودی انجام شود، متغیر `LIGHTML_OFFLINE` را 1 کن (فقط برای همان پنجره‌ی ترمینال):

</div>

```text
$env:LIGHTML_OFFLINE="1"   # PowerShell
export LIGHTML_OFFLINE=1   # bash, Git Bash, macOS, Linux
```

<div dir="rtl">

در این حالت اسکریپت‌ها فقط از `data/` و `datasets/` می‌خوانند و اگر فایلی نباشد، به‌جای دانلود خطا می‌دهند. مجموعه‌داده‌های کوچکی که مجوزشان اجازه‌ی انتشار دوباره را می‌دهد، در پوشه‌ی `datasets/` هم هستند تا بدون اینترنت کار کنی.

پوشه‌های `data/` و `outputs/` در `.gitignore` هستند. یعنی [git](https://git-scm.com) (ابزار نسخه‌بندی کد) آن‌ها را در تاریخچه‌ی پروژه نمی‌گذارد. برای تو فقط یعنی «پوشه‌های دانلودی و خروجی‌اند و می‌شود پاکشان کرد».

</div>

---

<div dir="rtl">

<a id="light-mindset"></a>

## 2. ذهنیت «مدل سبک»

وقتی می‌گوییم <bdi>ML</bdi> (یادگیری ماشین)، یعنی ساختن برنامه‌ای که رفتارش را به‌جای قاعده‌های دستی از روی داده‌های نمونه یاد می‌گیرد. مثال: به‌جای اینکه خودت بنویسی «کلمه‌ی افتضاح یعنی منفی»، هزاران نظر برچسب‌خورده را به برنامه می‌دهی و خودش می‌فهمد کدام کلمه‌ها چقدر نشانه‌ی منفی‌اند. خیلی‌ها با شنیدن این اسم یاد مدل‌های بزرگ و [GPU](12-glossary.md#term-gpu) می‌افتند. ولی در محصول‌های واقعی، بخش بزرگی از «هوشی» که کاربر می‌بیند با چیزهای خیلی کوچک‌تر ساخته می‌شود:

- یک **rule** (قاعده‌ی دستی که خودت می‌نویسی): «اگر کلمه‌ی افتضاح در متن بود، منفی».
- یک **آمار ساده**: «[میانه](12-glossary.md#term-median)‌ی هزینه‌ی هفتگی به‌علاوه‌ی یک حاشیه‌ی اطمینان».
- یک **مدل سبک**: برنامه‌ای کوچک که وزن‌هایش را از روی داده یاد گرفته است. مثلاً یک [مدل خطی](12-glossary.md#term-linear-model) با چند ده هزار وزن که کل آن چند صد کیلوبایت است و داخل همان پروسه‌ی سرویس اجرا می‌شود. مدل خطی برای هر ورودی یک وزن دارد و نمره‌ی نهایی را با جمع وزن‌دار ورودی‌ها می‌سازد. جزئیاتش در [فصل 1](01-stats-ml-fundamentals.md#sigmoid) آمده؛ اینجا همین تصویر کافی است.

به همه‌ی این‌ها «مدل سبک» (light model) می‌گوییم. چهار دلیل خوب برای شروع از اینجا:

1. **توضیح‌پذیری (explainability):** برای یک مدل خطی می‌توانی دقیقاً بگویی کدام کلمه نمره را بالا برد. برای یک rule هم توضیح لازم نیست، چون خودت آن را نوشته‌ای.
2. **هزینه‌ی عملیاتی:** مدل چند صد کیلوبایتی را مثل یک فایل [JSON](12-glossary.md#term-json) داخل سرویس Node بارگذاری می‌کنی. GPU لازم نیست، سرویس جدا لازم نیست و شبکه هم لازم نیست. تأخیرش در حد میلی‌ثانیه است و تا وقتی سرویس بالاست، مدل هم بالاست.
3. **سرعت یادگیری و آزمایش:** آموزش روی لپ‌تاپ در چند ثانیه تمام می‌شود، پس می‌شود ده‌ها آزمایش کرد.
4. **ریسک کمتر:** رفتارش قابل‌پیش‌بینی و آزمون‌پذیر است و می‌شود آن را به نسخه‌ی قبلی برگرداند ([rollback](12-glossary.md#term-promotion)). در [فصل 9](09-model-lifecycle.md) نشان می‌دهیم چطور.

<a id="decision-ladder"></a>

### نردبان تصمیم

قبل از هر مدلی از پایین نردبان شروع کن. فقط وقتی یک پله بالا برو که **اندازه گرفته‌ای** پله‌ی پایین کافی نیست. پله‌ها از ساده به پیچیده:

| پله | چیست | مثال (تشخیص نظر منفی یا روز آلوده) | کجا یاد می‌گیری |
| --- | --- | --- | --- |
| 1. بدون مدل (خط پایه‌ی ثابت) | همیشه یک جواب ثابت می‌دهد: رایج‌ترین برچسب، یا میانه‌ی عددها | «همه‌ی نظرها مثبت‌اند» | [فصل 1](01-stats-ml-fundamentals.md) |
| 2. قاعده‌ی دستی | چند شرط ساده که خودت می‌نویسی؛ ارزان، قابل توضیح و قابل بررسی | «اگر نظر کلمه‌ی "افتضاح" داشت، منفی است» | همین فصل و فصل 2 |
| 3. آمار مقاوم | آماری که با چند عدد پرت خراب نمی‌شود: میانه، MAD، صدک‌ها | «روزی که آلودگی‌اش خیلی دورتر از میانه‌ی همیشگی است، غیرعادی است» | [فصل 4](04-anomaly-detection.md) و [فصل 7](07-quantile-suggestions.md) |
| 4. مدل سبک | مدل کوچکی که از داده یاد می‌گیرد، مثل مدل خطی روی تکه‌های متن یا ETS برای پیش‌بینی سری زمانی | «وزن هر کلمه را از هزاران نظر برچسب‌دار یاد بگیر» | [فصل 2](02-text-classification.md) و [فصل 5](05-forecasting.md) |
| 5. مدل بزرگ‌تر | مدل‌های سنگین‌تر مثل gradient boosting، embedding و ترنسفورمر | «یک مدل زبانی از پیش آموزش‌دیده» | [فصل 11](11-what-next.md) |

(لازم نیست اسم‌های پله‌ی 3 تا 5 را الان بلد باشی؛ هر کدام در فصل خودش از صفر توضیح داده می‌شود.)

هر پله باید **از پله‌ی قبلی بهتر باشد، روی یک مجموعه‌ی آزمون مشترک (test set) و با یک معیار مشخص**. اگر نبود، پله‌ی ساده‌تر برنده است؛ چون ساده‌تر یعنی کد کمتر، باگ کمتر و نگهداری ارزان‌تر. test set بخشی از داده است که فقط برای امتحان نهایی کنار می‌گذاریم و مدل هرگز آن را موقع یادگیری نمی‌بیند. در [فصل 1](01-stats-ml-fundamentals.md#train-val-test) کامل‌تر توضیح داده شده است.

</div>

![نردبان تصمیم: پنج پله از بدون مدل تا مدل بزرگ‌تر](figures/ch00_ladder.svg)

<div dir="rtl">

### هزینه‌ی واقعی ML در production

یک مدل فقط یک فایل نیست. با خودش این مسئله‌ها را می‌آورد و برای هر کدام باید از قبل جوابی داشته باشی. مثال: فرض کن مدل نظرهای مشتری را دسته‌بندی می‌کند و سه ماه بعد مشتری‌ها شروع می‌کنند به نوشتن اصطلاح‌های تازه. چه کسی می‌فهمد دقت مدل افتاده است؟

- **داده:** از کجا می‌آید؟ چطور نسخه‌بندی می‌شود؟ آیا اطلاعات شخصی دارد؟
- **ارزیابی:** با چه معیاری می‌فهمی مدل بهتر شده است؟ (در [فصل 1](01-stats-ml-fundamentals.md) معیارها را یاد می‌گیری.)
- **[drift](12-glossary.md#term-data-drift) (رانش):** وقتی دنیا عوض می‌شود (کاربرها، فصل‌ها، کمپین‌ها)، مدل کم‌کم بدتر می‌شود. چه کسی متوجه می‌شود؟
- **rollout** (جایگزینی نسخه‌ی قدیمی با جدید): مدل جدید را چطور بدون خطر جایگزین می‌کنی و در صورت مشکل چطور برمی‌گردی؟
- **خطا و اعتماد:** وقتی مدل مطمئن نیست چه می‌شود؟ «نمی‌دانم» گفتن ([abstain](12-glossary.md#term-abstain)) یک [ویژگی](12-glossary.md#term-feature) است، نه ضعف.

مدل بزرگ‌تر همه‌ی این هزینه‌ها را **بیشتر** می‌کند، نه کمتر. برای همین سؤال درست این نیست که «کدام مدل قوی‌تر است؟» سؤال درست این است: «کوچک‌ترین چیزی که کار را به اندازه‌ی کافی خوب انجام می‌دهد کدام است؟»

### یک مثال کوچک با دست

فرض کن می‌خواهی نظرهای مشتری‌ها را به «منفی» و «مثبت» تقسیم کنی (به این کار [sentiment analysis](12-glossary.md#term-sentiment) می‌گویند). ساده‌ترین rule ممکن این است: «اگر کلمه‌ی افتضاح در نظر بود، منفی؛ وگرنه مثبت». جدول زیر رفتار این rule را روی سه نظر نشان می‌دهد:

</div>

<div dir="rtl">

| Text | Rule: contains "افتضاح" -> negative, otherwise positive | Verdict |
|---|---|---|
| `افتضاح بود` | negative | correct |
| `عالی بود` | positive (no match, so the default) | correct |
| `اصلا افتضاح نبود، عالی بود` | negative | **wrong** ([negation](12-glossary.md#term-negation)) |

</div>

<div dir="rtl">

(این rule ابتدایی با rule آزمایش پایین فرق دارد: آنجا چند کلمه‌ی منفی و مثبت را می‌شماریم و اگر هیچ‌کدام نبود، جواب «منفی» است.)

این rule ساده و سریع است، ولی در نظر سوم شکست می‌خورد. کلمه‌ی «افتضاح» را پیدا می‌کند و به «نبود» توجهی ندارد، در حالی که «نبود» معنا را برعکس کرده است (نفی یا [negation](12-glossary.md#term-negation)).

آیا مدل خطی بهتر عمل می‌کند؟ برای جواب دادن باید بدانیم این مدل متن را چطور می‌بیند. پس سه مفهوم را همین‌جا در حد لازم می‌گوییم:

- **ویژگی‌ها (features):** مدل خطی متن را مستقیم نمی‌فهمد. ابتدا متن را به تعدادی عدد می‌شکنیم و به هر عدد یک وزن می‌دهیم. این عددها را ویژگی می‌نامیم.
- **[n-gram کاراکتری](12-glossary.md#term-char-ngram):** یعنی تکه‌های n حرفیِ پشت‌سرهم از متن. برای کلمه‌ی «کتاب» تکه‌های سه‌حرفی (`3-gram`) می‌شوند «کتا» و «تاب». هر تکه یک ویژگی است و می‌شماریم که چند بار در متن آمده. مزیتش این است که غلط املایی کوچک یا پسوند (مثل «کتاب‌ها») فقط چند تکه را عوض می‌کند و بقیه سر جایشان می‌مانند. توضیح کامل در [فصل 1](01-stats-ml-fundamentals.md#ngram) است.
- **وزن:** مدل در مرحله‌ی آموزش از روی هزاران نظر [برچسب](12-glossary.md#term-label)‌خورده یاد می‌گیرد کدام تکه نمره‌ی «مثبت» را بالا می‌برد (وزن مثبت) و کدام پایین می‌آورد (وزن منفی). نمره‌ی نهایی جمع وزن‌های تکه‌هایی است که در نظر آمده‌اند.

مدل خطی نفی را به‌صورت کامل نمی‌فهمد، چون ترتیب جمله را نمی‌بیند. اما اگر تکه‌هایی مثل «نبود» در داده‌های آموزشی بیشتر کنار نظرهای مثبت دیده شده باشند، وزن مثبت می‌گیرند و می‌توانند نمره‌ی «افتضاح» را جبران کنند. این‌که در عمل **چقدر** کمک می‌کند را فقط اندازه‌گیری می‌تواند بگوید. پس برویم سراغ آزمایش.

</div>

---

<div dir="rtl">

<a id="experiment"></a>

## 3. آزمایش: rule، آمار و مدل کوچک روی نظرهای فارسی

**مجموعه‌داده:** نظرهای کاربران دیجی‌کالا و اسنپ‌فود (`hezarai/sentiment-dksf` روی <bdi>Hugging Face</bdi>، سایتی که مجموعه‌داده‌ها و مدل‌های عمومی را میزبانی می‌کند). حدود 28 هزار نظر آموزشی داریم با سه برچسب: منفی، مثبت و خنثی. دستور `get_data.py dksf-sentiment` (یا خود اسکریپت) فایل‌های <bdi>[parquet](12-glossary.md#term-parquet)</bdi> را می‌گیرد. parquet یک فرمت فشرده‌ی ستونی برای جدول‌هاست؛ در [فصل 0a](00a-python-for-data.md) بیشتر می‌بینی. جزئیات در کادر «داده‌ها» پایین‌تر آمده است.

**مجوز:** صفحه‌ی مجموعه‌داده مجوزی اعلام نکرده است. بنابراین از آن فقط برای یادگیری استفاده کن و آن را جای دیگری منتشر نکن.

برای ساده ماندن، فعلاً فقط **منفی در برابر مثبت** را بررسی می‌کنیم و برچسب خنثی را کنار می‌گذاریم. مثل هر آزمایش ML، داده را دو بخش می‌کنیم:

- بخش **[train](12-glossary.md#term-train-val-test)**: روش‌ها از آن یاد می‌گیرند یا تنظیم می‌شوند.
- بخش **test**: فقط برای امتحان نهایی است، روی نظرهایی که روش قبلاً ندیده.

سه روش را مقایسه می‌کنیم:

1. **Rule:** هفت کلمه‌ی منفی و پنج کلمه‌ی مثبت که خودمان نوشته‌ایم. هر طرف که کلمه‌ی بیشتری در متن داشته باشد برنده است. اگر مساوی بود (از جمله وقتی هیچ‌کدام نیامده)، جواب «منفی» است. جست‌وجو به‌صورت «تکه‌ای از متن» است، پس `بد` در «بدتر» هم پیدا می‌شود. برای اینکه «بدتر» دو بار شمرده نشود (یک بار با `بدتر` و یک بار با `بد`)، کد هر تکه از متن را فقط یک بار می‌شمارد و کلمه‌ی طولانی‌تر را اول امتحان می‌کند؛ «عالیه» و «عالی» هم همین‌طورند.
2. **آمار ([lexicon](12-glossary.md#term-lexicon)):** برای هر کلمه یک نمره می‌سازیم که فقط از شمارش به دست می‌آید. جمع نمره‌ی کلمه‌های یک نظر تصمیم را می‌گیرد: جمع مثبت یعنی «مثبت» و جمع منفی یعنی «منفی». این روش «آموزش» پیچیده‌ای ندارد. نمره‌ی هر کلمه را بعد از این فهرست قدم‌به‌قدم حساب می‌کنیم.
3. **مدل سبک:** کار در چند قدم انجام می‌شود:
   - <bdi>[HashingVectorizer](12-glossary.md#term-hashing-trick)</bdi> متن را به [n-gramها](12-glossary.md#term-ngram)ی کاراکتری 2 تا 4 حرفی می‌شکند. برای «عالی»، `2-gram`ها «عا»، «ال» و «لی» هستند.
   - هش کردن یعنی هر تکه را با یک تابع ریاضی به یکی از 65536 خانه‌ی ثابت می‌فرستیم، بدون اینکه فهرست تکه‌ها را نگه داریم. نتیجه برای هر متن یک بردار (فهرستی از عددها) با 65536 درایه است که فقط چند ده‌تایش غیرصفر است.
   - بردار یا ماتریسی که بیشترِ درایه‌هایش صفر است [sparse](12-glossary.md#term-sparse) (تُنُک) نام دارد. کتابخانه‌ها فقط جای درایه‌های غیرصفر و مقدارشان را ذخیره می‌کنند، پس حافظه و زمان کمی می‌گیرد.
   - بعد <bdi>[LogisticRegression](12-glossary.md#term-logistic-regression)</bdi> برای هر خانه یک وزن یاد می‌گیرد (همان مدل خطی که بالا گفتیم).

   جزئیاتش در [فصل 2](02-text-classification.md) می‌آید؛ اینجا فقط ببین چقدر کوچک است.

</div>

<div dir="rtl">

#### نمره‌ی هر کلمه در lexicon

اول یک اصطلاح: به هر تکه‌ای که متن را به آن می‌شکنیم، معمولاً یک کلمه، [token](12-glossary.md#term-token) می‌گویند. خودِ شکستن متن به این تکه‌ها [tokenize](12-glossary.md#term-tokenize) کردن است. مثلاً «این کتاب عالی بود» چهار token دارد: «این»، «کتاب»، «عالی» و «بود».

حالا نمره‌ی کلمه‌ی «عالی» را حساب می‌کنیم. فرض کن (عددها فقط برای مثال‌اند) «عالی» در 90٪ نظرهای مثبت آمده و فقط در 3٪ نظرهای منفی.

1. سهم نظرهای مثبتی که کلمه را دارند را بر سهم نظرهای منفی‌ای که کلمه را دارند تقسیم می‌کنیم:

</div>

```text
0.90 / 0.03 = 30
```

<div dir="rtl">

2. از این نسبت لگاریتم طبیعی می‌گیریم. این حاصل نمره‌ی کلمه است:

</div>

```text
score("عالی") = ln(30) ≈ 3.4
```

<div dir="rtl">

چرا لگاریتم؟ فرض کن «عالی» 30 برابر بیشتر در نظرهای مثبت می‌آید (نسبت `30`) و «افتضاح» 30 برابر بیشتر در نظرهای منفی (نسبت `1/30 ≈ 0.03`). اگر این دو کلمه در یک نظر کنار هم بیایند و خودِ نسبت‌ها را جمع کنیم (`30 + 0.03 = 30.03`)، «عالی» به‌کل «افتضاح» را می‌بلعد. اما وقتی لگاریتم طبیعی (`ln`) می‌گیریم، کلمه‌ی بی‌طرف (نسبت `1`) نمره‌ی `0` می‌گیرد، `ln(30) ≈ +3.4` و `ln(1/30) ≈ -3.4` می‌شود. حالا دو کلمه‌ی هم‌زور نمره‌ی قرینه دارند و در جمع همدیگر را دقیقاً خنثی می‌کنند (`+3.4 - 3.4 = 0`).

این کمیت خویشاوند [log-odds](12-glossary.md#term-log-odds) است (در [فصل 1](01-stats-ml-fundamentals.md#sigmoid) کامل می‌خوانی)؛ در این دوره به آن «نمره‌ی log-odds» می‌گوییم.

دو احتیاط هم داریم:

- اگر کلمه‌ای در یک کلاس هرگز نیامده باشد، تقسیم بر صفر پیش می‌آید. برای جلوگیری، به شمارش‌ها 1 اضافه می‌کنیم (smoothing).
- کلمه‌هایی که در کل کمتر از 5 نظر آمده‌اند را کنار می‌گذاریم، چون شمارششان قابل‌اعتماد نیست.

**smoothing با عدد.** فرض کن 100 نظر مثبت و 100 نظر منفی داریم. کلمه‌ی «عالی» در 60 نظر مثبت و 2 نظر منفی آمده، و کلمه‌ی «پیشنهاد» در 5 نظر مثبت و در هیچ نظر منفی نیامده. کد سهم‌ها را با `(شمارش + 1) / (تعداد نظرها + 2)` حساب می‌کند. کد به‌جای `ln(a / b)` می‌نویسد `ln(a) - ln(b)`؛ این دو در ریاضی دقیقاً برابرند و فقط شکل تفریق خواناتر است. در این مثال تعداد نظرهای مثبت و منفی هر دو 100 است، پس مخرج هر دو سهم `100+2` است و در تقسیم ساده می‌شود:

</div>

```text
"عالی"    : ln( (60+1)/(100+2) ) - ln( (2+1)/(100+2) ) = ln(61/3) = 3.01
"پیشنهاد" : ln( (5+1)/(100+2) )  - ln( (0+1)/(100+2) ) = ln(6/1)  = 1.79   <- without "+1" this would divide by zero
```

<div dir="rtl">

دو کلمه نمره‌ی مثبت می‌گیرند، ولی «پیشنهاد» که فقط 5 بار دیده شده کمتر از «عالی» اعتماد می‌گیرد. smoothing کلمه‌های کم‌تکرار را به صفر نزدیک نگه می‌دارد و جلوی نمره‌ی بی‌نهایت را می‌گیرد.

**چرا `+2` در مخرج؟** هر نظر نسبت به یک کلمه دو حالت دارد: کلمه در آن هست یا نیست. به هر دو حالت یک «نظر فرضی» اضافه می‌کنیم: یکی که کلمه را دارد (شمارنده `+1`) و یکی که ندارد. پس تعداد کل نظرها 2 تا بیشتر می‌شود (`+2`). نتیجه‌ی خوبی دارد: سهم «هست» و سهم «نیست» دوباره جمعشان دقیقاً 1 است. با اعداد بالا برای «عالی»:

</div>

```text
share with the word : (60 + 1) / (100 + 2) = 61/102
share without it    : (40 + 1) / (100 + 2) = 41/102
61/102 + 41/102 = 102/102 = 1      <- with only +1 in the denominator it would be 102/101, more than 1
```

<div dir="rtl">

این نام‌گذاری (smoothing لاپلاس) را لازم نیست حفظ کنی؛ همین‌قدر کافی است که بدانی `+1` بالا و `+2` پایین از دو حالت «هست/نیست» می‌آیند.


**تصمیم برای یک نظر.** برای هر نظر، نمره‌ی کلمه‌های متفاوتش را جمع می‌کنیم. مثال با نمره‌های ساختگی: «عالی» 3.0، «بود» 0.1، «ارسال» 0.2، «دیر» منفی 1.5:

</div>

```text
"ارسال دیر بود ولی عالی"  ->  0.2 + (-1.5) + 0.1 + 0 ("ولی" is unknown) + 3.0 = 1.8   > 0  ->  positive
"ارسال دیر بود"           ->  0.2 + (-1.5) + 0.1 = -1.2                              < 0  ->  negative
```

<div dir="rtl">

یک کلمه‌ی قوی («عالی») می‌تواند چند کلمه‌ی ضعیف‌تر را بی‌اثر کند. ضعف: lexicon ترتیب را نمی‌بیند، پس «عالی نبود» را هم مثبت می‌داند مگر اینکه «نبود» به‌اندازه‌ی کافی نمره‌ی منفی گرفته باشد.

قبل از همه‌ی این‌ها هر متن را با تابع `normalize` یکدست می‌کنیم. «ي» و «ك» عربی به «ی» و «ک» فارسی تبدیل می‌شوند و نیم‌فاصله فاصله می‌شود، چون کیبوردهای مختلف این حرف‌ها را متفاوت می‌نویسند. در کد، نیم‌فاصله را به‌صورت `"\u200c"` می‌نویسیم، چون خودِ نویسه نامرئی است و در ویرایشگر دیده نمی‌شود. [نرمال‌سازی](12-glossary.md#term-normalization) فارسی در [فصل 2](02-text-classification.md#normalize-fa) کامل‌تر است.

#### هش کردن با یک مثال کوچک

برای اینکه حس کنی `HashingVectorizer` چه می‌کند، همان را با فقط 8 خانه به‌جای 65536 اجرا کردیم (`ngram_range=(2, 2)`، `n_features=8`، `alternate_sign=False` و `norm=None` تا خود شمارش‌ها دیده شوند). `char_wb` دور هر کلمه یک فاصله می‌گذارد و آن را می‌شکند، پس تکه‌های «عالی» می‌شوند «فاصله‌ع»، «عا»، «ال»، «لی» و «ی‌فاصله»:

</div>

```text
text      pieces                                   8 cells (counts)
عالی      ' ع', عا, ال, لی, 'ی '                   [1, 0, 1, 1, 1, 0, 1, 0]
عالیه     ' ع', عا, ال, لی, یه, 'ه '               [1, 0, 1, 1, 0, 1, 2, 0]   <- two pieces landed in cell 6
بد        ' ب', بد, 'د '                            [0, 1, 1, 0, 1, 0, 0, 0]
```

<div dir="rtl">

سه نکته از این جدول:

1. خانه‌ها (خانه‌ی 0 تا 7) هیچ برچسبی ندارند. فقط یک تابع ثابت تعیین می‌کند هر تکه به کدام خانه برود، پس هر بار همان خانه.
2. دو متن مشابه («عالی» و «عالیه») چند خانه‌ی مشترک دارند و مدل خطی از همین شباهت استفاده می‌کند.
3. با 8 خانه، دو تکه‌ی مختلف ممکن است در یک خانه بیفتند. به این برخورد یا collision می‌گویند. اینجا در «عالیه» خانه‌ی 6 مقدار 2 گرفته. با 65536 خانه این اتفاق کم می‌افتد و اثرش بسیار کوچک است.

سود واقعی: لازم نیست فهرست همه‌ی تکه‌های دیده‌شده را نگه داری و ذخیره کنی، و اندازه‌ی مدل از اول ثابت است. هزینه: از روی یک خانه نمی‌شود فهمید کدام تکه در آن افتاده، پس تفسیر وزن‌ها سخت‌تر از lexicon است. در کد اصلی `norm="l2"` هم هست که شمارش‌های بالا را بر طول بردار تقسیم می‌کند؛ معنایش را پایین‌تر، کنار توضیح کد، با عدد می‌بینی.

دو نکته‌ی ارزیابی همین ابتدا رعایت شده است (دلیلشان در [فصل 1](01-stats-ml-fundamentals.md#leakage) می‌آید):

1. اول فقط نظرهای منفی و مثبت نگه داشته می‌شوند و بعد متن‌های تکراری حذف می‌شوند. ترتیب مهم است: اگر اول تکراری‌ها حذف شوند، متنی که یک بار «خنثی» و یک بار «منفی» ثبت شده ممکن است فقط با نسخه‌ی خنثی بماند و بعد کاملاً از آزمایش گم شود.
2. هر متنی از test که **عیناً** در train هم بوده کنار گذاشته می‌شود. وگرنه مدل به‌جای یادگیری، جواب را «حفظ» می‌کند و عدد نهایی خوش‌بینانه می‌شود. به این اشتباه [data leakage](12-glossary.md#term-leakage) (نشت داده) می‌گویند.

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

```python
"""Chapter 00: rule vs statistic vs tiny model on Persian sentiment (Digikala/SnappFood).

Binary task: negative (0) vs positive (1). Neutral rows are dropped to keep it simple.
Run:  uv run python code/ch00_rule_vs_model.py
"""
import math
import pickle
import re
import sys
import time
from collections import Counter
from functools import lru_cache

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import HashingVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score

import common

sys.stdout.reconfigure(encoding="utf-8")  # Windows consoles: print Persian safely


def normalize(text: str) -> str:
    """Minimal Persian normalization: Arabic ي/ك -> ی/ک, ZWNJ -> space, collapse spaces."""
    text = text.replace("ي", "ی").replace("ك", "ک").replace("\u200c", " ")
    return re.sub(r"\s+", " ", text).strip()


def load():
    tr = pd.read_parquet(common.dataset_file("dksf-sentiment", "train.parquet"))
    te = pd.read_parquet(common.dataset_file("dksf-sentiment", "test.parquet"))
    for d in (tr, te):
        d["text"] = d["text"].map(normalize)
    # Keep only negative/positive rows BEFORE dropping duplicates: otherwise a text that appears
    # once as neutral (2) and once as negative (0) could keep only the neutral copy and vanish.
    tr = tr[tr["label"].isin([0, 1])].drop_duplicates("text")
    te = te[te["label"].isin([0, 1])].drop_duplicates("text")
    te = te[~te["text"].isin(set(tr["text"]))]  # no test text may appear in train (leakage)
    return tr.reset_index(drop=True), te.reset_index(drop=True)


# ---- 1) a hand-written rule -------------------------------------------------
NEG_WORDS = ["افتضاح", "بد", "ضعیف", "نخرید", "زباله", "پشیمون", "بدتر"]
POS_WORDS = ["عالی", "خوب", "راضی", "عالیه", "پیشنهاد"]


@lru_cache(maxsize=None)
def _keyword_regex(words: tuple):
    return re.compile("|".join(re.escape(w) for w in sorted(words, key=len, reverse=True)))


def count_hits(words, text: str) -> int:
    """Number of keyword occurrences in `text`, each piece of text counted once.

    Plain `w in text` for every word would count "بدتر" twice (it contains "بد" and is also in
    the list). One regex, longest word first, matches left to right without overlaps.
    """
    return len(_keyword_regex(tuple(words)).findall(text))


def rule_predict(text: str) -> int:
    neg = count_hits(NEG_WORDS, text)
    pos = count_hits(POS_WORDS, text)
    return 1 if pos > neg else 0  # ties go to 0 (negative)


# ---- 2) a statistic: smoothed log-odds per word, summed ----------------------
def fit_lexicon(texts, labels, min_count=5):
    pos, neg = Counter(), Counter()
    for t, y in zip(texts, labels):
        (pos if y == 1 else neg).update(set(t.split()))
    n_pos, n_neg = sum(labels == 1), sum(labels == 0)
    lex = {}
    for w in sorted(set(pos) | set(neg)):  # sorted: ties break the same way on every run
        if pos[w] + neg[w] >= min_count:
            lex[w] = math.log((pos[w] + 1) / (n_pos + 2)) - math.log((neg[w] + 1) / (n_neg + 2))
    return lex


def lexicon_predict(lex, text: str) -> int:
    return 1 if sum(lex.get(w, 0.0) for w in set(text.split())) > 0 else 0


def main():
    tr, te = load()
    print(f"train={len(tr)} test={len(te)}  positive share in test={te.label.mean():.3f}")
    y = te["label"].to_numpy()

    pred_rule = np.array([rule_predict(t) for t in te["text"]])
    lex = fit_lexicon(tr["text"], tr["label"].to_numpy())
    pred_lex = np.array([lexicon_predict(lex, t) for t in te["text"]])

    # ---- 3) a tiny model: hashed char n-grams + logistic regression ----------
    vec = HashingVectorizer(analyzer="char_wb", ngram_range=(2, 4), n_features=2**16,
                            alternate_sign=False, norm="l2")
    clf = LogisticRegression(C=3, max_iter=1000, random_state=common.SEED)
    clf.fit(vec.transform(tr["text"]), tr["label"])
    pred_lr = clf.predict(vec.transform(te["text"]))

    majority = int(tr["label"].mean() >= 0.5)
    print(f"\nmajority-class baseline accuracy: {accuracy_score(y, [majority] * len(y)):.3f}")
    print(f"{'method':<28}{'accuracy':>9}{'macro-F1':>10}")
    for name, p in [("rule (12 keywords)", pred_rule), ("lexicon log-odds", pred_lex),
                    ("hashed char n-grams + LR", pred_lr)]:
        print(f"{name:<28}{accuracy_score(y, p):>9.3f}{f1_score(y, p, average='macro'):>10.3f}")

    # ---- cost side: size and latency ----------------------------------------
    sizes = {
        "rule": len(pickle.dumps((NEG_WORDS, POS_WORDS))),
        "lexicon": len(pickle.dumps(lex)),
        "LR weights": clf.coef_.astype(np.float32).nbytes,
    }
    print("\nartifact size (bytes):", sizes)
    sample = te["text"].iloc[:500].tolist()
    t0 = time.perf_counter()
    for t in sample:
        rule_predict(t)
    t_rule = (time.perf_counter() - t0) / len(sample) * 1e6
    t0 = time.perf_counter()
    for t in sample:
        clf.predict_proba(vec.transform([t]))
    t_lr = (time.perf_counter() - t0) / len(sample) * 1e6
    print(f"per-message latency: rule {t_rule:.1f} us, LR {t_lr:.0f} us (order of magnitude only)")

    # ---- explainability: top lexicon words ------------------------------------
    top = sorted(lex.items(), key=lambda kv: (kv[1], kv[0]))  # (score, word): deterministic ties
    print("most negative words:", [w for w, _ in top[:6]])
    print("most positive words:", [w for w, _ in top[-6:]])


if __name__ == "__main__":
    main()
```

<div dir="rtl">

اجرا (از ریشه‌ی پروژه). خروجی دو معیار دارد: accuracy (سهم پاسخ‌های درست) و macro-F1 (معیار دومی بین 0 و 1 که بزرگ‌تر بهتر است؛ بعد از نتیجه با یک مثال ده‌تایی توضیح داده می‌شود):

</div>

```bash
uv run python code/ch00_rule_vs_model.py
```

```text
train=19593 test=1662  positive share in test=0.518

majority-class baseline accuracy: 0.482
method                       accuracy  macro-F1
rule (12 keywords)              0.735     0.734
lexicon log-odds                0.818     0.816
hashed char n-grams + LR        0.871     0.871

artifact size (bytes): {'rule': 168, 'lexicon': 130208, 'LR weights': 262144}
per-message latency: rule 4.5 us, LR 867 us (order of magnitude only)
most negative words: ['پشیمونم', 'افتضاح', 'متاسفم', 'افتضاحه', 'نخرید.', 'نخورید']
most positive words: ['سپاسگزارم', 'راضیم', 'عالیه.', 'دمتون', 'راضیم.', 'عالی.']
```

![مقایسه‌ی نردبان تصمیم فصل صفر: دقت و macro-F1 در برابر اندازه‌ی فایل هر روش](figures/ch00_ladder_comparison.png)

<div dir="rtl">

اول دو خط بالای اسکریپت: `import common` فایل `code/common.py` را وارد می‌کند، یعنی فایل کمکی خودِ دوره (مثل `import` از یک فایل محلی در TypeScript). `common.dataset_file("dksf-sentiment", "train.parquet")` مسیر یک فایل داده را برمی‌گرداند و اگر فایل روی دیسک نباشد خودش دانلودش و هشش را بررسی می‌کند. `common.SEED` همان عدد ثابت 42 است که تصادفی‌بودن را قابل تکرار می‌کند. ساختن این فایل و همه‌ی توابعش از صفر در [فصل 0b](00b-helpers-and-files.md#common-py) توضیح داده شده؛ برای ادامه‌ی این فصل لازم نیست آن را بخوانی.

چند ساختار پایتون در این اسکریپت (جزئیاتش در [فصل 0a](00a-python-for-data.md)):

- `@lru_cache(maxsize=None)` بالای یک تابع (decorator) نتیجه‌ی هر ورودی را به خاطر می‌سپارد؛ مثل memoize در JS. اینجا باعث می‌شود regex فقط یک‌بار ساخته شود.
- `Counter` دیکشنری‌ای برای شمارش است و `.update(...)` شمارنده‌ها را زیاد می‌کند.
- `f"{name:<28}{acc:>9.3f}"` رشته‌ی قالب‌دار است: `<28` یعنی چپ‌چین در 28 خانه، `>9.3f` یعنی راست‌چین با سه رقم اعشار.
- `if __name__ == "__main__":` یعنی «`main()` فقط وقتی اجرا شود که این فایل مستقیم اجرا شده باشد، نه وقتی از جای دیگر import شده»؛ شبیه `require.main === module` در Node.
- `sorted(..., key=lambda kv: (kv[1], kv[0]))` مرتب می‌کند بر اساس (نمره، کلمه)؛ `lambda` همان arrow function است.
- روی جدول pandas: `df["text"].map(f)` تابع `f` را روی هر خانه می‌زند، `.isin(مجموعه)` می‌پرسد هر خانه در مجموعه هست یا نه، `.to_numpy()` ستون را آرایه‌ی numpy می‌کند و `~` نقیض یک ستون True/False است.
- مدل‌های sklearn سه متد دارند: `fit(X, y)` یاد می‌گیرد، `predict(X)` برچسب می‌دهد و `predict_proba(X)` احتمال هر کلاس را. `clf.coef_` وزن‌های یادگرفته‌شده است و `vec.transform(...)` متن را به بردار تبدیل می‌کند.

چند خط کد را که شاید اولین بار می‌بینی این‌طور بخوان:

</div>

```python
(pos if y == 1 else neg).update(set(t.split()))
```

<div dir="rtl">

کلمه‌های متفاوتِ هر نظر را (`t.split()` متن را با فاصله می‌شکند، `set` تکرارها را حذف می‌کند) به شمارنده‌ی مثبت‌ها یا منفی‌ها اضافه کن، بسته به برچسب نظر.

</div>

```python
count_hits(NEG_WORDS, text)
```

<div dir="rtl">

همه‌ی کلمه‌های فهرست را در یک عبارت منظم (regex) می‌گذارد، طولانی‌ترین کلمه اول، و `findall` تکه‌های پیدا‌شده را بدون هم‌پوشانی برمی‌گرداند؛ `len` تعدادشان است. اگر ساده‌تر `sum(w in text for w in NEG_WORDS)` می‌نوشتیم، برای «بدتر» هم `بد` و هم `بدتر` درست از آب درمی‌آمد و یک کلمه دو بار شمرده می‌شد.

**regex در پایتون و در JavaScript فرق دارد.** (اگر با regex راحت نیستی، می‌توانی این پاراگراف را رد کنی؛ برای ادامه‌ی فصل لازم نیست.) `r"..."` رشته‌ی خام است، یعنی بک‌اسلش جزو الگو می‌ماند. `\s` فاصله‌ها را می‌گیرد (در پایتون 3 مثلاً NBSP هم، ولی نیم‌فاصله نه). `\w` در پایتون 3 روی رشته‌ها Unicode است: حرف‌ها و رقم‌های فارسی (`ع`، `۳`) و `_` را می‌گیرد، ولی نیم‌فاصله و علامت‌های حرکت مثل فتحه را نه، چون حرف نیستند. در JavaScript همان `\w` فقط `[A-Za-z0-9_]` است و حرف فارسی را نمی‌گیرد؛ آنجا باید `\p{L}` با پرچم `u` بنویسی. نتیجه: `[^\w\s]` در پایتون حرف‌های فارسی را نگه می‌دارد و `_` را هم، ولی نقطه، ویرگول و علامت‌های حرکت را حذف می‌کند (در JavaScript همه‌ی حرف‌های فارسی را حذف می‌کرد).

</div>

```python
HashingVectorizer(analyzer="char_wb", ngram_range=(2, 4), n_features=2**16, ...)
```

<div dir="rtl">

این کد چند کار می‌کند:

- n-gramهای 2 تا 4 حرفی را فقط داخل مرز هر کلمه می‌سازد (`char_wb`).
- آن‌ها را در `2**16` (یعنی 65536) خانه هش می‌کند.
- `alternate_sign=False` یعنی شمارش‌ها همیشه صفر یا مثبت بمانند.
- `norm="l2"` عددهای هر آرایه را طوری کوچک می‌کند که اندازه‌ی کل آرایه دقیقاً `1` شود؛ دلیلش این است که یک نظر 50 کلمه‌ای تعداد خیلی بیشتری خانه‌ی غیرصفر دارد و نباید صرفاً به‌خاطر طولانی‌بودن نمره‌ی خیلی بزرگ‌تری از یک نظر 3 کلمه‌ای بگیرد. «اندازه‌ی L2» همان فرمول فیثاغورس برای اندازه‌ی بردار است: مربعِ همه‌ی خانه‌های آرایه را جمع می‌زنیم، جذر می‌گیریم و هر خانه را بر آن تقسیم می‌کنیم. برای ردیف «عالی» در مثال هش بالا (پنج خانه‌ی 1):

</div>

```text
length = sqrt(1*1 + 1*1 + 1*1 + 1*1 + 1*1) = sqrt(5) = 2.236
after l2: every 1 becomes 1 / 2.236 = 0.447     (new length: sqrt(5 * 0.447^2) = 1)
[1, 0, 1, 1, 1, 0, 1, 0]  ->  [0.447, 0, 0.447, 0.447, 0.447, 0, 0.447, 0]
```

```python
LogisticRegression(C=3, max_iter=1000, random_state=common.SEED)
```

<div dir="rtl">

سه پارامتر داریم:

- `C` تعیین می‌کند مدل چقدر آزاد باشد وزن‌های بزرگ بگیرد. بزرگ‌تر یعنی آزادتر. در [فصل 2](02-text-classification.md) توضیح و تنظیم می‌شود؛ اینجا فقط یک مقدار معقول است.
- `max_iter` سقف تعداد گام‌های یادگیری است.
- `random_state` همان seed ثابت است.

</div>

```python
pickle.dumps(...)
```

<div dir="rtl">

در بخش «cost side»، این تابع اندازه‌ی بایتیِ ذخیره‌شده‌ی یک شیء پایتون را می‌دهد. وزن‌های مدل 65536 عدد هستند. خودِ LogisticRegression آن‌ها را به‌صورت float64 (هشت بایت، یعنی `65536 * 8 = 524288` بایت) نگه می‌دارد. ما برای ذخیره آن‌ها را با `clf.coef_.astype(np.float32)` به float32 تبدیل می‌کنیم؛ نصف حافظه می‌گیرد و فقط حدود رقم هفتم اعشار را عوض می‌کند. عدد زیر اندازه‌ی همین نسخه‌ی float32 است و هر float32 چهار بایت است:

</div>

```text
65536 * 4 = 262144 bytes
```

<div dir="rtl">

### نتیجه را بخوان

</div>

| Method | [Accuracy](12-glossary.md#term-accuracy) | Macro-F1 | Artifact |
|---|---|---|---|
| majority-class [baseline](12-glossary.md#term-baseline) | 0.482 | - | nothing |
| rule (12 keywords) | 0.735 | 0.734 | 168 bytes |
| lexicon log-odds | 0.818 | 0.816 | 130208 bytes ([pickle](12-glossary.md#term-pickle)) |
| [hashed](12-glossary.md#term-hash) char n-grams + LR | 0.871 | 0.871 | 262144 bytes ([float32](12-glossary.md#term-float32) weights) |

<div dir="rtl">

چند نکته:

- **[baseline](12-glossary.md#term-baseline) مهم است.** baseline یعنی ساده‌ترین روش ممکن؛ اینجا «همیشه منفی بگو». این روش به [accuracy](12-glossary.md#term-accuracy) برابر 0.482 می‌رسد. دلیلش این است که اکثریت train منفی است، پس پاسخ ثابت «منفی» است. در test اتفاقاً 51.8٪ نظرها مثبت‌اند و برای همین عدد زیر 0.5 می‌شود. **accuracy** سهم پیش‌بینی‌های درست است. هر روشی که از baseline بهتر نباشد بی‌ارزش است.
- <bdi>[macro-F1](12-glossary.md#term-f1)</bdi> معیار دومی است. برای هر کلاس (منفی و مثبت) جدا یک نمره‌ی F1 حساب می‌کند و [میانگین](12-glossary.md#term-mean) می‌گیرد. F1 دو چیز را با هم می‌سنجد: از آنچه «مثبت» گفتیم چقدرش واقعاً مثبت بود، و از مثبت‌های واقعی چقدرش را پیدا کردیم. به همین دلیل macro-F1 به [نامتوازن](12-glossary.md#term-class-imbalance)‌بودن کلاس‌ها حساس‌تر از accuracy است. تعریف دقیقش در [فصل 1](01-stats-ml-fundamentals.md#precision-recall) است.
- یک rule با دوازده کلمه، در 168 بایت، به accuracy برابر 0.735 می‌رسد. برای یک هشدار اولیه شاید کافی باشد.
- آمار ساده‌ی lexicon بدون هیچ مدل پیچیده‌ای 0.818 می‌گیرد و **کاملاً خواناست**. پرنمره‌ترین کلمه‌ها در خروجی آمده‌اند: `پشیمونم`، `افتضاح` و `متاسفم` در طرف منفی، و `سپاسگزارم` و `راضیم` در طرف مثبت.
- مدل خطی با n-gramهای کاراکتری 0.871 می‌گیرد؛ یعنی حدود پنج امتیاز درصد (0.05) بهتر از lexicon. وزن‌هایش (65536 عدد، بعد از تبدیل به [float32](12-glossary.md#term-float32)) حدود 256 کیلوبایت است و می‌شود آن را در یک فایل کنار سرویس گذاشت.
- این فاصله‌ها چقدر واقعی‌اند و چقدر شانسی؟ مثل پرتاب سکه است: حتی اگر سکه‌ای دقیقاً نصف‌نصف باشد، در 1662 پرتاب ممکن است 51.5٪ یا 48.5٪ شیر بیاید. به همین دلیل، با 1662 نظرِ test، نوسان تصادفیِ حدود `±1.8` درصد کاملاً طبیعی است. این عدد یک برآورد سرانگشتی است: `1.96 * sqrt(0.82 * 0.18 / 1662) ≈ 0.018` که در آن 0.82 همان accuracy تقریبی روش‌هاست (فرمول را در [فصل 1](01-stats-ml-fundamentals.md#distributions) و [فصل 7](07-quantile-suggestions.md) بیشتر می‌بینیم). پس فاصله‌های 5 تا 14 درصدی بین این سه روش (0.735 و 0.818 و 0.871) کاملاً واقعی‌اند، نه شانس؛ ولی فاصله‌ی زیر 1 تا 2 درصد را جدی نگیر.
- **تأخیر ([latency](12-glossary.md#term-latency)):** پیش‌بینی با rule در حد چند میکروثانیه است (هر میکروثانیه یک میلیونیم ثانیه؛ در خروجی `us`). پیش‌بینی با مدل حدود نیم تا یک‌ونیم میلی‌ثانیه طول می‌کشد، چون این اسکریپت هر پیام را جداگانه به ویژگی تبدیل می‌کند. در اجراهای ما بین 0.5 و 1.2 میلی‌ثانیه بود و به بار ماشین بستگی دارد. عددهای دقیق از اجرایی به اجرای دیگر فرق می‌کنند؛ فقط مرتبه‌ی بزرگی مهم است.

**macro-F1 با یک مثال ده‌تایی.** فرض کن 10 نظر test داریم: 6 مثبت و 4 منفی. مدل هر 6 مثبت را درست می‌گیرد، ولی از 4 منفی فقط 2 تا را منفی می‌گوید و دو تا را مثبت. برای کلاس مثبت: مدل 8 بار گفت «مثبت» (6 مثبت واقعی و 2 منفیِ اشتباه‌گرفته‌شده) و 6 تا از آن‌ها درست بود (`precision = 6/8 = 0.75`)؛ از 6 نظر مثبت واقعی، هر 6 تا را پیدا کرد (`recall = 6/6 = 1.00`). برای هر کلاس سه شمارش داریم: `TP` (درست گرفته)، `FP` (اشتباه به این کلاس نسبت داده) و `FN` (از دست داده؛ جزئیات کامل در [فصل 1](01-stats-ml-fundamentals.md#confusion-matrix)). F1 ترکیبی از precision و recall است که اگر هرکدامشان ضعیف باشد کل نمره را پایین می‌کشد:

</div>

```text
class positive: TP=6, FP=2, FN=0 -> precision 6/8 = 0.75, recall 6/6 = 1.00, F1 = 2*0.75*1.00/(0.75+1.00) = 0.857
class negative: TP=2, FP=0, FN=2 -> precision 2/2 = 1.00, recall 2/4 = 0.50, F1 = 2*1.00*0.50/(1.00+0.50) = 0.667
macro-F1 = (0.857 + 0.667) / 2 = 0.762
accuracy = (6 + 2) / 10 = 0.80
```

<div dir="rtl">

accuracy 0.80 است ولی macro-F1 فقط 0.76، چون مدل برای کلاس منفی ضعیف‌تر بوده و macro-F1 هر دو کلاس را برابر وزن می‌دهد. در داده‌ی متوازن مثل این آزمایش (51.8٪ مثبت) این دو معیار نزدیک‌اند؛ در داده‌ی نامتوازن فاصله‌شان خبر از ضعف روی کلاس کم‌تعداد می‌دهد.

یک نکته‌ی ریز در خروجی: در فهرست کلمه‌ها هم `عالی.` و هم `عالیه.` با نقطه آمده‌اند. lexicon متن را فقط با فاصله به کلمه‌ها می‌شکند (همان tokenize که بالا گفتیم)، پس «عالی» و «عالی.» برایش دو کلمه‌ی متفاوت‌اند. n-gramهای کاراکتری از این مشکل کمتر آسیب می‌بینند، چون نقطه فقط چند تکه را عوض می‌کند و بقیه‌ی تکه‌ها سر جایشان می‌مانند. در تمرین 1 اثر پاک‌کردن نقطه‌گذاری را روی خود lexicon اندازه می‌گیریم.

</div>

<div dir="rtl">

### کلام آخر این آزمایش

مدل سبک اینجا «برنده» شد، ولی نه با فاصله‌ی زیاد. اگر هزینه‌ی نگهداری برایت مهم است، lexicon با 0.818 و شفافیت کامل گزینه‌ی جدی است. تصمیم را **عددها و هزینه‌ها** می‌گیرند، نه سلیقه.

</div>

<details>
<summary dir="rtl">جواب</summary>

<div dir="rtl">

**خودآزمایی:** روی همان 1662 نظر test، یک روش جدید 0.829 گرفته و lexicon فعلی 0.818. می‌خواهی سرویس را با روش جدید عوض کنی. چه چیزی را اول بررسی می‌کنی؟

**جواب:** فاصله‌ی `0.829 - 0.818 = 0.011` یعنی 1.1 درصد و از نوسان تصادفی حدود `±1.8` درصد (همان برآورد بخش «نتیجه را بخوان») کوچک‌تر است، پس هنوز نمی‌دانیم بهتر است. هزینه‌ی روش جدید (حجم فایل، تأخیر، نگهداری) هم باید در تصمیم بیاید. بدون فاصله‌ی روشن و هزینه‌ی قابل‌قبول، روش ساده‌تر می‌ماند.

</div>

</details>

---

<div dir="rtl">

<a id="sec-4"></a>

## 4. اشتباه‌های رایج

- **شروع از مدل بزرگ بدون baseline.** اگر نمی‌دانی «همیشه اکثریت» یا یک rule ساده چقدر می‌گیرد، نمی‌توانی بفهمی مدلت ارزش دارد یا نه.
- **مقایسه روی داده‌ی متفاوت.** همه‌ی روش‌ها باید روی **همان** test set و با همان معیار سنجیده شوند.
- **نشت داده (leakage).** در این مجموعه‌داده، 653 نظر از 2315 نظر test (مجموعه‌ی آزمون رسمی) عیناً در train هم هستند. (2315 یعنی همه‌ی ردیف‌های فایل test با هر سه برچسب. عدد 1662 بالا همان فایل است بعد از کنار گذاشتن خنثی‌ها، تکراری‌ها و متن‌های مشترک با train.) اگر آن‌ها را حذف نکنی، همه‌ی عددها بهتر از واقعیت دیده می‌شوند. در [فصل 2](02-text-classification.md) این را دقیق‌تر اندازه می‌گیریم.
- **تنظیم کردن روی test.** اگر ده بار تنظیمات مدل ([hyperparameter](12-glossary.md#term-hyperparameter)) را عوض کنی و هر بار نتیجه را روی test ببینی، آن test دیگر test نیست. برای این کار بخش سومی به نام validation لازم است که در [فصل 1](01-stats-ml-fundamentals.md#train-val-test) می‌بینی.
- **نادیده گرفتن هزینه‌ی کل.** تأخیر، حافظه، نگهداری، و اینکه وقتی مدل خراب شد چه کسی باید رسیدگی کند، همه جزو مقایسه‌اند.

</div>

---

<div dir="rtl">

<a id="sec-5"></a>

## 5. تمرین‌ها

کد جواب‌ها در `code/ch00_exercises.py` است و همه اجرا شده‌اند. اول خودت امتحان کن.

</div>

<div dir="rtl">

**تمرین 1.** در lexicon، قبل از ساختن نمره‌ها علامت‌های نقطه‌گذاری را از متن حذف کن (`عالی.` بشود `عالی`؛ راهنما: `re.sub`). accuracy چقدر تغییر می‌کند؟ فکر می‌کنی چرا کم یا زیاد شد؟

</div>

<details>
<summary dir="rtl">راه‌حل</summary>

<div dir="rtl">

اگر `re.sub(r"[^\w\s]", " ", t)` (یعنی «هر نویسه‌ای که حرف، رقم یا فاصله نیست را با فاصله عوض کن») را قبل از `fit_lexicon` و قبل از پیش‌بینی اجرا کنی، accuracy از 0.818 به **0.819** می‌رسد، یعنی تقریباً تغییری نمی‌کند. چرا؟ اندازه گرفتیم. نمره‌ی دو شکل یک کلمه یکی نیست (`عالی` نمره‌ی `2.68` دارد و `عالی.` نمره‌ی `4.38`)، ولی **علامتشان یکی است**: هر دو مثبت‌اند، همان‌طور که `بد` و `بد.` هر دو منفی‌اند. پس پاک‌کردن نقطه جهت جمع نمره‌ها را تقریباً هیچ‌جا عوض نمی‌کند. از 1662 نظر test فقط پیش‌بینی 35 نظر عوض شد: 19 تا درست شدند و 16 تا خراب. خالص آن 3 نظر بهتر است، یعنی همان تغییر کوچک 0.818 به 0.819. تعداد مدخل‌های lexicon هم از 6108 به 5827 کم شد. درس: «تمیزکاری» همیشه معجزه نیست؛ **اندازه بگیر**، حدس نزن.

</div>

</details>

<div dir="rtl">

**تمرین 2.** در اسکریپت بالا، rule را طوری عوض کن که وقتی تعداد کلمه‌های مثبت و منفی برابر است «نمی‌دانم» بگوید (abstain). پوشش ([coverage](12-glossary.md#term-coverage)، یعنی سهم نظرهایی که rule برایشان تصمیم گرفته) و accuracy روی همان نظرها چقدر است؟

</div>

<details>
<summary dir="rtl">راه‌حل</summary>

<div dir="rtl">

این rule فقط برای `0.538` از نظرها تصمیم می‌گیرد و accuracy آن روی همین نظرها `0.826` است (در برابر 0.735 وقتی مجبور بود همه را جواب بدهد). یعنی وقتی rule اجازه دارد ساکت بماند، روی نظرهایی که جواب می‌دهد دقیق‌تر است؛ این همان ایده‌ی abstain است که در [فصل 2](02-text-classification.md) جدی‌تر می‌شود.

</div>

</details>

<div dir="rtl">

**تمرین 3.** یک ترکیب بساز: اگر rule تصمیم گرفت، همان را قبول کن؛ وگرنه از مدل خطی بپرس. آیا نتیجه از خود مدل بهتر است؟

</div>

<details>
<summary dir="rtl">راه‌حل</summary>

<div dir="rtl">

نه. accuracy مدل به‌تنهایی `0.871` است و ترکیب `0.830`. دلیلش این است که روی همان نظرهایی که rule تصمیم می‌گیرد، rule فقط 0.826 accuracy دارد ولی مدل 0.902؛ یعنی rule ضعیف‌تر از مدل است و ما بیش از حد به آن اعتماد کرده‌ایم. قاعده‌ی کلی: **rule را فقط وقتی جلوی مدل بگذار که نرخ درستی‌اش در تصمیم‌هایی که می‌گیرد ([precision](12-glossary.md#term-precision) اندازه‌گیری‌شده) از مدل بیشتر باشد.** precision را در [فصل 1](01-stats-ml-fundamentals.md#precision-recall) تعریف می‌کنیم و در [فصل 2](02-text-classification.md) همین کار را روی SMS انجام می‌دهیم.

</div>

</details>

---

<div dir="rtl">

<a id="sec-6"></a>

## 6. نقشه‌ی مسیر یادگیری

هر فصل فقط از چیزهایی استفاده می‌کند که در فصل‌های قبلی یاد گرفته‌ای، و هر جا لازم باشد به همان بخش پیوند دارد. ستون آخر مجموعه‌داده‌ی اصلی هر فصل را نشان می‌دهد؛ مجموعه‌داده‌های فارسی در اولویت‌اند.

| فصل | موضوع | مفاهیمی که یاد می‌گیری | مجموعه‌داده‌ی اصلی |
|---|---|---|---|
| [مقدمه](00-introduction.md) | نقشه‌ی دوره | چرا و به چه ترتیب | - |
| [0](00-setup.md) | راه‌اندازی و ذهنیت | نردبان rule، آمار، مدل | نظرهای فارسی دیجی‌کالا و اسنپ‌فود |
| [0a](00a-python-for-data.md) | پایتون برای داده | numpy، pandas، polars، matplotlib | همان نظرها و Bike Sharing |
| [0b](00b-helpers-and-files.md) | توابع کمکی و فایل‌های مشترک | `common.py`، دانلود و راستی‌آزمایی داده، فهرست فایل‌های کمکی | - |
| [1](01-stats-ml-fundamentals.md) | آمار و مبانی ML | میانگین و میانه، [quantile](12-glossary.md#term-percentile)، [split](12-glossary.md#term-split)، metric | نظرهای فارسی، SMS، Telco، Bike Sharing |
| [2](02-text-classification.md) | طبقه‌بندی متن | n-gram، [threshold](12-glossary.md#term-threshold)، abstain | تیتر خبرهای فارسی، نظرهای فارسی، SMS Spam |
| [3](03-fuzzy-matching.md) | [تطبیق فازی](12-glossary.md#term-fuzzy-matching) نام‌ها | similarity، [blocking](12-glossary.md#term-blocking)، [clustering](12-glossary.md#term-clustering) | نام‌های فارسی (ArmanPersoNER)، Abt-Buy |
| [4](04-anomaly-detection.md) | تشخیص [ناهنجاری](12-glossary.md#term-anomaly-detection) | [MAD](12-glossary.md#term-mad)، فصلی‌بودن، [IsolationForest](12-glossary.md#term-isolation-forest) | PM2.5 تهران، [NAB](12-glossary.md#term-nab) |
| [5](05-forecasting.md) | پیش‌بینی [سری زمانی](12-glossary.md#term-time-series) | [ETS](12-glossary.md#term-ets)، [backtest](12-glossary.md#term-backtest)، بازه‌ی پیش‌بینی | PM2.5 تهران، Bike Sharing |
| [6](06-recurring-events.md) | رویدادهای تکرارشونده | [cadence](12-glossary.md#term-cadence) و [tolerance](12-glossary.md#term-tolerance) | نظرهای اسنپ‌فود، Online Retail II |
| [7](07-quantile-suggestions.md) | پیشنهاد بر پایه‌ی quantile | percentile، رُند کردن | PM2.5 تهران، Household Power |
| [8](08-calibration.md) | [calibration](12-glossary.md#term-calibration) | [Brier](12-glossary.md#term-brier-score)، آستانه‌ی بهینه | نظرهای اسنپ‌فود، Telco [Churn](12-glossary.md#term-churn) |
| [9](09-model-lifecycle.md) | چرخه‌ی عمر مدل | نسخه‌بندی، drift، ارسال به TypeScript | SMS Spam |
| [10](10-capstone.md) | پروژه‌ی جمع‌بندی | همه‌ی قطعات کنار هم | نظرهای فارسی |
| [پروژه](project/README.md) | پروژه‌ی واقعی | چالش‌های داده و مدل در یک سرویس کامل | نظرهای اسنپ‌فود |
| [11](11-what-next.md) | بعد از این چه؟ | کجا مدل سبک کافی نیست | - |
| [12](12-glossary.md) | واژه‌نامه | اصطلاح‌های انگلیسی و توضیح فارسی | - |

اگر پایتون داده را بلد نیستی، از [0a](00a-python-for-data.md) ادامه بده؛ اگر بلدی، دست‌کم بخش‌های 1 تا 3 [0b](00b-helpers-and-files.md) را بخوان و بعد برو سراغ [1](01-stats-ml-fundamentals.md). ترتیب پایانی دوره: 10، بعد پروژه‌ی واقعی، بعد 11 و در آخر 12.

</div>

---

<div dir="rtl">

<a id="sec-7"></a>

## منابع

- uv، مستندات: <https://docs.astral.sh/uv/>
- uv، پروژه‌ها (`uv sync`, `uv run`): <https://docs.astral.sh/uv/guides/projects/>
- uv، نسخه‌های پایتون و `uv python pin`: <https://docs.astral.sh/uv/concepts/python-versions/>
- scikit-learn، `HashingVectorizer`: <https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.HashingVectorizer.html>
- مجموعه‌داده‌ی نظرهای دیجی‌کالا و اسنپ‌فود: <https://huggingface.co/datasets/hezarai/sentiment-dksf> (بدون مجوز اعلام‌شده)

</div>

<!-- nav-footer -->
---

<div dir="rtl">

قبلی: [مقدمه: این دوره چیست و چطور از آن بیشترین استفاده را ببری](00-introduction.md) · [فهرست دوره](README.md) · بعدی: [فصل 0a: پایتون برای داده، مخصوص برنامه‌نویس TypeScript](00a-python-for-data.md)

<sub>[یادستان](https://yaadestan.com) — <bdi>https://yaadestan.com</bdi></sub>

</div>
<!-- /nav-footer -->

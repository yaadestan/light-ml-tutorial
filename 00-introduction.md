<div dir="rtl">

# فصل 0 (مقدمه): این دوره چیست و چطور از آن بیشترین استفاده را ببری

</div>

<div dir="rtl">

> **هدف این فصل:** قبل از نصب هر چیزی بدانی کجا می‌روی، چرا این مسیر را انتخاب کرده‌ایم و آخرش چه چیزی می‌توانی بسازی. خواندنش حدود نیم ساعت است و کدی ندارد.

</div>

<div dir="rtl">

[فهرست دوره](README.md) · فصل بعد: [راه‌اندازی و ذهنیت مدل سبک](00-setup.md)

</div>

---

<div dir="rtl">

<a id="sec-1"></a>

## 1. این دوره چیست؟

اگر برنامه‌نویس بک‌اند هستی (مثلاً با [TypeScript](12-glossary.md#term-typescript)) و تا حالا شنیده‌ای «یادگیری ماشین» یعنی [GPU](12-glossary.md#term-gpu)، میلیون‌ها عدد (وزن) برای یادگیری و یک تیم تحقیقاتی، این دوره برای توست. ایده‌ی اصلی ساده است: **بخش بزرگی از هوشی که در محصول‌های واقعی می‌بینی با ابزارهای خیلی کوچک ساخته می‌شود** و تو می‌توانی همین ابزارها را قدم‌به‌قدم، با داده‌ی واقعی و کد اجراشدنی، یاد بگیری.

مخاطب این دوره یک توسعه‌دهنده‌ی TypeScript/JavaScript است: در فصل 0a پایتون را کنار TypeScript می‌بینی و در فصل‌های 9 و 10 و پروژه مدل را در یک سرویس Node می‌نشانی؛ اگر TypeScript نمی‌شناسی، ستون TS را نادیده بگیر و فقط ستون Python را بخوان.

قواعد دوره:

- **از صفر شروع می‌کنیم.** فرض ما فقط این است که برنامه‌نویسی بلدی. پایتون برای داده، آمار و مفاهیم یادگیری ماشین را خودمان در فصل‌های اول یاد می‌دهیم.
- **هر مفهوم قبل از استفاده توضیح داده می‌شود**، با یک مثال کوچک. اگر جایی با واژه‌ای روبه‌رو شدی که توضیح داده نشده، آن را مشکل متن بدان و گزارش کن (بخش 8).
- **هر فصل کد اجراشدنی دارد** و عددهایی که در متن می‌بینی خروجی همان کد هستند (با [seed](12-glossary.md#term-seed) ثابت 42؛ seed عددی است که تصادفی‌بودن را قابل‌تکرار می‌کند).
- **داده‌ها تا جای ممکن فارسی‌اند:** نظر مشتریان فروشگاه و سرویس غذا، عنوان خبر، آلودگی هوای تهران، نام سازمان‌ها. مجموعه‌داده‌ی انگلیسی را فقط وقتی می‌آوریم که چیز اضافه‌ای یاد بدهد.
- **هیچ داده‌ی بانکی، اعتباری یا مربوط به تقلب مالی** در دوره نیست.

<a id="sec-2"></a>

## 2. «مدل سبک» یعنی چه و چرا مهم است؟

**مدل** (model) برنامه‌ای است که به‌جای قاعده‌های دستی، رفتارش را از روی نمونه‌های داده یاد می‌گیرد. **مدل سبک** (light model) مدلی است که به‌اندازه‌ی کافی کوچک و ساده است تا بتوانی آن را بفهمی، بسنجی و در همان سرویس خودت اجرا کنی. چند نمونه از چیزهایی که در این دوره می‌سازی:

- یک **[مدل خطی](12-glossary.md#term-linear-model)** که هر [ویژگی](12-glossary.md#term-feature) ورودی را یک وزن می‌دهد و نمره‌ی نهایی را با جمع وزن‌دار می‌سازد؛ مثلاً برای دسته‌بندی عنوان خبر. (توضیح کامل در [فصل 1](01-stats-ml-fundamentals.md#sigmoid).)
- یک **آمار مقاوم** ([robust](12-glossary.md#term-robust) statistic؛ آماری که یک [داده‌ی پرت](12-glossary.md#term-outlier) آن را خراب نمی‌کند) مثل [میانه](12-glossary.md#term-median) (median؛ عدد وسطِ داده‌های مرتب‌شده) و [MAD](12-glossary.md#term-mad) (میانه‌ی فاصله‌ی مطلق داده‌ها از میانه) برای تشخیص رفتار غیرعادی؛ بدون هیچ «آموزش» به معنای رایج.
- یک **پیش‌بینی ساده‌ی [سری زمانی](12-glossary.md#term-time-series)** که با یک [baseline](12-glossary.md#term-baseline) (ساده‌ترین روش ممکن) مقایسه می‌شود و فقط وقتی نمایش داده می‌شود که واقعاً از آن بهتر باشد.

چرا این‌ها در محصول واقعی مهم‌اند؟

1. **ارزان‌اند.** آموزش روی لپ‌تاپ و در چند ثانیه تا چند دقیقه انجام می‌شود؛ سرویس‌دهی هم بدون GPU.
2. **داخل پروسه اجرا می‌شوند (in-process).** یعنی وزن‌ها یک فایل کوچک (مثلاً [JSON](12-glossary.md#term-json)) هستند که سرویس Node خودت (Node.js: اجرای جاوااسکریپت و TypeScript روی سرور) بارگذاری می‌کند؛ بدون سرویس جدا، بدون شبکه، بدون وابستگی به پایتون در تولید. در [فصل 9](09-model-lifecycle.md) دقیقاً همین را می‌سازیم: امتیاز مدل در TypeScript با پایتون در حد <bdi>3.33e-16</bdi> یکی بود (نماد علمی: `3.33e-16` یعنی 3.33 × 10⁻¹⁶، یعنی عددی بسیار نزدیک به صفر؛ پس عملاً تفاوتی وجود نداشت).
3. **قابل‌توضیح‌اند (explainable).** برای مدل خطی می‌توانی بگویی کدام تکه‌ی متن نمره را بالا برد؛ برای آمار، فرمولش را می‌توانی روی کاغذ بنویسی.
4. **آزمون‌پذیرند.** رفتارشان قطعی است؛ می‌شود برایشان test نوشت، نسخه داد و در صورت مشکل به نسخه‌ی قبل برگشت ([rollback](12-glossary.md#term-promotion)).
5. **حریم خصوصی را راحت‌تر نگه می‌دارند.** چون مدل داخل سرویس خودت اجرا می‌شود، متن کاربر برای تحلیل به سرویس بیرونی فرستاده نمی‌شود.
6. **در بسیاری از مسئله‌ها کافی‌اند.** و وقتی کافی نیستند، همین‌ها بهترین baseline برای سنجیدن مدل بزرگ‌تر هستند.

این به معنای «مدل بزرگ بد است» نیست. معنایش این است: **از ساده شروع کن، اندازه بگیر، و فقط وقتی بالاتر برو که اندازه‌گیری بگوید لازم است.** در [فصل 11](11-what-next.md) می‌بینی دقیقاً چه وقت.

<a id="sec-3"></a>

## 3. تا آخر دوره چه می‌توانی بسازی؟

- یک **[طبقه‌بند](12-glossary.md#term-classifier) متن فارسی** با [n-gramها](12-glossary.md#term-ngram)ی هش‌شده، که می‌تواند «نمی‌دانم» بگوید ([abstain](12-glossary.md#term-abstain)). n-gram یعنی تکه‌های n حرفیِ پشت‌سرهم متن؛ مثلاً برای «کتاب» تکه‌های سه‌حرفی «کتا» و «تاب». هش‌شده یعنی هر تکه با یک تابع هش به یک خانه‌ی ثابت از یک [آرایه](12-glossary.md#term-array) نگاشت می‌شود و لازم نیست فهرست [واژگان](12-glossary.md#term-vocabulary) نگه داریم. [آستانه](12-glossary.md#term-threshold)‌ی تصمیم (عددی که احتمال را به جواب «بله یا نه» تبدیل می‌کند) هم با هزینه‌ی خطا انتخاب می‌شود.
- یک **تطبیق‌دهنده‌ی نام** که «شرکت ملی نفت ایران» را با نوشته‌های ناهمگون آن (ي عربی به‌جای ی فارسی، [نیم‌فاصله](12-glossary.md#term-zwnj)‌ی جاافتاده، ارقام عربی و فارسی) یکی می‌کند.
- یک **آشکارساز [ناهنجاری](12-glossary.md#term-anomaly-detection)** (anomaly [detector](12-glossary.md#term-detector)؛ یعنی چیزی که می‌گوید «این مقدار غیرعادی است») برای آلودگی هوای تهران که فصلی‌بودن ساعت و ماه را در نظر می‌گیرد.
- یک **پیش‌بینی‌کننده‌ی سری زمانی** با [backtest](12-glossary.md#term-backtest) درست (یعنی تمرین پیش‌بینی روی گذشته، با برش‌های زمانی پشت‌سرهم، تا بدانی روش چقدر درست کار می‌کرد)، «دروازه‌ی پیش‌بینی» (فقط وقتی پیش‌بینی را نشان بده که از baseline بهتر باشد) و بازه‌ی پیش‌بینی که پوشش واقعی‌اش را اندازه گرفته‌ای.
- یک **آشکارساز رفتار تکرارشونده** (مثلاً مشتری‌ای که هر دو هفته یک بار سفارش می‌دهد) و پیش‌بینی تاریخ بعدی.
- یک **پیشنهاددهنده‌ی سقف و آستانه** با [quantile](12-glossary.md#term-percentile) (مثلاً «صدک 80» یعنی مقداری که 80 درصد داده از آن کمترند) و رُند کردن به عددهای دوست‌داشتنی.
- یک **مدل احتمالی [calibrated](12-glossary.md#term-calibration)**: وقتی می‌گوید «80 درصد مطمئنم»، واقعاً در حدود 80 درصد موارد درست باشد.
- یک **چرخه‌ی عمر مدل**: نسخه‌بندی داده، [benchmark منجمد](12-glossary.md#term-frozen-benchmark)، [champion/challenger](12-glossary.md#term-champion-challenger) (مدل فعلی در برابر مدل نامزد)، پایش [drift](12-glossary.md#term-data-drift) (تغییر تدریجی دنیا که مدل را بدتر می‌کند) و rollback.
- و در پایان یک **سرویس واقعی TypeScript** که مدل را بدون پایتون اجرا می‌کند و تست دارد؛ نتیجه‌ی [پروژه‌ی واقعی](project/README.md).

<a id="sec-4"></a>

## 4. فصل به فصل، و چرا به این ترتیب

ترتیب را طوری چیده‌ایم که هر فصل فقط روی چیزهایی تکیه کند که قبلاً یاد گرفته‌ای.

</div>

<div dir="rtl">

| Chapter | Topic | Main data (Persian first) |
|---|---|---|
| [مقدمه](00-introduction.md) | This page | none |
| [0](00-setup.md) | Setup, the "light model" mindset | Digikala/SnappFood reviews |
| [0a](00a-python-for-data.md) | Python for data ([numpy](12-glossary.md#term-numpy), [pandas](12-glossary.md#term-pandas), [polars](12-glossary.md#term-polars), matplotlib) | reviews; Bike Sharing |
| [1](01-stats-ml-fundamentals.md) | Statistics and ML fundamentals | reviews; SMS Spam; Telco; Bike Sharing |
| [2](02-text-classification.md) | Text classification ([hashed](12-glossary.md#term-hash) n-grams) | PnSummary news titles; reviews; SMS Spam |
| [3](03-fuzzy-matching.md) | [Fuzzy matching](12-glossary.md#term-fuzzy-matching), [entity resolution](12-glossary.md#term-entity-resolution) | ArmanPersoNER names; Abt-Buy |
| [4](04-anomaly-detection.md) | Robust anomaly detection | Tehran PM2.5; [NAB](12-glossary.md#term-nab) |
| [5](05-forecasting.md) | Time-series forecasting | Tehran PM2.5; Bike Sharing |
| [6](06-recurring-events.md) | Recurring-event detection | SnappFood comments; Online Retail II |
| [7](07-quantile-suggestions.md) | Quantile-based suggestions | Tehran PM2.5; Household Power |
| [8](08-calibration.md) | Probabilities and calibration | SnappFood comments; Telco |
| [9](09-model-lifecycle.md) | Model lifecycle, shipping to TypeScript | SMS Spam |
| [10](10-capstone.md) | Capstone: review router | Digikala/SnappFood reviews |
| [پروژه](project/README.md) | A real project, challenge by challenge | SnappFood comments |
| [11](11-what-next.md) | What next, when light is not enough | PnSummary; Telco |
| [12](12-glossary.md) | Glossary | none |

</div>

<div dir="rtl">

### منطق ترتیب

1. **فصل 0 و 0a (راه‌اندازی و پایتون):** تا محیطت اجرا نشود و پایتون داده را نشناسی، هیچ فصل دیگری معنا ندارد. فصل 0 همان‌جا یک آزمایش کوچک دارد: یک [rule](12-glossary.md#term-rule) دستی، یک آمار ساده و یک مدل کوچک روی نظرهای فارسی. نتیجه‌ی اندازه‌گیری ما: به ترتیب [accuracy](12-glossary.md#term-accuracy) (درصد پاسخ‌های درست) برابر 0.732، 0.818 و 0.870 شد؛ baseline «همیشه کلاس پرتکرار» 0.482 داشت.
2. **فصل 1 (آمار و مبانی ML):** میانه، quantile، احتمال، تقسیم داده به [train](12-glossary.md#term-train-val-test) و test، [overfitting](12-glossary.md#term-overfitting) و metricها. همه‌ی فصل‌های بعد به اینجا ارجاع می‌دهند، پس زودتر از همه می‌آید.
3. **فصل 2 (متن):** اولین مدل واقعی. متن آسان‌ترین راه برای دیدن کل چرخه است: داده، ویژگی، مدل، آستانه، ارزیابی. روی عنوان‌های خبری، [macro-F1](12-glossary.md#term-f1) ([میانگین](12-glossary.md#term-mean) F1 همه‌ی کلاس‌ها؛ [فصل 1](01-stats-ml-fundamentals.md#precision-recall)) روی داده‌ی [dev](12-glossary.md#term-dev)، یعنی بخشی از داده که برای انتخاب تنظیمات کنار می‌گذاریم، برابر 0.690 شد.
4. **فصل 3 (تطبیق نام):** همان n-gramها، این بار برای سنجیدن شباهت دو رشته. [نرمال‌سازی](12-glossary.md#term-normalization) فارسی (یکی‌کردن ي عربی و ی فارسی، و برخورد درست با نیم‌فاصله) اینجا هم دیده می‌شود. بهترین روش، `token_sort_ratio` روی نام‌های نرمال‌شده، به F1 برابر 0.954 رسید.
5. **فصل 4 و 5 (ناهنجاری و پیش‌بینی):** از متن به عدد در زمان. اول «چه چیزی غیرعادی است» (با آمار مقاوم)، بعد «فردا چه می‌شود» (با backtest و baseline). در فصل 4 آشکارساز فصلی روی [NAB](12-glossary.md#term-nab) هر 5 پنجره‌ی ناهنجاری [برچسب](12-glossary.md#term-label)‌خورده را پیدا کرد (با 3 هشدار اشتباه)، و در فصل 5 مدل سبک [ridge](12-glossary.md#term-ridge) (مدل خطی که وزن‌های بزرگ را جریمه می‌کند) روی PM2.5 تهران [WAPE](12-glossary.md#term-mase) برابر 0.267 داشت. WAPE مجموع خطاهای مطلق تقسیم بر مجموع مقدار واقعی است و کمتر بهتر است.
6. **فصل 6 و 7 (رفتار تکرارشونده و quantile):** دو ابزار کوچک ولی بسیار کاربردی که با همان آمار فصل 1 ساخته می‌شوند. در فصل 6 پیش‌بینی‌هایی که از دروازه‌ی «نظم رفتار» گذشتند (حدود 8 درصد موارد) [hit rate](12-glossary.md#term-hit-rate) برابر 0.675 داشتند؛ hit rate یعنی درصد پیش‌بینی‌هایی که تاریخشان با خطای حداکثر 7 روز درست بود.
7. **فصل 8 (calibration):** تا اینجا از «نمره» استفاده کرده‌ایم. حالا یاد می‌گیری نمره را به احتمال قابل‌اعتماد تبدیل کنی و آستانه را با هزینه‌ی واقعی انتخاب کنی.
8. **فصل 9 (چرخه‌ی عمر):** مدل خوب کافی نیست؛ باید نسخه‌بندی، پایش و انتقالش به TypeScript را بلد باشی.
9. **فصل 10 (capstone):** همه‌ی قطعات متن، calibration، abstain و TypeScript در یک خط لوله‌ی کوچک. نتیجه روی [benchmark](12-glossary.md#term-benchmark) منجمد (مجموعه‌ی آزمونی که هیچ‌وقت برای تنظیم مدل به آن نگاه نمی‌کنیم): دقت روی پاسخ‌های پذیرفته‌شده 0.888.
10. **پروژه‌ی واقعی:** این بار داده‌ی کثیف و بزرگ (1.29 میلیون نظر خام، 1,162,150 ردیف تمیز) و هفت چالش واقعی، از داده‌ی ناهمگون تا سرویس و مانیتورینگ.
11. **فصل 11 (بعد از این چه؟):** کجا مدل سبک کافی نیست، و چک‌لیست تصمیم.
12. **فصل 12 (واژه‌نامه):** مرجع اصطلاحات؛ هر وقت به واژه‌ای برخوردی که یادت نیست، به آن سر بزن.

<a id="sec-5"></a>

## 5. نقشه‌ی سفر

در هر دو نمودار پیکان‌ها نشان می‌دهند «این فصل به آن فصل نیاز دارد».

</div>

```mermaid
flowchart LR
    I[Intro] --> S[00 Setup and mindset]
    S --> P[00a Python for data]
    P --> F[01 Stats and ML basics]
    F --> T[02 Text classification]
    F --> A[04 Anomalies]
    F --> Q[07 Quantiles]
    T --> M[03 Fuzzy matching]
    A --> FC[05 Forecasting]
    F --> R[06 Recurring events]
    T --> C[08 Calibration]
    C --> L[09 Model lifecycle]
    FC --> L
    R --> L
    Q --> L
    M --> L
    L --> K[10 Capstone]
    K --> PR[Real project]
    PR --> N[11 What next]
    N --> G[12 Glossary]
```

<div dir="rtl">

اگر Mermaid در نمایشگر تو رندر نمی‌شود، همان نقشه به‌صورت متن ساده:

</div>

```text
Intro -> 00 Setup -> 00a Python -> 01 Stats/ML basics
                                     |
        +-------------+--------------+---------------+--------------+
        |             |              |               |              |
   02 Text        04 Anomalies    06 Recurring    07 Quantiles       |
        |             |              |               |              |
   03 Fuzzy       05 Forecasting     |               |         08 Calibration (needs 02)
        |             |              |               |              |
        +-------------+--------------+---------------+--------------+
                                     |
                              09 Model lifecycle
                                     |
                              10 Capstone
                                     |
                              Real project (7 challenges)
                                     |
                              11 What next -> 12 Glossary
```

<div dir="rtl">

<a id="sec-6"></a>

## 6. داده‌هایی که استفاده می‌کنیم

همه‌ی داده‌ها عمومی و رایگان‌اند. ستون «Licence» را همان‌طور که در منبع آمده نوشته‌ایم؛ اگر مجوز مشخص نیست، می‌نویسیم «not stated» و داده را فقط برای آموزش استفاده می‌کنیم. جدول کامل با لینک و [SHA-256](12-glossary.md#term-checksum) (اثر انگشتی از فایل که سالم‌بودن دانلود را تضمین می‌کند) در `uv run python code/get_data.py --list` هست.

</div>

| Dataset ([registry](12-glossary.md#term-registry) name) | Language | Used in | Download | Licence |
|---|---|---|---|---|
| Digikala/SnappFood reviews (`dksf-sentiment`) | fa | 0, 0a, 1, 2, 10 | 3.7 MB | not stated (educational use) |
| PnSummary news titles (`pn-summary`) | fa | 2, 11 | 89.6 MB | MIT (per Hugging Face card) |
| ArmanPersoNER names (`arman-ner`) | fa | 3 | 1.9 MB | academic research use only |
| Tehran PM2.5, hourly (`tehran-pm25`) | fa | 4, 5, 7 | 24.0 MB | not stated (educational use) |
| SnappFood comments (`snappfood-comments`) | fa | 6, 8, project | 476.3 MB (LARGE) | Apache-2.0 (per Hugging Face card) |
| SMS Spam Collection (`sms-spam`) | en | 1, 2, 9 | 203 KB | CC BY 4.0 |
| Bike Sharing (`bike-sharing`) | en | 0a, 1, 5 | 280 KB | CC BY 4.0 |
| NAB (`nab`) | en | 4 | 1.9 MB | MIT |
| Abt-Buy (`abt-buy`) | en | 3 | 135 KB | CC BY 4.0 |
| Online Retail II (`online-retail-ii`) | en | 6 | 45.6 MB | CC BY 4.0 |
| Household Power (`household-power`) | en | 7 | 20.6 MB | CC BY 4.0 |
| Telco [Churn](12-glossary.md#term-churn) (`telco-churn`) | en | 1, 8, 11 | 970 KB | not stated (educational use) |

<div dir="rtl">

دو نکته درباره‌ی داده‌ها:

- **مجموعه‌داده‌ی بزرگ (SnappFood، حدود 476 مگابایت):** فقط در فصل 6، فصل 8 و پروژه لازم است. اگر فضا یا اینترنت محدودی داری، فصل‌های دیگر را اول برو و این‌ها را آخر بگذار.
- **داده‌ی شخصی:** در نظرهای سرویس غذا نام و شناسه‌ی مشتری هست. کد ما آن‌ها را بلافاصله هش می‌کند یا کنار می‌گذارد و هرگز چاپ نمی‌کند؛ این خودش یک تمرین حریم خصوصی است.

<a id="sec-7"></a>

## 7. چطور مطالعه کنی

**قاعده‌ی اصلی: هر قطعه کد را اجرا کن.** خواندن کد یادگیری را شبیه تماشای آشپزی می‌کند. دستور را در ترمینال و همیشه از ریشه‌ی پوشه‌ی `light-ml-tutorial` می‌زنی. `uv` ابزاری است که محیط پایتون را می‌سازد و اسکریپت را داخل آن اجرا می‌کند؛ نصب `uv`، باز کردن ترمینال و رفتن به آن پوشه در [فصل 0](00-setup.md) قدم‌به‌قدم آمده است.

</div>

```bash
uv run python code/ch00_rule_vs_model.py
```

<div dir="rtl">

یک ترتیب مطالعه‌ی پیشنهادی برای هر فصل:

1. **هدف فصل** را بخوان و از خودت بپرس «بعد از این فصل چه کاری از دستم برمی‌آید؟».
2. **شهود** و مثال کوچک را بخوان؛ بعد کد را اجرا کن و خروجی را با متن مقایسه کن. (اگر عدد متفاوتی دیدی، معمولاً نسخه‌ی کتابخانه‌ها فرق دارد. زمان اجرا همیشه فرق می‌کند، ولی دقت و F1 با seed ثابت باید یکی باشد.)
3. **یک چیز را عمداً خراب کن:** آستانه را عوض کن، ویژگی را بردار، نرمال‌سازی را حذف کن. فهمیدن از اینجا می‌آید.
4. **تمرین‌ها** را قبل از دیدن حل انجام بده. حل‌ها داخل بخش‌های تاشو (با عنوان Solution یا «راه‌حل») بسته‌اند تا وسوسه نشوی؛ با کلیک رویشان باز می‌شوند.
5. **اشتباه‌های رایج** را آخر بخوان؛ بعد از اینکه خودت دچارشان شدی بیشتر یادت می‌ماند.

### کادر «داده‌ها» و `get_data.py`

هر فصلی که داده دارد یک کادر «داده‌ها» دارد: نام مجموعه‌داده، صفحه‌ی منبع، آدرس مستقیم فایل، مجوز، حجم، دستور دانلود و روش دستی. دستورها:

</div>

```bash
uv run python code/get_data.py --list              # what exists, size, licence
uv run python code/get_data.py pn-summary          # one dataset
uv run python code/get_data.py all                 # everything except the large ones
uv run python code/get_data.py all --include-large # also the 476 MB SnappFood file
uv run python code/get_data.py --verify            # SHA-256 check of what you downloaded
```

<div dir="rtl">

اسکریپت‌های فصل‌ها هم خودشان در صورت نبودن داده آن را می‌گیرند، پس معمولاً لازم نیست از قبل چیزی دانلود کنی. فایل‌ها در `data/<name>/` ذخیره می‌شوند و git آن پوشه را نادیده می‌گیرد. اگر دانلود خودکار جواب نداد، کادر هر فصل روش دستی را می‌گوید.

### زمان لازم

جدول زیر **برآورد** ماست، نه اندازه‌گیری دقیق. زمان تو به سرعت خواندن، تجربه‌ی قبلی و تعداد تمرین‌ها بستگی دارد. زمان اجرای کدها (مثلاً دانلود و کش اولیه) جدا از این است؛ بعضی اسکریپت‌ها در اجرای اول چند دقیقه طول می‌کشند.

</div>

| Chapter | Estimated hours (reading + running + exercises) |
|---|---|
| Intro | 0.5 |
| 0 Setup and mindset | 1.5 |
| 0a Python for data | 3 |
| 1 Stats and ML fundamentals | 4 |
| 2 Text classification | 3.5 |
| 3 Fuzzy matching | 3 |
| 4 Anomaly detection | 3.5 |
| 5 Forecasting | 4 |
| 6 Recurring events | 3 |
| 7 Quantile suggestions | 2.5 |
| 8 Calibration | 3.5 |
| 9 Model lifecycle | 4 |
| 10 Capstone | 3 |
| Real project (7 parts) | 8 |
| 11 What next | 1.5 |
| **Total** | **about 48** |

<div dir="rtl">

یعنی با روزی دو ساعت، در حدود سه هفته و نیم. لازم نیست همه را پشت سر هم بخوانی.

### مسیرهای کوتاه‌تر

- **«فقط می‌خواهم یک مدل متنی را به سرویس Node ببرم»:** مقدمه، 0، 0a، 1، 2، 9، 10.
- **«سری زمانی و پایش»:** مقدمه، 0، 0a، 1، 4، 5، 7، 9.
- **«می‌خواهم ببینم در عمل چه می‌شود»:** مقدمه، 0، 0a، 1، 2، 8، و بعد پروژه‌ی واقعی.

اگر مسیر کوتاه را انتخاب کردی، فصل‌های بقیه را بعداً مثل مرجع به‌کار ببر؛ هر فصل لینک پیش‌نیازهایش را دارد.

<a id="sec-8"></a>

## 8. اگر به مشکل خوردی

1. **اسکریپت اجرا نمی‌شود:** از ریشه‌ی پوشه‌ی دوره اجرا کنی؟ `uv sync` را زده‌ای؟ در ویندوز اگر چاپ فارسی خراب شد، قبل از اجرا `PYTHONUTF8=1` را تنظیم کن (جزئیات در [فصل 0](00-setup.md)).
2. **دانلود نمی‌شود:** `get_data.py --list` و بعد روش دستی همان کادر «داده‌ها».
3. **خطای حافظه یا paging-file در ویندوز:** معمولاً وقتی چند فرایند سنگین هم‌زمان اجرا شده‌اند؛ بقیه را ببند و دوباره اجرا کن.
4. **عدد من با متن فرق دارد:** نسخه‌ی کتابخانه‌ها را با `uv run python -c "import sklearn; print(sklearn.__version__)"` ببین و با جدول فصل 0 مقایسه کن؛ دقت و F1 با seed ثابت باید یکی باشند، زمان‌ها نه.
5. **متن مبهم است یا واژه‌ای قبل از توضیح آمده:** گزارش کن. برای گزارش مشکل، این‌ها را بنویس: فصل و عنوان بخش، دستوری که اجرا کردی، خروجی کامل خطا (یا عدد متفاوت)، سیستم‌عامل و نسخه‌ی پایتون. روش دقیق گزارش در [فهرست دوره](README.md) آمده است.

<a id="sec-9"></a>

## 9. شروع کنیم

اگر پایتون و [uv](12-glossary.md#term-uv) را آماده داری، برو به [فصل 0: راه‌اندازی و ذهنیت مدل سبک](00-setup.md). اگر نه، همان فصل قدم‌به‌قدم می‌گوید چه کنی.

</div>

<!-- nav-footer -->
---

<div dir="rtl">

[فهرست دوره](README.md) · بعدی: [فصل 0: راه‌اندازی و ذهنیت «مدل سبک»](00-setup.md)

<sub>[یادستان](https://yaadestan.com) — <bdi>https://yaadestan.com</bdi></sub>

</div>
<!-- /nav-footer -->

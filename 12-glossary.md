<div dir="rtl">

# واژه‌نامه

</div>

<div dir="rtl">

این صفحه همه‌ی اصطلاح‌های فنی دوره را یک‌جا جمع کرده است: هر اصطلاح یک توضیح کوتاه دارد، گاهی یک مثال کوچک، و پیوندی به جایی که در متن به‌تفصیل آموزش داده شده است. در خود فصل‌ها هم هر اصطلاح در اولین استفاده‌اش در هر فایل به همین‌جا پیوند خورده است.

اصطلاح‌های انگلیسی به ترتیب حروف الفبای لاتین آمده‌اند و در پایان، فهرست الفبایی معادل‌های فارسی را می‌بینی که به همان مدخل‌ها اشاره می‌کنند. اگر اصطلاحی را اینجا پیدا نکردی، از [فهرست کلی](README.md) شروع کن.

</div>

<div dir="rtl">

**پرش به حرف:** [A](#letter-a) · [B](#letter-b) · [C](#letter-c) · [D](#letter-d) · [E](#letter-e) · [F](#letter-f) · [G](#letter-g) · [H](#letter-h) · [I](#letter-i) · [J](#letter-j) · [K](#letter-k) · [L](#letter-l) · [M](#letter-m) · [N](#letter-n) · [O](#letter-o) · [P](#letter-p) · [Q](#letter-q) · [R](#letter-r) · [S](#letter-s) · [T](#letter-t) · [U](#letter-u) · [V](#letter-v) · [W](#letter-w) · [Z](#letter-z) · [فارسی](#fa-index)

</div>


<a id="letter-a"></a>

## A

<a id="term-ablation"></a>

### ablation

<div dir="rtl">

آزمایشی که در آن اجزای مدل را یکی‌یکی کم یا زیاد می‌کنیم تا بفهمیم هر جزء چقدر اثر دارد.

مثال: فقط word، فقط char، هر دو: سه مدل، سه عدد macro-F1.

آموزش کامل: [داده‌ی اصلی: عنوان خبرهای فارسی (PnSummary)](02-text-classification.md#pnsummary)

</div>

<a id="term-abstain"></a>

### abstain

<div dir="rtl">

وقتی مدل مطمئن نیست، به‌جای حدس زدن «نمی‌دانم» می‌گوید و کار به آدم یا قاعده‌ی دیگری سپرده می‌شود. با یک `threshold` روی احتمال کنترل می‌شود.

آموزش کامل: [threshold و abstain](02-text-classification.md#threshold-abstain)

</div>

<a id="term-accuracy"></a>

### accuracy

<div dir="rtl">

نسبت پیش‌بینی‌های درست به کل. اگر کلاس‌ها نامتوازن باشند فریبنده است.

مثال: اگر 95 درصد پیام‌ها ham باشند، مدلی که همیشه «ham» می‌گوید accuracy برابر 0.95 دارد و هیچ spam را نمی‌گیرد.

آموزش کامل: [Accuracy و چرا گاهی دروغ می‌گوید](01-stats-ml-fundamentals.md#accuracy)

</div>

<a id="term-adwin"></a>

### ADWIN

<div dir="rtl">

یک آشکارساز [drift](#term-drift) برای جریان داده که پنجره‌ی اخیر را با پنجره‌ی قدیمی‌تر مقایسه می‌کند و وقتی میانگین‌ها معنادار فرق کنند هشدار می‌دهد.

مثال: اگر میانگین خطای مدل در نیمه‌ی تازه‌ی پنجره به‌طور معنادار از نیمه‌ی قدیمی‌تر بیشتر شود، ADWIN پنجره را کوتاه می‌کند و هشدار می‌دهد.

آموزش کامل: [مانیتورینگ drift](09-model-lifecycle.md#drift)

</div>

<a id="term-aic"></a>

### AIC

<div dir="rtl">

معیاری برای انتخاب بین چند مدل آماری: برازش خوب را پاداش می‌دهد و پیچیدگی را جریمه می‌کند؛ کمتر بهتر است.

مثال: دو مدل ETS روی همان سری، با AIC برابر 410 و 395: مدل دوم بهتر است، چون AIC کمتر است.

آموزش کامل: [ETS و Holt-Winters در یک پاراگراف](05-forecasting.md#ets)

</div>

<a id="term-alert"></a>

### alert

<div dir="rtl">

هشداری که سامانه وقتی مقدار از آستانه می‌گذرد می‌دهد. هشدار اشتباه را [false alarm](#term-false-alarm) می‌نامیم.

مثال: «اگر PSI هفتگی دو هفته‌ی پشت‌سرهم از 0.1 بالاتر رفت، به تیم پیام بده.»

آموزش کامل: [alert، false alert و recall](04-anomaly-detection.md#alert-recall)

</div>

<a id="term-anomaly-detection"></a>

### anomaly detection

<div dir="rtl">

پیدا کردن نقطه‌هایی که نسبت به «رفتار معمول» عجیب‌اند. عجیب بودن همیشه نسبی است: ساعت 3 صبح ترافیک کم عادی است، ساعت 9 صبح نه.

آموزش کامل: [فصل 4: تشخیص ناهنجاری مقاوم (Robust Anomaly Detection)](04-anomaly-detection.md#top)

</div>

<a id="term-array"></a>

### array

<div dir="rtl">

ساختار داده‌ی چندبعدی و هم‌نوع numpy که عملیات روی همه‌ی عناصر را یک‌جا و سریع انجام می‌دهد.

مثال: `np.array([1, 2, 3]) * 2` یک آرایه‌ی تازه می‌دهد: `[2, 4, 6]`.

آموزش کامل: [numpy: آرایه‌ها و محاسبه‌ی برداری](00a-python-for-data.md#numpy)

</div>

<a id="term-ascii"></a>

### ASCII

<div dir="rtl">

کدگذاری ساده‌ی 128 نویسه (حروف لاتین، رقم‌ها، علامت‌ها)؛ رقم‌های 0 تا 9 فارسی و عربی ASCII نیستند.

مثال: `123` ASCII است؛ `۱۲۳` نیست.

آموزش کامل: [نیم‌فاصله و نرمال‌سازی](01-stats-ml-fundamentals.md#zwnj)

</div>


<a id="letter-b"></a>

## B

<a id="term-backtest"></a>

### backtest

<div dir="rtl">

آزمودن یک روش پیش‌بینی روی گذشته به‌همان شکلی که در عمل به‌کار می‌رود: در هر «مبدأ» فقط با داده‌ی قبل از آن آموزش می‌دهیم و آینده‌ی بعدش را پیش‌بینی می‌کنیم.

مثال: برای پیش‌بینی 7 روز آینده، ده مبدأ مختلف برمی‌داریم؛ در هر مبدأ فقط با روزهای قبل از آن آموزش می‌دهیم و همان 7 روز بعدش را می‌سنجیم.

آموزش کامل: [چرا backtest و نه یک تقسیم ساده؟](05-forecasting.md#backtest)

</div>

<a id="term-baseline"></a>

### baseline

<div dir="rtl">

ساده‌ترین روش معقول (مثلاً «همیشه کلاس پرتکرار» یا «مقدار دیروز») که هر مدل باید از آن بهتر باشد تا ارزش داشته باشد.

آموزش کامل: [Baseline: هر پروژه از اینجا شروع می‌شود](01-stats-ml-fundamentals.md#baseline)

</div>

<a id="term-bayes"></a>

### Bayes

<div dir="rtl">

قاعده‌ای که احتمال یک علت را بعد از دیدن شواهد به‌روز می‌کند: احتمال spam بودن بعد از دیدن کلمه‌ی «free».

مثال با عددهای فرضی: 13٪ پیام‌ها spam‌اند. کلمه‌ی «free» در 60٪ از spamها و 3٪ از hamها هست. احتمال spam بودن پیامی که «free» دارد این‌طور حساب می‌شود:

<div dir="ltr">

```text
P(spam | free) = 0.6 * 0.13 / (0.6 * 0.13 + 0.03 * 0.87) = 0.75 (approximately)
```

</div>

یعنی حدود 75٪ از پیام‌هایی که «free» دارند spam‌اند.

آموزش کامل: [قضیه‌ی Bayes](01-stats-ml-fundamentals.md#bayes)

</div>

<a id="term-benchmark"></a>

### benchmark

<div dir="rtl">

مجموعه‌داده‌ی استانداردی با جواب درست معلوم که روش‌ها را با آن مقایسه می‌کنیم.

مثال: چند صد جفت نام که برای هر جفت می‌دانیم یک موجودیت‌اند یا نه؛ هر روش تطبیق را روی همین جفت‌ها می‌سنجیم.

آموزش کامل: [ساختن benchmark فارسی با truth دقیق](03-fuzzy-matching.md#er-benchmark)

</div>

<a id="term-bias-variance"></a>

### bias-variance

<div dir="rtl">

تعادل بین مدلی که خیلی ساده است (خطای سیستماتیک، bias) و مدلی که خیلی حساس به نمونه‌ی آموزشی است (واریانس).

توجه: «bias» در اینجا یعنی خطای سیستماتیک؛ با «bias» به معنی عدد ثابتِ مدل خطی ([weight / bias](#term-weight)) فرق دارد.

مثال: خط راستی که به داده‌ی منحنی‌شکل برازش کنیم bias زیاد دارد؛ درختی که هر نقطه‌ی آموزشی را حفظ کند واریانس زیاد دارد.

آموزش کامل: [Overfitting و underfitting](01-stats-ml-fundamentals.md#overfitting)

</div>

<a id="term-bin"></a>

### bin / binning

<div dir="rtl">

یک بازه یا «سطل» از محور اعداد؛ binning یعنی تقسیم داده یا احتمال‌ها به چند بازه‌ی پشت‌سرهم و شمردن یا میانگین‌گرفتن داخل هر بازه (در histogram و reliability diagram). نزدیک به [bucket](#term-bucket) است، با این فرق که bin همیشه یک بازه‌ی عددی است.

مثال: احتمال‌ها را در 10 bin می‌ریزیم: 0 تا 0.1، 0.1 تا 0.2، ... و برای هر bin سهم واقعی ناراضی‌ها را حساب می‌کنیم.

آموزش کامل: [توزیع‌ها و histogram](01-stats-ml-fundamentals.md#distributions)

</div>

<a id="term-blocking"></a>

### blocking

<div dir="rtl">

برای اینکه همه‌ی جفت‌ها را مقایسه نکنیم، رکوردها را در «بلوک» می‌گذاریم و فقط داخل هر بلوک مقایسه می‌کنیم. مثلاً فقط محصول‌هایی که یک کد مدل مشترک دارند.

آموزش کامل: [blocking و کد مدل](03-fuzzy-matching.md#blocking)

</div>

<a id="term-bootstrap"></a>

### bootstrap

<div dir="rtl">

نمونه‌گیری مکرر با جایگزینی از داده‌ی خودمان، برای تخمین عدم‌قطعیت یک عدد.

مثلاً بازه‌ی اطمینان تفاوت دو مدل را می‌سازد، یعنی بازه‌ای که می‌گوید تفاوت واقعی احتمالاً کجاست. در «paired bootstrap» هر بار برای هر دو مدل همان ردیف‌ها نمونه‌گیری می‌شود تا تفاوتشان منصفانه سنجیده شود.

آموزش کامل: [کد 2: threshold از روی هزینه، shadow mode و پایش در زمان](08-calibration.md#cost-threshold-shadow)

</div>

<a id="term-brier-score"></a>

### Brier score

<div dir="rtl">

میانگین مربع اختلاف احتمال پیش‌بینی‌شده با نتیجه‌ی واقعی (0 یا 1). هرچه کمتر، بهتر.

مثال: پیش‌بینی 0.9 وقتی نتیجه 1 شد: `(0.9 - 1)^2 = 0.01`.

آموزش کامل: [امتیازهای calibration](08-calibration.md#calibration-scores)

</div>

<a id="term-broadcasting"></a>

### broadcasting

<div dir="rtl">

قاعده‌ی numpy برای عملیات بین آرایه‌هایی با شکل متفاوت: آرایه‌ی کوچک‌تر خودش را برای هماهنگی با بزرگ‌تر «تکرار» می‌کند.

مثال: `np.array([1,2,3]) + 10` به هر عنصر 10 اضافه می‌کند.

آموزش کامل: [numpy](00a-python-for-data.md#numpy)

</div>

<a id="term-bucket"></a>

### bucket

<div dir="rtl">

یک «سطل» یا خانه؛ در hashing هر ویژگی به یکی از bucketها می‌افتد و در تحلیل فصلی هر ترکیب مثل «سه‌شنبه ساعت 10» یک bucket است. وقتی سطل یک بازه‌ی عددی باشد (مثل نمودار reliability)، به آن [bin](#term-bin) می‌گویند.

آموزش کامل: [شهود: متن چطور عدد می‌شود؟](02-text-classification.md#text-to-numbers)

</div>


<a id="letter-c"></a>

## C

<a id="term-cadence"></a>

### cadence

<div dir="rtl">

ریتم تکرار یک رویداد، مثلاً هفتگی یا ماهانه.

آموزش کامل: [شهود: چرا نمی‌شود فقط گفت «هر 7 روز»؟](06-recurring-events.md#cadence-intuition)

</div>

<a id="term-calibration"></a>

### calibration

<div dir="rtl">

اینکه احتمال‌هایی که مدل می‌دهد راست بگویند: از بین همه‌ی مواردی که مدل «0.7» گفته، حدود 70 درصد واقعاً مثبت باشند.

آموزش کامل: [امتیازهای calibration](08-calibration.md#calibration-scores)

</div>

<a id="term-calibrator"></a>

### calibrator

<div dir="rtl">

تابع کوچکی که امتیاز خام مدل را به احتمالی قابل‌اعتماد نگاشت می‌کند (sigmoid، isotonic یا temperature).

مثال: نمره‌ی 0.8 را به 0.7 نگاشت می‌کند چون در عمل فقط 70 درصد چنین موردهایی درست‌اند.

آموزش کامل: [روش‌های calibration](08-calibration.md#calibration-methods)

</div>

<a id="term-canonical"></a>

### canonical name

<div dir="rtl">

نام استاندارد و نماینده‌ی یک گروه از نوشته‌های مختلفِ یک موجودیت.

مثال: «نفت ایران»، «شرکت نفت ایران» و «نفت ايران» (با «ي» عربی) در یک خوشه‌اند و «شرکت نفت ایران» به‌عنوان نام canonical انتخاب می‌شود.

آموزش کامل: [گام سوم: dedupe یک ستون کثیف (خوشه‌بندی)](03-fuzzy-matching.md#dedupe-clustering)

</div>

<a id="term-champion-challenger"></a>

### champion / challenger

<div dir="rtl">

champion مدلی است که الان در سرویس کار می‌کند و challenger مدل جدیدی که می‌خواهد جایش را بگیرد. فقط با شواهد اندازه‌گیری‌شده و یک قاعده‌ی از قبل نوشته‌شده جابه‌جا می‌شوند.

مثال: champion نسخه‌ی 1.0.0 است و challenger مدلی با یک سال داده‌ی بیشتر؛ فقط اگر قاعده‌ی از پیش‌نوشته برقرار شد (چالش 7 پروژه)، جایش را می‌گیرد.

آموزش کامل: [champion / challenger: چه موقع مدل جدید جای قبلی را بگیرد؟](09-model-lifecycle.md#champion-challenger)

</div>

<a id="term-char-ngram"></a>

### char n-gram

<div dir="rtl">

n-gram روی حرف‌ها، نه کلمه‌ها. با آن غلط املایی و نیم‌فاصله کمتر آزار می‌دهند.

مثال: «کتاب» دو `3-gram` نویسه‌ای دارد: «کتا» و «تاب».

آموزش کامل: [شهود: متن چطور عدد می‌شود؟](02-text-classification.md#char-ngrams)

</div>

<a id="term-checksum"></a>

### checksum

<div dir="rtl">

اثر انگشتی از محتوای یک فایل (مثلاً با SHA-256). اگر حتی یک بایت عوض شود، اثر انگشت فرق می‌کند؛ پس دست‌کاری یا خرابی دانلود را می‌گیرد.

آموزش کامل: [نسخه‌بندی داده: shard‌های immutable، manifest و checksum](09-model-lifecycle.md#versioning)

</div>

<a id="term-churn"></a>

### churn

<div dir="rtl">

ریزش مشتری: مشتری‌ای که سرویس را ترک می‌کند.

مثال: اگر از 1000 مشتری ماه قبل 50 نفر این ماه رفته باشند، نرخ ریزش 5٪ است.

آموزش کامل: [داده‌ی دوم (جدولی): ریزش مشتری مخابرات (Telco)](08-calibration.md#telco)

</div>

<a id="term-class-imbalance"></a>

### class imbalance

<div dir="rtl">

وقتی یک کلاس بسیار بیشتر از کلاس دیگر است، مثلاً 13 درصد spam در برابر 87 درصد ham.

آموزش کامل: [baseline و دو دام: تکراری‌ها و class imbalance](02-text-classification.md#imbalance-dedupe)

</div>

<a id="term-classifier"></a>

### classifier

<div dir="rtl">

مدلی که به هر نمونه یکی از چند کلاس (برچسب) را نسبت می‌دهد.

مثال: مدلی که نظر «غذا سرد بود» را به کلاس «منفی» و «عالی بود» را به کلاس «مثبت» می‌دهد.

آموزش کامل: [فصل 2: طبقه‌بندی متن فارسی با n-gramهای هش‌شده و یک مدل خطی](02-text-classification.md#top)

</div>

<a id="term-clustering"></a>

### clustering

<div dir="rtl">

گروه‌بندی رکوردهای شبیه به هم، بدون اینکه برچسب از قبل داشته باشیم.

مثال: 1000 نام نوشته‌شده‌ی فروشگاه را بدون هیچ برچسبی به چند گروه تقسیم می‌کنیم که هر گروه یک فروشگاه است.

آموزش کامل: [گام سوم: dedupe یک ستون کثیف (خوشه‌بندی)](03-fuzzy-matching.md#dedupe-clustering)

</div>

<a id="term-compare-and-set"></a>

### compare-and-set

<div dir="rtl">

نوشتن شرطی: مقدار را فقط وقتی عوض کن که هنوز همان مقداری باشد که فکر می‌کردی. جلوی تداخل دو جابه‌جایی هم‌زمان نسخه‌ی مدل را می‌گیرد.

مثال: دو اپراتور هر دو revision شماره‌ی 1 را دیده‌اند؛ اولی نسخه‌ی جدید را زنده می‌کند و revision به 2 می‌رسد، و درخواست دومی با «من revision 1 را دیدم» رد می‌شود.

آموزش کامل: [champion / challenger: چه موقع مدل جدید جای قبلی را بگیرد؟](09-model-lifecycle.md#champion-challenger)

</div>

<a id="term-concept-drift"></a>

### concept drift

<div dir="rtl">

وقتی رابطه‌ی ورودی با جواب عوض می‌شود (مثلاً مردم طور دیگری شکایت می‌کنند)، نه فقط توزیع ورودی.

آموزش کامل: [مانیتورینگ drift](09-model-lifecycle.md#drift)

</div>

<a id="term-conformal"></a>

### conformal prediction

<div dir="rtl">

روشی برای ساختن بازه‌ی پیش‌بینی از روی خطاهای واقعی گذشته، بدون فرض توزیع خاص. [پوشش](#term-coverage) آن به «تبادل‌پذیری» ([exchangeability](#term-exchangeability)) خطاها وابسته است.

مثال: اگر 90٪ خطاهای مطلق گذشته کمتر از 12 بوده باشد، بازه‌ی 90٪ برای هر پیش‌بینی تازه «پیش‌بینی ± 12» است.

آموزش کامل: [بازه‌ی پیش‌بینی و پوشش واقعی](05-forecasting.md#prediction-intervals)

</div>

<a id="term-confusion-matrix"></a>

### confusion matrix

<div dir="rtl">

جدول `2×2` از درست و غلط‌های هر کلاس: TP (مثبتِ درست)، FP (مثبتِ غلط)، FN (منفیِ غلط) و TN (منفیِ درست).

مثال: از 100 نظر، 20 تا واقعاً منفی‌اند. مدل 15 تا از آن‌ها را درست «منفی» گفته (TP) و 5 تا را از دست داده (FN). از 80 نظر مثبت، 4 تا را اشتباهاً «منفی» گفته (FP) و 76 تا را درست (TN).

آموزش کامل: [ماتریس درهم‌ریختگی (confusion matrix)](01-stats-ml-fundamentals.md#confusion-matrix)

</div>

<a id="term-connected-components"></a>

### connected components

<div dir="rtl">

در یک گراف شباهت، هر مجموعه از رکوردهایی که با زنجیره‌ای از شباهت‌ها به هم وصل‌اند یک مؤلفه است؛ ساده است ولی ممکن است گروه‌های نامرتبط را با یک پیوند ضعیف به هم بچسباند (chaining).

مثال: اگر A به B شبیه باشد و B به C، ولی A به C نه، هر سه در یک مؤلفه می‌افتند.

آموزش کامل: [گام سوم: dedupe یک ستون کثیف (خوشه‌بندی)](03-fuzzy-matching.md#dedupe-clustering)

</div>

<a id="term-correlation"></a>

### correlation

<div dir="rtl">

عددی بین `-1` و `1` که می‌گوید دو مقدار چقدر با هم بالا و پایین می‌روند. همبستگی علّیت نیست.

مثال: تعداد بستنی‌های فروخته‌شده و تعداد شناگران ساحل با هم بالا می‌روند و همبستگی‌شان زیاد است. ولی بستنی باعث شنا نمی‌شود؛ هوای گرم هر دو را بالا می‌برد.

آموزش کامل: [همبستگی (correlation)](01-stats-ml-fundamentals.md#correlation)

</div>

<a id="term-cosine"></a>

### cosine similarity

<div dir="rtl">

شباهت دو بردار (فهرستی از عددها) با زاویه‌ی بین آن‌ها؛ 1 یعنی هم‌جهت، 0 یعنی بی‌ربط.

مثال: دو متن که n-gramهای مشترک زیادی دارند، بردارهایشان هم‌جهت‌تر است و cosine بزرگ‌تری می‌گیرند.

آموزش کامل: [شهود: چرا `==` کافی نیست](03-fuzzy-matching.md#er-intuition)

</div>

<a id="term-cost-matrix"></a>

### cost matrix

<div dir="rtl">

جدول هزینه یا سود هر نوع تصمیم (درست یا غلط). threshold خوب از روی همین جدول انتخاب می‌شود.

مثال: false alarm هزینه‌ی 1 و شکایت از دست‌رفته هزینه‌ی 8 دارد؛ پس اشتباه دوم 8 برابر بدتر است و threshold از 0.5 پایین‌تر می‌آید (با احتمال‌های راست، `1/9 ≈ 0.11`).

آموزش کامل: [مفاهیم این فصل](project/04-threshold-and-calibration.md#concepts)

</div>

<a id="term-coverage"></a>

### coverage

<div dir="rtl">

درصد دفعاتی که مقدار واقعی داخل بازه‌ی پیش‌بینی می‌افتد. بازه‌ی 80 درصدی باید حدود 80 درصد پوشش بدهد.

آموزش کامل: [بازه‌ی پیش‌بینی و پوشش واقعی](05-forecasting.md#prediction-intervals)

</div>

<a id="term-cross-validation"></a>

### cross-validation

<div dir="rtl">

داده را چند بخش (fold) می‌کنیم و هر بار با یک بخش آزمون می‌کنیم و با بقیه آموزش می‌دهیم؛ میانگین نتیجه‌ها قابل‌اعتمادتر از یک split است.

مثال: با 5 fold، داده را به 5 بخش تقریباً 20٪ی تقسیم می‌کنیم و 5 بار آموزش و آزمون می‌کنیم؛ نمره‌ی نهایی میانگین 5 عدد است.

آموزش کامل: [Cross-validation](01-stats-ml-fundamentals.md#cross-validation)

</div>

<a id="term-csv"></a>

### CSV

<div dir="rtl">

قالب متنی ساده‌ی جدول: هر سطر یک ردیف است و ستون‌ها با کاما از هم جدا می‌شوند. تقریباً هر ابزار داده آن را می‌خواند، ولی نوع ستون‌ها را ذخیره نمی‌کند.

مثال: خط `id,text,rating` و زیر آن `1,عالی بود,10`؛ هر خط یک ردیف است.

آموزش کامل: [DataFrame: pandas و polars کنار هم](00a-python-for-data.md#dataframe)

</div>


<a id="term-curl"></a>

### curl

<div dir="rtl">

ابزار خط فرمان برای فرستادن یک درخواست [HTTP](#term-http) و دیدن پاسخ؛ برای امتحان یک سرویس بدون نوشتن برنامه‌ی کلاینت. در PowerShell ویندوز باید `curl.exe` نوشت، چون `curl` نام مستعار فرمان دیگری است.

مثال: `curl -s localhost:8099/health` وضعیت سرویس را چاپ می‌کند.

آموزش کامل: [اجرای سرویس](project/06-package-and-serve.md#run-service)

</div>


<a id="term-cutoff"></a>

### cutoff

<div dir="rtl">

یک تاریخ ثابت که «امروز» فرض می‌کنیم: فقط داده‌ی قبل از آن را می‌بینیم و بعد پیش‌بینی را با رویدادهای بعد از آن می‌سنجیم.

مثال: با cutoff برابر `2024-01-01` فقط خریدهای قبل از آن را می‌بینیم و پیش‌بینی را با خریدهای بعد از آن می‌سنجیم.

آموزش کامل: [چطور درست ارزیابی کنیم](06-recurring-events.md#sec-7)

</div>

<a id="letter-d"></a>

## D

<a id="term-augmentation"></a>

### data augmentation

<div dir="rtl">

ساختن مثال‌های تازه از مثال‌های موجود، با تغییری که معنای برچسب را عوض نکند، تا مدل شکل‌های بیشتری از ورودی را ببیند.

مثال: نسخه‌ی بازنویسی‌شده‌ی 30٪ نظرهای قدیمی، با «aali» به‌جای «عالی»، به داده‌ی آموزش اضافه می‌شود و مدل املای تازه را هم یاد می‌گیرد.

آموزش کامل: [بخش دوم: مانیتورینگ و یک drift شبیه‌سازی‌شده](project/07-promotion-and-monitoring.md#sec-4)

</div>

<a id="term-data-drift"></a>

### data drift

<div dir="rtl">

تغییر توزیع ورودی‌ها نسبت به زمان آموزش، حتی اگر رابطه‌ی ورودی و جواب ثابت بماند.

مثال: بعد از یک کمپین، نظرها ناگهان کوتاه‌تر می‌شوند و کلمه‌های تازه می‌آیند؛ ورودی عوض شده، حتی اگر معنای «شکایت» همان باشد.

آموزش کامل: [مانیتورینگ drift](09-model-lifecycle.md#drift)

</div>

<a id="term-data-versioning"></a>

### data versioning

<div dir="rtl">

نگه‌داری داده در تکه‌های تغییرناپذیر (shard) با یک فهرست (manifest) که اسم، تعداد ردیف و hash هر تکه را ثبت می‌کند.

مثال: manifest می‌گوید `shard-0003.parquet` شامل 50000 ردیف با یک SHA-256 مشخص است؛ اگر فایل عوض شود، هش نمی‌خواند.

آموزش کامل: [نسخه‌بندی داده: shard‌های immutable، manifest و checksum](09-model-lifecycle.md#versioning)

</div>

<a id="term-dataframe"></a>

### DataFrame

<div dir="rtl">

جدول داده با ستون‌های نام‌دار، در pandas و polars.

مثال: جدولی با ستون‌های `text` و `rating`؛ `df['rating'].mean()` میانگین ستون امتیاز است.

آموزش کامل: [DataFrame: pandas و polars کنار هم](00a-python-for-data.md#dataframe)

</div>

<a id="term-decision-tree"></a>

### decision tree

<div dir="rtl">

مدلی که با چند پرسش پشت‌سرهم («آیا طول نظر بیشتر از 50 است؟») نمونه را به یک پاسخ می‌رساند. هرچه عمق (`max_depth`) بیشتر باشد، مدل پیچیده‌تر است و راحت‌تر overfit می‌شود. جنگل تصادفی (random forest) مجموعه‌ای از درخت‌های تصمیم است که با هم رأی می‌دهند.

آموزش کامل: [Overfitting و underfitting](01-stats-ml-fundamentals.md#overfitting)

</div>

<a id="term-dedupe"></a>

### dedupe

<div dir="rtl">

حذف یا ادغام رکوردهای تکراری.

مثال: «عالی» که 47,314 بار در داده‌ی پروژه آمده، بعد از dedupe یک ردیف می‌ماند.

آموزش کامل: [baseline و دو دام: تکراری‌ها و class imbalance](02-text-classification.md#imbalance-dedupe)

</div>

<a id="term-dense"></a>

### dense

<div dir="rtl">

آرایه‌ی کامل با همه‌ی درایه‌ها (حتی صفرها)؛ مقابل sparse.

مثال: وزن‌های 524288 سطل، اگر به‌صورت dense و با float32 (هر عدد 4 بایت) ذخیره شوند، حدود 2.1 مگابایت می‌شود.

آموزش کامل: [baseline و دو دام: تکراری‌ها و class imbalance](02-text-classification.md#imbalance-dedupe) (آخرین نکته: اندازه‌ی مدل)

</div>

<a id="term-deprecation"></a>

### deprecation

<div dir="rtl">

اعلام اینکه یک نام یا قابلیت در نسخه‌های بعدی حذف می‌شود؛ کتابخانه تا آن زمان هشدار می‌دهد.

مثال: pandas هشدار می‌دهد که `dayofweek` را باید با `day_of_week` عوض کنی.

آموزش کامل: [DataFrame](00a-python-for-data.md#dataframe)

</div>

<a id="term-detector"></a>

### detector

<div dir="rtl">

برنامه‌ای که برای هر نقطه‌ی داده تصمیم می‌گیرد غیرعادی هست یا نه.

مثال: قاعده‌ی «اگر `z > 4` بود هشدار بده» یک detector ساده است.

آموزش کامل: [ناهنجاری چیست](04-anomaly-detection.md#anomaly-idea)

</div>

<a id="term-dev"></a>

### dev set

<div dir="rtl">

بخشی از داده که برای انتخاب تنظیم‌ها (مثل آستانه) کنار می‌گذاریم؛ همان validation ([train / validation / test](#term-train-val-test)).

آموزش کامل: [داده‌ی اصلی: عنوان خبرهای فارسی (PnSummary)](02-text-classification.md#pnsummary)

</div>

<a id="term-distribution"></a>

### distribution

<div dir="rtl">

اینکه مقدارها چطور پخش شده‌اند: کجا زیاد و کجا کم.

مثال: طول نظرها در داده‌ی پروژه بیشتر کوتاه است (میانه‌ی 38 نویسه) و دم بلند دارد (بلندترین 1,736).

آموزش کامل: [توزیع‌ها و histogram](01-stats-ml-fundamentals.md#distributions)

</div>


<a id="term-drift"></a>

### drift

<div dir="rtl">

اصطلاح کلی برای تغییر دنیای واقعی نسبت به زمان آموزش مدل. اگر فقط توزیع ورودی‌ها عوض شود data drift است و اگر رابطه‌ی ورودی با جواب عوض شود concept drift.

مثال: از یک هفته به بعد مشتری‌ها «عالی» را «aali» می‌نویسند؛ مدل کلمه را نمی‌شناسد و کیفیتش افت می‌کند (چالش 7 پروژه، شبیه‌سازی‌شده).

آموزش کامل: [مانیتورینگ drift](09-model-lifecycle.md#drift)

</div>

<a id="term-dtype"></a>

### dtype

<div dir="rtl">

نوع داده‌ی ذخیره‌شده در یک آرایه یا ستون، مثل `int64`، `float32` یا رشته.

مثال: ستونی که به‌جای عدد، متن خوانده شود dtype اشتباه دارد.

آموزش کامل: [numpy](00a-python-for-data.md#numpy)

</div>

<a id="letter-e"></a>

## E

<a id="term-ece"></a>

### ECE

<div dir="rtl">

Expected Calibration Error: میانگین (وزن‌دار با سهم هر bin) فاصله‌ی احتمال پیش‌بینی‌شده تا نسبت واقعی در هر [bin](#term-bin)؛ عددی برای «چقدر calibrate نیست».

مثال: اگر احتمال گفته‌شده به‌طور میانگین 1.4 درصدواحد با نسبت واقعی فاصله داشته باشد، ECE برابر 0.014 است.

آموزش کامل: [امتیازهای calibration](08-calibration.md#calibration-scores)

</div>

<a id="term-edit-distance"></a>

### edit distance

<div dir="rtl">

کمترین تعداد ویرایش‌های تک‌حرفی (حذف، درج، جایگزینی) برای تبدیل یک رشته به دیگری؛ به شکل رایجش Levenshtein هم می‌گویند.

مثال: «تهران» به «طهران»: 1.

آموزش کامل: [شهود: چرا `==` کافی نیست](03-fuzzy-matching.md#er-intuition)

</div>

<a id="term-embedding"></a>

### embedding

<div dir="rtl">

تبدیل متن (یا هر چیز) به یک بردار عددی که معنا را تقریباً نگه می‌دارد؛ متن‌های هم‌معنی بردار نزدیک دارند.

مثال: «غذا سرد بود» و «غذا یخ کرده بود» بردارهایی نزدیک به هم می‌گیرند، با اینکه کلمه‌ی مشترک زیادی ندارند.

آموزش کامل: [Embedding و جست‌وجوی نزدیک‌ترین همسایه](11-what-next.md#embeddings)

</div>

<a id="term-enbpi"></a>

### EnbPI

<div dir="rtl">

روش conformal برای سری زمانی که خطاهای گذشته‌ی یک ensemble را برای ساختن بازه به‌کار می‌برد؛ در MAPIE هست.

مثال: برای هر روز، خطاهای ensemble روی روزهای قبل را جمع می‌کنیم و چندک‌هایشان را دور پیش‌بینی می‌گذاریم تا بازه‌ی 80٪ ساخته شود.

آموزش کامل: [MAPIE و EnbPI](05-forecasting.md#enbpi)

</div>

<a id="term-ensemble"></a>

### ensemble

<div dir="rtl">

ترکیب چند مدل (مثلاً میانگین جواب‌هایشان) برای رسیدن به جوابی پایدارتر از هر مدل تنها.

آموزش کامل: [MAPIE و EnbPI](05-forecasting.md#enbpi)

</div>

<a id="term-entity"></a>

### entity

<div dir="rtl">

هر چیزی که سطح «عادی» مخصوص خودش را دارد و برایش یک baseline جدا یا مشترک می‌سازیم: یک کاربر، یک دستگاه یا یک ایستگاه سنجش.

مثال: در داده‌ی آلودگی هوا هر ایستگاه یک entity است و baseline خودش را دارد.

آموزش کامل: [یک baseline برای هر entity](04-anomaly-detection.md#sec-7)

</div>

<a id="term-entity-resolution"></a>

### entity resolution

<div dir="rtl">

تشخیص اینکه چند رکورد یا نام مختلف به یک موجودیت واحد اشاره می‌کنند.

مثال: «ماست پگاه 500 گرمی» و «ماست پگاه ۵۰۰ گرم» یک کالا هستند.

آموزش کامل: [فصل 3: تطبیق فازی نام‌ها، entity resolution و خوشه‌بندی](03-fuzzy-matching.md#top)

</div>

<a id="term-error-analysis"></a>

### error analysis

<div dir="rtl">

نگاه کردن دستی به نمونه‌های اشتباه مدل برای فهمیدن الگوی خطا، پیش از اینکه سراغ مدل پیچیده‌تر برویم.

مثال: در چالش 5 دیدیم 22٪ شکایت‌های دارای «ولی» از دست می‌رود (در برابر 12.4٪ کل)؛ همین ما را به ایده‌ی یک ویژگی تازه برد.

آموزش کامل: [مفاهیم این فصل](project/05-errors-and-drift.md#concepts)

</div>

<a id="term-ets"></a>

### ETS

<div dir="rtl">

خانواده‌ی مدل‌های آماری با سه مؤلفه‌ی خطا (Error)، روند (Trend) و فصل (Seasonal) که به مقدارهای اخیر وزن بیشتری می‌دهند. Holt-Winters نمونه‌ی کلاسیک آن است.

مثال: پیش‌بینی PM2.5 فردا با میانگینی وزنی که به روزهای اخیر وزن بیشتری می‌دهد و اثر روند و فصل را هم می‌گیرد.

آموزش کامل: [ETS و Holt-Winters در یک پاراگراف](05-forecasting.md#ets)

</div>

<a id="term-exceed-rate"></a>

### exceed rate

<div dir="rtl">

درصد دفعاتی که مقدار واقعی از سقف پیشنهادی بالاتر رفته است.

مثال: اگر سقف پیشنهادی 100 باشد و در 200 هفته‌ی بعد 12 بار مصرف از 100 بالاتر رفته باشد، exceed rate برابر 6٪ است.

آموزش کامل: [چند مفهوم قبل از شروع](07-quantile-suggestions.md#quantile-concepts)

</div>

<a id="term-exchangeability"></a>

### exchangeability

<div dir="rtl">

فرضی که conformal به آن نیاز دارد: خطاهای گذشته و آینده از یک «قرعه‌کشی» مشابه می‌آیند. با تغییر سطح یا فصل می‌شکند.

مثال: اگر سطح PM2.5 بعد از یک تغییر دائمی دو برابر شود، خطاهای قبل از آن شبیه خطاهای بعد از آن نیستند و فرض نقض می‌شود.

آموزش کامل: [بازه‌ی پیش‌بینی و پوشش واقعی](05-forecasting.md#prediction-intervals)

</div>


<a id="letter-f"></a>

## F

<a id="term-f1"></a>

### F1

<div dir="rtl">

میانگین هماهنگ [precision](#term-precision) و [recall](#term-recall): میانگینی که به عدد کوچک‌تر نزدیک‌تر است، پس فقط وقتی بالاست که هر دو بالا باشند. [macro-F1](#term-macro-f1) میانگین F1 همه‌ی کلاس‌هاست، با وزن برابر.

مثال: اگر `precision = 0.9` و `recall = 0.1` باشد، میانگین ساده 0.5 می‌شود ولی F1 فقط 0.18 است.

آموزش کامل: [Precision، recall و F1](01-stats-ml-fundamentals.md#precision-recall)

</div>

<a id="term-false-alarm"></a>

### false alarm

<div dir="rtl">

هشدار اشتباه؛ همان false positive در دنیای هشدار و پایش: سیستم هشدار می‌دهد ولی اتفاق خاصی نیفتاده است.

مثال: روزی که 5 هشدار داده‌ایم و 3 تای آن‌ها بی‌دلیل بوده، 3 false alarm دارد.

آموزش کامل: [ماتریس درهم‌ریختگی (confusion matrix)](01-stats-ml-fundamentals.md#confusion-matrix)

</div>

<a id="term-false-positive"></a>

### false positive / false negative

<div dir="rtl">

false positive یعنی هشدار یا برچسب مثبتِ اشتباه؛ false negative یعنی موردی که باید گرفته می‌شد و نگرفتیم.

مثال: نظر «عالی بود» که منفی اعلام شود false positive است؛ شکایت «سرد رسید» که مثبت اعلام شود false negative.

آموزش کامل: [ماتریس درهم‌ریختگی (confusion matrix)](01-stats-ml-fundamentals.md#confusion-matrix)

</div>

<a id="term-feature"></a>

### feature

<div dir="rtl">

یک ویژگی عددی از ورودی که مدل با آن کار می‌کند؛ مثلاً تعداد کلمه‌های نظر یا حضور یک n-gram.

آموزش کامل: [واژگان ML: model، feature، label، parameter، hyperparameter](01-stats-ml-fundamentals.md#vocabulary)

</div>

<a id="term-fine-tuning"></a>

### fine-tuning

<div dir="rtl">

ادامه‌ی آموزش یک مدل بزرگ از قبل آموزش‌دیده روی داده‌ی کوچک خودمان.

مثال: مدل زبانی فارسیِ از قبل آموزش‌دیده را با چند هزار نظر برچسب‌دار خودمان چند دور دیگر آموزش می‌دهیم تا شکایت را بشناسد.

آموزش کامل: [ترنسفورمر کوچک و fine-tuning برای فارسی](11-what-next.md#transformers)

</div>

<a id="term-float32"></a>

### float32

<div dir="rtl">

عدد اعشاری 32 بیتی (4 بایت)؛ نصف حافظه‌ی float64 با دقت کمتر.

مثال: وزن‌های مدل کوچک معمولاً با float32 ذخیره می‌شوند.

آموزش کامل: [baseline و دو دام: تکراری‌ها و class imbalance](02-text-classification.md#imbalance-dedupe) (آخرین نکته: اندازه‌ی مدل)

</div>

<a id="term-fold"></a>

### fold

<div dir="rtl">

هر یک از بخش‌هایی که cross-validation داده را به آن‌ها تقسیم می‌کند. در هر دور، یک fold کنار گذاشته می‌شود تا مدل را بیازماید و بقیه برای آموزش‌اند.

مثال: در 5-fold cross-validation هر fold حدود 20٪ داده است.

آموزش کامل: [Cross-validation](01-stats-ml-fundamentals.md#cross-validation)

</div>

<a id="term-forecast-gate"></a>

### forecast gate

<div dir="rtl">

قاعده‌ای که پیش‌بینی را فقط وقتی نشان می‌دهد که در backtest اخیر از baseline بهتر بوده است.

مثال: اگر در backtest اخیر خطای مدل 8 و خطای baseline «مثل هفته‌ی پیش» 6 باشد، پیش‌بینی مدل نمایش داده نمی‌شود.

آموزش کامل: [forecast gate: فقط وقتی نشان بده که می‌ارزد](05-forecasting.md#forecast-gate)

</div>

<a id="term-frozen-benchmark"></a>

### frozen benchmark

<div dir="rtl">

مجموعه‌ی آزمون ثابتی که هرگز برای آموزش یا تنظیم به‌کار نمی‌رود و همه‌ی نسخه‌های مدل با آن مقایسه می‌شوند.

مثال: 2000 نظر سال 2024 که هیچ‌وقت وارد آموزش نمی‌شوند؛ مدل 1.0 و مدل 1.1 هر دو روی همین‌ها سنجیده می‌شوند.

آموزش کامل: [benchmark منجمد (frozen)](09-model-lifecycle.md#frozen-benchmark)

</div>

<a id="term-fuzzy-matching"></a>

### fuzzy matching

<div dir="rtl">

مقایسه‌ی رشته‌ها با شباهت، نه برابری دقیق، تا «شرکت نفت ایران» و «نفت ایران» یکی دیده شوند.

مثال: «ماست پگاه» و «ماست پگاه کم‌چرب» نمره‌ی شباهت بالایی می‌گیرند، هرچند با `==` برابر نیستند.

آموزش کامل: [فصل 3: تطبیق فازی نام‌ها، entity resolution و خوشه‌بندی](03-fuzzy-matching.md#top)

</div>


<a id="letter-g"></a>

## G

<a id="term-golden-samples"></a>

### golden samples

<div dir="rtl">

چند ورودی ثابت با خروجی‌ای که از پایتون گرفته‌ایم؛ پیاده‌سازی TypeScript باید دقیقاً همان خروجی را بدهد.

مثال: برای متن «غذا سرد بود» پایتون احتمال p را حساب کرده است؛ تست TypeScript بررسی می‌کند همین عدد (با اختلاف کمتر از 1e-9) بیاید.

آموزش کامل: [فرستادن مدل به یک سرویس TypeScript](09-model-lifecycle.md#ts-serving)

</div>

<a id="term-gpu"></a>

### GPU

<div dir="rtl">

پردازنده‌ی گرافیکی؛ سخت‌افزاری برای محاسبه‌ی موازی که مدل‌های بزرگ برای آموزش و اجرا به آن نیاز دارند. مدل‌های سبک این دوره به آن نیاز ندارند.

مثال: آموزش مدل این دوره روی CPU لپ‌تاپ چند ثانیه تا چند دقیقه طول می‌کشد.

آموزش کامل: [ذهنیت مدل سبک](00-setup.md#light-mindset)

</div>

<a id="term-gradient-boosting"></a>

### gradient boosting

<div dir="rtl">

مجموعه‌ای از [درخت‌های تصمیم](#term-decision-tree) که پشت‌سرهم اشتباه درخت‌های قبلی را اصلاح می‌کنند؛ معمولاً برای داده‌ی جدولی بسیار قوی است.

مثال: درخت اول قیمت را تقریب می‌زند، درخت دوم خطای آن را، درخت سوم خطای باقی‌مانده را و ...؛ مجموع درخت‌ها جواب است.

آموزش کامل: [آزمایش: مدل سبک در برابر دو مدل «سنگین‌تر»](11-what-next.md#light-vs-heavy)

</div>

<a id="term-gradient-descent"></a>

### gradient descent

<div dir="rtl">

روشی برای آموزش مدل که وزن‌ها را گام‌به‌گام و در جهتی که خطا کم‌تر می‌شود اصلاح می‌کند. در نسخه‌ی stochastic، هر گام فقط با یک تکه‌ی کوچک از داده برداشته می‌شود؛ برای داده‌ی بزرگ مناسب است.

مثال: اگر با بزرگ‌تر کردن یک وزن خطا کم می‌شود، آن وزن را کمی بزرگ‌تر می‌کنیم؛ این گام صدها بار تکرار می‌شود.

آموزش کامل: [مدل خطی و sigmoid](02-text-classification.md#linear-model)

</div>

<a id="term-ground-truth"></a>

### ground truth

<div dir="rtl">

جواب درستِ شناخته‌شده که ارزیابی با آن مقایسه می‌شود.

مثال: برای 300 جفت نام، کارشناس مشخص کرده کدام‌ها یک موجودیت‌اند؛ دقت روش با همین جواب‌ها سنجیده می‌شود.

آموزش کامل: [ساختن benchmark فارسی با truth دقیق](03-fuzzy-matching.md#er-benchmark)

</div>


<a id="term-groupby"></a>

### groupby

<div dir="rtl">

گروه‌بندی ردیف‌ها بر اساس مقدار یک ستون و خلاصه‌کردن هر گروه با یک عدد (مثل تعداد یا میانه).

مثال: میانه‌ی طول نظرها به‌تفکیک برچسب.

آموزش کامل: [DataFrame](00a-python-for-data.md#dataframe)

</div>

<a id="letter-h"></a>

## H

<a id="term-harmonics"></a>

### harmonics

<div dir="rtl">

چند موج sin و cos با دوره‌های ثابت که با جمع‌شدنشان شکل فصلی سالانه ساخته می‌شود.

مثال: `sin(2πt/365)` و `cos(2πt/365)` دو هارمونیک سالانه‌اند؛ ضریب‌هایشان شکل فصلی سال را می‌سازد.

آموزش کامل: [یک مدل سبک: ridge روی ویژگی‌های تقویمی و سطح اخیر](05-forecasting.md#ridge-light)

</div>

<a id="term-hash"></a>

### hash / hashing

<div dir="rtl">

تبدیل هر رشته به یک عدد ثابت با یک تابع. در hashing trick از آن برای تعیین اینکه هر n-gram به کدام ستون می‌رود استفاده می‌کنیم.

مثال: `sha256` متن «تست» همیشه همان رشته‌ی 64 نویسه‌ای (مبنای 16) است، و از آن رشته نمی‌شود مستقیم «تست» را بازسازی کرد.

آموزش کامل: [شهود: متن چطور عدد می‌شود؟](02-text-classification.md#text-to-numbers)

</div>

<a id="term-collision"></a>

### hash collision

<div dir="rtl">

وقتی دو n-gram مختلف با hash به یک ستون می‌افتند و وزن را به اشتراک می‌گذارند.

مثال: اگر ویژگی‌های `w:سرد` و `w:دیر` هر دو به ستون 1203 بیفتند، مدل یک وزن مشترک برایشان یاد می‌گیرد.

آموزش کامل: [شهود: متن چطور عدد می‌شود؟](02-text-classification.md#text-to-numbers)

</div>

<a id="term-hashing-trick"></a>

### hashing trick

<div dir="rtl">

به‌جای ساختن فهرست واژگان، هر n-gram را با hash به یکی از N ستون ثابت می‌فرستیم. حافظه ثابت است، ولی ممکن است دو n-gram در یک ستون بیفتند (collision).

مثال: شماره‌ی ستون n-gram «c:بد» برابر باقی‌مانده‌ی hash آن بر 262144 است، بدون هیچ فهرست واژگانی.

آموزش کامل: [شهود: متن چطور عدد می‌شود؟](02-text-classification.md#text-to-numbers)

</div>

<a id="term-hashingvectorizer"></a>

### HashingVectorizer

<div dir="rtl">

کلاس sklearn که متن را با hashing trick به بردار عددی ثابت‌اندازه تبدیل می‌کند، بدون اینکه vocabulary بسازد یا چیزی ذخیره کند.

مثال: `HashingVectorizer(n_features=2**18).transform(['عالی بود'])` یک ماتریس `1×262144` می‌دهد.

آموزش کامل: [شهود: متن چطور عدد می‌شود؟](02-text-classification.md#text-to-numbers)

</div>

<a id="term-held-out"></a>

### held-out

<div dir="rtl">

بخشی از داده که هنگام ساختن یا تنظیم روش کنار گذاشته شده و فقط برای سنجش نهایی دیده می‌شود (مثلاً دوره‌ی بعد از تاریخچه).

آموزش کامل: [چند مفهوم قبل از شروع](07-quantile-suggestions.md#quantile-concepts)

</div>

<a id="term-heuristic"></a>

### heuristic

<div dir="rtl">

قاعده‌ی سرانگشتی: فرمولی که معقول به نظر می‌رسد و جواب خوبی می‌دهد، ولی پشتوانه‌ی نظری یا احتمالی دقیق ندارد (مثلاً امتیاز اطمینانِ فصل 6 احتمال واقعی نیست).

آموزش کامل: [شهود: چرا نمی‌شود فقط گفت «هر 7 روز»؟](06-recurring-events.md#cadence-intuition)

</div>

<a id="term-histogram"></a>

### histogram

<div dir="rtl">

نمودار میله‌ای از تعداد مقدارها در هر بازه (bin).

مثال: طول نظرها در بازه‌های 0 تا 10، 10 تا 20 و ... شمرده می‌شوند؛ میله‌ی اول تعداد نظرهای کوتاه‌تر از 10 نویسه است.

آموزش کامل: [توزیع‌ها و histogram](01-stats-ml-fundamentals.md#distributions)

</div>

<a id="term-hit-rate"></a>

### hit rate

<div dir="rtl">

درصد پیش‌بینی‌هایی که در بازه‌ی قابل‌قبول (مثلاً ±7 روز) درست درآمده‌اند.

آموزش کامل: [سؤال و روش ارزیابی](06-recurring-events.md#eval-question)

</div>

<a id="term-horizon"></a>

### horizon

<div dir="rtl">

اینکه چند گام (مثلاً چند روز) جلوتر را پیش‌بینی می‌کنیم. هرچه افق دورتر باشد، خطا معمولاً بیشتر است.

مثال: پیش‌بینی 7 روز آینده، افقی برابر 7 روز دارد.

آموزش کامل: [پیش‌بینی یعنی چه، و چرا اول baseline؟](05-forecasting.md#forecast-baseline)

</div>

<a id="term-http"></a>

### HTTP

<div dir="rtl">

قرارداد گفت‌وگوی برنامه‌ها روی شبکه. کلاینت یک درخواست می‌فرستد که یک متد دارد (`GET` برای خواندن، `POST` برای فرستادن داده) و یک مسیر. سرور با یک **کد وضعیت** و یک بدنه جواب می‌دهد:

- 200 یعنی موفق.
- 4xx خطای ورودی کلاینت است: مثلاً 400 برای JSON خراب، 404 برای مسیر نبود، 413 برای بدنه‌ی بزرگ و 422 برای فیلد نامعتبر.
- 5xx خطای سرور است.

آموزش کامل: [قدم دوم: کد TypeScript](project/06-package-and-serve.md#sec-4)

</div>

<a id="term-hyperparameter"></a>

### hyperparameter

<div dir="rtl">

تنظیمی که ما قبل از آموزش انتخاب می‌کنیم (مثل `C`)، نه چیزی که مدل یاد می‌گیرد.

آموزش کامل: [واژگان ML: model، feature، label، parameter، hyperparameter](01-stats-ml-fundamentals.md#vocabulary)

</div>


<a id="letter-i"></a>

## I

<a id="term-idempotent"></a>

### idempotent

<div dir="rtl">

عملیاتی که چند بار اجرا شدنش همان نتیجه‌ی یک بار را می‌دهد. برای سرویس‌هایی مهم است که ممکن است یک درخواست را به‌خاطر retry شبکه دوبار دریافت کنند.

مثال: «امتیاز این متن را حساب کن» idempotent است؛ «یک واحد به شمارنده اضافه کن» نیست.

آموزش کامل: [مفاهیم این فصل](project/06-package-and-serve.md#sec-2)

</div>

<a id="term-inference"></a>

### inference

<div dir="rtl">

استفاده از مدل آموزش‌دیده برای پیش‌بینی روی داده‌ی تازه؛ مقابل training که در آن parameterها را از داده یاد می‌گیریم.

مثال: `model.predict_proba(X)` روی نظر تازه inference است؛ `model.fit(X, y)` training.

آموزش کامل: [واژگان ML: model، feature، label، parameter، hyperparameter](01-stats-ml-fundamentals.md#vocabulary)

</div>

<a id="term-iqr"></a>

### IQR

<div dir="rtl">

فاصله‌ی چارک سوم تا چارک اول (صدک 75 منهای صدک 25)؛ پهنای نیمه‌ی میانیِ داده که به مقدارهای پرت حساس نیست.

آموزش کامل: [Percentile و quantile](01-stats-ml-fundamentals.md#quantile)

</div>

<a id="term-isolation-forest"></a>

### IsolationForest

<div dir="rtl">

مدلی برای ناهنجاری که نقطه‌های عجیب را با تعداد برش‌های تصادفی کمتر جدا می‌کند.

مثال: نقطه‌ی PM2.5 برابر 400 در میان مقدارهای 30 تا 60 با دو سه برش تصادفی جدا می‌شود؛ نقطه‌ی عادی برش بیشتری لازم دارد.

آموزش کامل: [IsolationForest در چند جمله](04-anomaly-detection.md#isolation-forest)

</div>

<a id="term-isotonic"></a>

### isotonic regression

<div dir="rtl">

روش calibration که شکل از پیش‌تعیین‌شده‌ای ندارد و یک تابع صعودی پله‌ای از امتیاز به احتمال می‌سازد؛ به داده‌ی بیشتر نیاز دارد.

مثال: امتیازهای 0.2 و 0.4 و 0.6 ممکن است به احتمال‌های 0.1 و 0.1 و 0.5 نگاشت شوند: پله‌ای و هرگز نزولی.

آموزش کامل: [سه روش calibration](08-calibration.md#calibration-methods)

</div>


<a id="letter-j"></a>

## J

<a id="term-jaccard"></a>

### Jaccard

<div dir="rtl">

شباهت دو مجموعه: اندازه‌ی اشتراک تقسیم بر اندازه‌ی اجتماع.

مثال: `{a,b,c}` و `{b,c,d}`: اشتراک 2 عضو و اجتماع 4 عضو دارد، پس شباهت `2/4 = 0.5` است.

آموزش کامل: [شهود: چرا `==` کافی نیست](03-fuzzy-matching.md#er-intuition)

</div>

<a id="term-jaro"></a>

### Jaro / Jaro-Winkler

<div dir="rtl">

شباهت دو رشته بین 0 و 1 بر پایه‌ی حرف‌های مشترکِ نزدیک به هم و ترتیبشان. Jaro-Winkler اگر ابتدای دو رشته یکی باشد امتیاز را کمی بالاتر می‌برد؛ برای نام‌ها مناسب است.

مثال: «شرکت» و «شرکتی»: Jaro حدود 0.93 و Jaro-Winkler حدود 0.96.

آموزش کامل: [شهود: چرا `==` کافی نیست](03-fuzzy-matching.md#er-intuition)

</div>

<a id="term-joblib"></a>

### joblib

<div dir="rtl">

کتابخانه‌ای برای ذخیره‌ی اشیای پایتون مثل مدل scikit-learn روی دیسک: `joblib.dump(model, path)` می‌نویسد و `joblib.load(path)` برمی‌گرداند. فایل حاصل از نوع [pickle](#term-pickle) است، پس فقط فایل‌های خودت را با آن باز کن.

مثال: در پروژه‌ی واقعی `joblib.dump(model, 'model_sklearn.joblib')` مدل آموزش‌دیده را در فایلی حدود 2.1 مگابایتی ذخیره می‌کند.

آموزش کامل: [ذخیره‌ی مدل و فرستادن آن به سرویس](09-model-lifecycle.md#ts-serving)

</div>

<a id="term-join"></a>

### join

<div dir="rtl">

چسباندن دو جدول با یک ستون مشترک، مثل `JOIN` در SQL.

مثال: وصل‌کردن جدول نظرها به جدول رستوران‌ها با ستون شناسه.

آموزش کامل: [DataFrame](00a-python-for-data.md#dataframe)

</div>

<a id="term-json"></a>

### JSON

<div dir="rtl">

قالب متنی ساده برای داده؛ مدل خطی کوچک را می‌شود در یک فایل JSON ذخیره کرد.

مثال: `{"text": "عالی بود"}` یک شیء JSON است.

آموزش کامل: [فرستادن مدل به یک سرویس TypeScript](09-model-lifecycle.md#ts-serving)

</div>


<a id="letter-k"></a>

## K

<a id="term-k-anonymity"></a>

### k-anonymity

<div dir="rtl">

قاعده‌ای که فقط چیزی را منتشر می‌کند که دست‌کم از k کاربر مختلف دیده شده باشد.

مثال: اگر k برابر 5 باشد، عبارتی که فقط 2 کاربر نوشته‌اند منتشر نمی‌شود.

آموزش کامل: [حریم خصوصی: masking و k-anonymity](09-model-lifecycle.md#privacy)

</div>

<a id="term-ks-test"></a>

### KS test

<div dir="rtl">

آزمونی که می‌پرسد دو نمونه از یک توزیع آمده‌اند یا نه.

مثال: توزیع طول نظرهای ماه قبل و این ماه را مقایسه می‌کنیم؛ p-value کوچک یعنی احتمالاً از یک توزیع نیامده‌اند.

آموزش کامل: [مانیتورینگ drift](09-model-lifecycle.md#drift)

</div>


<a id="letter-l"></a>

## L

<a id="term-label"></a>

### label

<div dir="rtl">

جواب درستی که برای یک نمونه‌ی آموزشی داریم (مثلاً spam یا ham).

آموزش کامل: [واژگان ML: model، feature، label، parameter، hyperparameter](01-stats-ml-fundamentals.md#vocabulary)

</div>

<a id="term-label-delay"></a>

### label delay

<div dir="rtl">

تأخیر رسیدن جواب درست؛ مثلاً امتیاز مشتری چند روز بعد می‌رسد و تا آن موقع نمی‌شود دقت مدل را سنجید.

آموزش کامل: [مفاهیم این فصل](project/07-promotion-and-monitoring.md#concepts)

</div>

<a id="term-label-noise"></a>

### label noise

<div dir="rtl">

برچسب‌هایی که خودشان غلط یا مبهم‌اند؛ سقف کیفیت مدل را پایین می‌آورند.

مثال: نظر «کیک سفت و مونده بود» با امتیاز 6 برچسب «راضی» می‌گیرد، با اینکه شکایت است (چالش 2 پروژه).

آموزش کامل: [E — برچسب‌های مبهم](project/02-labels-and-leakage.md#ambiguous-labels)

</div>

<a id="term-lag"></a>

### lag (lag feature)

<div dir="rtl">

مقدار همان سری در گذشته‌ی نزدیک، که به‌عنوان ویژگی به مدل پیش‌بینی داده می‌شود. lag k یعنی مقدار k گام قبل.

مثال: برای پیش‌بینی فردا، `lag1` مقدار دیروز و `lag7` مقدار یک هفته‌ی پیش است.

آموزش کامل: [MAPIE و EnbPI](05-forecasting.md#enbpi)

</div>

<a id="term-latency"></a>

### latency

<div dir="rtl">

زمانی که یک درخواست تا جواب طول می‌کشد.

مثال: امتیازدهی یک نظر در سرویس TypeScript پروژه حدود 0.1 میلی‌ثانیه طول می‌کشد (در اجرای ما 0.111).

آموزش کامل: [فرستادن مدل به یک سرویس TypeScript](09-model-lifecycle.md#ts-serving)؛ اندازه‌گیری پروژه‌ی واقعی: [اجرای سرویس](project/06-package-and-serve.md#run-service)

</div>

<a id="term-lazy"></a>

### lazy

<div dir="rtl">

اجرای تنبل: ابزار اول فقط «برنامه‌ی کار» را می‌سازد و وقتی نتیجه را بخواهی، یک‌جا و بهینه اجرا می‌کند (در polars).

مثال: `scan_parquet` فایل را نمی‌خواند؛ `.collect()` می‌خواند.

آموزش کامل: [DataFrame](00a-python-for-data.md#dataframe)

</div>

<a id="term-leakage"></a>

### leakage

<div dir="rtl">

وقتی اطلاعاتی که در زمان واقعی در دسترس نیست به آموزش یا ارزیابی راه پیدا می‌کند و نمره را بیش از حد خوب نشان می‌دهد.

مثال: در چالش 2 ستون `rating` تقریباً همان برچسب بود؛ با آن F1 برابر 0.991 شد و فقط با متن 0.717.

آموزش کامل: [Data leakage](01-stats-ml-fundamentals.md#leakage)

</div>

<a id="term-lexicon"></a>

### lexicon

<div dir="rtl">

فهرست کلمه‌ها همراه با یک امتیاز؛ مثلاً هر کلمه چقدر نشانه‌ی نظر منفی است.

آموزش کامل: [آزمایش: rule، آمار و مدل کوچک روی نظرهای فارسی](00-setup.md#experiment)

</div>

<a id="term-linear-model"></a>

### linear model

<div dir="rtl">

مدلی که امتیاز را به‌صورت مجموع وزن‌دار ویژگی‌ها حساب می‌کند:

<div dir="ltr">

```text
score = w1 * x1 + w2 * x2 + ... + b
```

</div>

اینجا `x` ها ویژگی‌ها، `w` ها وزن‌ها و `b` عدد ثابت است.

مثال با عددهای فرضی: اگر «سرد» وزن 2 و «دیر» وزن 1.5 داشته باشد و عدد ثابت `-1` باشد، نظری که هر دو کلمه را دارد امتیاز `2 + 1.5 - 1 = 2.5` می‌گیرد.

آموزش کامل: [مدل خطی و sigmoid](02-text-classification.md#linear-model)

</div>

<a id="term-linkage"></a>

### linkage / average linkage

<div dir="rtl">

«linkage» در تطبیق نام‌ها دو معنا دارد:

- record linkage نام دیگر [entity resolution](#term-entity-resolution) است: وصل‌کردن رکوردهایی که به یک موجودیت اشاره می‌کنند.
- average linkage قاعده‌ی خوشه‌بندی سلسله‌مراتبی است: فاصله‌ی دو خوشه برابر میانگین فاصله‌ی همه‌ی جفت‌های بین آن‌هاست.

مثال: خوشه‌ی A دو عضو و خوشه‌ی B یک عضو دارد؛ اگر فاصله‌ی عضوهای A تا عضو B برابر 0.2 و 0.4 باشد، فاصله‌ی دو خوشه 0.3 است.

آموزش کامل: [گام سوم: dedupe یک ستون کثیف (خوشه‌بندی)](03-fuzzy-matching.md#dedupe-clustering)

</div>

<a id="term-log-loss"></a>

### log loss

<div dir="rtl">

معیاری که پیش‌بینی‌های مطمئنِ غلط را به‌شدت جریمه می‌کند. هرچه کمتر، بهتر.

مثال: برای نظری که واقعاً منفی است، احتمال 0.4 جریمه‌ی حدود 0.92 و احتمال 0.01 جریمه‌ی حدود 4.6 می‌گیرد.

آموزش کامل: [امتیازهای calibration](08-calibration.md#calibration-scores)

</div>

<a id="term-log-odds"></a>

### log-odds

<div dir="rtl">

odds نسبت احتمال رخ‌دادن به احتمال رخ‌ندادن است. log-odds لگاریتم odds است و همان چیزی است که مدل خطی می‌سازد.

مثال: احتمال 0.75 یعنی odds برابر 3 به 1، چون `0.75 / 0.25 = 3`.

آموزش کامل: [تابع sigmoid و log-odds](01-stats-ml-fundamentals.md#sigmoid)

</div>

<a id="term-logistic-regression"></a>

### logistic regression

<div dir="rtl">

مدل خطی که امتیاز را با sigmoid به احتمال بین 0 و 1 تبدیل می‌کند.

آموزش کامل: [تابع sigmoid و log-odds](01-stats-ml-fundamentals.md#sigmoid)

</div>


<a id="letter-m"></a>

## M

<a id="term-macro-f1"></a>

### macro-F1

<div dir="rtl">

میانگین ساده‌ی F1 همه‌ی کلاس‌ها بدون توجه به اندازه‌ی کلاس؛ پس کلاس کوچک هم به‌اندازه‌ی کلاس بزرگ در نمره اثر دارد.

آموزش کامل: [داده‌ی اصلی: عنوان خبرهای فارسی (PnSummary)](02-text-classification.md#pnsummary) (معیار مقایسه‌ی فصل 2؛ F1 را در [Precision، recall و F1](01-stats-ml-fundamentals.md#precision-recall) ببین)

</div>

<a id="term-mad"></a>

### MAD

<div dir="rtl">

median absolute deviation: میانه‌ی فاصله‌ی داده‌ها از median. معیار پراکندگی مقاوم در برابر داده‌ی پرت.

مثال: برای `[10, 12, 11, 13, 500]` مقدار median برابر 12 است، فاصله‌ها `2, 0, 1, 1, 488` می‌شوند و MAD برابر 1 است.

آموزش کامل: [آمار robust: MAD، IQR، trimmed mean و breakdown point](01-stats-ml-fundamentals.md#robust-statistics)

</div>

<a id="term-mae"></a>

### MAE / RMSE / MAPE

<div dir="rtl">

معیارهای خطای عددی: میانگین خطای مطلق، ریشه‌ی میانگین مربع خطا و درصد خطا.

مثال: پیش‌بینی‌های 10 و 20 در برابر مقدارهای واقعی 12 و 17: خطاهای مطلق 2 و 3 است، پس MAE برابر 2.5؛ RMSE برابر `√((4+9)/2) ≈ 2.55`؛ MAPE برابر `(2/12 + 3/17)/2 ≈ 17٪`.

آموزش کامل: [خطای پیش‌بینی عددی: MAE، RMSE، MAPE، WAPE، MASE](01-stats-ml-fundamentals.md#regression-metrics)

</div>

<a id="term-manifest"></a>

### manifest

<div dir="rtl">

فهرستی که اسم، اندازه و hash هر فایل یا تکه‌ی داده را ثبت می‌کند تا بشود فهمید چیزی گم یا عوض شده است.

مثال: یک سطر manifest: `shard-0001.parquet | 50000 ردیف | sha256=...`.

آموزش کامل: [نسخه‌بندی داده: shard‌های immutable، manifest و checksum](09-model-lifecycle.md#versioning)

</div>

<a id="term-mapie"></a>

### MAPIE

<div dir="rtl">

کتابخانه‌ی پایتون برای بازه‌ی پیش‌بینی و conformal prediction.

مثال: با MAPIE می‌شود برای پیش‌بینی PM2.5 بازه‌ی 80٪ ساخت و پوشش واقعی آن را سنجید.

آموزش کامل: [MAPIE و EnbPI](05-forecasting.md#enbpi)

</div>

<a id="term-mase"></a>

### MASE / WAPE

<div dir="rtl">

خطا نسبت به baseline (MASE) یا نسبت به مجموع مقدارهای واقعی (WAPE)؛ برای مقایسه‌ی سری‌های هم‌مقیاس‌نشده مفیدند.

مثال: اگر خطای مدل 6 و خطای روش naive «مثل هفته‌ی پیش» 8 باشد، نسبت خطا 0.75 است؛ زیر 1 یعنی از baseline بهتر.

آموزش کامل: [خطای پیش‌بینی عددی: MAE، RMSE، MAPE، WAPE، MASE](01-stats-ml-fundamentals.md#regression-metrics)

</div>

<a id="term-masking"></a>

### masking

<div dir="rtl">

پوشاندن اطلاعات شخصی (شماره، ایمیل، لینک) قبل از ذخیره یا آموزش.

مثال: «به 09121234567 زنگ بزنید» تبدیل می‌شود به «به `<PHONE>` زنگ بزنید».

آموزش کامل: [حریم خصوصی: masking و k-anonymity](09-model-lifecycle.md#privacy)

</div>

<a id="term-mean"></a>

### mean

<div dir="rtl">

جمع مقدارها تقسیم بر تعدادشان؛ به داده‌ی پرت حساس است.

مثال: میانگین 10 و 12 و 11 و 13 و 500 برابر 109.2 است، با اینکه چهار عدد دیگر نزدیک 12‌اند.

آموزش کامل: [میانگین در برابر median](01-stats-ml-fundamentals.md#mean-vs-median)

</div>

<a id="term-median"></a>

### median

<div dir="rtl">

مقدار وسطِ داده‌ی مرتب‌شده. با داده‌ی پرت تغییر نمی‌کند، برخلاف میانگین.

مثال: median همان پنج عدد (10، 12، 11، 13، 500) برابر 12 است.

آموزش کامل: [میانگین در برابر median](01-stats-ml-fundamentals.md#mean-vs-median)

</div>

<a id="term-medoid"></a>

### medoid

<div dir="rtl">

عضوی از خوشه که مجموع فاصله‌اش تا بقیه‌ی اعضا کمترین است؛ نماینده‌ی طبیعی خوشه برای نام canonical.

مثال: در خوشه‌ی {الف، ب، ج}، اگر مجموع فاصله‌ی «ب» تا بقیه از همه کمتر باشد، «ب» medoid است.

آموزش کامل: [گام سوم: dedupe یک ستون کثیف (خوشه‌بندی)](03-fuzzy-matching.md#dedupe-clustering)

</div>

<a id="term-mlops"></a>

### MLOps

<div dir="rtl">

مجموعه‌ی روش‌ها برای آموزش، انتشار و پایش مدل در تولید.

مثال: نسخه‌بندی داده، قاعده‌ی promotion، rollback و مانیتورینگ PSI که در فصل 9 و چالش 7 پروژه ساختیم.

آموزش کامل: [MLOps و feature store](11-what-next.md#mlops)

</div>

<a id="term-mstl"></a>

### MSTL

<div dir="rtl">

تجزیه‌ی سری زمانی به روند، چند فصل (مثلاً هفتگی و سالانه) و باقی‌مانده.

آموزش کامل: [MSTL: بیش از یک فصل](05-forecasting.md#mstl)

</div>

<a id="term-murmurhash"></a>

### MurmurHash3

<div dir="rtl">

یک تابع hash سریع که sklearn در HashingVectorizer به‌کار می‌برد؛ برای اجرای همان مدل در TypeScript باید همان را پیاده کرد.

آموزش کامل: [همتای TypeScript](10-capstone.md#ts-twin)

</div>


<a id="letter-n"></a>

## N

<a id="term-ngram"></a>

### n-gram

<div dir="rtl">

تکه‌ی n‌تایی پشت‌سرهم از حرف‌ها یا کلمه‌ها.

مثال: «کتاب» دو `3-gram` نویسه‌ای دارد: «کتا» و «تاب».

آموزش کامل: [n-gram](01-stats-ml-fundamentals.md#ngram)

</div>

<a id="term-nab"></a>

### NAB

<div dir="rtl">

Numenta Anomaly Benchmark؛ مجموعه‌ی سری‌های زمانی با پنجره‌های ناهنجاری برچسب‌خورده.

مثال: یک سری زمانی سنسور سرور با چند پنجره‌ی ناهنجاری که کارشناس علامت زده؛ detector را با همین پنجره‌ها می‌سنجیم.

آموزش کامل: [مثال دوم: NAB، با برچسب واقعی](04-anomaly-detection.md#nab)

</div>

<a id="term-naive"></a>

### naive / seasonal naive

<div dir="rtl">

naive یعنی «فردا مثل امروز»؛ seasonal naive یعنی «فردا مثل همین روز هفته‌ی پیش». (در «Naive Bayes» کلمه‌ی naive معنای دیگری دارد: مدل فرض می‌کند ویژگی‌ها از هم مستقل‌اند.)

آموزش کامل: [Baseline: هر پروژه از اینجا شروع می‌شود](01-stats-ml-fundamentals.md#baseline)

</div>

<a id="term-nan"></a>

### NaN

<div dir="rtl">

مقدار «عدد نیست»؛ نشانه‌ی داده‌ی گمشده یا محاسبه‌ی نامعتبر. با هیچ مقداری برابر نیست، حتی با خودش.

مثال: میانگین ستونی که یک NaN دارد خودش NaN می‌شود.

آموزش کامل: [DataFrame](00a-python-for-data.md#dataframe)

</div>

<a id="term-negation"></a>

### negation

<div dir="rtl">

نفی در جمله («بد نبود») که معنا را برعکس می‌کند و مدل‌های شمارش‌محور به‌سختی می‌گیرند.

مثال: «سرد نبود» مثبت است، ولی مدلی که فقط کلمه‌ها را می‌شمارد «سرد» را می‌بیند.

آموزش کامل: [ذهنیت «مدل سبک»](00-setup.md#light-mindset)

</div>

<a id="term-normalization"></a>

### normalization

<div dir="rtl">

یک‌دست کردن متن قبل از مدل: تبدیل «ي» و «ك» عربی به «ی» و «ک» فارسی، تبدیل رقم‌های عربی و فارسی به یک شکل و حذف فاصله‌ی اضافه.

مثال: «كيفيت ۱۲۳» تبدیل می‌شود به «کیفیت 123».

آموزش کامل: [نرمال‌سازی متن فارسی](02-text-classification.md#normalize-fa)

</div>

<a id="term-notebook"></a>

### notebook

<div dir="rtl">

محیطی که کد و خروجی را در سلول‌های پشت‌سرهم نشان می‌دهد؛ برای کاوش خوب است، برای تکرارپذیری اسکریپت بهتر است.

مثال: Jupyter Notebook: سلول 1 داده را می‌خواند، سلول 2 نمودار می‌کشد و خروجی زیر هر سلول می‌ماند.

آموزش کامل: [اسکریپت یا notebook؟](00a-python-for-data.md#script-vs-notebook)

</div>

<a id="term-numpy"></a>

### numpy

<div dir="rtl">

کتابخانه‌ی آرایه‌های عددی پایتون.

مثال: `import numpy as np` و `np.mean([1, 2, 3])` که 2.0 می‌دهد.

آموزش کامل: [numpy: آرایه‌ها و محاسبه‌ی برداری](00a-python-for-data.md#numpy)

</div>


<a id="letter-o"></a>

## O

<a id="term-one-hot"></a>

### one-hot encoding

<div dir="rtl">

نمایش یک مقدار دسته‌ای با چند ستون صفر و یک که در هر ردیف فقط یکی‌شان 1 است؛ مدل می‌تواند برای هر دسته یک وزن جدا یاد بگیرد.

مثال: ستاره‌ی 4، با شش ستون برای مقدارهای 0، 2، 4، 6، 8، 10، می‌شود `[0, 0, 1, 0, 0, 0]`.

آموزش کامل: [کد](project/02-labels-and-leakage.md#sec-3)

</div>

<a id="term-one-vs-rest"></a>

### one-vs-rest

<div dir="rtl">

روش ساختن طبقه‌بند چندکلاسه از چند طبقه‌بند دودویی: برای هر کلاس یک مدل «این کلاس یا بقیه».

مثال: برای 10 دسته‌ی خبری، 10 مدل دودویی.

آموزش کامل: [مدل خطی](02-text-classification.md#linear-model)

</div>

<a id="term-online-learning"></a>

### online learning

<div dir="rtl">

به‌روز کردن مدل با هر نمونه یا دسته‌ی تازه، بدون آموزش دوباره از اول.

مثال: با `partial_fit` هر روز مدل را فقط با نظرهای همان روز به‌روز می‌کنیم.

آموزش کامل: [مانیتورینگ drift](09-model-lifecycle.md#drift)

</div>

<a id="term-onnx"></a>

### ONNX

<div dir="rtl">

قالب استاندارد برای ذخیره‌ی مدل که در زبان‌های دیگر (مثلاً Node) هم اجرا می‌شود.

آموزش کامل: [ONNX در Node](09-model-lifecycle.md#onnx)

</div>

<a id="term-oov"></a>

### OOV

<div dir="rtl">

کلمه‌ای که در واژگان مدل نیست و برای آن وزنی نداریم.

مثال: اگر مدل «aali» را هرگز در آموزش ندیده باشد، آن کلمه OOV است؛ در چالش 7 سهم OOV از 0.010 به 0.021 رسید.

آموزش کامل: [مفاهیم این فصل](project/05-errors-and-drift.md#concepts)

</div>

<a id="term-out-of-fold"></a>

### out-of-fold

<div dir="rtl">

پیش‌بینی‌ای که مدلی داده که آن نمونه را هنگام آموزش ندیده است (در cross-validation هر نمونه فقط یک بار در fold کنار گذاشته‌شده است).

مثال: برای ساختن calibrator بدون نشت داده استفاده می‌شود.

آموزش کامل: [Cross-validation](01-stats-ml-fundamentals.md#cross-validation) (مفهوم fold)؛ کاربردش در calibration در پاسخ تمرین‌های [فصل 8](08-calibration.md#sec-9) آمده است

</div>

<a id="term-outlier"></a>

### outlier

<div dir="rtl">

مقداری که خیلی دور از بقیه است.

مثال: در `[10, 12, 11, 13, 500]` عدد 500 outlier است.

آموزش کامل: [آمار robust: MAD، IQR، trimmed mean و breakdown point](01-stats-ml-fundamentals.md#robust-statistics)

</div>

<a id="term-overdispersion"></a>

### overdispersion

<div dir="rtl">

وضعیتی که واریانس شمارش‌ها از میانگینشان بزرگ‌تر است؛ در مدل Poisson این دو برابرند.

مثال: تعداد علامت تعجب در هر نظر: میانگین 0.148 ولی واریانس 0.623.

آموزش کامل: [توزیع‌ها](01-stats-ml-fundamentals.md#distributions)

</div>

<a id="term-overfitting"></a>

### overfitting / underfitting

<div dir="rtl">

overfitting یعنی مدل نمونه‌های آموزشی را «حفظ» کرده و روی داده‌ی تازه بد است؛ underfitting یعنی مدل آنقدر ساده است که الگو را نمی‌گیرد.

مثال: مدلی که روی train دقت 100٪ و روی validation دقت 70٪ دارد overfit شده؛ مدلی که روی هر دو حدود 60٪ دارد underfit است.

آموزش کامل: [Overfitting و underfitting](01-stats-ml-fundamentals.md#overfitting)

</div>


<a id="letter-p"></a>

## P

<a id="term-p-value"></a>

### p-value

<div dir="rtl">

احتمال دیدن اختلافی دست‌کم به این بزرگی اگر در واقع هیچ اختلافی نبود؛ هرچه کوچک‌تر، شواهد قوی‌تر.

مثال: p-value برابر 0.03 یعنی اگر هیچ تغییری وجود نداشت، فقط در 3٪ موارد اختلافی به این بزرگی می‌دیدیم.

آموزش کامل: [مانیتورینگ drift](09-model-lifecycle.md#drift)

</div>

<a id="term-pair-completeness"></a>

### pair completeness / reduction ratio

<div dir="rtl">

دو معیار blocking: چند درصد از جفت‌های واقعاً یکسان در بلوک‌ها نگه داشته شدند (pair completeness) و چند درصد از مقایسه‌ها حذف شد (reduction ratio).

مثال: از 100 جفت واقعاً یکسان، 97 جفت در یک بلوک مانده‌اند: pair completeness برابر 0.97.

آموزش کامل: [blocking و کد مدل](03-fuzzy-matching.md#blocking)

</div>

<a id="term-pandas"></a>

### pandas

<div dir="rtl">

کتابخانه‌ی رایج جدول داده در پایتون.

مثال: `pd.read_parquet('clean.parquet')` یک DataFrame برمی‌گرداند.

آموزش کامل: [DataFrame: pandas و polars کنار هم](00a-python-for-data.md#dataframe)

</div>

<a id="term-parameter"></a>

### parameter

<div dir="rtl">

عددهایی که مدل در آموزش از داده یاد می‌گیرد (مثل وزن‌ها). با hyperparameter فرق دارد که پیش از آموزش خودمان انتخاب می‌کنیم.

آموزش کامل: [واژگان ML: model، feature، label، parameter، hyperparameter](01-stats-ml-fundamentals.md#vocabulary)

</div>

<a id="term-parity-test"></a>

### parity test

<div dir="rtl">

تستی که ثابت می‌کند دو پیاده‌سازی از یک کار (مثلاً Python و TypeScript) روی ورودی‌های یکسان خروجی یکسان می‌دهند؛ معمولاً با فایل [golden samples](#term-golden-samples).

مثال: 315 نمونه‌ی golden و 9 بردار hash؛ تست فقط وقتی پاس می‌شود که اختلاف احتمال‌ها کمتر از 1e-9 باشد.

آموزش کامل: [مفاهیم این فصل](project/06-package-and-serve.md#sec-2)

</div>

<a id="term-parquet"></a>

### parquet

<div dir="rtl">

قالب فشرده‌ی ستونی برای جدول‌های بزرگ؛ از CSV سریع‌تر خوانده می‌شود.

مثال: فایل CSV نظرهای پروژه 476 مگابایت است؛ ستون‌های لازم آن در یک فایل parquet حدود 94 مگابایتی ذخیره می‌شود.

آموزش کامل: [DataFrame: pandas و polars کنار هم](00a-python-for-data.md#dataframe)

</div>

<a id="term-spearman"></a>

### Pearson / Spearman

<div dir="rtl">

Pearson رابطه‌ی خطی را می‌سنجد؛ Spearman فقط ترتیب را و به داده‌ی پرت مقاوم‌تر است.

مثال: برای `y = x²` و x از 1 تا 10، Spearman برابر 1 است (ترتیب یکسان) ولی Pearson حدود 0.97.

آموزش کامل: [همبستگی (correlation)](01-stats-ml-fundamentals.md#correlation)

</div>

<a id="term-percentile"></a>

### percentile / quantile

<div dir="rtl">

صدک 90 مقداری است که 90 درصد داده کمتر یا مساوی آن است. quantile همان مفهوم است با مقیاس 0 تا 1.

آموزش کامل: [Percentile و quantile](01-stats-ml-fundamentals.md#quantile)

</div>

<a id="term-pickle"></a>

### pickle

<div dir="rtl">

قالب پایتون برای ذخیره‌ی هر شیء؛ فقط از منبع مورد اعتماد باز کن، چون بارگذاری آن می‌تواند کد اجرا کند.

مثال: برای انتقال امن مدل به سرویس Node از JSON استفاده می‌کنیم.

آموزش کامل: [export به JSON و TypeScript](09-model-lifecycle.md#ts-serving)

</div>

<a id="term-pii"></a>

### PII

<div dir="rtl">

اطلاعات شناسایی‌پذیر شخصی مثل شماره‌ی تلفن، ایمیل و نام.

آموزش کامل: [حریم خصوصی: masking و k-anonymity](09-model-lifecycle.md#privacy)

</div>

<a id="term-pinball-loss"></a>

### pinball loss

<div dir="rtl">

معیار خطای مدل‌های quantile. اگر مقدار واقعی بالاتر از پیش‌بینی باشد، خطا را در `q` ضرب می‌کند. اگر پایین‌تر باشد، در `1-q` ضرب می‌کند. پس برای `q` بالا، کم‌پیش‌بینی‌کردن گران‌تر است.

مثال: برای `q = 0.9` و پیش‌بینی 10: اگر مقدار واقعی 12 باشد (کم‌پیش‌بینی کرده‌ایم)، جریمه `0.9 × 2 = 1.8` است. اگر 8 باشد (زیادپیش‌بینی)، جریمه `0.1 × 2 = 0.2` است.

آموزش کامل: [چطور درست ارزیابی کنیم](07-quantile-suggestions.md#sec-6) (فقط نامش آمده؛ توضیح اینجاست)

</div>

<a id="term-pipeline"></a>

### pipeline

<div dir="rtl">

زنجیره‌ی مراحل پردازش و مدل که با هم آموزش می‌بینند (در sklearn آموزش‌دادن را fit می‌گویند). چون هر مرحله فقط روی داده‌ی آموزشی یاد می‌گیرد، از [leakage](#term-leakage) در پیش‌پردازش جلوگیری می‌کند.

مثال: `Pipeline([('vec', HashingVectorizer()), ('clf', LogisticRegression())])`؛ `fit` هر دو مرحله را فقط روی train اجرا می‌کند.

آموزش کامل: [Data leakage](01-stats-ml-fundamentals.md#leakage)

</div>

<a id="term-platt"></a>

### Platt scaling (sigmoid)

<div dir="rtl">

calibration با برازش یک sigmoid روی امتیاز مدل؛ ساده و برای داده‌ی کم مناسب.

مثال: امتیاز خام 2.0 را با `sigmoid(a × 2.0 + b)` به احتمال تبدیل می‌کنیم، که a و b از داده یاد گرفته شده‌اند.

آموزش کامل: [سه روش calibration](08-calibration.md#calibration-methods)

</div>

<a id="term-polars"></a>

### polars

<div dir="rtl">

کتابخانه‌ی جدول داده با زبان بیان متفاوت و سرعت بالا.

مثال: `pl.scan_parquet('clean.parquet').filter(pl.col('y') == 1).collect()`.

آموزش کامل: [DataFrame: pandas و polars کنار هم](00a-python-for-data.md#dataframe)

</div>

<a id="term-precision"></a>

### precision

<div dir="rtl">

از چیزهایی که مثبت گفتیم چند درصد واقعاً مثبت بودند. precision بالا یعنی هشدارهای کاذب کم است. نقطه‌ی مقابلش [recall](#term-recall) است.

مثال: 10 هشدار دادیم و 8 تای آن‌ها درست بود: `precision = 8/10 = 0.8`.

آموزش کامل: [Precision، recall و F1](01-stats-ml-fundamentals.md#precision-recall)

</div>

<a id="term-prediction-interval"></a>

### prediction interval

<div dir="rtl">

بازه‌ای که انتظار داریم مقدار آینده با احتمال مشخص (مثلاً 80 درصد) داخلش بیفتد.

آموزش کامل: [بازه‌ی پیش‌بینی و پوشش واقعی](05-forecasting.md#prediction-intervals)

</div>

<a id="term-prequential"></a>

### prequential evaluation

<div dir="rtl">

ارزیابی در یادگیری آنلاین: هر نمونه اول پیش‌بینی می‌شود و بعد از دیدن جوابش به مدل آموزش داده می‌شود.

مثال: نظر شماره‌ی 1001 اول پیش‌بینی می‌شود؛ بعد برچسبش می‌رسد و مدل با آن به‌روز می‌شود.

آموزش کامل: [مانیتورینگ drift](09-model-lifecycle.md#drift)

</div>

<a id="term-prior"></a>

### prior

<div dir="rtl">

احتمالی که قبل از دیدن شواهد به یک پیشامد می‌دهیم؛ مثلاً سهم کلی spam در همه‌ی پیام‌ها.

آموزش کامل: [قضیه‌ی Bayes](01-stats-ml-fundamentals.md#bayes)

</div>

<a id="term-probability"></a>

### probability

<div dir="rtl">

عددی بین 0 و 1 برای شانس رخ‌دادن یک پیشامد.

آموزش کامل: [احتمال، احتمال شرطی و independence](01-stats-ml-fundamentals.md#probability)

</div>

<a id="term-production"></a>

### production

<div dir="rtl">

محیطی که سرویس واقعی برای کاربران واقعی اجرا می‌شود؛ مقابل لپ‌تاپ و آزمایش‌های خودت.

مثال: «مدل در production» یعنی همان فایلی که سرویس Node بارگذاری می‌کند.

آموزش کامل: [فصل 9: چرخه‌ی عمر مدل در production](09-model-lifecycle.md)

</div>

<a id="term-promotion"></a>

### promotion / rollback

<div dir="rtl">

promotion یعنی جایگزین کردن champion با challenger؛ rollback یعنی برگرداندن نسخه‌ی قبلی وقتی مشکلی پیدا شد.

مثال: `promote('1.1.0', expected_revision=1)` نسخه‌ی 1.1.0 را زنده می‌کند و `rollback` به نسخه‌ی قبلی برمی‌گردد (چالش 7 پروژه).

آموزش کامل: [champion / challenger: چه موقع مدل جدید جای قبلی را بگیرد؟](09-model-lifecycle.md#champion-challenger)

</div>

<a id="term-proxy"></a>

### proxy (جایگزین)

<div dir="rtl">

چیزی که اندازه‌گرفتنش آسان‌تر است و به‌جای چیز اصلی به کار می‌رود، با این آگاهی که دقیقاً یکی نیستند (مثلاً «نظر مشتری» به‌جای «سفارش مشتری»).

آموزش کامل: [داده و یک تقریب مهم](06-recurring-events.md#sec-4)

</div>

<a id="term-pruning"></a>

### pruning

<div dir="rtl">

کوچک‌کردن مدل با حذف (صفرکردن) وزن‌های کم‌اثر؛ فقط ویژگی‌هایی که وزنشان از یک حد بزرگ‌تر است نگه داشته می‌شوند. مکمل آن [quantization](#term-quantization) است.

مثال: از 65536 وزن فقط 12937 تا با `|w| >= 0.3` می‌ماند و دقت val تغییری نمی‌کند.

آموزش کامل: [4. مدل، calibration، abstain، rule و گزارش نهایی](10-capstone.md#sec-7)؛ نسخه‌ی پروژه‌ی واقعی (با اندازه‌گیری هزینه‌ی هر مرحله‌ی هرس): [قدم اول: آموزش، هرس، کوانتیزه و خروجی JSON](project/06-package-and-serve.md#prune-quantize)

</div>

<a id="term-pseudonymization"></a>

### pseudonymization

<div dir="rtl">

جایگزین‌کردن شناسه‌ی واقعی (مثلاً شناسه‌ی مشتری) با یک مقدار ساختگی، مثلاً hash همراه با salt یا کلید. گروه‌بندی هنوز ممکن است ولی ناشناس‌سازی کامل نیست: اگر شناسه‌های ممکن کم باشند (مثلاً عددهای کوتاه) و salt یا کلید لو برود، می‌شود همه‌ی شناسه‌ها را امتحان کرد و نام مستعار را به شناسه‌ی اصلی برگرداند.

آموزش کامل: [حریم خصوصی: اول هش کن](06-recurring-events.md#hash-privacy)

</div>

<a id="term-psi"></a>

### PSI

<div dir="rtl">

شاخص Population Stability Index: فاصله‌ی توزیع داده‌ی جدید از توزیع مرجع را در چند [bin](#term-bin) می‌سنجد، با مجموع `(c - r) × ln(c / r)` که r سهم هر bin در دوره‌ی مرجع و c سهم آن در دوره‌ی تازه است. قاعده‌ی تجربی: زیر 0.1 پایدار، 0.1 تا 0.25 زیر نظر، بالای 0.25 تغییر بزرگ.

مثال: مرجع با دو bin به سهم 0.5 و 0.5 و داده‌ی جدید با 0.4 و 0.6: PSI برابر 0.0405 است (تغییر ناچیز).

آموزش کامل: [مانیتورینگ drift](09-model-lifecycle.md#drift)

</div>


<a id="letter-q"></a>

## Q

<a id="term-quantization"></a>

### quantization

<div dir="rtl">

ذخیره‌ی وزن‌ها با عددهای کم‌دقت‌تر (مثلاً عدد صحیح int8 به‌جای اعشاری 8 بایتی) تا فایل مدل کوچک‌تر شود، به قیمت خطای گردکردنِ بسیار کم. مکمل [pruning](#term-pruning) است. (با quantile به معنی صدک اشتباه نشود.)

مثال: اگر 0.4137 بزرگ‌ترین وزن باشد، ضریب مقیاس `0.4137 / 127` است. این وزن به عدد صحیح 127 تبدیل می‌شود و موقع استفاده دوباره در ضریب ضرب می‌شود.

آموزش کامل: [قدم اول: آموزش، هرس، کوانتیزه و خروجی JSON](project/06-package-and-serve.md#prune-quantize)

</div>

<a id="term-quartile"></a>

### quartile

<div dir="rtl">

چارک: صدک‌های 25 و 50 و 75 که داده را به چهار بخش هم‌اندازه تقسیم می‌کنند.

مثال: چارک اول یعنی 25 درصد داده کوچک‌تر از آن است.

آموزش کامل: [صدک و quantile](01-stats-ml-fundamentals.md#quantile)

</div>

<a id="term-query-master"></a>

### query / master

<div dir="rtl">

در تطبیق نام‌ها، query نامِ ورودیِ کثیف است و master فهرست نام‌های استانداردی که می‌خواهیم به آن وصلش کنیم.

مثال: query «ماست پگاه كم چرب» (با «ك» عربی) به آیتم master «ماست پگاه کم‌چرب» وصل می‌شود.

آموزش کامل: [گام دوم: وصل کردن query به فهرست master](03-fuzzy-matching.md#linking)

</div>


<a id="letter-r"></a>

## R

<a id="term-rapidfuzz"></a>

### RapidFuzz

<div dir="rtl">

کتابخانه‌ی پایتون برای مقایسه‌ی سریع رشته‌ها (ratio، token_sort_ratio، edit distance و غیره).

مثال: `fuzz.ratio('تهران', 'طهران')` برابر 80 است (در مقیاس 0 تا 100).

آموزش کامل: [گام اول: معیارهای شباهت روی مثال‌های کوچک فارسی](03-fuzzy-matching.md#similarity-measures)

</div>

<a id="term-recall"></a>

### recall

<div dir="rtl">

از مثبت‌های واقعی چند درصد را گرفتیم. recall بالا یعنی کم چیزی از دست می‌دهیم. با بالا بردن `threshold` معمولاً [precision](#term-precision) بالا و recall پایین می‌رود و برعکس.

مثال: از 16 مورد واقعی، 8 تا را گرفتیم: `recall = 8/16 = 0.5`.

آموزش کامل: [Precision، recall و F1](01-stats-ml-fundamentals.md#precision-recall)

</div>

<a id="term-regex"></a>

### regex

<div dir="rtl">

الگوی متنی برای پیدا کردن یا جایگزین‌کردن بخش‌هایی از متن (عبارت منظم).

مثال: `[^\w\s]` هر علامت نقطه‌گذاری را پیدا می‌کند.

آموزش کامل: [قاعده در برابر مدل](02-text-classification.md#rules-vs-model)

</div>

<a id="term-registry"></a>

### registry

<div dir="rtl">

فهرستی از نسخه‌های مدل که می‌گوید کدام نسخه الان champion است و امکان rollback می‌دهد.

مثال: `{'revision': 2, 'current': '1.1.0', 'history': ['1.0.0']}`.

آموزش کامل: [بخش اول: champion در برابر challenger](project/07-promotion-and-monitoring.md#promotion-rule)

</div>

<a id="term-regression"></a>

### regression

<div dir="rtl">

پیش‌بینی یک عدد پیوسته (مثلاً فروش فردا)، مقابل classification که یکی از چند کلاس را برمی‌گزیند. نام «logistic regression» گمراه‌کننده است: آن مدل در عمل یک classifier است.

آموزش کامل: [خطای پیش‌بینی عددی: MAE، RMSE، MAPE، WAPE، MASE](01-stats-ml-fundamentals.md#regression-metrics)

</div>

<a id="term-regularization"></a>

### regularization

<div dir="rtl">

جریمه‌ای روی بزرگ‌شدن وزن‌ها که از overfitting جلوگیری می‌کند. پارامتر `C` یا `alpha` شدت آن را تعیین می‌کند، ولی جهتشان فرق دارد:

- در `LogisticRegression`، عدد `C` بزرگ‌تر یعنی جریمه‌ی کمتر.
- در `Ridge` و `SGDClassifier`، عدد `alpha` بزرگ‌تر یعنی جریمه‌ی بیشتر.

آموزش کامل: [مدل خطی و sigmoid](02-text-classification.md#linear-model)

</div>

<a id="term-reliability-diagram"></a>

### reliability diagram

<div dir="rtl">

نمودار احتمال پیش‌بینی‌شده در برابر نسبت واقعی؛ روی خط 45 درجه یعنی calibrated.

آموزش کامل: [امتیازهای calibration](08-calibration.md#calibration-scores)

</div>

<a id="term-residual"></a>

### residual

<div dir="rtl">

خطای پیش‌بینی: مقدار واقعی منهای مقدار پیش‌بینی‌شده.

مثال: مقدار واقعی 40 و پیش‌بینی 35: residual برابر `+5` است.

آموزش کامل: [بازه‌ی پیش‌بینی و پوشش واقعی](05-forecasting.md#prediction-intervals)

</div>

<a id="term-retrain"></a>

### retraining

<div dir="rtl">

آموزش دوباره‌ی مدل با داده‌ی تازه، معمولاً وقتی drift دیده شده است.

مثال: بعد از drift املایی، مدل را با 30٪ نظرهای بازنویسی‌شده دوباره آموزش دادیم: F1 روی هفته‌های تغییریافته از 0.718 به 0.809 رسید.

آموزش کامل: [بخش دوم: مانیتورینگ و یک drift شبیه‌سازی‌شده](project/07-promotion-and-monitoring.md#sec-4)

</div>

<a id="term-ridge"></a>

### ridge regression

<div dir="rtl">

رگرسیون خطی با [regularization](#term-regularization) از نوع L2 (جریمه‌ی مجموع مربع وزن‌ها) که وزن‌ها را کوچک نگه می‌دارد.

آموزش کامل: [یک مدل سبک: ridge روی ویژگی‌های تقویمی و سطح اخیر](05-forecasting.md#ridge-light)

</div>

<a id="term-robust"></a>

### robust statistics

<div dir="rtl">

آماری که با چند داده‌ی پرت خراب نمی‌شود، مثل median و MAD. «breakdown point» بیشترین سهم داده‌ی پرتی است که آماره تحمل می‌کند: برای میانگین صفر و برای median حدود 50 درصد.

آموزش کامل: [آمار robust: MAD، IQR، trimmed mean و breakdown point](01-stats-ml-fundamentals.md#robust-statistics)

</div>

<a id="term-robust-z"></a>

### robust z-score

<div dir="rtl">

z-score که به‌جای میانگین و انحراف معیار، از median و MAD استفاده می‌کند.

مثال: `z = 0.6745 × (x - median) / MAD`.

آموزش کامل: [z-score کلاسیک و مشکلش](04-anomaly-detection.md#zscore)

</div>

<a id="term-pr-auc"></a>

### ROC-AUC / PR-AUC

<div dir="rtl">

سطح زیر منحنی‌هایی که کیفیت رتبه‌بندی مدل را در همه‌ی thresholdها خلاصه می‌کنند.

- ROC-AUC: اگر یک نمونه‌ی مثبت و یک نمونه‌ی منفی را تصادفی برداریم، با چه احتمالی مدل به مثبت نمره‌ی بالاتری می‌دهد؟ 0.5 یعنی شانسی و 1 یعنی کامل.
- PR-AUC: سطح زیر منحنی precision در برابر recall. وقتی کلاس مثبت کمیاب است، از ROC-AUC صادق‌تر است، چون مبنای «شانسی»اش نسبت مثبت‌ها در داده است (نه 0.5).

آموزش کامل: [Threshold، ROC-AUC و PR-AUC](01-stats-ml-fundamentals.md#roc-pr)

</div>

<a id="term-rolling-origin"></a>

### rolling origin

<div dir="rtl">

backtest که مبدأ پیش‌بینی را مرحله‌به‌مرحله جلو می‌برد، مثل «هر هفته دوباره آموزش بده».

آموزش کامل: [چرا backtest و نه یک تقسیم ساده؟](05-forecasting.md#backtest)

</div>

<a id="term-rule"></a>

### rule

<div dir="rtl">

یک قاعده‌ی دست‌نویس if/else، مثل «اگر نظر کلمه‌ی «افتضاح» دارد منفی است». ساده و قابل‌توضیح است، ولی نفی و استثنا را نمی‌فهمد.

آموزش کامل: [ذهنیت «مدل سبک»](00-setup.md#light-mindset)

</div>


<a id="letter-s"></a>

## S

<a id="term-schema"></a>

### schema

<div dir="rtl">

فهرست ستون‌های یک جدول و نوع هر ستون.

مثال: `text: string`، `label: int64`.

آموزش کامل: [DataFrame](00a-python-for-data.md#dataframe)

</div>

<a id="term-scikit-learn"></a>

### scikit-learn

<div dir="rtl">

کتابخانه‌ی اصلی یادگیری ماشین کلاسیک در پایتون که در کد با نام sklearn import می‌شود: مدل‌ها، ارزیابی و پیش‌پردازش.

مثال: `from sklearn.linear_model import LogisticRegression`.

آموزش کامل: [راه‌اندازی محیط](00-setup.md#setup-env)

</div>

<a id="term-scorer"></a>

### scorer

<div dir="rtl">

تابعی که ورودی را به یک امتیاز عددی تبدیل می‌کند. در تطبیق نام‌ها شباهت دو رشته را می‌دهد (مثل `token_sort_ratio` در RapidFuzz)؛ در پروژه‌ی واقعی تابعی است که از روی فایل `model.json` احتمال «منفی» بودن یک نظر را حساب می‌کند (scorer پایتونی و همتای TypeScript آن).

آموزش کامل: [گام اول: معیارهای شباهت روی مثال‌های کوچک فارسی](03-fuzzy-matching.md#similarity-measures)؛ در پروژه: [قدم اول: آموزش، هرس، کوانتیزه و خروجی JSON](project/06-package-and-serve.md#prune-quantize)

</div>

<a id="term-seasonal-bucket"></a>

### seasonal bucket

<div dir="rtl">

baseline جداگانه برای هر ترکیب زمانی (مثلاً سه‌شنبه ساعت 10).

آموزش کامل: [baseline فصلی: یک مقدار معمول برای هر «سطل»](04-anomaly-detection.md#seasonal-baseline)

</div>

<a id="term-seasonality"></a>

### seasonality / trend

<div dir="rtl">

الگوی تکرارشونده در زمان (هفتگی، سالانه) و جهت بلندمدت صعودی یا نزولی.

مثال: ترافیک سفارش غذا هر هفته در روزهای معینی بالا می‌رود (الگوی هفتگی) و در طول سال‌ها کم‌کم بیشتر می‌شود (روند).

آموزش کامل: [Seasonality و trend](01-stats-ml-fundamentals.md#seasonality)

</div>

<a id="term-seed"></a>

### seed

<div dir="rtl">

عدد اولیه‌ی مولد تصادفی؛ با seed ثابت نتیجه‌ها قابل‌تکرارند.

مثال: `np.random.default_rng(42)` همیشه همان دنباله‌ی «تصادفی» را می‌دهد.

آموزش کامل: [numpy: آرایه‌ها و محاسبه‌ی برداری](00a-python-for-data.md#numpy)

</div>

<a id="term-sentiment"></a>

### sentiment analysis

<div dir="rtl">

تشخیص حالت نظر: مثبت، منفی یا خنثی.

مثال: «عالی بود» مثبت، «سرد رسید» منفی و «سفارش رسید» خنثی است.

آموزش کامل: [آزمایش: rule، آمار و مدل کوچک روی نظرهای فارسی](00-setup.md#experiment)

</div>

<a id="term-sgd"></a>

### SGDClassifier

<div dir="rtl">

مدل خطی که با [gradient descent](#term-gradient-descent) و گام‌های کوچک روی نمونه‌ها آموزش می‌بیند؛ برای داده‌ی بزرگ و `partial_fit` مناسب است.

آموزش کامل: [مدل خطی و sigmoid](02-text-classification.md#linear-model)

</div>

<a id="term-sha-256"></a>

### SHA-256

<div dir="rtl">

تابع hash رمزنگاری‌ای که از هر فایل یک اثر انگشت 64 رقمی (در مبنای 16) می‌سازد؛ همان checksum که درستی دانلود را با آن می‌سنجیم.

آموزش کامل: [نسخه‌بندی داده: shard‌های immutable، manifest و checksum](09-model-lifecycle.md#versioning)

</div>

<a id="term-shadow-mode"></a>

### shadow mode

<div dir="rtl">

مدل جدید روی ترافیک واقعی اجرا می‌شود و پیش‌بینی‌اش ثبت می‌شود، ولی هیچ تصمیمی از روی آن گرفته نمی‌شود؛ بعد با champion مقایسه می‌کنیم.

مثال: challenger برای 53,074 نظر امتیاز می‌دهد ولی فقط تصمیم champion به مشتری می‌رسد؛ بعد تصمیم‌ها مقایسه می‌شوند (در پروژه فقط 428 مورد اختلاف بود).

آموزش کامل: [Shadow deployment](09-model-lifecycle.md#shadow)

</div>

<a id="term-sigmoid"></a>

### sigmoid

<div dir="rtl">

تابعی که هر عدد را به بازه‌ی 0 تا 1 می‌برد: `1 / (1 + e^-x)`. خروجی مدل خطی را به احتمال تبدیل می‌کند.

آموزش کامل: [تابع sigmoid و log-odds](01-stats-ml-fundamentals.md#sigmoid)

</div>

<a id="term-skewness"></a>

### skewness

<div dir="rtl">

عدم تقارن توزیع؛ دم بلند به یک سمت (مثل طول نظرها).

آموزش کامل: [توزیع‌ها و histogram](01-stats-ml-fundamentals.md#distributions)

</div>

<a id="term-softmax"></a>

### softmax

<div dir="rtl">

تابعی که چند امتیاز را به چند احتمال با جمع 1 تبدیل می‌کند؛ نسخه‌ی چندکلاسه‌ی sigmoid.

مثال: امتیازهای `[2, 1, 0]` به حدود `[0.67, 0.24, 0.09]` تبدیل می‌شوند.

آموزش کامل: [تابع sigmoid و log-odds](01-stats-ml-fundamentals.md#sigmoid)

</div>

<a id="term-spam-ham"></a>

### spam / ham

<div dir="rtl">

در پیام‌های SMS، spam یعنی پیام مزاحم و ham یعنی پیام عادی.

مثال: «برنده شدید! کلیک کنید» spam است و «فردا ساعت 5 می‌بینمت» ham.

آموزش کامل: [قضیه‌ی Bayes](01-stats-ml-fundamentals.md#bayes)

</div>

<a id="term-sparse"></a>

### sparse

<div dir="rtl">

ماتریس یا بردار تُنُک: بیشتر درایه‌ها صفرند و فقط غیرصفرها ذخیره می‌شوند.

مثال: یک عنوان خبر از میان 65536 سطل فقط چند ده تا را روشن می‌کند.

آموزش کامل: [متن به عدد](02-text-classification.md#text-to-numbers)

</div>

<a id="term-split"></a>

### split

<div dir="rtl">

تقسیم داده به train و validation و test.

مثال: 150,000 ردیف 2020 تا 2022 برای train، 50,000 ردیف 2023 برای validation و 60,000 ردیف 2024 به بعد برای test (چالش 3 پروژه).

آموزش کامل: [train / validation / test](01-stats-ml-fundamentals.md#train-val-test)

</div>

<a id="term-standard-error"></a>

### standard error

<div dir="rtl">

خطای استاندارد: اندازه‌ی نوسان یک عدد اندازه‌گیری‌شده (مثل یک نرخ) اگر نمونه را دوباره بگیریم. برای نرخ `p` از `n` مشاهده‌ی مستقل تقریباً `sqrt(p * (1 - p) / n)` است؛ هرچه نمونه بزرگ‌تر، کوچک‌تر.

مثال: نرخ عبور 10٪ از 1,434 روز: حدود 0.008.

آموزش کامل: [خطای استاندارد نرخ عبور](07-quantile-suggestions.md#standard-error)

</div>

<a id="term-stateless"></a>

### stateless

<div dir="rtl">

ابزاری که از داده چیزی یاد نمی‌گیرد و نتیجه‌اش فقط به ورودی بستگی دارد.

مثال: `HashingVectorizer` همیشه یک متن را به یک بردار می‌برد.

آموزش کامل: [نرمال‌سازی متن فارسی](02-text-classification.md#normalize-fa) (نکته‌هایی درباره‌ی `HashingVectorizer`)

</div>

<a id="term-stratified"></a>

### stratified

<div dir="rtl">

تقسیمی که نسبت کلاس‌ها را در هر بخش حفظ می‌کند.

مثال: اگر 18٪ ردیف‌ها منفی باشند، در هر بخش هم تقریباً 18٪ منفی می‌ماند.

آموزش کامل: [train / validation / test](01-stats-ml-fundamentals.md#train-val-test)

</div>

<a id="term-stress-test"></a>

### stress test

<div dir="rtl">

خراب‌کردن عمدی ورودی (غلط تایپی، کیبورد عربی، حذف نیم‌فاصله) برای دیدن اینکه مدل کجا می‌شکند.

مثال: همان عنوان را یک بار با «ی» عربی و یک بار بدون نیم‌فاصله بده؛ اگر برچسب مدل عوض شد، مدل شکننده است.

آموزش کامل: [داده‌ی اصلی: عنوان خبرهای فارسی (PnSummary)](02-text-classification.md#pnsummary)

</div>

<a id="term-supervised"></a>

### supervised / unsupervised

<div dir="rtl">

supervised یعنی آموزش با نمونه‌های دارای برچسب؛ unsupervised یعنی بدون برچسب (مثل clustering).

آموزش کامل: [واژگان ML: model، feature، label، parameter، hyperparameter](01-stats-ml-fundamentals.md#vocabulary)

</div>

<a id="term-svd"></a>

### SVD

<div dir="rtl">

روشی برای کم‌کردن تعداد بعدها با نگه‌داشتن مهم‌ترین جهت‌ها.

مثال: ماتریس `100000×262144` ویژگی را به `100000×100` تقریب می‌زنیم و فقط 100 جهت مهم‌تر نگه داشته می‌شود.

آموزش کامل: [آزمایش: مدل سبک در برابر دو مدل «سنگین‌تر»](11-what-next.md#light-vs-heavy)

</div>


<a id="letter-t"></a>

## T

<a id="term-temperature-scaling"></a>

### temperature scaling

<div dir="rtl">

calibration با یک عدد (دما) که امتیازها را مقیاس می‌دهد؛ شکل مدل را عوض نمی‌کند ولی نمی‌تواند سطح پایه را جابه‌جا کند.

مثال: امتیاز خام z را به `sigmoid(z / T)` می‌دهیم؛ T بزرگ‌تر از 1 احتمال‌ها را به 0.5 نزدیک‌تر می‌کند.

آموزش کامل: [سه روش calibration](08-calibration.md#calibration-methods)

</div>

<a id="term-temporal-split"></a>

### temporal split

<div dir="rtl">

تقسیم بر اساس زمان: آموزش روی گذشته، آزمون روی آینده؛ شبیه شرایط واقعی.

مثال: آموزش روی 2020 تا 2022، آزمون روی 2024 به بعد.

آموزش کامل: [Split زمانی](01-stats-ml-fundamentals.md#temporal-split)

</div>

<a id="term-tf-idf"></a>

### TF-IDF

<div dir="rtl">

وزن‌دهی کلمه‌ها: هرچه در یک متن بیشتر و در کل متن‌ها کمیاب‌تر باشد، وزنش بیشتر است.

مثال: در نظری که «و» پنج بار آمده و «سرد» یک بار، «سرد» وزن بیشتری می‌گیرد، چون «و» در تقریباً همه‌ی نظرها هست.

آموزش کامل: [شهود: چرا `==` کافی نیست](03-fuzzy-matching.md#er-intuition)

</div>

<a id="term-threshold"></a>

### threshold

<div dir="rtl">

عددی که احتمال را به تصمیم تبدیل می‌کند: بالاتر از آن «مثبت».

مثال: با threshold برابر 0.14، نظری با احتمال 0.2 به پشتیبانی می‌رود و نظری با احتمال 0.1 نه.

آموزش کامل: [Threshold، ROC-AUC و PR-AUC](01-stats-ml-fundamentals.md#roc-pr)

</div>

<a id="term-time-series"></a>

### time series

<div dir="rtl">

دنباله‌ای از مقدارها که به ترتیب زمان ثبت شده‌اند.

مثال: PM2.5 روزانه‌ی تهران: یک عدد برای هر روز، به ترتیب تاریخ.

آموزش کامل: [پیش‌بینی یعنی چه، و چرا اول baseline؟](05-forecasting.md#forecast-baseline)

</div>

<a id="term-token"></a>

### token / tokenization

<div dir="rtl">

یک تکه‌ی متن، معمولاً یک کلمه. tokenization یعنی شکستن متن به همین تکه‌ها.

مثال: «غذا سرد بود» سه token دارد: «غذا»، «سرد»، «بود».

آموزش کامل: [آزمایش: rule، آمار و مدل کوچک روی نظرهای فارسی](00-setup.md#experiment)

</div>

<a id="term-tokenize"></a>

### tokenize

<div dir="rtl">

شکستن متن به تکه‌های کوچک‌تر (معمولاً کلمه) تا بشود آن‌ها را شمرد.

مثال: «کتاب‌های من» به دو token تبدیل می‌شود: «کتاب‌های» و «من».

آموزش کامل: [آزمایش: rule، آمار و مدل کوچک روی نظرهای فارسی](00-setup.md#experiment)

</div>

<a id="term-tolerance"></a>

### tolerance

<div dir="rtl">

حاشیه‌ی مجاز: اگر فاصله‌ی دو رویداد بین 6 و 8 روز (یعنی `7±1`) باشد هنوز «هفتگی» حساب می‌شود.

آموزش کامل: [پیش‌نیاز کوتاه: MAD و تلورانس](06-recurring-events.md#mad-tolerance)

</div>

<a id="term-train-val-test"></a>

### train / validation / test

<div dir="rtl">

سه بخش داده: آموزش مدل، انتخاب تنظیم‌ها، و آزمون نهایی که فقط یک بار دیده می‌شود.

مثال: در پروژه، threshold را روی validation سال 2023 انتخاب کردیم و test سال 2024 به بعد را فقط برای گزارش و مقایسه به‌کار بردیم، نه برای انتخاب.

آموزش کامل: [train / validation / test](01-stats-ml-fundamentals.md#train-val-test)

</div>

<a id="term-triage"></a>

### triage

<div dir="rtl">

اولویت‌بندی و مسیردهی موردها؛ در پروژه‌ی دوره: فرستادن نظرهای منفی به پشتیبانی.

مثال: نظر «غذا سرد بود» به صف پشتیبانی می‌رود.

آموزش کامل: [پروژه‌ی واقعی](project/README.md)

</div>

<a id="term-tuned-threshold"></a>

### TunedThresholdClassifierCV

<div dir="rtl">

کلاسی در sklearn که threshold بهینه را با cross-validation و بر اساس معیاری که خودت تعیین می‌کنی (مثلاً سود) پیدا می‌کند.

آموزش کامل: [کد 2: threshold از روی هزینه، shadow mode و پایش در زمان](08-calibration.md#cost-threshold-shadow)

</div>

<a id="term-typescript"></a>

### TypeScript / Node

<div dir="rtl">

TypeScript زبان برنامه‌نویسی‌ای است که روی JavaScript ساخته شده و Node محیطی است که JavaScript را بیرون از مرورگر، مثلاً در یک سرویس وب، اجرا می‌کند. در این دوره مدل سبک در یک سرویس Node اجرا می‌شود؛ فقط وزن‌ها و فرمول لازم است.

آموزش کامل: [فرستادن مدل به یک سرویس TypeScript](09-model-lifecycle.md#ts-serving)

</div>


<a id="letter-u"></a>

## U

<a id="term-unicode"></a>

### Unicode

<div dir="rtl">

استانداردی که به هر نویسه در همه‌ی زبان‌ها یک شماره (code point) می‌دهد.

مثال: نیم‌فاصله `U+200C` و «ی» فارسی `U+06CC` است.

آموزش کامل: [نیم‌فاصله و نرمال‌سازی](01-stats-ml-fundamentals.md#zwnj)

</div>

<a id="term-uv"></a>

### uv

<div dir="rtl">

ابزار مدیریت نسخه‌ی پایتون و وابستگی‌ها؛ `uv sync` محیط را می‌سازد و `uv run` اسکریپت را داخل آن اجرا می‌کند.

آموزش کامل: [راه‌اندازی محیط](00-setup.md#setup-env)

</div>


<a id="letter-v"></a>

## V

<a id="term-standard-deviation"></a>

### variance / standard deviation

<div dir="rtl">

معیارهای پراکندگی: میانگین مربع فاصله از میانگین (variance) و ریشه‌ی آن (standard deviation).

مثال: برای `[10, 12, 14]` میانگین 12 است. فاصله‌ها `-2, 0, +2` هستند. variance برابر `(4 + 0 + 4) / 3 ≈ 2.67` است و standard deviation حدود 1.63 (با مخرج n).

آموزش کامل: [Variance و standard deviation](01-stats-ml-fundamentals.md#variance-std)

</div>

<a id="term-vectorization"></a>

### vectorization

<div dir="rtl">

انجام عملیات روی کل آرایه با یک فراخوانی numpy، به‌جای حلقه‌ی پایتون.

مثال: `x * 2` روی آرایه‌ی یک‌میلیونی با یک فراخوانی، به‌جای یک حلقه‌ی `for` پایتونی که چندین برابر کندتر است.

آموزش کامل: [numpy: آرایه‌ها و محاسبه‌ی برداری](00a-python-for-data.md#numpy)

</div>

<a id="term-vocabulary"></a>

### vocabulary

<div dir="rtl">

فهرست کلمه‌هایی که مدل می‌شناسد.

مثال: واژگان یک مدل ممکن است {«عالی»، «بد»، «سرد»، ...} باشد؛ «aali» اگر در آن نباشد OOV است.

آموزش کامل: [واژگان ML: model، feature، label، parameter، hyperparameter](01-stats-ml-fundamentals.md#vocabulary)

</div>


<a id="letter-w"></a>

## W

<a id="term-walk-forward"></a>

### walk-forward

<div dir="rtl">

ارزیابی گام‌به‌گام در زمان: هر بار با داده‌ی تا امروز مدل را می‌سازیم، فقط پیش‌بینی بعدی را می‌سنجیم، بعد یک گام جلو می‌رویم.

مثال: برای هفته‌ی t فقط داده‌ی هفته‌های قبل از t استفاده می‌شود.

آموزش کامل: [چطور درست ارزیابی کنیم](06-recurring-events.md#sec-7)؛ نسخه‌ی مرتبط در [backtest](05-forecasting.md#backtest)

</div>

<a id="term-weight"></a>

### weight / bias

<div dir="rtl">

وزن ضریبی است که مدل خطی به هر ویژگی می‌دهد، و bias (عدد ثابت) به نمره اضافه می‌شود:

<div dir="ltr">

```text
score = bias + sum(weight * feature)
```

</div>

وزن‌ها و bias همان parameterهای مدل‌اند. به bias گاهی intercept هم می‌گویند.

آموزش کامل: [تابع sigmoid و log-odds](01-stats-ml-fundamentals.md#sigmoid)

</div>

<a id="term-winsorized"></a>

### winsorized mean

<div dir="rtl">

میانگینی که قبل از محاسبه، مقدارهای خیلی کوچک و خیلی بزرگ به مرزهای یک صدک نزدیک (مثلاً 10 و 90) کشیده می‌شوند، نه حذف.

مثال: در `[1, 2, 3, 4, 100]` عدد 100 به مرز بالا کشیده می‌شود.

آموزش کامل: [چرا quantile](07-quantile-suggestions.md#quantile-concepts)

</div>

<a id="term-winsorizing"></a>

### winsorizing / trimmed mean

<div dir="rtl">

کنترل داده‌ی پرت: در winsorizing مقدارهای خیلی بزرگ و کوچک به یک صدک بریده می‌شوند و در trimmed mean کنار گذاشته می‌شوند.

مثال: میانگین بریده‌ی `[1, 2, 3, 4, 100]` با بریدن یک مقدار از هر طرف برابر میانگین `{2, 3, 4}` یعنی 3 است.

آموزش کامل: [آمار robust: MAD، IQR، trimmed mean و breakdown point](01-stats-ml-fundamentals.md#robust-statistics)

</div>


<a id="letter-z"></a>

## Z

<a id="term-z-score"></a>

### z-score

<div dir="rtl">

عددی که می‌گوید یک مقدار چند انحراف معیار از میانگین فاصله دارد:

<div dir="ltr">

```text
z = (x - mean) / std
```

</div>

نسخه‌ی مقاوم آن [robust z-score](#term-robust-z) است.

مثال: میانگین 35 و انحراف معیار 17 باشد. برای مقدار 70 داریم:

<div dir="ltr">

```text
z = (70 - 35) / 17 = 2.06
```

</div>

یعنی 70 حدود دو انحراف معیار بالاتر از میانگین است.

آموزش کامل: [z-score کلاسیک و مشکلش](04-anomaly-detection.md#zscore)

</div>

<a id="term-zwnj"></a>

### ZWNJ

<div dir="rtl">

نیم‌فاصله (`U+200C`): نویسه‌ای نامرئی که دو بخش یک کلمه‌ی فارسی را از هم جدا نشان می‌دهد، بدون اینکه فاصله‌ی واقعی باشد؛ مثلاً در «می‌رود». پایتون آن را فاصله حساب نمی‌کند، پس باید در نرمال‌سازی صریحاً مدیریت شود.

آموزش کامل: [فارسی، ZWNJ و نرمال‌سازی](01-stats-ml-fundamentals.md#zwnj)

</div>


<a id="fa-index"></a>

<div dir="rtl">

## فهرست فارسی (الفبایی)

</div>

<div dir="rtl">

<a id="term-fa-arayeh"></a>**آرایه**: ← <bdi>[array](#term-array)</bdi>

<a id="term-fa-azmoon-barabari"></a>**آزمون برابری خروجی**: ← <bdi>[parity test](#term-parity-test)</bdi>

<a id="term-fa-astane"></a>**آستانه**: ← <bdi>[threshold](#term-threshold)</bdi>

<a id="term-fa-amoozesh-dobare"></a>**آموزش دوباره**: ← <bdi>[retraining](#term-retrain)</bdi>

<a id="term-fa-ehtemal-sharti"></a>**احتمال شرطی**: ← <bdi>[probability](#term-probability)</bdi>

<a id="term-fa-ertegha"></a>**ارتقا**: ← <bdi>[promotion / rollback](#term-promotion)</bdi>

<a id="term-fa-estenbat"></a>**استنتاج**: ← <bdi>[inference](#term-inference)</bdi>

<a id="term-fa-ekhtebar"></a>**اعتبارسنجی متقابل**: ← <bdi>[cross-validation](#term-cross-validation)</bdi>

<a id="term-fa-afzayesh-dade"></a>**افزایش داده**: ← <bdi>[data augmentation](#term-augmentation)</bdi>

<a id="term-fa-enheraf-meyar"></a>**انحراف معیار**: ← <bdi>[variance / standard deviation](#term-standard-deviation)</bdi>

<a id="term-fa-bazgasht"></a>**بازگشت به نسخه‌ی قبل**: ← <bdi>[promotion / rollback](#term-promotion)</bdi>

<a id="term-fa-bazeh-etminan"></a>**بازه‌ی اطمینان**: ← <bdi>[bootstrap](#term-bootstrap)</bdi>

<a id="term-fa-bazeh"></a>**بازه‌ی پیش‌بینی**: ← <bdi>[prediction interval](#term-prediction-interval)</bdi>

<a id="term-fa-barchasb"></a>**برچسب**: ← <bdi>[label](#term-label)</bdi>

<a id="term-fa-barchasb-noizi"></a>**برچسب نویزی**: ← <bdi>[label noise](#term-label-noise)</bdi>

<a id="term-fa-barchasb-haye-mobham"></a>**برچسب‌های مبهم**: ← <bdi>[label noise](#term-label-noise)</bdi>

<a id="term-fa-barchasb-haye-noizi"></a>**برچسب‌های نویزی**: ← <bdi>[label noise](#term-label-noise)</bdi>

<a id="term-fa-bish-barazesh"></a>**بیش‌برازش**: ← <bdi>[overfitting / underfitting](#term-overfitting)</bdi>

<a id="term-fa-parametr"></a>**پارامتر**: ← <bdi>[parameter](#term-parameter)</bdi>

<a id="term-fa-pooshesh"></a>**پوشش**: ← <bdi>[coverage](#term-coverage)</bdi>

<a id="term-fa-taakhir"></a>**تأخیر**: ← <bdi>[latency](#term-latency)</bdi>

<a id="term-fa-tabadol"></a>**تبادل‌پذیری**: ← <bdi>[exchangeability](#term-exchangeability)</bdi>

<a id="term-fa-tatbiq-fazi"></a>**تطبیق فازی**: ← <bdi>[fuzzy matching](#term-fuzzy-matching)</bdi>

<a id="term-fa-toleranse"></a>**تلورانس**: ← <bdi>[tolerance](#term-tolerance)</bdi>

<a id="term-fa-tozi-ha"></a>**توزیع‌ها**: ← <bdi>[distribution](#term-distribution)</bdi>

<a id="term-fa-jaro"></a>**جارو (و جارو-وینکلر)**: ← <bdi>[Jaro / Jaro-Winkler](#term-jaro)</bdi>

<a id="term-fa-jangal"></a>**جنگل تصادفی**: ← <bdi>[decision tree](#term-decision-tree)</bdi>

<a id="term-fa-chaarak"></a>**چارک**: ← <bdi>[quartile](#term-quartile)</bdi>

<a id="term-fa-choolegi"></a>**چولگی**: ← <bdi>[skewness](#term-skewness)</bdi>

<a id="term-fa-haqiqat"></a>**حقیقت زمینی**: ← <bdi>[ground truth](#term-ground-truth)</bdi>

<a id="term-fa-khat-paye"></a>**خط پایه**: ← <bdi>[baseline](#term-baseline)</bdi>

<a id="term-fa-khata-estandard"></a>**خطای استاندارد**: ← <bdi>[standard error](#term-standard-error)</bdi>

<a id="term-fa-khooshe"></a>**خوشه‌بندی**: ← <bdi>[clustering](#term-clustering)</bdi>

<a id="term-fa-dade-ye-part"></a>**داده‌ی پرت**: ← <bdi>[outlier](#term-outlier)</bdi>

<a id="term-fa-derakht"></a>**درخت تصمیم**: ← <bdi>[decision tree](#term-decision-tree)</bdi>

<a id="term-fa-darhamrikhtegi"></a>**درهم‌ریختگی**: ← <bdi>[confusion matrix](#term-confusion-matrix)</bdi>

<a id="term-fa-deqat"></a>**دقت**: ← <bdi>[accuracy](#term-accuracy)</bdi>

<a id="term-fa-ranesh-dade"></a>**رانش داده**: ← <bdi>[data drift](#term-data-drift)</bdi>

<a id="term-fa-ranesh-mafhoom"></a>**رانش مفهوم**: ← <bdi>[concept drift](#term-concept-drift)</bdi>

<a id="term-fa-regression"></a>**رگرسیون**: ← <bdi>[regression](#term-regression)</bdi>

<a id="term-fa-logistic"></a>**رگرسیون لجستیک**: ← <bdi>[logistic regression](#term-logistic-regression)</bdi>

<a id="term-fa-rovand"></a>**روند**: ← <bdi>[seasonality / trend](#term-seasonality)</bdi>

<a id="term-fa-seri-zamani"></a>**سری زمانی**: ← <bdi>[time series](#term-time-series)</bdi>

<a id="term-fa-satl"></a>**سطل**: ← <bdi>[bucket](#term-bucket)</bdi>

<a id="term-fa-sath-bandi"></a>**سطل‌بندی**: ← <bdi>[bin / binning](#term-bin)</bdi>

<a id="term-fa-sadak"></a>**صدک**: ← <bdi>[percentile / quantile](#term-percentile)</bdi>

<a id="term-fa-tabaqebandi"></a>**طبقه‌بند**: ← <bdi>[classifier](#term-classifier)</bdi>

<a id="term-fa-farakhani"></a>**فراخوانی**: ← <bdi>[recall](#term-recall)</bdi>

<a id="term-fa-fasli"></a>**فصلی‌بودن**: ← <bdi>[seasonality / trend](#term-seasonality)</bdi>

<a id="term-fa-qaede"></a>**قاعده**: ← <bdi>[rule](#term-rule)</bdi>

<a id="term-fa-yekdagh"></a>**کدگذاری یک‌داغ**: ← <bdi>[one-hot encoding](#term-one-hot)</bdi>

<a id="term-fa-kam-barazesh"></a>**کم‌برازش**: ← <bdi>[overfitting / underfitting](#term-overfitting)</bdi>

<a id="term-fa-kvantize"></a>**کوانتیزه‌کردن**: ← <bdi>[quantization](#term-quantization)</bdi>

<a id="term-fa-matris-darhamrikhtegi"></a>**ماتریس درهم‌ریختگی**: ← <bdi>[confusion matrix](#term-confusion-matrix)</bdi>

<a id="term-fa-matris-hazine"></a>**ماتریس هزینه**: ← <bdi>[cost matrix](#term-cost-matrix)</bdi>

<a id="term-fa-model-khatti"></a>**مدل خطی**: ← <bdi>[linear model](#term-linear-model)</bdi>

<a id="term-fa-meqdar-p"></a>**مقدار p**: ← <bdi>[p-value](#term-p-value)</bdi>

<a id="term-fa-manzem"></a>**منظم‌سازی**: ← <bdi>[regularization](#term-regularization)</bdi>

<a id="term-fa-miyangin"></a>**میانگین**: ← <bdi>[mean](#term-mean)</bdi>

<a id="term-fa-miangin-hamahang"></a>**میانگین هماهنگ**: ← <bdi>[F1](#term-f1)</bdi>

<a id="term-fa-miane"></a>**میانه**: ← <bdi>[median](#term-median)</bdi>

<a id="term-fa-namotavazen"></a>**نامتوازن**: ← <bdi>[class imbalance](#term-class-imbalance)</bdi>

<a id="term-fa-nahanjari"></a>**ناهنجاری**: ← <bdi>[anomaly detection](#term-anomaly-detection)</bdi>

<a id="term-fa-normalsazi"></a>**نرمال‌سازی**: ← <bdi>[normalization](#term-normalization)</bdi>

<a id="term-fa-noskhe-dade"></a>**نسخه‌بندی داده**: ← <bdi>[data versioning](#term-data-versioning)</bdi>

<a id="term-fa-nesht-dade"></a>**نشت داده**: ← <bdi>[leakage](#term-leakage)</bdi>

<a id="term-fa-nafy"></a>**نفی**: ← <bdi>[negation](#term-negation)</bdi>

<a id="term-fa-nemune-haye-talayi"></a>**نمونه‌های طلایی**: ← <bdi>[golden samples](#term-golden-samples)</bdi>

<a id="term-fa-nim-fasele"></a>**نیم‌فاصله**: ← <bdi>[ZWNJ](#term-zwnj)</bdi>

<a id="term-fa-variyans"></a>**واریانس**: ← <bdi>[variance / standard deviation](#term-standard-deviation)</bdi>

<a id="term-fa-vazhegan"></a>**واژگان**: ← <bdi>[vocabulary](#term-vocabulary)</bdi>

<a id="term-fa-vazn"></a>**وزن**: ← <bdi>[weight / bias](#term-weight)</bdi>

<a id="term-fa-vizhegi"></a>**ویژگی**: ← <bdi>[feature](#term-feature)</bdi>

<a id="term-fa-vizhegi-taakhiri"></a>**ویژگی تأخیری**: ← <bdi>[lag (lag feature)](#term-lag)</bdi>

<a id="term-fa-harmonik"></a>**هارمونیک**: ← <bdi>[harmonics](#term-harmonics)</bdi>

<a id="term-fa-hars"></a>**هرس**: ← <bdi>[pruning](#term-pruning)</bdi>

<a id="term-fa-hash"></a>**هش‌کردن**: ← <bdi>[hash / hashing](#term-hash)</bdi>

<a id="term-fa-hoshdar-kazeb"></a>**هشدار کاذب**: ← <bdi>[false alarm](#term-false-alarm)</bdi>

<a id="term-fa-hambastegi"></a>**همبستگی**: ← <bdi>[correlation](#term-correlation)</bdi>

<a id="term-fa-yadgiri-online"></a>**یادگیری آنلاین**: ← <bdi>[online learning](#term-online-learning)</bdi>

</div>


<div dir="rtl">

برگشت به [فهرست کلی](README.md).

</div>

<!-- nav-footer -->
---

<div dir="rtl">

قبلی: [فصل 11: بعد از این چه؟ کجا مدل سبک کافی نیست](11-what-next.md) · [فهرست دوره](README.md)

<sub>[یادستان](https://yaadestan.com) — <bdi>https://yaadestan.com</bdi></sub>

</div>
<!-- /nav-footer -->

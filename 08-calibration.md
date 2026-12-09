<div dir="rtl">

# فصل 8: احتمال‌هایی که بشود به آن‌ها اعتماد کرد (Calibration)

> **هدف این فصل:** یک [classifier](12-glossary.md#term-classifier) سبک بسازیم که عدد خروجی‌اش واقعاً «احتمال» باشد. (classifier مدلی است که هر نمونه را به یک دسته نسبت می‌دهد؛ اینجا «ناراضی» یا «راضی».) بعد با یک [آستانه](12-glossary.md#term-threshold) (`threshold`) که از هزینه‌ی کسب‌وکار به دست می‌آید تصمیم بگیریم. در آخر سیاست یا آستانه‌ی جدید را اول در [shadow mode](12-glossary.md#term-shadow-mode) بسنجیم و بعد جایگزین کنیم. shadow mode یعنی اجرای مدل جدید در سایه، بدون اثر روی کاربر. مثال اصلی ما نظرهای فارسی مشتری‌های اسنپ‌فود است.

**پیش‌نیاز:** [تابع sigmoid](01-stats-ml-fundamentals.md#sigmoid) و [log-odds](12-glossary.md#term-log-odds)، [precision و recall](01-stats-ml-fundamentals.md#precision-recall)، [ROC و PR](01-stats-ml-fundamentals.md#roc-pr)، [train / validation / test](01-stats-ml-fundamentals.md#train-val-test) و [split زمانی](01-stats-ml-fundamentals.md#temporal-split). متن را به [n-gram کاراکتری](12-glossary.md#term-char-ngram) تبدیل می‌کنیم؛ اگر با آن آشنا نیستی، [این بخش از فصل 1](01-stats-ml-fundamentals.md#ngram) و [فصل 2](02-text-classification.md) را بخوان.

</div>

<!-- data-box: snappfood-comments,telco-churn -->

<div dir="rtl">

**داده‌ها.** دانلود و بررسی [SHA-256](12-glossary.md#term-sha-256) با یک دستور انجام می‌شود (اسکریپت‌ها خودشان هم در صورت نبودن داده آن را می‌گیرند). جزئیات هر مجموعه‌داده:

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

اگر دانلود خودکار جواب نداد (فیلتر، proxy، آفلاین)، فایل‌ها را با مرورگر از «Direct file URL» بگیر و دقیقاً در مسیر `data/<name>/` بگذار؛ بعد `uv run python code/get_data.py --verify` را اجرا کن تا هش فایل‌ها چک شود.

</div>

<!-- /data-box -->

<div dir="rtl">

<a id="sec-1"></a>

## چرا این فصل مهم است؟

وقتی مدل می‌گوید «احتمال ناراضی‌بودن این مشتری 0.7 است»، یک نفر در تیم محصول ممکن است از همین عدد برای تصمیم استفاده کند: «اگر بالای 0.3 بود، نظر را به پشتیبانی بفرست». این تصمیم فقط وقتی درست است که از بین همه‌ی نظرهایی که مدل به آن‌ها 0.7 داده، حدود 70 درصدشان واقعاً ناراضی باشند. به این خاصیت **[calibration](12-glossary.md#term-calibration)** (calibrated بودن) می‌گوییم: عدد خروجی با فراوانی واقعی می‌خواند.

دو چیز را از هم جدا کنیم، چون دائماً با هم قاطی می‌شوند:

- **Discrimination** (قدرت تفکیک): آیا مدل نظرهای ناراضی را بالاتر از نظرهای راضی رتبه می‌دهد؟ با `ROC-AUC` و `PR-AUC` سنجیده می‌شود.
- **Calibration:** آیا خودِ عدد درست است؟ با [Brier score](12-glossary.md#term-brier-score)، [log loss](12-glossary.md#term-log-loss) و نمودار reliability سنجیده می‌شود (هر سه را کمی پایین‌تر توضیح می‌دهیم).

یک مدل می‌تواند رتبه‌بندی عالی ولی عددهای غلط داشته باشد (مثلاً همه‌ی احتمال‌ها را بیش از حد بالا ببرد). برای «مرتب کردن صف پشتیبانی» رتبه‌بندی کافی است. برای «محاسبه‌ی سود مورد انتظار» یا «انتخاب آستانه از روی هزینه»، خودِ عددها باید درست باشند.

<a id="sec-2"></a>

## چند مفهوم کوتاه قبل از شروع

<a id="logistic-fn"></a>

### تابع logistic

مدل [logistic regression](12-glossary.md#term-logistic-regression) در دو قدم کار می‌کند. قدم اول: یک نمره‌ی خطی می‌سازد، یعنی جمع وزن‌دار [ویژگی](12-glossary.md#term-feature)‌ها (feature). مثلاً `z = 0.8*feature1 - 1.2*feature2 + 0.3`. این نمره هر عددی می‌تواند باشد. قدم دوم: تابع [sigmoid](12-glossary.md#term-sigmoid) نمره را به بازه‌ی 0 تا 1 می‌برد تا شبیه احتمال شود:

</div>

```text
p = 1 / (1 + exp(-z))

z = -4  ->  p = 0.018
z =  0  ->  p = 0.500
z = +2  ->  p = 0.881
```

<div dir="rtl">

پس `z` برابر صفر یعنی «پنجاه‌پنجاه»، `z` بزرگ و مثبت یعنی «تقریباً حتماً» و `z` بزرگ و منفی یعنی «تقریباً هرگز».

این مدل را با تابع زیان (loss function) به نام `log loss` آموزش می‌دهند. چون `log loss` هر بار مدل احتمالِ بیش‌ازحد مطمئن و غلط بدهد جریمه‌ی سنگینی می‌گیرد، بهترین راه برای کم کردن جریمه این است که مدل واقعاً احتمال صادقانه بگوید؛ برای همین خروجی‌اش معمولاً از قبل تقریباً calibrated است (مستندات [scikit-learn](12-glossary.md#term-scikit-learn) هم همین را می‌گوید). در مقابل، مدل‌هایی مثل SVM فقط می‌خواهند دو دسته را از هم جدا کنند و دنبال ساختن احتمال نیستند. حتی خود logistic regression هم با تنظیماتی مثل `class_weight` از calibrated بودن می‌افتد. `class_weight` یعنی وزن بیشتر دادن به نمونه‌های یک کلاس؛ پایین‌تر در کد می‌بینیم.

<a id="pr-at-threshold"></a>

### Precision و recall در یک threshold

مدل یک احتمال می‌دهد. برای تصمیم باید یک **آستانه** (threshold) انتخاب کنیم: «اگر `p >= threshold` بود، نظر را به پشتیبانی بفرست». آن‌وقت چهار حالت داریم:

| | واقعاً ناراضی | واقعاً راضی |
|---|---|---|
| فرستادیم | TP (درست مثبت) | [FP](12-glossary.md#term-false-positive) (مثبت کاذب) |
| نفرستادیم | FN (منفی کاذب) | TN (درست منفی) |

- [precision](12-glossary.md#term-precision) یعنی `TP / (TP + FP)`: از نظرهایی که فرستادیم، چند درصد واقعاً ناراضی بودند؟
- [recall](12-glossary.md#term-recall) یعنی `TP / (TP + FN)`: از همه‌ی نظرهای ناراضی، چند درصد را گرفتیم؟

مثال: فرض کن 100 نظر را به پشتیبانی فرستادیم و 60 تای آن‌ها واقعاً ناراضی بودند. پس precision برابر 0.6 است. در کل 80 نظر ناراضی وجود داشت و ما 60 تای آن‌ها را گرفتیم، پس recall برابر 0.75 است.

اگر `threshold` را بالاتر ببریم، نظرهای کمتری می‌فرستیم. آن‌هایی که می‌فرستیم مطمئن‌ترند (precision بیشتر)، ولی ناراضی‌های بیشتری را از دست می‌دهیم (recall کمتر). پایین بردن `threshold` برعکس است. هیچ `threshold` «درست» جهانی وجود ندارد؛ هزینه‌ها تعیینش می‌کنند.

<a id="calibration-scores"></a>

### امتیازهای calibration

- **Brier score:** [میانگین](12-glossary.md#term-mean) مربع خطا بین احتمال و نتیجه‌ی واقعی (0 یا 1)، یعنی `mean((p - y)^2)`. کمتر بهتر است. مثال محاسبه بعد از همین فهرست آمده است.
- **Log loss:** مثل Brier است، اما خطاهای «مطمئنِ غلط» را خیلی سخت‌تر جریمه می‌کند. اگر مدل با اطمینان 0.99 چیزی بگوید و اشتباه باشد، جریمه‌ی سنگین می‌گیرد. کمتر بهتر است.
- **نمودار reliability** ([reliability diagram](12-glossary.md#term-reliability-diagram)): احتمال‌ها را در چند [سطل](12-glossary.md#term-bucket) ([bin](12-glossary.md#term-bin)) می‌ریزیم. محور x میانگین احتمال پیش‌بینی‌شده در هر سطل و محور y سهم واقعی ناراضی‌ها در همان سطل است. مثلاً در سطلی که میانگین احتمال پیش‌بینی‌شده 0.3 است، باید حدود 30٪ نظرها واقعاً ناراضی باشند. مدل کامل روی خط 45 درجه می‌افتد. `strategy="quantile"` یعنی سطل‌ها تعداد نمونه‌ی برابر دارند، نه عرض برابر.
- **[ECE](12-glossary.md#term-ece)** (Expected Calibration Error): برای هر سطل `|سهم واقعی - میانگین پیش‌بینی|` را حساب می‌کنیم و با وزنِ سهم نمونه‌های آن سطل جمع می‌کنیم. مثلاً سطلی که میانگین پیش‌بینی‌اش 0.74 است ولی فقط 0.44 نظرهایش واقعاً ناراضی‌اند، خطای 0.30 دارد. ECE ساده است، اما به تعداد سطل‌ها و حجم داده حساس است؛ فقط یکی از ابزارهاست.
- **[ROC-AUC](12-glossary.md#term-pr-auc):** احتمال اینکه یک نظر ناراضیِ تصادفی نمره‌ی بالاتری از یک نظر راضیِ تصادفی بگیرد (0.5 یعنی شانسی، 1 یعنی کامل). **PR-AUC** (در scikit-learn: `average_precision_score`) خلاصه‌ی منحنی precision-recall است و وقتی کلاس مثبت کمیاب است آموزنده‌تر است.

</div>

![جریمه‌ی Brier و log loss بر حسب احتمالی که مدل به کلاس درست داده](figures/ch08_brier_logloss.png)

<div dir="rtl">

مثال برای Brier و log loss: مدل به نظری که واقعاً ناراضی است (`y = 1`) احتمال 0.9 داده و به نظری که واقعاً راضی است (`y = 0`) احتمال 0.2:

</div>

```text
Brier = ((0.9 - 1)² + (0.2 - 0)²) / 2 = (0.01 + 0.04) / 2 = 0.025
```

<div dir="rtl">

حالا مقایسه کن که یک خطای کوچک و یک خطای «مطمئنِ غلط» چقدر جریمه می‌شوند. برای یک نمونه، Brier برابر `(p - y)^2` است و log loss برابر منفیِ لگاریتم طبیعیِ احتمالی است که مدل به پاسخ درست داده:

</div>

```text
log loss = -mean( y * ln(p) + (1 - y) * ln(1 - p) )
```

<div dir="rtl">

برای `y = 1` فقط جمله‌ی `-ln(p)` می‌ماند و برای `y = 0` فقط `-ln(1 - p)`: همیشه منفیِ لگاریتمِ احتمالی که به پاسخ درست داده‌ایم. مثال:

</div>

```text
p = 0.9   , y = 1  ->  Brier = 0.01   , log loss = 0.105
p = 0.99  , y = 0  ->  Brier = 0.980  , log loss = 4.61
p = 0.9999, y = 0  ->  Brier = 0.9998 , log loss = 9.21   (Brier capped at 1; log loss doubles)
```

<div dir="rtl">

تفاوت دو معیار را با یک تشبیه ساده به خاطر بسپار: **Brier** مثل تیراندازی به هدف است (فقط فاصله‌ی تیر از هدف را مربع می‌کند و هرچقدر هم بد بزنی، جریمه‌اش حداکثر `1.0` است)، ولی **log loss** مثل جریمه‌ی «اعتمادبه‌نفسِ بی‌جا» است و سقفی ندارد: وقتی مدل با اطمینان `0.9999` اشتباه می‌کند، Brier تقریباً تکان نمی‌خورد (`0.98 -> 0.9998`) ولی log loss دو برابر می‌شود (`4.61 -> 9.21`) و هرچه به 1 نزدیک‌تر شوی به سمت بی‌نهایت می‌رود. فقط یک سقف فنی در کد وجود دارد: چون `ln(0)` بی‌نهایت است، `scikit-learn` احتمال را قبل از لگاریتم کمی از 0 و 1 فاصله می‌دهد (`eps` برای `float64` حدود `2.2e-16` است)، پس جریمه‌ی `p = 0` به‌جای بی‌نهایت یک عدد بسیار بزرگ (`-ln(2.2e-16) ≈ 36.04`) می‌شود.

#### ده نظر دست‌ساز: reliability، ECE و AUC با عدد

سه ابزار باقی‌مانده (reliability، ECE و AUC) را روی یک مثال کوچک می‌بینیم، تا هر قدم دیده شود. مدل به ده نظر این احتمال‌ها را داده و برچسب واقعی (1 یعنی ناراضی) این است:

</div>

```text
review     1    2    3    4    5    6    7    8    9    10
p (model)  0.1  0.1  0.2  0.3  0.4  0.5  0.6  0.8  0.9  0.9
y (truth)  0    0    0    1    0    1    0    1    1    0
```

<div dir="rtl">

Brier این ده نظر `0.218` است. پایه‌ی مقایسه مدلی است که همیشه نرخ کل ناراضی‌ها (`0.4`) را بگوید: برای 4 نظر ناراضی (`y=1`) خطا `0.6` و برای 6 نظر راضی (`y=0`) خطا `0.4` است، پس میانگین مربع خطا می‌شود `(4 × 0.6² + 6 × 0.4²) / 10 = 0.24`. مدل ما از این baseline کمی بهتر است.

**Reliability و ECE.** نظرها را بر حسب احتمال در سه سطل می‌گذاریم (4 و 3 و 3 نظر)، و در هر سطل میانگین پیش‌بینی را با سهم واقعی ناراضی‌ها مقایسه می‌کنیم:

</div>

```text
bin   reviews      mean predicted   actual unhappy share   gap
low   1,2,3,4      0.175            1/4 = 0.250            0.075
mid   5,6,7        0.500            1/3 = 0.333            0.167
high  8,9,10       0.867            2/3 = 0.667            0.200

ECE = 0.4 * 0.075 + 0.3 * 0.167 + 0.3 * 0.200 = 0.030 + 0.050 + 0.060 = 0.140
```

<div dir="rtl">

(وزن هر سطل سهم نظرهای آن است: 4 از 10، 3 از 10 و 3 از 10.) در نمودار reliability این سه نقطه `(0.175, 0.25)`، `(0.5, 0.33)` و `(0.87, 0.67)` هستند. دو نقطه‌ی بالایی زیر خط 45 درجه‌اند: مدل در احتمال‌های متوسط و بالا **بیش‌ازحد مطمئن** است (می‌گوید 0.87 ولی فقط دو سوم واقعاً ناراضی‌اند). ECE برابر 0.14 یعنی احتمال‌های مدل به‌طور متوسط 14 واحد درصد با واقعیت فاصله دارند. اگر تیم محصول به این 0.87 تکیه کند، سود مورد انتظار را بیش از حد خوش‌بینانه حساب می‌کند.

</div>

![نمودار reliability ده نظر دست‌ساز: سه سطل کم و متوسط و زیاد در برابر خط قطری، که دو سطل بالایی زیر خط‌اند و ECE برابر 0.14 است](figures/ch08_handmade_reliability.png)

![ده نظر در سه سطل می‌افتند و میانگین پیش‌بینی هر سطل با سهم واقعی ناراضی‌ها مقایسه می‌شود؛ دو سطل بالا زیر خط قطری‌اند و ECE برابر 0.14 است](figures/ch08_calibration_bins_anim.svg)

<div dir="rtl">

محدودیت: با فقط ده نظر هر عدد نویزی است و ECE به تعداد سطل‌ها حساس است (با 10 سطل جواب دیگری درمی‌آید). سطل‌های این مثال **هم‌تعدادند** (4 و 3 و 3 نظر)، چون با ده نظر سطل‌های هم‌عرض یا خالی می‌مانند یا یک نظر دارند. ولی تابع `ece()` در کد پایین ده سطل **هم‌عرض** می‌سازد (`0 تا 0.1`، `0.1 تا 0.2`، ...؛ `np.digitize` شماره‌ی سطل هر احتمال را برمی‌گرداند)، و جدول‌ها و نمودارهای reliability با `strategy="quantile"` هم‌تعداد کشیده شده‌اند. پس ECE و جدول reliability یک تعریف سطل ندارند و عددهایشان را مستقیم با هم مقایسه نکن. در این فصل با ده‌ها هزار نظر کار می‌کنیم و به ECE به‌تنهایی تکیه نمی‌کنیم، بلکه آن را کنار Brier و جدول reliability می‌خوانیم.

**ROC-AUC و PR-AUC.** ROC-AUC را از شمردن جفت‌ها می‌شود حساب کرد: همه‌ی جفت‌های (ناراضی، راضی) را بساز و ببین در چند جفت نمره‌ی ناراضی بالاتر است (مساوی نیم‌امتیاز). اینجا 4 ناراضی و 6 راضی داریم، یعنی 24 جفت:

</div>

```text
unhappy p = 0.3 beats 0.1, 0.1, 0.2                 -> 3
unhappy p = 0.5 beats 0.1, 0.1, 0.2, 0.4            -> 4
unhappy p = 0.8 beats 0.1, 0.1, 0.2, 0.4, 0.6       -> 5
unhappy p = 0.9 beats the same five, ties with 0.9  -> 5.5
ROC-AUC = (3 + 4 + 5 + 5.5) / 24 = 17.5 / 24 = 0.729
```

<div dir="rtl">

نکته‌ی مهم: AUC فقط **ترتیب** را می‌بیند. اگر همه‌ی احتمال‌ها را به توان 2 برسانیم (`0.9 → 0.81`، `0.1 → 0.01`)، ترتیب عوض نمی‌شود و AUC باز هم `0.729` است، ولی Brier از `0.218` به `0.237` بدتر می‌شود. یعنی AUC نمی‌تواند خراب شدن calibration را نشان بدهد؛ برای همین هر دو نوع معیار را جدا نگاه می‌کنیم. استفاده‌ی عملی: ROC-AUC برای «آیا ترتیب صف پشتیبانی خوب است؟» و Brier/ECE برای «آیا می‌شود به خود عدد تکیه کرد؟».

**PR-AUC** (در این مثال `average_precision_score = 0.585`) همان ایده را روی منحنی precision-recall می‌سنجد. تفاوتش در baseline است: مدل شانسی ROC-AUC برابر 0.5 دارد، ولی PR-AUC مدل شانسی برابر **سهم کلاس مثبت** است (اینجا 0.4). وقتی ناراضی‌ها کمیاب‌اند، مثلاً 2٪، مدل شانسی PR-AUC حدود 0.02 دارد و هر مقدار بالاتر واقعاً معنادار است؛ در همان حالت ROC-AUC ممکن است 0.9 نشان بدهد در حالی که تقریباً همه‌ی هشدارهایی که مدل می‌دهد اشتباه‌اند. پس هر وقت کلاس هدف کمیاب است، PR-AUC را کنار ROC-AUC بخوان.

<a id="calibration-methods"></a>

### سه روش calibration

هر سه یک **تابع تبدیل** ساده هستند که بعد از مدل می‌نشینند و نمره‌ی خام مدل را به یک احتمال «راست‌گوتر» تبدیل می‌کنند (مثل دماسنجی که 5 درجه خراب است و قبل از نشان‌دادن عدد، آن را تنظیم می‌کنیم). این تابع روی داده‌ای یاد گرفته می‌شود که مدل با آن آموزش ندیده است:

- `sigmoid` ([Platt scaling](12-glossary.md#term-platt)): یک منحنی نرم Sشکل با **دو** عدد (یک شیب برای کم‌وزیاد کردن ولومِ اعتماد، و یک جابه‌جایی برای بالا یا پایین بردن همه‌ی احتمال‌ها). با داده‌ی کم هم خوب کار می‌کند و رتبه‌بندی را عوض نمی‌کند.
- `isotonic` ([isotonic regression](12-glossary.md#term-isotonic)): به‌جای منحنی نرم، یک تابع **پله‌ای** صعودی می‌سازد که دقیقاً به داده‌ها بخورد. انعطاف‌پذیرتر است، ولی اگر داده کم باشد (زیر حدود 1000 نمونه طبق مستندات)، نویز و تصادف‌ها را حفظ ([overfit](12-glossary.md#term-overfitting)) می‌کند.
- `temperature` ([temperature scaling](12-glossary.md#term-temperature-scaling)): فقط **یک** عدد `T` دارد و نمره‌ها را بر `T` تقسیم می‌کند (مثل کم‌وزیاد کردن ولومِ اعتماد؛ `0.9` را به `0.78` می‌آورد ولی `0.5` سر جایش می‌ماند). بسیار ساده و کم‌ریسک است، اما چون جابه‌جایی ندارد، اگر دماسنج همه‌ی احتمال‌ها را به‌طور ثابت بالا برده باشد (مثلاً با `class_weight="balanced"`) نمی‌تواند اصلاحش کند. این نکته در نتیجه‌های پایین دیده می‌شود.

برای اینکه فرق این سه روش دیده شود، همان ده نظر دست‌ساز بالا را با هر سه calibrate می‌کنیم. (فقط برای نمایش: در کار واقعی نگاشت را روی یک بخش جدا از داده‌ی calibration یاد می‌گیریم، نه روی همان ده نظری که با آن ارزیابی می‌کنیم.) نمره‌ی مدل را `z = ln(p / (1 - p))` (معکوس sigmoid، همان log-odds) می‌گیریم:

</div>

```text
raw p            0.10  0.10  0.20  0.30  0.40  0.50  0.60  0.80  0.90  0.90   Brier 0.218
temperature      0.22  0.22  0.31  0.38  0.44  0.50  0.56  0.69  0.78  0.78   Brier 0.209  (T = 1.72)
sigmoid (Platt)  0.15  0.15  0.22  0.28  0.34  0.39  0.45  0.59  0.70  0.70   Brier 0.204  (p' = sigmoid(0.586 z - 0.428))
isotonic         0.00  0.00  0.00  0.50  0.50  0.50  0.50  0.67  0.67  0.67   Brier 0.167
```

<div dir="rtl">

- **temperature** با `T = 1.72` همه‌ی احتمال‌ها را به سمت 0.5 جمع می‌کند (0.9 می‌شود 0.78) و نقطه‌ی 0.5 را سر جایش نگه می‌دارد. درمان «بیش‌ازحد مطمئن بودن» است و فقط یک عدد دارد، پس تقریباً امکان overfit ندارد. اگر خطای مدل یک جابه‌جایی ثابت باشد (مثلاً همه‌ی احتمال‌ها 0.1 زیادند)، این روش نمی‌تواند آن را درست کند.
- **sigmoid** یک شیب (0.586) و یک جابه‌جایی (`-0.428`) دارد. اینجا هم شیب کم می‌کند و هم نقطه‌ی 0.5 را به 0.39 می‌آورد، که با نرخ ناراضی‌ها (0.4) جور است. دو پارامتر یعنی با چند صد نمونه هم قابل‌اعتماد است.
- **isotonic** پله می‌سازد. Brier درون‌نمونه‌ای‌اش از همه بهتر است (0.167)، ولی این دقیقاً علامت overfitting است: سه نظر اول را «صفر» کرده، یعنی ادعا می‌کند هرگز ناراضی نمی‌شوند. اگر چنین نظری ناراضی باشد، log loss عملاً بی‌نهایت می‌شود. isotonic وقتی خوب است که داده‌ی calibration بزرگ باشد (هزار نمونه به بالا) و رابطه‌ی خراب مدل غیرخطی باشد.

**قاعده‌ی سرانگشتی:** داده‌ی calibration کم (زیر چند صد): `temperature` یا `sigmoid`. چندکلاسه: `temperature`. داده‌ی زیاد و جدول reliability که شکل خمیده‌ی غیر sigmoid دارد: `isotonic`. در هر حالت، بعد از calibrate کردن دوباره جدول reliability را روی داده‌ی **جدا** بساز و Brier را مقایسه کن؛ اگر بهتر نشد، calibrate نکن.

</div>

![نمودار reliability یک مدل بیش‌ازحد مطمئن، پیش از calibration و بعد از sigmoid، temperature و isotonic](figures/ch08_reliability_methods.png)

<div dir="rtl">

400 پیش‌بینی ساختگی؛ ضریب بیش‌اطمینانی را بالا ببر تا نقطه‌ها از قطر جدا شوند، بعد calibrate را بزن.

</div>

<div class="lab" data-lab="reliability"></div>

<div dir="rtl">

فرض کن مدل از قبل fit شده است. در `scikit-learn` آن را در کلاس `FrozenEstimator` می‌پیچیم تا `fit` آن قفل و بی‌اثر شود، و بعد به کلاس `CalibratedClassifierCV` (مخفف Cross-Validation) می‌دهیم تا فقط نگاشت calibration را روی داده‌ی جدا یاد بگیرد. (قبلاً برای این کار `cv="prefit"` استفاده می‌شد.) جدا نگه‌داشتن داده‌ی calibration از داده‌ی آموزش با خودت است؛ کتابخانه آن را کنترل نمی‌کند.

دو نکته‌ی `CalibratedClassifierCV` که باید بدانی:

- **از کدام خروجی مدل یاد می‌گیرد؟** اگر مدل `decision_function` داشته باشد از همان استفاده می‌کند، وگرنه از `predict_proba`. پس برای `LogisticRegression` و `LinearSVC` نمره‌ی خام (`z`، قبل از sigmoid) را می‌گیرد و برای `RandomForestClassifier` که `decision_function` ندارد، احتمال را. برای `temperature` احتمال‌ها اول به نمره (`ln(p / (1 - p))`) برمی‌گردند و بعد بر `T` تقسیم می‌شوند.
- **`cv` با `FrozenEstimator` چه می‌کند؟** با `FrozenEstimator` مدل دیگر دوباره آموزش نمی‌بیند و `CalibratedClassifierCV` فقط یک نگاشت calibration روی کل داده‌ی `cal` یاد می‌گیرد (بدون `FrozenEstimator`، `cv=None` پنج fold می‌سازد و پنج مدل و پنج calibrator را میانگین می‌گیرد؛ تمرین 3 همین حالت است).

<a id="sec-3"></a>

## داده‌ی فارسی: نظرهای اسنپ‌فود

همان مجموعه‌داده‌ی فصل 6: حدود 1.29 میلیون نظر مشتری (2015 تا ژانویه‌ی 2025). این‌بار فقط به **متن نظر** و برچسبِ `feeling` نیاز داریم و شناسه‌ی مشتری را اصلاً لازم نداریم (ستون‌های شخصی خوانده نمی‌شوند). مجوز مجموعه طبق کارت آن Apache-2.0 است.

**کار ما:** از متن نظر پیش‌بینی کنیم مشتری **ناراضی** است یا نه. `y = 1` یعنی `feeling = SAD` و `y = 0` یعنی `HAPPY`؛ 1,893 ردیف `NOTHING` را کنار می‌گذاریم.

ویژگی‌ها [n-gramها](12-glossary.md#term-ngram)ی کاراکتری هستند: متن را به تکه‌های 2 تا 4 حرفی می‌شکنیم. مثلاً «عالی» داخل مرز کلمه به تکه‌هایی از جنس `_ع`، `عا`، `ال`، `لی`، `ی_`، `_عا`، `عال`، `الی` و `لی_` می‌شکند و تکه‌های 4 حرفی هم دارد (علامت `_` همان فاصله‌ی دو سر کلمه است). یک غلط املایی کوچک بیشتر تکه‌ها را دست‌نخورده می‌گذارد، پس مدل هنوز می‌تواند کلمه را بشناسد.

بعد با **[hashing](12-glossary.md#term-hash)** هر تکه را به یکی از `2**18` ستون می‌فرستیم (یعنی 2 به توان 18، حدود 262 هزار)، بدون ساختن [واژگان](12-glossary.md#term-vocabulary). یعنی شماره‌ی ستون را یک تابع هش از روی خودِ تکه می‌سازد. توضیح کامل در [فصل 2](02-text-classification.md).

**یک تله‌ی نشت (leak):** ستون `rating` (ستاره از 0 تا 10) تقریباً [برچسب](12-glossary.md#term-label) را تعیین می‌کند. در خروجی پایین یک جدول تقاطعی هست: ستاره‌ی 2 و 4 همیشه `SAD` و ستاره‌ی 6 به بالا همیشه `HAPPY` است. اگر `rating` را به‌عنوان ویژگی بدهیم، دقتی «فوق‌العاده» می‌گیریم که در عمل بی‌ارزش است. دلیلش این است که ستاره تقریباً خودِ برچسب است، و ما می‌خواهیم برچسب را از روی متن حدس بزنیم. مثل این است که در امتحان پاسخ‌نامه را کنار سؤال بگذارند. [نشت داده](01-stats-ml-fundamentals.md#leakage) یعنی همین: ویژگی‌ای که در زمان پیش‌بینی در دسترس نیست یا معادل پاسخ است. پس فقط متن را به مدل می‌دهیم.

ستاره‌ی `0` حالت ویژه‌ای است: فقط حدود 5.5٪ ردیف‌هاست، هر دو برچسب را دارد و تقریباً فقط تا 2021 دیده می‌شود (حدود 84٪ آن‌ها در 2016 تا 2019 و فقط 7 ردیف در 2023). فرضیه‌ی ما این است که این ستاره یعنی «ثبت نشده»، ولی داده این را تأیید نمی‌کند.

**تقسیم زمانی، به سه بخش:** مدل را روی 2021 و 2022 آموزش می‌دهیم، [calibrator](12-glossary.md#term-calibrator) (نگاشت calibration) را روی 2023 می‌سازیم و فقط روی 2024 تا ژانویه‌ی 2025 گزارش می‌دهیم. چون آینده را باید با گذشته پیش‌بینی کنیم، تقسیم تصادفی غلط است ([فصل 1](01-stats-ml-fundamentals.md#temporal-split)). برای سرعت، از هر بخش یک نمونه‌ی تصادفی با [seed](12-glossary.md#term-seed) ثابت برمی‌داریم: 150,000 و 50,000 و 100,000 ردیف.

> **یادآوری: train، calibration، test و split زمانی در این فصل**
>
> **چیست؟** داده را به سه بخش جدا می‌کنیم. مدل را روی بخش اول می‌سازیم. نگاشت calibration (قاعده‌ای که احتمال خام مدل را به احتمالی صادق‌تر تبدیل می‌کند) را روی بخش دوم می‌سازیم. نمره‌ی نهایی را فقط روی بخش سوم می‌گیریم. چون نظرها زمان دارند، بخش‌ها به ترتیب زمان‌اند.
>
> **چرا اینجا؟** مدل روی داده‌ای که با آن آموزش دیده معمولاً مطمئن‌تر از واقعیت است (مثل دانش‌آموزی که سؤال‌های تمرین را حفظ کرده). اگر نگاشت را هم روی همان داده یاد بگیریم، به خوش‌بینی مدل عادت می‌کند و گزارش نهایی خوش‌بینانه می‌شود. تله‌ی رایج: تقسیم تصادفی. سهم نظرهای ناراضی در سال‌ها تغییر می‌کند (0.314 در 2019 و 0.162 در 2022)، و تقسیم تصادفی آینده را در آموزش می‌گذارد.
>
> **چطور؟** همان سه بخش بالا، با شمارشان: train از 2021 تا 2022 با 150,000 ردیف (سهم ناراضی 0.181)، cal برای 2023 با 50,000 ردیف (0.183) و test از 2024 تا ژانویه‌ی 2025 با 100,000 ردیف (0.175). تکیه‌ی ما بر test است، چون مدل و نگاشت هیچ‌کدام آن را ندیده‌اند.
>
> برای جزئیات بیشتر: [فصل 1، train / validation / test](01-stats-ml-fundamentals.md#train-val-test) و [split زمانی](01-stats-ml-fundamentals.md#temporal-split)
>
> **خودآزمایی:** چرا calibrator را روی 2023 می‌سازیم و نه روی همان 2021 و 2022 که مدل با آن‌ها آموزش دیده است؟

<details>
<summary dir="rtl">جواب</summary>

<div dir="rtl">

چون نگاشت باید روی داده‌ای یاد گرفته شود که مدل ندیده است. روی داده‌ی آموزش، مدل ممکن است بیش از حد مطمئن باشد و نگاشت اشتباه یاد بگیرد. داده‌ی 2023 هم بعد از آموزش است، پس به ترتیب زمان هم درست است.

</div>

</details>

**[نرمال‌سازی](12-glossary.md#term-normalization) متن:** `ي` و `ك` عربی را به `ی` و `ک` فارسی تبدیل می‌کنیم؛ [نیم‌فاصله](12-glossary.md#term-zwnj) و علامت‌های جهت را به فاصله؛ و رقم‌های فارسی و عربی را به رقم‌های [ASCII](12-glossary.md#term-ascii). جزئیات و اثر اندازه‌گیری‌شده‌ی آن در [فصل 2](02-text-classification.md) آمده است.

<a id="sec-4"></a>

## کد 1: داده، مدل‌ها و روش‌های calibration

سه [مدل خطی](12-glossary.md#term-linear-model) با همان ویژگی‌ها مقایسه می‌کنیم:

1. `logistic`: `LogisticRegression` معمولی؛
2. `logistic balanced`: همان، با `class_weight="balanced"`. این راه رایج برای مقابله با کم‌بودن کلاس مثبت است (اینجا 18٪ ناراضی): وزن نمونه‌های کلاس کمیاب را بیشتر می‌کند؛
3. `linear SVM` (`LinearSVC`، ماشین بردار پشتیبان خطی): سریع و دقیق، ولی **احتمال ندارد** و فقط یک نمره می‌دهد.

برای هر مدل، سه روش calibration را روی بخش 2023 فیت می‌کنیم و روی بخش آخر می‌سنجیم. یک «مدل ثابت» (همیشه نرخ ناراضی‌ها در آموزش) هم می‌گذاریم تا بدانیم «هیچ‌چیز نفهمیدن» چه عددی می‌دهد.

در کد، `C` قدرت [regularization](12-glossary.md#term-regularization) است (`C` بزرگ‌تر یعنی مدل آزادتر؛ [فصل 2](02-text-classification.md)) و `max_iter` سقف تعداد گام‌های یادگیری است. اولین اجرا چند دقیقه طول می‌کشد: فایل 476 مگابایتی خوانده می‌شود و یک نسخه‌ی کوچک (cache) کنارش ذخیره می‌شود که اجرای بعدی از آن می‌خواند. فایل کمکی `snapp_common.py` فقط همین خواندن و cache را انجام می‌دهد.

</div>

```python
"""Chapter 08 - data for the Persian review classifier (SnappFood): load, clean, time-ordered split.

Label: y = 1 when the platform's `feeling` is SAD (an unhappy customer), 0 when it is HAPPY.
We never use `rating` as a feature: in this data it decides the label almost completely, so it
would be a leak (the chapter shows the table).
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import snapp_common  # noqa: E402
from common import SEED  # noqa: E402

TRAIN_RANGE = ("2021-01-01", "2022-12-31")
CAL_RANGE = ("2023-01-01", "2023-12-31")
TEST_RANGE = ("2024-01-01", "2025-01-31")
SAMPLE = {"train": 150_000, "cal": 50_000, "test": 100_000}  # random rows per slice (seed 42)

_SPACE = re.compile(r"\s+")
_TABLE = str.maketrans({"ي": "ی", "ك": "ک", "‌": " ", "‏": " ", "‎": " ",
                        "۰": "0", "۱": "1", "۲": "2", "۳": "3", "۴": "4",
                        "۵": "5", "۶": "6", "۷": "7", "۸": "8", "۹": "9",
                        "٠": "0", "١": "1", "٢": "2", "٣": "3", "٤": "4",
                        "٥": "5", "٦": "6", "٧": "7", "٨": "8", "٩": "9"})


def normalize(text: str) -> str:
    """Arabic ي/ك -> Persian ی/ک, ZWNJ -> space, Persian/Arabic digits -> ASCII, collapse spaces."""
    return _SPACE.sub(" ", text.translate(_TABLE)).strip()


def load_labeled() -> pd.DataFrame:
    """HAPPY/SAD reviews with a text, sorted by time. Columns: created, text, rating, y."""
    df = snapp_common.load_reviews(with_text=True)
    df = df[df["feeling"].isin(["HAPPY", "SAD"]) & df["text"].notna() & df["created"].notna()].copy()
    df["text"] = df["text"].astype(str).map(normalize)
    df = df[df["text"].str.len() > 0]
    df["y"] = (df["feeling"] == "SAD").astype("int8")
    return df[["created", "text", "rating", "y"]].sort_values("created").reset_index(drop=True)


def time_split(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Three time-ordered slices: fit on the oldest, calibrate on the next, test on the newest."""
    out = {}
    for name, (lo, hi) in {"train": TRAIN_RANGE, "cal": CAL_RANGE, "test": TEST_RANGE}.items():
        part = df[(df.created >= lo) & (df.created < pd.Timestamp(hi) + pd.Timedelta(days=1))]
        out[name] = part.sample(n=min(SAMPLE[name], len(part)), random_state=SEED).sort_values("created")
    return out
```

```python
"""Chapter 08 - are the probabilities of a Persian text classifier trustworthy? (SnappFood)

Task: predict "unhappy customer" (feeling SAD) from the comment text. Train on 2021-2022,
calibrate on 2023, test on 2024-2025. Run: uv run python code/ch08_snapp_calibration.py
Dataset: SnappFood comments (Apache-2.0 per the dataset card), see the data box in the chapter.
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.calibration import CalibratedClassifierCV, calibration_curve
from sklearn.feature_extraction.text import HashingVectorizer
from sklearn.frozen import FrozenEstimator
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, log_loss, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.svm import LinearSVC

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ch08_snapp_data import load_labeled, time_split  # noqa: E402
from common import ROOT  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")

df = load_labeled()
print(f"labeled reviews (HAPPY/SAD with text): {len(df):,}")
print("\nrating vs label (why rating must not be a feature):")
print(pd.crosstab(df.rating.round().astype(int), df.y.map({0: "HAPPY", 1: "SAD"})).to_string())
print("\nunhappy share by year:")
print(df.groupby(df.created.dt.year).y.agg(["mean", "size"]).round(3).T.to_string())

parts = time_split(df)
for name, part in parts.items():
    print(f"{name:<5} {part.created.min().date()} .. {part.created.max().date()}  "
          f"n={len(part):,}  unhappy share={part.y.mean():.3f}")
X = {k: v.text.to_numpy() for k, v in parts.items()}
y = {k: v.y.to_numpy() for k, v in parts.items()}


def make(clf):
    """Hashed character n-grams (2-4 inside word boundaries) + a linear model. No vocabulary
    to store, and a misspelling still shares most of its n-grams with the right spelling."""
    return make_pipeline(
        HashingVectorizer(analyzer="char_wb", ngram_range=(2, 4), n_features=2**18,
                          alternate_sign=False, norm="l2"),
        clf,
    )


models = {
    "logistic": make(LogisticRegression(C=3.0, max_iter=300)),
    # class_weight="balanced" is the usual cure for imbalance, but it inflates probabilities
    "logistic balanced": make(LogisticRegression(C=3.0, max_iter=300, class_weight="balanced")),
    # a linear SVM is fast and accurate, but it has no probabilities at all (only a score)
    "linear SVM": make(LinearSVC(C=0.3)),
}
for m in models.values():
    m.fit(X["train"], y["train"])


def ece(y_true, p, n_bins: int = 10) -> float:
    """Expected Calibration Error: weighted mean |observed rate - mean prediction| per bin."""
    idx = np.clip(np.digitize(p, np.linspace(0, 1, n_bins + 1)[1:-1]), 0, n_bins - 1)
    return float(sum((idx == b).mean() * abs(y_true[idx == b].mean() - p[idx == b].mean())
                     for b in range(n_bins) if (idx == b).any()))


def report(name: str, p: np.ndarray) -> None:
    yt = y["test"]
    print(f"{name:<30} brier={brier_score_loss(yt, p):.4f} logloss={log_loss(yt, p):.4f} "
          f"ece={ece(yt, p):.4f} roc_auc={roc_auc_score(yt, p):.4f} pr_auc={average_precision_score(yt, p):.4f} "
          f"mean p={p.mean():.3f}")


print(f"\nreal unhappy share on test: {y['test'].mean():.3f}")
base = np.full(len(y["test"]), y["train"].mean())
print(f"{'constant (train base rate)':<30} brier={brier_score_loss(y['test'], base):.4f} "
      f"logloss={log_loss(y['test'], base):.4f}")

probs: dict[str, np.ndarray] = {}
for mname, model in models.items():
    print(f"\n== {mname} ==")
    if hasattr(model, "predict_proba"):
        probs[f"{mname} raw"] = model.predict_proba(X["test"])[:, 1]
        report(f"{mname} raw", probs[f"{mname} raw"])
    else:
        print("(no predict_proba: only a score, so no raw probability metrics)")
    for method in ["sigmoid", "isotonic", "temperature"]:
        cal = CalibratedClassifierCV(FrozenEstimator(model), method=method)
        # y is a numpy array on purpose: with a pandas Series whose index does not start
        # at 0, method="temperature" fails with KeyError: 0 (seen in scikit-learn 1.9.1).
        cal.fit(X["cal"], y["cal"])
        probs[f"{mname} + {method}"] = cal.predict_proba(X["test"])[:, 1]
        report(f"{mname} + {method}", probs[f"{mname} + {method}"])

# Reliability tables: 8 equal-count bins, before and after calibrating the "balanced" model.
for key in ["logistic balanced raw", "logistic balanced + isotonic"]:
    frac, mean_pred = calibration_curve(y["test"], probs[key], n_bins=8, strategy="quantile")
    print(f"\n{key}, 8 equal-count bins on test: mean predicted -> observed unhappy share")
    for mp, fp in zip(mean_pred, frac):
        print(f"  {mp:.3f} -> {fp:.3f}")

fig, axes = plt.subplots(1, 2, figsize=(11, 4.6), sharey=True)
styles = [
    ("#0f766e", "-", 2.8, 6),
    ("#e76f51", "--", 2.2, 5),
    ("#4f46e5", ":", 2.0, 4),
]
panels = [
    ("logistic: raw vs balanced vs isotonic", ["logistic raw", "logistic balanced raw", "logistic balanced + isotonic"]),
    ("linear SVM: three calibration methods (nearly overlapping)", ["linear SVM + sigmoid", "linear SVM + isotonic", "linear SVM + temperature"]),
]
for ax, (title, keys) in zip(axes, panels):
    ax.plot([0, 1], [0, 1], color="#6b7280", ls="--", lw=1.2, label="perfect")
    for name, (color, ls, lw, ms) in zip(keys, styles):
        f, m = calibration_curve(y["test"], probs[name], n_bins=10, strategy="quantile")
        ax.plot(m, f, color=color, ls=ls, lw=lw, marker="o", ms=ms, label=name)
    ax.set_title(title, fontsize=10)
    ax.set_xlabel("mean predicted probability")
    ax.legend(loc="upper left", fontsize=8)
axes[0].set_ylabel("observed unhappy share")
fig.suptitle("SnappFood test reliability curves (10 equal-count bins)", fontsize=11)
fig.tight_layout()
(ROOT / "figures").mkdir(exist_ok=True)
fig.savefig(ROOT / "figures" / "ch08_snapp_reliability.png", dpi=110, bbox_inches="tight")
print("saved figures/ch08_snapp_reliability.png")
```

<div dir="rtl">

خروجی واقعی:

</div>

```text
labeled reviews (HAPPY/SAD with text): 1,248,227

rating vs label (why rating must not be a feature):
y        HAPPY     SAD
rating                
0        46742   22434
2            0  148622
4            0   69870
6       133530       0
8       153207       0
10      673822       0

unhappy share by year:
created     2016      2017       2018       2019       2020       2021        2022        2023        2024      2025
mean       0.171     0.265      0.317      0.314      0.258       0.21       0.162       0.182       0.177     0.144
size     766.000  6205.000  23486.000  55470.000  69594.000  163678.00  243674.000  286952.000  390340.000  8062.000
train 2021-01-01 .. 2022-12-31  n=150,000  unhappy share=0.181
cal   2023-01-01 .. 2023-12-31  n=50,000  unhappy share=0.183
test  2024-01-01 .. 2025-01-08  n=100,000  unhappy share=0.175

real unhappy share on test: 0.175
constant (train base rate)     brier=0.1446 logloss=0.4644

== logistic ==
logistic raw                   brier=0.0669 logloss=0.2096 ece=0.0068 roc_auc=0.9511 pr_auc=0.7988 mean p=0.174
logistic + sigmoid             brier=0.0669 logloss=0.2095 ece=0.0071 roc_auc=0.9511 pr_auc=0.7988 mean p=0.173
logistic + isotonic            brier=0.0668 logloss=0.2097 ece=0.0028 roc_auc=0.9510 pr_auc=0.7921 mean p=0.173
logistic + temperature         brier=0.0669 logloss=0.2096 ece=0.0074 roc_auc=0.9511 pr_auc=0.7988 mean p=0.172

== logistic balanced ==
logistic balanced raw          brier=0.0912 logloss=0.2824 ece=0.1019 roc_auc=0.9514 pr_auc=0.7914 mean p=0.277
logistic balanced + sigmoid    brier=0.0673 logloss=0.2096 ece=0.0094 roc_auc=0.9514 pr_auc=0.7914 mean p=0.173
logistic balanced + isotonic   brier=0.0672 logloss=0.2093 ece=0.0039 roc_auc=0.9513 pr_auc=0.7839 mean p=0.173
logistic balanced + temperature brier=0.0895 logloss=0.2774 ece=0.1054 roc_auc=0.9514 pr_auc=0.7914 mean p=0.281

== linear SVM ==
(no predict_proba: only a score, so no raw probability metrics)
linear SVM + sigmoid           brier=0.0664 logloss=0.2093 ece=0.0108 roc_auc=0.9517 pr_auc=0.8034 mean p=0.173
linear SVM + isotonic          brier=0.0661 logloss=0.2085 ece=0.0038 roc_auc=0.9516 pr_auc=0.7957 mean p=0.173
linear SVM + temperature       brier=0.0664 logloss=0.2094 ece=0.0114 roc_auc=0.9517 pr_auc=0.8034 mean p=0.171

logistic balanced raw, 8 equal-count bins on test: mean predicted -> observed unhappy share
  0.000 -> 0.000
  0.001 -> 0.000
  0.005 -> 0.001
  0.024 -> 0.003
  0.107 -> 0.019
  0.393 -> 0.152
  0.743 -> 0.436
  0.945 -> 0.792

logistic balanced + isotonic, 8 equal-count bins on test: mean predicted -> observed unhappy share
  0.000 -> 0.000
  0.001 -> 0.000
  0.001 -> 0.001
  0.001 -> 0.005
  0.018 -> 0.022
  0.144 -> 0.156
  0.437 -> 0.440
  0.791 -> 0.795
saved figures/ch08_snapp_reliability.png
```

![نمودار reliability مدل‌های مختلف روی داده‌ی test سال 2024 اسنپ‌فود](figures/ch08_snapp_reliability.png)

<div dir="rtl">

نمودار را این‌طور بخوان: هر نقطه یک سطل است؛ هرچه منحنی به خط چین «perfect» نزدیک‌تر باشد، مدل صادق‌تر است، و منحنی **زیر** خط یعنی مدل بیش‌ازحد ادعا می‌کند. در نمودار چپ، `logistic` و `logistic balanced + isotonic` روی خط‌اند و `logistic balanced raw` زیر آن؛ در نمودار راست سه روش calibration برای SVM تقریباً روی هم و نزدیک خط‌اند (یعنی هر سه کار می‌کنند).

> **یادآوری: baseline و accuracy در این فصل**
>
> **چیست؟** baseline مدلی بسیار ساده برای مقایسه است. اینجا مدلی است که برای هر نظر همان نرخ ناراضی‌های train، یعنی 0.181، را به‌عنوان احتمال می‌دهد. **accuracy** سهم پیش‌بینی‌های درست است. **Brier** میانگین مربعِ فاصله‌ی احتمال پیش‌بینی‌شده تا جواب واقعی (0 یا 1) است و هرچه کمتر باشد بهتر است.
>
> **چرا اینجا؟** فقط حدود 17.5٪ نظرها ناراضی‌اند. مدلی که همیشه «راضی» بگوید روی test دقت `1 - 0.175 = 0.825` می‌گیرد و هیچ ناراضی‌ای را پیدا نمی‌کند. پس accuracy این‌جا فریبنده است و به baseline برای احتمال‌ها نیاز داریم. تله‌ی رایج: فکر کنیم 0.825 دقت یعنی مدل خوب است.
>
> **چطور؟** Brier مدل ثابت را حساب می‌کنیم. 17.5٪ نظرها ناراضی‌اند (جواب 1، فاصله‌ی `1 - 0.181`) و 82.5٪ راضی (جواب 0، فاصله‌ی `0.181`): `0.175 × (1 - 0.181)^2 + 0.825 × 0.181^2 ≈ 0.1174 + 0.0270 = 0.144`. اسکریپت `0.1446` چاپ کرده است؛ تفاوت کوچک از گردکردن 0.175 است. logistic معمولی `0.0669` می‌گیرد، یعنی کمتر از نصف خطای baseline (`0.0669 / 0.1446 ≈ 0.46`).
>
> برای جزئیات بیشتر: [فصل 1، baseline](01-stats-ml-fundamentals.md#baseline) و [accuracy](01-stats-ml-fundamentals.md#accuracy)
>
> **خودآزمایی:** مدلی که همیشه «راضی» می‌گوید دقت 0.825 دارد. چرا برای این فصل بی‌ارزش است؟

<details>
<summary dir="rtl">جواب</summary>

<div dir="rtl">

چون هیچ نظر ناراضی‌ای را نمی‌گیرد و احتمالی هم که نمی‌دهد. این فصل دنبال احتمال‌های صادق است، و چنین مدلی هیچ اطلاعاتی درباره‌ی نظرهای ناراضی نمی‌دهد.

</div>

</details>

### این اعداد چه می‌گویند؟

1. **داده تغییر می‌کند.** سهم نظرهای ناراضی از 0.31 در 2018 و 2019 به 0.16 در 2022 رسید و بعد دوباره حدود 0.18 شد. بخش‌های ما 0.181 (آموزش)، 0.183 (calibration) و 0.175 (تست) هستند؛ یعنی از آموزش تا تست تغییر کوچک است.
2. **مبنا:** مدل ثابت `brier = 0.1446` می‌گیرد. مدلی که از این بهتر نباشد بی‌فایده است. هر سه مدل ما بسیار بهترند.
3. **logistic معمولی از قبل calibrated است.** `brier = 0.0669` و `ece = 0.0068` و میانگین احتمال 0.174 است، که با نرخ واقعی 0.175 می‌خواند. هر سه روش calibration تقریباً هیچ‌چیز را عوض نمی‌کنند (`brier` بین 0.0668 و 0.0669). به همین دلیل لازم نیست مدلی را که از قبل calibrated است دوباره calibrate کنی؛ فقط داده‌ی calibration را مصرف می‌کند.
4. **`class_weight="balanced"` احتمال‌ها را خراب می‌کند و calibration درستشان می‌کند.** رتبه‌بندی همان است (`roc_auc = 0.9514`)، ولی `brier` از 0.0669 به 0.0912 و `ece` از 0.0068 به 0.1019 رفت و میانگین احتمال 0.277 شد، یعنی حدود 1.6 برابرِ نرخ واقعی. جدول reliability همین را نشان می‌دهد: وقتی مدل «0.743» می‌گوید، فقط 0.436 ناراضی‌اند. بعد از `sigmoid` یا `isotonic`، `brier` به 0.0673 و 0.0672 برمی‌گردد و میانگین احتمال به 0.173.
5. **`temperature` اینجا کمکی نمی‌کند** (`brier = 0.0895`، `ece = 0.1054`). دلیلش در توضیح روش‌ها بود: `class_weight` یک جابه‌جایی ثابت در نمره می‌اندازد و `temperature` فقط می‌تواند نمره را مقیاس کند، نه جابه‌جا. `sigmoid` هر دو را دارد.
6. **مدل SVM بعد از calibration بهترین `brier` را دارد** (`0.0661` با isotonic و `0.0664` با sigmoid) و بهترین `pr_auc` (0.8034) را. نکته: برای مدلی که احتمال ندارد، calibration تنها راه گرفتن احتمال است.
7. **`isotonic` در این جدول همیشه `ece` را بهتر کرده، ولی `pr_auc` را کمی پایین آورده** (مثلاً از 0.7988 به 0.7921 برای logistic). دلیل محتمل: تابع پله‌ای به چند نمونه‌ی مختلف دقیقاً یک احتمال می‌دهد («تساوی» می‌سازد) و رتبه‌بندی ریز بینشان را از بین می‌برد. اما در `sigmoid` و `temperature` اگر نمره‌ی نظر الف از ب بیشتر باشد، احتمال جدید الف هم حتماً از ب بیشتر می‌ماند؛ پس ترتیب (رتبه‌بندی) اصلاً عوض نمی‌شود.

> **نکته‌ی نسخه:** در scikit-learn 1.9.1، `method="temperature"` اگر `y` یک `pandas.Series` با index غیرِ شروع‌شونده از صفر باشد، با `KeyError: 0` شکست می‌خورد (چون داخلش `y[0]` می‌زند). ما `y` را [آرایه](12-glossary.md#term-array)‌ی [numpy](12-glossary.md#term-numpy) می‌دهیم. این رفتار ممکن است در نسخه‌های بعدی رفع شود. همین مشکل در کد Telco هم هست (برچسب‌ها بعد از تقسیم تصادفی index مخلوط دارند)، برای همین آنجا `y_cal.to_numpy()` می‌دهیم. یک تله‌ی مشابه: اگر `y` آرایه‌ای با `dtype=object` باشد (مثلاً بعد از ساخته شدن از لیست مخلوط)، `CalibratedClassifierCV` خطای «نوع برچسب ناشناخته» می‌دهد. `y` را قبل از fit به `int` تبدیل کن.

<a id="cost-threshold-shadow"></a>

## کد 2: threshold از روی هزینه، shadow mode و پایش در زمان

حالا فرض کن هر نظری که مدل علامت بزند به یک کارشناس پشتیبانی می‌رود. اعداد زیر **ساختگی** هستند، فقط برای دیدن حساب:

- خواندن یک نظر توسط کارشناس 1 واحد هزینه دارد.
- رسیدن به‌موقع به یک مشتری ناراضی (عذرخواهی، بازپرداخت، نگه‌داشتن مشتری) 8 واحد ارزش دارد.
- پس سود خالص هر `TP` برابر `8 - 1 = 7` و زیان هر `FP` برابر `1` است. (در این حساب همه‌چیز را نسبت به «هیچ کاری نکردن» می‌سنجیم: نفرستادن نظر یعنی `FN` و `TN` نه سودی اضافه می‌کنند و نه هزینه‌ای؛ هر دو صفر حساب می‌شوند.)

حالا حساب می‌کنیم کدام آستانه بیشترین سود را می‌دهد. فرض کن 100 نظر داریم که مدل برای هرکدام احتمال `0.20` داده (یعنی حدود 20 ناراضی و 80 راضی). اگر هر 100 تا را بفرستیم: `20 × 7 = +140` سود و `80 × 1 = -80` ضرر می‌گیریم، یعنی `+60` سود خالص. به‌طور متوسط برای هر نظر با احتمال `p`:

</div>

```text
expected profit = 7 * p - 1 * (1 - p)
```

<div dir="rtl">

یعنی اگر نظر واقعاً ناراضی باشد (با احتمال `p`) 7 واحد سود می‌کنیم، و اگر راضی باشد (با احتمال `1 - p`) 1 واحد زیان. این سود وقتی مثبت است که:

</div>

```text
7p > 1 - p   ->   8p > 1   ->   p > 1/8 = 0.125
```

<div dir="rtl">

پس آستانه‌ی بهینه‌ی **نظری** 0.125 است.

هزینه‌ها را عوض کن. با `C_FN = 7` و `C_FP = 1` آستانه‌ی بهینه‌ی نمایش‌داده‌شده 0.13 است (همان 0.125 گردشده).

</div>

<div class="lab" data-lab="cost-threshold"></div>

<div dir="rtl">

`TunedThresholdClassifierCV` کلاسی در scikit-learn است که آستانه را برای بیشینه‌کردن یک معیار تنظیم می‌کند. این کلاس همین عدد را به‌صورت تجربی پیدا می‌کند: 200 آستانه‌ی کاندید (`thresholds=200`) را امتحان می‌کند و آستانه‌ای را برمی‌دارد که معیار ما را بیشتر کند. معیار ما `make_scorer(profit)` است: `make_scorer` تابع سود خودمان را به قالبی تبدیل می‌کند که scikit-learn می‌شناسد. چون مدل از قبل fit شده، `cv="prefit"` و `refit=False` می‌دهیم و آستانه را روی بخش calibration تنظیم می‌کنیم، نه روی تست. (برای `CalibratedClassifierCV` در بالا از `FrozenEstimator` استفاده کردیم، چون آن کلاس دیگر `cv="prefit"` را توصیه نمی‌کند؛ `TunedThresholdClassifierCV` همچنان همین گزینه را دارد.)

**Shadow mode:** سیاست جدید ([challenger](12-glossary.md#term-champion-challenger)، «رقیب») روی ترافیک واقعی اجرا می‌شود و تصمیمش فقط **ثبت** می‌شود. تصمیم‌گیر واقعی هنوز سیاست فعلی (champion، «قهرمان») است. وقتی نتیجه‌ها مشخص شد، بازپخش می‌کنیم: «اگر challenger تصمیم می‌گرفت چه می‌شد؟». اینجا با داده‌ی تست شبیه‌سازی می‌کنیم: champion همان آستانه‌ی 0.5 است و challenger آستانه‌ی تنظیم‌شده.

برای اینکه بفهمیم تفاوت شانسی نیست، از **paired [bootstrap](12-glossary.md#term-bootstrap)** استفاده می‌کنیم:

1. تفاوت سود هر نظر را بین دو سیاست حساب می‌کنیم.
2. بارها از این تفاوت‌ها با جایگزینی نمونه می‌گیریم و جمع هر نمونه را به‌دست می‌آوریم.
3. از این جمع‌ها بازه‌ی 95٪ می‌سازیم.

اگر کران پایین بازه بالای صفر باشد، challenger را جایگزین می‌کنیم.

آخر کد، دو بررسی دیگر هست: **calibration در طول زمان** (آیا مدل در هر فصل هنوز صادق است؟) و **تحلیل خطا بر اساس ستاره**.

</div>

```python
"""Chapter 08 - a threshold chosen for a business cost, a shadow-mode replay, and calibration over time.

Story: every review the model flags is routed to a support agent. Run:
  uv run python code/ch08_snapp_threshold.py
The costs below are INVENTED to make the arithmetic visible; use your own numbers in real life.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import HashingVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, confusion_matrix, make_scorer, precision_score, recall_score
from sklearn.model_selection import TunedThresholdClassifierCV
from sklearn.pipeline import make_pipeline

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ch08_snapp_data import load_labeled, time_split  # noqa: E402
from common import SEED  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")

parts = time_split(load_labeled())
train, cal, test = parts["train"], parts["cal"], parts["test"]
model = make_pipeline(
    HashingVectorizer(analyzer="char_wb", ngram_range=(2, 4), n_features=2**18,
                      alternate_sign=False, norm="l2"),
    LogisticRegression(C=3.0, max_iter=300),
).fit(train.text.to_numpy(), train.y.to_numpy())

# --- Business numbers (invented, explicit) ----------------------------------------------
ROUTE_COST = 1.0     # one support agent reads one routed review
SAVE_VALUE = 8.0     # value of reaching an unhappy customer in time (refund, apology, retention)
GAIN_TP = SAVE_VALUE - ROUTE_COST  # routed and really unhappy: +7
LOSS_FP = ROUTE_COST               # routed but happy: -1 (wasted agent time)
print(f"gain per caught unhappy review = {GAIN_TP:.0f}, loss per wasted routing = {LOSS_FP:.0f}")
print(f"theoretical threshold p* = LOSS_FP / (LOSS_FP + GAIN_TP) = {LOSS_FP / (LOSS_FP + GAIN_TP):.3f}")


def profit(y_true, y_pred) -> float:
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()
    return float(tp * GAIN_TP - fp * LOSS_FP)


# The model is fitted already (on train). We tune the threshold on the calibration slice only.
# cv="prefit" skips cross-validation; refit=False is required together with it.
tuned = TunedThresholdClassifierCV(
    model, scoring=make_scorer(profit), cv="prefit", refit=False, thresholds=200,
).fit(cal.text.to_numpy(), cal.y.to_numpy())
thr = float(tuned.best_threshold_)
print(f"tuned threshold on the calibration slice: {thr:.3f}")

x_te, y_te = test.text.to_numpy(), test.y.to_numpy()
p_te = model.predict_proba(x_te)[:, 1]
print(f"\ntest set: {len(y_te):,} reviews, {y_te.sum():,} unhappy")
print(f"{'policy':<22} {'routed':>7} {'precision':>10} {'recall':>7} {'profit':>9}")
policies = [("route nobody", None), ("route everyone", 0.0), ("threshold 0.50", 0.5),
            ("threshold 0.125 (theory)", LOSS_FP / (LOSS_FP + GAIN_TP)), (f"threshold {thr:.3f} (tuned)", thr)]
for name, t in policies:
    pred = np.zeros_like(y_te) if t is None else (p_te >= t).astype(int)
    print(f"{name:<22} {pred.sum():>7} {precision_score(y_te, pred, zero_division=0):>10.3f} "
          f"{recall_score(y_te, pred, zero_division=0):>7.3f} {profit(y_te, pred):>9.0f}")

# --- Shadow mode ----------------------------------------------------------------------
# Champion = what runs today (threshold 0.5). Challenger = the tuned threshold. In shadow mode
# only the champion acts; the challenger's decision is logged and replayed when labels arrive.
champ = (p_te >= 0.5).astype(int)
chall = (p_te >= thr).astype(int)
print(f"\nshadow: the two policies decide the same on {(champ == chall).mean():.1%} of reviews")


def row_profit(y_true, pred):
    return np.where(pred == 1, np.where(y_true == 1, GAIN_TP, -LOSS_FP), 0.0)


diff = row_profit(y_te, chall) - row_profit(y_te, champ)
print(f"challenger - champion profit on the replayed stream: {diff.sum():.0f}")
rng = np.random.default_rng(SEED)
boots = np.array([diff[rng.integers(0, len(diff), len(diff))].sum() for _ in range(2000)])  # paired bootstrap
lo, hi = np.percentile(boots, [2.5, 97.5])
print(f"95% paired-bootstrap interval of the difference: [{lo:.0f}, {hi:.0f}]  -> "
      f"{'promote' if lo > 0 else 'do not promote yet'}")

# --- Calibration over time: is the model still honest in every quarter? ------------------------
q = test.created.dt.to_period("Q").astype(str).to_numpy()
print("\ncalibration by quarter (test): n, real unhappy share, mean predicted, Brier")
for quarter in sorted(set(q)):
    m = q == quarter
    print(f"  {quarter}: n={m.sum():>6}  real={y_te[m].mean():.3f}  predicted={p_te[m].mean():.3f}  "
          f"brier={brier_score_loss(y_te[m], p_te[m]):.4f}")

# --- Where does the model struggle? A peek at the label's own structure -----------------------------
# In this data the label follows the star rating (2 and 4 = unhappy, 6 to 10 = happy), so the
# rating tells us how "strongly" a review is unhappy or happy. Rating 0 means "no stars were
# collected" and appears only in 2016-2023 (almost none after 2021), so the test has none.
print("\nat the tuned threshold, by star rating on the test slice (share of reviews routed):")
pred = (p_te >= thr).astype(int)
stars = test.rating.round().astype(int).to_numpy()
for s in [2, 4, 6, 8, 10]:
    mask = stars == s
    kind = "unhappy" if s <= 4 else "happy"
    meaning = "recall" if s <= 4 else "false positive rate"
    print(f"  rating {s:>2} ({kind:<7}) n={mask.sum():>6}  routed share = {meaning} = {pred[mask].mean():.3f}")
```

<div dir="rtl">

خروجی واقعی:

</div>

```text
gain per caught unhappy review = 7, loss per wasted routing = 1
theoretical threshold p* = LOSS_FP / (LOSS_FP + GAIN_TP) = 0.125
tuned threshold on the calibration slice: 0.141

test set: 100,000 reviews, 17,536 unhappy
policy                  routed  precision  recall    profit
route nobody                 0      0.000   0.000         0
route everyone          100000      0.175   1.000     40288
threshold 0.50           15217      0.758   0.657     76999
threshold 0.125 (theory)   31962      0.522   0.952    101550
threshold 0.141 (tuned)   30929      0.535   0.944    101559

shadow: the two policies decide the same on 84.3% of reviews
challenger - champion profit on the replayed stream: 24560
95% paired-bootstrap interval of the difference: [23613, 25550]  -> promote

calibration by quarter (test): n, real unhappy share, mean predicted, Brier
  2024Q1: n= 21320  real=0.184  predicted=0.181  brier=0.0690
  2024Q2: n= 22331  real=0.181  predicted=0.182  brier=0.0685
  2024Q3: n= 25991  real=0.179  predicted=0.175  brier=0.0673
  2024Q4: n= 28264  real=0.164  predicted=0.163  brier=0.0645
  2025Q1: n=  2094  real=0.137  predicted=0.140  brier=0.0536

at the tuned threshold, by star rating on the test slice (share of reviews routed):
  rating  2 (unhappy) n= 11801  routed share = recall = 0.964
  rating  4 (unhappy) n=  5735  routed share = recall = 0.904
  rating  6 (happy  ) n= 11549  routed share = false positive rate = 0.720
  rating  8 (happy  ) n= 11314  routed share = false positive rate = 0.309
  rating 10 (happy  ) n= 59601  routed share = false positive rate = 0.043
```

<div dir="rtl">

### تحلیل نتیجه

- آستانه‌ی تنظیم‌شده روی بخش calibration برابر `0.141` شد، نزدیک آستانه‌ی نظری `0.125`. وقتی احتمال‌ها calibrated باشند، **هزینه‌ها خودشان آستانه را می‌دهند** و جست‌وجوی پیچیده لازم نیست.
- روی تست (100,000 نظر، 17,536 ناراضی): «هیچ را نفرست» سود صفر دارد و «همه را بفرست» 40,288. آستانه‌ی 0.5 سود 76,999 می‌دهد (precision برابر 0.758 و recall برابر 0.657). آستانه‌ی تنظیم‌شده 101,559 می‌دهد، با precision کمتر (0.535) ولی recall بسیار بالاتر (0.944). یعنی با precision **کمتر** سود بیشتری گرفتیم، چون ارزش خالص رسیدن به یک مشتری ناراضی 7 برابر هزینه‌ی خواندن یک نظر اضافه است. آستانه‌ی نظری (0.125) تقریباً همان سود را می‌دهد (101,550).
- **Shadow:** دو سیاست روی 84.3٪ نظرها هم‌نظرند. challenger روی جریان بازپخش‌شده 24,560 واحد بیشتر سود می‌دهد و بازه‌ی bootstrap ‏95٪ آن `[23613, 25550]` است. چون بازه زیر صفر نمی‌رود، طبق قاعده‌ی ما جایگزین می‌شود. توجه: این فقط یک **بازپخش** روی داده‌ی تست است؛ در عمل بازپخش روی ترافیک زنده‌ی چند هفته‌ی اخیر انجام می‌شود.
- **Calibration در زمان:** (`to_period("Q")` هر تاریخ را به فصل تقویمی، مثل `2024Q1`، تبدیل می‌کند.) در هر فصل 2024، میانگین احتمال پیش‌بینی‌شده با سهم واقعی ناراضی‌ها فاصله‌ی کمی دارد (مثلاً 0.181 در برابر 0.184 در فصل اول). مدل هنوز صادق است. اگر روزی این فاصله باز شود، نشانه‌ی [drift](12-glossary.md#term-data-drift) است و باید دوباره calibrate یا آموزش داد ([فصل 9](09-model-lifecycle.md)).
- **تحلیل خطا بر اساس ستاره:** مدل 96.4٪ نظرهای ستاره‌ی 2 را می‌گیرد ولی فقط 90.4٪ ستاره‌ی 4 را؛ ناراضیِ ملایم سخت‌تر است. در سمت راضی‌ها، 72.0٪ از نظرهای ستاره‌ی 6 هم علامت می‌خورند (به‌ناحق)، ولی فقط 4.3٪ از ستاره‌ی 10. یعنی «راضیِ نیمه‌دل» لحنی شبیه ناراضی‌ها دارد. احتمالاً این برچسب‌ها ذاتاً مرزی‌اند و بخشی از «خطای» مدل در واقع خطای برچسب است؛ این را جداگانه آزمایش نکرده‌ایم.
- **هشدار صادقانه:** این سودها به هزینه‌های ساختگی (1 و 8) وابسته‌اند. در واقعیت `SAVE_VALUE` را باید از یک آزمایش واقعی بگیری و آن را در تحلیل حساسیت (تغییر دادن عدد و دیدن اثرش) تغییر بدهی.
- **نکته‌ی روش:** مستندات scikit-learn هشدار می‌دهند که برای آموزش مدل و تنظیم آستانه نباید از همان داده استفاده کرد (خطر overfitting)، و برای `cv="prefit"` یک مجموعه‌ی اعتبارسنجی جدید لازم است. ما همین کار را کردیم: مدل روی 2021 و 2022 آموزش دید، آستانه روی 2023 تنظیم شد و گزارش روی 2024 آمد. (امتیازی که روی خودِ داده‌ی تنظیم بهینه شده، همیشه خوش‌بینانه است.)

<a id="telco"></a>

## داده‌ی دوم (جدولی): ریزش مشتری مخابرات (Telco)

برای اینکه ببینیم نتیجه‌ها فقط مخصوص متن نیستند، همین کار را روی یک مجموعه‌داده‌ی جدولی انجام می‌دهیم: **Telco Customer [Churn](12-glossary.md#term-churn)**. این داده 7043 مشتری یک شرکت مخابراتی نمونه است، با 19 ویژگی مثل نوع قرارداد و مدت عضویت `tenure`. برچسب `Churn` یعنی مشتری رفته است یا نه. مجوز خودِ داده در مخزن IBM اعلام نشده (مخزن Apache-2.0 است)، پس آن را فقط برای آموزش دانلود می‌کنیم.

چون ستون تاریخ ندارد، نمی‌توانیم زمانی تقسیم کنیم. از [split](12-glossary.md#term-split) تصادفی طبقه‌بندی‌شده استفاده می‌کنیم (`stratified`: نسبت دو کلاس در هر بخش یکسان می‌ماند): 60٪ آموزش، 20٪ calibration و 20٪ تست. (11 ردیف `TotalCharges` خالی دارند. همه‌ی آن‌ها `tenure = 0` هستند، یعنی هنوز صورت‌حسابی صادر نشده؛ پس صفر مقدار درستی است.)

این‌بار برای دیدن مشکل calibration از یک **[random forest](12-glossary.md#term-decision-tree)** با درخت‌های کامل استفاده می‌کنیم؛ یعنی مجموعه‌ای از درخت‌های تصمیم که با هم رأی می‌دهند. برخلاف logistic regression، این مدل معمولاً از قبل calibrated نیست.

اسکریپت اصلی این بخش (`ch08_calibration.py`) سه تابع را از فایل کمکی `ch08_data.py` می‌گیرد، پس اول همان را بخوان:

- `load_telco`: داده را می‌خواند و برچسب `Churn` را به 0 و 1 تبدیل می‌کند.
- `split_three`: داده را طبقه‌بندی‌شده به سه بخش 60 و 20 و 20 درصد می‌شکند. هیچ ردیفی بین بخش‌ها مشترک نیست.
- `make_preprocessor`: ستون‌های عددی را با `StandardScaler` مقیاس‌دهی می‌کند (هر ستون به میانگین 0 و انحراف معیار 1 می‌رسد تا ستون‌های بزرگ‌مقیاس مثل `TotalCharges` بر بقیه غالب نشوند). ستون‌های دسته‌ای را هم با `OneHotEncoder` به چند ستون 0/1 تبدیل می‌کند؛ مثلاً «نوع قرارداد» با سه مقدار می‌شود سه ستون. `handle_unknown="ignore"` یعنی اگر در داده‌ی تازه مقداری بیاید که هنگام آموزش نبود، خطا نده و همه‌ی ستون‌هایش را صفر بگذار.

**چرا Telco به این دو ابزار نیاز دارد ولی متن‌های فصل‌های قبل نیاز نداشتند؟** مدل خطی فقط عدد می‌فهمد و وزن هر ستون را با همان مقیاس عددی‌اش یاد می‌گیرد (`StandardScaler` در [فصل 1](01-stats-ml-fundamentals.md) هم آمده است). ستون‌های Telco دو مشکل دارند که ویژگی‌های متنی نداشتند:

1. **مقیاس‌های متفاوت.** `tenure` (ماه‌های عضویت) بین 0 و 72 است، ولی `TotalCharges` بین 0 و 8,684.8 (روی کل فایل: میانگین 2,279.7 و انحراف معیار 2,266.6). بدون مقیاس‌دهی، ستونِ بزرگ‌مقیاس بر امتیاز غالب می‌شود و بهینه‌سازی کندتر و ناپایدارتر همگرا می‌شود. جریمه‌ی regularization هم ناعادلانه می‌شود: ستونی که عددهایش بزرگ است با وزن کوچک هم اثر زیادی دارد، پس کمتر جریمه می‌شود. `StandardScaler` از هر مقدار میانگین ستون را کم می‌کند و بر انحراف معیار ستون تقسیم می‌کند. مشتری دوم فایل (`tenure = 34` و `TotalCharges = 1889.5`) می‌شود `(34 - 32.37) / 24.56 = 0.07` و `(1889.5 - 2279.73) / 2266.63 = -0.17`: دو عدد هم‌اندازه.
2. **ستون‌های دسته‌ای عدد نیستند.** `Contract` سه مقدار متنی دارد. اگر آن‌ها را 0 و 1 و 2 کدگذاری کنیم، به مدل می‌گوییم «دو سال» دو برابرِ «یک سال» است، که بی‌معناست. `OneHotEncoder` ([one-hot](12-glossary.md#term-one-hot)) به‌جای آن برای هر مقدار یک ستون 0/1 می‌سازد:

</div>

```text
Contract         Month-to-month  One year  Two year
Month-to-month          1            0         0
One year                0            1         0
Two year                0            0         1
```

<div dir="rtl">

متن همین دو مشکل را نداشت. هر ویژگی متنی از قبل یک ستونِ جداست («این تکه‌ی n-gram چند بار آمده؟»)، یعنی `HashingVectorizer` همان کار one-hot را برای تکه‌های متن می‌کرد. همه‌ی ستون‌ها هم از یک جنس بودند و با `norm="l2"` طول هر ردیف یکسان می‌شد، پس ستونی صدها برابر ستون دیگر نبود. (در اجرای واقعی، میانگین و انحراف معیار را فقط از بخش train یاد می‌گیریم؛ اعداد بالا فقط برای دیدن حساب‌اند.)

</div>

```python
"""Chapter 08 - shared data preparation for the Telco churn dataset."""
from __future__ import annotations

import pandas as pd
from sklearn.compose import make_column_transformer
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from common import SEED, dataset_file


def load_telco() -> tuple[pd.DataFrame, pd.Series]:
    df = pd.read_csv(dataset_file("telco-churn", "Telco-Customer-Churn.csv"))
    # 11 rows have a blank TotalCharges: those are customers with tenure == 0
    # (nothing billed yet), so 0 is the honest value.
    df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce").fillna(0.0)
    y = (df["Churn"] == "Yes").astype(int)
    X = df.drop(columns=["customerID", "Churn"])
    return X, y


def split_three(X: pd.DataFrame, y: pd.Series):
    """60% train / 20% calibration / 20% test, stratified, fixed seed.

    The calibrator must never see the rows used to fit the model, and the
    test set must never be touched by either of them.
    """
    X_tmp, X_test, y_tmp, y_test = train_test_split(
        X, y, test_size=0.20, stratify=y, random_state=SEED
    )
    X_train, X_cal, y_train, y_cal = train_test_split(
        X_tmp, y_tmp, test_size=0.25, stratify=y_tmp, random_state=SEED
    )  # 0.25 * 0.8 = 0.2 of the whole data
    return X_train, X_cal, X_test, y_train, y_cal, y_test


def make_preprocessor(X: pd.DataFrame):
    """Scale the numeric columns, one-hot encode the rest (unknown categories are ignored)."""
    num_cols = ["tenure", "MonthlyCharges", "TotalCharges", "SeniorCitizen"]
    cat_cols = [c for c in X.columns if c not in num_cols]
    return make_column_transformer(
        (StandardScaler(), num_cols),
        (OneHotEncoder(handle_unknown="ignore"), cat_cols),
    )
```

```python
"""Chapter 08 - probabilities you can trust: calibration on Telco churn.

Run from the project root:  uv run python code/ch08_calibration.py
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from sklearn.calibration import CalibratedClassifierCV, calibration_curve
from sklearn.ensemble import RandomForestClassifier
from sklearn.frozen import FrozenEstimator
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, log_loss, roc_auc_score
from sklearn.pipeline import make_pipeline

from ch08_data import load_telco, make_preprocessor, split_three
from common import SEED, out_dir

X, y = load_telco()
X_train, X_cal, X_test, y_train, y_cal, y_test = split_three(X, y)
print(f"rows: train={len(X_train)} cal={len(X_cal)} test={len(X_test)}")
print(f"churn rate: train={y_train.mean():.3f} cal={y_cal.mean():.3f} test={y_test.mean():.3f}")

prep = make_preprocessor(X)

# Model A: logistic regression (usually already well calibrated).
logreg = make_pipeline(prep, LogisticRegression(max_iter=1000))
# Model B: a random forest with fully grown trees (known to be badly calibrated).
forest = make_pipeline(
    prep, RandomForestClassifier(n_estimators=300, min_samples_leaf=1, random_state=SEED, n_jobs=1)
)
logreg.fit(X_train, y_train)
forest.fit(X_train, y_train)


def ece(y_true, p, n_bins: int = 10) -> float:
    """Expected Calibration Error: weighted mean |observed rate - mean prediction| per bin."""
    bins = np.linspace(0, 1, n_bins + 1)
    idx = np.clip(np.digitize(p, bins[1:-1]), 0, n_bins - 1)
    total = 0.0
    for b in range(n_bins):
        m = idx == b
        if m.any():
            total += m.mean() * abs(y_true[m].mean() - p[m].mean())
    return float(total)


def report(name: str, model) -> np.ndarray:
    p = model.predict_proba(X_test)[:, 1]
    yt = y_test.to_numpy()
    print(
        f"{name:<28} brier={brier_score_loss(yt, p):.4f} logloss={log_loss(yt, p):.4f} "
        f"ece={ece(yt, p):.4f} roc_auc={roc_auc_score(yt, p):.4f} pr_auc={average_precision_score(yt, p):.4f}"
    )
    return p


# Baseline that knows nothing: always predict the training churn rate.
base = np.full(len(y_test), y_train.mean())
yt = y_test.to_numpy()
print(f"{'constant (base rate)':<28} brier={brier_score_loss(yt, base):.4f} logloss={log_loss(yt, base):.4f}")

probs = {"logreg": report("logreg", logreg), "forest (raw)": report("forest (raw)", forest)}

# Calibrate the (already fitted) forest on the calibration split only.
for method in ["sigmoid", "isotonic", "temperature"]:
    cal = CalibratedClassifierCV(FrozenEstimator(forest), method=method)
    # .to_numpy(): in scikit-learn 1.9.1 method="temperature" does y[0], which fails on a
    # pandas Series whose index does not start at 0 (a KeyError). A numpy array is safe.
    cal.fit(X_cal, y_cal.to_numpy())
    probs[f"forest + {method}"] = report(f"forest + {method}", cal)

# Reliability diagram.
fig, ax = plt.subplots(figsize=(6, 6))
ax.plot([0, 1], [0, 1], "k--", label="perfect")
for name, p in probs.items():
    frac_pos, mean_pred = calibration_curve(yt, p, n_bins=10, strategy="quantile")
    ax.plot(mean_pred, frac_pos, marker="o", label=name)
ax.set_xlabel("mean predicted probability")
ax.set_ylabel("observed churn rate")
ax.legend()
fig.savefig(out_dir() / "ch08_reliability.png", dpi=120, bbox_inches="tight")
print("saved outputs/ch08_reliability.png")

# Reliability table for the raw forest, so the idea is visible without a plot.
frac_pos, mean_pred = calibration_curve(yt, probs["forest (raw)"], n_bins=5, strategy="quantile")
print("raw forest, 5 quantile bins: mean_predicted -> observed")
for mp, fp in zip(mean_pred, frac_pos):
    print(f"  {mp:.3f} -> {fp:.3f}")
```

<div dir="rtl">

خروجی واقعی:

</div>

```text
rows: train=4225 cal=1409 test=1409
churn rate: train=0.265 cal=0.265 test=0.265
constant (base rate)         brier=0.1950 logloss=0.5787
logreg                       brier=0.1377 logloss=0.4195 ece=0.0264 roc_auc=0.8430 pr_auc=0.6345
forest (raw)                 brier=0.1472 logloss=0.4952 ece=0.0373 roc_auc=0.8201 pr_auc=0.6074
forest + sigmoid             brier=0.1475 logloss=0.4536 ece=0.0479 roc_auc=0.8201 pr_auc=0.6074
forest + isotonic            brier=0.1463 logloss=0.4467 ece=0.0158 roc_auc=0.8171 pr_auc=0.5815
forest + temperature         brier=0.1463 logloss=0.4680 ece=0.0315 roc_auc=0.8201 pr_auc=0.6074
saved outputs/ch08_reliability.png
raw forest, 5 quantile bins: mean_predicted -> observed
  0.007 -> 0.018
  0.067 -> 0.103
  0.189 -> 0.204
  0.386 -> 0.387
  0.714 -> 0.617
```

<div dir="rtl">

- نمودار reliability همین داده (با 10 سطل و 5 منحنی) در `outputs/ch08_reliability.png` ذخیره می‌شود؛ بعد از اجرا بازش کن.
- مبنای ثابت: `brier = 0.1950`. logistic regression بدون هیچ calibration‌ای از همه بهتر است: `brier = 0.1377` و `roc_auc = 0.8430`.
- random forest خام: `brier = 0.1472`. جدول 5 سطلی نشان می‌دهد در احتمال‌های کم، مدل کمتر از واقعیت می‌گوید (0.007 در برابر 0.018) و در بالاترین سطل بیشتر (0.714 در برابر 0.617).
- **هر سه روش calibration، `log loss` را بهتر می‌کنند** (از 0.4952 به 0.4467 تا 0.4680)، **ولی `Brier` تقریباً ثابت می‌ماند** (0.1472 در برابر 0.1463 تا 0.1475). با 1409 نمونه‌ی تست، تفاوت‌های در رقم سوم اعشار احتمالاً در حد نویز است.
- **ECE برای sigmoid بدتر شد** (از 0.0373 به 0.0479) در حالی که `log loss` بهتر شد. هیچ معیاری به‌تنهایی حقیقت نیست؛ ECE با 10 سطل روی 1409 نمونه نویزی است.
- در همین مجموعه‌داده، آستانه‌ی بهینه برای یک کمپین نگه‌داشت مشتری را هم حساب کردیم، با هزینه‌های ساختگی: هر تماس 20 واحد هزینه دارد، نگه‌داشتن یک مشتری 200 واحد ارزش دارد و 40٪ پیشنهادها پذیرفته می‌شوند. پس سود هر `TP` برابر `0.4 * 200 - 20 = 60` و زیان هر `FP` برابر 20 است. آستانه‌ی نظری هم `20 / (20 + 60) = 0.25` می‌شود. `TunedThresholdClassifierCV` با [cross-validation](12-glossary.md#term-cross-validation) (اعتبارسنجی متقابل، [توضیح](01-stats-ml-fundamentals.md#cross-validation)) 0.252 پیدا می‌کند و سود روی تست 12,060 است، در برابر 10,360 با آستانه‌ی پیش‌فرض 0.5 (`code/ch08_threshold_shadow.py`؛ اجرا: `uv run python code/ch08_threshold_shadow.py`؛ خروجی کامل در انتهای فصل).

> **یادآوری: cross-validation در این فصل**
>
> **چیست؟** به‌جای یک تقسیم، داده را به چند قسمت می‌شکنیم. هر بار یک قسمت را کنار می‌گذاریم و روی بقیه کار می‌کنیم، و در آخر نتیجه‌ها را با هم می‌بینیم. با `cv=5` این کار 5 بار انجام می‌شود.
>
> **چرا اینجا؟** آستانه‌ی بهینه به داده‌ای که با آن می‌گردیم حساسیت دارد. اگر فقط یک تقسیم داشته باشیم، آستانه شاید فقط برای شانس همان تقسیم خوب باشد. تله‌ی رایج: فکر کنیم عدد هر تقسیم قطعی است.
>
> **چطور؟** (داده‌ی Telco، با هزینه‌های ساختگی بالا.) `TunedThresholdClassifierCV` با `cv=5` روی train و cal، 200 آستانه‌ی کاندید را امتحان می‌کند. برای هر کاندید، سود را روی هر قسمتِ کنارگذاشته می‌سنجد و میانگین 5 نوبت را نگه می‌دارد. کاندیدی که بیشترین میانگین سود را داشته باشد برنده است: 0.252، نزدیک آستانه‌ی نظری `20 / (20 + 60) = 0.25`. سود روی test (به واحد ساختگی) با این آستانه 12,060 است و با آستانه‌ی پیش‌فرض 0.5 فقط 10,360.
>
> برای جزئیات بیشتر: [فصل 1، cross-validation](01-stats-ml-fundamentals.md#cross-validation)
>
> **خودآزمایی:** چرا بعد از cross-validation هم سود نهایی را روی test جدا گزارش می‌کنیم؟

<details>
<summary dir="rtl">جواب</summary>

<div dir="rtl">

چون cross-validation برای انتخاب آستانه بوده و داده‌اش در انتخاب نقش داشته است. test جدا هنوز در هیچ انتخابی نقش نداشته و نمره‌ی صادقانه‌تری می‌دهد.

</div>

</details>

<a id="sec-7"></a>

## چطور درست ارزیابی کنیم (چک‌لیست)

1. **سه تکه‌ی جدا:** [train](12-glossary.md#term-train-val-test) برای مدل، calibration برای نگاشت، test فقط برای گزارش نهایی. اگر داده‌ی زمانی داری، به ترتیب زمان.
2. **چند معیار با هم:** `log loss` یا `Brier` برای کیفیت احتمال، `ROC-AUC` و `PR-AUC` برای رتبه‌بندی، نمودار reliability برای دیدن شکل خطا، و در آخر **معیار کسب‌وکار** (سود).
3. **همیشه [baseline](12-glossary.md#term-baseline):** پیش‌بینی ثابت و مدل ساده را کنار مدل پیچیده بگذار.
4. **عدم‌قطعیت:** با نمونه‌ی کم اختلاف‌های کوچک را جدی نگیر؛ bootstrap بزن.
5. **calibration را در زمان بازبینی کن:** وقتی توزیع داده عوض شود ([drift](12-glossary.md#term-drift))، نگاشت قدیمی دیگر درست نیست ([فصل 9](09-model-lifecycle.md)).

<a id="sec-8"></a>

## اشتباهات رایج

- **calibrate کردن روی داده‌ی آموزش** (نتیجه‌ی خوش‌بینانه و سوگیرانه).
- **isotonic روی داده‌ی کم:** پله‌ها overfit می‌شوند؛ با داده‌ی کم `sigmoid` یا `temperature` امن‌تر است.
- **انتخاب threshold روی test** و گزارش همان test به‌عنوان عملکرد نهایی.
- **تصور اینکه [accuracy](12-glossary.md#term-accuracy) کافی است:** با 18٪ ناراضی، «هیچ‌کس ناراضی نیست» به دقت 82٪ می‌رسد، ولی بی‌ارزش است ([accuracy و چرا گاهی دروغ می‌گوید](01-stats-ml-fundamentals.md#accuracy)).
- **calibrate کردن مدلی که از قبل calibrated است** (logistic regression): فایده‌ای ندارد و فقط داده‌ی calibration را مصرف می‌کند.
- **اعتماد به احتمال‌ها بعد از `class_weight` یا oversampling (تکرار نمونه‌های کلاس کمیاب):** وزن‌دهی برای کم‌بودن کلاس مثبت، احتمال‌ها را عمداً جابه‌جا می‌کند و باید دوباره calibrate شوند (همین فصل: `brier` از 0.0669 به 0.0912 رفت).
- **استفاده از `rating` به‌عنوان ویژگی:** نشت.

<a id="sec-9"></a>

## تمرین‌ها

**تمرین 1.** فرض کن رسیدن به‌موقع به مشتری ناراضی فقط 3 واحد ارزش دارد (و خواندن نظر همچنان 1 واحد). آستانه‌ی نظری چقدر می‌شود؟

<details>
<summary dir="rtl">راه‌حل</summary>

سود هر `TP` برابر `3 - 1 = 2` و زیان هر `FP` برابر 1 است. پس `p* = 1 / (1 + 2) = 0.333`. هرچه ارزش رسیدن به مشتری کمتر باشد، آستانه بالاتر می‌رود و کمتر نظر می‌فرستیم. این محاسبه بدون اجرای کد هم درست است؛ می‌توانی در `ch08_snapp_threshold.py` عدد `SAVE_VALUE` را به 3 تغییر بدهی و آستانه‌ی تنظیم‌شده را ببینی.

</details>

**تمرین 2.** (Telco) فرض کن پیشنهاد نگه‌داشت ضعیف‌تر است و فقط 20٪ از مشتری‌های در معرض ریزش می‌مانند. آستانه‌ی نظری و تنظیم‌شده چقدر است؟

<details>
<summary dir="rtl">راه‌حل</summary>

سود هر `TP` برابر `0.2 * 200 - 20 = 20` و زیان هر `FP` برابر 20 است، پس `p* = 20 / (20 + 20) = 0.5`. اجرای `code/ch08_exercises.py` (خروجی در انتهای فصل) همین را تأیید می‌کند: آستانه‌ی نظری `0.50` و تنظیم‌شده `0.503`.

</details>

**تمرین 3.** (Telco) به‌جای جدا کردن بخش calibration، از `CalibratedClassifierCV(forest, method="isotonic", cv=5)` روی train+cal استفاده کن (یعنی به‌جای یک بخش جدا، calibration را با cross-validation انجام بده). چه می‌شود؟

<details>
<summary dir="rtl">راه‌حل</summary>

اینجا مدل داخل cross-validation fit می‌شود و calibrator روی پیش‌بینی‌های [out-of-fold](12-glossary.md#term-out-of-fold) ساخته می‌شود (یعنی هر پیش‌بینی از مدلی می‌آید که آن نمونه را ندیده است؛ نیازی به `FrozenEstimator` نیست). نتیجه: `brier = 0.1419` و `logloss = 0.4351`، بهتر از `0.1463` و `0.4467` در کد بالا. اما این مقایسه منصفانه نیست، چون 33٪ داده‌ی بیشتر (train+cal) استفاده کرده است. برای مقایسه‌ی منصفانه باید به هر دو روش همان داده را بدهی.

</details>

**تمرین 4 (داده‌ی فارسی).** اگر مدل را روی نظرهای قدیمی (2018 و 2019) آموزش بدهیم و روی 2024 بسنجیم، calibration چه می‌شود؟ بعد از calibrate مجدد روی 2023 چه؟

<details>
<summary dir="rtl">راه‌حل</summary>

اسکریپت `code/ch08_exercise_snapp_old_train.py` همین را اجرا می‌کند (خروجی انتهای فصل). مدل قدیمی (آموزش‌دیده روی 78,956 نظر 2018 و 2019، با 0.315 ناراضی) روی 2024 رتبه‌بندی کمی بدتری دارد (`roc_auc` برابر 0.9472 در برابر 0.9511). اما مشکل بزرگ‌تر در احتمال‌هاست: میانگین احتمال خام 0.237 است، در حالی که سهم واقعی ناراضی‌ها 0.175 است، و `brier` از 0.0669 به 0.0779 بدتر می‌شود. چون نرخ ناراضی‌ها بین دو دوره عوض شده است، مدل قدیمی «بدبین‌تر» از واقعیت است. calibrate مجدد با `sigmoid` روی 2023، میانگین احتمال را به 0.172 برمی‌گرداند و `brier` را به 0.0701، بدون اینکه `roc_auc` عوض شود. با این حال هنوز از مدل تازه (0.0669) بدتر است؛ احتمالاً چون بخش «زبان» (شیوه‌ی نوشتن نظرها) با calibration درست نمی‌شود. درس: calibration مشکل **نرخ پایه** (base rate، یعنی سهم کلی ناراضی‌ها) را حل می‌کند، نه مشکل **زبان** را؛ برای دومی باید دوباره آموزش داد.

</details>

</div>

<div dir="rtl">

خروجی کد آستانه‌ی Telco (`code/ch08_threshold_shadow.py`). این اسکریپت با کدی که تا اینجا دیدی دو تفاوت دارد. اول، اینجا جدا کردن بخش calibration لازم نیست، چون logistic regression از قبل تقریباً calibrated است؛ پس آستانه با cross-validation (`cv=5`) روی train و cal با هم تنظیم می‌شود (مدل داخل `TunedThresholdClassifierCV` در هر fold دوباره fit می‌شود). دوم، مدل `Pipeline` کامل (با preprocessing) داده می‌شود، نه مدل از‌پیش‌fit‌شده؛ پس `cv="prefit"` و `refit=False` لازم نیست. بخش اصلی کد:

</div>

```python
X_fit = pd.concat([X_train, X_cal])                 # no separate calibration split here
y_fit = pd.concat([y_train, y_cal]).to_numpy()
tuned = TunedThresholdClassifierCV(
    logreg, scoring=profit_scorer, cv=5, thresholds=200, random_state=SEED
).fit(X_fit, y_fit)
print(f"tuned threshold (5-fold CV on train+cal): {tuned.best_threshold_:.3f}")   # 0.252
```

<div dir="rtl">

در جدول، آستانه‌ی تنظیم‌شده `0.252` با `{:.2f}` چاپ می‌شود و برچسب ردیف آخر «0.25 (tuned)» می‌شود؛ همان عدد `0.252` است، فقط برای برچسب گرد شده. خروجی این اسکریپت و خروجی تمرین‌های 2 و 3 (از `code/ch08_exercises.py`؛ شماره‌ی تمرین‌ها در خروجی با شماره‌ی بالا یکی است، و آزمایش پارامتر `C` آخر آن یک آزمایش اضافه است، نه تمرین):

</div>

```text
gain per true positive = 60, loss per false positive = 20
theoretical threshold p* = LOSS_FP/(LOSS_FP+GAIN_TP) = 0.250
tuned threshold (5-fold CV on train+cal): 0.252

threshold  contacted  precision  recall  profit(test)
contact nobody             0      0.000   0.000          0
contact everyone        1409      0.265   1.000       1740
0.50 (default)           318      0.657   0.559      10360
0.25 (theory)            609      0.498   0.810      12060
0.25 (tuned)             605      0.499   0.807      12060

shadow: decisions agree on 79.6% of customers
challenger - champion profit on test stream: 1700
95% bootstrap interval of the difference: [420, 2960]
promote challenger? yes (interval above 0)
```

```text
--- exercise 2 (Telco): ACCEPT = 0.20 ---
theoretical threshold = 0.50
tuned threshold = 0.503

--- exercise 3 (Telco): CalibratedClassifierCV(forest, isotonic, cv=5) on train+cal ---
brier=0.1419 logloss=0.4351

--- extra experiment: LogisticRegression C ---
C=0.001   brier=0.1488 logloss=0.4583 mean predicted=0.267 (real rate 0.265) max p=0.61
C=0.01    brier=0.1392 logloss=0.4260 mean predicted=0.267 (real rate 0.265) max p=0.82
C=1.0     brier=0.1377 logloss=0.4195 mean predicted=0.266 (real rate 0.265) max p=0.85
C=100.0   brier=0.1374 logloss=0.4189 mean predicted=0.266 (real rate 0.265) max p=0.85
```

<div dir="rtl">

آزمایش اضافه‌ی C را هم بخوان: `C` در `LogisticRegression` عکس قدرت [regularization](12-glossary.md#term-regularization) (جریمه‌کردن وزن‌های بزرگ برای جلوگیری از overfitting) است؛ `C` کوچک‌تر یعنی جریمه‌ی قوی‌تر. با `C=0.001` بزرگ‌ترین احتمال خروجی فقط 0.61 است و Brier بدتر می‌شود (0.1488)، یعنی مدل بیش از حد «محتاط» شده؛ با `C=1` و `C=100` تقریباً تفاوتی نیست (0.1377 و 0.1374). میانگین احتمال در همه‌ی حالت‌ها نزدیک نرخ واقعی (0.265) می‌ماند، پس regularization اینجا قدرت تفکیک و «شدت» احتمال‌ها را عوض می‌کند، نه میانگین را.

خروجی تمرین 4 (از `code/ch08_exercise_snapp_old_train.py`):

</div>

```text
old training slice 2018-2019: n=78,956  unhappy share=0.315

trained on 2021-2022 (chapter)  (real unhappy share on test: 0.175)
  raw       brier=0.0669 logloss=0.2096 roc_auc=0.9511 mean p=0.174
  + sigmoid brier=0.0669 logloss=0.2095 roc_auc=0.9511 mean p=0.173

trained on 2018-2019 (old)  (real unhappy share on test: 0.175)
  raw       brier=0.0779 logloss=0.2422 roc_auc=0.9472 mean p=0.237
  + sigmoid brier=0.0701 logloss=0.2174 roc_auc=0.9472 mean p=0.172
```

<div dir="rtl">

<a id="sec-10"></a>

## منابع

- scikit-learn، راهنمای Probability calibration: <https://scikit-learn.org/stable/modules/calibration.html>
- `CalibratedClassifierCV`: <https://scikit-learn.org/stable/modules/generated/sklearn.calibration.CalibratedClassifierCV.html>
- `FrozenEstimator`: <https://scikit-learn.org/stable/modules/generated/sklearn.frozen.FrozenEstimator.html>
- `TunedThresholdClassifierCV`: <https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.TunedThresholdClassifierCV.html>
- راهنمای Tuning the decision threshold: <https://scikit-learn.org/stable/modules/classification_threshold.html>
- مثال cost-sensitive learning: <https://scikit-learn.org/stable/auto_examples/model_selection/plot_cost_sensitive_learning.html>
- `brier_score_loss`: <https://scikit-learn.org/stable/modules/generated/sklearn.metrics.brier_score_loss.html>
- `log_loss`: <https://scikit-learn.org/stable/modules/generated/sklearn.metrics.log_loss.html>
- `average_precision_score`: <https://scikit-learn.org/stable/modules/generated/sklearn.metrics.average_precision_score.html>
- `calibration_curve`: <https://scikit-learn.org/stable/modules/generated/sklearn.calibration.calibration_curve.html>
- `HashingVectorizer`: <https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.HashingVectorizer.html>
- `LinearSVC`: <https://scikit-learn.org/stable/modules/generated/sklearn.svm.LinearSVC.html>
- Release Highlights 1.8 (temperature scaling): <https://scikit-learn.org/stable/auto_examples/release_highlights/plot_release_highlights_1_8_0.html>
- داده‌ی اسنپ‌فود (Apache-2.0 طبق کارت مجموعه): <https://huggingface.co/datasets/fibonacciai/SnappFood-comments-vendors>
- داده‌ی Telco: <https://github.com/IBM/telco-customer-churn-on-icp4d>

</div>

<!-- nav-footer -->
---

<div dir="rtl">

قبلی: [فصل 7: پیشنهاد سقف و آستانه با quantile](07-quantile-suggestions.md) · [فهرست دوره](README.md) · بعدی: [فصل 9: چرخه‌ی عمر مدل در production](09-model-lifecycle.md)

<sub>[یادستان](https://yaadestan.com) — <bdi>https://yaadestan.com</bdi></sub>

</div>
<!-- /nav-footer -->

<div dir="rtl">

# فصل 5: پیش‌بینی سری زمانی (Time-Series Forecasting)

</div>

<div dir="rtl">

> **هدف این فصل:** غلظت روزانه‌ی PM2.5 تهران را برای 7 روز آینده پیش‌بینی کنیم و بفهمیم **چه وقت** می‌شود به پیش‌بینی اعتماد کرد. یاد می‌گیریم چطور بسنجیم که یک مدل واقعاً از یک [baseline](12-glossary.md#term-baseline) ساده (روش بدیهی مقایسه، [توضیح](01-stats-ml-fundamentals.md#baseline)) بهتر است یا نه، رویدادهای تقویمی شناخته‌شده مانند نوروز را جدا مدیریت کنیم، و برای هر پیش‌بینی بازه‌ای بسازیم که واقعاً در حدود 80 درصد موارد درست باشد.

</div>

<div dir="rtl">

[فهرست دوره](README.md) · فصل قبل: [4، تشخیص ناهنجاری](04-anomaly-detection.md) · فصل بعد: [6، رویدادهای تکرارشونده](06-recurring-events.md)

</div>

---

<a id="sec-1"></a>

<div dir="rtl">

## چیزی که تا آخر فصل می‌سازی

</div>

<div dir="rtl">

- baseline‌های **[naive](12-glossary.md#term-naive)** و **seasonal naive**، و اینکه چرا همیشه اول آن‌ها را می‌سازیم
- مدل‌های [ETS](12-glossary.md#term-ets) (با `statsforecast` و با `statsmodels`)، [MSTL](12-glossary.md#term-mstl)، و یک مدل «سبک» (رگرسیون [ridge](12-glossary.md#term-ridge)) روی [ویژگی](12-glossary.md#term-feature)‌های (feature) تقویمی
- **[rolling-origin](12-glossary.md#term-rolling-origin) [backtest](12-glossary.md#term-backtest)** با 120 نقطه‌ی شروع و چهار معیار خطا ([MAE](12-glossary.md#term-mae)، [WAPE](12-glossary.md#term-wape)، [sMAPE](12-glossary.md#term-smape)، MASE)
- اندازه‌گیری اثر **نوروز** به‌عنوان رویداد شناخته‌شده و دادن آن به مدل
- یک **[forecast gate](12-glossary.md#term-forecast-gate)** (دروازه‌ی پیش‌بینی): پیش‌بینی را فقط وقتی نشان بده که اخیراً از baseline بهتر بوده است
- بازه‌ی پیش‌بینی ([prediction interval](12-glossary.md#term-prediction-interval): «مقدار آینده با احتمال 80 درصد بین این دو عدد است») با چند روش ([residual](12-glossary.md#term-residual)، [conformal](12-glossary.md#term-conformal)، [MAPIE](12-glossary.md#term-mapie) [EnbPI](12-glossary.md#term-enbpi)) و اندازه‌گیری **پوشش واقعی** ([coverage](12-glossary.md#term-coverage)؛ در اینجا: سهم مقدارهای واقعی که داخل بازه می‌افتند، مثلاً 81 از 100 روز)
- یک مثال دوم (دوچرخه‌های اشتراکی) برای دو دامی که داده‌ی تهران نشان نمی‌دهد

</div>

<a id="sec-2"></a>

<div dir="rtl">

## شهود

</div>

<a id="forecast-baseline"></a>

<div dir="rtl">

### پیش‌بینی یعنی چه، و چرا اول baseline؟

</div>

<div dir="rtl">

پیش‌بینی (forecast) یعنی با دانستن مقدارهای گذشته‌ی یک [سری زمانی](12-glossary.md#term-time-series) (دنباله‌ی مقدارهایی که به ترتیب زمان ثبت شده‌اند)، مقدارهای `h` گام بعدی را حدس بزنیم. به `h` می‌گوییم **افق** ([horizon](12-glossary.md#term-horizon)). در این فصل `h = 7` است، یعنی از امروز تا یک هفته‌ی بعد. مثلاً امروز دوشنبه است و برای هر یک از 7 روز بعد (سه‌شنبه تا دوشنبه‌ی هفته‌ی آینده) یک عدد پیش‌بینی می‌کنیم.

قبل از هر مدلی باید دو روش ساده را امتحان کنیم، چون هر مدلی که می‌سازیم باید دست‌کم از آن‌ها بهتر باشد (درباره‌ی baseline: [فصل 1](01-stats-ml-fundamentals.md#baseline)):

- **Naive:** پیش‌بینی هر روز آینده = آخرین مقدار دیده‌شده. «فردا مثل امروز».
- **Seasonal naive:** پیش‌بینی هر روز = مقدار همان روز در هفته‌ی قبل. «سه‌شنبه‌ی آینده مثل سه‌شنبه‌ی گذشته».

مثال کوچک: اگر غلظت 5 روز اخیر `30, 32, 31, 40, 38` بوده باشد، پیش‌بینی naive برای هر 7 روز بعد `38` است.

حالا همین دو روش را روی داده‌ای با الگوی هفتگی قوی مقایسه می‌کنیم. فرض کن سری دو هفته‌ی اخیر (شنبه تا جمعه) این است و هفته‌ی بعد را می‌خواهیم پیش‌بینی کنیم:

</div>

```text
week 1 (older)   = [30, 32, 31, 40, 38, 25, 22]
week 2 (latest)  = [33, 31, 34, 42, 37, 27, 24]
actual next week = [35, 33, 33, 44, 39, 26, 23]      (we see it only afterwards)

naive          = [24, 24, 24, 24, 24, 24, 24]        |errors| = [11, 9, 9, 20, 15, 2, 1]  MAE = 67 / 7 = 9.57
seasonal naive = [33, 31, 34, 42, 37, 27, 24]        |errors| = [2, 2, 1, 2, 2, 1, 1]     MAE = 11 / 7 = 1.57
```

<div dir="rtl">

اینجا سه‌شنبه و چهارشنبه همیشه بالاست و پنجشنبه و جمعه پایین، پس «همان روز هفته‌ی قبل» تقریباً درست حدس می‌زند و «مثل آخرین روز» تقریباً همیشه اشتباه است. ولی در سری PM2.5 تهران الگوی هفتگی ضعیف است (در بخش MSTL می‌بینیم)، پس نتیجه برعکس می‌شود و naive برنده است. به همین دلیل هر دو را امتحان می‌کنیم و از پیش نمی‌دانیم کدام قوی‌تر است. در کار واقعی این دو روش ساده اغلب مدل «اولیه‌ی» مستقرشده‌اند، و هر مدل پیچیده باید اول از این دو بهتر شود.

> **یادآوری: baseline، seasonality و trend در این فصل**
>
> **چیست؟** **baseline** یک روش ساده است که معیار مقایسه می‌شود. **seasonality** الگویی است که با دوره‌ی ثابت تکرار می‌شود، مثل «سه‌شنبه‌ها همیشه بالاست». **trend** حرکت آهسته‌ی بلندمدت سری به سمت بالا یا پایین است. در مثال بالا naive خطای `9.57` و seasonal naive خطای `1.57` داشت (MAE، یعنی میانگین اندازه‌ی خطا؛ کمتر بهتر است).
>
> **چرا اینجا؟** عدد `MAE = 10` به‌تنهایی معنا ندارد. باید بدانیم روش خیلی ساده چقدر خطا می‌داد. دام: مدل پیچیده‌تر خودبه‌خود بهتر نیست. روی سری واقعی این فصل (جدول بخش «backtest پایه»)، Naive به WAPE برابر 0.319 می‌رسد و AutoETS به 0.330 و MSTL به 0.335. WAPE یعنی کل خطا نسبت به کل مقدار واقعی و کمتر بهتر است؛ کمی پایین‌تر توضیح داده می‌شود.
>
> **چطور؟** Naive و SeasonalNaive را در `statsforecast` اجرا می‌کنیم و هر مدل بعدی را با آن‌ها مقایسه می‌کنیم. بعداً (در بخش «چه چیزی داخل این سری است؟») می‌بینیم الگوی هفتگی این سری ضعیف است (std برابر 0.094)، الگوی سالانه قوی است (std برابر 0.244) و روند از 37.4 در سال 2013 به 25.9 در سال 2019 می‌رسد.
>
> برای جزئیات بیشتر: [فصل 1، baseline](01-stats-ml-fundamentals.md#baseline) و [seasonality و trend](01-stats-ml-fundamentals.md#seasonality)

**خودآزمایی:** چرا در مثال بالا seasonal naive بهتر از naive بود؟

</div>

<details dir="rtl">
<summary dir="rtl">جواب</summary>

<div dir="rtl">

چون الگوی هفتگی قوی بود (سه‌شنبه و چهارشنبه بالا، پنجشنبه و جمعه پایین). seasonal naive هر روز را با همان روز هفته‌ی قبل حدس می‌زند، ولی naive همه‌ی روزها را برابر آخرین مقدار (24) می‌گذارد.

</div>

</details>

![پیش‌بینی naive و seasonal naive روی یک سری هفتگی در برابر مقدار واقعی، با MAE هرکدام](figures/ch05_baselines.png)

<a id="autocorrelation"></a>

<div dir="rtl">

### خودهمبستگی و ایستایی: چرا گذشته به پیش‌بینی کمک می‌کند

</div>

<div dir="rtl">

مدل‌های بعدی این فصل (ETS و ridge با ویژگی‌های تأخیری یا lag) همه روی یک فرض کار می‌کنند: **مقدار امروز چیزی درباره‌ی فردا می‌گوید**. این فرض را می‌شود اندازه گرفت. **[خودهمبستگی](12-glossary.md#term-autocorrelation)** (autocorrelation) یعنی [همبستگی](01-stats-ml-fundamentals.md#correlation) یک سری با خودِ همان سری، `k` گام عقب‌تر. به `k` می‌گوییم **lag**. مثال کوچک: سری شش‌روزه‌ی `y = [10, 12, 11, 15, 14, 16]`. برای lag-1 جفت‌های «(امروز، فردا)» را می‌چینیم:

</div>

```text
pairs (today, tomorrow) = (10,12) (12,11) (11,15) (15,14) (14,16)
mean today = 12.4, mean tomorrow = 13.6
deviations today    = [-2.4, -0.4, -1.4,  2.6,  1.6]
deviations tomorrow = [-1.6, -2.6,  1.4,  0.4,  2.4]
sum of products = 7.8,  sum of squares = 17.2 (both columns)
lag-1 correlation r = 7.8 / 17.2 = 0.453
```

<div dir="rtl">

یعنی در این سری کوچک روزهای بالاتر از معمول تا حدی با روزِ بعدِ بالاتر از معمول همراه‌اند. در pandas همین عدد با `y.autocorr(lag=1)` درمی‌آید (`y` یک `Series` است؛ `y.shift(1)` همان سری است که یک ردیف پایین رفته، یعنی ستون «دیروز»). برای سری روزانه‌ی PM2.5 تهران (3287 روز، همین سری فصل) با `ch05_autocorr.py`:

</div>

```text
autocorrelation by lag: lag 1 = 0.753  lag 2 = 0.516  lag 3 = 0.393  lag 7 = 0.306  lag 14 = 0.308  lag 30 = 0.184
lag-1 of the day-to-day change (y.diff()): -0.022
log(y) minus its calendar-month mean: lag-1 = 0.682, lag-7 = 0.163
```

<div dir="rtl">

- **lag-1 برابر 0.753 است:** روز آلوده معمولاً روز بعدش هم آلوده است (علتش را داده نمی‌گوید؛ حدس معقول این است که هوای راکد چند روز می‌ماند). به همین دلیل Naive («فردا مثل امروز») در جدول backtest قوی است، و به همین دلیل ویژگی‌های `log y` امروز و میانگین هفت روز اخیر در مدل سبک از همین وابستگی استفاده می‌کنند.
- **lag-7 برابر 0.306 است:** کمتر از lag-1 و حتی از lag-3 (0.393)، یعنی «همان روز هفته‌ی قبل» اطلاعات کمی دارد. این همان چیزی است که backtest نشان می‌دهد: seasonal naive (WAPE برابر 0.370) از Naive (0.319) بدتر است.
- **این فقط فصل نیست:** اگر میانگین هر ماه را از `log y` کم کنیم، lag-1 هنوز 0.682 است، پس بخش بزرگی از وابستگی روزبه‌روز واقعی است. ولی lag-7 به 0.163 می‌افتد؛ بخشی از آن 0.306 فقط فصل بود.
- **تغییر روزبه‌روز تقریباً غیرقابل‌پیش‌بینی است:** خودهمبستگی lag-1 برای `y.diff()` (امروز منهای دیروز) برابر `-0.022` است، یعنی نزدیک صفر. برای همین یک مدل پیچیده سخت می‌تواند از «سطح امروز» بهتر شود.

**چرا lag feature و ETS کار می‌کنند؟** هر دو از وابستگی «اخیر به آینده» استفاده می‌کنند. ETS سطح را با میانگین‌گیری نمایی از روزهای اخیر می‌سازد و ridge وزن `log y` امروز و میانگین هفت روز اخیر را از داده یاد می‌گیرد. اگر خودهمبستگی صفر بود (مثل پرتاب تاس)، هیچ‌کدام چیزی بهتر از میانگین کلی نداشتند.

**[ایستایی](12-glossary.md#term-stationarity)** (stationarity) یعنی رفتار آماری سری با گذشت زمان عوض نشود: میانگین و پراکندگی و میزان وابستگی روزها همان بماند، و سری دور یک سطح ثابت بچرخد. روند، فصل و جهش سطح همه ایستایی را می‌شکنند. مدل‌های بالا از گذشته یاد می‌گیرند و فرض می‌کنند آینده شبیه گذشته است؛ هرچه سری ایستاتر باشد، این فرض امن‌تر است.

**کجا شکست می‌خورند؟** وقتی سطح عوض شود:

- **جهش سطح:** ETS با `α` کوچک دیر دنبال سطح تازه می‌رود (در مثال بخش بعد، بعد از 3 روز در 20 هنوز در 14.9 است). ridge هم وزن‌هایش را روی سطح قدیمی یاد گرفته است. مثال واقعی همین داده: نوروز. میانه‌ی نسبت PM2.5 نوروز به روزهای کنترل 0.64 است (بخش 3) و خطای Naive در 26 روز نوروز backtest به WAPE برابر 0.539 می‌رسد، در برابر 0.315 در بقیه‌ی روزها (بخش 4). مدل سطح «دیروز» را می‌شناسد و هنوز از افت ناگهانی خبر ندارد.
- **تغییر روند:** میانگین 365 روز اخیر از 39.2 (در 2014-03-20) به 25.7 (در 2019-06-02) پایین آمد. مدلی که فقط با داده‌ی سال‌های اول ساخته شود، برای سال‌های بعد بالاتر از واقعیت پیش‌بینی می‌کند. راه‌حل‌ها: دوباره‌ساختن دوره‌ای مدل با داده‌ی تازه (و محدودکردن طول تاریخچه، مثل `input_size=1095` در backtest)، و اندازه‌گیری مداوم خطا (forecast gate در بخش 5).

</div>


<a id="ets"></a>

<div dir="rtl">

### ETS و Holt-Winters در یک پاراگراف

</div>

<div dir="rtl">

مدل‌های **ETS** (سه حرف برای Error، [Trend](12-glossary.md#term-seasonality) و Seasonal) از ساده‌ترین ایده شروع می‌کنند: یک «سطح» (level) نگه می‌دارند، یعنی برآوردی از اینکه مقدار «معمولی» این روزها چقدر است. هر روز که عدد جدید می‌رسد، سطح را با [میانگین](12-glossary.md#term-mean)‌گیری نمایی کمی به سمت آن عدد می‌بریم:

</div>

![اثر α در میانگین‌گیری نمایی: α کوچک نرم و کند، α بزرگ سریع ولی پرنوسان](figures/ch05_ets_alpha.png)

```text
level_new = alpha * y_today + (1 - alpha) * level_old
```

<div dir="rtl">

`α` (همان alpha، عددی بین 0 و 1) تعیین می‌کند به مقدار امروز چقدر وزن بدهیم. هرچه بزرگ‌تر باشد، مدل زودتر به تغییرات واکنش نشان می‌دهد. مثال: با `α = 0.5` و مقدارهای `10, 12, 11`:

</div>

```text
level after day 1 = 10                          (start)
level after day 2 = 0.5 * 12 + 0.5 * 10 = 11
level after day 3 = 0.5 * 11 + 0.5 * 11 = 11
```

<div dir="rtl">

پیش‌بینی ساده همان آخرین سطح است، یعنی 11.

اثر `α` را وقتی می‌بینیم که سری ناگهان سطحش را عوض کند. دو سری کوتاه و دو مقدار `α` را مقایسه کن (سطح اول همیشه خود اولین مقدار است):

</div>

```text
series A (level jumps from 10 to 20):    10, 10, 10, 20, 20, 20
alpha = 0.2:   level = 10, 10, 10, 12.0, 13.6, 14.88     slow: after 3 days at 20 it is still at 14.9
alpha = 0.8:   level = 10, 10, 10, 18.0, 19.6, 19.92     fast: it follows the jump at once

series B (one bad day):                  10, 10, 30, 10, 10
alpha = 0.2:   level = 10, 10, 14.0, 13.2, 12.56         calm: the spike moves the level by only 4
alpha = 0.8:   level = 10, 10, 26.0, 13.2, 10.64         nervous: the spike moves the level by 16
```

<div dir="rtl">

پس `α` بزرگ برای سری‌ای خوب است که واقعاً سطحش عوض می‌شود (مثلاً قیمت بعد از تغییر تعرفه) و `α` کوچک برای سری‌ای که نوسان‌هایش نویز است (مثل این PM2.5 روزانه). `AutoETS` این عدد را خودش از داده پیدا می‌کند، ولی بدان که این انتخاب بین «سریع واکنش نشان بده» و «نویز را باور نکن» است. محدودیت این مدل ساده: پیش‌بینی چند روز بعد همیشه یک خط افقی است (همان سطح آخر)، پس برای سری‌ای با روند یا الگوی هفتگی به جزء روند و فصل نیاز داریم.

اگر علاوه بر سطح، یک روند (trend) و یک الگوی فصلی (seasonal، [توضیح](01-stats-ml-fundamentals.md#seasonality)) هم اضافه کنیم، به آن **Holt-Winters** می‌گوییم. هر جزء می‌تواند جمعی (A، یعنی مثلاً در زمستان +10 اضافه شود)، ضربی (M، یعنی مثلاً در زمستان ×1.3 برابر شود) یا غایب (N) باشد؛ پس `A,N,A` یعنی «خطای جمعی، بدون روند، فصل جمعی».

کتابخانه‌ی `statsforecast` (کتابخانه‌ی سریع پایتون برای مدل‌های آماری پیش‌بینی، که همراه `uv sync` نصب شده) با `AutoETS` بهترین ترکیب را خودش انتخاب می‌کند. مدل پیچیده‌تر معمولاً روی داده‌ی گذشته دقیق‌تر می‌نشیند، ولی ممکن است فقط نویز را حفظ کرده باشد؛ برای همین `AutoETS` از نمره‌ای به نام **[AIC](12-glossary.md#term-aic)** (نسخه‌ی `AICc` برای نمونه‌ی کم) استفاده می‌کند که هم خطای مدل را حساب می‌کند و هم برای هر پارامتر اضافه جریمه می‌گذارد و در نتیجه فقط وقتی پیچیدگی را می‌پذیرد که واقعاً خطا را به‌اندازه‌ی کافی کم کند (هرچه کمتر، بهتر).

</div>

<div class="lab" data-lab="ets-alpha"></div>

<a id="mstl"></a>

<div dir="rtl">

### MSTL: بیش از یک فصل

</div>

<div dir="rtl">

داده‌ی ما دست‌کم دو چرخه دارد: هفتگی (7 روز) و سالانه (365 روز). **MSTL** (تجزیه‌ی روند و فصل برای چند فصل همزمان) سری را به چهار بخش تجزیه می‌کند:

</div>

```text
value = trend + weekly + yearly + remainder
```

<div dir="rtl">

یعنی غلظت یک روز را مثل یک جمع‌بندی می‌خوانیم: سطح کلی آن سال‌ها، به‌علاوه‌ی اثر «روز هفته»، به‌علاوه‌ی اثر «فصل سال»، به‌علاوه‌ی هرچه از این‌ها توضیح داده نمی‌شود. در `statsforecast` پیش‌بینی هر مؤلفه‌ی فصلی با seasonal naive انجام می‌شود و روند با مدلی که خودمان تعیین می‌کنیم (`trend_forecaster`؛ پیش‌فرض یک ETS بدون فصل).

مثال با عددهای همین فصل (بخش «چه چیزی داخل این سری است؟» را ببین). در آلودگی هوا اثر فصل ضربی است (مثلاً زمستان «1.3 برابر» است، نه `+10`). لگاریتم (`log`) ضرب را به جمع تبدیل می‌کند تا مدل جمعی MSTL بتواند روی `log(y)` آن را تجزیه کند، و آخر کار با `exp` (عملیات برعکس `log`) به مقیاس اصلی برمی‌گردیم؛ پس مؤلفه‌ها در مقیاس اصلی در هم ضرب می‌شوند. فرض کن یک سه‌شنبه‌ی ژانویه است و روند آن سال‌ها حدود 25.9 است. ضریب ژانویه 1.23 و ضریب سه‌شنبه 1.04 است:

</div>

```text
log scale:      log(25.9) + log(1.23) + log(1.04) = 3.254 + 0.207 + 0.039 = 3.500
original scale: exp(3.500) = 25.9 * 1.23 * 1.04 = 33.1      <- what trend + yearly + weekly explain

if the real value was 41:   log(41) = 3.714
remainder = 3.714 - 3.500 = +0.213     (in the original scale: 41 / 33.1 = 1.24, i.e. 24% above expectation)
```

<div dir="rtl">

پس از 41 میکروگرم بر مترمکعب، مقدار 33.1 را «روند و فصل‌ها» توضیح می‌دهند و 24٪ اضافی باقی‌مانده است. کاربردش در کار واقعی دو چیز است: اول اینکه ببینی کدام چرخه ارزش مدل‌کردن دارد (چرخه‌ی سالانه با std برابر 0.244 مهم است و هفتگی با 0.094 کم‌اثر)؛ دوم اینکه از باقی‌مانده‌ی بزرگ بفهمی چه چیزی را هیچ مؤلفه‌ای توضیح نمی‌دهد (همان ایده‌ی detector در [فصل 4](04-anomaly-detection.md)). محدودیتش: اگر داده فقط دو چرخه‌ی کامل دارد، مؤلفه‌ی فصلی می‌تواند داده را «حفظ» کند (بخش 7 همین فصل).

</div>

![تجزیه‌ی MSTL غلظت روزانه‌ی PM2.5 تهران: روند، ضریب ماهانه، ضریب روز هفته و باقی‌مانده](figures/ch05_mstl_components.png)

<a id="backtest"></a>

<div dir="rtl">

### چرا backtest و نه یک تقسیم ساده؟

</div>

<div dir="rtl">

یک [split](12-glossary.md#term-split) ساده (مثلاً «آخرین 30 روز را test بگیر») فقط یک عدد می‌دهد و آن عدد به شانس همان 30 روز بستگی دارد. اگر آن 30 روز تصادفاً آرام بوده باشند، مدل بیش از حد خوب به نظر می‌آید.

</div>

![rolling-origin backtest: هر origin با داده‌ی تا همان روز آموزش می‌بیند و 7 روز بعد را پیش‌بینی می‌کند](figures/ch05_rolling_origin.png)

![origin اول با داده‌ی تا cutoff آموزش می‌بیند و 7 روز بعد را پیش‌بینی می‌کند؛ origin هر هفته جلو می‌رود تا 120 origin و 840 نقطه‌ی پیش‌بینی](figures/ch05_rolling_origin_anim.svg)

<div dir="rtl">

روش بهتر **rolling-origin backtest** است. backtest یعنی بازی‌کردن گذشته: مدل را طوری می‌آزماییم که انگار در آن روز بوده‌ایم. قدم‌ها:

1. یک «نقطه‌ی شروع» (origin یا cutoff) انتخاب می‌کنیم.
2. مدل را فقط با داده‌های تا آن روز می‌سازیم.
3. 7 روز بعد را پیش‌بینی می‌کنیم و با واقعیت می‌سنجیم.
4. origin را یک هفته جلو می‌بریم و از قدم 2 تکرار می‌کنیم.

اینجا 120 origin داریم، یعنی `120 × 7 = 840` نقطه‌ی پیش‌بینی. این همان ایده‌ی `TimeSeriesSplit` و [cross-validation](12-glossary.md#term-cross-validation) زمانی در [فصل 1](01-stats-ml-fundamentals.md#cross-validation) است. تقسیم همیشه زمانی است و هرگز تصادفی نیست ([توضیح](01-stats-ml-fundamentals.md#temporal-split)).

> **یادآوری: split زمانی، leakage و cross-validation در این فصل**
>
> **چیست؟** در سری زمانی، آموزش همیشه روی روزهای قبل از `cutoff` است و آزمون روی روزهای بعد از آن. **leakage** یعنی اطلاعاتی از آینده به مدل نشت کند. **cross-validation** یعنی چند بار آزمودن، نه یک بار.
>
> **چرا اینجا؟** در production آینده را نمی‌بینیم. اگر روزها را تصادفی قاطی کنیم، روز قبل و بعد از یک روز آزمون در آموزش است و چون روزهای کنار هم شبیه‌اند (در جدول بخش «backtest پایه»، خطای naive برای روز اول افق فقط 6.5 میکروگرم است)، مدل بهتر از واقعیت به نظر می‌آید.
>
> **چطور؟** 120 origin داریم و فاصله‌ی هرکدام یک هفته است. اولین cutoff برابر 2019-12-01 است: مدل فقط تا همان روز را می‌بیند و 7 روز بعد را پیش‌بینی می‌کند. بعد cutoff یک هفته جلو می‌رود. جمعاً `120 × 7 = 840` نقطه‌ی پیش‌بینی داریم.
>
> برای جزئیات بیشتر: [فصل 1، split زمانی](01-stats-ml-fundamentals.md#temporal-split)، [data leakage](01-stats-ml-fundamentals.md#leakage) و [cross-validation](01-stats-ml-fundamentals.md#cross-validation)

**خودآزمایی:** چرا روزهای test را تصادفی انتخاب نمی‌کنیم؟

</div>

<details dir="rtl">
<summary dir="rtl">جواب</summary>

<div dir="rtl">

چون مدل در آموزش روزهای نزدیک به روز آزمون را می‌بیند و تقریباً آن را حفظ می‌کند. این در production ممکن نیست و امتیاز خوش‌بینانه می‌شود.

</div>

</details>

<a id="error-metrics"></a>

<div dir="rtl">

### معیارهای خطا

</div>

<div dir="rtl">

(توضیح کامل‌تر: [معیارهای رگرسیون](01-stats-ml-fundamentals.md#regression-metrics).) مثال کوچک: چهار روز، با مقدار واقعی `y = [108, 130, 95, 118]` و پیش‌بینی `f = [104, 126, 92, 112]`. خطاهای مطلق `[4, 4, 3, 6]` هستند.

- **MAE** (میانگین خطای مطلق): `(4+4+3+6)/4 = 4.25`. واحدش همان واحد داده است.
- **WAPE** (جمع خطاهای مطلق تقسیم بر جمع مقدارهای واقعی): `17/451 ≈ 0.038`. یعنی «خطا چند درصد از کل است». MAPE (میانگینِ «خطای مطلق هر روز تقسیم بر مقدار واقعی همان روز») وقتی مقدار واقعیِ یک روز به صفر نزدیک شود منفجر می‌شود (مثلاً مقدار واقعی 0.5 و خطای 4 یعنی خطای 800 درصد)؛ WAPE به‌خاطر جمع‌کردن اول، چنین مشکلی ندارد.
- **sMAPE:** میانگینِ `2|y-f| / (|y|+|f|)` روی همه‌ی روزها؛ نسخه‌ی متقارن‌شده‌ی درصد خطا. در مثال: چهار روز `2·4/212 = 0.0377`، `2·4/256 = 0.0312`، `2·3/187 = 0.0321` و `2·6/230 = 0.0522` می‌دهند و میانگین `0.0383` است، یعنی حدود 3.8 درصد. هرچند s در نامش یعنی «متقارن»، باز هم بی‌نقص نیست: وقتی هر دو کوچک‌اند مخرج کوچک می‌شود و خطا بزرگ به نظر می‌رسد، و پیش‌بینیِ زیادی بالا را کمتر از پیش‌بینیِ زیادی پایین جریمه می‌کند (مثلاً اگر واقعی 100 باشد، پیش‌بینی 120 خطای `40/220 = 18%` می‌گیرد، اما پیش‌بینی 80 خطای `40/180 = 22%`)؛ برای همین بعضی تیم‌ها WAPE یا MASE را ترجیح می‌دهند.
- **MASE:** خطای ما را با خطای روش «همان روز هفته‌ی قبل» روی تاریخچه مقایسه می‌کند: MAE پیش‌بینی ما تقسیم بر MAE روش seasonal naive روی داده‌ی گذشته. کمتر از 1 یعنی از seasonal naive بهتر هستیم. (در [فصل 1](01-stats-ml-fundamentals.md#regression-metrics) مقیاس را با naive ساده، یعنی «مقدار قبلی»، دیدی؛ اینجا چون سری هفتگی است، مقیاس را با «همان روز هفته‌ی قبل» می‌گیریم و ایده همان است.) فرض کن در همین مثال MAE روش seasonal naive روی داده‌ی گذشته 3.5 بوده است؛ آن‌وقت `MASE = 4.25 / 3.5 = 1.214` می‌شود و این پیش‌بینی از seasonal naive بدتر بوده است (محاسبه‌ی کامل در تمرین 1).

</div>

![مثال چهارروزه‌ی مقدار واقعی و پیش‌بینی با خطای هر روز و MAE و WAPE و MASE](figures/ch05_error_metrics.png)

<div dir="rtl">

> **یادآوری: MAE، WAPE و MASE در این فصل**
>
> **چیست؟** MAE میانگین اندازه‌ی خطاست و واحد داده را دارد. WAPE کل خطا را به کل مقدار واقعی نسبت می‌دهد و درصد می‌شود. MASE خطای ما را با خطای seasonal naive روی گذشته مقایسه می‌کند. در مثال چهارروزه `MAE = 4.25` و `WAPE = 17 / 451 = 0.038` شد.
>
> **چرا اینجا؟** باید چند مدل را روی یک سری مقایسه کنیم و به یک «عدد واحد» نیاز داریم. دام: MAPE وقتی مقدار واقعی نزدیک صفر باشد منفجر می‌شود، برای همین WAPE را ترجیح می‌دهیم.
>
> **چطور؟** تابع `score_table` چهار معیار (MAE، WAPE، sMAPE و MASE) را روی 840 نقطه حساب می‌کند. برای Naive نتیجه `MAE = 9.946`، `WAPE = 0.319` و `MASE = 0.890` است.
>
> برای جزئیات بیشتر: [فصل 1، معیارهای رگرسیون](01-stats-ml-fundamentals.md#regression-metrics)

**خودآزمایی:** `MASE = 0.890` برای Naive یعنی چه؟

</div>

<details dir="rtl">
<summary dir="rtl">جواب</summary>

<div dir="rtl">

یعنی خطای Naive حدود 11 درصد کمتر از خطای seasonal naive روی داده‌ی گذشته است (`1 - 0.890 = 0.110`). چون کمتر از 1 است، Naive از آن baseline بهتر است.

</div>

</details>

<a id="sec-3"></a>

<div dir="rtl">

## داده: PM2.5 روزانه‌ی تهران

</div>

<!-- data-box: tehran-pm25, bike-sharing -->

<div dir="rtl">

**داده‌ها.** دانلود و بررسی [SHA-256](12-glossary.md#term-sha-256) با یک دستور انجام می‌شود (اسکریپت‌ها خودشان هم در صورت نبودن داده آن را می‌گیرند). جزئیات هر مجموعه‌داده:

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

| `bike-sharing` | Bike Sharing (Capital Bikeshare, Washington DC) (en) |
|---|---|
| Source page | <https://archive.ics.uci.edu/dataset/275/bike+sharing+dataset> |
| Direct file URL | <https://archive.ics.uci.edu/static/public/275/bike+sharing+dataset.zip> |
| Licence | CC BY 4.0 - <https://creativecommons.org/licenses/by/4.0/> |
| Size | 280.0 KB download, 1.2 MB on disk |
| Command | `uv run python code/get_data.py bike-sharing` |
| Manual download | save as `data/bike-sharing/bike+sharing+dataset.zip`; then unzip it inside `data/bike-sharing/` and delete the zip, so that these files exist: `Readme.txt`, `day.csv`, `hour.csv` |
| Offline copy | `datasets/bike-sharing/` is tracked in git (the licence allows redistribution), so the scripts also work offline |

<div dir="rtl">

اگر دانلود خودکار جواب نداد (فیلتر، proxy، آفلاین)، فایل‌ها را با مرورگر از «Direct file URL» بگیر و دقیقاً در مسیر `data/<name>/` بگذار (اگر فایل zip است، آن را داخل همان پوشه باز کن)؛ بعد `uv run python code/get_data.py --verify` را اجرا کن تا هش فایل‌ها چک شود. نسخه‌ی آفلاین مجموعه‌داده‌هایی که مجوزشان اجازه می‌دهد در پوشه‌ی `datasets/` هست و اسکریپت‌ها در نبود `data/` خودکار از آن استفاده می‌کنند.

</div>

<!-- /data-box -->

<div dir="rtl">

سری ساعتی همان است که در [فصل 4](04-anomaly-detection.md) دیدی. برای پیش‌بینی روزانه، هر روز را با **میانگین ساعت‌هایش** نشان می‌دهیم. «روز» در اینجا روز تقویمیِ ساعت‌های فایل است (از 00:00 تا 23:00 همان برچسب‌ها). همان‌طور که در [تاریخ، منطقه‌ی زمانی و DST](04-anomaly-detection.md#timezone-dst) شمردیم، فایل naive است و هر یک از 4018 روزش دقیقاً 24 ردیف دارد، پس هیچ روزی 23 یا 25 ساعته نیست و میانگین‌گیری روزانه از تغییر ساعت خراب نمی‌شود. اگر داده‌ی خودت UTC یا ساعت دیواری با DST باشد، قبل از `resample` آن را به یک منطقه‌ی ثابت ببر.

یک قاعده‌ی حداقل داده داریم (این «پوشش» به معنای سهم ساعت‌های موجود در یک روز است، نه coverage بازه‌ی بخش 6): اگر از 24 ساعت یک روز کمتر از 18 ساعت داده داشته باشیم، آن روز را «گمشده» می‌گیریم، چون میانگینی که فقط از چند ساعت ساخته شده نماینده‌ی کل روز نیست. در بازه‌ی استفاده‌شده (از سال 1392؛ سال‌های 2011 و 2012 حدود 10 درصد ساعت خالی دارند، [فصل 4](04-anomaly-detection.md)) هیچ روزی این قاعده را نقض نمی‌کند. با این حال کد با یک `assert` (دستوری که اگر شرطش برقرار نباشد برنامه را متوقف می‌کند) مطمئن می‌شود روزی گمشده نباشد، چون مدل‌ها سری بدون حفره می‌خواهند. در همین کد، `h.pm25.resample("D")` ردیف‌های ساعتی را برای هر روز تقویمی یک گروه می‌کند (با `.mean()` میانگین و با `.count()` تعداد ساعت‌های موجود آن روز)، و `.where(شرط)` جایی که شرط برقرار نیست `NaN` می‌گذارد.

جدول نهایی «بلند» است: برای هر روز یک سطر با این ستون‌ها:

- `unique_id`: نام سری.
- `ds`: تاریخ.
- `y`: مقدار.

`statsforecast` این سه نام را دقیقاً با همین املا می‌خواهد. با `unique_id` می‌تواند چند سری را در یک جدول نگه دارد.

یک نکته‌ی مهم: ستون `event` را هم می‌سازیم. این ستون برای 1 تا 13 فروردین (تعطیلات نوروز، تا سیزده‌به‌در) برابر 1 است. تقویم از قبل معلوم است، پس برای روزهای آینده هم می‌شود از آن استفاده کرد.

</div>

```python
"""Chapter 05 - data loading and the rolling-origin backtest.

Main example : Tehran daily PM2.5 (Persian-context series, 9 years)   -> name "pm25"
Second example: UCI Bike Sharing daily totals (2 years)               -> name "bike"

Run:  uv run python code/ch05_backtest.py
Other ch05 scripts import the loaders, `get_cv` and the metric helpers from here.
"""
from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
from statsforecast import StatsForecast
from statsforecast.models import MSTL, AutoETS, Naive, SeasonalNaive

from ch04_pm25 import load_pm25_hourly
from common import dataset_file, out_dir

warnings.filterwarnings("ignore")  # statsforecast is chatty about short series

# One entry per dataset: horizon H, step between forecast origins, number of origins, training length cap.
CONFIGS = {
    "pm25": dict(H=7, STEP=7, N_WINDOWS=120, INPUT_SIZE=1095),   # 120 weekly origins = the last 2.3 years
    "bike": dict(H=14, STEP=7, N_WINDOWS=24, INPUT_SIZE=None),
}
MIN_HOURS = 18                    # a day counts only if at least 18 of its 24 hourly values exist
MODELS = ["Naive", "SeasonalNaive", "AutoETS", "MSTL"]


def load_pm25_daily() -> pd.DataFrame:
    """Daily mean PM2.5 of Tehran (long format: unique_id, ds, y) from 2013-03-21 (1 Farvardin 1392)."""
    h = load_pm25_hourly()
    h = h[h.timestamp >= "2013-03-21"].set_index("timestamp")
    g = h.pm25.resample("D")
    daily = g.mean().where(g.count() >= MIN_HOURS)       # too few hours -> the day is missing, not a biased mean
    jal = h[["jm", "jd"]].resample("D").first()
    assert daily.notna().all(), "missing days would need an explicit gap policy"
    return pd.DataFrame({
        "unique_id": "pm25", "ds": daily.index, "y": daily.to_numpy(),
        # Nowruz holidays: 1..13 Farvardin (a scheduled event, known years in advance)
        "event": ((jal.jm == 1) & (jal.jd <= 13)).to_numpy().astype(int),
    })


def load_bike() -> pd.DataFrame:
    day = pd.read_csv(dataset_file("bike-sharing", "day.csv"), parse_dates=["dteday"])
    return pd.DataFrame({"unique_id": "bike", "ds": day.dteday, "y": day.cnt.astype(float), "event": day.holiday})


def load(name: str) -> pd.DataFrame:
    return {"pm25": load_pm25_daily, "bike": load_bike}[name]()


def get_cv(df: pd.DataFrame, name: str) -> pd.DataFrame:
    """Rolling-origin cross-validation of the four statsforecast models (cached in outputs/)."""
    cache = out_dir() / f"ch05_cv_{name}.csv"
    if cache.exists():
        return pd.read_csv(cache, parse_dates=["ds", "cutoff"])
    c = CONFIGS[name]
    sf = StatsForecast(
        models=[
            Naive(),
            SeasonalNaive(season_length=7),
            AutoETS(season_length=7),
            # MSTL = Multiple Seasonal-Trend decomposition using LOESS: weekly + yearly seasonality
            # are removed, the remaining trend is forecast with ETS (no season).
            MSTL(season_length=[7, 365], trend_forecaster=AutoETS(model="ZZN")),
        ],
        freq="D",
        n_jobs=1,
    )
    cv = sf.cross_validation(df=df[["unique_id", "ds", "y"]], h=c["H"], step_size=c["STEP"],
                             n_windows=c["N_WINDOWS"], input_size=c["INPUT_SIZE"])
    cv.to_csv(cache, index=False)
    return cv


# ---------------------------------------------------------------- metrics
def wape(y, f) -> float:
    return float(np.abs(y - f).sum() / np.abs(y).sum())


def smape(y, f) -> float:
    return float(np.mean(2 * np.abs(y - f) / (np.abs(y) + np.abs(f))))


def mase_window(y, f, history: np.ndarray, m: int = 7) -> float:
    """MAE of the forecast divided by the in-sample MAE of the seasonal-naive forecast."""
    scale = np.mean(np.abs(history[m:] - history[:-m]))
    return float(np.mean(np.abs(y - f)) / scale)


def score_table(cv: pd.DataFrame, df: pd.DataFrame, models=MODELS) -> pd.DataFrame:
    rows = []
    for m in models:
        mases = []
        for cutoff, g in cv.groupby("cutoff"):
            history = df.loc[df.ds <= cutoff, "y"].to_numpy()
            mases.append(mase_window(g.y.to_numpy(), g[m].to_numpy(), history))
        rows.append({
            "model": m,
            "MAE": float(np.abs(cv.y - cv[m]).mean()),
            "WAPE": wape(cv.y, cv[m]),
            "sMAPE": smape(cv.y, cv[m]),
            "MASE": float(np.mean(mases)),
        })
    return pd.DataFrame(rows).set_index("model")


def main() -> None:
    df = load("pm25")
    print(f"{len(df)} days: {df.ds.min().date()} .. {df.ds.max().date()}  "
          f"(mean {df.y.mean():.1f}, min {df.y.min():.1f}, max {df.y.max():.1f} ug/m3)")
    cv = get_cv(df, "pm25")
    cutoffs = sorted(cv.cutoff.unique())
    print(f"{len(cutoffs)} windows, first cutoff {pd.Timestamp(cutoffs[0]).date()}, "
          f"last cutoff {pd.Timestamp(cutoffs[-1]).date()}, rows {len(cv)}")
    print(score_table(cv, df).round(3).to_string())

    # How does error grow with the horizon? (day 1 .. day 7 after the cutoff)
    cv = cv.assign(step=(cv.ds - cv.cutoff).dt.days)
    print("\nMAE (ug/m3) by horizon day")
    by_step = cv.groupby("step").apply(
        lambda g: pd.Series({m: np.abs(g.y - g[m]).mean() for m in MODELS}), include_groups=False
    )
    print(by_step.loc[[1, 3, 7]].round(1).to_string())


if __name__ == "__main__":
    main()
```

<div dir="rtl">

### چه چیزی داخل این سری است؟

قبل از مدل‌سازی، سری را با MSTL تجزیه می‌کنیم تا ببینیم چه چیزهایی داخلش است. این کار را روی `log(y)` انجام می‌دهیم (لگاریتم طبیعی هر مقدار، با `np.log`). دلیلش این است که لگاریتم ضرب را به جمع تبدیل می‌کند: اثری مثل «1.3 برابر» در لگاریتم یک مقدار ثابت جمع‌شونده می‌شود. پس به‌جای «`+10`» که برای روز تمیز و روز پرآلودگی معنای متفاوتی دارد، با درصد کار می‌کنیم. برگشت به واحد اصلی با `np.exp` است که وارونه‌ی `log` است: `exp(log(25)) = 25`.

خروجی زیر `std` (انحراف معیار) هر مؤلفه را می‌دهد؛ هرچه بزرگ‌تر، آن مؤلفه سهم بیشتری در نوسان سری دارد. `asfreq("D")` به pandas می‌گوید فاصله‌ی روزانه را صریحاً در نظر بگیرد (روزی که نباشد `NaN` می‌شود؛ اینجا هیچ روزی نمی‌افتد). اجرا: `uv run python code/ch05_decompose.py` (اینجا MSTL از `statsmodels` است؛ در بخش بعد همین نام از `statsforecast` می‌آید). این دو فقط هم‌نام‌اند: `statsmodels.tsa.seasonal.MSTL` فقط **تجزیه** می‌کند (روند، فصل‌ها، باقی‌مانده) و پیش‌بینی نمی‌دهد. `statsforecast.models.MSTL` تجزیه را انجام می‌دهد **و** پیش‌بینی هم می‌سازد: هر فصل را با seasonal naive جلو می‌برد و روند را با `trend_forecaster` پیش‌بینی می‌کند.

> **یادآوری: انحراف معیار (std) در این فصل**
>
> **چیست؟** std می‌گوید مقدارها معمولاً چقدر از میانگین خودشان فاصله دارند. std کوچک یعنی تقریباً ثابت، std بزرگ یعنی پرنوسان.
>
> **چرا اینجا؟** می‌خواهیم بدانیم کدام جزء سری (روند، هفته، سال، باقی‌مانده) سهم بیشتری در نوسان دارد، تا فقط جزء مهم را مدل کنیم. دام: std روی `log(y)` به شکل «درصد» خوانده می‌شود، نه به شکل میکروگرم.
>
> **چطور؟** کد `res.seasonal['seasonal_7'].std()` را برای هر جزء حساب می‌کند. برای الگوی هفتگی `0.094` و برای سالانه `0.244` درمی‌آید. چون `exp(0.094) = 1.099`، اثر روز هفته حدود 10 درصد بالا و پایین می‌رود (میانگین هر روز هفته فقط بین 0.94 و 1.04 است؛ std بزرگ‌تر شده چون MSTL اجازه می‌دهد الگو در طول سال‌ها کمی تغییر کند). چون `exp(0.244) = 1.276`، اثر فصل سال حدود 28 درصد است.
>
> برای جزئیات بیشتر: [فصل 1، variance و std](01-stats-ml-fundamentals.md#variance-std)

**خودآزمایی:** کدام چرخه ارزش مدل‌کردن بیشتری دارد، هفتگی یا سالانه؟

</div>

<details dir="rtl">
<summary dir="rtl">جواب</summary>

<div dir="rtl">

چرخه‌ی سالانه، چون std آن (0.244) بیشتر از هفتگی (0.094) است و اثرش روی غلظت بزرگ‌تر است. یک احتیاط: این فقط «سهم در نوسان» را می‌گوید. برای پیش‌بینی 7 روز بعد، سطح همین چند روز اخیر بخش بزرگی از اثر فصل را از قبل در خودش دارد (به همین دلیل Naive در جدول backtest برنده شد)، پس سود واقعی مدل‌کردن چرخه‌ی سالانه باید در backtest اندازه گرفته شود.

</div>

</details>

```python
"""Chapter 05 - what is inside the series? Decomposition with statsmodels MSTL (weekly + yearly seasonality).

We work on log(y): effects of weather and season are multiplicative ("x1.4"), and in logs they become additive.
"""
from __future__ import annotations

import numpy as np
from statsmodels.tsa.seasonal import MSTL

from ch05_backtest import load


def main() -> None:
    df = load("pm25")
    y = np.log(df.set_index("ds").y.asfreq("D"))
    res = MSTL(y, periods=(7, 365)).fit()
    print(f"std of log(y):                 {y.std():.3f}")
    print(f"std of the weekly component:   {res.seasonal['seasonal_7'].std():.3f}")
    print(f"std of the yearly component:   {res.seasonal['seasonal_365'].std():.3f}")
    print(f"std of the trend:              {res.trend.std():.3f}")
    print(f"std of the remainder:          {res.resid.std():.3f}")

    names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    wk = np.exp(res.seasonal["seasonal_7"].groupby(y.index.day_of_week).mean())
    print("\nweekly pattern, multiplier vs an average day:   " + "  ".join(f"{n} {v:.2f}" for n, v in zip(names, wk)))
    yr = np.exp(res.seasonal["seasonal_365"].groupby(y.index.month).mean())
    print("yearly pattern, multiplier by Gregorian month:  " + "  ".join(f"{m} {v:.2f}" for m, v in yr.items()))
    tr = np.exp(res.trend).resample("YS").mean()
    print("\nyearly level (exp of the trend, ug/m3):  " + "  ".join(f"{d.year} {v:.1f}" for d, v in tr.items()))


if __name__ == "__main__":
    main()
```

```text
std of log(y):                 0.392
std of the weekly component:   0.094
std of the yearly component:   0.244
std of the trend:              0.113
std of the remainder:          0.260

weekly pattern, multiplier vs an average day:   Mon 1.02  Tue 1.04  Wed 1.04  Thu 1.02  Fri 0.94  Sat 0.96  Sun 0.99
yearly pattern, multiplier by Gregorian month:  1 1.23  2 1.03  3 0.79  4 0.73  5 0.79  6 1.00  7 1.06  8 0.99  9 1.03  10 1.03  11 1.15  12 1.37

yearly level (exp of the trend, ug/m3):  2013 37.4  2014 34.4  2015 31.9  2016 30.9  2017 31.2  2018 27.7  2019 25.9  2020 27.3  2021 28.7  2022 28.1
```

<div dir="rtl">

- **چرخه‌ی سالانه قوی‌ترین مؤلفه است** (انحراف معیار یا std برابر 0.244): ژانویه 1.23 برابر و دسامبر 1.37 برابر یک ماه میانگین است، در حالی که مارس تا مه فقط 0.73 تا 0.79 است (ماه‌ها میلادی‌اند).
- **چرخه‌ی هفتگی ضعیف است** (std برابر 0.094): جمعه 0.94 و سه‌شنبه و چهارشنبه 1.04 است.
- **روند** از 37.4 در سال 2013 به 25.9 در سال 2019 پایین آمده و بعد کمی بالا رفته است. چرا این اعداد از میانگین ساده‌ی همان سال کوچک‌ترند؟ لگاریتم، عددهای خیلی بزرگ (مثل 100) را فشرده می‌کند؛ پس میانگین در فضای لگاریتمی بیشتر به وسط داده‌ها (میانه یا median) نزدیک است تا میانگین معمولی. وقتی با `exp` به واحد اصلی برمی‌گردیم، به آن **میانگین هندسی** می‌گویند که همیشه از میانگین حسابی کمتر یا مساوی است (مثلاً برای دو روز `10` و `100`، میانگین حسابی `55` است ولی میانگین هندسی `sqrt(1000) = 31.6`). به همین دلیل، `exp` یک پیش‌بینی لگاریتمی بیشتر به median نزدیک است تا به میانگین.
- **باقی‌مانده‌ی بزرگ** (0.260) یعنی بخش بزرگی از نوسان روزانه را روند و فصل‌ها توضیح نمی‌دهند؛ احتمالاً به آب‌وهوا و رویدادهای روزانه مربوط است (این را در داده‌ی ما نمی‌توانیم بررسی کنیم). همین نشان می‌دهد چرا پیش‌بینی سخت است و چرا انتظار داریم baseline ساده در این سری قوی باشد.

</div>

<a id="sec-4"></a>

<div dir="rtl">

## 1. backtest پایه

</div>

<div dir="rtl">

اسکریپتی که بالا دیدی همین کار را می‌کند: داده را می‌خواند (`load`)، چهار مدل را از `statsforecast` روی 120 origin اجرا می‌کند (`get_cv`) و چهار معیار را حساب می‌کند (`score_table`). با `uv run python code/ch05_backtest.py` اجرایش کن (همه‌ی اسکریپت‌های این فصل همین شکل را دارند: `code/ch05_<نام>.py`). اجرای اول چند دقیقه طول می‌کشد (نتیجه در `outputs/` ذخیره می‌شود و اجرای بعدی فوری است).

دو نکته درباره‌ی کد:

- هر origin مدل را فقط با 3 سال (1095 روز) آخر می‌سازد (`input_size`)؛ هم برای سرعت و هم چون داده‌ی خیلی قدیمی کمتر به کار می‌آید. توجه: مدل سبک بخش بعد (`ch05_light.py`) برعکس از **همه‌ی** تاریخچه تا `cutoff` استفاده می‌کند. این را سنجیدیم: اگر مدل سبک را هم به 1095 روز محدود کنیم، WAPE کل از 0.267 به 0.261 می‌رسد (کمی بهتر)، ولی اثر ستون نوروز از بین می‌رود (WAPE روزهای نوروز با ستون 0.420 و بدون آن 0.408)، چون در سه سال فقط سه دوره‌ی نوروز هست. پس بیشتر بودن داده به مدل سبک «برتری ناعادلانه» نمی‌دهد، فقط ستون رویداد را قابل‌یادگیری می‌کند.
- آرگومان‌های `cross_validation`: `h=7` افق، `step_size=7` فاصله‌ی دو origin (یک هفته)، `n_windows=120` تعداد origin، `input_size=1095` سقف طول تاریخچه. در `StatsForecast(...)`، `freq="D"` یعنی داده روزانه است و `n_jobs=1` یعنی بدون موازی‌سازی. `season_length=7` در `SeasonalNaive` و `AutoETS` یعنی دوره‌ی فصل 7 روز است، و `season_length=[7, 365]` در MSTL یعنی دو فصل هفتگی و سالانه.
- در `MSTL(...)`، `AutoETS(model="ZZN")` یعنی «خطا و روند را خودت انتخاب کن (`Z`) و فصل نداشته باش (`N`)»، چون فصل‌ها را MSTL خودش جدا کرده است. LOESS روش هموارسازی‌ای است که MSTL با آن روند و فصل‌ها را از هم جدا می‌کند.

</div>

```text
3287 days: 2013-03-21 .. 2022-03-20  (mean 32.7, min 7.2, max 115.3 ug/m3)
120 windows, first cutoff 2019-12-01, last cutoff 2022-03-13, rows 840
                  MAE   WAPE  sMAPE   MASE
model                                     
Naive           9.946  0.319  0.315  0.890
SeasonalNaive  11.530  0.370  0.342  1.031
AutoETS        10.277  0.330  0.308  0.920
MSTL           10.441  0.335  0.334  0.934

MAE (ug/m3) by horizon day
      Naive  SeasonalNaive  AutoETS  MSTL
step                                     
1       6.5           12.5      6.5   7.4
3      11.2           12.5     11.3  11.8
7      11.4           11.4     12.4  11.4
```

<div dir="rtl">

### خواندن نتیجه

- **Naive از seasonal naive، AutoETS و MSTL بهتر است** (WAPE برابر 0.319 در برابر 0.370، 0.330 و 0.335). این یافته‌ی مهمی است: مدل‌های «پیچیده‌تر» اینجا چیزی اضافه نکرده‌اند. جدول افق سرنخی می‌دهد: در روز اول، خطای naive و AutoETS هر دو 6.5 است، یعنی غلظت امروز به دیروز بسیار نزدیک است؛ و چون الگوی هفتگی ضعیف است، «همان روز هفته‌ی قبل» اطلاعات خوبی نیست. (این توضیح یک فرضیه‌ی معقول است، نه چیزی که جداگانه آزمایش کرده باشیم.)
- **MASE را به‌طور متفاوتی جمع می‌کنیم:** MAE و WAPE و sMAPE روی همه‌ی نقطه‌های همه‌ی پنجره‌ها یک‌جا حساب می‌شوند، ولی چون نوسان تاریخچه در هر پنجره کمی فرق دارد، MASE برای **هر پنجره جدا** (با مقیاس seasonal naive از تاریخچه‌ی تا `cutoff` همان پنجره) حساب و بعد میانگین‌گیری می‌شود (`mase_window` و `np.mean(mases)` در `score_table`). به همین دلیل عدد MASE دقیقاً از تقسیم ستون MAE بر یک عدد ثابت به دست نمی‌آید؛ ترتیب مدل‌ها معمولاً یکی است ولی مستقیم از نسبت ستون‌های جدول حساب نمی‌شود.
- **MASE برای Naive برابر 0.890 است**، یعنی از seasonal naive روی داده‌ی گذشته بهتر است؛ چون seasonal naive برای این داده baseline ضعیفی است.
- **خطا با افق بالا می‌رود:** برای Naive از 6.5 در روز اول به 11.4 در روز هفتم می‌رسد؛ و در روز هفتم چهار مدل بین 11.4 و 12.4 هستند، یعنی تقریباً به هم نزدیک می‌شوند. (Seasonal naive از همان روز اول حدود 12 است، چون به یک هفته‌ی قبل نگاه می‌کند و افق برایش فرقی نمی‌کند.)
- sMAPE و WAPE همیشه ترتیب یکسانی نمی‌دهند (AutoETS در sMAPE بهترین است، در WAPE نه). معیاری را انتخاب کن که با تصمیم کسب‌وکار هم‌خوان‌تر است و پیش از دیدن نتیجه آن را ثابت کن.

</div>

<a id="sec-5"></a>

<div dir="rtl">

## 2. ETS با statsmodels

</div>

<div dir="rtl">

`statsmodels` هم خانواده‌ی ETS را دارد (کلاس `ETSModel`). مزیتش این است که ساختار مدل را دقیقاً خودمان انتخاب می‌کنیم و می‌توانیم بازه‌ی پیش‌بینی پارامتریک بگیریم (بازه‌ای که از فرض نرمال‌بودن خطا ساخته می‌شود). اجرا: `uv run python code/ch05_statsmodels_ets.py`. باز هم روی `log(y)` کار می‌کنیم، چون اثرها ضربی‌اند. سه پیکربندی را مقایسه می‌کنیم:

- `A,N,N`: فقط سطح.
- `A,N,A`: سطح و الگوی هفتگی.
- `A,Ad,A`: مثل قبلی، ولی با روند «میرا» (damped)؛ روندی که هر روز ضعیف‌تر می‌شود تا پیش‌بینی بی‌نهایت بالا یا پایین نرود.

در کد، `.fit(disp=False)` مدل را برازش می‌کند بدون چاپ مراحل، `.forecast(7)` هفت روز بعد را می‌دهد، و `summary_frame(alpha=0.2)` بازه‌ی پیش‌بینی با سطح `1 - 0.2 = 80` درصد می‌سازد.

نکته: وقتی پیش‌بینی را در مقیاس لگاریتمی با `exp` به مقیاس اصلی برمی‌گردانیم، **[median](12-glossary.md#term-median)** پیش‌بینی را به دست می‌آوریم، نه میانگین؛ و median کمی پایین‌تر از میانگین واقعی است.

</div>

```python
"""Chapter 05 - the same rolling-origin backtest with statsmodels ETSModel (Holt-Winters family).

We model log(y): PM2.5 changes multiplicatively (a smog day is "x1.5", not "+15"), and in log space an
ADDITIVE ETS model is a multiplicative one in the original units.
"""
from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
from statsmodels.tsa.exponential_smoothing.ets import ETSModel

from ch05_backtest import CONFIGS, get_cv, load, wape

warnings.filterwarnings("ignore")
C = CONFIGS["pm25"]

CONFIGS_ETS = {
    # name: (trend, damped_trend, seasonal)
    "A,N,N  (level only)": (None, False, None),
    "A,N,A  (level + weekly season)": (None, False, "add"),
    "A,Ad,A (damped trend + weekly season)": ("add", True, "add"),
}


def fit(y_log: pd.Series, trend, damped, seasonal):
    model = ETSModel(y_log, error="add", trend=trend, damped_trend=damped,
                     seasonal=seasonal, seasonal_periods=7 if seasonal else None)
    return model.fit(disp=False)


def main() -> None:
    df = load("pm25")
    cv = get_cv(df, "pm25")
    cutoffs = sorted(cv.cutoff.unique())
    series = df.set_index("ds").y.asfreq("D")
    log_y = np.log(series)

    # 1) which configuration does the information criterion like on the last training set?
    last_train = log_y[log_y.index <= cutoffs[-1]].iloc[-C["INPUT_SIZE"]:]
    print("AIC on the last training window (lower is better)")
    for name, (t, d, s) in CONFIGS_ETS.items():
        print(f"  {name:40s} AIC={fit(last_train, t, d, s).aic:9.1f}")

    # 2) rolling-origin backtest on the same windows as the statsforecast cross_validation
    preds = {name: [] for name in CONFIGS_ETS}
    truth = []
    for c in cutoffs:
        train = log_y[log_y.index <= c].iloc[-C["INPUT_SIZE"]:]
        truth.append(series[(series.index > c) & (series.index <= c + pd.Timedelta(days=C["H"]))])
        for name, (t, d, s) in CONFIGS_ETS.items():
            preds[name].append(np.exp(fit(train, t, d, s).forecast(C["H"])))
    y = pd.concat(truth)
    print(f"\nBacktest WAPE ({len(cutoffs)} windows x {C['H']} days), lower is better")
    for name in CONFIGS_ETS:
        print(f"  {name:40s} WAPE={wape(y.to_numpy(), pd.concat(preds[name]).to_numpy()):.3f}")
    print(f"  {'statsforecast AutoETS (for reference)':40s} WAPE={wape(cv.y, cv.AutoETS):.3f}")
    print(f"  {'Naive (for reference)':40s} WAPE={wape(cv.y, cv.Naive):.3f}")

    # 3) a parametric 80% interval from statsmodels for the last window
    res = fit(last_train, None, False, None)
    pred = res.get_prediction(start=len(last_train), end=len(last_train) + C["H"] - 1).summary_frame(alpha=0.2)
    print("\nFirst 3 days of the last forecast (A,N,N), with the 80% interval (back-transformed)")
    print(np.exp(pred[["mean", "pi_lower", "pi_upper"]]).head(3).round(1).to_string())


if __name__ == "__main__":
    main()
```

```text
AIC on the last training window (lower is better)
  A,N,N  (level only)                      AIC=    365.0
  A,N,A  (level + weekly season)           AIC=    355.7
  A,Ad,A (damped trend + weekly season)    AIC=    361.3

Backtest WAPE (120 windows x 7 days), lower is better
  A,N,N  (level only)                      WAPE=0.316
  A,N,A  (level + weekly season)           WAPE=0.318
  A,Ad,A (damped trend + weekly season)    WAPE=0.316
  statsforecast AutoETS (for reference)    WAPE=0.330
  Naive (for reference)                    WAPE=0.319

First 3 days of the last forecast (A,N,N), with the 80% interval (back-transformed)
            mean  pi_lower  pi_upper
2022-03-14  25.5      17.7      36.7
2022-03-15  25.5      15.5      41.8
2022-03-16  25.5      14.0      46.3
```

<div dir="rtl">

- معیار AIC (کمتر بهتر است) مدل `A,N,A` را ترجیح می‌دهد (355.7 در برابر 365.0 برای مدل فقط-سطح). ولی در **backtest** هر سه تقریباً یکسان‌اند (WAPE از 0.316 تا 0.318) و فقط هم‌سطح Naive (0.319) هستند. AIC و backtest همیشه یک چیز نمی‌گویند؛ backtest به تصمیم واقعی نزدیک‌تر است.
- `ETSModel` روی مقیاس لگاریتمی (0.316) کمی بهتر از `AutoETS` روی مقدار خام (0.330) است. این فقط یک مشاهده است، چون دو کتابخانه با تنظیمات و تبدیل متفاوت اجرا شده‌اند.
- بازه‌ی پارامتریک در مقیاس لگاریتمی نامتقارن می‌شود (17.7 تا 36.7 حول 25.5)، که برای مقدارهای مثبت منطقی‌تر از بازه‌ی متقارن است.

</div>

<a id="known-events"></a>

<div dir="rtl">

## 3. نوروز: رویداد شناخته‌شده را اول اندازه بگیر

</div>

<div dir="rtl">

تعطیلات نوروز (1 تا 13 فروردین) هر سال در همان تاریخ تقویمی می‌افتد، پس از قبل می‌دانیم کی می‌آید. اما آیا واقعاً روی PM2.5 اثر دارد؟ **قبل از اینکه چیزی به مدل بدهیم، اثرش را اندازه می‌گیریم.** برای هر سال:

1. میانگین 13 روز نوروز را حساب می‌کنیم.
2. یک دوره‌ی کنترل می‌گیریم: روزهای 25 تا 12 قبل از اول فروردین و روزهای 18 تا 30 بعد از اول فروردین. این روزها در همان فصل‌اند و چرخه‌ی آهسته‌ی سالانه را تا حدی خنثی می‌کنند.
3. نسبت میانگین نوروز به میانگین کنترل را «ratio» می‌نامیم. کمتر از 1 یعنی در نوروز آلودگی پایین‌تر بوده است.

اجرا: `uv run python code/ch05_events.py`. در کد، `.dt.normalize()` ساعت را صفر می‌کند تا فقط تاریخ بماند (برای گروه‌کردن ساعت‌های یک روز)، و `.agg(pm=("pm25", "mean"), ...)` برای هر گروه چند آمار نام‌دار می‌سازد.

</div>

```python
"""Chapter 05 - a known scheduled event: Nowruz (1-13 Farvardin, 21 March - 2 April).

Before we teach the model about an event we MEASURE it. For every Jalali year we compare the mean
PM2.5 of the 13 holiday days with a control period: the days -25..-12 before 1 Farvardin and +18..+30 after it.
(Control days sit in the same season, so the slow yearly pattern cancels out.)
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from ch04_pm25 import load_pm25_hourly


def main() -> None:
    h = load_pm25_hourly()
    h = h[h.timestamp >= "2013-03-21"]
    d = h.groupby(h.timestamp.dt.normalize()).agg(pm=("pm25", "mean"), jy=("jy", "first"), jm=("jm", "first"), jd=("jd", "first"))
    rows = []
    for t in d.index[(d.jm == 1) & (d.jd == 1)]:
        off = (d.index - t).days
        holiday = d.pm[(off >= 0) & (off <= 12)].mean()
        control = d.pm[((off >= -25) & (off <= -12)) | ((off >= 18) & (off <= 30))].mean()
        rows.append({"jalali_year": int(d.jy[t]), "holiday_mean": holiday, "control_mean": control, "ratio": holiday / control})
    r = pd.DataFrame(rows).set_index("jalali_year")
    print(r.round(2).to_string())
    print(f"\nmedian ratio = {r.ratio.median():.2f}, min = {r.ratio.min():.2f}, max = {r.ratio.max():.2f}, "
          f"years with ratio < 1: {(r.ratio < 1).sum()} of {len(r)}")

    # Which day-offsets form the dip? Median ratio of every day to its year's control mean.
    ctl = r.control_mean
    prof = {}
    for t in d.index[(d.jm == 1) & (d.jd == 1)]:
        for o in range(-4, 20):
            day = t + pd.Timedelta(days=o)
            if day in d.index:
                prof.setdefault(o, []).append(d.pm[day] / ctl[int(d.jy[t])])
    p = pd.Series({o: float(np.median(v)) for o, v in prof.items()}).sort_index()
    print("\nmedian ratio to control by day offset (0 = 1 Farvardin; day 12 = 13 Farvardin)")
    print(p.round(2).to_string())


if __name__ == "__main__":
    main()
```

```text
             holiday_mean  control_mean  ratio
jalali_year                                   
1392                25.50         36.01   0.71
1393                20.20         32.34   0.62
1394                16.03         29.71   0.54
1395                17.64         26.48   0.67
1396                16.04         29.16   0.55
1397                31.57         25.64   1.23
1398                12.50         19.61   0.64
1399                13.69         24.01   0.57
1400                24.53         25.88   0.95

median ratio = 0.64, min = 0.54, max = 1.23, years with ratio < 1: 8 of 9

median ratio to control by day offset (0 = 1 Farvardin; day 12 = 13 Farvardin)
-4     1.09
-3     0.85
-2     1.00
-1     0.67
 0     0.66
 1     0.56
 2     0.64
 3     0.57
 4     0.60
 5     0.77
 6     0.75
 7     0.54
 8     0.69
 9     0.61
 10    0.66
 11    0.60
 12    0.62
 13    0.60
 14    0.72
 15    0.73
 16    0.75
 17    0.86
 18    0.95
 19    0.99
```

![افت PM2.5 تهران در تعطیلات نوروز (1 تا 13 فروردین) در 8 سال از 9 سال و استثنای سال 1397](figures/ch05_nowruz_dip.png)

<div dir="rtl">

- در **8 سال از 9 سال** نسبت کمتر از 1 است. میانه‌ی نسبت‌ها 0.64 است، یعنی در نوروز PM2.5 حدود 36 درصد پایین‌تر از دوره‌ی کنترل بوده است.
- جدول میانه‌ی نسبت به تفکیک روز نشان می‌دهد افت از **آخرین روز اسفند (یک روز قبل از اول فروردین)** شروع می‌شود، تا حدود **سیزده‌به‌در (آفست 12)** ادامه دارد و بعد دوباره بالا می‌رود و در آفست 19 به حدود 1 می‌رسد.
- یک سال استثنا هست: 1397 با نسبت 1.23 (و 1400 با 0.95، تقریباً بدون اثر). علتش را از این داده نمی‌توانیم بفهمیم و نباید توضیحی بسازیم که شاهدی ندارد؛ فقط یادمان می‌ماند که «8 از 9» یعنی «همیشه» نه.
- فرضیه‌ی قابل‌قبول (نه اثبات‌شده): ترافیک شهر در این روزها کم می‌شود. داده‌ی ما ترافیک را ندارد.

</div>

<a id="ridge-light"></a>

<div dir="rtl">

## 4. یک مدل سبک: ridge روی ویژگی‌های تقویمی و سطح اخیر

</div>

<div dir="rtl">

حالا یک مدل **سبک** می‌سازیم. **رگرسیون خطی** یعنی پیش‌بینی یک عدد با جمع وزن‌دار ورودی‌ها:

</div>

```text
y ~ w1 * x1 + w2 * x2 + ...
```

![جدول ویژگی‌های مدل ridge: مقدارهای گذشته، ستون‌های تقویم روز هدف و هدف](figures/ch05_ridge_feature_table.svg)

<div dir="rtl">

وزن‌ها از داده یاد گرفته می‌شوند. مثلاً برای پیش‌بینی فردا، وزن `x1` (غلظت امروز) احتمالاً بزرگ می‌شود و وزن «آیا امروز جمعه است؟» کوچک.

**Ridge** همان رگرسیون خطی است، با این تفاوت که وزن‌های بزرگ را جریمه می‌کند تا مدل زیادی به داده‌ی آموزش نچسبد، یعنی [overfitting](12-glossary.md#term-overfitting) نکند ([توضیح](01-stats-ml-fundamentals.md#overfitting)). در کد `Ridge(alpha=1.0)` یعنی قدرت جریمه 1 است (بزرگ‌تر یعنی وزن‌های کوچک‌تر؛ این `alpha` با `α` در ETS ربطی ندارد). `StandardScaler` ستون‌ها را هم‌مقیاس می‌کند تا جریمه به همه‌ی ستون‌ها منصفانه اعمال شود. `make_pipeline(StandardScaler(), Ridge(...))` این دو گام را پشت‌سرهم می‌چیند تا یک `.fit` و یک `.predict` برای هر دو کافی باشد.

> **یادآوری: overfitting در این فصل**
>
> **چیست؟** مدل overfit می‌شود وقتی نویز روزهای آموزش را حفظ کند. روی آن روزها عالی است و روی روزهای تازه بد. نقطه‌ی مقابل underfit است: مدل آن‌قدر ساده است که الگوی واقعی را هم نمی‌گیرد.
>
> **چرا اینجا؟** PM2.5 روزانه نویز زیادی دارد: باقی‌مانده‌ی MSTL با std برابر 0.260 بزرگ‌ترین جزء سری است. بدون جریمه، وزن‌ها دنبال همین نویز می‌روند.
>
> **چطور؟** `Ridge(alpha=1.0)` وزن‌های بزرگ را جریمه می‌کند. در مثال کوچک پایین، وزن بهینه `w = 28 / (14 + alpha)` است و از `2.00` (بدون جریمه) به `1.87` (با `alpha = 1`) می‌رسد. backtest هم مدل را فقط روی روزهای دیده‌نشده می‌سنجد.
>
> برای جزئیات بیشتر: [فصل 1، overfitting و underfitting](01-stats-ml-fundamentals.md#overfitting)

**خودآزمایی:** در مثال کوچک، با `alpha = 14` وزن چقدر می‌شود و `alpha = 100` چه خطری دارد؟

</div>

<details dir="rtl">
<summary dir="rtl">جواب</summary>

<div dir="rtl">

وزن می‌شود `1.00`، یعنی نصف. با `alpha = 100` وزن `0.25` می‌شود و مدل تقریباً ورودی را نادیده می‌گیرد (underfit).

</div>

</details>

<div dir="rtl">

برای دیدن اثر جریمه، ساده‌ترین حالت را بگیر: یک ورودی `x = [1, 2, 3]`، هدف `y = [2, 4, 6]` و خط ساده‌ی `y = w * x` (فقط با یک شیب `w`، بدون عدد ثابت). فرمول وزن بهینه‌ی ridge در این حالت `w = (x·y) / (x·x + alpha)` است، با `x·y = 1×2 + 2×4 + 3×6 = 28` و `x·x = 1² + 2² + 3² = 14`. می‌بینی که `alpha` در مخرج است؛ پس هرچه بزرگ‌تر شود، وزن `w` را کوچک‌تر می‌کند:

</div>

```text
alpha = 0     ->  w = 28 / 14        = 2.00     (plain linear regression: fits the data exactly)
alpha = 1     ->  w = 28 / (14 + 1)  = 1.87
alpha = 14    ->  w = 28 / 28        = 1.00     (half the weight)
alpha = 100   ->  w = 28 / 114       = 0.25     (almost ignores the input)
```

<div dir="rtl">

هرچه `alpha` بزرگ‌تر، وزن به صفر نزدیک‌تر می‌شود. این برای وقتی خوب است که ورودی‌ها زیادند و به هم شبیه‌اند (اینجا `log y` امروز و میانگین هفت روز اخیر تقریباً یک چیزند): ridge وزن را بین آن‌ها تقسیم می‌کند و به عددهای بزرگ و ناپایدار نمی‌رسد. خطرش: `alpha` خیلی بزرگ مدل را به «تقریباً بدون ورودی» تبدیل می‌کند (underfit) و اگر ستون‌ها هم‌مقیاس نباشند، ستونی با اعداد بزرگ‌تر ناعادلانه کمتر جریمه می‌شود؛ برای همین `StandardScaler` لازم است.

برای هر افق `k` از 1 تا 7 یک مدل جدا می‌سازیم (روش **direct**: لازم نیست پیش‌بینی خودمان را دوباره به مدل بدهیم). هدف، `log(y)` در روز `t+k` است (`t` روز پیش‌بینی یا «امروز» است) و ورودی‌ها این‌ها هستند:

- `log y` امروز و میانگین `log y` در هفت روز اخیر (در کد `rolling(7).mean()`: میانگین پنجره‌ی متحرک هفت‌روزه)
- 2 [هارمونیک](12-glossary.md#term-harmonics) سالانه: به‌جای 12 ستون برای 12 ماه، الگوی نرمِ فصل‌ها را با موج‌های سینوسی (`sin` و `cos`) از «روز سال» می‌سازیم. هارمونیک اول یک موج ساده با یک قله و یک دره در سال است و هارمونیک دوم موجی با دو چرخه در سال تا شکل نامتقارن واقعی سال را دقیق‌تر بسازد؛ وجود هر دوی `sin` و `cos` به مدل اجازه می‌دهد قله‌ی موج را روی هر ماهی که لازم است جابه‌جا کند.
- روز هفته (6 ستون صفر و یک؛ مثلاً «آیا امروز سه‌شنبه است؟»)
- ستون `event` برای **روز هدف** (نوروز یا نه)، که از قبل معلوم است

مدل بدون ستون `event` را هم می‌سازیم (`LightNoEvent`) تا اثر آن را جدا بسنجیم. قاعده‌ی «فقط ورودی‌ای را به کار ببر که در لحظه‌ی پیش‌بینی معلوم است» همان **جلوگیری از [leakage](12-glossary.md#term-leakage)** است ([توضیح](01-stats-ml-fundamentals.md#leakage)): در `forecast_window` هر نمونه‌ی آموزش فقط روزهایی را می‌بیند که تا `cutoff` معلوم‌اند. یک نکته برای استفاده‌ی واقعی: ستون `event` روز هدف از قبل معلوم است، ولی در backtest آن را از خود جدول می‌خوانیم و روز هدف هنوز داخل جدول است. برای پیش‌بینی واقعی، روزهای هدف بعد از آخرین ردیف جدول‌اند و جست‌وجو در جدول چیزی پیدا نمی‌کند؛ برای همین تابع `event_flags` یا مقدار را از یک تابع تقویم (`future_event`) می‌گیرد، یا اگر روز در جدول نبود، خطای روشن می‌دهد، نه کرش گنگ با آرایه‌ی خالی. اجرا: `uv run python code/ch05_light.py` (اجرای اول چند دقیقه طول می‌کشد، چون مدل برای هر 120 پنجره و هر 7 افق ساخته می‌شود).

</div>

```python
"""Chapter 05 - a "light" model: direct multi-horizon ridge regression on log(y).

For every horizon k = 1..H we fit one small linear model
    log y(t+k) ~ log y(t) + mean(log y over the last 7 days) + yearly sin/cos (2 harmonics)
                 + weekday dummies + event flag of the TARGET day
Everything on the right-hand side is known when we forecast, so no recursion is needed.
The event flag (Nowruz holidays) is a scheduled event: it is known years in advance.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from ch05_backtest import CONFIGS, get_cv, load, score_table, wape

K_HARMONICS = 2


def calendar(ds: pd.Series, event: np.ndarray, use_event: bool) -> np.ndarray:
    """Features of the TARGET day (known in advance)."""
    doy = ds.dt.dayofyear.to_numpy()
    cols = []
    for k in range(1, K_HARMONICS + 1):
        cols += [np.sin(2 * np.pi * k * doy / 365.25), np.cos(2 * np.pi * k * doy / 365.25)]
    dow = ds.dt.day_of_week.to_numpy()
    cols += [(dow == d).astype(float) for d in range(1, 7)]   # Monday is the reference
    if use_event:
        cols.append(event.astype(float))
    return np.column_stack(cols)


def event_flags(dates: pd.Series, df: pd.DataFrame, future_event=None) -> np.ndarray:
    """Event flag of the target days. A real forecast goes beyond the last row of `df`, so the flag must
    come from a calendar function `future_event(dates)`; in a backtest the dates are still inside `df`."""
    if future_event is not None:
        return np.asarray(future_event(dates), dtype=int)
    known = df.set_index("ds").event.reindex(dates)
    if known.isna().any():
        raise ValueError("event flag unknown for dates after the data ends: pass future_event=<calendar function>")
    return known.to_numpy()


def forecast_window(df: pd.DataFrame, cutoff: pd.Timestamp, H: int, use_event: bool,
                    future_event=None) -> np.ndarray:
    """Forecast the H days after `cutoff` using ONLY data up to `cutoff`."""
    d = df[df.ds <= cutoff].reset_index(drop=True)
    ly = np.log(d.y.to_numpy())
    last7 = pd.Series(ly).rolling(7).mean().to_numpy()
    out = np.empty(H)
    for k in range(1, H + 1):
        # training origins t whose target t+k is already observed (t+k <= last index)
        t = np.arange(6, len(d) - k)
        tgt = d.iloc[t + k]
        X = np.column_stack([ly[t], last7[t], calendar(tgt.ds, tgt.event.to_numpy(), use_event)])
        model = make_pipeline(StandardScaler(), Ridge(alpha=1.0)).fit(X, ly[t + k])
        fut = pd.Series([cutoff + pd.Timedelta(days=k)])
        ev = event_flags(fut, df, future_event) if use_event else np.zeros(1)   # only the event model needs it
        x_now = np.column_stack([[ly[-1]], [last7[-1]], calendar(fut, ev, use_event)])
        out[k - 1] = np.exp(model.predict(x_now)[0])
    return out


def add_light(cv: pd.DataFrame, df: pd.DataFrame, name: str) -> pd.DataFrame:
    """Return cv with extra columns Light (with event flag) and LightNoEvent, same windows."""
    H = CONFIGS[name]["H"]
    cv = cv.sort_values(["cutoff", "ds"]).reset_index(drop=True)
    for col, use_event in [("Light", True), ("LightNoEvent", False)]:
        cv[col] = np.concatenate([forecast_window(df, c, H, use_event) for c in sorted(cv.cutoff.unique())])
    return cv


def get_full_cv(name: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    df = load(name)
    return df, add_light(get_cv(df, name), df, name)


def main() -> None:
    df, cv = get_full_cv("pm25")
    print(score_table(cv, df, ["Naive", "SeasonalNaive", "AutoETS", "MSTL", "LightNoEvent", "Light"]).round(3).to_string())
    ev = cv.merge(df[["ds", "event"]], on="ds")
    print("\nWAPE on Nowruz days (1-13 Farvardin) vs all other days")
    for m in ["Naive", "AutoETS", "LightNoEvent", "Light"]:
        e, o = ev[ev.event == 1], ev[ev.event == 0]
        print(f"  {m:13s} Nowruz days (n={len(e)}): {wape(e.y, e[m]):.3f}   other days (n={len(o)}): {wape(o.y, o[m]):.3f}")


if __name__ == "__main__":
    main()
```

```text
                  MAE   WAPE  sMAPE   MASE
model                                     
Naive           9.946  0.319  0.315  0.890
SeasonalNaive  11.530  0.370  0.342  1.031
AutoETS        10.277  0.330  0.308  0.920
MSTL           10.441  0.335  0.334  0.934
LightNoEvent    8.290  0.266  0.259  0.742
Light           8.317  0.267  0.259  0.745

WAPE on Nowruz days (1-13 Farvardin) vs all other days
  Naive         Nowruz days (n=26): 0.539   other days (n=814): 0.315
  AutoETS       Nowruz days (n=26): 0.510   other days (n=814): 0.326
  LightNoEvent  Nowruz days (n=26): 0.410   other days (n=814): 0.263
  Light         Nowruz days (n=26): 0.369   other days (n=814): 0.265
```

<div dir="rtl">

- **مدل سبک روی همه‌ی معیارها بهترین است:** WAPE برابر 0.267 در برابر 0.319 برای Naive (حدود 16 درصد بهتر) و MASE برابر 0.745. MAE از 9.9 به 8.3 میکروگرم بر مترمکعب رسید.
- **روی روزهای نوروز** (فقط 26 روز در 120 پنجره، یعنی دو نوروز) خطای Naive بسیار بالاست (0.539 در برابر 0.315 در روزهای دیگر). `LightNoEvent` به 0.410 و `Light` (با ستون `event`) به 0.369 می‌رسد؛ یعنی ستون `event` روی نوروز کمک می‌کند. ولی 26 روز نمونه‌ی کوچکی است و فقط دو نوروز را می‌بیند، پس این برآورد لرزان است. روی بقیه‌ی روزها تفاوتی نیست (0.263 و 0.265) و در کل WAPE عملاً تغییری نمی‌کند (0.266 در برابر 0.267).
- از کجا بفهمیم کدام بخش مدل کار می‌کند؟ در تمرین 4 هارمونیک‌های سالانه را حذف می‌کنیم و می‌بینیم WAPE فقط از 0.267 به 0.274 می‌رسد؛ پس بیشتر برتری از **میانگین هفت روز اخیر و برگشت به سطح معمول** می‌آید، نه از شکل سالانه.

</div>

<a id="forecast-gate"></a>

<div dir="rtl">

## 5. forecast gate: فقط وقتی نشان بده که می‌ارزد

</div>

<div dir="rtl">

در یک محصول واقعی، پیش‌بینیِ بد گاهی از نبودِ پیش‌بینی بدتر است. مثلاً اگر یک اپلیکیشن کیفیت هوا برای هفته‌ی آینده عدد نشان بدهد و مدل مدتی است از «فردا مثل امروز» بدتر عمل می‌کند، کاربر به یک عدد غلط اعتماد می‌کند.

**forecast gate** دروازه‌ای است که پیش‌بینی را فقط وقتی به کاربر نشان می‌دهد که مدل در چند پنجره‌ی اخیر (پنجره‌هایی که نتیجه‌شان کامل معلوم شده) دست‌کم 5 درصد از baseline بهتر بوده باشد.

نکته‌ی ظریف: وقتی در origin شماره‌ی `j` تصمیم می‌گیریم، فقط پنجره‌هایی قابل استفاده‌اند که تا آن لحظه **تمام شده‌اند**. با `h = 7` و گام 7، پنجره‌ی `j-1` آخرین پنجره‌ی تمام‌شده است. اگر از خود پنجره‌ی `j` برای تصمیم استفاده کنیم، نتیجه را از آینده قرض گرفته‌ایم (leakage).

baseline در gate همان Naive است، چون در این سری قوی‌ترین baseline است. فرض کن هر هفته (`STEP=7`) برای 14 روز بعد پیش‌بینی می‌کنی (`H=14`): هفته‌ی بعد، پیش‌بینیِ هفته‌ی پیش هنوز تمام نشده (هنوز 7 روزش مانده)، پس برای داوری فقط می‌توانی به پیش‌بینی 2 هفته‌ی پیش به قبل نگاه کنی (`LAG = ceil(H / STEP) = 2`؛ و برای pm25 با `H=7, STEP=7` می‌شود `1`). به `K = 8` پنجره‌ی تمام‌شده‌ی اخیر نگاه می‌کنیم و اگر کمتر از 4 پنجره تمام شده باشد، پیش‌بینی را نشان نمی‌دهیم (دوره‌ی گرم‌شدن یا warm-up، چون هنوز شواهد کافی نداریم). هر سه عدد (`K = 8`، حداقل 4 و حاشیه‌ی 5 درصد) انتخاب خود ماست و تنها راهنمایشان اندازه‌گیری است؛ در تمرین 2 `K` و حاشیه را عوض می‌کنیم. اجرا: `uv run python code/ch05_gate.py`.

**مثال با عدد.** فرض کن در origin شماره‌ی `j` شش پنجره‌ی تمام‌شده داریم. برای هر پنجره، جمع خطای مطلق مدل، جمع خطای مطلق Naive و جمع مقدار واقعی را داریم:

</div>

```text
finished window                 1     2     3     4     5     6    total
sum of actual values          200   220   180   210   190   200    1200
sum |error| of Naive           62    66    60    64    50    50     352
model A: sum |error|           50    60    40    55    45    60     310
model B: sum |error|           60    66    55    62    48    58     349

WAPE Naive   = 352 / 1200 = 0.293       needed to show: 0.95 * 0.293 = 0.279
WAPE model A = 310 / 1200 = 0.258  <= 0.279   -> SHOW
WAPE model B = 349 / 1200 = 0.291  >  0.279   -> HIDE  (better than Naive, but not by 5%)
```

<div dir="rtl">

مدل B کمی از Naive بهتر است، ولی این برتری (کمتر از 1٪) در این 6 پنجره می‌تواند شانسی باشد، پس gate آن را نشان نمی‌دهد. حاشیه‌ی 5٪ یعنی «برتری باید آن‌قدر بزرگ باشد که به شانس نسبت ندهیم». کاربردش این است که اگر مدل بعد از یک تغییر داده یا یک رویداد (مثلاً بعد از نوروز) بدتر شد، gate بعد از چند پنجره خودش پیش‌بینی را خاموش می‌کند و نیازی نیست کسی متوجه شود. محدودیتش را همین فصل نشان می‌دهد: gate با 8 پنجره‌ی هفتگی گاهی پیش‌بینی خوب را هم پنهان می‌کند و برای مدلی که برتری واقعی ندارد هم کاری از آن برنمی‌آید (AutoETS در نتیجه‌ی همین بخش).

</div>

![نمونه‌ی forecast gate: مدل A نمایش داده می‌شود و مدل B با اینکه از Naive بهتر است پنهان می‌ماند](figures/ch05_gate_example.png)

```python
"""Chapter 05 - the forecast gate: show a forecast only if it has recently beaten a naive baseline.

The decision at origin j uses ONLY windows that were fully observed at that time
(window i is finished when cutoff_i + H <= cutoff_j, i.e. i <= j - H/STEP).
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from ch05_backtest import CONFIGS, wape
from ch05_light import get_full_cv

BASELINE = "Naive"
K = 8          # how many finished windows the gate looks at (8 weeks = 56 days)
MIN_K = 4      # fewer finished windows than this -> warm-up, do not show
MARGIN = 0.95  # candidate must be at least 5% better than the baseline
H, STEP = CONFIGS["pm25"]["H"], CONFIGS["pm25"]["STEP"]
LAG = math.ceil(H / STEP)  # windows between "finished" and "now": 1 -> window j-1 is the newest finished one


def run_gate(cv: pd.DataFrame, candidate: str, k: int = K, margin: float = MARGIN, lag: int = LAG) -> pd.DataFrame:
    # `lag` follows the dataset's own H and STEP (the default is the pm25 config); never reuse it for another H/STEP
    cutoffs = sorted(cv.cutoff.unique())
    per_window = {c: cv[cv.cutoff == c] for c in cutoffs}
    rows = []
    for j, c in enumerate(cutoffs):
        finished = cutoffs[max(0, j - lag - k + 1) : max(0, j - lag + 1)]
        warmup = len(finished) < MIN_K
        if warmup:                     # not enough evidence yet -> do not show
            show = False
        else:
            hist = pd.concat([per_window[f] for f in finished])
            show = wape(hist.y, hist[candidate]) <= margin * wape(hist.y, hist[BASELINE])
        w = per_window[c]
        rows.append({
            "cutoff": c, "show": show, "warmup": warmup,
            "abs_err_candidate": float(np.abs(w.y - w[candidate]).sum()),
            "abs_err_baseline": float(np.abs(w.y - w[BASELINE]).sum()),
            "abs_y": float(np.abs(w.y).sum()),
        })
    return pd.DataFrame(rows)


def main() -> None:
    df, cv = get_full_cv("pm25")
    for candidate in ["AutoETS", "MSTL", "Light"]:
        r = run_gate(cv, candidate)
        shown, hidden = r[r.show], r[~r.show]
        print(f"\n=== candidate: {candidate} vs baseline {BASELINE} (K={K}, margin={MARGIN}) ===")
        print(f"windows: {len(r)}, shown: {len(shown)}, hidden: {len(hidden)} (of which warm-up: {int(r.warmup.sum())})")
        for label, part in [("shown", shown), ("hidden", hidden), ("all", r)]:
            if len(part) == 0:
                continue
            cand = part.abs_err_candidate.sum() / part.abs_y.sum()
            base = part.abs_err_baseline.sum() / part.abs_y.sum()
            print(f"  {label:7s} WAPE candidate={cand:.3f}  baseline={base:.3f}")


if __name__ == "__main__":
    main()
```

```text

=== candidate: AutoETS vs baseline Naive (K=8, margin=0.95) ===
windows: 120, shown: 20, hidden: 100 (of which warm-up: 4)
  shown   WAPE candidate=0.347  baseline=0.339
  hidden  WAPE candidate=0.326  baseline=0.314
  all     WAPE candidate=0.330  baseline=0.319

=== candidate: MSTL vs baseline Naive (K=8, margin=0.95) ===
windows: 120, shown: 19, hidden: 101 (of which warm-up: 4)
  shown   WAPE candidate=0.401  baseline=0.342
  hidden  WAPE candidate=0.321  baseline=0.314
  all     WAPE candidate=0.335  baseline=0.319

=== candidate: Light vs baseline Naive (K=8, margin=0.95) ===
windows: 120, shown: 71, hidden: 49 (of which warm-up: 4)
  shown   WAPE candidate=0.302  baseline=0.357
  hidden  WAPE candidate=0.215  baseline=0.263
  all     WAPE candidate=0.267  baseline=0.319
```

<div dir="rtl">

- **AutoETS و MSTL در واقع برتری ندارند** (WAPE کلی 0.330 و 0.335 در برابر 0.319). gate هم نتوانست آن‌ها را درست جدا کند: در 20 پنجره‌ی «نمایش‌داده‌شده» WAPE مدل AutoETS برابر 0.347 و WAPE baseline برابر 0.339 است؛ یعنی حتی در پنجره‌هایی که gate نشانشان داده، کمی بدتر بوده است. وقتی مدل برتری واقعی ندارد، تصمیم gate چیزی جز نویز نیست. فایده‌ی عملی gate در اینجا فقط این است که این مدل‌ها را به‌ندرت نشان می‌دهد (20 از 120 پنجره).
- **مدل سبک** واقعاً برتری دارد و gate آن را در 71 از 120 پنجره نشان می‌دهد؛ روی همین پنجره‌ها WAPE برابر 0.302 است در برابر 0.357 برای baseline.
- **هزینه‌ی احتیاط:** در 49 پنجره‌ی مخفی‌شده هم مدل سبک بهتر بود (0.215 در برابر 0.263). یعنی gate با 8 پنجره‌ی هفتگی و حاشیه‌ی 5 درصد گاهی پیش‌بینی خوب را هم پنهان می‌کند. در تمرین 2 حاشیه و `K` را تغییر می‌دهیم.

</div>

<a id="prediction-intervals"></a>

<div dir="rtl">

## 6. بازه‌ی پیش‌بینی و پوشش واقعی

</div>

<div dir="rtl">

یک عدد تنها کافی نیست؛ می‌خواهیم بگوییم مثلاً «بین 18 و 37». یک **بازه‌ی پیش‌بینی 80 درصدی** (prediction interval) باید در 80 درصد موارد مقدار واقعی را در بر بگیرد. به این درصد **coverage** (پوشش) می‌گوییم (در اینجا: سهم مقدارهای واقعی که داخل بازه می‌افتند) و باید آن را اندازه بگیریم، چون اغلب با ادعا فرق دارد. چهار روش می‌سنجیم:

1. **parametric:** بازه‌ای که خود مدل (اینجا AutoETS) از فرض نرمال‌بودن خطا می‌سازد. مدل نقطه‌ای این روش AutoETS است، نه مدل سبک.
2. **residual:** `forecast ± z * std`، که `std` از خطاهای گذشته (residualها) حساب می‌شود و `z` ضریب توزیع نرمال برای سطح 80 درصد است (حدود 1.28). در کد `norm.ppf(0.9)` یعنی «عددی که 90 درصد توزیع نرمال استاندارد زیر آن است»؛ پس 10 درصد دم بالا و 10 درصد دم پایین بیرون بازه می‌مانند. این روش هم فرض می‌کند خطا نرمال است.
3. **conformal:** ایده‌اش ساده است: به‌جای اینکه فرض کنیم خطاها شکل نرمال دارند، مستقیم خطاهای نسبی گذشته (`|log(y / forecast)|`) را مرتب می‌کنیم و می‌بینیم در گذشته 80٪ خطاها حداکثر چقدر بوده‌اند (مثلاً تا ±30٪)؛ بعد همان را برای بازه‌ی آینده می‌گذاریم. اگر نمونه‌های خطا [جایگزین‌پذیر (exchangeable)](12-glossary.md#term-exchangeability) باشند (یعنی بدون وابستگی به ترتیب از یک وضعیت بیایند)، پوشش دست‌کم 80٪ تضمین می‌شود. در سری زمانی خطاهای پشت‌سرهم کاملاً بی‌ربط نیستند، پس این تضمین فقط تقریبی است و برای همین پوشش واقعی را اندازه می‌گیریم.
4. **conformal_recent:** همان conformal، ولی فقط با 12 پنجره‌ی اخیر (برای وقتی که اندازه‌ی خطا در طول زمان تغییر می‌کند).

> **یادآوری: percentile (صدک) در بازه‌ی پیش‌بینی**
>
> **چیست؟** صدک 80 عددی است که 80 درصد مقدارها از آن کوچک‌ترند. اگر خطاها را از کوچک به بزرگ مرتب کنیم، صدک 80 تقریباً در ردیفی است که 80 درصد راه را رفته (مثلاً از 10 خطای مرتب‌شده، ردیف هشتم).
>
> **چرا اینجا؟** بازه‌ی 80 درصدی باید 80 درصد مقدارهای واقعی را بپوشاند. صدک خطاهای گذشته دقیقاً می‌گوید بازه تا کجا باید پهن باشد. بدون آن مجبوریم فرض کنیم خطا نرمال است.
>
> **چطور؟** با 84 خطای مرتب‌شده و سطح 0.8، کد ردیف `ceil(85 * 0.8) = 68` را برمی‌دارد و آن را `q` می‌نامد (چرا 85 و نه 84، در پاراگراف بعد توضیح داده می‌شود). بازه می‌شود `forecast * exp(-q)` تا `forecast * exp(q)`. با `q = 0.3` و پیش‌بینی 30، بازه `[22.2, 40.5]` است.
>
> برای جزئیات بیشتر: [فصل 1، percentile و quantile](01-stats-ml-fundamentals.md#quantile)

**خودآزمایی:** با `q = 0.3` و پیش‌بینی 20، بازه چیست؟

</div>

<details dir="rtl">
<summary dir="rtl">جواب</summary>

<div dir="rtl">

`20 * exp(-0.3) = 14.8` و `20 * exp(0.3) = 27.0`، پس بازه حدود `[14.8, 27.0]` است.

</div>

</details>

<div dir="rtl">

وقتی تعداد خطاهای گذشته کم است، به‌جای صدکِ ساده از `n + 1` استفاده می‌کنیم و ردیف `ceil((n+1)·level)` را برمی‌داریم (`ceil` یعنی گرد کردن به بالا، مثلاً `ceil(67.2) = 68`) تا بازه کمی محافظه‌کارانه‌تر شود و پوشش زیر 80٪ نیفتد. مثال با 84 خطا و سطح 0.8:

</div>

```text
ceil(85 * 0.8) = 68
```

<div dir="rtl">

یعنی خطای شماره‌ی 68 از میان 84 خطای مرتب‌شده، عرض بازه را تعیین می‌کند.

چرا بازه با ضرب `forecast * exp(±q)` ساخته می‌شود؟ فرض کن امتیاز `q = 0.3` است. این عدد در فضای لگاریتم یعنی نسبت `y / forecast` بین `exp(-0.3) = 0.74` و `exp(+0.3) = 1.35` می‌افتد؛ پس اگر پیش‌بینی `30` باشد، بازه می‌شود `[22.2, 40.5]` (هرچه پیش‌بینی بزرگ‌تر، بازه پهن‌تر). به زبان جبری هم از `|log(y / forecast)| <= q` با `exp` گرفتن از دو طرف به `forecast * exp(-q) <= y <= forecast * exp(q)` می‌رسیم.

مثل gate، برای پنجره‌ی `j` فقط خطاهای پنجره‌های تمام‌شده به کار می‌روند. اولین پنجره‌ای که ارزیابی می‌کنیم دست‌کم 12 پنجره‌ی تمام‌شده (84 خطا) پشت سر دارد، تا صدک از چند خطای معدود ساخته نشود. (در عمل کد با 13 پنجره‌ی تمام‌شده، یعنی 91 خطا شروع می‌کند.) برای همین 13 پنجره‌ی اول کنار می‌روند و به‌جای 840 نقطه، برای هر روش 749 نقطه می‌سنجیم:

</div>

```text
840 - 13 * 7 = 749
```

<div dir="rtl">

اجرا: `uv run python code/ch05_intervals.py`. اجرای اول چند دقیقه برای محاسبه‌ی بازه‌ی AutoETS زمان می‌برد (بعد از آن نتیجه ذخیره می‌شود). در انتهای کد:

- `groupby("method").agg(...)` برای هر روش میانگین پوشش و عرض را می‌گیرد.
- `pd.cut(res.step, [0, 2, 5, 7])` روز افق را در سه سطل «روز 1 و 2»، «روز 3 تا 5» و «روز 6 و 7» می‌ریزد (بازه‌ی `(0, 2]` یعنی بیشتر از 0 و حداکثر 2).
- `pivot_table` پوشش هر روش را در هر سطل یک‌جا در جدول می‌گذارد.

</div>

```python
"""Chapter 05 - 80% prediction intervals and their REAL coverage (Tehran daily PM2.5, 7-day horizon).

Point forecast: the light ridge model ("Light"). Recipes, all evaluated on the same later windows:
  1. residual         : forecast +- z * std of past out-of-sample errors (assumes normal errors)
  2. conformal        : forecast * exp(+-q), q = conformal quantile of ALL past |log(y / forecast)|
  3. conformal_recent : same, but only the last 12 finished windows (adapts to change)
  4. parametric (AutoETS) : the interval that statsforecast computes from the ETS model itself (other point model)
For window j we only use windows i <= j - H/STEP (they are fully observed at cutoff_j).
"""
from __future__ import annotations

import math
import warnings

import numpy as np
import pandas as pd
from scipy.stats import norm
from statsforecast import StatsForecast
from statsforecast.models import AutoETS

from ch05_backtest import CONFIGS, load
from ch05_light import get_full_cv
from common import out_dir

warnings.filterwarnings("ignore")
C = CONFIGS["pm25"]
H, STEP = C["H"], C["STEP"]
LEVEL = 80
LAG = math.ceil(H / STEP)   # window i is finished at cutoff_j when cutoff_i + H <= cutoff_j, i.e. j - i >= H / STEP
MIN_FINISHED = 12   # the loop starts at j = MIN_FINISHED + LAG, so the first evaluated window has 13 finished windows (91 errors)
RECENT = 12


def conformal_quantile(scores: np.ndarray, level: float) -> float:
    """Split-conformal quantile: the ceil((n+1)*level)-th smallest score (finite-sample correction)."""
    n = len(scores)
    k = min(n, math.ceil((n + 1) * level))
    return float(np.sort(scores)[k - 1])


def autoets_level_cv(df: pd.DataFrame) -> pd.DataFrame:
    cache = out_dir() / "ch05_cv_pm25_level80.csv"
    if cache.exists():
        return pd.read_csv(cache, parse_dates=["ds", "cutoff"])
    sf = StatsForecast(models=[AutoETS(season_length=7)], freq="D", n_jobs=1)
    cv = sf.cross_validation(df=df[["unique_id", "ds", "y"]], h=H, step_size=STEP, n_windows=C["N_WINDOWS"],
                             input_size=C["INPUT_SIZE"], level=[LEVEL])
    cv.to_csv(cache, index=False)
    return cv


def main() -> None:
    df, cv = get_full_cv("pm25")
    cv_ets = autoets_level_cv(df)
    cutoffs = sorted(cv.cutoff.unique())
    p = LEVEL / 100
    z = norm.ppf(0.5 + p / 2)
    rel = lambda d: np.abs(np.log(d.y / d.Light)).to_numpy()

    rows = []
    for j in range(MIN_FINISHED + LAG, len(cutoffs)):
        past = cv[cv.cutoff.isin(cutoffs[: j - LAG + 1])]
        cur = cv[cv.cutoff == cutoffs[j]]
        sd = float((past.y - past.Light).std())
        q = conformal_quantile(rel(past), p)
        recent = cv[cv.cutoff.isin(cutoffs[max(0, j - LAG - RECENT + 1) : j - LAG + 1])]
        q2 = conformal_quantile(rel(recent), p)
        ets = cv_ets[cv_ets.cutoff == cutoffs[j]]
        bounds = {
            "residual": (cur.Light - z * sd, cur.Light + z * sd),
            "conformal": (cur.Light * np.exp(-q), cur.Light * np.exp(q)),
            "conformal_recent": (cur.Light * np.exp(-q2), cur.Light * np.exp(q2)),
        }
        for name, (lo, hi) in bounds.items():
            rows.append(pd.DataFrame({"method": name, "step": (cur.ds - cur.cutoff).dt.days, "covered": ((cur.y >= lo) & (cur.y <= hi)).astype(float), "width": hi - lo}))
        rows.append(pd.DataFrame({"method": "parametric (AutoETS)", "step": (ets.ds - ets.cutoff).dt.days,
                                  "covered": ((ets.y >= ets["AutoETS-lo-80"]) & (ets.y <= ets["AutoETS-hi-80"])).astype(float),
                                  "width": ets["AutoETS-hi-80"] - ets["AutoETS-lo-80"]}))
    res = pd.concat(rows)
    print(f"nominal coverage = {LEVEL}%, evaluated points per method = {len(res) // 4}")
    print(res.groupby("method").agg(coverage=("covered", "mean"), mean_width=("width", "mean")).round(3).to_string())

    res["horizon"] = pd.cut(res.step, [0, 2, 5, 7], labels=["day 1-2", "day 3-5", "day 6-7"])
    print("\ncoverage by horizon bucket")
    print(res.pivot_table(index="method", columns="horizon", values="covered", aggfunc="mean", observed=True).round(3).to_string())

    # Coverage should hold in every season, not only on average: split the evaluated points by winter vs rest.
    ds = pd.concat([cv[cv.cutoff == cutoffs[j]].ds for j in range(MIN_FINISHED + LAG, len(cutoffs))]).reset_index(drop=True)
    sub = res[res.method == "conformal_recent"].reset_index(drop=True)
    winter = ds.dt.month.isin([12, 1, 2]).to_numpy()
    print(f"\nconformal_recent coverage in Dec-Feb: {sub.covered[winter].mean():.3f}  (n={winter.sum()}),  other months: {sub.covered[~winter].mean():.3f}  (n={(~winter).sum()})")


if __name__ == "__main__":
    main()
```

```text
nominal coverage = 80%, evaluated points per method = 749
                      coverage  mean_width
method                                    
conformal                0.809      26.160
conformal_recent         0.814      25.621
parametric (AutoETS)     0.772      31.777
residual                 0.828      28.598

coverage by horizon bucket
horizon               day 1-2  day 3-5  day 6-7
method                                         
conformal               0.846    0.788    0.804
conformal_recent        0.874    0.788    0.794
parametric (AutoETS)    0.785    0.726    0.827
residual                0.841    0.813    0.836

conformal_recent coverage in Dec-Feb: 0.750  (n=180),  other months: 0.835  (n=569)
```

<div dir="rtl">

- **conformal** (روی مدل سبک) پوشش 0.809 دارد، یعنی تقریباً همان 80 درصدِ ادعا، با عرض میانگین 26.2 میکروگرم بر مترمکعب. **residual** کمی بیش از حد محتاط است (0.828 با بازه‌ی عریض‌تر 28.6). **parametric** با فرض نرمال 0.772 پوشش می‌دهد، یعنی کمتر از ادعا، با عرض 31.8 (البته مدل نقطه‌ای‌اش هم متفاوت است).
- پوشش با **افق** تغییر می‌کند: روز 1 و 2 بیش از حد پوشش می‌دهد (0.874 برای `conformal_recent`) و روزهای 3 تا 7 پایین‌تر است (حدود 0.79). دلیلش احتمالاً این است که یک مقدار `q` برای همه‌ی افق‌ها به کار رفته است. راه بهتر این است که برای هر افق جداگانه `q` حساب کنیم.
- پوشش با **فصل** هم یکنواخت نیست: `conformal_recent` در دسامبر تا فوریه (تقریباً از دهم آذر تا نهم اسفند) فقط 0.750 پوشش داده و در بقیه‌ی ماه‌ها 0.835. احتمالاً چون زمستان نوسان بیشتری دارد و فرض exchangeability برقرار نیست. «پوشش میانگین 0.81» دو واقعیت متفاوت را در هم ریخته است.

</div>

![پوشش واقعی و عرض میانگین چهار روش بازه‌ی 80 درصدی؛ conformal نزدیک 80 درصد است](figures/ch05_interval_coverage.png)

<a id="enbpi"></a>

<div dir="rtl">

### MAPIE و EnbPI

</div>

<div dir="rtl">

کتابخانه‌ی **MAPIE** (نسخه‌ی 1.6) روش‌های conformal را آماده دارد. برای سری زمانی از `TimeSeriesRegressor` با روش `enbpi` استفاده می‌کنیم. ایده‌ی آن این است:

1. 20 بار، هر بار 10 تکه‌ی پیوسته از تاریخچه را تصادفی و با جایگذاری برمی‌داریم ([bootstrap](12-glossary.md#term-bootstrap)) و روی هر مجموعه یک مدل جدا می‌سازیم؛ انتخاب بلوک‌های پیوسته باعث می‌شود ترتیب زمانی داخل بلوک‌ها به هم نریزد.
2. چون انتخاب تصادفی است، هر روزِ خاص در بعضی از این 20 مدل نیامده است؛ پس خطای هر روز را فقط از مدل‌هایی می‌گیریم که آن روز را ندیده‌اند (خطای واقعی بدون تقلب یا out-of-sample).
3. بازه برابر است با `forecast ± quantile`، یعنی پیش‌بینی به‌اضافه و منهای یک صدک از آن خطاها.

</div>

![انیمیشن EnbPI: بلوک‌های نمونه‌گیری، 20 مدل، خطای هر روز از میانگین مدل‌هایی که آن را ندیده‌اند، و ساخت بازه از صدک 80٪ این خطاها](figures/ch05_enbpi_anim.svg)

<div dir="rtl">

دو حالت را می‌سنجیم: یک بار [calibrate](12-glossary.md#term-calibration) کنیم (یعنی خطاهای مرجع را بسازیم) و بعد دیگر دست نزنیم، یا هر روز بعد از دیدن مقدار واقعی با `update` خطاها را جلو ببریم. اینجا پیش‌بینی **یک‌روزه** است (افق 1 روز، نه 7 روز بخش‌های قبل) و آخرین سال (از اول فروردین 1400) test است. دلیل تغییر افق: خطاهای calibration باید از همان افقی باشند که پیش‌بینی می‌کنیم، و `update` هر روز مقدار واقعیِ روز قبل را به آن‌ها اضافه می‌کند. این‌ها هم‌خوان‌ترین حالت با افق 1 روز است؛ برای افق 7 روز باید برای هر افق خطاهای جدا بسازیم (در این مثال امتحان نکرده‌ایم). پس عددهای این بخش (MAE و عرض) با جدول 7روزه‌ی بخش قبل مستقیم قابل‌مقایسه نیستند.

چند آرگومان MAPIE v1 که در کد می‌بینی:

- `BlockBootstrap(n_resamplings=20, n_blocks=10, overlapping=False)`: 20 بار نمونه‌ی bootstrap می‌سازد؛ هر نمونه از 10 بلوک پشت‌سرهمِ بدون هم‌پوشانی از سری آموزش تشکیل می‌شود (طول هر بلوک = طول آموزش تقسیم بر 10).
- `agg_function="mean"`: می‌گوید پیش‌بینی 20 مدل چطور با هم یکی شوند (اینجا با میانگین). این روش هم برای گرفتن پیش‌بینی نقطه‌ای (`ensemble=True` برای میانگین 20 مدل، یا `False` برای مدلی که روی کل آموزش ساخته شده) به کار می‌رود و هم برای ساختن خطای out-of-sample.
- `confidence_level=1 - ALPHA`: سطح پوشش، یعنی 0.8.
- شکل خروجی بازه‌ها `(n, 2, 1)` است: ردیف‌ها نمونه‌ها، محور دوم `0` = کران پایین و `1` = کران بالا، و محور آخر سطح اطمینان (اینجا فقط یکی). برای همین `pis[:, 0, 0]` کران پایین و `pis[:, 1, 0]` کران بالاست و `regression_coverage_score` هم همین شکل را می‌خواهد. اجرا: `uv run python code/ch05_mapie_enbpi.py`.

مدل نقطه‌ای این بخش یک Ridge است که از **ویژگی‌های تأخیری** ([lag](12-glossary.md#term-lag)) استفاده می‌کند. lag یعنی مقدار همان سری در گذشته‌ی نزدیک ([خودهمبستگی و ایستایی](#autocorrelation)): `lag1` مقدار دیروز، `lag2` مقدار پریروز و `lag7` مقدار یک هفته‌ی پیش است. در کد `y.shift(1)` همان سری است که یک ردیف پایین رفته، پس در ردیف «امروز» مقدار دیروز را دارد. مثال: برای پیش‌بینی فردا، اگر دیروز 40 و هفته‌ی پیش 55 بوده، همین دو عدد به‌عنوان ویژگی به مدل می‌رسند. فقط مقدارهایی را به‌عنوان lag می‌دهیم که هنگام پیش‌بینی واقعاً شناخته‌شده باشند، وگرنه نشت داده پیش می‌آید.

</div>

```python
"""Chapter 05 - MAPIE (v1) EnbPI intervals for ONE-day-ahead forecasts, with and without online update.

Point model: Ridge regression on log(y) with lag features. The interval is built by MAPIE's
TimeSeriesRegressor (EnbPI = ensemble batch prediction intervals, built for time series).
"""
from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
from mapie.metrics.regression import regression_coverage_score, regression_mean_width_score
from mapie.regression import TimeSeriesRegressor
from mapie.subsample import BlockBootstrap
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from ch05_backtest import load
from common import SEED

warnings.filterwarnings("ignore")
ALPHA = 0.2                            # 80% intervals
TEST_START = pd.Timestamp("2021-03-21")  # the last year is the test set


def build_features(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
    d = df.set_index("ds")
    y = np.log(d.y)
    X = pd.DataFrame(index=y.index)
    X["lag1"], X["lag2"], X["lag7"] = y.shift(1), y.shift(2), y.shift(7)   # known when we forecast tomorrow
    doy = X.index.dayofyear.to_numpy()
    X["sin1"], X["cos1"] = np.sin(2 * np.pi * doy / 365.25), np.cos(2 * np.pi * doy / 365.25)
    X["dow"] = X.index.day_of_week
    X["event"] = d.event
    X = X.dropna()
    return X, y.loc[X.index]


def main() -> None:
    X, y = build_features(load("pm25"))
    train, test = X.index < TEST_START, X.index >= TEST_START
    model = make_pipeline(StandardScaler(), Ridge(alpha=1.0))
    cv = BlockBootstrap(n_resamplings=20, n_blocks=10, overlapping=False, random_state=SEED)
    y_true = np.exp(y[test].to_numpy())

    def make() -> TimeSeriesRegressor:
        return TimeSeriesRegressor(model, method="enbpi", cv=cv, agg_function="mean", n_jobs=1)

    # (a) calibrate once, never update
    m = make().fit(X[train], y[train])
    pred_a, pis_a = m.predict(X[test], confidence_level=1 - ALPHA, ensemble=True)
    # (b) after every day, feed the observed value back (the calibration errors slide forward)
    m = make().fit(X[train], y[train])
    Xt, yt = X[test], y[test]
    pred_b, pis_b = np.zeros(len(Xt)), np.zeros((len(Xt), 2, 1))
    p0, i0 = m.predict(Xt.iloc[:1], confidence_level=1 - ALPHA, ensemble=True)
    pred_b[:1], pis_b[:1] = p0, i0
    for step in range(1, len(Xt)):
        m.update(Xt.iloc[step - 1 : step], yt.iloc[step - 1 : step])
        p, i = m.predict(Xt.iloc[step : step + 1], confidence_level=1 - ALPHA, ensemble=True)
        pred_b[step : step + 1], pis_b[step : step + 1] = p, i

    print(f"train days={train.sum()}  test days={test.sum()}  nominal coverage={1 - ALPHA:.0%}")
    mae = np.mean(np.abs(y_true - np.exp(pred_a)))
    naive_mae = np.mean(np.abs(y_true - np.exp(X.loc[test, "lag1"].to_numpy())))
    print(f"1-day-ahead MAE (ug/m3): ridge = {mae:.2f}   naive (yesterday) = {naive_mae:.2f}")
    for name, pis in [("EnbPI, no update", pis_a), ("EnbPI, with update", pis_b)]:
        lo, hi = np.exp(pis[:, 0, 0]), np.exp(pis[:, 1, 0])   # back to ug/m3
        iv = np.stack([lo, hi], axis=1)[:, :, None]
        cov = regression_coverage_score(y_true, iv)[0]
        width = regression_mean_width_score(iv)[0]
        print(f"{name:20s} coverage={cov:.3f}  mean width={width:.1f}")


if __name__ == "__main__":
    main()
```

```text
train days=2915  test days=365  nominal coverage=80%
1-day-ahead MAE (ug/m3): ridge = 5.96   naive (yesterday) = 6.10
EnbPI, no update     coverage=0.822  mean width=19.1
EnbPI, with update   coverage=0.822  mean width=19.1
```

<div dir="rtl">

- مدل ridge برای یک روز بعد MAE برابر 5.96 دارد و روش «دیروز» 6.10.
- پوشش EnbPI برابر 0.822 است (ادعا: 0.80) با عرض 19.1.
- `update` اینجا **تفاوت قابل‌دیدنی** ایجاد نکرد: با سه رقم اعشار عرض و پوشش یکی است. در مقیاس لگاریتمی عرض میانگین 0.619 بدون `update` در برابر 0.623 با `update` است؛ یعنی `update` کار می‌کند ولی اثرش ناچیز است.
- توضیح محتمل: 2915 خطا در calibration داریم و هر روز فقط یکی به آن‌ها اضافه می‌شود. احتمالاً اگر calibration کوچک‌تر باشد (مثلاً 500 روز) `update` اثر بیشتری دارد، ولی این را روی این داده امتحان نکرده‌ایم.

</div>

<a id="sec-10"></a>

<div dir="rtl">

## 7. مثال دوم: دوچرخه‌های اشتراکی (دو دام)

</div>

<div dir="rtl">

مجموعه‌ی UCI Bike Sharing تعداد روزانه‌ی کرایه‌ی دوچرخه در واشینگتن است (731 روز، 2 سال). این سری دو درس دارد که سری تهران نشان نمی‌دهد:

1. **دام دو چرخه:** با فقط دو سال داده، هر روز از سال فقط دو مشاهده دارد. مؤلفه‌ی سالانه‌ی MSTL می‌تواند این دو مشاهده را «حفظ» کند و باقی‌مانده را به‌طور مصنوعی بسیار کوچک نشان دهد. [انحراف معیار](12-glossary.md#term-standard-deviation) باقی‌مانده با مؤلفه‌ی سالانه 0.011 است، در برابر 0.260 وقتی فقط مؤلفه‌ی هفتگی داریم (این 0.260 همان عدد سری تهران نیست؛ تصادفاً برابر شده است)؛ این **مشکوک** است، چون داده نمی‌تواند این‌قدر قابل پیش‌بینی باشد. در سری تهران با 9 سال داده این مشکل وجود ندارد.
2. **تعطیلات رسمی** به‌عنوان رویداد جدا. چهار کار می‌کنیم: گذشته را تمیز می‌کنیم (مقدار روز تعطیل را با median همان روز هفته در 1 و 2 هفته‌ی قبل و بعد عوض می‌کنیم)؛ مدل را روی سری تمیز می‌سازیم؛ یک **ضریب تعطیلی** از گذشته برآورد می‌کنیم؛ و پیش‌بینی روزهای تعطیل را در آن ضرب می‌کنیم. مثلاً ضریب 0.9 یعنی کرایه‌ی روز تعطیل حدود 90 درصد یک روز عادی است.

اجرا: `uv run python code/ch05_bike_second.py`.

</div>

```python
"""Chapter 05 - second example: UCI Bike Sharing (2 years, daily) - two lessons the Tehran series cannot give.

1. The "two cycles" trap: with only TWO years, a yearly seasonal component has two observations per
   day of the year, so a decomposition can memorise it.
2. Scheduled events handled SEPARATELY (public holidays): clean the past, forecast, multiply by a factor.
   Recipe per forecast origin (data up to the cutoff only):
     a. replace past holiday values by the median of the same weekday +-1 and +-2 weeks (holidays excluded)
     b. fit AutoETS on the cleaned series
     c. holiday factor = median(actual / cleaned value) over past holidays
     d. forecast, then multiply the horizon days that are holidays by the factor
"""
from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
from statsforecast import StatsForecast
from statsforecast.models import AutoETS
from statsmodels.tsa.seasonal import MSTL

from ch05_backtest import CONFIGS, get_cv, load, score_table, wape

warnings.filterwarnings("ignore")
H = CONFIGS["bike"]["H"]


def clean_holidays(train: pd.DataFrame) -> tuple[pd.DataFrame, float]:
    """Return (series with holidays replaced, holiday factor). `train` has ds, y, event."""
    y = train.set_index("ds").y
    is_hol = train.set_index("ds").event.astype(bool)
    cleaned, ratios = y.copy(), []
    for t in y.index[is_hol]:
        neigh = [t + pd.Timedelta(days=d) for d in (-14, -7, 7, 14)]
        vals = [y[n] for n in neigh if n in y.index and not is_hol[n]]
        if len(vals) >= 2:
            cleaned[t] = float(np.median(vals))
            ratios.append(y[t] / cleaned[t])
    out = train.copy()
    out["y"] = cleaned.to_numpy()
    return out, (float(np.median(ratios)) if ratios else 1.0)


def main() -> None:
    df = load("bike")
    cv = get_cv(df, "bike")
    print(f"{len(df)} days, {len(cv.cutoff.unique())} windows of {H} days")
    print(score_table(cv, df).round(3).to_string())

    print("\n--- 1. the two-cycles trap")
    y = np.log(df.set_index("ds").y.asfreq("D"))
    weekly = MSTL(y, periods=(7,)).fit()
    both = MSTL(y, periods=(7, 365)).fit()
    print(f"std of log(y):                         {y.std():.3f}")
    print(f"std of remainder, weekly season only:  {weekly.resid.std():.3f}")
    print(f"std of remainder, weekly + yearly:     {both.resid.std():.3f}   # suspiciously small")

    print("\n--- 2. holidays as a separate scheduled event")
    cutoffs = sorted(cv.cutoff.unique())
    sf = StatsForecast(models=[AutoETS(season_length=7)], freq="D", n_jobs=1)
    hol_days = set(df.loc[df.event == 1, "ds"])
    rows = []
    for c in cutoffs:
        train = df[df.ds <= c]
        truth = df[(df.ds > c) & (df.ds <= c + pd.Timedelta(days=H))].set_index("ds").y
        raw = sf.forecast(df=train[["unique_id", "ds", "y"]], h=H).set_index("ds").AutoETS
        clean, factor = clean_holidays(train)
        base = sf.forecast(df=clean[["unique_id", "ds", "y"]], h=H).set_index("ds").AutoETS
        adj = base.copy()
        for d in adj.index:
            if d in hol_days:
                adj[d] = base[d] * factor
        rows.append(pd.DataFrame({"y": truth, "raw": raw, "cleaned": base, "cleaned+factor": adj,
                                  "is_holiday": [d in hol_days for d in truth.index], "factor": factor}))
    r = pd.concat(rows)
    print(f"windows={len(cutoffs)}  points={len(r)}  holiday points={int(r.is_holiday.sum())}")
    print(f"holiday factor estimated at the last origin: {r.factor.iloc[-1]:.3f}")
    print(f"{'variant':16s} {'WAPE all':>9s} {'WAPE holidays':>14s} {'WAPE non-holidays':>18s}")
    for v in ["raw", "cleaned", "cleaned+factor"]:
        h, n = r[r.is_holiday], r[~r.is_holiday]
        print(f"{v:16s} {wape(r.y, r[v]):9.3f} {wape(h.y, h[v]):14.3f} {wape(n.y, n[v]):18.3f}")


if __name__ == "__main__":
    main()
```

```text
731 days, 24 windows of 14 days
                    MAE   WAPE  sMAPE   MASE
model                                       
Naive          1223.440  0.200  0.276  1.396
SeasonalNaive  1145.244  0.187  0.233  1.304
AutoETS         966.236  0.158  0.190  1.099
MSTL           1067.771  0.175  0.212  1.220

--- 1. the two-cycles trap
std of log(y):                         0.583
std of remainder, weekly season only:  0.260
std of remainder, weekly + yearly:     0.011   # suspiciously small

--- 2. holidays as a separate scheduled event
windows=24  points=336  holiday points=9
holiday factor estimated at the last origin: 0.902
variant           WAPE all  WAPE holidays  WAPE non-holidays
raw                  0.158          0.443              0.152
cleaned              0.152          0.427              0.147
cleaned+factor       0.151          0.375              0.147
```

<div dir="rtl">

- در این داده (2 سال، افق 14 روز) AutoETS بهترین است (WAPE برابر 0.158) و Naive بدترین (0.200)؛ درست برعکس تهران. به همین دلیل می‌گوییم **همیشه خودت اندازه بگیر**.
- تعطیلات: تمیزکردن WAPE را از 0.158 به 0.152 می‌رساند و ضریب 0.902 آن را به 0.151. روی خود روزهای تعطیل بهبود بزرگ‌تر است (از 0.443 به 0.375)، ولی فقط 9 نقطه‌ی تعطیل داریم، پس این عددها لرزان‌اند.

</div>

<a id="sec-11"></a>

<div dir="rtl">

## چک‌لیست تولید

</div>

<div dir="rtl">

- اول baseline (Naive و seasonal naive) و بعد مدل. اگر مدل از baseline بهتر نیست، همان baseline را مستقر کن.
- backtest را زمانی و rolling بساز؛ هرگز از split تصادفی استفاده نکن.
- معیارها را پیش از دیدن نتیجه انتخاب کن (WAPE برای تصمیم‌های «درصدی»، MASE برای مقایسه‌ی سری‌های مختلف).
- رویداد شناخته‌شده را اول اندازه بگیر و بعد به مدل بده.
- gate را برای هر کانال پیش‌بینی (هر شهر، هر محصول) جداگانه اجرا کن، نه یک بار برای کل مدل.
- پوشش بازه را به‌صورت دوره‌ای اندازه بگیر و به تفکیک افق و فصل نگاه کن.
- مدل‌ها را به‌صورت دوره‌ای (مثلاً هر هفته) با داده‌ی تازه دوباره بساز و [drift](12-glossary.md#term-data-drift) (تغییر تدریجی ویژگی داده‌ی ورودی نسبت به زمان آموزش) را زیر نظر بگیر ([فصل 9](09-model-lifecycle.md)).

</div>

<a id="sec-12"></a>

<div dir="rtl">

## اشتباه‌های رایج

</div>

<div dir="rtl">

1. **مقایسه نکردن با Naive.** اینجا Naive از دو مدل «حرفه‌ای» بهتر بود.
2. **یک split و یک عدد.** با 120 origin اطمینان بسیار بیشتری داریم.
3. **استفاده از آینده در gate یا conformal.** فقط پنجره‌های تمام‌شده.
4. **تنظیم مدل روی همان backtest که گزارش می‌شود.** اگر تعداد هارمونیک را با همین 120 پنجره انتخاب کنیم، عدد نهایی خوش‌بینانه است. ما `K_HARMONICS = 2` را از قبل ثابت گرفتیم و فقط در تمرین 4 مقایسه کردیم.
5. **اعتماد به «پوشش میانگین».** باید به تفکیک افق و فصل هم نگاه کرد.
6. **ادعای اثر تقویمی بدون اندازه‌گیری.** نوروز اثر داشت، ولی نه در همه‌ی سال‌ها (در 1397 نسبت 1.23 بود، یعنی برعکس).
7. **استفاده از مؤلفه‌ی سالانه‌ی MSTL روی دو سال داده** (دام دو چرخه).
8. **برگرداندن میانگین لگاریتم با `exp` و فکر کردن به اینکه میانگین است.** نتیجه median است.
9. **روزانه‌کردن سری ساعتی بدون دانستن معنی timestamp.** اگر ساعت‌ها UTC باشند، هر «روز» از 03:30 بامداد تهران شروع می‌شود (و روزهای نوروز و جمعه 3:30 ساعت جابه‌جا می‌شوند)؛ اگر ساعت دیواری با DST باشند، روز تغییر ساعت 23 یا 25 ساعت دارد و میانگین و قاعده‌ی «حداقل 18 ساعت» خراب می‌شود. قبل از `resample`، تعداد ردیف هر روز را بشمار و منطقه‌ی زمانی را ثابت کن ([تاریخ، منطقه‌ی زمانی و DST](04-anomaly-detection.md#timezone-dst)).
10. **فرض ایستایی بدون نگاه به سطح.** خودهمبستگی بالا (اینجا lag-1 برابر 0.753) به معنای پیش‌بینی‌پذیری بعد از یک جهش یا تغییر روند نیست؛ میانگین 365 روزه از 39.2 به 25.7 رسید و Naive در نوروز WAPE برابر 0.539 گرفت ([خودهمبستگی و ایستایی](#autocorrelation)).

</div>

<a id="sec-13"></a>

<div dir="rtl">

## تمرین‌ها

</div>

<div dir="rtl">

کد همه‌ی تمرین‌ها در یک فایل است. بعد از تلاش خودت اجرایش کن: `uv run python code/ch05_exercises.py`.

</div>

```python
"""Chapter 05 - code behind the exercise solutions."""
from __future__ import annotations

import warnings

import numpy as np
import pandas as pd

import ch05_gate
import ch05_light
from ch05_backtest import mase_window, smape, wape
from ch05_intervals import LAG, MIN_FINISHED, conformal_quantile
from ch05_light import get_full_cv

warnings.filterwarnings("ignore")


def exercise_1() -> None:
    """Metrics by hand on 4 days with a seasonal period of 4 (toy numbers)."""
    history = np.array([100, 120, 90, 110, 104, 126, 92, 112], dtype=float)  # 2 "weeks" of 4 days
    y = np.array([108, 130, 95, 118], dtype=float)
    f = np.array([104, 126, 92, 112], dtype=float)                           # seasonal naive = last "week"
    print(f"MAE={np.mean(np.abs(y - f)):.2f}  WAPE={wape(y, f):.3f}  sMAPE={smape(y, f):.3f}  "
          f"MASE={mase_window(y, f, history, m=4):.3f}")


def exercise_2(cv: pd.DataFrame) -> None:
    """Make the gate stricter or looser: K (how many windows it looks at) and the margin."""
    for k, margin in [(8, 0.95), (16, 0.95), (8, 1.0), (8, 0.8)]:
        r = ch05_gate.run_gate(cv, "Light", k=k, margin=margin)
        shown = r[r.show]
        w = shown.abs_err_candidate.sum() / shown.abs_y.sum() if len(shown) else float("nan")
        print(f"K={k:2d} margin={margin}: shown {len(shown):3d}/{len(r)}  WAPE on shown windows = {w:.3f}")


def exercise_3(cv: pd.DataFrame) -> None:
    """Conformal intervals on ABSOLUTE errors instead of relative ones (80%)."""
    cutoffs = sorted(cv.cutoff.unique())
    covered, widths = [], []
    for j in range(MIN_FINISHED + LAG, len(cutoffs)):
        past = cv[cv.cutoff.isin(cutoffs[: j - LAG + 1])]
        cur = cv[cv.cutoff == cutoffs[j]]
        q = conformal_quantile((past.y - past.Light).abs().to_numpy(), 0.8)
        covered += list(((cur.y >= cur.Light - q) & (cur.y <= cur.Light + q)))
        widths.append(2 * q)
    print(f"absolute-error conformal: coverage={np.mean(covered):.3f}  mean width={np.mean(widths):.1f}")


def exercise_5(df: pd.DataFrame) -> None:
    """Lag-1 and lag-7 autocorrelation of the daily series, and of the day-to-day changes."""
    y = df.set_index("ds").y
    print(f"lag-1 autocorrelation = {y.autocorr(1):.3f}   lag-7 = {y.autocorr(7):.3f}   "
          f"lag-1 of the day-to-day changes = {y.diff().autocorr(1):.3f}")


def exercise_4(df: pd.DataFrame, cv: pd.DataFrame) -> None:
    """Ablation: how many yearly sin/cos harmonics does the light model need? (0 = none at all)"""
    base = cv[["unique_id", "ds", "cutoff", "y"]]
    for k in (0, 1, 2, 4):
        ch05_light.K_HARMONICS = k
        out = ch05_light.add_light(base, df, "pm25")
        print(f"yearly harmonics = {k}:  WAPE = {wape(out.y, out.Light):.3f}")
    ch05_light.K_HARMONICS = 2


if __name__ == "__main__":
    data, cv_all = get_full_cv("pm25")
    print("Exercise 1");  exercise_1()
    print("\nExercise 2"); exercise_2(cv_all)
    print("\nExercise 3"); exercise_3(cv_all)
    print("\nExercise 4"); exercise_4(data, cv_all)
    print("\nExercise 5"); exercise_5(data)
```

```text
Exercise 1
MAE=4.25  WAPE=0.038  sMAPE=0.038  MASE=1.214

Exercise 2
K= 8 margin=0.95: shown  71/120  WAPE on shown windows = 0.302
K=16 margin=0.95: shown  75/120  WAPE on shown windows = 0.275
K= 8 margin=1.0: shown  79/120  WAPE on shown windows = 0.290
K= 8 margin=0.8: shown  38/120  WAPE on shown windows = 0.304

Exercise 3
absolute-error conformal: coverage=0.794  mean width=24.9

Exercise 4
yearly harmonics = 0:  WAPE = 0.274
yearly harmonics = 1:  WAPE = 0.270
yearly harmonics = 2:  WAPE = 0.267
yearly harmonics = 4:  WAPE = 0.266

Exercise 5
lag-1 autocorrelation = 0.753   lag-7 = 0.306   lag-1 of the day-to-day changes = -0.022
```

<div dir="rtl">

**تمرین 1.** با `history = [100, 120, 90, 110, 104, 126, 92, 112]` (دو «هفته‌ی 4 روزه»)، `y = [108, 130, 95, 118]` و `f = [104, 126, 92, 112]` معیارهای MAE، WAPE و MASE را با دست حساب کن.

<details dir="rtl">
<summary dir="rtl">حل</summary>

<div dir="rtl">

خطاهای مطلق `[4, 4, 3, 6]` هستند، پس `MAE = 4.25` و `WAPE = 17 / 451 ≈ 0.038`. برای MASE مقیاس را از تاریخچه می‌گیریم: اختلاف هر مقدار با مقدار 4 گام قبل‌تر `[4, 6, 2, 2]` است و میانگینش 3.5 می‌شود. پس `MASE = 4.25 / 3.5 ≈ 1.214`. خروجی کد هم همین را نشان می‌دهد.

</div>

</details>

**تمرین 2.** gate را سخت‌گیرتر و آسان‌گیرتر کن (با تغییر `K` و حاشیه) و ببین چند پنجره نشان داده می‌شود و WAPE روی آن‌ها چقدر است.

<details dir="rtl">
<summary dir="rtl">حل</summary>

<div dir="rtl">

با `K=8` و حاشیه‌ی 0.95: 71 پنجره و WAPE برابر 0.302. با `K=16`: 75 پنجره و 0.275 (نگاه به تاریخچه‌ی بلندتر، تصمیم بهتر). با حاشیه‌ی 1.0 (فقط «بهتر از baseline»): 79 پنجره و 0.290. با حاشیه‌ی 0.8 (دست‌کم 20 درصد بهتر): فقط 38 پنجره و 0.304. حاشیه‌ی سخت‌گیرانه‌تر تعداد نمایش را کم می‌کند، ولی کیفیت پنجره‌های نمایش‌داده‌شده را بهتر نمی‌کند (0.304 در برابر 0.302). بزرگ‌تر کردن `K` کمک می‌کند (البته مجموعه‌ی پنجره‌های نمایش‌داده‌شده در هر ردیف فرق دارد، پس مقایسه‌ی مستقیم دقیق نیست). هر دو نتیجه به نوسان نمونه‌ها حساس‌اند؛ برای ارزیابی جدی‌تر باید backtest طولانی‌تری بسازی.

</div>

</details>

**تمرین 3.** بازه‌ی conformal را با خطای **مطلق** (به‌جای خطای نسبی) بساز. پوشش و عرض چقدر می‌شود؟

<details dir="rtl">
<summary dir="rtl">حل</summary>

<div dir="rtl">

پوشش 0.794 و عرض میانگین 24.9 می‌شود. نسبت به روش نسبی (پوشش 0.809 و عرض 26.2) بازه باریک‌تر است و پوشش کمی کمتر. توضیح محتمل: روش مطلق برای همه‌ی روزها عرض ثابتی می‌دهد، پس روزهای کم‌آلودگی را بیش از حد و روزهای پرآلودگی را کمتر از حد لازم می‌پوشاند؛ روش نسبی عرض را با بزرگ‌ترشدن پیش‌بینی بزرگ‌تر می‌کند.

</div>

</details>

**تمرین 4.** در مدل سبک تعداد هارمونیک‌های سالانه را 0، 1، 2 و 4 کن. چه اتفاقی می‌افتد؟

<details dir="rtl">
<summary dir="rtl">حل</summary>

<div dir="rtl">

WAPE به‌ترتیب 0.274، 0.270، 0.267 و 0.266 می‌شود. حتی بدون هیچ هارمونیک سالانه (0.274) مدل خیلی بهتر از Naive (0.319) است؛ پس بیشتر برتری از ویژگی‌های سطح اخیر (امروز و میانگین هفت روز) و روز هفته می‌آید و هارمونیک‌ها فقط کمی کمک می‌کنند. درس: همیشه یک [ablation](12-glossary.md#term-ablation) بگیر (یک جزء را حذف کن و اثرش را اندازه بگیر) تا بدانی کدام بخش مدل واقعاً کار می‌کند.

</div>

</details>

**تمرین 5.** با `y = df.set_index("ds").y` (سری روزانه‌ی همین فصل) خودهمبستگی lag-1 و lag-7 را حساب کن. بعد همین کار را برای `y.diff()` (تغییر امروز نسبت به دیروز) انجام بده. نتیجه چه می‌گوید؟

<details dir="rtl">
<summary dir="rtl">حل</summary>

<div dir="rtl">

`y.autocorr(1)` برابر `0.753` و `y.autocorr(7)` برابر `0.306` است؛ برای `y.diff().autocorr(1)` عدد `-0.022` درمی‌آید (همان خروجی بالا). lag-1 بالا یعنی سطح امروز اطلاعات زیادی درباره‌ی فردا دارد (برای همین Naive قوی است). ولی خودهمبستگی خودِ تغییرها تقریباً صفر است، یعنی بعد از دانستن سطح امروز، «فردا بالاتر یا پایین‌تر از امروز» را از تغییر دیروز نمی‌شود حدس زد. lag-7 کمتر از lag-1 است، پس الگوی هفتگی ضعیف است (هم‌سو با شکست seasonal naive در backtest).

</div>

</details>

</div>

<a id="sec-14"></a>

<div dir="rtl">

## جمع‌بندی

</div>

<div dir="rtl">

- در PM2.5 تهران، Naive از AutoETS و MSTL بهتر بود؛ برای دوچرخه‌ها برعکس. **همیشه اندازه بگیر.**
- یک مدل سبک (ridge روی سطح اخیر و تقویم) حدود 16 درصد از Naive بهتر شد و 7 روز آینده را با MASE برابر 0.745 پیش‌بینی کرد.
- نوروز واقعاً اثر دارد (میانه‌ی نسبت 0.64 و 8 سال از 9)، ولی فقط 26 روز نمونه داریم و بهبود حاصل از دادن آن به مدل کوچک و لرزان است.
- gate وقتی مدل برتری واقعی دارد مفید است؛ وقتی ندارد، فقط نویز تولید می‌کند.
- conformal پوشش 0.809 داد (نزدیک 80 درصد)، ولی پوشش در زمستان پایین‌تر بود (0.75). پوشش را به تفکیک افق و فصل بسنج.
- فصل بعد: رفتار تکرارشونده‌ی مشتری‌ها (کی دوباره می‌آید؟).

</div>

<a id="sec-15"></a>

<div dir="rtl">

## منابع

</div>

<div dir="rtl">

- Hyndman و Athanasopoulos، *Forecasting: Principles and Practice* (FPP3): معیارهای خطا: <https://otexts.com/fpp3/accuracy.html>؛ ارزیابی با cross-validation سری زمانی: <https://otexts.com/fpp3/tscv.html>؛ ETS: <https://otexts.com/fpp3/ets.html>
- statsmodels 0.15.0، `ETSModel`: <https://www.statsmodels.org/stable/generated/statsmodels.tsa.exponential_smoothing.ets.ETSModel.html>
- statsmodels 0.15.0، `MSTL`: <https://www.statsmodels.org/stable/generated/statsmodels.tsa.seasonal.MSTL.html>
- Nixtla statsforecast، مدل‌ها (`AutoETS`، `SeasonalNaive`، `MSTL`): <https://nixtlaverse.nixtla.io/statsforecast/src/core/models.html>
- Nixtla statsforecast، `cross_validation` (پارامترهای `h`، `step_size`، `n_windows`، `input_size`، `level`): <https://nixtlaverse.nixtla.io/statsforecast/src/core/core.html>
- Nixtla statsforecast، راهنمای شروع: <https://nixtlaverse.nixtla.io/statsforecast/docs/getting-started/getting_started_complete.html>
- Nixtla statsforecast، `ConformalIntervals` (روش جایگزین conformal درون خود کتابخانه): <https://nixtlaverse.nixtla.io/statsforecast/docs/tutorials/conformalprediction.html>
- MAPIE v1، فهرست API (`TimeSeriesRegressor`، `BlockBootstrap`): <https://mapie.readthedocs.io/en/latest/api/>
- MAPIE v1، مثال EnbPI برای سری زمانی: <https://mapie.readthedocs.io/en/latest/generated/regression/2-advanced-analysis/plot_timeseries_enbpi/>
- Angelopoulos و Bates، *A Gentle Introduction to Conformal Prediction*: <https://arxiv.org/abs/2107.07511>
- Xu و Xie، *Conformal prediction for dynamic time-series* (EnbPI): <https://arxiv.org/abs/2010.09107>
- scikit-learn، `Ridge`: <https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.Ridge.html>
- مجموعه‌داده‌ی Tehran-Airnow: <https://huggingface.co/datasets/hsn79m/Tehran-Airnow>
- UCI Bike Sharing Dataset: <https://archive.ics.uci.edu/dataset/275/bike+sharing+dataset>

</div>

<!-- nav-footer -->
---

<div dir="rtl">

قبلی: [فصل 4: تشخیص ناهنجاری مقاوم (Robust Anomaly Detection)](04-anomaly-detection.md) · [فهرست دوره](README.md) · بعدی: [فصل 6: تشخیص رفتار تکرارشونده با تلورانس](06-recurring-events.md)

<sub>[یادستان](https://yaadestan.com) — <bdi>https://yaadestan.com</bdi></sub>

</div>
<!-- /nav-footer -->

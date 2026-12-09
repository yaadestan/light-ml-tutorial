<a id="top"></a>

<div dir="rtl">

# فصل 4: تشخیص ناهنجاری مقاوم (Robust Anomaly Detection)

</div>

<div dir="rtl">

> **هدف این فصل:** روی یک [سری زمانی](12-glossary.md#term-time-series) واقعی از آلودگی هوای تهران (غلظت PM2.5 هر ساعت، یعنی ذرات معلق ریزتر از 2.5 میکرون؛ حدود 9 سال داده) یک [detector](12-glossary.md#term-detector) کوچک و قابل‌توضیح بسازیم. detector (آشکارساز) برنامه‌ای است که برای هر نقطه‌ی داده می‌گوید «عادی است» یا «عجیب است». این detector باید بتواند بگوید «الان چیزی عجیب است» و دلیلش را هم بگوید: «انتظار داشتیم 19، دیدیم 88». [برچسب](12-glossary.md#term-label) نداریم، پس یاد می‌گیریم **بدون برچسب هم ارزیابی درست** انجام بدهیم.

</div>

<div dir="rtl">

[فهرست دوره](README.md) · فصل قبل: [3، تطبیق فازی نام‌ها](03-fuzzy-matching.md) · فصل بعد: [5، پیش‌بینی سری زمانی](05-forecasting.md)

</div>

---

<a id="sec-1"></a>

<div dir="rtl">

## چیزی که تا آخر فصل می‌سازی

</div>

<div dir="rtl">

- یک «دید اولیه» به داده: کدام الگوی تکرارشونده (ساعت، روز هفته، ماه) واقعاً مهم است؟
- چهار detector ساده و یک `IsolationForest`، با یک قاعده‌ی عادلانه برای مقایسه‌شان
- ارزیابی با **[ناهنجاری](12-glossary.md#term-anomaly-detection) تزریق‌شده** (حقیقت را خودمان می‌دانیم) و شمردن [false alert](12-glossary.md#term-false-positive) (هشدار اشتباه) روی داده‌ی واقعی
- نگاه به ناهنجاری‌های واقعی، همراه با توضیحی که یک آدم بتواند بخواند، و یک فرضیه که با داده می‌شود امتحانش کرد
- یک [baseline](12-glossary.md#term-baseline) برای هر ایستگاه ([entity](12-glossary.md#term-entity)؛ یعنی هر چیزی که سطح عادی مخصوص خودش را دارد، مثل کاربر، دستگاه یا ایستگاه) و اینکه چه زمانی ارزشش را دارد
- یک مثال دوم با برچسب واقعی ([NAB](12-glossary.md#term-nab)) برای اینکه ببینیم روش‌ها کجا شکست می‌خورند

</div>

<a id="sec-2"></a>

<div dir="rtl">

## شهود

</div>

<a id="anomaly-idea"></a>

<div dir="rtl">

### «عجیب» یعنی «عجیب نسبت به معمول»

</div>

<div dir="rtl">

عدد 60 میکروگرم بر مترمکعب PM2.5 در آذر یک شب کاملاً معمولی است، ولی همان عدد در اردیبهشت غیرعادی است. پس اول باید بدانیم «معمولِ این ساعت از این فصل» چیست و بعد فاصله‌ی عدد فعلی را از آن بسنجیم. این سه گام همه‌ی detectorهای این فصل را می‌سازد:

1. یک **baseline** (یعنی مقدار معمول و میزان پراکندگی معمول) از گذشته می‌سازیم.
2. برای هر نقطه‌ی جدید یک **score** حساب می‌کنیم: «چند واحد پراکندگی از معمول دور است؟»
3. اگر score از یک **[آستانه](12-glossary.md#term-threshold)** (`threshold`) بالاتر رفت، [alert](12-glossary.md#term-alert) می‌دهیم (یعنی هشدار می‌فرستیم).

</div>

<a id="zscore"></a>

<div dir="rtl">

### z-score کلاسیک و مشکلش

</div>

<div dir="rtl">

ساده‌ترین score همان [z-score](12-glossary.md#term-z-score) است. می‌گوید یک عدد چند [انحراف معیار](12-glossary.md#term-standard-deviation) (std) از [میانگین](12-glossary.md#term-mean) دور است:

</div>

```text
z = (x - mean) / std
```

<div dir="rtl">

مثال: فرض کن PM2.5 یک ساعت معمولی به‌طور میانگین 30 است و std برابر 10. اگر ناگهان عدد 60 را ببینیم:

</div>

```text
z = (60 - 30) / 10 = 3
```

<div dir="rtl">

یعنی 60 سه std بالاتر از معمول است و احتمالاً عجیب است.

> **یادآوری: میانگین، std، median و MAD در این فصل**
>
> **چیست؟** فرض کن هفت ساعت پشت‌سرهم PM2.5 این بوده: `10, 11, 9, 10, 12, 10, 11`. **میانگین** جمع تقسیم بر تعداد است و می‌شود `10.4`. **std** (انحراف معیار) می‌گوید عددها معمولاً چقدر از میانگین فاصله دارند و اینجا `0.98` است (با تقسیم بر `n-1`، پیش‌فرض pandas). **median** عدد وسط بعد از مرتب‌کردن است: `9, 10, 10, 10, 11, 11, 12` را می‌چینیم و عدد چهارم، یعنی `10`، median است. **MAD** میانه‌ی فاصله‌ی هر عدد از median است: فاصله‌ها `0, 1, 1, 0, 2, 0, 1` هستند، مرتب‌شده `0, 0, 0, 1, 1, 1, 2`، و عدد وسط آن‌ها، یعنی `1`، همان MAD است.
>
> **چرا اینجا؟** detector باید بداند «معمول» کجاست و «پراکندگی معمول» چقدر است، وگرنه نمی‌تواند بگوید یک عدد چقدر دور است. دام: میانگین و std با یک نقطه‌ی پرت خراب می‌شوند. وقتی 95 را به همان هفت عدد اضافه می‌کنیم، میانگین از `10.4` به `21.0` و std از `0.98` به `29.9` می‌رسد. median از `10` به `10.5` و MAD از `1` به `0.5` می‌رسد، یعنی تقریباً تکان نمی‌خورند.
>
> **چطور؟** در این فصل اول `(x - mean) / std` را می‌سازیم و نشان می‌دهیم چرا شکست می‌خورد. بعد median و MAD را (همراه ضریب `1.4826`) جایگزین می‌کنیم و در کد اصلی برای هر «سطل» جدا حساب می‌کنیم (`scipy.stats.median_abs_deviation`).
>
> برای جزئیات بیشتر: [فصل 1، میانگین، variance و std](01-stats-ml-fundamentals.md#variance-std) و [آمار robust](01-stats-ml-fundamentals.md#robust-statistics)

**خودآزمایی:** median هشت عدد `10, 11, 9, 10, 12, 10, 11, 95` چند است؟ اگر 95 را 950 کنیم چه می‌شود؟

</div>

<details dir="rtl">
<summary dir="rtl">جواب</summary>

<div dir="rtl">

median برابر `10.5` است. بعد از مرتب‌کردن (`9, 10, 10, 10, 11, 11, 12, 95`) تعداد عددها زوج است و دو عدد وسط 10 و 11 هستند؛ در این حالت میانگین دو عدد وسط را می‌گیریم. با 950 هم همان `10.5` می‌ماند، چون median فقط به عددهای وسط نگاه می‌کند و اندازه‌ی نقطه‌ی پرت برایش مهم نیست.

</div>

</details>

<div dir="rtl">

مشکل اینجاست که خود میانگین و std را همان ناهنجاری‌ها خراب می‌کنند. یک مثال کوچک با 8 عدد:

</div>

```text
x = [10, 11, 9, 10, 12, 10, 11, 95]      # the last one is the odd one
classic z of 95 = 2.47                   # the maximum possible for any 8 numbers: (8-1)/sqrt(8) = 2.47
```

<div dir="rtl">

با هشت نمونه، z-score کلاسیکِ هیچ نقطه‌ای بالاتر نمی‌رود، هر قدر هم که پرت باشد. دلیلش این است که نقطه‌ی پرت خودش میانگین و std را به سمت خودش می‌کشد: بدون 95، میانگین `10.4` و std برابر `0.98` است؛ اما با آمدن 95، میانگین به `21.0` و std به `29.9` می‌پرد و در نتیجه `(95 - 21) / 29.9 = 2.47` می‌شود (در واقع برای هر 8 عدد دلخواه، z کلاسیک هیچ‌وقت از `(8-1)/sqrt(8) = 2.47` بالاتر نمی‌رود؛ std اینجا با تقسیم بر `n-1` حساب شده که پیش‌فرض pandas است).

راه‌حل، آمار **[robust](12-glossary.md#term-robust)** است، یعنی آماری که با چند نقطه‌ی پرت خراب نمی‌شود (توضیح کامل‌تر: [آمار robust](01-stats-ml-fundamentals.md#robust-statistics)):

- به‌جای میانگین، **[median](12-glossary.md#term-median)** (عدد وسط وقتی مرتب می‌کنیم) را می‌گیریم. برای مثال بالا median برابر `10.5` است.
- به‌جای std، **[MAD](12-glossary.md#term-mad)** را می‌گیریم: یعنی فاصله‌ی هر عدد از median را حساب می‌کنیم (`|x - 10.5|` → `[0.5, 0.5, 1.5, 0.5, 1.5, 0.5, 0.5, 84.5]`) و دوباره میانه‌ی این فاصله‌ها را می‌گیریم (`MAD = 0.5`). برای اینکه عددها دوباره هم‌مقیاس z-score معمولی باشند (مثلاً `3` همان معنای «خیلی دور» را بدهد)، MAD را در عدد ثابت `1.4826` ضرب می‌کنیم (در داده‌ی نرمال `MAD ≈ 0.6745 * std` و `1 / 0.6745 = 1.4826` است).
- **[robust z-score](12-glossary.md#term-robust-z)** می‌شود `(x - median) / (1.4826 * MAD)`.

برای مثال بالا robust z نقطه‌ی 95 برابر 114.0 است. یعنی detector «خیلی بیشتر از همه» را واقعاً می‌بیند. (کد این مثال در بخش تمرین‌ها هست.)

</div>

![z کلاسیک و robust z برای هشت عدد مثال؛ نقطه‌ی 95 نارنجی است](figures/ch04_robust_z.png)

![با آمدن عدد 95 میانگین و std به سمت آن کشیده می‌شوند و z کلاسیک فقط 2.47 می‌شود، ولی robust z برابر 114.0 است](figures/ch04_robust_z_anim.svg)

<div dir="rtl">

در نمودار چپ، 95 با z برابر 2.47 حتی به خط `|z| = 3` هم نمی‌رسد، چون خودش میانگین و std را بالا کشیده است. در نمودار راست، median و MAD از 95 تکان نخورده‌اند، پس 95 با robust z برابر 114.0 کاملاً جدا می‌شود و بقیه‌ی نقطه‌ها نزدیک صفر می‌مانند.

مقدار هشتم را عوض کن و ببین z کلاسیک کجا کور می‌شود و robust z هنوز می‌بیند.

</div>

<div class="lab" data-lab="zscore-mad"></div>

<a id="seasonal-baseline"></a>

<div dir="rtl">

### baseline فصلی: یک مقدار معمول برای هر «سطل»

</div>

<div dir="rtl">

داده‌ی ما رفتار تکرارشونده دارد. به این رفتار **[seasonality](12-glossary.md#term-seasonality)** می‌گوییم ([توضیح](01-stats-ml-fundamentals.md#seasonality)): شب‌ها آلوده‌تر از بعدازظهرهاست و زمستان آلوده‌تر از بهار. اگر این را نادیده بگیریم، هر شب زمستان «عجیب» به نظر می‌رسد.

</div>

![میانه و بازه‌ی P5 تا P95 ساعتی PM2.5 در آذر و اردیبهشت؛ عدد 60 در آذر معمول است و در اردیبهشت خیلی بالاست](figures/ch04_seasonal_bucket.png)

<div dir="rtl">

راه ساده‌ی در نظر گرفتن آن، **[سطل](12-glossary.md#term-bucket)‌بندی** (bucket) است. مثل این است که برای هر «ساعت از هر ماه» یک دفترچه‌ی جدا داشته باشیم:

1. نقاط گذشته را بر اساس «ماه × ساعت» (یا «روز هفته × ساعت») دسته می‌کنیم. مثلاً سطل «ژانویه ساعت 18» فقط ساعت 18 همه‌ی ژانویه‌های سال‌های گذشته را دارد. به چنین سطلی که بر پایه‌ی زمان ساخته شده [seasonal bucket](12-glossary.md#term-seasonal-bucket) می‌گوییم.
2. برای هر سطل یک median و یک MAD حساب می‌کنیم.
3. وقتی نقطه‌ی جدید می‌رسد، سطل خودش را پیدا می‌کنیم و فاصله را با median و MAD **همان سطل** می‌سنجیم.

اینکه کدام سطل‌بندی درست است را از داده می‌فهمیم، نه از حدس؛ این همان کاری است که در اولین اسکریپت می‌کنیم.

**مثال با عدد.** فرض کن از 5 سال گذشته، غلظت ساعت 18 در آذر این پنج عدد را داشته و ساعت 18 در اردیبهشت پنج عدد دیگر. حالا در هر دو سطل عدد 60 می‌رسد:

</div>

```text
bucket "Azar, 18:00"       values = [78, 92, 85, 70, 88]
  median = 85    |deviations| = [7, 7, 0, 15, 3]   MAD = 7    sigma = 1.4826 * 7 = 10.38
  robust z of 60 = (60 - 85) / 10.38 = -2.41      -> a bit LOW for Azar, nothing strange

bucket "Ordibehesht, 18:00"   values = [18, 22, 15, 20, 25]
  median = 20    |deviations| = [2, 2, 5, 0, 5]   MAD = 2    sigma = 1.4826 * 2 = 2.97
  robust z of 60 = (60 - 20) / 2.97 = +13.49      -> far above normal: alert
```

<div dir="rtl">

یک عدد، دو حکم. با یک baseline سراسری (مثلاً median همه‌ی ساعت‌ها) هر دو حالت یک score می‌گرفتند و یا هر زمستان alert می‌دادیم یا ناهنجاری بهار را از دست می‌دادیم. کاربردش در کار واقعی: هر سری که ریتم روزانه یا سالانه دارد (ترافیک سایت، مصرف برق، تراکنش بانکی) سطل‌بندی لازم دارد. محدودیتش داده است: هر سطل فقط چند مشاهده دارد (اینجا 5)، پس هرچه سطل‌ها ریزتر شوند (مثلاً «ماه × روز هفته × ساعت»)، median و MAD هر سطل نویزی‌تر می‌شود. این همان معامله‌ی «سطل دقیق‌تر» در برابر «داده‌ی کافی در سطل» است.

</div>

<a id="isolation-forest"></a>

<div dir="rtl">

### IsolationForest در چند جمله

</div>

<div dir="rtl">

[`IsolationForest`](12-glossary.md#term-isolation-forest) از [scikit-learn](12-glossary.md#term-scikit-learn) یک مدل «بدون برچسب» است. ایده‌اش مثل پیدا کردن آدم عجیب در یک میدان شلوغ است: کسی که دور از جمعیت ایستاده با چند خط کشیدن روی نقشه از بقیه جدا می‌شود، ولی کسی که وسط جمعیت است به خط‌های زیادی نیاز دارد.

</div>

![برش‌های تصادفی؛ نقطه‌ی پرت با چند برش جدا می‌شود و بقیه با برش‌های خیلی بیشتر](figures/ch04_isolation.png)

<div dir="rtl">

مدل این کار را این‌طور انجام می‌دهد:

1. تعداد زیادی درخت تصادفی می‌سازد. هر درخت داده را با برش‌های تصادفی تکه می‌کند.
2. نقطه‌ی عجیب با چند برش تنها می‌شود، پس زود جدا می‌شود. نقطه‌ی معمولی میان بقیه گم است و دیرتر جدا می‌شود.
3. میانگین عمق جدا شدن، score را می‌سازد.

مدل از مفهوم «ساعت» و «فصل» خبر ندارد، مگر خودمان آن‌ها را به‌عنوان **[ویژگی](12-glossary.md#term-feature)** (`feature`، یعنی ستون ورودی مدل) بدهیم.

**مثال با عدد.** همان هشت عدد قبلی را در نظر بگیر: `[10, 11, 9, 10, 12, 10, 11, 95]`. در یک بعد، «برش» یعنی انتخاب یک عدد تصادفی بین کوچک‌ترین و بزرگ‌ترین عدد گروه فعلی و نگه‌داشتن طرفی که نقطه‌ی مورد نظر در آن است. هر بار تا وقتی نقطه تنها بماند برش می‌زنیم و تعداد برش‌ها را می‌شماریم. این کار را برای هر نقطه 20 هزار بار شبیه‌سازی کردیم و میانگین گرفتیم:

</div>

```text
point    average number of random cuts to isolate it
95       1.03     <- almost always one cut: any cut between 12 and 95 separates it
12       2.84
10       3.48     <- sits in the middle of the crowd: needs more cuts
```

<div dir="rtl">

`IsolationForest` همین را با صدها درخت و روی چند ویژگی انجام می‌دهد و میانگین تعداد برش را (با یک نرمال‌سازی) به score تبدیل می‌کند: هرچه برش کمتر، score عجیب‌تر. کاربردش وقتی است که «معمول» را نمی‌شود با یک جمله تعریف کرد، مثلاً ده‌ها ویژگی داری و baseline‌ای که بشود با median و MAD ساخت وجود ندارد. محدودیت‌هایش: score توضیح نمی‌دهد «چرا عجیب است» (برخلاف «انتظار داشتیم 19، دیدیم 88»)؛ مقدار خام را با فصل و ساعت اشتباه می‌گیرد مگر اینکه یا ویژگی فصلی بدهیم یا به‌جای عدد خام، اختلاف از مقدار معمول را بدهیم؛ و برخلاف robust z که عددش را مستقیم می‌شود تفسیر کرد، score این مدل مقیاس ثابتی ندارد و باید روی یک بخش جدا از داده برایش آستانه تعیین کنیم (در بخش طراحی ارزیابی می‌بینیم).

</div>

<a id="alert-recall"></a>

<div dir="rtl">

### alert، false alert و recall

</div>

<div dir="rtl">

یک ناهنجاری واقعی معمولاً چند ساعت طول می‌کشد. مثلاً یک روز آلودگی شدید چند ساعت پشت‌سرهم score بالا می‌دهد. اگر برای هر ساعت جدا alert بفرستیم، برای یک اتفاق چند پیام می‌رسد و آدم‌ها خسته می‌شوند.

</div>

![ساعت‌های flag‌شده که حداکثر 3 ساعت از هم فاصله دارند در یک alert ادغام می‌شوند](figures/ch04_alert_merge.png)

<div dir="rtl">

پس ساعت‌های flag‌شده (ساعت‌هایی که score‌شان از آستانه بالاتر رفته) را ادغام می‌کنیم: اگر فاصله‌ی دو ساعت flag‌شده حداکثر 3 ساعت باشد، هر دو در **یک alert** می‌روند. با 3 ساعت، یک وقفه‌ی کوتاه وسط یک رویداد را دو alert حساب نمی‌کنیم و دو رویداد جدا را هم یکی نمی‌کنیم. با این تعریف دو عدد را اندازه می‌گیریم:

- **[recall](12-glossary.md#term-recall)** (بازیابی): از ناهنجاری‌های واقعی، چند درصد را گرفتیم؟
- **false alerts per week**: در هفته چند alert دادیم که ناهنجاری واقعی نبود؟

> **یادآوری: recall، precision و آستانه در این فصل**
>
> **چیست؟** فرض کن 40 ناهنجاری تزریق کرده‌ایم و detector برای 19 تای آن‌ها alert داده است. این 19 مورد «درست گرفته‌شده» (TP) هستند و 21 مورد «از دست رفته» (FN). **recall** سهم گرفته‌شده‌ها از همه‌ی ناهنجاری‌های واقعی است: `19 / 40 = 0.475`. alertی که ناهنجاری واقعی نبوده «هشدار اشتباه» (FP) است. **precision** می‌پرسد از alertهایی که دادیم چه سهمی درست بود. **آستانه** (threshold) عددی است که score باید از آن بالاتر برود تا alert بدهیم.
>
> **چرا اینجا؟** اگر فقط recall را نگاه کنیم، detectorی که همه‌چیز را alert بدهد recall برابر 1 می‌گیرد و بی‌فایده است. پس همیشه یک معیار «هزینه‌ی هشدار» کنارش لازم است. دام: recall بدون false alert (و بالعکس) بی‌معناست.
>
> **چطور؟** روی داده‌ی بدون برچسب، precision را نمی‌شود حساب کرد، چون نمی‌دانیم کدام alertها واقعاً اشتباه بوده‌اند. به‌جایش `false alerts per week` را می‌شماریم (مثلاً `9 / 156 = 0.058`) و آستانه را بالا یا پایین می‌بریم تا معامله‌ی recall و false alert را ببینیم.
>
> برای جزئیات بیشتر: [فصل 1، precision، recall و F1](01-stats-ml-fundamentals.md#precision-recall) و [ماتریس درهم‌ریختگی](01-stats-ml-fundamentals.md#confusion-matrix)

**خودآزمایی:** اگر آستانه را پایین‌تر بیاوریم، recall و false alert هر کدام چه می‌شوند؟ چرا؟

</div>

<details dir="rtl">
<summary dir="rtl">جواب</summary>

<div dir="rtl">

هر دو معمولاً بالا می‌روند. با آستانه‌ی پایین‌تر، نقطه‌های بیشتری alert می‌گیرند. بعضی از آن‌ها ناهنجاری واقعی‌اند (recall بالاتر) و بعضی فقط نوسان معمولی‌اند (false alert بیشتر).

</div>

</details>

<div dir="rtl">

**مثال با عدد.** فرض کن ساعت‌های flag‌شده‌ی یک هفته (شماره‌ی ساعت از ابتدای هفته) این‌ها باشند:

</div>

```text
flagged hours = [3, 4, 5, 8, 9, 20, 22, 40]          (8 flagged hours)

merge rule: a flagged hour joins the previous alert if it is at most 3 hours after the last flagged hour
  3, 4, 5      -> gaps 1, 1                 -> one alert
  8            -> gap 8 - 5 = 3 (<= 3)      -> same alert, so hours 3..9 are one alert
  9            -> gap 1                     -> same alert
  20           -> gap 20 - 9 = 11 (> 3)     -> a NEW alert
  22           -> gap 2                     -> same alert (hours 20..22)
  40           -> gap 18                    -> a NEW alert
result: 3 alerts: [3..9], [20..22], [40]      (8 flagged hours become 3 messages)
```

<div dir="rtl">

حالا دو معیار را با یک مثال فرضی حساب کن. فرض کن 40 ناهنجاری تزریق کرده‌ایم و detector برای 19 تای آن‌ها alert داده است، و روی 156 هفته‌ی داده‌ی واقعی 9 alert داده که ناهنجاری شناخته‌شده‌ای کنارشان نبوده:

</div>

```text
recall = 19 / 40 = 0.475
false alerts per week = 9 / 156 = 0.058      (about one false alert every 17 weeks)
```

<div dir="rtl">

اگر آستانه را پایین بیاوریم، شاید recall به 0.60 برسد، ولی false alert هم مثلاً به 0.3 در هفته (تقریباً هر سه هفته یک بار) می‌رسد. اینکه کدام نقطه بهتر است تصمیم محصول است، نه آمار: برای هشدار آلودگی که فقط یک ایمیل است false alert ارزان است، ولی برای هشداری که پیجر یک مهندس را به صدا درمی‌آورد گران است و آدم‌ها بعد از چند هشدار اشتباه آن را نادیده می‌گیرند. محدودیت فاصله‌ی 3 ساعت: اگر کوچک‌تر باشد یک رویداد چندبخشی چند alert می‌شود و اگر بزرگ‌تر باشد دو رویداد جدا یکی می‌شوند.

</div>

<a id="sec-3"></a>

<div dir="rtl">

## داده: آلودگی ساعتی هوای تهران

</div>

<!-- data-box: tehran-pm25, nab -->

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

| `nab` | Numenta Anomaly Benchmark (NAB) - realKnownCause + labels (en) |
|---|---|
| Source page | <https://github.com/numenta/NAB> |
| Direct file URL | <https://raw.githubusercontent.com/numenta/NAB/master/data/realKnownCause/nyc_taxi.csv><br><https://raw.githubusercontent.com/numenta/NAB/master/data/realKnownCause/machine_temperature_system_failure.csv><br><https://raw.githubusercontent.com/numenta/NAB/master/data/realKnownCause/ec2_request_latency_system_failure.csv><br><https://raw.githubusercontent.com/numenta/NAB/master/data/realKnownCause/ambient_temperature_system_failure.csv><br><https://raw.githubusercontent.com/numenta/NAB/master/data/realKnownCause/cpu_utilization_asg_misconfiguration.csv><br><https://raw.githubusercontent.com/numenta/NAB/master/labels/combined_windows.json><br><https://raw.githubusercontent.com/numenta/NAB/master/labels/combined_labels.json> |
| Licence | MIT (repository LICENSE.txt, Copyright 2014-2024 Numenta Inc.) - <https://github.com/numenta/NAB/blob/master/LICENSE.txt> |
| Size | 1.9 MB download, 1.9 MB on disk |
| Command | `uv run python code/get_data.py nab` |
| Manual download | save as `data/nab/nyc_taxi.csv`<br>save as `data/nab/machine_temperature_system_failure.csv`<br>save as `data/nab/ec2_request_latency_system_failure.csv`<br>save as `data/nab/ambient_temperature_system_failure.csv`<br>save as `data/nab/cpu_utilization_asg_misconfiguration.csv`<br>save as `data/nab/combined_windows.json`<br>save as `data/nab/combined_labels.json` |
| Offline copy | `datasets/nab/` is tracked in git (the licence allows redistribution), so the scripts also work offline |

<div dir="rtl">

اگر دانلود خودکار جواب نداد (فیلتر، proxy، آفلاین)، فایل‌ها را با مرورگر از «Direct file URL» بگیر و دقیقاً در مسیر `data/<name>/` بگذار؛ بعد `uv run python code/get_data.py --verify` را اجرا کن تا هش فایل‌ها چک شود. نسخه‌ی آفلاین مجموعه‌داده‌هایی که مجوزشان اجازه می‌دهد در پوشه‌ی `datasets/` هست و اسکریپت‌ها در نبود `data/` خودکار از آن استفاده می‌کنند.

</div>

<!-- /data-box -->

<div dir="rtl">

فایل `PM2.5_Tehran.xlsx` غلظت ساعتی PM2.5 (بر حسب میکروگرم بر مترمکعب) را از 35 ایستگاه شهر و یک ستون `Tehran` (میانگین شهر) نشان می‌دهد. ستون‌های تاریخ میلادی و شمسی هر دو هستند. چند نکته‌ی صادقانه:

- **منبع و مجوز:** مجوز روی صفحه‌ی مجموعه‌داده نیامده و منبع اصلی داده هم مستند نشده. برای همین فقط برای آموزش از آن استفاده می‌کنیم و بازنشرش نمی‌کنیم.
- خواندن فایل xlsx حدود 40 ثانیه طول می‌کشد. اسکریپت زیر یک بار ستون‌های لازم را در یک فایل [parquet](12-glossary.md#term-parquet) (قالب ستونی و فشرده) کنار داده cache می‌کند (با نوشتن اتمیک، تا اگر وسط کار قطع شد فایل نیمه‌کاره نماند).
- ما فقط از **میانگین شهر** (ستون `Tehran`) استفاده می‌کنیم و در بخش ایستگاه‌ها سراغ ستون تک‌تک ایستگاه‌ها می‌رویم.

</div>

```python
"""Shared loader for the Tehran hourly PM2.5 series (used by chapters 04 and 05).

The xlsx takes ~40 s to parse, so the columns we need are cached once as a parquet
file next to the raw data (atomic write: a crash can never leave a half-written cache).
"""
from __future__ import annotations

import os

import pandas as pd

from common import dataset_dir, dataset_file

CACHE_NAME = "pm25_tehran_hourly.parquet"


def load_pm25_hourly() -> pd.DataFrame:
    """Columns: timestamp (hourly, local clock), pm25 (city aggregate, ug/m3, NaN = missing),
    jy / jm / jd (Jalali year, month, day)."""
    folder = dataset_dir("tehran-pm25")
    cache = folder / CACHE_NAME
    if cache.exists():
        return pd.read_parquet(cache)
    raw = pd.read_excel(dataset_file("tehran-pm25", "PM2.5_Tehran.xlsx"))
    df = pd.DataFrame(
        {
            "timestamp": pd.to_datetime(raw[["Year", "Month", "Day", "Hour"]].rename(columns=str.lower)),
            "pm25": raw["Tehran"].astype(float),
            "jy": raw["Year.1"].astype(int),
            "jm": raw["Month.1"].astype(int),
            "jd": raw["Day.1"].astype(int),
        }
    )
    tmp = cache.with_suffix(".tmp")
    df.to_parquet(tmp, index=False)
    os.replace(tmp, cache)  # atomic on the same filesystem
    return df


STATIONS_CACHE = "pm25_tehran_stations.parquet"
NON_STATION = {"Year", "Month", "Day", "Hour", "Year.1", "Month.1", "Day.1", "Hour.1", "date", "Tehran"}


def load_pm25_stations() -> pd.DataFrame:
    """One column per monitoring station (hourly PM2.5, NaN = missing), indexed by timestamp."""
    folder = dataset_dir("tehran-pm25")
    cache = folder / STATIONS_CACHE
    if cache.exists():
        return pd.read_parquet(cache)
    raw = pd.read_excel(dataset_file("tehran-pm25", "PM2.5_Tehran.xlsx"))
    ts = pd.to_datetime(raw[["Year", "Month", "Day", "Hour"]].rename(columns=str.lower))
    st = raw[[c for c in raw.columns if c not in NON_STATION]].astype(float)
    st.index = ts
    st.index.name = "timestamp"
    tmp = cache.with_suffix(".tmp")
    st.to_parquet(tmp)
    os.replace(tmp, cache)
    return st
```

<a id="timezone-dst"></a>

<div dir="rtl">

> **تاریخ، منطقه‌ی زمانی و DST**
>
> **چیست؟** ستون `timestamp` در این فایل از چهار ستون `Year`، `Month`، `Day` و `Hour` ساخته می‌شود و **naive** است، یعنی هیچ [منطقه‌ی زمانی](12-glossary.md#term-time-zone)‌ای به آن وصل نیست (`t.tz` برابر `None` است). منبع داده (Tehran-Airnow) هم نگفته این ساعت‌ها UTC هستند یا ساعت دیواری تهران. فرض کاری ما این است که «ساعت 18» یعنی ساعت 18 به وقت تهران، یعنی همان ساعتی که آدم‌ها روی ساعت دیواری می‌بینند؛ این را از خود فایل نمی‌شود ثابت کرد؛ شاهدی که پایین‌تر می‌آید فقط «ساعت دیواری با DST» را رد می‌کند و بین UTC و ساعت ثابت تهران فرقی نمی‌گذارد.
>
> **چرا مهم است؟** سطل‌های «ساعت از روز» و «روز هفته» به معنای محلی ساعت وابسته‌اند (ترافیک عصر، تعطیلی جمعه). اگر داده در واقع UTC بود، ایران 3:30 ساعت جلوتر است (UTC+3:30)؛ پس «ساعت 18 از روز» جای ساعت 21:30 تهران را می‌گرفت، اوج ترافیک به سطل اشتباه می‌افتاد، و حدود `3.5 / 24 = 15` درصد از ردیف‌های هر «جمعه» در واقع شنبه بود. در سالی که ساعت رسمی یک ساعت جلو می‌رفت، فاصله‌ی UTC و تهران هم بین 3:30 و 4:30 جابه‌جا می‌شد، پس یک رویداد ثابت محلی (مثل 18:00) در UTC ساعتش را در طول سال عوض می‌کرد و سطل «ماه × ساعت» در ماه‌های تغییر ساعت دو الگو را قاطی می‌کرد.
>
> **داده چه نشان می‌دهد؟** `ch04_g_timezone_check.py` را اجرا کردیم. فایل 96432 ردیف دارد، از `2011-03-21 00:00` تا `2022-03-20 23:00`، روی یک شبکه‌ی ساعتی کاملاً منظم: 0 ساعت تکراری، 0 ساعت جاافتاده، و همه‌ی 4018 روز دقیقاً 24 ردیف دارند (از جمله روزهای نزدیک 21 و 22 مارس و 21 و 22 سپتامبر). ایران تا سال 1401 (2022) ساعت تابستانی داشت و از 2023 دیگر ندارد (قاعده‌ی دقیق سال‌به‌سال را مطمئن نیستیم و ادعا نمی‌کنیم). اگر ستون‌ها ساعت دیواری واقعی با DST بودند، پایگاه‌داده‌ی منطقه‌ی زمانی‌ای که همراه Python و pandas نصب می‌شود می‌گفت در این 11 سال 11 ساعت اصلاً وجود نداشته (بهار) و 11 ساعت دو بار آمده (پاییز)، یعنی 22 ردیف مشکل‌دار. فایل هیچ‌کدام را ندارد. پس این ساعت‌ها یک برچسب پیوسته‌ی ساعتی هستند، نه ساعت دیواری ثبت‌شده. ما نمی‌دانیم برچسب‌ها ساعت استاندارد تهران بوده‌اند یا ساعت دیواری با DST؛ ولی نتیجه‌ی عملی این است که در هر حالت بیشترین ابهام یک ساعت است و برای سطل‌های «ماه × ساعت» که الگوی نرم روزانه را می‌گیرند قابل‌تحمل است. فقط به «ساعت دقیق» یک رویداد (مثلاً ساعت شروع یک آتش‌بازی) از این داده تکیه نکن.
>
> **چطور محلی‌سازی کنیم؟** اگر داده‌ی خودت naive است و می‌دانی ساعت‌ها UTC هستند، اول با `tz_localize("UTC")` بگو «این ساعت‌ها UTC‌اند» و بعد با `tz_convert("Asia/Tehran")` به ساعت تهران ببر. `tz_localize` فقط **برچسب منطقه** را به یک زمان naive می‌چسباند و عدد ساعت را عوض نمی‌کند؛ `tz_convert` همان لحظه را در منطقه‌ی دیگری نشان می‌دهد و ساعت عوض می‌شود. اگر ساعت‌ها ساعت دیواری تهران‌اند، مستقیم `tz_localize("Asia/Tehran")` بزن؛ در ساعت جاافتاده‌ی بهار و ساعت تکراری پاییز pandas خطا می‌دهد، مگر با `nonexistent=` و `ambiguous=` تکلیف را روشن کنی.

</div>

```python
import pandas as pd

ts = pd.Series(pd.to_datetime(["2020-01-10 12:00", "2020-07-10 12:00"]))   # naive: no time zone
utc = ts.dt.tz_localize("UTC")                                             # label: these are UTC instants
print(utc.dt.tz_convert("Asia/Tehran").astype(str).tolist())
# ['2020-01-10 15:30:00+03:30', '2020-07-10 16:30:00+04:30']   winter +3:30, DST summer +4:30
```

```text
timestamp dtype: datetime64[us], time zone attached: None
rows: 96432, duplicated timestamps: 0, missing hours on a full hourly grid: 0
calendar days: 4018, days without exactly 24 rows: 0
as real Tehran wall-clock times: 11 hours would not exist (spring), 11 would be ambiguous (autumn)
['2020-01-10 15:30:00+03:30', '2020-07-10 16:30:00+04:30']
```

<div dir="rtl">

### نگاه اول به داده

اسکریپت زیر فقط **دوره‌ی fit** (1392 تا 1396) را نگاه می‌کند؛ fit یعنی همان بخشی از داده که baseline را از آن می‌سازیم (جدول تقسیم زمانی پایین‌تر کامل‌تر توضیح می‌دهد). قاعده‌ی کلی این است که سال‌های test را قبل از ساخت مدل نمی‌بینیم، حتی برای رسم نمودار.

اجرا (از پوشه‌ی اصلی دوره؛ اگر فایل `ch04_pm25.py` بالا را جدا اجرا کنی چیزی چاپ نمی‌کند، چون فقط کتابخانه‌ی کوچکی است که اسکریپت‌های دیگر آن را import می‌کنند):

</div>

```bash
uv run python code/ch04_a_look.py
```

<div dir="rtl">

اولین اجرا حدود 40 ثانیه طول می‌کشد (خواندن xlsx، یعنی فایل اکسل)؛ اجراهای بعدی از cache می‌خوانند و سریع‌اند. کد:

</div>

```python
"""Chapter 04 - first look at the Tehran hourly PM2.5 series (fit period only: we never peek at the test years)."""
from __future__ import annotations

import pandas as pd

from ch04_pm25 import load_pm25_hourly

FIT_START, FIT_END = pd.Timestamp("2013-03-21"), pd.Timestamp("2018-03-21")


def main() -> None:
    raw = load_pm25_hourly()
    print(f"raw file: {len(raw)} hourly rows, {raw.timestamp.min()} .. {raw.timestamp.max()}")
    miss = raw.pm25.isna().groupby(raw.timestamp.dt.year).mean()
    print(f"share of missing hours: 2011 = {miss[2011]:.3f}, 2012 = {miss[2012]:.3f}, 2013 and later = {miss.loc[2013:].max():.3f}")

    fit = raw[(raw.timestamp >= FIT_START) & (raw.timestamp < FIT_END)].dropna(subset=["pm25"])
    s = fit.set_index("timestamp").pm25
    print(f"\nfit period: {len(s)} hours, median {s.median():.1f}, min {s.min():.1f}, max {s.max():.1f} ug/m3")
    by_hour = s.groupby(s.index.hour).median()
    print(f"median by hour of day:  quietest {by_hour.idxmin():02d}:00 = {by_hour.min():.1f},  dirtiest {by_hour.idxmax():02d}:00 = {by_hour.max():.1f}")
    names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    by_dow = s.groupby(s.index.day_of_week).median()
    print("median by weekday:      " + "  ".join(f"{n} {v:.1f}" for n, v in zip(names, by_dow)))
    by_month = s.groupby(s.index.month).median()
    print("median by month:        " + "  ".join(f"{m} {v:.1f}" for m, v in by_month.items()))
    print(f"\nspread of the three patterns (max - min of the medians): hour {by_hour.max() - by_hour.min():.1f}, "
          f"weekday {by_dow.max() - by_dow.min():.1f}, month {by_month.max() - by_month.min():.1f}")


if __name__ == "__main__":
    main()
```

```text
raw file: 96432 hourly rows, 2011-03-21 00:00:00 .. 2022-03-20 23:00:00
share of missing hours: 2011 = 0.099, 2012 = 0.095, 2013 and later = 0.000

fit period: 43824 hours, median 32.1, min 4.3, max 404.3 ug/m3
median by hour of day:  quietest 17:00 = 26.5,  dirtiest 00:00 = 37.3
median by weekday:      Mon 31.9  Tue 33.5  Wed 33.5  Thu 32.9  Fri 29.9  Sat 31.7  Sun 31.7
median by month:        1 39.6  2 33.8  3 23.6  4 23.9  5 26.1  6 34.6  7 34.0  8 33.0  9 33.6  10 33.4  11 36.7  12 43.8

spread of the three patterns (max - min of the medians): hour 10.9, weekday 3.6, month 20.2
```

<div dir="rtl">

این خروجی سه چیز می‌گوید:

- **ماه** مهم‌ترین الگو است: اختلاف median ماه‌ها 20.2 میکروگرم است (ژانویه و دسامبر آلوده، مارس و آوریل تمیز؛ ماه‌ها میلادی‌اند).
- **ساعت** الگوی متوسطی دارد: اختلاف 10.9 (نیمه‌شب بدترین ساعت است، ساعت 17 بهترین).
- **روز هفته** تقریباً بی‌اثر است: اختلاف 3.6، و فقط جمعه کمی تمیزتر است.
- داده‌ی سال‌های میلادی 2011 و 2012 (تقریباً 1390 و 1391 شمسی) حدود 10 درصد ساعت‌های خالی دارد، ولی از 2013 (از 1392 شمسی) به بعد هیچ ساعت خالی‌ای در ستون `Tehran` نیست. به همین دلیل ما از 1392 شروع می‌کنیم.

پس حدس ما این است که سطل‌بندی «ماه × ساعت» از «روز هفته × ساعت» بهتر است. حدس را اندازه می‌گیریم.

</div>

<a id="anomaly-eval"></a>

<div dir="rtl">

## طراحی ارزیابی (قبل از کد)

</div>

<div dir="rtl">

برچسب نداریم. پس به‌جای «ناهنجاری واقعی»، دو منبع حقیقت می‌سازیم:

1. **تزریق** (injection): به بخش test چند ناهنجاری مصنوعی اضافه می‌کنیم. زمان، اندازه و شکل را خودمان می‌دانیم (مثلاً «یک ساعت، <bdi>+80</bdi> میکروگرم» یا «شش ساعت پشت‌سرهم، <bdi>+40</bdi>»). از هر نوع تزریق (هر ترکیب طول و اندازه در جدول اصلی کد) 40 تا، در جاهای تصادفی ولی دست‌کم 72 ساعت (سه شبانه‌روز) از هم دور، تا اثر دو تزریق قاطی نشود. از آن recall را حساب می‌کنیم.
2. **false alert روی داده‌ی واقعی:** alertهایی که روی test دست‌نخورده می‌دهیم. تا وقتی ندانیم علتشان چیست، آن‌ها را «false» می‌شماریم. این‌ها در واقع سقف false alert هستند، چون بعضی ممکن است رویداد واقعی باشند.

</div>

![تقسیم زمانی fit و calibration و test و ناهنجاری‌های تزریق‌شده در test](figures/ch04_eval_split.svg)

<div dir="rtl">

> **یادآوری: train، calibration، test و تقسیم زمانی در این فصل**
>
> **چیست؟** داده را به سه بخش جدا تقسیم می‌کنیم. بخش اول برای ساختن baseline است (fit). بخش دوم برای انتخاب آستانه است (calibration، همان نقش validation). بخش سوم فقط برای امتیاز نهایی است (test). چون داده سری زمانی است، بخش‌ها به ترتیب زمان می‌آیند: اول گذشته، بعد آینده.
>
> **چرا اینجا؟** detector در production فقط گذشته را می‌بیند. اگر ردیف‌ها را تصادفی قاطی کنیم، baseline از آینده خبر دارد و امتیاز خوش‌بینانه می‌شود (این همان نشت داده یا leakage است). اگر آستانه را هم روی test انتخاب کنیم، test دیگر «دیده‌شده» است و عدد نهایی قابل‌اعتماد نیست.
>
> **چطور؟** در این فصل fit برابر 43824 ساعت (5 سال)، calibration برابر 8760 ساعت (1 سال) و test برابر 26304 ساعت (3 سال) است. تابع `split` ردیف‌ها را با تاریخ برش می‌دهد. median و MAD هر سطل فقط از fit می‌آیند، آستانه فقط از calibration، و test تا آخر دست‌نخورده می‌ماند.
>
> برای جزئیات بیشتر: [فصل 1، train / validation / test](01-stats-ml-fundamentals.md#train-val-test)، [split زمانی](01-stats-ml-fundamentals.md#temporal-split) و [data leakage](01-stats-ml-fundamentals.md#leakage)

**خودآزمایی:** چرا آستانه را با نگاه‌کردن به test انتخاب نکنیم، حتی اگر recall بهتری بدهد؟

</div>

<details dir="rtl">
<summary dir="rtl">جواب</summary>

<div dir="rtl">

چون آستانه با دیدن test «تنظیم» شده و عدد test دیگر نشان نمی‌دهد detector روی داده‌ی تازه چه می‌کند. در production test نداریم و عدد واقعی بدتر از آن چیزی درمی‌آید که گزارش کرده‌ایم.

</div>

</details>

<div dir="rtl">

تقسیم زمانی ([split زمانی](01-stats-ml-fundamentals.md#temporal-split)):

| بخش | بازه | کاربرد |
|---|---|---|
| fit | <bdi>2013-03-21</bdi> تا <bdi>2018-03-20</bdi> (5 سال) | ساختن baseline (median و MAD هر سطل)؛ دوره‌ی «یادگیری» معمول (به‌جز IsolationForest، در بقیه‌ی روش‌ها مدلی آموزش نمی‌دهیم؛ فقط آمار هر سطل را از گذشته می‌گیریم) |
| [calibration](12-glossary.md#term-calibration) | <bdi>2018-03-21</bdi> تا <bdi>2019-03-20</bdi> (1 سال) | فقط برای انتخاب آستانه نگه داشته می‌شود (همان نقش بخش `validation` یا `dev` در فصل‌های 1 و 2؛ اینجا به آن calibration می‌گوییم و با calibration احتمال‌ها در [فصل 8](08-calibration.md) فرق دارد) |
| test | <bdi>2019-03-21</bdi> تا <bdi>2022-03-20</bdi> (3 سال) | اندازه‌گیری نهایی |

مقایسه‌ی عادلانه‌ی detectorها: scoreهای آن‌ها هم‌مقیاس نیستند (عدد 4 در z با عدد 4 در score جنگل معنای متفاوتی دارد)، پس یک آستانه‌ی ثابت برای همه عادلانه نیست. دو راه داریم و هر دو را نشان می‌دهیم:

- **بودجه‌ی یکسان:** آستانه‌ی هر detector را طوری می‌گیریم که روی test واقعی حداکثر 16 alert بدهد (حدود 0.1 در هفته). پیدا کردن آستانه با جست‌وجوی دودویی (bisection) انجام می‌شود: هر بار بازه‌ی ممکن را نصف می‌کنیم. اگر alert زیاد شد آستانه را بالاتر می‌بریم و اگر کم شد پایین‌تر، تا تعداد به 16 برسد. فقط یک ظرافت: پایین آوردن آستانه معمولاً alert اضافه می‌کند، ولی می‌تواند دو alert نزدیک را به یکی هم **ادغام** کند (فاصله‌ی حداکثر 3 ساعت)؛ مثلاً اگر ساعت 10 و 14 alert باشند (2 alert)، پایین آوردن آستانه ممکن است ساعت 12 را هم flag کند و هر سه در یک alert ادغام شوند و تعداد از 2 به 1 کم شود. بنابراین تعداد alert همیشه فقط با پایین آمدن آستانه زیاد نمی‌شود و bisection ممکن است آستانه‌ای بدهد که «نزدیک به کوچک‌ترین آستانه‌ی مجاز» است، نه لزوماً خود آن. کد همیشه آستانه‌ای برمی‌گرداند که تعداد alertش از 16 بیشتر نیست، و برای مقایسه همین کافی است. حالا recallها قابل‌مقایسه‌اند. این برای ارزیابی خوب است، ولی در [production](12-glossary.md#term-production) نمی‌شود انجامش داد، چون آنجا test را از قبل نمی‌بینیم.
- **قاعده‌ی قابل‌استقرار** (در production هم می‌شود به‌کارش برد): آستانه برابر است با [صدک](12-glossary.md#term-percentile) 99.9 ([percentile](01-stats-ml-fundamentals.md#quantile)) از scoreهای سال calibration؛ یعنی عددی که 99.9 درصد scoreها از آن کوچک‌ترند. در سال calibration (8760 ساعت) فقط حدود 9 ساعت بالاتر از آن بود. هیچ داده‌ی test استفاده نمی‌شود، پس می‌بینیم false alert واقعاً چقدر درمی‌آید.

</div>

<div dir="rtl">

> **یادآوری: percentile (صدک) در این فصل**
>
> **چیست؟** صدک 90 یعنی عددی که 90 درصد داده از آن کوچک‌ترند. مثلاً اگر 10 score را از کوچک به بزرگ مرتب کنیم، صدک 90 تقریباً همان نهمین عدد است و فقط یکی (دهمی) بالاتر از آن می‌ماند. صدک 99.9 هم یعنی از هر هزار score فقط یکی بالاتر است.
>
> **چرا اینجا؟** برای هر detector یک آستانه‌ی قابل‌استقرار لازم داریم که برچسب نخواهد و با مقیاس score آن detector هماهنگ باشد. صدک بالای scoreهای calibration دقیقاً همین را می‌دهد. دام: صدک «تعداد هشدار» را کنترل می‌کند، نه «درستی هشدار» را.
>
> **چطور؟** سال calibration 8760 ساعت دارد. `8760 * 0.001 = 8.76`، پس حدود 9 ساعت بالاتر از آستانه می‌مانند. در کد: `np.nanquantile(scores, BUDGET)` با `BUDGET = 0.999`، که `scores` همان scoreهای سال calibration است.
>
> برای جزئیات بیشتر: [فصل 1، percentile و quantile](01-stats-ml-fundamentals.md#quantile)

**خودآزمایی:** اگر به‌جای صدک 99.9 صدک 99 می‌گرفتیم، در سال calibration تقریباً چند ساعت بالاتر از آستانه می‌ماند؟

</div>

<details dir="rtl">
<summary dir="rtl">جواب</summary>

<div dir="rtl">

حدود 88 ساعت، چون `8760 * 0.01 = 87.6`. آستانه پایین‌تر می‌آید و alert بیشتری می‌گیریم.

</div>

</details>

<a id="sec-5"></a>

<div dir="rtl">

## کد اصلی

</div>

<div dir="rtl">

پنج detector می‌سازیم. هر detector تابعی است که یک جدول داده می‌گیرد و برای هر ردیف یک score برمی‌گرداند (score بزرگ‌تر یعنی عجیب‌تر). در کد، این تابع‌ها را با `lambda` می‌نویسیم: `lambda d: d.x * 2` یعنی همان `def f(d): return d.x * 2` ولی کوتاه و بدون نام، تا بشود آن را در یک dict گذاشت و بعداً با نامش صدا زد.

- **A:** z-score کلاسیک با یک میانگین و std برای کل دوره‌ی fit
- **B:** robust z با یک median و MAD برای کل دوره
- **C:** robust z با سطل «روز هفته × ساعت» (168 سطل)
- **D:** robust z با سطل «ماه × ساعت» (288 سطل)
- **E:** `IsolationForest` با featureهای خام (مقدار، ساعت، روز هفته، ماه)

اجرا: `uv run python code/ch04_b_detectors.py`. چند خط کد که شاید برایت تازه باشد:

</div>

```python
median_abs_deviation(..., scale="normal")
```

<div dir="rtl">

همان «`1.4826 × MAD`» است که بالا گفتیم.

- `.clip(lower=1.0)` کف MAD هر سطل را 1 میکروگرم می‌کند. دلیل واقعی: MAD وقتی دقیقاً **صفر** می‌شود که دست‌کم نیمی از مقدارهای سطل با median برابر باشند (مثلاً سنسور چند هفته یک عدد ثابت بدهد یا داده گرد شده باشد). آن‌وقت `(x - median) / 0` برای هر مقدار متفاوت `inf` می‌دهد و آستانه خراب می‌شود. در PM2.5 تهران کمترین MAD سطل‌ها 8.9 (برای «روز هفته × ساعت») و 5.0 (برای «ماه × ساعت») است، پس کف هیچ‌وقت عمل نمی‌کند؛ بیمه است، نه تنظیم.
- `np.nanquantile` به‌جای `np.quantile` است، و سطلی که در fit دیده نشده باشد به median و MAD کل برمی‌گردد (`.fillna(med)`). بدون این‌ها، یک سطل ندیده یک score برابر `NaN` می‌دهد، `np.quantile` کل آستانه را `NaN` می‌کند و هیچ alertی دیگر ثبت نمی‌شود، آن هم بی‌صدا (`NaN > thr` همیشه `False` است).

</div>

```python
-forest.score_samples(...)
```

<div dir="rtl">

`IsolationForest` برای نقطه‌ی عادی عدد بزرگ‌تر می‌دهد (`score_samples` بین `-1` و `0` است؛ هرچه کوچک‌تر، عجیب‌تر)، پس علامتش را برعکس می‌کنیم تا مثل بقیه «بزرگ‌تر = عجیب‌تر» باشد. بعد از برعکس‌کردن، score بین 0 و 1 است: نقطه‌ی عادی حدود 0.4 تا 0.5 و نقطه‌ی عجیب نزدیک 0.65 به بالا (آستانه‌های جدول زیر هم همین حدودند). `n_estimators=200` تعداد درخت‌هاست و `random_state=SEED` تصادف را تکرارپذیر می‌کند. `max_samples` را ننوشته‌ایم؛ پیش‌فرضش `"auto"` یعنی هر درخت فقط از **256 ردیف** تصادفی ساخته می‌شود (نه از 43824 ردیف). این عمداً است: درخت ایزوله‌کننده با نمونه‌ی کوچک بهتر کار می‌کند و آموزشش سریع می‌ماند. پارامتر `contamination` هم لازم نیست، چون آستانه را خودمان از calibration می‌گیریم.

یک نکته‌ی درباره‌ی ویژگی `hour`: برای درخت، ساعت 23 و ساعت 0 دو عدد دور از هم (23 و 0) هستند، در حالی که روی ساعت دیواری کنار هم‌اند. راه درست‌تر ساعت **دایره‌ای** است: تصور کن ساعت‌ها را روی محیط یک دایره (مثل صفحه‌ی ساعت دیواری) بچینیم و مختصات `(x, y)` هر ساعت را با دو ستون `sin(2π·hour/24)` و `cos(2π·hour/24)` به مدل بدهیم تا 23 و 0 دقیقاً کنار هم بیفتند. در این فصل ساده نگهش داشتیم، چون برای مقایسه‌ی منصفانه‌تر است که IsolationForest را با کمترین مهندسی ویژگی ببینیم.

</div>

```python
lambda d, k=key, m=bmed, s=bmad: ...
```

<div dir="rtl">

در حلقه: `k=key` و بقیه مقدار همین دور حلقه را «قفل» می‌کنند. بدون آن، هر دو تابع C و D در آخر کار از سطل‌بندی دور آخر استفاده می‌کردند.

`d[k].map(m)` هر شماره‌ی سطل را با جدول `m` (یک `Series` که index آن شماره‌ی سطل است) جست‌وجو می‌کند و median همان سطل را برمی‌گرداند؛ یعنی هر ردیف baseline خودش را می‌گیرد. `.fillna(med)` جای سطل‌های بی‌جدول را با عدد کل پر می‌کند.

- `inject(...)` به `length` ساعت پشت‌سرهم در `n` جای تصادفی (دست‌کم 72 ساعت از هم دور) `size` میکروگرم اضافه می‌کند و بازه‌های تزریق را برمی‌گرداند. «پشت‌سرهم» یعنی `length` ردیف که واقعاً `length` ساعت متوالی‌اند؛ اگر در سری ساعتی خالی (حذف‌شده با `dropna`) باشد، ردیف‌های همسایه دیگر ساعت‌های همسایه نیستند. کد فقط شروع‌هایی را می‌پذیرد که اختلاف زمانی اول و آخر دقیقاً `length - 1` ساعت باشد، و با `iloc` (جای ردیف) می‌نویسد نه با `loc` (برچسب index). در test این فصل خالی نیست، پس چیزی عوض نمی‌شود. `recall(...)` می‌شمارد کدام بازه‌ها دست‌کم با یک alert هم‌پوشانی دارند.

</div>

```python
"""Chapter 04 - robust anomaly detection on the real Tehran hourly PM2.5 series.

The series has no labels, so we evaluate with INJECTED anomalies whose time, size and
shape we choose (known truth), plus the false alarms on the untouched real test data.
Temporal split:  fit 2013-03-21..2018-03-20  ->  calibration 2018-03-21..2019-03-20  ->  test 2019-03-21..
Every detector gets the same label-free alarm budget: the threshold is the 99.9th
percentile of its own scores on the calibration year (about 9 flagged hours per year).
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import median_abs_deviation
from sklearn.ensemble import IsolationForest

from ch04_pm25 import load_pm25_hourly
from common import SEED

FIT_START = pd.Timestamp("2013-03-21")   # 2011-2012 has ~10% missing hours, we start after it
FIT_END = pd.Timestamp("2018-03-21")
CALIB_END = pd.Timestamp("2019-03-21")
BUDGET = 0.999                            # calibration quantile used as threshold
MERGE_GAP = pd.Timedelta("3h")            # flagged hours closer than 3 h form ONE alert
SPACING = 72                              # injected events are at least 72 h apart


def load() -> pd.DataFrame:
    df = load_pm25_hourly()
    df = df[df.timestamp >= FIT_START].dropna(subset=["pm25"]).reset_index(drop=True)
    df["hour"] = df.timestamp.dt.hour
    df["dow"] = df.timestamp.dt.day_of_week          # 0 = Monday
    df["month"] = df.timestamp.dt.month
    df["hw"] = df.dow * 24 + df.hour                 # bucket: weekday x hour = 168 buckets
    df["hm"] = (df.month - 1) * 24 + df.hour         # bucket: month x hour   = 288 buckets
    return df


def split(df: pd.DataFrame):
    fit = df[df.timestamp < FIT_END]
    calib = df[(df.timestamp >= FIT_END) & (df.timestamp < CALIB_END)]
    test = df[df.timestamp >= CALIB_END].reset_index(drop=True)
    return fit, calib, test


def make_detectors(fit: pd.DataFrame) -> dict:
    """Each detector is a function: DataFrame -> anomaly score (bigger = more anomalous)."""
    mu, sd = fit.pm25.mean(), fit.pm25.std()
    med = fit.pm25.median()
    mad = median_abs_deviation(fit.pm25, scale="normal")  # 1.4826 * MAD, comparable to a std
    dets = {
        "A global z (mean/std)": lambda d: ((d.pm25 - mu) / sd).abs(),
        "B global robust z": lambda d: ((d.pm25 - med) / mad).abs(),
    }
    for key, label in [("hw", "C robust z, weekday x hour"), ("hm", "D robust z, month x hour")]:
        g = fit.groupby(key).pm25
        bmed = g.median()
        bmad = g.apply(lambda s: median_abs_deviation(s, scale="normal")).clip(lower=1.0)
        # a bucket never seen in fit would map to NaN (and a NaN threshold silences every alert):
        # fall back to the global median/MAD for such buckets
        dets[label] = lambda d, k=key, m=bmed, s=bmad: ((d.pm25 - d[k].map(m).fillna(med)) / d[k].map(s).fillna(mad)).abs()
    feats = lambda d: d[["pm25", "hour", "dow", "month"]].to_numpy()
    forest = IsolationForest(n_estimators=200, random_state=SEED).fit(feats(fit))
    dets["E IsolationForest (raw)"] = lambda d: pd.Series(-forest.score_samples(feats(d)), index=d.index)
    return dets


def merge_alerts(times: pd.Series) -> list[tuple[pd.Timestamp, pd.Timestamp]]:
    out: list[list[pd.Timestamp]] = []
    for t in times:
        if out and t - out[-1][1] <= MERGE_GAP:
            out[-1][1] = t
        else:
            out.append([t, t])
    return [(a, b) for a, b in out]


def inject(test: pd.DataFrame, length: int, size: float, n: int, seed: int):
    """Add `size` ug/m3 to `length` consecutive hours at n random places; return (copy, spans)."""
    rng = np.random.default_rng(seed)
    # `length` rows must really be `length` consecutive hours: skip starts that cross a gap in the series
    ts = test.timestamp.to_numpy()
    contiguous = (ts[length - 1:] - ts[: len(ts) - length + 1]) == np.timedelta64(length - 1, "h")
    starts: list[int] = []
    for i in rng.permutation(len(test) - length):
        if contiguous[i] and all(abs(i - s) >= SPACING for s in starts):
            starts.append(int(i))
        if len(starts) == n:
            break
    out = test.copy()
    spans = []
    for s in sorted(starts):
        out.iloc[s : s + length, out.columns.get_loc("pm25")] += size  # positional: no index assumptions
        spans.append((test.timestamp.iloc[s], test.timestamp.iloc[s + length - 1]))
    return out, spans


def recall(alerts, spans) -> float:
    hit = sum(any(a <= e and b >= s for a, b in alerts) for s, e in spans)
    return hit / len(spans)


def threshold_for_budget(scores: np.ndarray, times: pd.Series, max_alerts: int) -> float:
    """A threshold whose number of merged alerts on the clean series is <= max_alerts (bisection).

    Lowering the threshold usually adds alerts, but it can also MERGE two alerts into one, so the
    count is not strictly monotone. The bisection therefore keeps `hi` always feasible (count <= max_alerts)
    and returns a threshold close to the smallest feasible one, not a guaranteed minimum.
    """
    lo, hi = float(scores.min()), float(scores.max())
    for _ in range(50):
        mid = (lo + hi) / 2
        if len(merge_alerts(times[scores > mid])) > max_alerts:
            lo = mid
        else:
            hi = mid
    return hi


def main() -> None:
    df = load()
    fit, calib, test = split(df)
    weeks = (test.timestamp.max() - test.timestamp.min()).days / 7
    print(f"fit rows={len(fit)}  calibration rows={len(calib)}  test rows={len(test)}  test weeks={weeks:.0f}")
    print(f"pm25 in fit period: median={fit.pm25.median():.1f}  scaled MAD={median_abs_deviation(fit.pm25, scale='normal'):.1f}  "
          f"mean={fit.pm25.mean():.1f}  std={fit.pm25.std():.1f}")

    print(f"median pm25 by period: fit {fit.pm25.median():.1f}, calibration {calib.pm25.median():.1f}, test {test.pm25.median():.1f}")
    dets = make_detectors(fit)
    scenarios = [("spike 1h +40", 1, 40), ("spike 1h +80", 1, 80), ("spike 1h +160", 1, 160),
                 ("burst 6h +20", 6, 20), ("burst 6h +40", 6, 40)]
    budget = round(0.1 * weeks)  # 0.1 false alerts per week = about one per 10 weeks
    print(f"\n1) Same false-alert budget for everybody: {budget} alerts in {weeks:.0f} weeks on the real test data")
    print(f"{'detector':30s} {'thr':>6s} " + " ".join(f"{n:>14s}" for n, _, _ in scenarios))
    for name, fn in dets.items():
        scores = fn(test).to_numpy()
        thr = threshold_for_budget(scores, test.timestamp, budget)
        row = f"{name:30s} {thr:6.2f} "
        for i, (_, length, size) in enumerate(scenarios):
            injected, spans = inject(test, length, size, n=40, seed=SEED + i)
            alerts = merge_alerts(injected.timestamp[fn(injected) > thr])
            row += f"{recall(alerts, spans):14.2f} "
        print(row)

    print("\n2) A deployable rule: threshold = 99.9th percentile of the calibration year (no test data used)")
    print(f"{'detector':30s} {'thr':>6s} {'false alerts/week':>18s}")
    for name, fn in dets.items():
        thr = float(np.nanquantile(fn(calib), BUDGET))
        n_alerts = len(merge_alerts(test.timestamp[fn(test) > thr]))
        print(f"{name:30s} {thr:6.2f} {n_alerts / weeks:18.2f}")


if __name__ == "__main__":
    main()
```

```text
fit rows=43824  calibration rows=8760  test rows=26304  test weeks=156
pm25 in fit period: median=32.1  scaled MAD=13.6  mean=35.3  std=16.8
median pm25 by period: fit 32.1, calibration 25.5, test 26.5

1) Same false-alert budget for everybody: 16 alerts in 156 weeks on the real test data
detector                          thr   spike 1h +40   spike 1h +80  spike 1h +160   burst 6h +20   burst 6h +40
A global z (mean/std)            3.73           0.05           0.75           1.00           0.00           0.15 
B global robust z                4.83           0.05           0.75           1.00           0.00           0.15 
C robust z, weekday x hour       5.87           0.05           0.70           1.00           0.00           0.10 
D robust z, month x hour         3.87           0.40           0.90           1.00           0.03           0.47 
E IsolationForest (raw)          0.65           0.03           0.12           0.57           0.00           0.10 

2) A deployable rule: threshold = 99.9th percentile of the calibration year (no test data used)
detector                          thr  false alerts/week
A global z (mean/std)            2.45               0.40
B global robust z                3.25               0.40
C robust z, weekday x hour       4.07               0.35
D robust z, month x hour         4.88               0.06
E IsolationForest (raw)          0.62               0.34
```

<div dir="rtl">

### این اعداد چه می‌گویند؟

اول راه خواندن جدول: ستون `thr` آستانه‌ی همان detector است. واحدش با بقیه فرق دارد، پس `thr` ردیف‌ها را با هم مقایسه نکن. هر عدد در ستون‌های «`spike/burst`» یک recall است. چون 40 رویداد تزریق کرده‌ایم، هر رویداد گرفته‌شده به recall مقدار `1/40 = 0.025` اضافه می‌کند؛ پس 0.05 یعنی 2 رویداد از 40.

جای این 40 رویداد تصادفی است، پس با SEED دیگر recallها کمی جابه‌جا می‌شوند. با SEED دیگر امتحان کردیم: تا حدود 0.1 در A تا D و تا حدود 0.3 در E؛ جدول دوم تقریباً ثابت ماند. ولی نتیجه‌ی کلی همان است: D بهترین است.

- **سطل مناسب مهم‌ترین تصمیم است.** با بودجه‌ی یکسان، D (ماه × ساعت) روی ناهنجاری‌های متوسط از بقیه خیلی بهتر است: recall برای «یک ساعت <bdi>+40</bdi>» برابر 0.40 است، در حالی که A و B و C فقط 0.05 می‌گیرند. «شش ساعت <bdi>+40</bdi>» هم از 0.10 تا 0.15 به 0.47 می‌رسد. دلیلش این است که baseline D فصل را می‌شناسد و پراکندگی کوچک‌تر دارد، پس همان <bdi>+40</bdi> نسبت به آن بزرگ‌تر دیده می‌شود.
- **ناهنجاری خیلی بزرگ را همه می‌گیرند** (<bdi>+160</bdi> برای همه‌ی روش‌های z یعنی 1.00) و **ناهنجاری خیلی کوچک را هیچ‌کس** («شش ساعت <bdi>+20</bdi>»، تقریباً 0). هیچ روشی جادو نیست؛ اندازه‌ی ناهنجاری نسبت به نوسان طبیعی تعیین می‌کند که قابل‌دیدن هست یا نه.
- **A و B و C نتیجه‌ی تقریباً یکسانی دارند.** شاید تعجب کنی که چرا A (کلاسیک) و B (مقاوم) دقیقاً یک نتیجه دادند. اینجا داده‌ی fit بزرگ و تمیز است، و با بودجه‌ی یکسان به هر دو گفتیم «حدود 16 alert برای عجیب‌ترین نقطه‌ها بده». وقتی فقط 16 تای اول را برمی‌داری، مهم نیست مقیاس نمره‌ها فرق کند، چون بزرگ‌ترین آلودگی‌ها هنوز همان 16 نقطه هستند. C هم که سطل «روز هفته × ساعت» دارد چیز تازه‌ای اضافه نمی‌کند، چون روز هفته الگوی ضعیفی است. برتری median/MAD وقتی دیده می‌شود که داده‌ی fit خراب باشد یا آستانه‌ی ثابت (مثلاً `z > 4`) بگذاری (تمرین 2).
- **`IsolationForest` روی featureهای خام** (E) ضعیف‌تر است: «بالا بودن نسبت به این ساعت و این ماه» را باید خودش کشف کند. در بخش NAB می‌بینیم که وقتی به‌جای مقدار خام «[residual](12-glossary.md#term-residual) فصلی» (فاصله از baseline) را به آن بدهیم بهتر می‌شود؛ یعنی کار اصلی را baseline می‌کند، نه مدل.
- **قاعده‌ی قابل‌استقرار** (جدول دوم): D با آستانه‌ی 4.88 روی 156 هفته‌ی test حدود 0.06 false alert در هفته می‌دهد (9 alert)، ولی A و B و E حدود 0.34 تا 0.40 در هفته، یعنی 6 برابر بیشتر. باز هم دلیل، baseline فصلی است: بدون آن هر زمستان پر از «ناهنجاری» می‌شود که فقط زمستان است.

</div>

<a id="sec-6"></a>

<div dir="rtl">

## ناهنجاری‌های واقعی: فقط نگاه می‌کنیم، حکم صادر نمی‌کنیم

</div>

<div dir="rtl">

حالا همان detector D را روی داده‌ی واقعی test می‌بینیم که چه چیزهایی را flag کرده. برای هر alert یک توضیح قابل‌خواندن چاپ می‌کنیم: چه زمانی، چند ساعت، چه دیدیم و چه انتظار داشتیم. این «توضیح‌پذیری رایگان» مزیت بزرگ این روش است: هر alert با یک جمله‌ی ساده قابل توضیح است. مدل سنگین اغلب این را ندارد. اجرا: `uv run python code/ch04_c_real_extremes.py`. ستون `z` در خروجی با علامت است (+ یعنی آلوده‌تر از انتظار) و `expected` همان median سطل است.

</div>

```python
"""Chapter 04 - what does the best detector flag on the REAL test data? (no labels: we only look)

Detector D (robust z per month x hour bucket) with the deployable calibration rule.
For every alert we print the explanation a human needs: when, how long, what we saw, what we expected.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import median_abs_deviation

from ch04_b_detectors import BUDGET, load, merge_alerts, split


def main() -> None:
    df = load()
    fit, calib, test = split(df)
    g = fit.groupby("hm").pm25
    med, mad = fit.pm25.median(), max(1.0, float(median_abs_deviation(fit.pm25, scale="normal")))
    bmed = g.median()
    bmad = g.apply(lambda s: median_abs_deviation(s, scale="normal")).clip(lower=1.0)
    z = lambda d: (d.pm25 - d.hm.map(bmed).fillna(med)) / d.hm.map(bmad).fillna(mad)   # signed: + means "dirtier than expected"
    thr = float(np.nanquantile(z(calib).abs(), BUDGET))
    test = test.assign(expected=test.hm.map(bmed), z=z(test))
    alerts = merge_alerts(test.timestamp[test.z.abs() > thr])
    print(f"threshold |z| > {thr:.2f}  ->  {len(alerts)} alerts in {len(test) / 8766:.1f} years")

    rows = []
    for a, b in alerts:
        part = test[(test.timestamp >= a) & (test.timestamp <= b)]
        peak = part.loc[part.z.abs().idxmax()]
        rows.append({"start": a, "hours": len(part), "jalali": f"{int(peak.jy)}/{int(peak.jm):02d}/{int(peak.jd):02d}",
                     "peak_pm25": round(peak.pm25), "expected": round(peak.expected), "z": round(peak.z, 1)})
    out = pd.DataFrame(rows)
    print("\nThe 8 strongest alerts")
    print(out.reindex(out.z.abs().sort_values(ascending=False).index).head(8).to_string(index=False))
    print("\nAlerts by sign and by calendar month (all years together)")
    out["direction"] = np.where(out.z > 0, "too high", "too low")
    print(out.groupby("direction").size().to_string())
    print(out.groupby(out.start.dt.month).size().reindex(range(1, 13), fill_value=0).to_string())

    # Hypothesis check: five of the nine alerts fall in the last days of Esfand (March). The evening of the
    # Tuesday before the last Wednesday of Esfand is the eve of Chaharshanbe Suri (bonfires and fireworks).
    # Look at that evening in EVERY year.
    full = pd.concat([fit, calib, test]).assign(z=lambda d: (d.pm25 - d.hm.map(bmed).fillna(med)) / d.hm.map(bmad).fillna(mad))
    last_wed = full[(full.jm == 12) & (full.dow == 2)].groupby("jy").jd.max()   # dow 2 = Wednesday
    last_tue = last_wed - 1                                                        # its eve, Tuesday evening
    print("\nEvening (18:00-23:00) of Chaharshanbe Suri eve, every year (in-sample for 1392-1396)")
    print(f"{'year':>5s} {'date':>10s} {'max pm25':>9s} {'max z':>6s}")
    for jy, jd in last_tue.items():
        ev = full[(full.jy == jy) & (full.jm == 12) & (full.jd == jd) & (full.hour >= 18)]
        print(f"{jy:5d} {ev.timestamp.iloc[0].date()!s:>10s} {ev.pm25.max():9.0f} {ev.z.max():6.1f}")


if __name__ == "__main__":
    main()
```

```text
threshold |z| > 4.88  ->  9 alerts in 3.0 years

The 8 strongest alerts
              start  hours     jalali  peak_pm25  expected   z
2022-03-04 16:00:00      7 1400/12/13         88        19 8.5
2021-03-15 14:00:00      8 1399/12/25         78        19 7.3
2021-03-16 18:00:00      7 1399/12/26        101        24 7.1
2021-09-26 16:00:00      4 1400/07/04         70        24 7.1
2020-05-21 23:00:00      6 1399/03/02         73        28 6.3
2022-03-15 22:00:00      6 1400/12/25        109        27 6.2
2019-11-28 15:00:00      3 1398/09/07        115        32 5.6
2021-01-12 18:00:00      1 1399/10/23        126        36 5.0

Alerts by sign and by calendar month (all years together)
direction
too high    9
start
1     1
2     0
3     5
4     0
5     1
6     0
7     0
8     0
9     1
10    0
11    1
12    0

Evening (18:00-23:00) of Chaharshanbe Suri eve, every year (in-sample for 1392-1396)
 year       date  max pm25  max z
 1392 2014-03-18        76    5.1
 1393 2015-03-17       103    7.2
 1394 2016-03-15       134   10.1
 1395 2017-03-14        82    4.9
 1396 2018-03-13       144   10.3
 1397 2019-03-19        73    4.1
 1398 2020-03-17        44    1.7
 1399 2021-03-16       101    7.1
 1400 2022-03-15        93    5.9
```

<div dir="rtl">

چند چیز دیده می‌شود:

- 9 alert در 3 سال و **همه به سمت بالا** (آلوده‌تر از معمول). هیچ alert «پایین‌تر از معمول» نداریم.
- **5 تا از 9 alert در ماه مارس** (اسفند) افتاده‌اند. چهار تا از آن‌ها را در جدول هشت alert قوی‌تر می‌بینی و همه در فاصله‌ی 13 تا 26 اسفند هستند.
- این الگو ما را به یک **فرضیه** می‌رساند: شبِ سه‌شنبه‌ی پیش از آخرین چهارشنبه‌ی سال، چهارشنبه‌سوری است (آتش و مواد محترقه). برای امتحان فرضیه، آن شب را در همه‌ی سال‌ها نگاه کردیم (جدول آخر). در 8 سال از 9 سال z از 4 بالاتر بوده (آستانه‌ی alert دادن 4.88 بود، ولی 4 هم برای «خیلی بالا» بودن کافی است). فقط یک سال استثنا است: 1398 (1.7).

این شواهد با فرضیه **سازگار است** ولی اثباتش نمی‌کند. داده‌ی ما علت را نمی‌گوید و فقط تاریخ‌ها با هم می‌خوانند. برای 1398 توضیحی نداریم و حدس هم نمی‌زنیم (اسفند 1398 با آغاز شیوع کرونا هم‌زمان بود، ولی ربطی نمی‌توانیم نشان بدهیم).

یک نکته‌ی دیگر: برای 1392 تا 1396 baseline از همین سال‌ها ساخته شده است. یعنی داده‌ای که اندازه‌گیری می‌کنیم همان داده‌ای است که baseline را ساخته (به این وضعیت in-sample می‌گویند). پس عدد این پنج سال کمی خوش‌بینانه است.

نتیجه‌ی کاربردی: اگر چنین رویدادی هر سال تکرار می‌شود، آن را جدا و به‌عنوان **رویداد شناخته‌شده** مدیریت کن (در فصل 5 برای نوروز همین کار را می‌کنیم)، تا هر سال یک alert خسته‌کننده نسازد.

</div>

<a id="sec-7"></a>

<div dir="rtl">

## یک baseline برای هر entity: ایستگاه‌ها

</div>

<div dir="rtl">

در عمل معمولاً فقط یک سری نداریم، بلکه یک سری **برای هر کاربر، دستگاه یا ایستگاه** داریم؛ مثلاً هر ایستگاه سنجش هوا. به هر کدام می‌گوییم یک **entity**. سؤال این است: یک baseline مشترک بسازیم یا برای هر entity یکی؟

اینجا 13 ایستگاهی که دست‌کم 80 درصد ساعت‌هایشان پر است، entity ما هستند. هر ایستگاه 40 تزریق «یک ساعت <bdi>+120</bdi>» می‌گیرد. دو روش را با همان detector D مقایسه می‌کنیم:

- **shared:** یک baseline مشترک، از ادغام داده‌ی همه‌ی ایستگاه‌ها.
- **own:** یک baseline جدا برای هر ایستگاه.

اجرا: `uv run python code/ch04_d_stations.py`. در جدول، `false/week` تعداد false alert در هفته و `recall` سهم تزریق‌هایی است که گرفته شد. ستون `median` (دو بار تکرار شده، چون برای هر دو روش یکی است) median خود ایستگاه است و فقط برای مرتب‌کردن جدول از تمیزترین ایستگاه به آلوده‌ترین آمده.

</div>

```python
"""Chapter 04 - one baseline per entity: Tehran monitoring stations.

An "entity" is whatever has its own normal level (a user, a device, a station).
We compare ONE shared baseline (pooled over all stations) with one baseline PER station,
with the same detector (robust z, month x hour bucket), the same threshold rule and
injected spikes of +120 ug/m3 (40 per station, known truth).
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import median_abs_deviation

from ch04_b_detectors import BUDGET, CALIB_END, FIT_END, FIT_START, inject, merge_alerts, recall
from ch04_pm25 import load_pm25_stations
from common import SEED

MIN_COMPLETE = 0.80   # keep stations with at least 80% of their hours observed since FIT_START


def station_frame(s: pd.Series) -> pd.DataFrame:
    d = s.dropna().rename("pm25").reset_index()
    d["hm"] = (d.timestamp.dt.month - 1) * 24 + d.timestamp.dt.hour
    return d


def fit_baseline(fit: pd.DataFrame) -> tuple[pd.Series, pd.Series]:
    g = fit.groupby("hm").pm25
    return g.median(), g.apply(lambda x: median_abs_deviation(x, scale="normal")).clip(lower=1.0)


def main() -> None:
    st = load_pm25_stations()
    st = st[st.index >= FIT_START]
    st = st[st.notna().mean().loc[lambda c: c >= MIN_COMPLETE].index]
    frames = {name: station_frame(st[name]) for name in st.columns}
    print(f"{len(frames)} stations with >= {MIN_COMPLETE:.0%} complete hours")

    parts = {}
    for name, d in frames.items():
        parts[name] = (d[d.timestamp < FIT_END], d[(d.timestamp >= FIT_END) & (d.timestamp < CALIB_END)],
                       d[d.timestamp >= CALIB_END].reset_index(drop=True))
    shared = fit_baseline(pd.concat([p[0] for p in parts.values()]))   # ONE baseline for everybody
    own = {n: fit_baseline(p[0]) for n, p in parts.items()}            # one baseline PER station

    def z(d, base):
        return ((d.pm25 - d.hm.map(base[0]).fillna(base[0].median())) / d.hm.map(base[1]).fillna(base[1].median())).abs()

    results = {}
    for label, get_base in [("shared", lambda n: shared), ("per station", lambda n: own[n])]:
        thr = float(np.nanquantile(np.concatenate([z(p[1], get_base(n)) for n, p in parts.items()]), BUDGET))
        rows = []
        for i, (n, (fit, calib, test)) in enumerate(parts.items()):
            weeks = (test.timestamp.max() - test.timestamp.min()).days / 7
            fa = len(merge_alerts(test.timestamp[z(test, get_base(n)) > thr])) / weeks
            inj, spans = inject(test, length=1, size=120, n=40, seed=SEED + i)
            rec = recall(merge_alerts(inj.timestamp[z(inj, get_base(n)) > thr]), spans)
            rows.append({"station": n, "median": fit.pm25.median(), "false/week": fa, "recall": rec})
        results[label] = (thr, pd.DataFrame(rows).set_index("station"))

    both = results["shared"][1].join(results["per station"][1], suffixes=(" shared", " own")).round(2)
    print(f"\nthreshold shared = {results['shared'][0]:.2f}, per station = {results['per station'][0]:.2f}")
    print(both.sort_values("median shared").to_string())
    for label, (_, r) in results.items():
        print(f"{label:12s} mean recall = {r.recall.mean():.2f}   mean false alerts/week = {r['false/week'].mean():.2f}   "
              f"worst-station false alerts/week = {r['false/week'].max():.2f}   worst-station recall = {r.recall.min():.2f}")


if __name__ == "__main__":
    main()
```

```text
13 stations with >= 80% complete hours

threshold shared = 5.33, per station = 5.94
                       median shared  false/week shared  recall shared  median own  false/week own  recall own
station                                                                                                       
Golbarg                        23.00               0.03           0.68       23.00            0.11        0.98
Aghdasieyeh                    24.00               0.00           0.78       24.00            0.06        0.98
Tarbiat Modares                28.00               0.10           0.80       28.00            0.17        0.78
Ati Saz                        28.06               0.10           0.75       28.06            0.08        0.72
Pasdaran                       28.59               0.04           0.82       28.59            0.08        0.70
Elm-O-Sanaat                   30.72               0.09           0.92       30.72            0.20        0.85
Shad abad                      31.00               0.15           0.78       31.00            0.22        0.78
Setad-e-Bohran                 32.00               0.03           0.88       32.00            0.03        0.82
Park-e-Shokoofeh               32.51               0.17           0.68       32.51            0.13        0.78
Sharif                         33.00               0.25           0.85       33.00            0.26        0.80
Zone 15                        33.31               0.13           0.80       33.31            0.10        0.45
Park-e-Razi                    38.93               0.06           0.88       38.93            0.01        0.45
Farmandari Shar-e-rey          42.40               0.14           0.78       42.40            0.03        0.10
shared       mean recall = 0.80   mean false alerts/week = 0.10   worst-station false alerts/week = 0.25   worst-station recall = 0.68
per station  mean recall = 0.71   mean false alerts/week = 0.11   worst-station false alerts/week = 0.26   worst-station recall = 0.10
```

<div dir="rtl">

نتیجه ساده نیست و همین خوب است:

- **ایستگاه‌هایی که سطح پایین دارند** (Golbarg و Aghdasieyeh، با median حدود 23 و 24) با baseline شخصی بسیار بهتر پیدا می‌شوند: recall از 0.68 و 0.78 به 0.98. baseline مشترک برایشان «بالا» است، پس ناهنجاری روی ایستگاه تمیز را کم‌اهمیت می‌بیند.
- **ایستگاه‌هایی که نوسان طبیعی زیاد دارند** (مثل Farmandari Shar-e-rey) با baseline شخصی بدتر می‌شوند: recall از 0.78 به 0.10. این در واقع «درست» است: برای ایستگاهی که خودش همیشه پرنوسان است، <bdi>+120</bdi> کمتر عجیب است. حساب آن این است:

</div>

```text
typical MAD of this station's buckets = 22.6   (Golbarg: 10.4)
threshold 5.94 in raw units               = 5.94 * 22.6 = 134 ug/m3 above normal
```

<div dir="rtl">

پس یک جهش <bdi>+120</bdi> به آستانه نمی‌رسد. دو ایستگاه Zone 15 و Park-e-Razi هم با MAD بزرگ (حدود 20) به 0.45 افت می‌کنند. اگر گرفتن چنین ایستگاه‌هایی برایت مهم است، باید برای آن‌ها آستانه‌ی جدا انتخاب کنی.

- **در میانگین، baseline مشترک بهتر است** (recall میانگین 0.80 در برابر 0.71)، چون baseline مشترک از داده‌ی 13 ایستگاه ساخته می‌شود و هر سطلش نمونه‌ی بسیار بیشتری برای تخمین median و MAD دارد؛ baseline مجزا با داده‌ی یک ایستگاه نوسان بیشتری دارد.

قاعده‌ی عملی: **اول مشترک، بعد جدا کن، فقط اگر اندازه‌گیری نشان داد entityها واقعاً سطح یا نوسان متفاوت دارند** و برای هر entity داده‌ی کافی داری. یک راه میانی (که ما اجرا نکردیم) این است که میانگین وزن‌داری بین baseline خود ایستگاه و baseline مشترک بگیری (به این کار shrinkage می‌گویند): هرچه داده‌ی یک ایستگاه کمتر باشد بیشتر به baseline مشترک تکیه می‌کنیم و هرچه داده‌اش بیشتر شود بیشتر به آمار خودش.

</div>

<a id="nab"></a>

<div dir="rtl">

## مثال دوم: NAB، با برچسب واقعی

</div>

<div dir="rtl">

Numenta Anomaly [Benchmark](12-glossary.md#term-benchmark) (NAB) مجموعه‌ای از سری‌های زمانی است که **پنجره‌ی ناهنجاری** (anomaly window) برچسب‌خورده دارند؛ یعنی بازه‌هایی از زمان که یک آدم گفته «اینجا یک رویداد واقعی رخ داده». ما از سری `nyc_taxi` استفاده می‌کنیم: تعداد مسافر تاکسی نیویورک، هر 30 دقیقه، با پنج پنجره‌ی برچسب‌دار (ماراتن، شکرگزاری، کریسمس، سال نو و یک طوفان برفی؛ علت‌ها از تطابق تاریخ‌هاست، نه از مستند NAB).

سطل ما «روز هفته × نیم‌ساعت» است (336 سطل). داده را باز هم به ترتیب زمان به سه بخش fit، calibration و test تقسیم می‌کنیم (همان منطق بخش «طراحی ارزیابی»: baseline از fit، آستانه از calibration، امتیاز از test):

- fit: از ژوئیه تا سپتامبر 2014.
- calibration: از 29 سپتامبر تا 26 اکتبر.
- test: از 27 اکتبر به بعد.

این بار آستانه‌ی هر detector بیشینه‌ی score خودش در بازه‌ی calibration است (بدون استفاده از برچسب). این قاعده شکننده است: بیشینه فقط به یک نقطه بستگی دارد، پس اگر در بازه‌ی calibration یک ناهنجاری برچسب‌نخورده باشد، آستانه بالای همه‌چیز می‌رود و detector کور می‌شود. اینجا بازه‌ی calibration (29 سپتامبر تا 26 اکتبر) قبل از اولین پنجره‌ی برچسب‌دار است، ولی در داده‌ی خودت اول باید تمیز بودنش را ببینی، یا مثل بخش PM2.5 به‌جای بیشینه یک quantile بالا (مثلاً 99.9) بگیری. سه چیز را می‌شماریم:

- **پنجره‌ی پیداشده:** از 5 پنجره چند تا پیدا شد. alertی که با پنجره هم‌پوشانی داشته باشد یعنی پنجره «پیدا شده».
- **false alert:** چند alert بیرون هر پنجره داریم.
- **تأخیر median:** از شروع پنجره تا اولین alert چند ساعت گذشت (median روی پنجره‌های پیداشده).

امتیاز رسمی NAB را حساب نمی‌کنیم، پس اعداد با جدول رسمی NAB قابل مقایسه نیستند. اجرا: `uv run python code/ch04_e_nab_nyc_taxi.py`. در کد `parse_dates=["timestamp"]` به pandas می‌گوید این ستون تاریخ است، نه متن. زمان‌های NAB هم naive هستند. شمردیم: 10320 ردیف، فاصله‌ی همه‌ی ردیف‌ها دقیقاً 30 دقیقه و صفر تکراری، حتی در 2 نوامبر 2014 که ساعت تابستانی آمریکا تمام می‌شود. پس این سری هم یک شبکه‌ی پیوسته است و ما آن را همان‌طور که هست به کار می‌بریم.

</div>

```python
"""Chapter 04 - robust anomaly detection on the NAB nyc_taxi series.

We compare five detectors under ONE label-free rule:
    alert  <=>  score is more extreme than anything seen in the calibration slice.
Temporal split:  fit (Jul-Sep)  ->  calibration (Sep 29-Oct 26)  ->  test (from Oct 27).
Labels (NAB windows) are only used afterwards, to measure.
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
from scipy.stats import median_abs_deviation
from sklearn.ensemble import IsolationForest

from common import SEED, dataset_file

SERIES = "realKnownCause/nyc_taxi.csv"   # key inside combined_windows.json
FIT_END = pd.Timestamp("2014-09-29")    # baselines are learned on data before this
TRAIN_END = pd.Timestamp("2014-10-27")  # calibration slice ends here (first window: 2014-10-30)
MERGE_GAP = pd.Timedelta("3h")           # flags closer than 3h belong to one alert


def load():
    csv = dataset_file("nab", "nyc_taxi.csv")
    win = dataset_file("nab", "combined_windows.json")
    df = pd.read_csv(csv, parse_dates=["timestamp"])
    # Bucket = weekday x half-hour slot -> 7 * 48 = 336 buckets.
    df["slot"] = df.timestamp.dt.day_of_week * 48 + df.timestamp.dt.hour * 2 + df.timestamp.dt.minute // 30
    df["hour"] = df.timestamp.dt.hour + df.timestamp.dt.minute / 60
    df["dow"] = df.timestamp.dt.day_of_week
    with open(win, encoding="utf-8") as fh:
        windows = [(pd.Timestamp(a), pd.Timestamp(b)) for a, b in json.load(fh)[SERIES]]
    return df, windows


def alerts_from_flags(times: pd.Series) -> list[tuple[pd.Timestamp, pd.Timestamp]]:
    """Merge flagged timestamps closer than MERGE_GAP into (start, end) alerts."""
    out: list[list[pd.Timestamp]] = []
    for t in times:
        if out and t - out[-1][1] <= MERGE_GAP:
            out[-1][1] = t
        else:
            out.append([t, t])
    return [(a, b) for a, b in out]


def evaluate(alerts, windows):
    detected, delays = 0, []
    for a, b in windows:
        hits = [s for s, e in alerts if s <= b and e >= a]
        if hits:
            detected += 1
            delays.append((max(min(hits), a) - a).total_seconds() / 3600)
    false_alarms = sum(1 for s, e in alerts if not any(s <= b and e >= a for a, b in windows))
    return detected, false_alarms, (float(np.median(delays)) if delays else float("nan"))


def main() -> None:
    df, windows = load()
    train = df[df.timestamp < FIT_END]
    calib = df[(df.timestamp >= FIT_END) & (df.timestamp < TRAIN_END)]
    test = df[df.timestamp >= TRAIN_END].copy()
    print(f"fit rows={len(train)}  calibration rows={len(calib)}  test rows={len(test)}  windows={len(windows)}")

    # --- Detector A: classic z-score with GLOBAL mean/std
    mu, sd = train.value.mean(), train.value.std()
    score_a = lambda d: ((d.value - mu) / sd).abs()

    # --- Detector B: robust z-score with GLOBAL median/MAD
    med = train.value.median()
    mad = median_abs_deviation(train.value, scale="normal")  # 1.4826 * MAD
    score_b = lambda d: ((d.value - med) / mad).abs()

    # --- Detector C: robust z-score with per-bucket (weekday x half-hour) median/MAD
    g = train.groupby("slot").value
    slot_med = g.median()
    slot_mad = g.apply(lambda s: median_abs_deviation(s, scale="normal")).clip(lower=1.0)
    score_c = lambda d: ((d.value - d.slot.map(slot_med)) / d.slot.map(slot_mad)).abs()

    # --- Detectors D/E: IsolationForest, raw features vs. seasonal-residual feature
    feats_d = lambda d: d[["value", "hour", "dow"]].to_numpy()
    feats_e = lambda d: np.column_stack([(d.value - d.slot.map(slot_med)) / d.slot.map(slot_mad), d.hour, d.dow])
    if_d = IsolationForest(n_estimators=200, random_state=SEED).fit(feats_d(train))
    if_e = IsolationForest(n_estimators=200, random_state=SEED).fit(feats_e(train))
    score_d = lambda d: -if_d.score_samples(feats_d(d))  # higher = more anomalous
    score_e = lambda d: -if_e.score_samples(feats_e(d))

    detectors = {
        "A global z (mean/std)": score_a,
        "B global robust z": score_b,
        "C seasonal robust z": score_c,
        "D IsolationForest raw": score_d,
        "E IsolationForest + seasonal residual": score_e,
    }
    print(f"\n{'detector':40s} {'thr':>7s} {'windows':>8s} {'false alerts':>13s} {'median delay h':>15s}")
    for name, fn in detectors.items():
        # label-free rule: max score on the calibration slice. It only works if that slice is clean:
        # one unlabeled anomaly inside it lifts the threshold above everything (see the text)
        thr = float(np.max(fn(calib)))
        flagged = test.loc[fn(test) > thr, "timestamp"]
        alerts = alerts_from_flags(flagged)
        det, fa, delay = evaluate(alerts, windows)
        print(f"{name:40s} {thr:7.2f} {det:>5d}/5 {fa:>13d} {delay:15.1f}")

    # --- Sensitivity of the seasonal robust z to its threshold
    print("\nSeasonal robust z: sweep of the threshold")
    print(f"{'thr':>5s} {'windows':>8s} {'false alerts':>13s} {'flagged points':>15s}")
    sc = score_c(test)
    for thr in [3.5, 5, 8, 10, 15, 20]:
        alerts = alerts_from_flags(test.loc[sc > thr, "timestamp"])
        det, fa, _ = evaluate(alerts, windows)
        print(f"{thr:5.1f} {det:>5d}/5 {fa:>13d} {int((sc > thr).sum()):>15d}")

    # --- Explainability: every alert of detector C can say WHY ("expected X, saw Y")
    print("\nThe 6 strongest alerts of detector C, with the explanation a human needs")
    top = test.assign(expected=test.slot.map(slot_med), z=((test.value - test.slot.map(slot_med)) / test.slot.map(slot_mad)))
    top = top.reindex(top.z.abs().sort_values(ascending=False).index).head(6)
    print(top[["timestamp", "value", "expected", "z"]].round({"expected": 0, "z": 1}).to_string(index=False))


if __name__ == "__main__":
    main()
```

```text
fit rows=4320  calibration rows=1344  test rows=4656  windows=5

detector                                     thr  windows  false alerts  median delay h
A global z (mean/std)                       2.03     4/5             2            54.2
B global robust z                           2.68     3/5             6            57.5
C seasonal robust z                         8.55     5/5             3            20.5
D IsolationForest raw                       0.67     0/5             0             nan
E IsolationForest + seasonal residual       0.67     4/5             4            58.8

Seasonal robust z: sweep of the threshold
  thr  windows  false alerts  flagged points
  3.5     5/5            81             683
  5.0     5/5            37             417
  8.0     5/5             7             182
 10.0     5/5             1             114
 15.0     4/5             0              30
 20.0     4/5             0              17

The 6 strongest alerts of detector C, with the explanation a human needs
          timestamp  value  expected    z
2015-01-01 04:30:00  12629    2590.0 59.9
2015-01-01 01:30:00  28348    6973.0 56.3
2015-01-01 02:30:00  25243    4382.0 55.2
2015-01-01 04:00:00  18170    3009.0 52.2
2015-01-01 01:00:00  30236    8719.0 50.9
2015-01-01 03:00:00  23117    3440.0 50.5
```

<div dir="rtl">

- baseline فصلی (C) هر 5 پنجره را پیدا می‌کند و فقط 3 false alert دارد. z کلاسیک سراسری 4 از 5 و median/MAD سراسری 3 از 5 را پیدا می‌کند.
- `IsolationForest` با ویژگی‌های خام هیچ پنجره‌ای را نمی‌گیرد (0 از 5) و روی residual فصلی (فاصله‌ی مقدار از baseline فصلی) 4 از 5 را می‌گیرد؛ پس باز هم baseline فصلی کار اصلی را می‌کند.
- در ستون آخر، `nan` یعنی «عدد نیست»: وقتی هیچ پنجره‌ای پیدا نشود تأخیری هم برای میانه‌گرفتن نیست (D). تأخیر C حدود 20 ساعت است و بقیه بیشتر از 50 ساعت: بخشی از پنجره‌های NAB چند روز طول می‌کشند و روش‌های ضعیف‌تر دیرتر به آن‌ها می‌رسند.
- آستانه مهم است: با 3.5 هشتاد و یک false alert داریم. با 10 فقط یک false alert و هنوز 5 از 5. هیچ «آستانه‌ی استاندارد»ی نیست؛ باید با داده‌ی خودت تنظیمش کنی.
- هر alert توضیح دارد. قوی‌ترین alertها شب سال نو 2015 هستند: مثلاً «ساعت 1:30 انتظار 6973 داشتیم و 28348 دیدیم».

</div>

<div dir="rtl">

### چند entity و جایی که روش شکست می‌خورد

</div>

<div dir="rtl">

حالا همان تابع را برای چند سری مختلف NAB اجرا می‌کنیم. هر سری baseline غلطان (rolling) خودش را دارد: baseline همیشه از نقطه‌های قبلی ساخته می‌شود و نقطه‌ی فعلی هیچ‌وقت در آن نیست. اینجا median و MAD روی 288 نقطه‌ی قبلی حساب می‌شوند. این سری‌ها هر 5 دقیقه یک نقطه دارند، پس 288 نقطه یعنی یک شبانه‌روز. در کد، `s.rolling(288).median()` median را روی پنجره‌ی 288 نقطه‌ی آخر حساب می‌کند و `.shift(1)` همه‌ی مقدارها را یک ردیف پایین می‌برد تا ردیف فعلی فقط baselineِ پیش از خودش را ببیند. دو پارامتر تازه داریم:

</div>

![سری NAB نیویورک تاکسی با پنجره‌های برچسب‌دار و هشدارها، و recall و هشدار اشتباه پنج سری (سری اول با آشکارساز C و چهار سری بعدی با baseline غلطان)](figures/ch04_nab_series.png)

<div dir="rtl">

- `thr`: همان آستانه‌ی z.
- `k`: تعداد نقطه‌ی پشت‌سرهمی که باید بالای آستانه باشند تا alert بدهیم (`k = 1` یعنی یک نقطه کافی است).

مثال برای `k`: فرض کن scoreهای هشت نقطه‌ی پشت‌سرهم `[9, 3, 9, 9, 2, 9, 9, 9]` است و آستانه 8:

</div>

```text
point:        1  2  3  4  5  6  7  8
score:        9  3  9  9  2  9  9  9
over thr:     Y  N  Y  Y  N  Y  Y  Y
k = 1 -> flagged points 1, 3, 4, 6, 7, 8        (a single spike is enough: noisy)
k = 3 -> only point 8 is flagged                (it is the first time 3 points in a row are over: 6, 7, 8)
```

<div dir="rtl">

`k` بزرگ‌تر، نوسان‌های کوتاه و تک‌نقطه‌ای را حذف می‌کند و false alert را کم می‌کند، ولی هر alert دیرتر می‌رسد (اینجا در نقطه‌ی 8 به‌جای 1) و رویدادهای خیلی کوتاه اصلاً دیده نمی‌شوند. اگر رویداد مهم تو در چند دقیقه تمام می‌شود، `k` بزرگ آن را از دست می‌دهد.

اجرا: `uv run python code/ch04_f_nab_entities.py`.

</div>

```python
"""Chapter 04 - per-entity rolling baselines on several NAB series, and where they fail.

One function, applied per entity (here: per NAB series). Each entity gets its OWN
median/MAD computed from its own PAST only (rolling window, shifted by one step so
the current point never contributes to its own baseline).
"""
from __future__ import annotations

import json

import pandas as pd
from scipy.stats import median_abs_deviation

from common import dataset_file

SERIES = [
    "ec2_request_latency_system_failure",
    "machine_temperature_system_failure",
    "ambient_temperature_system_failure",
    "cpu_utilization_asg_misconfiguration",
]
MERGE_GAP = pd.Timedelta("3h")


def rolling_robust_z(s: pd.Series, window: int) -> pd.Series:
    med = s.rolling(window, min_periods=window // 2).median().shift(1)
    mad = s.rolling(window, min_periods=window // 2).apply(
        lambda x: median_abs_deviation(x, scale="normal"), raw=True
    ).shift(1)
    return ((s - med) / mad.clip(lower=1e-6)).abs()


def merge(times, gap=MERGE_GAP):
    out = []
    for t in times:
        if out and t - out[-1][1] <= gap:
            out[-1][1] = t
        else:
            out.append([t, t])
    return out


def run(name: str, windows_all: dict, window: int, thr: float, k: int):
    csv = dataset_file("nab", f"{name}.csv")
    s = pd.read_csv(csv, parse_dates=["timestamp"]).set_index("timestamp").value
    wins = [(pd.Timestamp(a), pd.Timestamp(b)) for a, b in windows_all[f"realKnownCause/{name}.csv"]]
    z = rolling_robust_z(s, window)
    flag = ((z > thr).astype(int).rolling(k).sum() == k)  # k consecutive points over the threshold
    alerts = merge(list(s.index[flag.fillna(False)]))
    detected = sum(any(a <= b_ and e >= a_ for a, e in alerts) for a_, b_ in wins)
    false_alerts = sum(not any(a <= b_ and e >= a_ for a_, b_ in wins) for a, e in alerts)
    return detected, len(wins), false_alerts, len(s)


def main() -> None:
    win_json = dataset_file("nab", "combined_windows.json")
    with open(win_json, encoding="utf-8") as fh:
        windows_all = json.load(fh)

    print("Same function, one baseline per entity (rolling window = 288 points, thr = 8, k = 1)")
    print(f"{'entity':40s} {'points':>7s} {'windows':>8s} {'false alerts':>13s}")
    for name in SERIES:
        det, n, fa, size = run(name, windows_all, window=288, thr=8, k=1)
        print(f"{name:40s} {size:7d} {det:>5d}/{n:<2d} {fa:>13d}")

    print("\nHard case: machine_temperature (5-min data) - window length x threshold")
    print(f"{'window':>7s} {'thr':>5s} {'windows':>8s} {'false alerts':>13s}")
    for window in [288, 2016]:
        for thr in [6, 10, 20]:
            det, n, fa, _ = run("machine_temperature_system_failure", windows_all, window, thr, k=1)
            print(f"{window:7d} {thr:5d} {det:>5d}/{n:<2d} {fa:>13d}")


if __name__ == "__main__":
    main()
```

```text
Same function, one baseline per entity (rolling window = 288 points, thr = 8, k = 1)
entity                                    points  windows  false alerts
ec2_request_latency_system_failure          4032     3/3              0
machine_temperature_system_failure         22695     4/4              9
ambient_temperature_system_failure          7267     0/2              0
cpu_utilization_asg_misconfiguration       18050     1/1              6

Hard case: machine_temperature (5-min data) - window length x threshold
 window   thr  windows  false alerts
    288     6     4/4             19
    288    10     2/4              5
    288    20     2/4              1
   2016     6     2/4              4
   2016    10     1/4              0
   2016    20     0/4              0
```

<div dir="rtl">

- برای `ec2_request_latency` همه‌ی سه پنجره بدون false alert پیدا می‌شود.
- برای `cpu_utilization` تنها پنجره پیدا می‌شود ولی 6 false alert هم داریم.
- برای `machine_temperature` همه‌ی 4 پنجره پیدا می‌شود، ولی 9 false alert هم داریم. چند تا از آن‌ها را نگاه کردیم (نه در این اسکریپت): افت‌های کوتاه و ناگهانی دما بودند (مثلاً از حدود 90 به حدود 50) بیرون پنجره‌های برچسب‌دار. نمی‌دانیم رویداد واقعی‌ای بوده که برچسب نخورده یا نه، پس فقط «false» حسابشان کرده‌ایم. با پنجره‌ی 2016 نقطه‌ای (یک هفته) هم بهتر نمی‌شود (جدول دوم): تنظیمات بیشتر فقط recall را با false alert عوض می‌کند.
- برای `ambient_temperature` هیچ‌کدام از دو پنجره پیدا نمی‌شود: ناهنجاری‌ها آن‌قدر آرام‌اند که نسبت به نوسان معمول بزرگ نیستند.

نتیجه: **هیچ روشی همه‌جا کار نمی‌کند.** این روش برای رویدادهای ناگهانی و بزرگ خوب است و برای تغییرات آهسته یا کوچک مناسب نیست.

</div>

<a id="sec-9"></a>

<div dir="rtl">

## نکات production

</div>

<div dir="rtl">

- **ذخیره‌ی baseline**: برای هر سطل فقط دو عدد (median و MAD) لازم است. برای 288 سطل یعنی 576 عدد؛ در [JSON](12-glossary.md#term-json) چند کیلوبایت. خود scoring یک تفریق و یک تقسیم است و در هر زبانی (مثلاً داخل یک سرویس TypeScript) راحت اجرا می‌شود.
- **به‌روزرسانی دوره‌ای:** baseline را هر چند ماه با داده‌ی تازه دوباره حساب کن. سطح آلودگی در طول سال‌ها تغییر می‌کند (median دوره‌ی fit برابر 32.1 بود، ولی در سال calibration برابر 25.5 و در دوره‌ی test برابر 26.5 شد). یک baseline کهنه یا همه‌چیز را «بالا» می‌بیند یا حساسیتش را از دست می‌دهد.
- **آستانه را هم دوباره بسنج** و تعداد alert هفتگی را مانیتور کن. اگر ناگهان 10 برابر شد، قبل از اینکه ناهنجاری را مقصر بدانی، احتمالاً خود baseline مشکل دارد (مثلاً حسگر عوض شده).
- **رویدادهای شناخته‌شده** (چهارشنبه‌سوری، نوروز، تعطیلات رسمی) را جدا مدیریت کن، به‌جای اینکه هر سال alert بدهند.
- **داده‌ی گمشده** را اول بشمار و گزارش کن. دو کار اشتباه است: پر کردنش با صفر score را خراب می‌کند (صفر یعنی هوای بی‌نهایت تمیز، پس هر ساعت بعدی «جهش» دیده می‌شود). بی‌صدا کنار گذاشتنش هم اگر خالی‌ها زیاد یا منظم باشند baseline را کج می‌کند. در این فصل مشکلی نبود: از 1392 به بعد هیچ ساعت خالی‌ای در ستون `Tehran` نیست و 1390 و 1391 را اصلاً استفاده نکردیم. در داده‌ی تو ممکن است این‌طور نباشد.

</div>

<a id="sec-10"></a>

<div dir="rtl">

## اشتباه‌های رایج

</div>

<div dir="rtl">

1. **حدس زدن سطل‌بندی بدون نگاه به داده.** اینجا «ماه × ساعت» 6 برابر false alert کمتر داد. ولی اگر روز هفته را هم به «ماه × ساعت» اضافه می‌کردیم (سطل «ماه × روز هفته × ساعت»، یعنی 2016 سطل)، هر سطل 7 برابر داده‌ی کمتر داشت و median و MAD آن نویزی‌تر می‌شد.
2. **ساختن baseline از دوره‌ای که ناهنجاری دارد.** میانگین و std را خراب می‌کند (تمرین 2).
3. **انتخاب آستانه روی test.** آستانه باید فقط از دوره‌ی calibration بیاید. ما برای مقایسه‌ی روش‌ها «بودجه‌ی یکسان» روی test را هم نشان دادیم ولی گفتیم که قابل‌استقرار نیست.
4. **نگاه به یک عدد.** recall بدون false alert و بالعکس بی‌معناست. هر دو را همزمان بنویس.
5. **ادعای علت بدون شاهد.** «به نظر می‌رسد» با «اثبات شد» فرق دارد؛ در این فصل چهارشنبه‌سوری را به‌عنوان فرضیه نوشتیم.
6. **ارزیابی فقط با ناهنجاری مصنوعی.** تزریق شکل ناهنجاری را ساده می‌کند. بخش داده‌ی واقعی را حتماً نگاه کن.
7. **مقایسه‌ی عدد این فصل با جدول رسمی NAB.** ما امتیاز رسمی NAB را حساب نکردیم.
8. **ساختن سطل «ساعت» و «روز هفته» بدون دانستن معنی timestamp.** اگر ساعت‌ها UTC باشند و به وقت تهران نبرده باشی، سطل‌ها 3:30 (یا 4:30) ساعت جابه‌جا می‌شوند؛ اگر ساعت دیواری باشند، در روز تغییر ساعت یک ساعت جا می‌افتد یا تکرار می‌شود. اول `t.tz`، تکراری‌ها و روزهای غیر 24 ردیفی را بشمار ([تاریخ، منطقه‌ی زمانی و DST](#timezone-dst)).

</div>

<a id="sec-11"></a>

<div dir="rtl">

## تمرین‌ها

</div>

<div dir="rtl">

کد همه‌ی تمرین‌ها در یک فایل است. می‌توانی بعد از تلاش خودت اجرایش کنی: `uv run python code/ch04_exercises.py`. (توابع `load`، `split`، `inject` و `recall` از `ch04_b_detectors.py` می‌آیند؛ اگر خودت کد می‌نویسی همان‌ها را import کن.) در تمرین 1، `std(ddof=1)` یعنی تقسیم بر `n-1` (پیش‌فرض numpy تقسیم بر `n` است، پس باید صریح بنویسی تا با pandas یکی شود).

</div>

```python
"""Chapter 04 - code behind the exercise solutions."""
from __future__ import annotations

import numpy as np
from scipy.stats import median_abs_deviation

from ch04_b_detectors import BUDGET, inject, load, merge_alerts, recall, split
from common import SEED


def exercise_1(last: float = 95.0) -> None:
    x = np.array([10, 11, 9, 10, 12, 10, 11, last])
    z = (x - x.mean()) / x.std(ddof=1)
    med, mad = np.median(x), median_abs_deviation(x, scale="normal")
    rz = (x - med) / mad
    print(f"last value = {last:g}:  classic z = {z[-1]:.2f}   robust z = {rz[-1]:.1f}   (median={med}, scaled MAD={mad:.3f})")


def evaluate(bucket: str, robust: bool = True, log: bool = False, corrupt: bool = False, fixed: float | None = None) -> None:
    """Threshold = 99.9th percentile on the calibration year (or a fixed z), then +80 spikes and false alerts."""
    df = load()
    if corrupt:   # a stuck sensor: two winter weeks of 400 ug/m3 inside the FIT period
        bad = (df.timestamp >= "2015-01-05") & (df.timestamp < "2015-01-19")
        df.loc[bad, "pm25"] = 400.0
    fit, calib, test = split(df)
    f = (lambda v: np.log(v)) if log else (lambda v: v)
    g = fit.assign(v=f(fit.pm25)).groupby(bucket).v
    if robust:
        center, scale = g.median(), g.apply(lambda s: median_abs_deviation(s, scale="normal"))
    else:
        center, scale = g.mean(), g.std()
    scale = scale.clip(lower=0.05 if log else 1.0)
    score = lambda d: ((f(d.pm25) - d[bucket].map(center).fillna(center.median())) / d[bucket].map(scale).fillna(scale.median())).abs()
    thr = fixed if fixed is not None else float(np.nanquantile(score(calib), BUDGET))
    weeks = (test.timestamp.max() - test.timestamp.min()).days / 7
    fa = len(merge_alerts(test.timestamp[score(test) > thr])) / weeks
    inj, spans = inject(test, length=1, size=80, n=40, seed=SEED)
    rec = recall(merge_alerts(inj.timestamp[score(inj) > thr]), spans)
    kind = ("median/MAD" if robust else "mean/std") + (" on log" if log else "")
    tag = "  (fit period contains a stuck sensor)" if corrupt else ""
    print(f"bucket={bucket:3s} {kind:18s} thr={thr:5.2f}  false alerts/week={fa:.2f}  recall of +80 spikes={rec:.2f}{tag}")


if __name__ == "__main__":
    print("Exercise 1");  exercise_1()
    print("Exercise 1, variant with 60");  exercise_1(60.0)
    print("\nExercise 2: mean/std instead of median/MAD, clean fit period and corrupted one")
    evaluate("hm");                           evaluate("hm", robust=False)
    evaluate("hm", corrupt=True);             evaluate("hm", robust=False, corrupt=True)
    print("\nExercise 2b: the same four runs with a FIXED threshold z > 4 (no calibration)")
    evaluate("hm", fixed=4.0);                evaluate("hm", robust=False, fixed=4.0)
    evaluate("hm", corrupt=True, fixed=4.0);  evaluate("hm", robust=False, corrupt=True, fixed=4.0)
    print("\nExercise 3: the weekday matters little, the month matters a lot")
    evaluate("hw");  evaluate("hm")
    print("\nExercise 4: scoring on log(pm25)")
    evaluate("hm", log=True)
```

```text
Exercise 1
last value = 95:  classic z = 2.47   robust z = 114.0   (median=10.5, scaled MAD=0.741)
Exercise 1, variant with 60
last value = 60:  classic z = 2.47   robust z = 66.8   (median=10.5, scaled MAD=0.741)

Exercise 2: mean/std instead of median/MAD, clean fit period and corrupted one
bucket=hm  median/MAD         thr= 4.88  false alerts/week=0.06  recall of +80 spikes=0.80
bucket=hm  mean/std           thr= 3.72  false alerts/week=0.08  recall of +80 spikes=0.88
bucket=hm  median/MAD         thr= 4.88  false alerts/week=0.05  recall of +80 spikes=0.78  (fit period contains a stuck sensor)
bucket=hm  mean/std           thr= 3.72  false alerts/week=0.05  recall of +80 spikes=0.82  (fit period contains a stuck sensor)

Exercise 2b: the same four runs with a FIXED threshold z > 4 (no calibration)
bucket=hm  median/MAD         thr= 4.00  false alerts/week=0.08  recall of +80 spikes=0.90
bucket=hm  mean/std           thr= 4.00  false alerts/week=0.07  recall of +80 spikes=0.82
bucket=hm  median/MAD         thr= 4.00  false alerts/week=0.08  recall of +80 spikes=0.90  (fit period contains a stuck sensor)
bucket=hm  mean/std           thr= 4.00  false alerts/week=0.04  recall of +80 spikes=0.80  (fit period contains a stuck sensor)

Exercise 3: the weekday matters little, the month matters a lot
bucket=hw  median/MAD         thr= 4.07  false alerts/week=0.35  recall of +80 spikes=0.95
bucket=hm  median/MAD         thr= 4.88  false alerts/week=0.06  recall of +80 spikes=0.80

Exercise 4: scoring on log(pm25)
bucket=hm  median/MAD on log  thr= 4.24  false alerts/week=0.09  recall of +80 spikes=0.38
```

<div dir="rtl">

**تمرین 1.** در `x = [10, 11, 9, 10, 12, 10, 11, 95]` مقدار z-score کلاسیک و robust z آخرین عدد چقدر است؟ اگر 95 را 60 کنیم چه می‌شود؟ چرا z کلاسیک تغییر نمی‌کند؟

<details dir="rtl">
<summary dir="rtl">راه‌حل</summary>

<div dir="rtl">

با 95: z کلاسیک 2.47 و robust z برابر 114.0 است. با 60: z کلاسیک باز هم 2.47 و robust z برابر 66.8. دلیل: z کلاسیک سقف دارد، `(n-1)/sqrt(n)`، که برای 8 نمونه 2.47 است. وقتی یک عدد از بقیه به‌اندازه‌ی کافی دور باشد، z آن به این سقف می‌چسبد، چون هرچه پرت‌تر شود، میانگین و std هم همراهش بزرگ می‌شوند. median و MAD این‌طور رفتار نمی‌کنند.

</div>

</details>

**تمرین 2.** به‌جای median و MAD از میانگین و std (برای هر سطل) استفاده کن. یک بار با آستانه‌ی calibration (صدک 99.9) و یک بار با آستانه‌ی ثابت `z > 4`. هر کدام را یک بار با دوره‌ی fit تمیز و یک بار با دوره‌ی fit خراب (دو هفته‌ی زمستان 1393 که حسگر روی 400 گیر کرده). تفاوت را توضیح بده.

<details dir="rtl">
<summary dir="rtl">راه‌حل</summary>

<div dir="rtl">

با آستانه‌ی calibration تفاوت‌ها کوچک‌اند و در یک جهت ثابت نیستند. recall برای «<bdi>+80</bdi>» با دوره‌ی تمیز برای median/MAD برابر 0.80 و برای mean/std برابر 0.88 است؛ با دوره‌ی خراب 0.78 و 0.82. دلیلش این است که آستانه خودش را با scoreهای همان روش تنظیم می‌کند و دو هفته‌ی خراب، در هر سطل، سهم کوچکی از نمونه‌هاست.

فرق وقتی دیده می‌شود که **آستانه‌ی ثابت `z > 4`** بگذاریم:

- median/MAD با دوره‌ی تمیز و خراب هر دو recall 0.90 و 0.08 false alert در هفته دارد (بدون تغییر).
- mean/std از recall 0.82 و 0.07 false alert به 0.80 و 0.04 می‌رسد؛ یعنی detector با داده‌ی خراب کم‌حساس‌تر می‌شود.

نتیجه: اثر robust بودن اینجا کوچک است (چند درصد)، ولی جهتش همان است که انتظار داریم. مزیت اصلی وقتی دیده می‌شود که آستانه را بر حسب z ثابت انتخاب کنی و داده‌ی fit تمیز نباشد.

</div>

</details>

**تمرین 3.** سطل «روز هفته × ساعت» را با «ماه × ساعت» مقایسه کن (با قاعده‌ی calibration). چرا recall سطل اول بالاتر است ولی جواب بدتر؟

<details dir="rtl">
<summary dir="rtl">راه‌حل</summary>

<div dir="rtl">

سطل روز هفته با آستانه‌ی 4.07: recall برای «<bdi>+80</bdi>» برابر 0.95 و 0.35 false alert در هفته؛ سطل ماه با آستانه‌ی 4.88: recall 0.80 و 0.06 false alert در هفته. recall بالاتر در سطل اول را با 6 برابر false alert خریده‌ایم (آستانه‌ی پایین‌تر). مقایسه با آستانه‌ی متفاوت منصفانه نیست؛ برای مقایسه‌ی منصفانه باید یا بودجه‌ی یکسان بدهیم (جدول اول در کد اصلی) یا هر دو ستون را با هم بخوانیم.

</div>

</details>

**تمرین 4.** score را روی `log(pm25)` بساز (به‌جای مقدار خام). چرا recall برای «<bdi>+80</bdi> میکروگرم» بدتر شد؟

<details dir="rtl">
<summary dir="rtl">راه‌حل</summary>

<div dir="rtl">

با log: آستانه 4.24، 0.09 false alert در هفته و recall برابر 0.38 (در برابر 0.80 با مقدار خام). log فاصله‌ها را **نسبی** می‌کند: افزودن 80 میکروگرم به یک ساعت زمستانی که از قبل 60 است «2.3 برابر» می‌شود، ولی به یک ساعت پاییزی که 20 است «5 برابر». چون ما ناهنجاری را «افزودن مقدار ثابت» ساخته‌ایم، مقیاس خام با آن هم‌خوان‌تر است. اگر ناهنجاری‌های واقعی ضربی بودند (مثلاً «دو برابر»)، log بهتر عمل می‌کرد. مقیاس score را باید با نوع ناهنجاری‌ای که می‌خواهی بگیری هماهنگ کنی.

</div>

</details>

</div>

<a id="sec-12"></a>

<div dir="rtl">

## جمع‌بندی

</div>

<div dir="rtl">

- یک detector خوب اول از همه یک **baseline** خوب است؛ در این فصل «ماه × ساعت» نسبت به «روز هفته × ساعت» 6 برابر false alert کمتر داد.
- **median و MAD** وقتی داده‌ی fit خراب است یا آستانه‌ی ثابت داری، مزیت دارند؛ وقتی آستانه را از calibration می‌گیری فرقشان کم است.
- بدون برچسب هم می‌شود ارزیابی کرد: **تزریق** برای recall، شمردن alert روی داده‌ی واقعی برای false alert، و **توضیح‌پذیری** برای قضاوت انسانی.
- هر alert باید بتواند بگوید «چه انتظار داشتیم و چه دیدیم».
- هیچ روشی همه‌جا کار نمی‌کند (`ambient_temperature`، `machine_temperature`).
- فصل بعد: همین سری را **پیش‌بینی** می‌کنیم؛ یعنی به‌جای «الان عجیب است؟» می‌پرسیم «هفته‌ی آینده چقدر است؟».

</div>

<a id="sec-13"></a>

<div dir="rtl">

## منابع

</div>

<div dir="rtl">

- NAB (Numenta Anomaly Benchmark)، ریپو و برچسب‌ها: <https://github.com/numenta/NAB>
- Lavin و Ahmad، *Evaluating Real-time Anomaly Detection Algorithms - the Numenta Anomaly Benchmark* (2015): <https://arxiv.org/abs/1510.03336>
- scipy، `median_abs_deviation` (مستندات v1.18): <https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.median_abs_deviation.html>
- NIST/SEMATECH e-Handbook، modified Z-score (Iglewicz و Hoaglin): <https://www.itl.nist.gov/div898/handbook/eda/section3/eda35h.htm>
- scikit-learn، `IsolationForest`: <https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.IsolationForest.html>
- Liu، Ting و Zhou، *Isolation Forest* (ICDM 2008): مقاله‌ی اصلی الگوریتم (نشانی مستقیم در این دوره بررسی نشد).
- مجموعه‌داده‌ی Tehran-Airnow روی Hugging Face: <https://huggingface.co/datasets/hsn79m/Tehran-Airnow>
- چهارشنبه‌سوری (توضیح عمومی، فقط برای زمینه‌ی فرضیه): <https://en.wikipedia.org/wiki/Chaharshanbe_Suri>

</div>

<!-- nav-footer -->
---

<div dir="rtl">

قبلی: [فصل 3: تطبیق فازی نام‌ها، entity resolution و خوشه‌بندی](03-fuzzy-matching.md) · [فهرست دوره](README.md) · بعدی: [فصل 5: پیش‌بینی سری زمانی (Time-Series Forecasting)](05-forecasting.md)

<sub>[یادستان](https://yaadestan.com) — <bdi>https://yaadestan.com</bdi></sub>

</div>
<!-- /nav-footer -->

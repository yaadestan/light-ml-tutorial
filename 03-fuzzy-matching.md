<a id="top"></a>

<div dir="rtl">

# فصل 3: تطبیق فازی نام‌ها، entity resolution و خوشه‌بندی

</div>

<div dir="rtl">

**هدف این فصل:** گاهی یک چیز واحد (یک شرکت، یک شهر، یک محصول) در چند جدول با چند اسم مختلف نوشته شده است: «شرکت بازرگانی کاوه»، «بازرگانی كاوه» (با ك عربی)، «کاوه بازرگانی». می‌خواهیم این اسم‌ها را به هم وصل کنیم و برای هر گروه یک اسم **[canonical](12-glossary.md#term-canonical)** (اسم استاندارد) انتخاب کنیم. به این کار **[entity resolution](12-glossary.md#term-entity-resolution)** می‌گویند (در بعضی منابع record [linkage](12-glossary.md#term-linkage) یا [dedupe](12-glossary.md#term-dedupe)).

در پایان این فصل می‌توانی:

- فرق `ratio`، `token_sort_ratio`، `token_set_ratio` و `WRatio` در [RapidFuzz](12-glossary.md#term-rapidfuzz) را بدانی،
- شباهت [Jaccard](12-glossary.md#term-jaccard) و [cosine](12-glossary.md#term-cosine) (دو معیار شباهت که در بخش 1 توضیح داده می‌شوند) را روی [char n-gram](12-glossary.md#term-char-ngram) بسازی،
- اثر [normalization](12-glossary.md#term-normalization) فارسی را روی کیفیت matching اندازه بگیری،
- کیفیت matching را با **[precision](12-glossary.md#term-precision) / [recall](12-glossary.md#term-recall) / [F1](12-glossary.md#term-f1) روی جفت‌ها** بسنجی،
- با **[blocking](12-glossary.md#term-blocking)** (یک فیلتر ارزان که جفت‌های بعید را پیش از مقایسه‌ی دقیق کنار می‌گذارد) از مقایسه‌ی همه‌ی جفت‌ها به چند هزار جفت برسی،
- رکوردها را خوشه‌بندی کنی و بفهمی چرا «چسبیدن زنجیره‌ای» (chaining) خطرناک است.

پیش‌نیاز: [فصل 2](02-text-classification.md) (به‌خصوص [normalization فارسی](02-text-classification.md#normalize-fa) و char [n-gram](12-glossary.md#term-ngram))، و از [فصل 1](01-stats-ml-fundamentals.md) بخش‌های [n-gram](01-stats-ml-fundamentals.md#ngram)، [precision و recall](01-stats-ml-fundamentals.md#precision-recall) و [train/validation/test](01-stats-ml-fundamentals.md#train-val-test).

</div>

<!-- data-box: arman-ner,abt-buy -->

<div dir="rtl">

**داده‌ها.** دانلود و بررسی [SHA-256](12-glossary.md#term-sha-256) با یک دستور انجام می‌شود (اسکریپت‌ها خودشان هم در صورت نبودن داده آن را می‌گیرند). جزئیات هر مجموعه‌داده:

</div>

| `arman-ner` | ArmanPersoNERCorpus (Persian named entities) (fa) |
|---|---|
| Source page | <https://github.com/HaniehP/PersianNER> |
| Direct file URL | <https://github.com/HaniehP/PersianNER/raw/master/ArmanPersoNERCorpus.zip> |
| Licence | Academic research use only (corpus ReadMe) - <https://github.com/HaniehP/PersianNER> |
| Size | 1.9 MB download, 8.4 MB on disk |
| Command | `uv run python code/get_data.py arman-ner` |
| Manual download | save as `data/arman-ner/ArmanPersoNERCorpus.zip`; then unzip it inside `data/arman-ner/` and delete the zip, so that these files exist: `test_fold1.txt`, `ReadMe.txt`, `train_fold3.txt`, `train_fold2.txt`, `train_fold1.txt`, `test_fold3.txt`, `test_fold2.txt` |
| Offline copy | none (the licence does not clearly allow redistribution, so the data is only downloaded) |

| `abt-buy` | Abt-Buy product matching benchmark (en) |
|---|---|
| Source page | <https://dbs.uni-leipzig.de/research/projects/benchmark-datasets-for-entity-resolution> |
| Direct file URL | <https://dbs.uni-leipzig.de/file/Abt-Buy.zip> |
| Licence | CC BY 4.0 (as stated on the Leipzig benchmark page) - <https://creativecommons.org/licenses/by/4.0/> |
| Size | 134.7 KB download, 495.8 KB on disk |
| Command | `uv run python code/get_data.py abt-buy` |
| Manual download | save as `data/abt-buy/Abt-Buy.zip`; then unzip it inside `data/abt-buy/` and delete the zip, so that these files exist: `abt_buy_perfectMapping.csv`, `Buy.csv`, `Abt.csv` |
| Offline copy | `datasets/abt-buy/` is tracked in git (the licence allows redistribution), so the scripts also work offline |

<div dir="rtl">

اگر دانلود خودکار جواب نداد (فیلتر، proxy، آفلاین)، فایل‌ها را با مرورگر از «Direct file URL» بگیر و دقیقاً در مسیر `data/<name>/` بگذار (اگر فایل zip است، آن را داخل همان پوشه باز کن)؛ بعد `uv run python code/get_data.py --verify` را اجرا کن تا هش فایل‌ها چک شود. نسخه‌ی آفلاین مجموعه‌داده‌هایی که مجوزشان اجازه می‌دهد در پوشه‌ی `datasets/` هست و اسکریپت‌ها در نبود `data/` خودکار از آن استفاده می‌کنند.

</div>

<!-- /data-box -->

<div dir="rtl">

**دو مجموعه‌داده.** مثال اصلی ما نام‌های فارسی است. پیکره‌ی (corpus، یعنی مجموعه‌ی متن) `ArmanPersoNER` متن‌های خبری فارسی است که آدم‌ها نام شخص‌ها، سازمان‌ها و مکان‌ها را در آن علامت زده‌اند. ما فقط **فهرست نام‌ها** را از آن بیرون می‌کشیم.

این پیکره جفت «نام تمیز و نام کثیف» ندارد، پس املاهای کثیف را خودمان شبیه‌سازی می‌کنیم. این روش یک مزیت و یک عیب دارد:

- مزیت: چون خودمان نویز را ساخته‌ایم، [ground truth](12-glossary.md#term-ground-truth) (پاسخ درست) **دقیقاً** معلوم است.
- عیب: رتبه‌ی روش‌ها به نوع نویزی بستگی دارد که ما ساخته‌ایم.

برای همین در بخش 6 مجموعه‌داده‌ی واقعی انگلیسی `Abt-Buy` را هم می‌بینی که جفت‌های درستش را آدم‌ها علامت زده‌اند.

**مجوز:** پیکره‌ی Arman طبق `ReadMe` فقط برای پژوهش آکادمیک منتشر شده؛ پس آن را فقط برای آموزش استفاده کن و دوباره منتشر نکن. `Abt-Buy` طبق صفحه‌ی دانشگاه Leipzig با مجوز CC BY 4.0 است.

</div>

<a id="er-intuition"></a>

<div dir="rtl">

## 1. شهود: چرا `==` کافی نیست

</div>

<div dir="rtl">

دو رکورد را در نظر بگیر:

</div>

```text
master : شرکت ملی نفت ایران
query  : ملی نفت ایران شرکت
```

<div dir="rtl">

آدم می‌فهمد این دو یکی‌اند، ولی `==` می‌گوید متفاوت‌اند، چون ترتیب کلمه‌ها عوض شده. اسم‌های واقعی از راه‌های دیگر هم تغییر می‌کنند: غلط تایپی، کلمه‌ی اضافه یا کم، ك و ي عربی، نیم‌فاصله، رقم فارسی یا عربی. چهار ابزار داریم و هرکدام نوعی تفاوت را تحمل می‌کند:

</div>

<div dir="rtl">

| ابزار | ایده | چه چیزی را تحمل می‌کند |
|---|---|---|
| [edit distance](12-glossary.md#term-edit-distance) (Levenshtein) | کمترین تعداد حذف، درج یا جایگزینی حرف | غلط تایپی |
| [token](12-glossary.md#term-token) sort / token set | کلمه‌ها را مرتب می‌کند یا مجموعه‌وار مقایسه می‌کند | تغییر ترتیب کلمه‌ها، کلمه‌ی اضافه |
| Jaccard روی char n-gram | تکه‌های مشترک تقسیم بر مجموع تکه‌های متمایز دو رشته | غلط تایپی کوچک |
| cosine روی [TF-IDF](12-glossary.md#term-tf-idf) (چند خط پایین‌تر توضیح داده می‌شود) | [n-gramها](12-glossary.md#term-ngram)ی کمیاب وزن بیشتری دارند | همه‌ی موارد بالا، و n-gramهای رایج را کم‌اهمیت می‌کند |

</div>

<div dir="rtl">

**مثال این بخش:** شرکت master با نام «شرکت ملی نفت ایران» در فهرست ما ثبت است و چهار نوشته‌ی دیگر از دنیای واقعی به دستمان رسیده است. اولی و دومی و سومی همان شرکت‌اند و چهارمی شرکتی دیگر است:

</div>

```text
master : شرکت ملی نفت ایران
A      : ملی نفت ایران شرکت        (same company, words reordered)
B      : شرکت نفت ایران            (same company, one word dropped)
C      : شرکت ملی نفت ایرن         (same company, one-letter typo)
D      : شرکت ملی گاز ایران        (a DIFFERENT company)
```

<div dir="rtl">

هدف این است که A و B و C را به master وصل کنیم و D را رد کنیم. هر ابزار پایین را روی همین چهار نوشته حساب می‌کنیم تا ببینیم کجا کمک می‌کند و کجا گول می‌خورد. (عددها را با RapidFuzz حساب کرده‌ایم و با خروجی [بخش 2](#similarity-measures) هم‌خوان‌اند.)

#### edit distance (Levenshtein): چند حرف باید عوض شود؟

**edit distance** کمترین تعداد ویرایش‌های تک‌حرفی (حذف، درج یا جایگزینی یک حرف) است که یک رشته را به رشته‌ی دیگر تبدیل می‌کند. مثال کوچک: «تهران» و «طهران» فقط در حرف اول فرق دارند، پس یک جایگزینی («ت» به «ط») کافی است و فاصله 1 است. جدول زیر همین را حرف به حرف نشان می‌دهد.

</div>

![جدول فاصله‌ی ویرایش بین «تهران» و «طهران» با نتیجه‌ی 1](figures/ch03_edit_distance.svg)

![فاصله‌ی ویرایش: جایگزینی یک حرف در «تهران» و «طهران»، سپس حذف یک حرف در «ایران» و «ایرن»؛ فاصله‌ی هر دو 1 است](figures/ch03_edit_distance_anim.svg)

<div dir="rtl">

روی مثال این بخش، فاصله‌ی هر نوشته از master این است. برای تبدیل فاصله به شباهت، آن را بر طول رشته‌ی بلندتر (اینجا 18) تقسیم و از 1 کم می‌کنیم:

</div>

```text
          edits needed                              distance   similarity = 1 - distance / 18
C         delete one letter ("ایران" -> "ایرن")         1          0.944
D         replace 3 letters ("نفت" -> "گاز")            3          0.833
B         delete "ملی " (4 characters)                  4          0.778
A         move a whole word                            10          0.444
```

<div dir="rtl">

نتیجه برای این مثال: غلط تایپی C تقریباً صفر ویرایش می‌خواهد و عالی است، ولی نکته‌ی مهم این است که **شرکت متفاوت D از B که همان شرکت است به master نزدیک‌تر درآمده**. edit distance معنی را نمی‌فهمد، فقط حرف‌ها را می‌شمارد. جابه‌جایی کلمه‌ها (A) را هم خراب می‌بیند، چون برای آن باید ده حرف عوض شود.

**کاربرد واقعی:** اصلاح غلط تایپی اسم‌های کوتاه (شهر، نام خانوادگی، کد) و سنجیدن «چند حرف اشتباه است؟». **دام:** برای نام‌های چندکلمه‌ای ترتیب و کلمه‌ی حذف‌شده را تحمل نمی‌کند.

#### ratio: همان edit distance در مقیاس 0 تا 100

**ratio** معیار پیش‌فرض RapidFuzz است و عددی بین 0 و 100 می‌دهد. فرقش با Levenshtein این است که جایگزینی را یک حذف به‌علاوه‌ی یک درج حساب می‌کند، پس `edits` در فرمول زیر فقط تعداد درج و حذف است:

</div>

```text
ratio = 100 * (1 - edits / (len_a + len_b))

ratio('تهران', 'طهران') = 100 * (1 - 2 / (5 + 5))   = 80      # replace = 1 delete + 1 insert
ratio(master, C)        = 100 * (1 - 1 / (18 + 17)) = 97.1    # one deletion
ratio(master, D)        = 100 * (1 - 6 / (18 + 18)) = 83.3    # 3 replacements = 6 edits
```

<div dir="rtl">

یعنی D با 83.3 هنوز «شبیه» master است. این عدد را فقط وقتی می‌شود معنی داد که threshold را از روی داده انتخاب کرده باشیم (بخش‌های بعدی). threshold یعنی کم‌ترین امتیازی که برای «یکی دانستن» دو نام لازم است. مثال: اگر برای `ratio` آستانه را 75 بگذاریم، D با 83.3 اشتباهاً وصل می‌شود و A با 72.2 اشتباهاً رد می‌شود. یعنی هیچ آستانه‌ای در `ratio` این دو را درست جدا نمی‌کند. **کاربرد واقعی:** مقایسه‌ی سریع دو نام که ترتیب کلمه‌هایشان ثابت است. **دام:** ratio هم مثل edit distance به ترتیب کلمه‌ها حساس است (A فقط 72.2 می‌گیرد).

#### token sort و token set: تحمل ترتیب و کلمه‌ی اضافه

**token sort** اول هر نوشته را به کلمه‌ها (token) می‌شکند، کلمه‌ها را مرتب می‌کند، دوباره به هم می‌چسباند و روی نتیجه ratio می‌گیرد. در مثال ما:

</div>

```text
master sorted : ایران شرکت ملی نفت
A      sorted : ایران شرکت ملی نفت      -> identical -> token_sort = 100
B      sorted : ایران شرکت نفت
token_sort(master, B) = ratio("ایران شرکت ملی نفت", "ایران شرکت نفت") = 87.5
```

<div dir="rtl">

پس ترتیب عوض‌شده (A) دیگر مشکل نیست. ولی کلمه‌ی حذف‌شده (B) را token sort حل نمی‌کند، چون بعد از مرتب کردن هم دو رشته فرق دارند.

**token set** برای همین ساخته شده است. دو نوشته را به مجموعه‌ی کلمه تبدیل می‌کند و سه رشته می‌سازد: کلمه‌های مشترک، مشترک به‌علاوه‌ی باقی‌مانده‌ی اولی، و مشترک به‌علاوه‌ی باقی‌مانده‌ی دومی. بزرگ‌ترین ratio بین این سه رشته نتیجه است:

</div>

```text
master = {شرکت, ملی, نفت, ایران}      B = {شرکت, نفت, ایران}
common   = "ایران شرکت نفت"
t_master = common + " ملی"            (what master has extra)
t_B      = common                     (B has nothing extra)

ratio(common, t_B) = 100             -> token_set(master, B) = 100
token_set(master, D) = 87.5          (the words "نفت" and "گاز" differ, so no free 100;
                                      the best of the three comparisons is ratio(common, t_master) = 87.5,
                                      with common = "ایران شرکت ملی")
```

<div dir="rtl">

دقیق‌تر: `token_set_ratio` سه مقایسه با `ratio` می‌کند، یعنی `(common, t_master)` و `(common, t_B)` و `(t_master, t_B)`، و **بیشینه‌ی** آن‌ها را برمی‌گرداند. چون نوشته‌ها اول به مجموعه تبدیل می‌شوند، کلمه‌ی تکراری فقط یک بار می‌ماند («نفت نفت ایران» همان «نفت ایران» است). همین بیشینه باعث می‌شود وقتی `common` با یکی از دو باقی‌مانده برابر باشد، امتیاز 100 شود.

یعنی اگر همه‌ی کلمه‌های یک نوشته داخل نوشته‌ی دیگر باشد، امتیاز 100 است. این برای B دقیقاً همان چیزی است که می‌خواستیم. **دام:** همین رفتار خطرناک هم هست. نوشته‌ی کوتاه «نفت» با master امتیاز 100 می‌گیرد و با هر نام دیگری هم که کلمه‌ی «نفت» داشته باشد. پس token set را برای نوشته‌های بسیار کوتاه بدون احتیاط استفاده نکن.

**کاربرد واقعی:** تطبیق نام شرکت‌ها و آدم‌ها که ترتیب و پیشوند و پسوند در آن‌ها آزاد است («شرکت ... سهامی عام»).

#### Jaccard روی char n-gram: تحمل غلط تایپی از راه تکه‌های مشترک

اینجا رشته را به تکه‌های سه‌حرفی (3-gram) می‌شکنیم، همان کاری که در [فصل 2](02-text-classification.md#char-ngrams) کردیم، و دو مجموعه‌ی تکه را مقایسه می‌کنیم. **Jaccard** = تعداد تکه‌های مشترک تقسیم بر تعداد تکه‌های متمایز مجموع دو طرف. 1 یعنی یکسان و 0 یعنی هیچ اشتراکی نیست. فاصله‌های دور رشته مرز کلمه را نشان می‌دهند. مثال کوچک «تهران» و «طهران»:

</div>

```text
3-grams of "تهران": { " ته", "تهر", "هرا", "ران", "ان " }     5 pieces
3-grams of "طهران": { " طه", "طهر", "هرا", "ران", "ان " }     5 pieces
common = { "هرا", "ران", "ان " }                              3 pieces
union  = 5 + 5 - 3 = 7 pieces
Jaccard = 3 / 7 = 0.429
```

<div dir="rtl">

روی مثال شرکت‌ها:

</div>

```text
master vs A : 17 common / 19 in union = 0.895   (reordered: almost all pieces survive)
master vs C : 15 / 20 = 0.750                   (typo: only the pieces around the typo are lost)
master vs B : 13 / 19 = 0.684
master vs D : 13 / 23 = 0.565
```

<div dir="rtl">

دو چیز را ببین. اول، ترتیب کلمه‌ها (A) تقریباً به Jaccard آسیب نمی‌زند، چون تکه‌ها داخل کلمه‌اند. دوم، یک غلط تایپی در نام کوتاه («تهران») عدد را به 0.429 می‌رساند، چون کل تکه‌ها کم است و یک حرف سه تکه را خراب می‌کند. **کاربرد واقعی:** پیدا کردن سریع کاندیدها از میان میلیون‌ها نام (فقط جفت‌هایی که تکه‌ی مشترک دارند)؛ در بخش‌های بعدی به این **blocking** می‌گوییم. **دام:** تکه‌های رایج («شرکت») بخش بزرگی از اشتراک را می‌سازند و D را هم بالا می‌برند، که نقطه‌ی شروع ابزار بعدی است.

#### TF-IDF و cosine: تکه‌های کمیاب مهم‌ترند

در D و master سه کلمه‌ی «شرکت» و «ملی» و «ایران» مشترک است و فقط «نفت» و «گاز» فرق دارد، ولی همه‌ی کلمه‌ها یک‌قدر مهم نیستند. مثل مقایسه‌ی دو نفر است: اگر هر دو اهل «تهران» باشند چیز خاصی نمی‌گوید، ولی اگر هر دو اهل یک روستای 50 نفری باشند نشانه‌ی قوی‌تری است که هم‌خانواده‌اند. اینجا هم «شرکت» در تقریباً هر نامی هست و چیزی نمی‌گوید، اما «نفت» یا «کاوه» هویت شرکت را مشخص می‌کند. **[TF-IDF](12-glossary.md#term-tf-idf)** به کلمه‌های کمیاب‌تر وزن بیشتری می‌دهد (`ln` لگاریتم طبیعی است و فقط جلوی این را می‌گیرد که کلمه‌ی کمیاب وزن بیش‌ازحد بزرگ بگیرد). در فرمول زیر، `+1` داخل کسر جلوی تقسیم بر صفر را می‌گیرد و `+1` آخر وزن را همیشه مثبت نگه می‌دارد. مثال کوچک با چهار نام:

</div>

```text
names: 1 "شرکت ملی نفت ایران"   2 "شرکت ملی گاز ایران"
       3 "شرکت بازرگانی کاوه"   4 "شرکت حمل و نقل البرز"

weight = ln((1 + n) / (1 + df)) + 1        n = 4 names, df = how many names contain the word

word      df    weight
شرکت       4    ln(5/5) + 1 = 1.000     <- everywhere: lowest weight
ملی        2    ln(5/3) + 1 = 1.511
ایران      2    1.511
نفت        1    ln(5/2) + 1 = 1.916     <- rare: highest weight
گاز        1    1.916
```

<div dir="rtl">

این جدول فقط جزء **IDF** است (کمیابی در کل فهرست). وزن کامل هر کلمه در هر نام `tf × idf` است که `tf` تعداد تکرار آن کلمه در همان نام است (اینجا همه‌جا 1). در کد پایین `TfidfVectorizer(..., sublinear_tf=True)` را می‌بینی: یعنی اگر کلمه‌ای 10 بار تکرار شد، به‌جای 10 برابر وزن گرفتن، با `1 + ln(tf)` اثرش را نرم می‌کنیم.

حالا هر نام را مثل یک فهرست عددی (بردار) ببین که جلوی هر کلمه وزن اهمیتش نوشته شده است. برای مقایسه‌ی دو نام، وزن کلمه‌های مشترکشان را در هم ضرب و جمع می‌کنیم (به این می‌گویند ضرب داخلی یا dot product)، سپس بر اندازه‌ی کل هر دو نام (`||v||`، یعنی جذر مجموع مربع وزن‌ها) تقسیم می‌کنیم تا نام طولانی فقط به‌خاطر بلند بودنش امتیاز ناعادلانه نگیرد. در هندسه به این نسبت **cosine similarity** (کسینوس زاویه‌ی دو بردار) می‌گویند: `1` یعنی دقیقاً هم‌جهت و `0` یعنی هیچ تکه‌ی مشترکی نیست. محاسبه برای نام 1 و نام 2:

</div>

```text
vector 1 = [شرکت 1.000, ملی 1.511, ایران 1.511, نفت 1.916]
vector 2 = [شرکت 1.000, ملی 1.511, ایران 1.511, گاز 1.916]

dot product (shared words only) = 1.000^2 + 1.511^2 + 1.511^2 = 5.565
||v1|| = ||v2||                 = sqrt(5.565 + 1.916^2)       = sqrt(9.237) = 3.039
cosine = dot / (||v1|| * ||v2||) = 5.565 / (3.039 * 3.039)    = 5.565 / 9.237 = 0.60
```

<div dir="rtl">

بدون وزن (هر کلمه 1) همین دو نام cosine برابر 0.75 دارند. وزن‌دهی آن را به 0.60 رساند، چون دو کلمه‌ای که فرق دارند (و کمیاب‌اند) حالا بیشتر دیده می‌شوند. نام 1 و نام 3 هم از 0.289 به 0.114 می‌رسد. **کاربرد واقعی:** تطبیق یک نام با فهرست master بزرگ؛ همین ابزار را در بخش‌های 4 و 6 به کار می‌بریم. **دام:** وزن‌ها به فهرستی که روی آن `fit` شده بستگی دارند (با فهرست دیگر، «شرکت» ممکن است کمیاب شود)، پس cosine را بین مدل‌هایی که روی فهرست‌های متفاوت fit شده‌اند مقایسه نکن.

#### Jaro و Jaro-Winkler: مخصوص نام‌های کوتاه

**[Jaro](12-glossary.md#term-jaro)** می‌پرسد: «این دو نام چند حرف مشترکِ نزدیک به هم دارند، و چند بار دو حرف کنار هم جابه‌جا تایپ شده‌اند؟» فرمولش میانگین سه نسبت است: `(m/|a| + m/|b| + (m - t)/m) / 3` که `m` تعداد حرف‌های جفت‌شده و `t` تعداد جابه‌جایی‌هاست. دو حرف فقط وقتی جفت می‌شوند که برابر باشند و فاصله‌ی جایشان زیاد نباشد (کمتر یا مساوی `max(|a|, |b|) // 2 - 1`؛ مثلاً برای نام 5 حرفی یعنی حداکثر 1 خانه فاصله). جابه‌جایی را این‌طور می‌شمارند: حرف‌های جفت‌شده را به ترتیب از هر رشته بیرون می‌کشند و می‌شمارند چند جا ترتیب فرق دارد، بعد آن را نصف می‌کنند. مثلاً در «تهران» و «تهارن» فقط `ر` و `ا` جایشان عوض شده است، پس 2 حرف از ترتیب افتاده‌اند و `t = 2 / 2 = 1` می‌شود. برای «شرکت» و «شرکتی» (که جابه‌جایی ندارد، `t = 0`):

</div>

```text
a = "شرکت" (4 letters)   b = "شرکتی" (5 letters)
m = 4 matching letters, t = 0 swaps
Jaro = (4/4 + 4/5 + 4/4) / 3 = 0.933

Jaro-Winkler = Jaro + l * p * (1 - Jaro)
  l = common prefix length (at most 4) = 4,   p = 0.1 (standard)
  = 0.933 + 4 * 0.1 * 0.067 = 0.96
```

<div dir="rtl">

**Jaro-Winkler** اگر ابتدای دو رشته یکی باشد امتیاز را کمی بالاتر می‌برد، با این فرض که غلط تایپی معمولاً در آخر نام است. هر دو در RapidFuzz هستند (`rapidfuzz.distance.Jaro` و `rapidfuzz.distance.JaroWinkler`). **کاربرد واقعی:** نام و نام خانوادگی افراد، که کوتاه و تک‌کلمه‌ای‌اند. **دام:** برای نام شرکت‌ها که همه با «شرکت» شروع می‌شوند، پاداش پیشوند بی‌معنی است (D را هم بالا می‌برد)، پس اینجا مناسب نیست.

#### partial_ratio و WRatio

**partial_ratio** رشته‌ی کوتاه‌تر را با همه‌ی تکه‌های هم‌اندازه‌ی رشته‌ی بلندتر مقایسه می‌کند و بهترین را برمی‌گرداند. برای نوشته‌ی «نفت» در برابر master:

</div>

```text
ratio("نفت", master)         = 28.6    # lengths 3 vs 18: mostly "missing" letters
partial_ratio("نفت", master) = 100     # the 3-letter slice "نفت" inside master matches exactly
```

<div dir="rtl">

**کاربرد واقعی:** وقتی نام کوتاه داخل متن بلند آمده (مثلاً اسم شرکت داخل شرح یک تراکنش). **دام:** مثل token set، هر نوشته‌ی کوتاه که داخل نام بلند باشد 100 می‌گیرد.

**WRatio** چند معیار بالا را با وزن‌های ثابت ترکیب می‌کند و بزرگ‌ترین را برمی‌گرداند. وقتی دو رشته هم‌اندازه‌اند، تقریباً `max(ratio, token_sort یا token_set × 0.95)` است؛ وقتی یکی خیلی بلندتر است، `partial_ratio × 0.9` را هم در نظر می‌گیرد. برای همین A و B هر دو 95 می‌گیرند (`100 × 0.95`) و «نفت» با master برابر 90 می‌شود (`100 × 0.9`). **دام:** WRatio نشان نمی‌دهد کدام معیار برنده شد؛ برای همین دو حالت کاملاً متفاوت می‌توانند عدد یکسان بدهند و `extractOne` به‌طور پیش‌فرض از آن استفاده می‌کند.

#### جمع‌بندی: روی چهار نوشته

</div>

```text
              Levenshtein   ratio   token_sort   token_set   Jaccard(3-gram)
A  reordered      10         72.2      100.0       100.0         0.895
B  dropped         4         87.5       87.5       100.0         0.684
C  typo            1         97.1       97.1        97.1         0.750
D  different       3         83.3       83.3        87.5         0.565
```

![نمودار میله‌ای پنج معیار شباهت روی چهار نوشته‌ی A تا D: Levenshtein و ratio شرکت D را بالاتر از برخی نوشته‌های همان شرکت می‌گذارند، و سه معیار دیگر D را فقط با فاصله‌ی کمی پایین‌تر قرار می‌دهند](figures/ch03_scorers_variants.png)

<div dir="rtl">

تنها روی یک ستون حساب باز نکن: `edit distance` و `ratio` شرکت متفاوت D را از برخی نوشته‌های هم‌شرکت نزدیک‌تر می‌بینند، و حتی `token_sort`، `token_set` و `Jaccard` که هر سه نوشته‌ی A، B و C را بالاتر از D می‌گذارند، فقط با یک حاشیه‌ی باریک آن‌ها را جدا می‌کنند. نتیجه‌ی عملی:

- ترتیب کلمه‌ها آزاد است: token sort یا token set.
- کلمه‌ی اضافه یا کم: token set (با احتیاط برای نوشته‌ی کوتاه).
- غلط تایپی در نام کوتاه: Levenshtein یا Jaro-Winkler.
- جست‌وجو در فهرست بزرگ: TF-IDF cosine روی char n-gram.
- همیشه: اول normalize، بعد threshold را از روی داده‌ی برچسب‌خورده انتخاب کن، و جفت‌های مرزی را به آدم بده.

</div>

<a id="similarity-measures"></a>

<div dir="rtl">

## 2. گام اول: معیارهای شباهت روی مثال‌های کوچک فارسی

</div>

<div dir="rtl">

این اسکریپت چند اسم را با هم مقایسه می‌کند. **RapidFuzz** کتابخانه‌ی سریعی برای مقایسه‌ی رشته‌هاست که همراه `uv sync` نصب شده است. هر تابع شباهت در آن یک **[scorer](12-glossary.md#term-scorer)** است، یعنی تابعی که دو رشته می‌گیرد و امتیازی بین 0 تا 100 برمی‌گرداند.

</div>

<div class="lab" data-lab="fuzzy"></div>

```python
"""Chapter 03 / part A: the similarity measures, on tiny hand-made Persian examples."""
from rapidfuzz import fuzz, process
from rapidfuzz.distance import Levenshtein
from sklearn.feature_extraction.text import TfidfVectorizer

from ch03_common import ZWNJ, normalize_fa, to_arabic_keyboard

master = "شرکت ملی نفت ایران"
variants = {
    "reordered words": "ملی نفت ایران شرکت",
    "one word dropped": "شرکت نفت ایران",
    "different company": "شرکت ملی گاز ایران",
}

# 1) RapidFuzz scorers return 0..100. Every row compares the master name with one variant.
scorers = {"ratio": fuzz.ratio, "token_sort": fuzz.token_sort_ratio, "token_set": fuzz.token_set_ratio,
           "partial": fuzz.partial_ratio, "WRatio": fuzz.WRatio}
print(f"{'variant':20s}" + "".join(f"{n:>11s}" for n in scorers))
for label, text in variants.items():
    print(f"{label:20s}" + "".join(f"{fn(master, text):11.1f}" for fn in scorers.values()))

# 2) Edit distance: how many single-character edits turn one string into the other?
print("\nLevenshtein('تهران', 'طهران') =", Levenshtein.distance("تهران", "طهران"))
print("normalized similarity (0..1)  =", round(Levenshtein.normalized_similarity("تهران", "طهران"), 3))

# 3) Normalization first: Arabic keyboard letters and ZWNJ make equal names look different.
a = "نورس" + ZWNJ + "هیدرو کرمان"
b = to_arabic_keyboard(a).replace(ZWNJ, "")
print("\nsame company, ratio on raw text       :", round(fuzz.ratio(a, b), 1))
print("same company, ratio after normalize_fa:", round(fuzz.ratio(normalize_fa(a), normalize_fa(b)), 1))


# 4) Jaccard on character 3-grams: |A and B| / |A or B|  (word boundaries marked with spaces)
def trigrams(s: str) -> set[str]:
    s = f" {s} "
    return {s[i:i + 3] for i in range(len(s) - 2)}


def jaccard(x: str, y: str) -> float:
    gx, gy = trigrams(x), trigrams(y)
    return len(gx & gy) / len(gx | gy) if gx | gy else 0.0  # two empty strings share nothing


print("\nJaccard(char 3-grams), typo      :", round(jaccard("شرکت بازرگانی کاوه", "شرکت بازرگانی کاو"), 3))
print("Jaccard(char 3-grams), different :", round(jaccard("شرکت بازرگانی کاوه", "سازمان حمل و نقل"), 3))

# 5) Cosine similarity of TF-IDF vectors over char n-grams (rare n-grams weigh more).
names = ["شرکت بازرگانی کاوه", "بازرگانی کاوه", "شرکت حمل و نقل البرز"]
tfidf = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 4)).fit(names)
m = tfidf.transform(names)
print("cosine(0,1) =", round(float((m[0] @ m[1].T).toarray()[0, 0]), 3),
      "| cosine(0,2) =", round(float((m[0] @ m[2].T).toarray()[0, 0]), 3))

# 6) process.extractOne: the best match for a query among many candidates.
choices = ["شرکت بازرگانی کاوه", "شرکت حمل و نقل البرز", "سازمان بنادر و کشتیرانی"]
query = to_arabic_keyboard("بازرگانی کاوه")
print("\nextractOne:", process.extractOne(query, choices, processor=normalize_fa))
print("score_cutoff=99 ->", process.extractOne(query, choices, processor=normalize_fa, score_cutoff=99))
```

```bash
uv run python code/ch03_a_similarity_basics.py
```

```text
variant                   ratio token_sort  token_set    partial     WRatio
reordered words            72.2      100.0      100.0       83.9       95.0
one word dropped           87.5       87.5      100.0       83.3       95.0
different company          83.3       83.3       87.5       83.3       83.3

Levenshtein('تهران', 'طهران') = 1
normalized similarity (0..1)  = 0.8

same company, ratio on raw text       : 83.9
same company, ratio after normalize_fa: 96.8

Jaccard(char 3-grams), typo      : 0.842
Jaccard(char 3-grams), different : 0.0
cosine(0,1) = 0.871 | cosine(0,2) = 0.202

extractOne: ('شرکت بازرگانی کاوه', 95.0, 0)
score_cutoff=99 -> None
```

<div dir="rtl">

**اگر بعضی خط‌های اسکریپت برایت تازه است:**

`Levenshtein.normalized_similarity` فاصله را به شباهتی بین 0 و 1 تبدیل می‌کند. برای «تهران» و «طهران» (فاصله 1، طول بلندتر 5):

</div>

```text
similarity = 1 - distance / max_length
           = 1 - 1 / 5
           = 0.8
```

<div dir="rtl">

`set` (مجموعه) در پایتون مقدارهای تکراری را نگه نمی‌دارد. `gx & gy` اشتراک دو مجموعه و `gx | gy` اجتماع آن‌هاست. Jaccard نسبت این دو است:

</div>

```text
jaccard = len(intersection) / len(union)
```

<div dir="rtl">

هر 3-gram یک تکه‌ی سه‌حرفی است و فاصله‌های دور رشته مرز کلمه را نشان می‌دهند.

</div>

```python
TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 4))
```

<div dir="rtl">

یعنی n-gramهای حرفی به طول 3 و 4، فقط داخل هر کلمه (`wb` = word boundary). خط‌های بعدی را این‌طور بخوان:

- `.fit(names)`: فهرست n-gramها و کمیابی هرکدام را از `names` یاد می‌گیرد.
- `.transform`: هر نام را به بردار تبدیل می‌کند.
- `m[0] @ m[1].T`: ضرب داخلی دو بردار است. چون طول هر بردار 1 است، همان cosine می‌شود.
- `.toarray()[0, 0]`: عدد تنها را از ماتریس کوچک بیرون می‌کشد.
- **مقیاس‌ها فرق دارند:** scorerهای `rapidfuzz.fuzz` (مثل `fuzz.ratio`) عددی بین 0 و **100** برمی‌گردانند، ولی `rapidfuzz.distance.*.normalized_similarity` (مثل `Levenshtein`) بین 0 و **1**. `Levenshtein.distance` هم اصلاً تعداد ویرایش است، نه شباهت. قبل از مقایسه‌ی دو عدد یا گذاشتن threshold، مقیاس را چک کن.

- `extractOne` یک سه‌تایی برمی‌گرداند: (بهترین کاندید، امتیازش، شماره‌ی آن در فهرست). وقتی `scorer` نمی‌دهیم، RapidFuzz از `WRatio` استفاده می‌کند؛ برای همین امتیاز 95.0 است نه 100.

### خواندن نتیجه

- وقتی ترتیب کلمه‌ها عوض می‌شود، `ratio` فقط 72.2 می‌دهد ولی `token_sort` و `token_set` هر دو 100. وقتی یک کلمه حذف شود، `token_set` برابر 100 می‌شود، چون همه‌ی کلمه‌های متن کوتاه‌تر داخل متن بلندتر است. این هم نقطه‌ی ضعف است: متن کوتاه با **هر** متن بلندتری که آن را شامل شود 100 می‌گیرد.
- **هشدار مهم:** «شرکت ملی گاز ایران» یک شرکت دیگر است، ولی امتیازش با «شرکت ملی نفت ایران» هنوز 83.3 است. هیچ scorer به‌تنهایی «نفت» و «گاز» را تفاوتی مهم نمی‌داند. پس [آستانه](12-glossary.md#term-threshold) (`threshold`) را باید از روی داده انتخاب کرد. threshold حدی است که امتیاز باید از آن بالاتر برود تا دو اسم را یکی بدانیم. جفت‌های مرزی را هم باید به آدم داد.
- `normalize_fa` (همان تابع فصل 2) امتیاز یک شرکت با کیبورد عربی و [نیم‌فاصله](12-glossary.md#term-zwnj)‌ی حذف‌شده را از 83.9 به 96.8 رساند. چرا نه 100؟ `normalize_fa` نیم‌فاصله‌ی نام اول را به فاصله تبدیل می‌کند («نورس هیدرو»)، ولی در نام دوم نیم‌فاصله از قبل حذف شده بود («نورسهیدرو»). پس یک فاصله تفاوت می‌ماند. **قبل از هر مقایسه normalize کن.**
- Jaccard روی 3-gram برای یک غلط تایپی 0.842 و برای دو اسم نامرتبط 0.0 است. cosine روی TF-IDF هم همین‌طور (0.871 در برابر 0.202).
- `process.extractOne` بهترین اسم را از میان چند کاندید پیدا می‌کند و `score_cutoff` نتیجه‌های ضعیف را `None` می‌کند. پارامتر `processor` (اینجا `normalize_fa`) روی هر دو طرف اجرا می‌شود. طبق مستندات RapidFuzz، scorerها به‌طور پیش‌فرض خودشان چیزی normalize نمی‌کنند.

</div>

<a id="er-benchmark"></a>

<div dir="rtl">

## 3. ساختن benchmark فارسی با truth دقیق

</div>

<div dir="rtl">

برای ارزیابی به **ground truth** نیاز داریم، یعنی پاسخ درستی که از قبل می‌دانیم. ارزیابی روی «جفت‌ها» انجام می‌شود: هر جفت <bdi>`(query, master)`</bdi> یا درست است یا غلط. در اینجا [query](12-glossary.md#term-query-master) اسم کثیفی است که می‌خواهیم وصل کنیم و master فهرست تمیز مرجع است.

سه معیار داریم:

- **precision:** از جفت‌هایی که سیستم گفت، چند درصد درست بود.
- **recall:** از جفت‌های درست، چند درصد را پیدا کردیم.
- **F1:** میانگین هماهنگ این دو. چرا میانگین معمولی نمی‌گیریم؟ چون اگر `precision = 1` و `recall = 0.01` باشد، میانگین معمولی `0.505` می‌شود که زیادی خوش‌بینانه است؛ اما F1 حدود `0.02` می‌شود. یعنی F1 اجازه نمی‌دهد یکی را فدای دیگری کنی و هنوز نمره‌ی خوب بگیری.

مثال: فرض کن سیستم 100 جفت پیشنهاد داد و 90 تا درست بودند. در کل 120 جفت درست وجود داشت:

</div>

```text
precision = 90 / 100 = 0.9
recall    = 90 / 120 = 0.75
F1        = 2 * 0.9 * 0.75 / (0.9 + 0.75) = 0.82
```

![precision برابر 0.90 و recall برابر 0.75 برای 100 جفت پیشنهادی و 120 جفت درست](figures/ch03_pair_precision_recall.svg)

<div dir="rtl">

> **یادآوری: precision و recall و F1 برای جفت‌ها در این فصل**
>
> **چیست؟** هر جفت `(query, master)` که سیستم پیشنهاد می‌دهد یا درست است یا غلط. TP جفت پیشنهادی درست است. FP جفت پیشنهادی غلط است. FN جفت درستی است که سیستم پیشنهاد نداد. precision برابر `TP / (TP + FP)` و recall برابر `TP / (TP + FN)` است. F1 میانگین هماهنگ آن دو است و فقط وقتی بالاست که هر دو بالا باشند.
>
> **چرا اینجا؟** اگر فقط «چند درصد درست بود» را بشماریم، سیستمی که هیچ جفتی پیشنهاد نمی‌دهد هم هرگز غلط نمی‌گوید. recall این کم‌کاری را نشان می‌دهد. برعکس، سیستمی که هر query را به نزدیک‌ترین اسم وصل کند recall بالا دارد و precision آن می‌ریزد.
>
> **چطور؟** تابع `pair_metrics(predicted, truth)` مجموعه‌ی جفت‌های پیشنهادی را با truth مقایسه می‌کند. در بخش 4، بهترین روش (`token_sort_ratio` روی متن normalize‌شده) روی test precision برابر 0.958 و recall برابر 0.950 گرفت. چون 2000 جفت درست داریم، recall یعنی حدود 1900 جفت پیدا شده (`0.950 * 2000`). F1 برابر `2 * 0.958 * 0.950 / (0.958 + 0.950) = 0.954` می‌شود.
>
> **دام:** precision بالا به‌تنهایی کافی است. نه، سیستمی که فقط یک جفت بدیهی را پیشنهاد دهد precision برابر 1 دارد ولی تقریباً هیچ جفتی را پیدا نکرده.
>
> **خودآزمایی:** اگر سیستمی فقط یک جفت پیشنهاد دهد و آن درست باشد، precision چند است و recall تقریباً چند (با 2000 جفت درست)؟
>
> برای جزئیات بیشتر: [فصل 1، precision و recall](01-stats-ml-fundamentals.md#precision-recall)

</div>

<details>
<summary dir="rtl">جواب</summary>

<div dir="rtl">

precision برابر `1 / 1 = 1` است، ولی recall برابر `1 / 2000 = 0.0005` است. F1 حدود 0.001 می‌شود و نشان می‌دهد سیستم بی‌فایده است.

</div>

</details>

<div dir="rtl">


آزمایش را این‌طور می‌سازیم:

1. از پیکره‌ی Arman همه‌ی نام‌ها (شخص، سازمان، مکان و ...) را بیرون می‌کشیم و تکراری‌ها را بعد از normalization یکی می‌کنیم. اگر دو نام فقط در «ي» و «ی» فرق داشته باشند، هر دو یک **[entity](12-glossary.md#term-entity)** (یک موجودیت واحد در دنیای واقعی) هستند؛ این کار truth را دقیق نگه می‌دارد.
2. entityها را بر اساس **خود entity** به دو نیمه تقسیم می‌کنیم: [dev](12-glossary.md#term-dev) و test. یعنی هیچ entityای در هر دو نیمه نیست. اگر بر اساس جفت تقسیم می‌کردیم، یک entity با دو املا (مثلاً «شرکت کاوه» با یک غلط تایپی در dev و با غلط تایپی دیگر در test) هم در dev و هم در test می‌افتاد. این مثل آن است که دو شکل مختلف از یک سؤال هم در تمرین باشد و هم در امتحان، و باعث می‌شود نمره‌ی test الکی بالا برود (به [leakage](12-glossary.md#term-leakage) و [توضیحش در فصل 1](01-stats-ml-fundamentals.md#leakage) نگاه کن).
3. در هر نیمه، 1000 entity فهرست تمیز **master** را می‌سازند و هرکدام دو املای کثیف (**query**) دارند. 200 entity دیگر در فهرست **نیستند** و هرکدام یک query دارند. این‌ها «ناشناخته» هستند و نباید به هیچ اسمی وصل شوند. نیمه‌ی ناشناخته مهم است: سیستمی که هر چیزی را به نزدیک‌ترین اسم وصل کند، در عمل خطرناک است.
4. املاهای کثیف را با چند عملگر تصادفی می‌سازیم. هر query حداقل یک عملگر دارد. [`seed`](12-glossary.md#term-seed) ثابت است، یعنی عدد اولیه‌ای که باعث می‌شود هر بار اجرا دقیقاً همان نویز ساخته شود.

عملگرهای نویز:

- کیبورد عربی (`ی` به `ي` و `ک` به `ك`)
- حذف نیم‌فاصله یا تبدیل آن به فاصله
- تغییر شکل رقم‌ها
- جابه‌جا کردن دو کلمه‌ی کنار هم
- حذف یک کلمه
- اضافه کردن «شرکت» به اول نام سازمان‌ها
- غلط تایپی (حذف یا جابه‌جایی یک حرف)

**نکته‌ی صداقت:** این نویز را ما ساخته‌ایم و ترکیب آن (مثلاً 25 درصد جابه‌جایی کلمه‌ها) روی رتبه‌ی روش‌ها اثر می‌گذارد. پس نتیجه را «برای این ترکیب نویز» بخوان، نه قانون کلی. برای همین بعداً با داده‌ی واقعی Abt-Buy هم مقایسه می‌کنیم.

</div>

<div dir="rtl">

> **یادآوری: dev، test و نشت داده در این فصل**
>
> **چیست؟** dev بخشی از داده است که برای انتخاب تنظیم‌ها (مثل threshold) کنار می‌گذاریم. test بخشی است که فقط برای گزارش نهایی به کار می‌رود. نشت داده یعنی اطلاعات test از راهی به مرحله‌ی انتخاب برسد. در این فصل مدل آموزشی نداریم، پس train نداریم؛ فقط dev و test.
>
> **چرا اینجا؟** یک entity ممکن است چند املا داشته باشد. اگر املاهایش بین dev و test تقسیم شوند، نتیجه‌ی test گول‌زننده می‌شود، چون سیستم شکلی از همان entity را در تنظیم دیده است.
>
> **چطور؟** `build_benchmark` اول entityها را به دو نیمه تقسیم می‌کند و بعد برای هر نیمه query می‌سازد. هر نیمه 1000 اسم master و 2200 query و 2000 جفت درست دارد. مثال: «شرکت کاوه» با غلط تایپی اول فقط در dev می‌آید و با غلط تایپی دوم هم باز فقط در dev، نه test.
>
> **دام:** تقسیم تصادفی جفت‌ها کافی است. نه، چون دو جفت از یک entity ممکن است در دو نیمه بیفتند.
>
> **خودآزمایی:** چرا threshold را روی dev انتخاب می‌کنیم و F1 نهایی را روی test گزارش می‌دهیم؟
>
> برای جزئیات بیشتر: [فصل 1، train/validation/test](01-stats-ml-fundamentals.md#train-val-test) و [فصل 1، data leakage](01-stats-ml-fundamentals.md#leakage)

</div>

<details>
<summary dir="rtl">جواب</summary>

<div dir="rtl">

اگر threshold را با test انتخاب کنیم، عدد test دیگر برآورد بی‌طرفانه نیست و بهتر از واقع دیده می‌شود. dev برای انتخاب است و test عدد صادقانه‌ی نهایی را می‌دهد.

</div>

</details>

<div dir="rtl">

فایل مشترک فصل شامل کد ساختن [benchmark](12-glossary.md#term-benchmark) و چند تابع کمکی است. لازم نیست همین حالا همه‌ی جزئیاتش را بفهمی. کافی است بدانی اسکریپت‌های بعدی از آن import می‌کنند. دو تابع را بشناس:

- `pair_metrics` را حتماً بخوان. مجموعه‌ی جفت‌های پیش‌بینی‌شده و جفت‌های درست را می‌گیرد. `tp` (جفت‌های درستِ پیدا‌شده) را با اشتراک دو مجموعه می‌شمارد و precision، recall و F1 را برمی‌گرداند.
- `make_variant` نویزهای بند 4 بالا را می‌سازد.

</div>

```python
"""Shared helpers for chapter 03: Persian name benchmark (ArmanPersoNER), Abt-Buy loading, evaluation."""
from __future__ import annotations

import re
import sys
from dataclasses import dataclass

import numpy as np
import pandas as pd

from ch02_common import SEED, ZWNJ, normalize_fa, to_arabic_keyboard  # Persian normalization from chapter 02
from common import dataset_dir, dataset_file

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def pair_metrics(pred: set[tuple], truth: set[tuple]) -> tuple[float, float, float]:
    """Pairwise precision, recall, F1 of a set of predicted pairs against the true pairs."""
    tp = len(pred & truth)
    p = tp / len(pred) if pred else 0.0
    r = tp / len(truth) if truth else 0.0
    f = 2 * p * r / (p + r) if p + r else 0.0
    return p, r, f


# ====================================================================== Persian benchmark
def load_arman_names() -> list[tuple[str, str]]:
    """Unique entity names (type, name) from all ArmanPersoNER folds.

    The corpus is IOB-tagged: one `token TAG` pair per line, a blank line between sentences.
    We glue every B-x I-x ... run into one name. Names that differ only in Arabic/Persian letter
    variants are ONE entity, so we deduplicate on the normalized form (this keeps the truth exact).
    """
    root = dataset_dir("arman-ner")
    spans: list[tuple[str, str]] = []
    for path in sorted(root.glob("*_fold*.txt")):
        kind, tokens = None, []
        for line in path.read_text(encoding="utf-8").split("\n") + [""]:
            line = line.strip()
            tag = line.rsplit(" ", 1)[-1] if " " in line else "O"
            token = line.rsplit(" ", 1)[0] if " " in line else ""
            starts = tag.startswith("B-")
            continues = tag.startswith("I-") and kind == tag[2:]
            if kind and not continues:  # the run that was open ends here
                spans.append((kind, " ".join(tokens)))
                kind, tokens = None, []
            if starts:
                kind, tokens = tag[2:], [token]
            elif continues:
                tokens.append(token)
    seen: dict[str, tuple[str, str]] = {}
    for kind, name in spans:
        norm = normalize_fa(name)
        if len(norm) < 4 or any(ch in name for ch in "()"):
            continue
        seen.setdefault(norm, (kind, name))
    return sorted(seen.values(), key=lambda kv: normalize_fa(kv[1]))


_DIGIT_STYLES = {
    "ascii": "0123456789",
    "arabic_indic": "".join(chr(0x0660 + i) for i in range(10)),
    "persian": "".join(chr(0x06F0 + i) for i in range(10)),
}
_ANY_DIGIT = re.compile("[0-9" + chr(0x06F0) + "-" + chr(0x06F9) + chr(0x0660) + "-" + chr(0x0669) + "]")


def make_variant(name: str, kind: str, rng: np.random.Generator) -> tuple[str, list[str]]:
    """Write `name` the way a careless user or another system might. Returns (variant, ops applied)."""
    for _ in range(20):
        s, ops = name, []
        if rng.random() < 0.4 and ("ی" in s or "ک" in s):
            s, ops = to_arabic_keyboard(s), ops + ["arabic_keys"]
        if ZWNJ in s and rng.random() < 0.5:
            s, ops = s.replace(ZWNJ, "" if rng.random() < 0.5 else " "), ops + ["zwnj"]
        if _ANY_DIGIT.search(s) and rng.random() < 0.7:
            style = rng.choice(list(_DIGIT_STYLES))
            table = {ord(c): _DIGIT_STYLES[style][int(normalize_fa(c))] for c in s if _ANY_DIGIT.match(c)}
            s, ops = s.translate(table), ops + ["digits"]
        words = s.split(" ")
        if len(words) >= 2 and rng.random() < 0.25:
            i = int(rng.integers(0, len(words) - 1))
            words[i], words[i + 1] = words[i + 1], words[i]
            s, ops = " ".join(words), ops + ["reorder"]
        words = s.split(" ")
        if len(words) >= 3 and rng.random() < 0.25:
            del words[int(rng.integers(1, len(words)))]
            s, ops = " ".join(words), ops + ["drop_word"]
        if kind == "org" and rng.random() < 0.15 and not normalize_fa(s).startswith("شرکت"):
            s, ops = "شرکت " + s, ops + ["add_prefix"]
        if rng.random() < 0.35:
            words = s.split(" ")
            long_words = [i for i, w in enumerate(words) if len(w) >= 4]
            if long_words:
                i = int(rng.choice(long_words))
                w, j = words[i], int(rng.integers(1, len(words[i]) - 1))
                words[i] = w[:j] + w[j + 1:] if rng.random() < 0.5 else w[:j] + w[j + 1] + w[j] + w[j + 2:]
                s, ops = " ".join(words), ops + ["typo"]
        if ops and s != name:
            return s, ops
    return name, ["none"]


@dataclass
class Split:
    """One half of the benchmark: a master list, queries (noisy spellings) and the exact truth."""
    master: pd.DataFrame   # columns: id, kind, name  (the clean list we link to)
    queries: pd.DataFrame  # columns: qid, text, ops, entity (master id, or -1 = not in the master list)
    truth: set[tuple[int, int]]  # (qid, master id) for the queries that do belong to the master list


def build_benchmark(n_per_split: int = 1200, n_master: int = 1000, variants_per_entity: int = 2,
                    seed: int = SEED) -> tuple[Split, Split]:
    """Shuffle the entities, cut them into dev/test halves BY ENTITY, and write noisy variants.

    In each half, `n_master` entities form the master list (2 variants each) and the remaining
    `n_per_split - n_master` entities are 'unknown' (1 variant each): they must NOT be linked.
    """
    names = load_arman_names()
    rng = np.random.default_rng(seed)
    order = rng.permutation(len(names))[: 2 * n_per_split]
    halves = []
    for h in range(2):
        chosen = [names[i] for i in order[h * n_per_split:(h + 1) * n_per_split]]
        master = pd.DataFrame({"id": range(n_master), "kind": [c[0] for c in chosen[:n_master]],
                               "name": [c[1] for c in chosen[:n_master]]})
        rows = []
        for i, (kind, name) in enumerate(chosen):
            n_var = variants_per_entity if i < n_master else 1
            for _ in range(n_var):
                text, ops = make_variant(name, kind, rng)
                rows.append({"text": text, "ops": ops, "entity": i if i < n_master else -1})
        queries = pd.DataFrame(rows).sample(frac=1.0, random_state=seed + h).reset_index(drop=True)
        queries.insert(0, "qid", range(len(queries)))
        truth = {(int(q), int(e)) for q, e in zip(queries.qid, queries.entity) if e >= 0}
        halves.append(Split(master, queries, truth))
    return halves[0], halves[1]


# ====================================================================== Abt-Buy (English products)
def load_abt_buy() -> tuple[pd.DataFrame, pd.DataFrame, set[tuple[int, int]]]:
    """Return (abt, buy, truth) where truth is a set of (abt_id, buy_id) true matches."""
    abt = pd.read_csv(dataset_file("abt-buy", "Abt.csv"), encoding="latin-1")
    buy = pd.read_csv(dataset_file("abt-buy", "Buy.csv"), encoding="latin-1")
    mapping = pd.read_csv(dataset_file("abt-buy", "abt_buy_perfectMapping.csv"))
    truth = set(zip(mapping.idAbt, mapping.idBuy))
    return abt, buy, truth


_NON_ALNUM = re.compile(r"[^a-z0-9]+")
_CODE = re.compile(r"^(?=.*\d)(?=.*[a-z])[a-z0-9]{4,}$")  # >=4 chars, letters AND digits


def normalize_name(s: str) -> str:
    """Lowercase, replace punctuation by single spaces."""
    return _NON_ALNUM.sub(" ", str(s).lower()).strip()


def model_codes(s: str) -> set[str]:
    """Tokens that look like model numbers (mixed letters+digits), e.g. 'pslx350h'."""
    # also glue 'ln-52a650' style codes: remove dashes inside tokens before splitting
    tokens = re.sub(r"(?<=[a-z0-9])-(?=[a-z0-9])", "", str(s).lower())
    return {t for t in _NON_ALNUM.split(tokens) if _CODE.match(t)}


def _pairs_in_clusters(labels) -> int:
    counts = pd.Series(labels).value_counts().to_numpy()
    return int((counts * (counts - 1) // 2).sum())


def cluster_pair_metrics(pred_label, true_label) -> tuple[float, float, float]:
    """Pairwise precision/recall/F1 of a clustering: count record pairs that share a cluster."""
    both = pd.Series(list(zip(pred_label, true_label)))
    tp = _pairs_in_clusters(both)
    pred_pairs, true_pairs = _pairs_in_clusters(pred_label), _pairs_in_clusters(true_label)
    p = tp / pred_pairs if pred_pairs else 0.0  # all singletons: no predicted pair at all
    r = tp / true_pairs if true_pairs else 0.0
    return p, r, (2 * p * r / (p + r) if p + r else 0.0)
```

<a id="linking"></a>

<div dir="rtl">

## 4. گام دوم: وصل کردن query به فهرست master

</div>

<div dir="rtl">

برای هر query، شباهتش را با همه‌ی 1000 اسم master می‌سنجیم و بهترین را نگه می‌داریم. اگر امتیاز بهترین از یک **threshold** (آستانه) کمتر بود، query را «ناشناخته» می‌گوییم و به هیچ اسمی وصل نمی‌کنیم. مثل [فصل 2](02-text-classification.md#threshold-abstain)، threshold را روی dev انتخاب می‌کنیم و فقط یک بار روی test گزارش می‌دهیم.

</div>

![مسیر وصل کردن اسم‌ها و خطر زنجیره در خوشه‌بندی](figures/ch03_pipeline.svg)

<div dir="rtl">

شش scorer را با دو حالت مقایسه می‌کنیم: روی متن خام و روی متن normalize‌شده. دو شاخص بیشتر هم می‌گیریم: recall به تفکیک نوع نویز (کدام آسیب سخت‌تر است) و تعداد query ناشناخته‌ای که اشتباهاً وصل شد.

</div>

<div dir="rtl">

> **یادآوری: threshold و «ناشناخته» در این فصل**
>
> **چیست؟** برای هر query بهترین master را پیدا می‌کنیم. threshold کم‌ترین امتیازی است که برای وصل‌کردن لازم است. زیر آن، query «ناشناخته» می‌ماند.
>
> **چرا اینجا؟** در benchmark، 200 query از 2200 تا اصلاً در فهرست نیستند. بدون threshold، هر کدام به نزدیک‌ترین اسم وصل می‌شود و خطای FP می‌سازد.
>
> **چطور؟** `predicted_pairs(sim, threshold)` (کدش چند خط پایین‌تر است) فقط جفت‌هایی را نگه می‌دارد که `score >= threshold`. برای هر scorer، threshold روی dev با بیشترین F1 انتخاب می‌شود: برای `token_sort_ratio` روی متن normalize‌شده برابر 71 با dev-F1 برابر 0.962. با همین عدد روی test، 46 از 200 query ناشناخته (23 درصد) اشتباهاً وصل شد. بالا بردن threshold این عدد را کم می‌کند، ولی recall را هم پایین می‌آورد.
>
> **دام:** thresholdهای دو scorer را می‌شود با هم مقایسه کرد. نه، 71 برای `token_sort_ratio` و 17 برای cosine روی TF-IDF هرکدام فقط در مقیاس خودشان معنی دارند.
>
> **خودآزمایی:** با افزایش threshold، precision و recall معمولاً چه می‌شوند؟
>
> برای جزئیات بیشتر: [فصل 1، threshold](01-stats-ml-fundamentals.md#roc-pr) و [فصل 2، threshold و abstain](02-text-classification.md#threshold-abstain)

</div>

<details>
<summary dir="rtl">جواب</summary>

<div dir="rtl">

precision معمولاً بالا می‌رود، چون فقط جفت‌های مطمئن می‌مانند. recall معمولاً پایین می‌آید، چون بعضی جفت‌های درست امتیاز کمتری دارند و کنار گذاشته می‌شوند.

</div>

</details>

<div dir="rtl">

چند نکته برای خواندن کد:

- `process.cdist(q, m, scorer=...)` جدولی (ماتریس) می‌سازد با یک سطر برای هر query و یک ستون برای هر اسم master. هر خانه امتیاز آن جفت است. `workers=-1` یعنی از همه‌ی هسته‌های پردازنده استفاده کن.
- `argmax(axis=1)` در هر سطر شماره‌ی بزرگ‌ترین امتیاز، یعنی بهترین master، را می‌دهد.
- `jaccard_char3` همان Jaccard بخش 2 است که برای سرعت با ضرب ماتریسی `A @ B.T` حساب می‌شود: اگر برای سه تکه رشته‌ی اول `[1, 1, 1]` و دومی `[0, 1, 1]` باشد، ضرب خانه‌به‌خانه و جمعشان می‌شود `1×0 + 1×1 + 1×1 = 2` (تعداد 3-gramهای مشترک)؛ `A @ B.T` همین کار را یک‌جا برای همه‌ی جفت‌ها انجام می‌دهد.
- `sublinear_tf=True` فقط تکرارهای زیاد یک n-gram را کم‌اثرتر می‌کند.
- دلیل اینکه هر scorer ابتدا روی dev threshold می‌گیرد، در [فصل 2](02-text-classification.md#threshold-abstain) آمده است.

</div>

```python
"""Chapter 03 / part B: link noisy Persian names to a master list; scorers x normalization, dev -> test."""
from collections import Counter

import numpy as np
from rapidfuzz import fuzz, process
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer

from ch03_common import build_benchmark, normalize_fa, pair_metrics

dev, test = build_benchmark()
for name, sp in (("dev", dev), ("test", test)):
    print(f"{name}: master list {len(sp.master)} names, {len(sp.queries)} queries "
          f"({int((sp.queries.entity < 0).sum())} of them are NOT in the list), {len(sp.truth)} true pairs")
print("how the queries were damaged (test):",
      dict(Counter(o for ops in test.queries.ops for o in ops).most_common()))
print("\nexample master name and two of its variants:")
e = int(test.queries.entity[test.queries.entity >= 0].iloc[0])
print("  master :", test.master.name[e])
for text, ops in zip(test.queries.text[test.queries.entity == e], test.queries.ops[test.queries.entity == e]):
    print("  variant:", text, ops)


def similarity_matrices(split, normalize: bool) -> dict[str, np.ndarray]:
    """For every scorer: a (queries x master) matrix with scores scaled to 0..100."""
    prep = normalize_fa if normalize else (lambda s: s)
    q = [prep(t) for t in split.queries.text]
    m = [prep(t) for t in split.master.name]
    sims = {}
    for name, scorer in [("ratio", fuzz.ratio), ("token_sort_ratio", fuzz.token_sort_ratio),
                         ("token_set_ratio", fuzz.token_set_ratio), ("WRatio", fuzz.WRatio)]:
        sims[name] = process.cdist(q, m, scorer=scorer, workers=-1).astype(float)
    cv = CountVectorizer(analyzer="char_wb", ngram_range=(3, 3), binary=True).fit(q + m)
    A, B = cv.transform(q), cv.transform(m)
    inter = (A @ B.T).toarray()
    union = np.asarray(A.sum(axis=1)) + np.asarray(B.sum(axis=1)).T - inter
    sims["jaccard_char3"] = np.where(union > 0, 100 * inter / np.maximum(union, 1), 0.0)
    tfidf = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True).fit(q + m)  # no labels used
    sims["tfidf_char_cosine"] = 100 * (tfidf.transform(q) @ tfidf.transform(m).T).toarray()
    return sims


def predicted_pairs(sim: np.ndarray, threshold: float) -> set[tuple[int, int]]:
    """Each query is linked to its best master name, but only if the score reaches the threshold."""
    best, score = sim.argmax(axis=1), sim.max(axis=1)
    return {(int(q), int(best[q])) for q in np.flatnonzero(score >= threshold)}


results = {}
print("\nscorer             text        thr(dev)  dev-F1 | test: precision recall     F1")
for normalize in (False, True):
    sims_dev, sims_test = similarity_matrices(dev, normalize), similarity_matrices(test, normalize)
    for name in sims_dev:
        best_t = max(range(5, 101), key=lambda t: pair_metrics(predicted_pairs(sims_dev[name], t), dev.truth)[2])
        dev_f1 = pair_metrics(predicted_pairs(sims_dev[name], best_t), dev.truth)[2]
        p, r, f = pair_metrics(predicted_pairs(sims_test[name], best_t), test.truth)
        label = "normalized" if normalize else "raw"
        print(f"{name:18s} {label:10s} {best_t:8d} {dev_f1:7.3f} |       {p:9.3f} {r:6.3f} {f:6.3f}")
        results[(name, normalize)] = (dev_f1, best_t, sims_test[name])

# Error analysis for the configuration that was best on DEV (not on test).
(name, normalize), (_, thr, sim) = max(results.items(), key=lambda kv: kv[1][0])
pred = predicted_pairs(sim, thr)
print(f"\nbest on dev: {name}, normalized={normalize}, threshold={thr}")
print("recall by damage type (test):")
for op in ["arabic_keys", "zwnj", "digits", "reorder", "drop_word", "add_prefix", "typo"]:
    qs = [q for q, ops in zip(test.queries.qid, test.queries.ops) if op in ops and q in {a for a, _ in test.truth}]
    hit = sum((q, e) in pred for q, e in test.truth if q in set(qs))
    print(f"  {op:12s} n={len(qs):4d}  recall={hit / len(qs):.3f}")
unknown = set(test.queries.qid[test.queries.entity < 0])
print(f"unknown queries wrongly linked: {sum(q in unknown for q, _ in pred)} of {len(unknown)}")

wrong = [(q, e) for q, e in sorted(pred) if q not in unknown and (q, e) not in test.truth]
print(f"\nwrong links: {len(wrong)}; three of them:")
for q, e in wrong[:3]:
    print("  query :", test.queries.text[q])
    print("  linked:", test.master.name[e], "| should be:", test.master.name[int(test.queries.entity[q])])
```

```bash
uv run python code/ch03_b_persian_benchmark.py
```

```text
dev: master list 1000 names, 2200 queries (200 of them are NOT in the list), 2000 true pairs
test: master list 1000 names, 2200 queries (200 of them are NOT in the list), 2000 true pairs
how the queries were damaged (test): {'typo': 1140, 'arabic_keys': 988, 'reorder': 552, 'drop_word': 225, 'zwnj': 149, 'add_prefix': 149, 'digits': 10}

example master name and two of its variants:
  master : جبهه دمکراتیک
  variant: دمکراتیک جبهه ['reorder']
  variant: دمكراتيك جبهه ['arabic_keys', 'reorder']

scorer             text        thr(dev)  dev-F1 | test: precision recall     F1
ratio              raw              65   0.852 |           0.912  0.779  0.840
token_sort_ratio   raw              60   0.938 |           0.918  0.944  0.931
token_set_ratio    raw              60   0.862 |           0.865  0.901  0.883
WRatio             raw              61   0.788 |           0.757  0.818  0.787
jaccard_char3      raw              13   0.865 |           0.852  0.879  0.865
tfidf_char_cosine  raw               6   0.805 |           0.788  0.834  0.810
ratio              normalized       67   0.874 |           0.923  0.811  0.863
token_sort_ratio   normalized       71   0.962 |           0.958  0.950  0.954
token_set_ratio    normalized       74   0.868 |           0.876  0.880  0.878
WRatio             normalized       78   0.890 |           0.870  0.906  0.888
jaccard_char3      normalized       16   0.907 |           0.874  0.926  0.899
tfidf_char_cosine  normalized       17   0.868 |           0.865  0.881  0.873

best on dev: token_sort_ratio, normalized=True, threshold=71
recall by damage type (test):
  arabic_keys  n= 907  recall=0.960
  zwnj         n= 136  recall=0.846
  digits       n=   7  recall=1.000
  reorder      n= 501  recall=0.978
  drop_word    n= 202  recall=0.837
  add_prefix   n= 138  recall=0.775
  typo         n=1041  recall=0.939
unknown queries wrongly linked: 46 of 200

wrong links: 37; three of them:
  query : نرويژ
  linked: نروژ | should be: نروژی
  query : روزناه تايمز چاپ
  linked: روزنامه تایمز ، چاپ لندن | should be: روزنامه تایمز چاپ انگلیس
  query : سزمان آب منطقهاي
  linked: سازمان منطقه آزاد کیش | should be: سازمان آب منطقه‌ای فارس
```

<div dir="rtl">

### خواندن نتیجه

- **ستون‌ها:** `thr(dev)` بهترین threshold روی dev و `dev-F1` F1 همان‌جاست. سه ستون آخر precision، recall و F1 روی test با همان threshold است.
- **thresholdها را با هم مقایسه نکن.** threshold فقط داخل یک scorer معنی دارد، چون مقیاس scorerها فرق دارد. مثلاً 71 برای `token_sort_ratio` ولی 17 برای cosine روی TF-IDF که امتیازهایش به‌طور طبیعی کوچک‌اند.
- اگر عددهای تو کمی فرق کرد (نسخه‌ی کتابخانه) نگران نباش. مهم رتبه‌ی کلی روش‌هاست، نه رقم سوم اعشار.
- **normalization:** برای پنج scorer از شش‌تا بهتر شد. `WRatio` از F1 برابر 0.787 به 0.888 رسید، `tfidf_char_cosine` از 0.810 به 0.873، `jaccard_char3` از 0.865 به 0.899، و `ratio` و `token_sort_ratio` هرکدام حدود 0.023 بهتر شدند. فقط `token_set_ratio` تقریباً ثابت ماند (0.883 در برابر 0.878). چون حدود 45 درصد queryها با کیبورد عربی نوشته شده‌اند، این نتیجه انتظار می‌رود.
- **بهترین روش روی dev:** `token_sort_ratio` روی متن normalize‌شده با threshold برابر 71. روی test: precision برابر 0.958، recall برابر 0.950 و F1 برابر 0.954. این روش را فقط با dev انتخاب کردیم، نه با test.
- **چرا فقط dev انتخاب می‌کند (مقایسه‌ی چندگانه):** ما 12 ترکیب (شش scorer در دو حالت متن) را روی همان داده سنجیدیم. هر وقت بهترینِ چند گزینه را روی همان مجموعه انتخاب کنی، نمره‌ی برنده کمی خوش‌بینانه است، چون بخشی از برتری‌اش شانس است. برای همین هم روش (scorer و حالت متن) و هم threshold را روی dev انتخاب کردیم و test را برای گزارش نهایی نگه داشتیم. کد همین کار را می‌کند: `best_t` و «بهترین روی dev» فقط از `dev-F1` می‌آیند. نشانه‌اش همین جدول است: برنده روی dev برابر 0.962 بود و روی test 0.954 شد. ستون test برای همه‌ی ردیف‌ها چاپ شده تا ببینی، ولی اگر برنده را از روی ستون test انتخاب می‌کردی، test را «سوزانده» بودی. حتی test هم فقط یک نمونه از داده است؛ فاصله‌ی چند صدم بین دو scorer (مثلاً 0.878 و 0.873) را نشانه‌ی برتری واقعی نگیر.
- **چرا token sort برنده شد؟** چون در این benchmark حدود یک‌چهارم queryها ترتیب کلمه‌هایشان عوض شده (552 از 2200) و token sort دقیقاً همین را حل می‌کند. روش‌های char n-gram با ترکیب نویز دیگری (مثلاً غلط تایپی زیاد و ترتیب ثابت) ممکن است برنده شوند. در Abt-Buy (بخش 6) cosine روی TF-IDF برنده است. **scorer جادویی وجود ندارد؛ روی داده‌ی خودت بسنج.**
- **نویز سخت:** پایین‌ترین recall مربوط به `add_prefix` است (0.775، یعنی وقتی «شرکت» به اول نام اضافه شده؛ کلمه‌ی اضافه طول رشته را زیاد می‌کند و امتیاز را پایین می‌آورد)، بعد `drop_word` (0.837) و `zwnj` (0.846). `reorder` راحت‌تر است (0.978) و کیبورد عربی هم، چون normalize شده (0.960). تمرین 1 همین ضعف `add_prefix` را امتحان می‌کند. تعداد نمونه‌ی `digits` فقط 7 است، پس recall برابر 1.000 آن را جدی نگیر.
- **ناشناخته‌ها:** 46 query از 200 query ناشناخته (23 درصد) اشتباهاً به یک اسم وصل شد. این همان «هر چیزی را به نزدیک‌ترین اسم وصل کن» است. با بالا بردن threshold این عدد کم می‌شود ولی recall هم می‌افتد؛ انتخاب با هزینه‌ی خطای شماست.
- **خطاهای نمونه:** در نمونه‌ها می‌بینی که بعضی خطاها «ابهام واقعی» هستند. مثلاً «نرويژ» به «نروژ» وصل شد، در حالی که truth «نروژی» بود؛ هر دو در فهرست master هستند و فقط یک حرف فرق دارند. فهرست master هم‌نام‌های نزدیک دارد و هیچ scorer نمی‌تواند این را کاملاً حل کند. راه‌حل این‌گونه موردها آدم است: جفت‌های مرزی (امتیاز نزدیک به threshold) را به review انسانی بسپار.

</div>

<a id="dedupe-clustering"></a>

<div dir="rtl">

## 5. گام سوم: dedupe یک ستون کثیف (خوشه‌بندی)

</div>

<div dir="rtl">

حالا فرض کن فهرست master نداریم و فقط یک ستون با 2200 اسم کثیف داریم. می‌خواهیم اسم‌هایی که یک entity هستند در یک **[cluster](12-glossary.md#term-clustering)** (خوشه) قرار بگیرند. دو الگوریتم ساده:

1. **[connected components](12-glossary.md#term-connected-components):** هر دو رکوردی که شباهتشان از آستانه بیشتر است به هم وصل می‌شوند و هر گروه به‌هم‌پیوسته (مثل زنجیره‌ی دوستی: اگر A شبیه B و B شبیه C باشد، هر سه با هم) یک خوشه می‌شود. سریع و ساده است، ولی خطر **chaining** (چسبیدن زنجیره‌ای) دارد: حتی اگر A و C اصلاً شبیه هم نباشند، از طریق B به هم می‌چسبند. مثلاً «شرکت نفت ایران» شبیه «شرکت نفت و گاز ایران» است و آن هم شبیه «شرکت گاز ایران». پس هر سه می‌توانند یک خوشه شوند، در حالی که نفت و گاز دو شرکت متفاوت‌اند.
2. **average linkage** (`AgglomerativeClustering`): ابتدا هر رکورد یک خوشه‌ی تک‌نفره است؛ سپس در هر مرحله دو خوشه‌ای را که میانگین فاصله‌ی همه‌ی اعضایشان از همه کمتر است یکی می‌کند، تا وقتی دیگر هیچ دو خوشه‌ای به‌اندازه‌ی کافی نزدیک نباشند. پس برای ادغام لازم است همه‌ی اعضا به‌طور متوسط به هم شبیه باشند، نه فقط دو عضو. در [scikit-learn](12-glossary.md#term-scikit-learn) فعلی پارامتر `metric="precomputed"` است (اسم قدیمی `affinity` در نسخه‌های جدید وجود ندارد).

**همان مثال زنجیره، با عدد.** سه نام و شباهت `ratio` (با RapidFuzz حساب شده) بین هر جفت:

</div>

```text
1 = "شرکت نفت ایران"   2 = "شرکت نفت و گاز ایران"   3 = "شرکت گاز ایران"

sim(1, 2) = 82.4      sim(2, 3) = 82.4      sim(1, 3) = 78.6      threshold = 82

connected components: edges 1-2 and 2-3 pass 82  ->  1, 2, 3 are ONE cluster (3 is wrongly glued to 1)

average linkage:
  step 1: merge the closest pair (1, 2), similarity 82.4 >= 82   (the pair (2, 3) is tied at 82.4; merging it first gives {2, 3} and {1}: a pair and a singleton either way)
  step 2: similarity of {1,2} to 3 = (sim(1,3) + sim(2,3)) / 2 = (78.6 + 82.4) / 2 = 80.5 < 82  -> stop
  result: {1, 2} and {3}
```

![مقایسه‌ی connected components (زنجیره‌سازی) با average linkage روی سه نام شرکت](figures/ch03_chaining_vs_average.svg)

<div dir="rtl">

یعنی connected components فقط به «یک یال» نگاه می‌کند و average linkage به شباهت متوسط با همه‌ی اعضا. **کاربرد واقعی:** connected components وقتی threshold بالاست و خوشه‌ها کوچک‌اند (سریع و برای میلیون‌ها رکورد قابل اجراست)؛ average linkage وقتی کیفیت مهم است و تعداد رکوردها در حد چند هزار است، چون ماتریس فاصله‌ی کامل می‌خواهد (n در n). **دام:** هر دو به threshold حساس‌اند؛ آن را روی dev انتخاب کن، و هیچ‌کدام نمی‌توانند «نفت» و «گاز» را از هم تشخیص دهند، مگر اینکه خودِ معیار شباهت این تفاوت را نشان دهد (بخش 6.3 قانون veto را برای همین کار نشان می‌دهد).

ارزیابی خوشه‌ها هم با جفت‌هاست. همه‌ی جفت رکوردهایی را که در یک خوشه‌اند می‌شماریم: خوشه‌ای با 3 عضو 3 جفت دارد و خوشه‌ای با 4 عضو 6 جفت. این جفت‌ها را با جفت‌هایی که واقعاً یک entity هستند مقایسه می‌کنیم.

مثال: پنج رکورد داریم. در truth رکوردهای 1 و 2 و 3 یک entity و رکوردهای 4 و 5 entity دیگری‌اند. الگوریتم رکوردهای 1 تا 4 را در یک خوشه گذاشته و 5 را جدا:

</div>

```text
true pairs      : (1,2) (1,3) (2,3) (4,5)                         = 4 pairs
predicted pairs : cluster {1,2,3,4} = 6 pairs ; cluster {5} = 0   = 6 pairs
correct among predicted : (1,2) (1,3) (2,3)                       = 3

precision = 3 / 6 = 0.50
recall    = 3 / 4 = 0.75
F1        = 2 * 0.5 * 0.75 / (0.5 + 0.75) = 0.60
```

<div dir="rtl">

دقت کن که یک رکورد اشتباهی (4 در خوشه‌ی بد) precision را به 0.50 رساند، چون خوشه‌ی بزرگ جفت‌های زیادی می‌سازد. خوشه‌ی بزرگ و اشتباه گران‌تر از چند خوشه‌ی کوچک و ناقص است.

بعد از خوشه‌بندی، اسم canonical هر خوشه را **[medoid](12-glossary.md#term-medoid)** می‌گیریم: عضوی که میانگین شباهتش با بقیه‌ی اعضا بیشترین است. threshold را باز هم روی dev انتخاب می‌کنیم.

چند نکته برای خواندن کد:

- شباهت `s` را با `1 - s` به **فاصله** تبدیل می‌کنیم. پس «شباهت دست‌کم `t`» همان «فاصله حداکثر `1 - t`» است (`distance_threshold=1 - t`).
- `connected_components(...)[1]` عضو شماره‌ی 1 خروجی را می‌گیرد، یعنی برچسب خوشه‌ی هر رکورد.
- `np.where(condition, a, b)` جایی که شرط درست است `a` و جای دیگر `b` را می‌گذارد.
- `np.clip(1 - sim, 0, None)` فاصله‌های منفی‌شده به‌خاطر خطای گرد کردن اعشار را صفر می‌کند.
- `np.fill_diagonal(dist, 0)` فاصله‌ی هر رکورد با خودش را دقیقاً 0 می‌گذارد.
- `np.ix_(idx, idx)` در چاپ نمونه‌خوشه‌ها، از ماتریس شباهت فقط سطرها و ستون‌های اعضای همان خوشه را جدا می‌کند.

</div>

```python
"""Chapter 03 / part C: dedupe a messy Persian name column: cluster the variants, pick a canonical name."""
import numpy as np
import pandas as pd
from rapidfuzz import fuzz, process
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from sklearn.cluster import AgglomerativeClustering
from sklearn.feature_extraction.text import TfidfVectorizer

from ch03_common import build_benchmark, cluster_pair_metrics, normalize_fa

dev, test = build_benchmark()


def records_of(split):
    """All query strings of a split are the 'column to dedupe'. Unknown names are singletons."""
    q = split.queries
    label = np.where(q.entity >= 0, q.entity, 10_000 + q.qid)  # a unique id per unknown name
    return q.text.tolist(), label


def similarity(texts, kind: str, normalize: bool) -> np.ndarray:
    prep = [normalize_fa(t) if normalize else t for t in texts]
    if kind == "tfidf_cosine":
        X = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True).fit_transform(prep)
        return (X @ X.T).toarray()
    return process.cdist(prep, prep, scorer=fuzz.token_sort_ratio, workers=-1).astype(float) / 100


def cluster(sim, t, method):
    if method == "components":
        return connected_components(coo_matrix(sim >= t), directed=False)[1]
    dist = np.clip(1 - sim, 0, None)
    np.fill_diagonal(dist, 0)
    return AgglomerativeClustering(n_clusters=None, metric="precomputed", linkage="average",
                                   distance_threshold=1 - t).fit(dist).labels_


texts_dev, true_dev = records_of(dev)
texts_test, true_test = records_of(test)
print(f"test: {len(texts_test)} strings, {len(set(true_test))} real entities")

print("\nsimilarity    text        method      thr(dev) dev-F1 | test: precision recall     F1  clusters")
best_overall = None
for kind in ("tfidf_cosine", "token_sort"):
    for normalize in (False, True):
        sim_dev, sim_test = similarity(texts_dev, kind, normalize), similarity(texts_test, kind, normalize)
        for method in ("components", "average"):
            grid = np.round(np.arange(0.3, 0.96, 0.05), 2)
            scored = [(cluster_pair_metrics(cluster(sim_dev, t, method), true_dev)[2], t) for t in grid]
            dev_f1, t = max(scored)
            lab = cluster(sim_test, t, method)
            p, r, f = cluster_pair_metrics(lab, true_test)
            print(f"{kind:13s} {'normalized' if normalize else 'raw':10s}  {method:10s} {t:7.2f} {dev_f1:6.3f} |"
                  f"       {p:9.3f} {r:6.3f} {f:6.3f} {len(set(lab)):9d}")
            if method == "average" and normalize and (best_overall is None or dev_f1 > best_overall[0]):
                best_overall = (dev_f1, kind, t, lab)

# Canonical name of a cluster = its medoid: the member most similar (on average) to all the others.
_, kind, t, labels = best_overall
sim = similarity(texts_test, kind, True)
df = pd.DataFrame({"text": texts_test, "cluster": labels})
print(f"\nclusters from '{kind}' (average linkage, threshold {t}); three clusters with 3+ members:")
shown = 0
for cid, grp in df.groupby("cluster"):
    if len(grp) >= 3 and shown < 3:
        idx = grp.index.to_numpy()
        medoid = idx[sim[np.ix_(idx, idx)].mean(axis=1).argmax()]
        print(f"  canonical = {df.text[medoid]}")
        for text in grp.text:
            print("      -", text)
        shown += 1
```

```bash
uv run python code/ch03_c_persian_dedupe.py
```

```text
test: 2200 strings, 1200 real entities

similarity    text        method      thr(dev) dev-F1 | test: precision recall     F1  clusters
tfidf_cosine  raw         components    0.60  0.445 |           0.518  0.373  0.434      1703
tfidf_cosine  raw         average       0.55  0.516 |           0.637  0.400  0.491      1678
tfidf_cosine  normalized  components    0.65  0.529 |           0.564  0.488  0.523      1590
tfidf_cosine  normalized  average       0.55  0.599 |           0.622  0.578  0.599      1473
token_sort    raw         components    0.80  0.697 |           0.784  0.636  0.702      1501
token_sort    raw         average       0.75  0.749 |           0.822  0.684  0.747      1439
token_sort    normalized  components    0.80  0.763 |           0.710  0.809  0.756      1306
token_sort    normalized  average       0.75  0.808 |           0.784  0.837  0.809      1274

clusters from 'token_sort' (average linkage, threshold 0.75); three clusters with 3+ members:
  canonical = تيم پاكستان
      - تیم خارسان
      - تيم پاكستان
      - پاكستان تيم
      - تيم خوزستان
      - خراسان تيم
  canonical = سالن مجمعوه ورزشي آزادي تهران
      - درياچه مجموعه ورزشي آزادي تهران
      - سالن والیبال مجموعه آزادی ورزشی تهران
      - درایچه ورزشی آزادی تهران
      - سالن مجمعوه ورزشي آزادي تهران
  canonical = اجلاس ملجس خبرگان
      - اجلاس خبگران
      - اجلاس ملجس خبرگان
      - اجلاس خبرگان ربری
```

<div dir="rtl">

### خواندن نتیجه

- بهترین ترکیب (انتخاب‌شده روی dev): شباهت `token_sort`، متن normalize‌شده و average linkage با threshold برابر 0.75. روی test: precision برابر 0.784، recall برابر 0.837 و F1 برابر 0.809، با 1274 خوشه در برابر 1200 entity واقعی.
- normalization باز هم مهم است: با همین روش F1 از 0.747 (متن خام) به 0.809 رسید. cosine روی TF-IDF در این benchmark ضعیف‌تر است (بهترین F1 برابر 0.599).
- connected components همیشه بدتر از average linkage بود (مثلاً 0.756 در برابر 0.809 برای token sort روی متن normalize‌شده). دلیلش chaining است: در components یک جفت شبیه به‌تنهایی کافی است تا دو خوشه یکی شوند، ولی average linkage میانگین همه‌ی جفت‌ها را در نظر می‌گیرد. البته average linkage هم بی‌خطا نیست: در نمونه‌های چاپ‌شده خوشه‌ی اول املاهای «تیم پاکستان»، «تیم خراسان» و «تیم خوزستان» را با هم قاطی کرده است. این نام‌ها فقط چند حرف با هم فرق دارند ولی سه entity جدا هستند.
- **canonical:** medoid همیشه اسم درست نیست. در خوشه‌ی سوم medoid برابر «اجلاس ملجس خبرگان» شد که احتمالاً غلط تایپی «مجلس» است، چون medoid فقط یکی از اعضای خوشه است. وقتی فهرست master داریم، canonical باید از همان فهرست باشد. وقتی نداریم، می‌توان رایج‌ترین املای normalize‌شده را برگزید یا medoid را به آدم نشان داد.
- در عمل: فقط خوشه‌هایی را خودکار merge کن که اطمینانشان بالاست و بقیه را به review انسانی بده.

</div>

<a id="sec-6"></a>

<div dir="rtl">

## 6. مثال واقعی انگلیسی: Abt-Buy

</div>

<div dir="rtl">

`Abt-Buy` دو فهرست محصول از دو فروشگاه است (1081 و 1092 ردیف) با 1097 جفت درست که آدم‌ها علامت زده‌اند. هر ردیف ستون‌های `id`، `name`، `description` و `price` دارد و ما فقط از `name` استفاده می‌کنیم (جز تمرین 2). نام‌ها طولانی‌اند («Sony PS-LX350H Belt-Drive Turntable») و کد مدل دارند. تابع `normalize_name` در فایل مشترک حروف را کوچک می‌کند و علائم را با فاصله عوض می‌کند. این مجموعه‌ی واقعی نشان می‌دهد نتیجه‌های بخش‌های قبل چقدر به benchmark ساختگی وابسته بودند.

</div>

<div dir="rtl">

### 6.1. هر محصول Abt را به بهترین Buy وصل کن

</div>

<div dir="rtl">

روش brute force (مقایسه‌ی همه‌به‌همه): برای هر ردیف Abt شباهتش را با همه‌ی ردیف‌های Buy می‌سنجیم و بهترین را می‌گیریم، به شرطی که امتیازش از threshold بالاتر باشد. تعداد جفت‌ها:

</div>

```text
1081 * 1092 = 1,180,452   (about 1.2 million)
```

<div dir="rtl">

`process.cdist` این ماتریس را سریع و موازی (با `workers=-1`) می‌سازد. ردیف‌های Abt را به دو نیمه‌ی dev و test تقسیم می‌کنیم و threshold را روی dev انتخاب می‌کنیم (همان منطق بخش 3 و 4: dev برای انتخاب، test برای گزارش).

</div>

```python
"""Chapter 03 / part D: match every Abt product to its best Buy product, compare scorers."""
import time

import numpy as np
from rapidfuzz import fuzz, process
from sklearn.feature_extraction.text import TfidfVectorizer

from ch03_common import SEED, load_abt_buy, normalize_name, pair_metrics

abt, buy, truth = load_abt_buy()
print(f"Abt: {len(abt)} rows, Buy: {len(buy)} rows, true matching pairs: {len(truth)}")
abt["n"] = abt.name.map(normalize_name)
buy["n"] = buy.name.map(normalize_name)

# Split Abt rows in two halves: pick the threshold on 'dev', report on 'test'.
rng = np.random.default_rng(SEED)
is_dev = rng.random(len(abt)) < 0.5

# --- similarity matrices (rows = Abt, columns = Buy), all scaled to 0..100
sims = {}
for name, scorer in [("ratio", fuzz.ratio), ("token_sort_ratio", fuzz.token_sort_ratio),
                     ("token_set_ratio", fuzz.token_set_ratio), ("WRatio", fuzz.WRatio)]:
    t0 = time.perf_counter()
    sims[name] = process.cdist(abt.n.tolist(), buy.n.tolist(), scorer=scorer, workers=-1)
    print(f"cdist {name:17s} {len(abt)}x{len(buy)} in {time.perf_counter() - t0:.2f}s")

tfidf = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True)
tfidf.fit(abt.n.tolist() + buy.n.tolist())  # unsupervised: no labels used
sims["tfidf_char_cosine"] = 100 * (tfidf.transform(abt.n) @ tfidf.transform(buy.n).T).toarray()

abt_ids, buy_ids = abt.id.to_numpy(), buy.id.to_numpy()


def predict(sim: np.ndarray, rows: np.ndarray, threshold: float) -> set[tuple[int, int]]:
    """For each selected Abt row keep its best Buy candidate if the score >= threshold."""
    best = sim.argmax(axis=1)
    best_score = sim.max(axis=1)
    return {(int(abt_ids[i]), int(buy_ids[best[i]])) for i in np.where(rows)[0] if best_score[i] >= threshold}


def truth_for(rows: np.ndarray) -> set[tuple[int, int]]:
    keep = set(abt_ids[rows].tolist())
    return {p for p in truth if p[0] in keep}


print("\nscorer               thr(dev)  dev-F1  | test: precision recall   F1")
for name, sim in sims.items():
    dev_truth = truth_for(is_dev)
    grid = range(30, 100, 2)
    best_t = max(grid, key=lambda t: pair_metrics(predict(sim, is_dev, t), dev_truth)[2])
    dev_f1 = pair_metrics(predict(sim, is_dev, best_t), dev_truth)[2]
    p, r, f = pair_metrics(predict(sim, ~is_dev, best_t), truth_for(~is_dev))
    print(f"{name:20s} {best_t:8d}  {dev_f1:6.3f}  |       {p:9.3f} {r:6.3f} {f:6.3f}")
```

```bash
uv run python code/ch03_d_abtbuy_scorers.py
```

```text
Abt: 1081 rows, Buy: 1092 rows, true matching pairs: 1097
cdist ratio             1081x1092 in 0.02s
cdist token_sort_ratio  1081x1092 in 0.11s
cdist token_set_ratio   1081x1092 in 0.78s
cdist WRatio            1081x1092 in 1.80s

scorer               thr(dev)  dev-F1  | test: precision recall   F1
ratio                      50   0.579  |           0.558  0.537  0.547
token_sort_ratio           54   0.620  |           0.622  0.594  0.608
token_set_ratio            52   0.688  |           0.677  0.669  0.673
WRatio                     86   0.352  |           0.820  0.167  0.278
tfidf_char_cosine          32   0.855  |           0.832  0.809  0.820
```

<div dir="rtl">

- مقایسه‌ی 1.2 میلیون جفت با `cdist` در چند ثانیه انجام شد. برای این اندازه‌ی داده blocking لازم نیست، ولی برای میلیون‌ها رکورد لازم می‌شود (بخش بعد). زمان‌ها روی ماشین تو فرق می‌کند.
- بهترین روش **cosine روی TF-IDF char n-gram** است: روی test، precision برابر 0.832، recall برابر 0.809 و F1 برابر 0.820. بعد از آن `token_set_ratio` (0.673)، `token_sort_ratio` (0.608) و `ratio` (0.547). یعنی در داده‌ی واقعی، رتبه‌ی روش‌ها با benchmark فارسی ما فرق دارد. یک نکته درباره‌ی نشت: `TfidfVectorizer` اینجا روی نام همه‌ی رکوردهای Abt و Buy `fit` می‌شود، یعنی کمیابی تکه‌ها از رکوردهای test هم می‌آید. این نشت برچسب نیست (هیچ جفت درستی دیده نمی‌شود) و در کاربرد واقعی هم کل جدول را داریم؛ فقط threshold را باید روی dev انتخاب کرد، که همین کار را می‌کنیم. در benchmark فارسی (`ch03_b`) هم vectorizer جدا برای dev و جدا برای test روی queryها و master همان بخش fit می‌شود.
- `WRatio` اینجا بد عمل کرد (F1 برابر 0.278). علتش را اندازه گرفتیم: **تساوی**. وقتی یک نام دست‌کم 1.5 برابر بلندتر از دیگری است، `WRatio` حالت partial را به کار می‌برد. در این حالت کافی است یک کلمه، معمولاً نام برند، مشترک باشد تا امتیاز دقیقاً `100 × 0.95 × 0.9 = 85.5` شود. مثلاً «sony turntable pslx350h» با هر نام بلندی که «sony» دارد همین 85.5 را می‌گیرد. در 818 محصول از 1081 محصول Abt بالاترین امتیاز همین 85.5 است و به‌طور میانگین حدود 66 محصول Buy با هم مساوی‌اند. `argmax` از بین آن‌ها اولی را برمی‌دارد، که تقریباً تصادفی است. نتیجه: انتخاب اول `WRatio` فقط برای 21٪ محصولات درست است، در حالی که برای `token_set_ratio` این عدد 69٪ است. درس: اگر یک معیار به خیلی از نامزدها امتیاز یکسان بدهد، نمی‌تواند بهترین را جدا کند.
- recall هم نمی‌تواند دقیقاً 1 شود: 1097 جفت درست برای 1081 ردیف Abt داریم، پس بعضی ردیف‌های Abt با بیش از یک Buy جفت‌اند و روش «بهترین یک کاندید» نمی‌تواند همه را بگیرد.

</div>

<a id="blocking"></a>

<div dir="rtl">

### 6.2. blocking و کد مدل

</div>

<div dir="rtl">

فرض کن در هر طرف 100 هزار رکورد داریم. مقایسه‌ی همه‌ی جفت‌ها یعنی 10 میلیارد مقایسه:

</div>

```text
100,000 * 100,000 = 10,000,000,000
```

<div dir="rtl">

**Blocking** یک روش ارزان است که فقط جفت‌های «احتمالی» را نگه می‌دارد. مثلاً فقط جفت‌هایی که حداقل یک کلید مشترک دارند، مثل یک کد مدل یکسان. کاندید یعنی جفتی که بعد از blocking برای مقایسه‌ی دقیق می‌ماند. دو معیار برای کیفیت blocking داریم:

- **reduction ratio** برابر است با <bdi>`1 - (candidates / all_pairs)`</bdi>: نسبت جفت‌های کاندید به همه‌ی جفت‌های ممکن را از 1 کم می‌کنیم؛ نشان می‌دهد چند درصد از مقایسه‌ها را توانستیم حذف کنیم (مثلاً `0.99` یعنی 99٪ کار صرفه‌جویی شد).
- **[pair completeness](12-glossary.md#term-pair-completeness)**: چه کسری از جفت‌های درست هنوز در کاندیدها هست. این عدد سقف recall است: جفتی که blocking حذف کرده، هیچ مدلی دیگر پیدایش نمی‌کند.

مثال با عدد: دو فهرست 100,000 تایی داریم و 10 میلیارد جفت ممکن. فرض کن blocking 2,000,000 جفت کاندید نگه می‌دارد و از 90,000 جفت درست، 87,300 تایش در کاندیدهاست:

</div>

```text
reduction ratio   = 1 - 2,000,000 / 10,000,000,000 = 0.9998   (99.98% of the work is gone)
pair completeness = 87,300 / 90,000                = 0.97     (2,700 true pairs are lost forever)
```

<div dir="rtl">

یعنی بهترین recall ممکن برای مرحله‌ی بعد 0.97 است، هر مدل خوبی که پشتش بگذاریم. **کاربرد واقعی:** کلید blocking را طوری انتخاب کن که pair completeness بالا بماند (مثلاً 0.95 به بالا) و بعد به reduction ratio نگاه کن. **دام:** اگر کد مدل در یکی از دو رکورد غلط تایپ شده باشد، آن جفت از کلید «کد مشترک» نمی‌گذرد؛ برای همین کلید دوم (توکن نادر) را هم می‌گذاریم.

</div>

![همه‌ی جفت‌ها در برابر جفت‌های کاندید بعد از blocking؛ کار خیلی کمتر و چند جفت درست که از دست می‌روند](figures/ch03_blocking.png)

<div dir="rtl">

دو کلید می‌سازیم:

1. **کد مدل**: توکن‌هایی که هم حرف دارند هم عدد، مثل `pslx350h`.
2. **توکن نادر**: توکنی که در کل داده فقط در حداکثر 20 رکورد آمده است. عدد 20 حدسی است و می‌توانی آن را تغییر بدهی.

با یک inverted index کاندیدها را می‌سازیم. inverted index دیکشنری‌ای از کلید به فهرست رکوردهاست. در کد از `defaultdict(list)` استفاده شده، دیکشنری‌ای که برای کلید تازه خودش یک فهرست خالی می‌سازد (مثل `map.get(k) ?? []` در TypeScript).

</div>

![نحوه‌ی کار بلوک‌بندی با Inverted Index برای کاهش جفت‌های کاندید](figures/ch03_inverted_index.svg)

<div dir="rtl">

بعد فقط کاندیدها را امتیاز می‌دهیم و اگر کد مدل مشترک بود، 50 امتیاز اضافه می‌کنیم. cosine را در 100 ضرب کرده‌ایم، پس 50 یک جهش بزرگ است. به همین دلیل امتیازها می‌توانند از 100 هم بالاتر بروند و جست‌وجوی threshold تا 150 ادامه دارد.

</div>

```python
"""Chapter 03 / part E: blocking (cheap candidate generation) + model-code boost."""
from collections import defaultdict

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

from ch03_common import SEED, load_abt_buy, model_codes, normalize_name, pair_metrics

abt, buy, truth = load_abt_buy()
abt["n"], buy["n"] = abt.name.map(normalize_name), buy.name.map(normalize_name)
total_pairs = len(abt) * len(buy)


def candidates(key_fn) -> set[tuple[int, int]]:
    """Inverted index: two records are candidates when they share at least one blocking key."""
    index = defaultdict(list)
    for rid, text in zip(buy.id, buy.name):
        for k in key_fn(text):
            index[k].append(int(rid))
    out = set()
    for rid, text in zip(abt.id, abt.name):
        for k in key_fn(text):
            out.update((int(rid), b) for b in index.get(k, ()))
    return out


# document frequency of every token, to find RARE tokens (rare = informative)
df = defaultdict(int)
for text in list(abt.name) + list(buy.name):
    for tok in set(normalize_name(text).split()):
        df[tok] += 1


def rare_tokens(text: str) -> set[str]:
    return {t for t in normalize_name(text).split() if len(t) >= 3 and df[t] <= 20}


strategies = {
    "shared model code": candidates(model_codes),
    "shared rare token": candidates(rare_tokens),
}
strategies["union of both"] = strategies["shared model code"] | strategies["shared rare token"]

print(f"all pairs: {total_pairs:,}")
print("strategy              candidates  reduction  pair-completeness")
for name, cand in strategies.items():
    reduction = 1 - len(cand) / total_pairs
    completeness = len(truth & cand) / len(truth)
    print(f"{name:20s} {len(cand):11,d}  {reduction:9.4f}  {completeness:17.3f}")

# --- score only the candidates: TF-IDF char cosine, plus a boost when a model code is shared
cand = strategies["union of both"]
tfidf = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True)
tfidf.fit(abt.n.tolist() + buy.n.tolist())
A, B = tfidf.transform(abt.n), tfidf.transform(buy.n)
a_pos = {int(i): k for k, i in enumerate(abt.id)}
b_pos = {int(i): k for k, i in enumerate(buy.id)}
a_codes = {int(i): model_codes(t) for i, t in zip(abt.id, abt.name)}
b_codes = {int(i): model_codes(t) for i, t in zip(buy.id, buy.name)}

cand_list = list(cand)
a_idx = np.array([a_pos[a] for a, _ in cand_list])
b_idx = np.array([b_pos[b] for _, b in cand_list])
# row-wise dot products of all candidate pairs at once (rows are L2-normalized -> cosine)
cosine = np.asarray(A[a_idx].multiply(B[b_idx]).sum(axis=1)).ravel()

best = {}  # abt id -> (score, buy id)
for (a, b), cos in zip(cand_list, cosine):
    s = 100 * float(cos)
    if a_codes[a] & b_codes[b]:
        s += 50  # shared model number: very strong evidence
    if a not in best or s > best[a][0]:
        best[a] = (s, b)

rng = np.random.default_rng(SEED)  # same dev/test split as part D
is_dev = rng.random(len(abt)) < 0.5
dev_ids = {int(i) for i in abt.id[is_dev]}
test_ids = {int(i) for i in abt.id[~is_dev]}


def pairs(ids, t):
    return {(a, b) for a, (s, b) in best.items() if a in ids and s >= t}


def truth_for(ids):
    return {p for p in truth if p[0] in ids}


best_t = max(range(20, 150, 2), key=lambda t: pair_metrics(pairs(dev_ids, t), truth_for(dev_ids))[2])
p, r, f = pair_metrics(pairs(test_ids, best_t), truth_for(test_ids))
print(f"\nblocking + cosine + code boost: threshold(dev)={best_t}  test precision={p:.3f} recall={r:.3f} F1={f:.3f}")
```

```bash
uv run python code/ch03_e_abtbuy_blocking.py
```

```text
all pairs: 1,180,452
strategy              candidates  reduction  pair-completeness
shared model code          1,310     0.9989              0.640
shared rare token          6,983     0.9941              0.800
union of both              7,583     0.9936              0.896

blocking + cosine + code boost: threshold(dev)=32  test precision=0.904 recall=0.816 F1=0.858
```

<div dir="rtl">

- هر دو کلید با هم، تعداد جفت‌ها را از 1,180,452 به 7,583 رساندند (reduction ratio برابر 0.9936) و 89.6 درصد جفت‌های درست را نگه داشتند. کلید «کد مدل» تنها 64 درصد را می‌گیرد و «توکن نادر» تنها 80 درصد؛ اجتماع آن‌ها بهتر است. معمولاً چند کلید ارزان با هم از یک کلید دقیق بهترند.
- بعد از امتیازدهی با cosine و اضافه کردن امتیاز کد مدل، F1 روی test برابر 0.858 شد (precision برابر 0.904 و recall برابر 0.816)، در حالی که brute force با cosine خالص 0.820 بود. threshold در هر دو روش جداگانه روی dev انتخاب شده است.
- pair completeness برابر 0.896 یعنی سقف recall ما حدود 90 درصد است. برای بالاتر رفتن باید کلید سومی اضافه کرد (مثلاً نام برند) و هزینه‌اش بیشتر شدن کاندیدهاست.

</div>

<div dir="rtl">

### 6.3. خوشه‌بندی و اسم canonical

</div>

<div dir="rtl">

همه‌ی 2173 رکورد (Abt و Buy با هم) را به entity خوشه‌بندی می‌کنیم. چون گاهی یک محصول در Abt با دو ردیف در Buy یکی است (یا برعکس)، هر گروه از رکوردهایی که از طریق جفت‌های درست به هم وصل‌اند یک محصول واقعی (entity) حساب می‌شوند (در کل 1076 محصول).

علاوه بر دو الگوریتم بخش 5، یک **قانون veto** هم داریم. veto یعنی حق وتو: یک شرط قطعی که شباهت را صفر می‌کند. قانون: اگر دو رکورد هر دو کد مدل دارند ولی هیچ کد مشترکی ندارند (مثلاً `LN46A850` و `LN46A860`)، محصول متفاوت‌اند، هر قدر هم بقیه‌ی اسمشان شبیه باشد.

</div>

```python
"""Chapter 03 / part F: cluster all records into entities and pick a canonical name per cluster."""
import numpy as np
import pandas as pd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from sklearn.cluster import AgglomerativeClustering
from sklearn.feature_extraction.text import TfidfVectorizer

from ch03_common import cluster_pair_metrics, load_abt_buy, model_codes, normalize_name

abt, buy, truth = load_abt_buy()
records = pd.concat([
    pd.DataFrame({"key": ["a%d" % i for i in abt.id], "name": abt.name}),
    pd.DataFrame({"key": ["b%d" % i for i in buy.id], "name": buy.name}),
], ignore_index=True)
records["n"] = records.name.map(normalize_name)
N = len(records)
pos = {k: i for i, k in enumerate(records.key)}

# Ground-truth entities = connected components of the true match pairs (singletons stay alone).
rows = [pos["a%d" % a] for a, b in truth]
cols = [pos["b%d" % b] for a, b in truth]
g = coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(N, N))
n_true, true_label = connected_components(g, directed=False)
print(f"{N} records, {n_true} true entities")

tfidf = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True)
X = tfidf.fit_transform(records.n)
sim = (X @ X.T).toarray()  # cosine similarity, 2173 x 2173

# Veto rule: two records that BOTH carry model codes, but no code in common, are different products
# (e.g. LN46A850 vs LN46A860), however similar the rest of the name is.
codes = [model_codes(n) for n in records.name]
conflict = np.zeros((N, N), dtype=bool)
for i in range(N):
    if codes[i]:
        for j in range(N):
            conflict[i, j] = bool(codes[j]) and not (codes[i] & codes[j])
sim_veto = np.where(conflict, 0.0, sim)


def cluster(similarity, t, method):
    if method == "components":
        return connected_components(coo_matrix(similarity >= t), directed=False)[1]
    dist = np.clip(1 - similarity, 0, None)  # rounding can give -1e-16; same as in part C
    np.fill_diagonal(dist, 0)
    agg = AgglomerativeClustering(n_clusters=None, metric="precomputed", linkage="average",
                                  distance_threshold=1 - t).fit(dist)
    return agg.labels_


print("\nmethod                       thr  n_clusters  precision  recall     F1")
best = None
for label, similarity, method in [("components, text only", sim, "components"),
                                  ("average link, text only", sim, "average"),
                                  ("components + code veto", sim_veto, "components"),
                                  ("average link + code veto", sim_veto, "average")]:
    for t in (0.3, 0.4, 0.5, 0.6, 0.7, 0.8):
        lab = cluster(similarity, t, method)
        p, r, f = cluster_pair_metrics(lab, true_label)
        print(f"{label:27s} {t:4.1f} {len(set(lab)):10d} {p:10.3f} {r:7.3f} {f:6.3f}")
        if label == "average link + code veto" and (best is None or f > best[0]):
            best = (f, t, lab)

_, t_best, labels = best
print(f"\nbest threshold for 'average link + code veto' in this grid: {t_best}")

# Canonical name = the medoid: the member most similar (on average) to the rest of its cluster.
records["cluster"] = labels
shown = 0
for cid, grp in records.groupby("cluster"):
    if 3 <= len(grp) <= 4 and shown < 3:
        idx = grp.index.to_numpy()
        medoid = idx[sim[np.ix_(idx, idx)].mean(axis=1).argmax()]
        print(f"\ncluster {cid}: canonical = {records.name[medoid]!r}")
        for nm in grp.name:
            print("   -", nm)
        shown += 1
```

```bash
uv run python code/ch03_f_abtbuy_clustering.py
```

```text
2173 records, 1076 true entities

method                       thr  n_clusters  precision  recall     F1
components, text only        0.3         94      0.001   0.993  0.001
components, text only        0.4        303      0.010   0.947  0.019
components, text only        0.5        551      0.057   0.852  0.106
components, text only        0.6        890      0.111   0.657  0.190
components, text only        0.7       1317      0.232   0.443  0.305
components, text only        0.8       1744      0.389   0.246  0.301
average link, text only      0.3        435      0.088   0.869  0.161
average link, text only      0.4        637      0.142   0.791  0.241
average link, text only      0.5        874      0.213   0.674  0.324
average link, text only      0.6       1122      0.295   0.549  0.384
average link, text only      0.7       1448      0.406   0.392  0.399
average link, text only      0.8       1777      0.465   0.236  0.313
components + code veto       0.3        672      0.004   0.857  0.009
components + code veto       0.4        894      0.065   0.800  0.120
components + code veto       0.5       1099      0.185   0.708  0.293
components + code veto       0.6       1328      0.314   0.564  0.404
components + code veto       0.7       1583      0.419   0.397  0.408
components + code veto       0.8       1844      0.566   0.226  0.323
average link + code veto     0.3       1143      0.419   0.722  0.530
average link + code veto     0.4       1226      0.510   0.679  0.582
average link + code veto     0.5       1318      0.585   0.623  0.603
average link + code veto     0.6       1467      0.639   0.511  0.568
average link + code veto     0.7       1649      0.673   0.376  0.482
average link + code veto     0.8       1860      0.641   0.222  0.330

best threshold for 'average link + code veto' in this grid: 0.5

cluster 2: canonical = 'Nyko PlayStation 3 ChargeLink USB Charging Cable - 743840830009'
   - Nyko PlayStation 3 Dual Charger AC - 743840830153
   - Nyko PlayStation 3 ChargeLink USB Charging Cable - 743840830009
   - Nyko Charge Base 2 Charger For PlayStation 3 Controller - 743840830535
   - PlayStation 3 ChargeLink USB Charging Cable by Nyko - 83000

cluster 9: canonical = 'Plantronics Voyager 510 Bluetooth Headset'
   - Plantronics Voyager 510 Bluetooth Headset - Silver Finish - 496915
   - Plantronics .Audio 920 Bluetooth Headset - AUDIO920
   - Plantronics Voyager 510 Bluetooth Earset
   - Plantronics Voyager 510 Bluetooth Headset

cluster 11: canonical = 'LG Electronics LG WSTK1 Washer/Dryer Stacking Kit: White'
   - LG Washer Dryer White Stacking Kit - WSTK1
   - LG Electronics LG WSTK1 Washer/Dryer Stacking Kit: White
   - LG Electronics 24' Washer/Dryer Combo: White
```

<div dir="rtl">

- connected components بدون veto فاجعه است: با threshold برابر 0.5 فقط 5.7 درصد precision و با threshold برابر 0.3 فقط 94 خوشه. این همان chaining است. average linkage بدون veto بهتر است ولی هنوز ضعیف (بهترین F1 برابر 0.399).
- average linkage با veto بهترین است: F1 برابر 0.603 با threshold برابر 0.5 (precision برابر 0.585 و recall برابر 0.623)، با 1318 خوشه در برابر 1076 entity واقعی.
- این F1 از F1 جفت‌یابی بخش 6.2 (0.858) خیلی کمتر است. خوشه‌بندی همه‌ی رکوردها مسئله‌ی سخت‌تری است و خطاها در خوشه جمع می‌شوند. این **عدد واقعی** این روش ساده است. توجه: threshold را اینجا با دیدن همان ground truth انتخاب کرده‌ایم، پس 0.603 کمی خوش‌بینانه است (تمرین 4).
- medoid در نمونه‌ها اسم معقولی می‌دهد، ولی خوشه‌ها هنوز کاملاً خالص نیستند (مثلاً `Plantronics Voyager 510` با `.Audio 920` یک‌جا افتاده و در خوشه‌ی اول چند محصول مختلف Nyko قاطی شده‌اند).

</div>

<a id="sec-7"></a>

<div dir="rtl">

## 7. چک‌لیست و اشتباه‌های رایج

</div>

<div dir="rtl">

- **همیشه normalize کن** (حروف، علائم، فاصله‌ها، [Unicode](12-glossary.md#term-unicode) فارسی) و همان تابع را در [production](12-glossary.md#term-production) اجرا کن.
- **threshold را روی داده‌ی جدا انتخاب کن** (در این فصل dev و test) و داده را بر اساس entity تقسیم کن، نه بر اساس جفت.
- نمونه‌های «ناشناخته» (اسم‌هایی که در فهرست نیستند) را در ارزیابی بگذار؛ بدون آن‌ها، precision خوش‌بینانه می‌شود.
- فقط precision گزارش نکن؛ **pair completeness** در blocking سقف recall را می‌گوید.
- برای کدهای شناسایی (کد مدل، کد ملی، شماره‌ی سریال) از قانون دقیق (تطبیق کامل یا veto) استفاده کن و فقط بقیه را فازی بسنج.
- از connected components با threshold پایین دوری کن (chaining).
- امتیاز بالا لزوماً یک entity نیست: «نفت» و «گاز» یا «Series 7» و «Series 8» تقریباً کل اسم را مشترک دارند.
- روی داده‌ی بزرگ `cdist` را کامل نساز (حافظه‌ی `N × M`)؛ با blocking یا `score_cutoff` و ماتریس [sparse](12-glossary.md#term-sparse) کار کن.
- ranking روی داده‌ی ساختگی را قانون کلی نکن؛ benchmark ساختگی فقط برای تست مسیر کار و truth دقیق خوب است.

</div>

<a id="sec-8"></a>

<div dir="rtl">

## 8. تمرین‌ها

</div>

<div dir="rtl">

حل تمرین‌ها در `code/ch03_g_exercises.py` اجرا شده و کدش بعد از تمرین‌ها (بخش «کد حل‌ها») آمده است. اول خودت امتحان کن، بعد جواب را باز کن.

</div>


<div dir="rtl">

**تمرین 1.** در benchmark فارسی، کلمه‌ی عمومی «شرکت» را قبل از مقایسه از هر دو طرف حذف کن (با `token_sort_ratio` روی متن normalize‌شده). آیا recall نوع نویز `add_prefix` بهتر می‌شود؟ F1 کل چه تغییری می‌کند؟

<details>
<summary dir="rtl">راه‌حل</summary>

با همان پروتکل dev/test، recall نوع `add_prefix` از 0.775 به 0.957 رسید و F1 کل روی test از 0.954 به 0.959 (recall از 0.950 به 0.961 و precision همان 0.958). بهبود F1 کل کوچک است، چون «شرکت» فقط در حدود 7 درصد queryها اضافه شده و بقیه‌ی اسم‌ها هم گاهی «شرکت» دارند. نکته‌ی طراحی: حذف کلمه‌های عمومی (مثل «شرکت»، «سازمان»، «موسسه») یک قانون دستی است. اگر همه را حذف کنی، اسم‌هایی که فقط در همین کلمه فرق دارند یکی می‌شوند، پس اثرش را روی dev بسنج. توجه: این بهبود با یک بار اجرا و روی 2000 جفت اندازه‌گیری شده و کوچک است؛ نباید آن را قطعی دانست.

</details>

**تمرین 2.** آیا اضافه کردن `description` به متن TF-IDF در Abt-Buy کمک می‌کند؟

<details>
<summary dir="rtl">راه‌حل</summary>

بله. با همان پروتکل dev/test، F1 روی test از 0.820 (فقط name) به 0.852 (name به‌علاوه‌ی description) رسید (precision برابر 0.860 و recall برابر 0.844). توضیح‌ها مشخصات بیشتری دارند (مثل ظرفیت و رنگ) که نام کوتاه ندارد. هزینه: بردارها بزرگ‌تر و کندتر می‌شوند و threshold بهینه هم عوض می‌شود (از 32 به 24).

</details>

**تمرین 3.** دو نام «شرکت بازرگانی کاوه» (یکی با کیبورد عربی و یک نیم‌فاصله‌ی اضافه) را با `fuzz.ratio` قبل و بعد از `normalize_fa` مقایسه کن. (راهنما: `to_arabic_keyboard` و `ZWNJ` را از `ch03_common` بگیر، مثل بخش 2.)

<details>
<summary dir="rtl">راه‌حل</summary>

قبل از normalize امتیاز 81.1 شد و بعد از آن 100.0. همچنین `process.extractOne` با `processor=normalize_fa` برای query «بازرگانی کاوه» (با کیبورد عربی) بهترین کاندید را «شرکت بازرگانی کاوه» با امتیاز 95.0 پیدا کرد. (`processor` روی هر دو طرف اجرا می‌شود، ولی نتیجه‌ی برگردانده‌شده همان choice اصلی است.)

</details>

**تمرین 4 (فکری).** در بخش 6.3 بهترین threshold برای average linkage برابر 0.5 بود و F1 برابر 0.603. چرا این عدد را نباید به‌عنوان کیفیت واقعی گزارش کنیم؟ چه می‌کنی؟

<details>
<summary dir="rtl">راه‌حل</summary>

چون threshold را با دیدن همان ground truth انتخاب کردیم (برخلاف بخش 4 و 6.1 که dev و test جدا داشتیم)، عدد خوش‌بینانه است. راه درست: ground truth را به دو بخش تقسیم کن (بر اساس entity، نه بر اساس جفت)، threshold را روی یک بخش انتخاب کن و روی دیگری گزارش بده. چون فقط یک پارامتر (threshold) تنظیم شده، خطای خوش‌بینی معمولاً کوچک می‌ماند، ولی باید آن را بدانی و در گزارش ذکر کنی. در بخش 5 همین کار را کردیم.

</details>

</div>

<div dir="rtl">

### کد حل‌ها

</div>

```python
"""Chapter 03: solutions to the exercises."""
import numpy as np
from rapidfuzz import fuzz, process
from sklearn.feature_extraction.text import TfidfVectorizer

from ch03_common import (SEED, ZWNJ, build_benchmark, load_abt_buy, normalize_fa, normalize_name,
                         pair_metrics, to_arabic_keyboard)

# ---- Exercise 1 (Persian benchmark): does dropping the generic word "شرکت" before matching help?
dev, test = build_benchmark()


def link_f1(prep, scorer, label):
    """Pick the threshold on dev, report precision/recall/F1 on test (same protocol as part B)."""
    def sim(split):
        q = [prep(t) for t in split.queries.text]
        m = [prep(t) for t in split.master.name]
        return process.cdist(q, m, scorer=scorer, workers=-1).astype(float)

    def pairs(s, t):
        best, score = s.argmax(axis=1), s.max(axis=1)
        return {(int(q), int(best[q])) for q in np.flatnonzero(score >= t)}

    s_dev, s_test = sim(dev), sim(test)
    t = max(range(5, 101), key=lambda t: pair_metrics(pairs(s_dev, t), dev.truth)[2])
    pred = pairs(s_test, t)
    p, r, f = pair_metrics(pred, test.truth)
    # recall of only the queries damaged by 'add_prefix' (the weak spot found in part B)
    pref = {q for q, ops in zip(test.queries.qid, test.queries.ops) if "add_prefix" in ops}
    pref_truth = {pair for pair in test.truth if pair[0] in pref}
    print(f"  {label:26s} thr={t:3d} test P={p:.3f} R={r:.3f} F1={f:.3f} | add_prefix recall={len(pred & pref_truth) / len(pref_truth):.3f}")


def drop_generic(text: str) -> str:
    return " ".join(w for w in normalize_fa(text).split(" ") if w != "شرکت")


print("Exercise 1: dropping the generic word (token_sort_ratio)")
link_f1(normalize_fa, fuzz.token_sort_ratio, "normalized")
link_f1(drop_generic, fuzz.token_sort_ratio, "normalized, without 'شرکت'")

# ---- Exercise 2 (Abt-Buy): does adding the DESCRIPTION help the TF-IDF matcher?
abt, buy, truth = load_abt_buy()
rng = np.random.default_rng(SEED)
is_dev = rng.random(len(abt)) < 0.5  # same dev/test split as parts D and E
abt_ids, buy_ids = abt.id.to_numpy(), buy.id.to_numpy()


def evaluate(sim, label):
    best, score = sim.argmax(axis=1), sim.max(axis=1)

    def pairs(rows, t):
        return {(int(abt_ids[i]), int(buy_ids[best[i]])) for i in np.where(rows)[0] if score[i] >= t}

    def truth_for(rows):
        keep = set(abt_ids[rows].tolist())
        return {p for p in truth if p[0] in keep}

    t = max(range(10, 100, 2), key=lambda t: pair_metrics(pairs(is_dev, t), truth_for(is_dev))[2])
    p, r, f = pair_metrics(pairs(~is_dev, t), truth_for(~is_dev))
    print(f"  {label:28s} thr={t:3d} test P={p:.3f} R={r:.3f} F1={f:.3f}")


print("\nExercise 2: name only vs name + description (Abt-Buy)")
for label, fa, fb in [("name only", abt.name, buy.name),
                      ("name + description", abt.name + " " + abt.description.fillna(""),
                       buy.name + " " + buy.description.fillna(""))]:
    ta, tb = fa.map(normalize_name), fb.map(normalize_name)
    v = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True).fit(list(ta) + list(tb))
    evaluate(100 * (v.transform(ta) @ v.transform(tb).T).toarray(), label)

# ---- Exercise 3: normalize before fuzzy matching (Persian company names).
print("\nExercise 3: Persian names")
a = "شرکت بازرگانی کاوه"
b = to_arabic_keyboard("شرکت بازرگانی کاوه").replace(" ", ZWNJ + " ", 1)  # Arabic keys + a stray ZWNJ
print("  raw        ratio =", round(fuzz.ratio(a, b), 1))
print("  normalized ratio =", round(fuzz.ratio(normalize_fa(a), normalize_fa(b)), 1))
cands = ["شرکت بازرگانی کاوه", "شرکت حمل و نقل البرز", "بازرگانی آریا"]
print("  best match:", process.extractOne(to_arabic_keyboard("بازرگانی کاوه"), cands, processor=normalize_fa))
```

```bash
uv run python code/ch03_g_exercises.py
```

```text
Exercise 1: dropping the generic word (token_sort_ratio)
  normalized                 thr= 71 test P=0.958 R=0.950 F1=0.954 | add_prefix recall=0.775
  normalized, without 'شرکت' thr= 71 test P=0.958 R=0.961 F1=0.959 | add_prefix recall=0.957

Exercise 2: name only vs name + description (Abt-Buy)
  name only                    thr= 32 test P=0.832 R=0.809 F1=0.820
  name + description           thr= 24 test P=0.860 R=0.844 F1=0.852

Exercise 3: Persian names
  raw        ratio = 81.1
  normalized ratio = 100.0
  best match: ('شرکت بازرگانی کاوه', 95.0, 0)
```

<a id="sec-9"></a>

<div dir="rtl">

## جمع‌بندی و قدم بعد

در این فصل دیدیم برای وصل‌کردن نام‌های کثیف یا حذف تکراری‌ها، پیش از هر الگوریتم پیچیده‌ای **نرمال‌سازی یکسان** روی هر دو سمت، **blocking** (برای پرهیز از مقایسه‌ی همه‌به‌همه) و انتخاب **threshold روی dev** بیشترین اثر را دارند، و در خوشه‌بندی باید مراقب خطر زنجیره‌شدن (chaining) بود.

در [فصل 4: تشخیص ناهنجاری مقاوم](04-anomaly-detection.md) از متن به سری‌های زمانی می‌رویم و یاد می‌گیریم چطور با آمار مقاوم (`median` و `MAD`) و سطل‌بندی فصلی، رفتارهای غیرعادی را بدون غرق‌شدن در هشدارهای الکی تشخیص بدهیم.

## منابع

</div>

<div dir="rtl">

مستندات و مجموعه‌داده‌هایی که برای این فصل بررسی شدند (RapidFuzz 3.14.7، scikit-learn 1.9.1):

</div>

<div dir="rtl">

- [RapidFuzz: fuzz (ratio، token_sort_ratio، token_set_ratio، WRatio)](https://rapidfuzz.github.io/RapidFuzz/Usage/fuzz.html)
- [RapidFuzz: process (cdist، extractOne)](https://rapidfuzz.github.io/RapidFuzz/Usage/process.html)
- [RapidFuzz: Levenshtein](https://rapidfuzz.github.io/RapidFuzz/Usage/distance/Levenshtein.html)
- [sklearn: TfidfVectorizer](https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.TfidfVectorizer.html)
- [sklearn: CountVectorizer](https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.CountVectorizer.html)
- [sklearn: AgglomerativeClustering](https://scikit-learn.org/stable/modules/generated/sklearn.cluster.AgglomerativeClustering.html)
- [SciPy: connected_components](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csgraph.connected_components.html)
- [ArmanPersoNER (GitHub: HaniehP/PersianNER)](https://github.com/HaniehP/PersianNER)
- [Leipzig University: Benchmark datasets for entity resolution (Abt-Buy، با ارجاع به مقاله‌ی VLDB 2010 و مجوز CC BY 4.0 طبق صفحه)](https://dbs.uni-leipzig.de/research/projects/benchmark-datasets-for-entity-resolution)

</div>

<!-- nav-footer -->
---

<div dir="rtl">

قبلی: [فصل 2: طبقه‌بندی متن فارسی با n-gramهای هش‌شده و یک مدل خطی](02-text-classification.md) · [فهرست دوره](README.md) · بعدی: [فصل 4: تشخیص ناهنجاری مقاوم (Robust Anomaly Detection)](04-anomaly-detection.md)

<sub>[یادستان](https://yaadestan.com) — <bdi>https://yaadestan.com</bdi></sub>

</div>
<!-- /nav-footer -->

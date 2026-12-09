<div dir="rtl">

# فصل 11: بعد از این چه؟ کجا مدل سبک کافی نیست

</div>

<div dir="rtl">

> **هدف این فصل:** یاد بگیری **چه وقت** باید از مدل سبک فراتر بروی و **به کجا**. نه با حدس و سلیقه، بلکه با چند معیار قابل‌اندازه‌گیری. یک آزمایش واقعی هم داریم که نشان می‌دهد «مدل سنگین‌تر» همیشه بهتر نیست.

</div>

<div dir="rtl">

[فهرست دوره](README.md) · فصل قبل: [پروژه‌ی واقعی](project/README.md) · بعدی: [واژه‌نامه](12-glossary.md)

</div>

---

<!-- data-box: pn-summary,telco-churn -->

<div dir="rtl">

**داده‌ها.** دانلود و بررسی [SHA-256](12-glossary.md#term-sha-256) با یک دستور انجام می‌شود (اسکریپت‌ها خودشان هم در صورت نبودن داده آن را می‌گیرند). جزئیات هر مجموعه‌داده:

</div>

| `pn-summary` | PnSummary (Persian news with categories) (fa) |
|---|---|
| Source page | <https://huggingface.co/datasets/HooshvareLab/pn_summary> |
| Direct file URL | <https://huggingface.co/datasets/HooshvareLab/pn_summary/resolve/main/data/pn_summary.zip> |
| Licence | MIT (per Hugging Face card metadata) - <https://huggingface.co/datasets/HooshvareLab/pn_summary> |
| Size | 89.6 MB download, 350.1 MB on disk |
| Command | `uv run python code/get_data.py pn-summary` |
| Manual download | save as `data/pn-summary/pn_summary.zip`; then unzip it inside `data/pn-summary/` and delete the zip, so that these files exist: `pn_summary/dev.csv`, `pn_summary/train.csv`, `pn_summary/test.csv` |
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

اگر دانلود خودکار جواب نداد (فیلتر، proxy، آفلاین)، فایل‌ها را با مرورگر از «Direct file URL» بگیر و دقیقاً در مسیر `data/<name>/` بگذار (اگر فایل zip است، آن را داخل همان پوشه باز کن)؛ بعد `uv run python code/get_data.py --verify` را اجرا کن تا هش فایل‌ها چک شود.

</div>

<!-- /data-box -->

<div dir="rtl">

<a id="sec-1"></a>

## 1. اول سؤال درست

تا اینجا یک الگو را بارها دیدی: ابتدا یک [baseline](12-glossary.md#term-baseline) ساده (پاسخ ثابت یا یک [rule](12-glossary.md#term-rule))، بعد یک مدل سبک، و در هر پله **اندازه‌گیری** تا معلوم شود بالا رفتن می‌ارزد یا نه. (baseline یعنی ساده‌ترین روشی که هر مدل جدید باید از آن بهتر باشد؛ جزئیات در [فصل 1](01-stats-ml-fundamentals.md#baseline).) این فصل همان الگو را یک پله بالاتر می‌برد. سؤال این نیست که «کدام مدل مدرن‌تر است». سؤال این است:

> آیا فاصله‌ی مدل فعلی من با هدف، آن‌قدر بزرگ و آن‌قدر پرهزینه است که هزینه‌ی نگهداری یک مدل سنگین‌تر را توجیه کند؟

برای جواب دادن به این سؤال چهار عدد لازم داری:

1. **فاصله با baseline و با هدف:** مدل فعلی چقدر بهتر از ساده‌ترین روش است و چقدر با «کافی» فاصله دارد؟ (مثلاً [macro-F1](12-glossary.md#term-macro-f1) برابر 0.68 است و محصول به 0.80 نیاز دارد.)
2. **هزینه‌ی هر خطا:** یک جواب غلط چقدر خرج دارد؟ (وقت پشتیبان، از دست رفتن مشتری، ...)
3. **حجم داده و ترافیک:** چند نمونه‌ی [برچسب](12-glossary.md#term-label)‌خورده داری و چند درخواست در ثانیه باید جواب بدهی؟
4. **بودجه‌ی تأخیر و اندازه:** سرویس چند میلی‌ثانیه و چند مگابایت جا دارد؟ (تأخیر یا [latency](12-glossary.md#term-latency) یعنی مدت زمانی که یک درخواست تا رسیدن جواب منتظر می‌ماند.)

در بخش 6 این چهار عدد در یک چک‌لیست جمع می‌شوند. قبل از آن، ببین یک مقایسه‌ی منصفانه چه چیزی را نشان می‌دهد.

</div>

<div dir="rtl">

<a id="light-vs-heavy"></a>

## 2. آزمایش: مدل سبک در برابر دو مدل «سنگین‌تر»

**مسئله:** همان عنوان‌های خبری فارسی [فصل 2](02-text-classification.md) (PnSummary): ده کلاس، از «اقتصاد» و «ورزش» تا کلاس «other». برای مقایسه‌ی منصفانه، داده را دقیقاً مثل فصل 2 تمیز می‌کنیم (نرمال‌سازی، حذف تکراری‌ها، حذف عنوان‌های test که در [train](12-glossary.md#term-train-val-test) هم هستند) و هر سه مدل را روی همان test می‌آزماییم. حذف عنوان‌های مشترک بین train و test برای این است که مدل با حفظ‌کردن یک عنوان نمره نگیرد (نشت داده).

سه مدل:

- **A:** مدل سبک فصل 2: [n-gramها](12-glossary.md#term-ngram)ی کاراکتری و کلمه‌ای هش‌شده + یک [مدل خطی](12-glossary.md#term-linear-model) (`SGDClassifier`: مدل خطی که با [SGD](12-glossary.md#term-sgd)، یعنی گام‌های کوچک و تدریجی روی داده، آموزش می‌بیند).
- **B:** ابتدا متن را با **[TF-IDF](12-glossary.md#term-tf-idf)** به بردار تبدیل می‌کنیم (هر کلمه یا تکه‌ی کاراکتری وزنی می‌گیرد که نشان می‌دهد چقدر نادر و پرمعنی است). بردار TF-IDF صدها هزار ستون دارد که بیشترشان صفر است و مدل‌های درختی با چنین جدول عریض و پراکنده‌ای خوب کار نمی‌کنند؛ پس بعد با **[SVD](12-glossary.md#term-svd)** (مثل یک خلاصه‌ساز که صدها هزار ستون را به 200 ستونِ پر ترکیب می‌کند تا تا جای ممکن تفاوت بین خبرها حفظ شود) کوتاهشان می‌کنیم. در آخر یک رگرسیون لجستیک (باز هم مدل خطی) روی این 200 عدد.
- **C:** همان 200 عدد، ولی با **[gradient boosting](12-glossary.md#term-gradient-boosting)**: مدلی که صدها درخت تصمیم کوچک را پشت سر هم می‌سازد و هر درخت سعی می‌کند اشتباه درخت‌های قبلی را جبران کند. از `HistGradientBoostingClassifier` خود [scikit-learn](12-glossary.md#term-scikit-learn) استفاده می‌کنیم؛ نیازی به نصب بسته‌ی جدا نیست.

چرا B را هم گذاشتیم؟ چون اگر فقط A و C را مقایسه کنیم، نمی‌توانیم بفهمیم تفاوت از «نوع مدل» است یا از «نوع [ویژگی](12-glossary.md#term-feature)‌ها». B و C ویژگی یکسان دارند و فقط مدلشان فرق می‌کند؛ A و B هر دو خطی‌اند و عمدتاً ویژگی‌هایشان فرق می‌کند.

چهار چیز را اندازه می‌گیریم: کیفیت ([accuracy](12-glossary.md#term-accuracy) و [macro-F1](12-glossary.md#term-macro-f1))، زمان آموزش، زمان پیش‌بینی و اندازه‌ی مدل. زمان پیش‌بینی شامل استخراج ویژگی از متن است، چون سرویس واقعی همین را می‌پردازد. اندازه‌ی مدل، حجم فایل [pickle](12-glossary.md#term-pickle) است. (pickle قالب ذخیره‌ی اشیای پایتون است. macro-F1 [میانگین](12-glossary.md#term-mean) F1 همه‌ی کلاس‌هاست؛ جزئیات در [فصل 1](01-stats-ml-fundamentals.md#precision-recall).)

> **یادآوری: baseline، accuracy و macro-F1 در این فصل**
>
> **چیست؟** baseline ساده‌ترین روشی است که هر مدل باید از آن بهتر باشد؛ اینجا «همیشه پرتکرارترین کلاس را بگو». accuracy یعنی چند درصد جواب‌ها درست است. macro-F1 برای هر کلاس یک F1 حساب می‌کند و میانگین ساده‌ی آن‌ها را می‌گیرد؛ F1 خودش از precision و recall ساخته می‌شود. مثال F1 از فصل 9: با precision برابر 0.942 و recall برابر 0.905، مقدار F1 برابر `2 × 0.942 × 0.905 / (0.942 + 0.905)` می‌شود، یعنی حدود 0.923.
>
> **چرا اینجا؟** می‌خواهیم بدانیم مدل‌های سنگین‌تر به‌راستی ارزش دارند. بدون baseline نمی‌دانیم 0.700 زیاد است یا کم. با macro-F1 کلاس‌های کم‌تکرار هم به همان اندازه‌ی کلاس‌های پرتکرار دیده می‌شوند، ولی accuracy آن‌ها را پشت کلاس‌های بزرگ پنهان می‌کند.
>
> **چطور؟** در خروجی همین بخش (کمی پایین‌تر)، baseline روی 5538 عنوان test برابر 0.195 است، یعنی با گفتن همیشه یک کلاس حدود 1080 عنوان درست می‌شود. مدل A به accuracy برابر 0.700 و macro-F1 برابر 0.682 رسید، پس از baseline خیلی بهتر است. macro-F1 کمی از accuracy پایین‌تر است؛ این نشان می‌دهد بعضی کلاس‌ها ضعیف‌تر از بقیه‌اند. دام رایج: یک عدد تنها کافی نیست. هر دو معیار را روی همان test و با همان مدل‌ها مقایسه کن.
>
> برای جزئیات بیشتر: [فصل 1، baseline](01-stats-ml-fundamentals.md#baseline) و [precision، recall و F1](01-stats-ml-fundamentals.md#precision-recall)
>
> **خودآزمایی:** اگر مدلی accuracy برابر 0.20 داشته باشد، نسبت به baseline این فصل چه وضعیتی دارد؟

<details>
<summary dir="rtl">جواب</summary>

<div dir="rtl">

تقریباً هم‌سطح baseline است (0.195)، پس عملاً چیزی یاد نگرفته است.

</div>

</details>

کد کامل در فایل `code/ch11_when_light_is_enough.py` است. از ریشه‌ی پروژه اجرایش کن (بعد از `uv run python code/get_data.py pn-summary`؛ ویندوز: اگر خروجی فارسی خراب شد، قبلش `PYTHONUTF8=1` را تنظیم کن):

</div>

```bash
uv run python code/ch11_when_light_is_enough.py
```

```python
"""Chapter 11: an honest comparison on Persian news titles.

Three models, same cleaned data, same test set:
  A) hashed char+word n-grams + a linear model (the "light" model of chapter 02)
  B) TF-IDF -> TruncatedSVD (200 dims) -> logistic regression      (dense features, linear model)
  C) TF-IDF -> TruncatedSVD (200 dims) -> HistGradientBoostingClassifier (dense features, trees)
We measure macro-F1, accuracy, model size, fit time and predict time (the last one includes the
feature extraction, because that is what a service really pays for).
"""
import pickle
import time

import numpy as np
from sklearn.decomposition import TruncatedSVD
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression, SGDClassifier
from sklearn.metrics import accuracy_score, f1_score
from sklearn.pipeline import FeatureUnion, make_pipeline

from ch02_common import SEED, hashed_features, load_news, normalize_fa

# ---- data: the same cleaning as chapter 02 (normalize, drop duplicates and cross-split copies) ----
news = load_news()
train, dev, test = news["train"], news["dev"], news["test"]
for df in (train, dev, test):
    df["norm"] = df.title.map(normalize_fa)
train = train.drop_duplicates("norm")
seen = set(train.norm)
test = test[~test.norm.isin(seen)].reset_index(drop=True)
print("train / test titles:", len(train), "/", len(test), "| classes:", train.y.nunique())

majority = train.y.value_counts().idxmax()
print(f"majority baseline accuracy on test: {(test.y == majority).mean():.3f}")


def tfidf_union():
    return FeatureUnion([
        ("word", TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True)),
        ("char", TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), min_df=3,
                                 max_features=300_000, sublinear_tf=True)),
    ])


candidates = {
    "A hashed + SGD (linear)": make_pipeline(
        hashed_features(2**18),
        SGDClassifier(loss="log_loss", alpha=1e-6, max_iter=20, tol=None, random_state=SEED)),
    "B tfidf+SVD + logreg": make_pipeline(
        tfidf_union(), TruncatedSVD(200, random_state=SEED),
        LogisticRegression(max_iter=1000, random_state=SEED)),
    "C tfidf+SVD + HistGB": make_pipeline(
        tfidf_union(), TruncatedSVD(200, random_state=SEED),
        HistGradientBoostingClassifier(max_iter=200, random_state=SEED)),
}

print(f"\n{'model':26s} {'acc':>6s} {'macroF1':>8s} {'fit s':>7s} {'pred ms/1k':>11s} {'pickle MB':>10s}")
for name, model in candidates.items():
    t0 = time.perf_counter()
    model.fit(train.norm, train.y)
    fit_s = time.perf_counter() - t0
    t0 = time.perf_counter()
    pred = model.predict(test.norm)
    pred_ms = (time.perf_counter() - t0) / len(test) * 1000 * 1000
    size_mb = len(pickle.dumps(model)) / 1e6
    acc = accuracy_score(test.y, pred)
    f1 = f1_score(test.y, pred, average="macro")
    print(f"{name:26s} {acc:6.3f} {f1:8.3f} {fit_s:7.1f} {pred_ms:11.1f} {size_mb:10.1f}")

# How small can the light model be if we only keep the non-zero weights (index int32 + value float32)?
lin = candidates["A hashed + SGD (linear)"][-1]
nnz = int(np.count_nonzero(lin.coef_))
print(f"\nmodel A: dense weights {lin.coef_.size:,}, non-zero {nnz:,}, "
      f"sparse estimate {nnz * 8 / 1e6:.1f} MB (8 bytes per weight)")
```

<div dir="rtl">

چند نکته‌ی کد:

- `hashed_features(2**18)`: همان ویژگی‌ساز هش‌شده‌ی فصل 2 است (از `ch02_common.py`).
- `FeatureUnion`: دو `TfidfVectorizer` (یکی کلمه‌ای، یکی کاراکتری) را کنار هم اجرا می‌کند و ستون‌هایشان را به هم می‌چسباند.
- `make_pipeline`: مرحله‌ها را پشت هم می‌گذارد. خروجی هر مرحله ورودی بعدی است، پس `fit` و `predict` از متن خام شروع می‌شوند.
- `TruncatedSVD(200, ...)`: همان SVD بالاست که هر نمونه را به 200 عدد می‌رساند.
- `len(pickle.dumps(model))`: اندازه‌ی pickle را می‌گیرد.

خروجی (اجرای واقعی، [seed](12-glossary.md#term-seed) برابر 42؛ زمان‌ها روی هر دستگاه فرق می‌کنند):

</div>

```text
train / test titles: 81252 / 5538 | classes: 10
majority baseline accuracy on test: 0.195

model                         acc  macroF1   fit s  pred ms/1k  pickle MB
A hashed + SGD (linear)     0.700    0.682    25.3        61.4       41.9
B tfidf+SVD + logreg        0.567    0.523    56.1       117.2      242.2
C tfidf+SVD + HistGB        0.589    0.545   109.1       136.8      249.7

model A: dense weights 5,242,880, non-zero 2,783,950, sparse estimate 22.3 MB (8 bytes per weight)
```

<div dir="rtl">

### این اعداد چه می‌گویند؟

</div>

![مدل سبک A در برابر دو مدل سنگین‌تر: دقت 0.700 در برابر 0.567 و 0.589، با زمان آموزش و حجم کمتر](figures/ch11_light_vs_heavy.png)

<div dir="rtl">

- **مدل سبک برنده شد، و فاصله کم نبود.** مدل A به accuracy برابر 0.700 رسید؛ B به 0.567 و C به 0.589. baseline (همیشه کلاس پرتکرار) 0.195 است، یعنی هر سه از آن بهترند، ولی A با اختلاف.
- **gradient boosting روی ویژگی‌های یکسان فقط کمی از رگرسیون لجستیک بهتر بود** (C در برابر B: 0.589 در برابر 0.567). بیشترین افت از جای دیگری آمد: احتمالاً از فشرده‌کردن متن به 200 عدد (A و B هم ویژگی‌شان فرق دارد و هم الگوریتم آموزششان، پس این هنوز یک توضیح محتمل است، نه اثبات).
- **آموزش و پیش‌بینی مدل A ارزان‌تر بود:** در این اجرا آموزش A حدود 25 ثانیه و آموزش C حدود 109 ثانیه طول کشید. زمان‌ها به بار دستگاه حساس‌اند. وقتی دوباره روی دستگاه شلوغ اجرا کردیم، همه‌ی زمان‌ها بیشتر شد و زمان پیش‌بینی A از B کمی عقب افتاد، ولی آموزش A باز هم کمتر از نصف C بود. پس فقط مرتبه‌ی بزرگی را جدی بگیر، نه تفاوت‌های کوچک را. اگر ترتیب زمان‌ها در اجرای تو فرق کرد، نگران نشو.
- **اندازه را با دقت بخوان.** فایل pickle مدل A حدود 41.9 مگابایت است. دلیلش این است که برای هر یک از 10 کلاس، 524,288 وزن چگال ([dense](12-glossary.md#term-dense)) از نوع `float64` (هر عدد 8 بایت) ذخیره می‌کند: `10 × 524,288 × 8 ≈ 41.9` مگابایت.
  - عدد 524288 یعنی دو بلوک ویژگی، کاراکتری و کلمه‌ای، که هر کدام 262144 سطل دارند.
  - از 5,242,880 وزن فقط 2,783,950 وزن غیرصفر است.
  - اگر فقط وزن‌های غیرصفر را نگه داریم (هر وزن 8 بایت: 4 بایت اندیس `int32` و 4 بایت مقدار `float32`)، برآورد ما 22.3 مگابایت است.
  - فایل‌های B و C بزرگ‌ترند (حدود 242 و 250 مگابایت)، چون [واژگان](12-glossary.md#term-vocabulary) TF-IDF را هم نگه می‌دارند.
- «مدل سبک» یعنی سبک‌تر از گزینه‌های دیگر، نه لزوماً چند کیلوبایت. در [فصل 10](10-capstone.md) دیدی که با [pruning](12-glossary.md#term-pruning) (حذف وزن‌های کم‌اثر) و انتخاب با داده‌ی validation می‌شود این را خیلی کوچک‌تر کرد.

### این آزمایش چه چیزی را **ثابت نمی‌کند**

- نمی‌گوید gradient boosting بد است. فقط می‌گوید روی **متن فشرده‌شده با SVD** در این مسئله ضعیف بود. توضیح محتمل (فرضیه است و اینجا آزمایش نکردیم): SVD با 200 بعد بخشی از اطلاعات نادر ولی مهم متن را دور می‌ریزد، و مدل A دقیقاً از همین n-gramهای نادر استفاده می‌کند.
- نمی‌گوید مدل سبک همیشه برنده است. فقط یک مسئله، یک داده و یک تنظیم ثابت برای هر مدل بود؛ B و C را تنظیم (tune) نکردیم.
- نمی‌گوید «مدل‌های بزرگ‌تر» (مثلاً ترنسفورمر، بخش 4) از A بهترند یا بدترند. آن‌ها را اینجا اجرا نکردیم.

درس درست این است: **قبل از اینکه مدل را عوض کنی، بپرس مشکل از مدل است یا از ویژگی‌ها.** و هر پله‌ی جدید را روی همان test و با همان معیار با پله‌ی قبل مقایسه کن.

</div>

<div dir="rtl">

<a id="sec-3"></a>

## 3. جایی که درخت‌ها واقعاً می‌درخشند: داده‌ی جدولی

gradient boosting برای **داده‌ی جدولی** شهرت دارد. داده‌ی جدولی (tabular) یعنی ستون‌هایی مثل سن، مبلغ، تعداد و نوع قرارداد. مقاله‌ی Grinsztajn و همکاران نشان می‌دهد درخت‌ها روی داده‌های جدولی با اندازه‌ی متوسط (حدود ده هزار نمونه) هنوز از شبکه‌های عصبی بهترند. این ادعای مقاله است و ما آن را بازتولید نکرده‌ایم.

اما سؤال ساده‌تری را می‌توانیم همین‌جا بپرسیم: روی داده‌ی Telco فصل 8، `HistGradientBoostingClassifier` از رگرسیون لجستیک بهتر است؟ تمرین 4 همین را اجرا می‌کند. نتیجه، همان‌طور که در تمرین می‌بینی، چندان به نفع درخت‌ها نیست. اینجا هم قانون همان است: اندازه بگیر، نه حدس بزن.

gradient boosting معمولاً در این حالت‌ها ارزش امتحان دارد:

- ستون‌های عددی و دسته‌ای زیاد داری.
- رابطه‌ها غیرخطی یا پر از تعامل است (مثلاً «فقط برای مشتری‌های قدیمی و قرارداد ماهانه...»). مدل خطی به هر ستون یک وزن مستقل می‌دهد و نمی‌تواند شرط ترکیبی «اگر *هم* قدیمی است *و هم* قراردادش ماهانه است» را یاد بگیرد؛ اما درخت تصمیم دقیقاً با همین `if`های تودرتو کار می‌کند.
- مدل خطی اشتباه‌های سیستماتیک نشان می‌دهد.

اگر می‌خواهی از آن فراتر بروی، دو کتابخانه‌ی معروف `LightGBM` و `XGBoost` همان ایده را سریع‌تر و با امکان‌های بیشتر پیاده کرده‌اند. ولی اول `HistGradientBoostingClassifier` را امتحان کن، چون وابستگی جدید نمی‌خواهد.

</div>

<div dir="rtl">

<a id="sec-4"></a>

## 4. نقشه‌ی گام‌های بعدی

هر زیربخش چهار چیز دارد: **چیست**، **کی ارزش دارد**، **چه هزینه‌ای دارد**، و **اولین قدم**.

<a id="embeddings"></a>

### 4.1 Embedding و جست‌وجوی نزدیک‌ترین همسایه

- **چیست:** یک **[embedding](12-glossary.md#term-embedding)** تبدیل یک متن به فهرستی از چند صد عدد است، طوری که جمله‌های هم‌معنی عددهای نزدیک به هم داشته باشند. مثلاً «غذا سرد رسید» و «غذا یخ کرده بود» باید دو نقطه‌ی نزدیک در این فضا باشند، حتی اگر هیچ کلمه‌ی مشترکی نداشته باشند. n-gram این شباهت را نمی‌بیند.
  - **جست‌وجوی نزدیک‌ترین همسایه** (nearest neighbour) یعنی: برای یک نقطه‌ی جدید، نزدیک‌ترین نقطه‌ها را در یک مجموعه‌ی بزرگ پیدا کن. مثلاً برای یک شکایت تازه، شبیه‌ترین شکایت‌های قبلی را پیدا می‌کنیم.

</div>

![فضای embedding نمونه: جمله‌های هم‌معنی نزدیک‌اند و زاویه‌ی کسینوسی query با نزدیک‌ترین همسایه 12.7 درجه است](figures/ch11_embedding_space.png)

<div dir="rtl">

- **کی ارزش دارد:** وقتی معنا مهم‌تر از شکل کلمه است (جست‌وجوی معنایی، یافتن نظرهای مشابه، طبقه‌بندی با برچسب بسیار کم) و n-gram به سقف رسیده است.
- **هزینه:** اجرای یک مدل شبکه‌ی عصبی برای هر متن. برای تصویر ذهنی: مدل `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` طبق اطلاعات Hugging Face حدود 117.7 میلیون پارامتر دارد. با [float32](12-glossary.md#term-float32) (چهار بایت برای هر عدد) این حدود 470 مگابایت می‌شود (برآورد خودمان، نه عدد رسمی)، در برابر 22.3 مگابایتِ مدل A در بالا.
- **اولین قدم:** یک مدل چندزبانه را بدون هیچ آموزشی روی یک نمونه‌ی کوچک از داده‌ی خودت امتحان کن.
  - با کتابخانه‌ی Sentence Transformers (منابع) متن‌ها را به بردار تبدیل کن. این کتابخانه جزو وابستگی‌های این دوره نیست و PyTorch را هم نصب می‌کند، پس حجمش زیاد است.
  - شباهت کسینوسی ([cosine](12-glossary.md#term-cosine)) جمله‌های هم‌معنی و غیرهم‌معنی را مقایسه کن.
  - دو مدل چندزبانه که وجودشان را در Hugging Face بررسی کردیم: `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` (مجوز Apache-2.0) و `intfloat/multilingual-e5-small` (مجوز MIT). مجوز را همیشه در صفحه‌ی خود مدل ببین.
  - برای جست‌وجوی سریع در میلیون‌ها بردار، کتابخانه‌ی FAISS هست؛ برای داده‌ی کوچک `NearestNeighbors` در scikit-learn کافی است.

**مثال عددی شباهت کسینوسی.** مدل embedding هر جمله را به یک بردار تبدیل می‌کند. ضرب داخلی (`u · v`) یعنی درایه‌های متناظر دو بردار را در هم ضرب کن و جمع بزن (`u[0]*v[0] + u[1]*v[1]`)؛ اگر اندازه‌ی دو بردار 1 باشد، همین جمع برابر **کسینوس زاویه‌ی** بین دو بردار است (`cos = (u · v) / (|u| |v|)`): هم‌جهت (`0°`) → `1`، بی‌ربط (`90°`) → `0`. برای اینکه محاسبه دیده شود، بردارها را دو‌بعدی و ساختگی می‌گیریم (مدل واقعی چند صد بعد دارد، ولی فرمول همان است):

</div>

```text
"food arrived cold"       u = [0.8, 0.6]    |u| = 1.0
"the food had gone icy"   v = [0.6, 0.8]    |v| = 1.0
"delivery was fast"       w = [-0.6, 0.8]   |w| = 1.0

cos(u, v) = 0.8*0.6 + 0.6*0.8 = 0.96     -> nearly the same meaning
cos(u, w) = 0.8*(-0.6) + 0.6*0.8 = 0.00  -> unrelated
```

<div dir="rtl">

(1 یعنی هم‌جهت، 0 یعنی بی‌ربط، `-1` یعنی خلاف هم.) کاربرد واقعی: برای هر شکایت تازه، کسینوس آن را با شکایت‌های قبلی حساب می‌کنی و پنج‌تای بالا را به اپراتور نشان می‌دهی. دو دام: (1) حدی که «نزدیک» حساب شود (مثلاً 0.8) را باید با نمونه‌های برچسب‌خورده‌ی خودت تعیین کنی، نه از عدد کتاب؛ (2) مدل embedding برای فارسی و حوزه‌ی تو باید روی نمونه‌ی کوچک امتحان شود، چون جمله‌های نزدیک ظاهری با معنای متفاوت (مثلاً با نفی) ممکن است کسینوس بالا بگیرند.

<a id="transformers"></a>

### 4.2 ترنسفورمر کوچک و fine-tuning برای فارسی

- **چیست:** **ترنسفورمر** (transformer) نوعی شبکه‌ی عصبی است که برای هر کلمه، کل جمله را در نظر می‌گیرد و به همین دلیل معمولاً می‌تواند نفی («اصلاً بد نبود») را بهتر از n-gram یاد بگیرد. **[fine-tuning](12-glossary.md#term-fine-tuning)** یعنی یک مدل از پیش‌آموزش‌دیده را با داده‌ی برچسب‌خورده‌ی خودت کمی بیشتر آموزش بدهی.
- **کی ارزش دارد:** وقتی خطاهای مدل سبک از نوع «فهم جمله» است (نفی، کنایه، ترتیب کلمات) و تحلیل خطا نشان می‌دهد ویژگی بهتری برای مدل سبک وجود ندارد. در [پروژه‌ی واقعی](project/05-errors-and-drift.md) نمونه‌اش را دیدی: جمله‌هایی با «ولی» که شکایت‌شان از دست می‌رفت.
- **هزینه:** [GPU](12-glossary.md#term-gpu) برای آموزش (و معمولاً برای سرویس‌دهی سریع)، چند صد مگابایت مدل، و هزینه‌ی نگهداری. مدل کوچک هم نیاز به همان چرخه‌ی عمر [فصل 9](09-model-lifecycle.md) دارد: نسخه‌بندی، [shadow](12-glossary.md#term-shadow-mode)، [drift](12-glossary.md#term-data-drift)، [rollback](12-glossary.md#term-promotion).
- **اولین قدم:** خانواده‌ی ParsBERT از گروه HooshvareLab در Hugging Face موجود است، مثلاً `HooshvareLab/bert-base-parsbert-uncased` که مقاله‌اش در arXiv با شماره‌ی 2005.12515 است. صفحه‌ی هر مدل را برای مجوز و داده‌ی آموزشی بخوان. قبل از fine-tuning، همان مدل A را به‌عنوان baseline نگه دار: اگر ترنسفورمر روی **همان test** چند نقطه بهتر نشد، نیازی به آن نیست.

<a id="llm-teacher"></a>

### 4.3 مدل زبانی بزرگ به‌عنوان برچسب‌زن یا «معلم»

- **چیست:** یک مدل زبانی بزرگ (LLM) را نه برای سرویس‌دهی، بلکه برای **برچسب‌زدن** استفاده کنی: هزار نظر را به آن می‌دهی تا برچسب بزند، یک نمونه‌ی کوچک را خودت چک می‌کنی، و بعد یک مدل سبک را روی برچسب‌ها آموزش می‌دهی. به این کار در ادبیات **distillation** یا «تقطیر دانش» می‌گویند: معلم بزرگ، شاگرد کوچک.
- **کی ارزش دارد:** وقتی داده‌ی برچسب‌خورده نداری ولی داده‌ی بدون برچسب زیاد داری، یا وقتی برچسب‌زدن با دست گران است. این ایده با فلسفه‌ی کل این دوره سازگار است: هوش گران فقط در مرحله‌ی ساخت، مدل کوچک در سرویس.
- **هزینه و خطر:** خود برچسب‌ها هم خطا دارند. برچسب‌های LLM را **همیشه** با یک نمونه‌ی انسانی بسنج و ارزیابی نهایی را فقط روی برچسب انسانی انجام بده؛ وگرنه معیار و مدل هر دو از یک منبع خطا می‌خورند. داده‌ی شخصی را هم قبل از فرستادن به هر سرویس بیرونی مخفی (mask) کن ([فصل 9](09-model-lifecycle.md)).
- **اولین قدم:** 200 نمونه را دستی برچسب بزن، همان‌ها را به LLM بده، و توافق (agreement) را حساب کن (ساده‌ترین شکل: چند درصد موردها برچسب انسان و LLM یکی است). اگر توافق پایین است، مشکل از تعریف برچسب است، نه مدل. ایده‌ی نزدیک به آن، **weak supervision** (نظارت ضعیف) است: ترکیب چندین برچسب‌زن پرخطا (rule، لغت‌نامه، LLM) در یک برچسب بهتر؛ مقاله‌ی Snorkel در منابع هست.

### 4.4 سری زمانی: مدل عمیق یا آماری؟

برای [سری زمانی](12-glossary.md#term-time-series) هم همان پله‌ها برقرار است. در [فصل 5](05-forecasting.md) روی PM2.5 تهران دیدی که یک مدل سبک ([ridge](12-glossary.md#term-ridge) روی ویژگی‌های تقویمی و سطح اخیر) با [WAPE](12-glossary.md#term-wape) برابر 0.267 از `AutoETS` (0.330) و از [naive](12-glossary.md#term-naive) (0.319) بهتر بود. روی داده‌ی دوچرخه‌ها `AutoETS` برنده شد. یعنی «بهترین روش» به داده بستگی دارد و فقط [backtest](12-glossary.md#term-backtest) می‌تواند تصمیم بگیرد.

در مقاله‌ی Zeng و همکاران ("Are Transformers Effective for Time Series Forecasting?") یک مدل خطی تک‌لایه در پیش‌بینی بلندمدت روی 9 مجموعه‌داده‌ی واقعی از ترنسفورمرهای مقایسه‌شده بهتر بود. این یک نتیجه برای یک خانواده از مسئله‌هاست، نه قانون کلی؛ ولی یادآوری خوبی است که مدل ساده را باید جدی گرفت.

**کی سراغ مدل عمیق بروی:** هزاران سری مرتبط داری، متغیرهای کمکی غنی داری، و backtest منصفانه نشان داده از سبک‌ترین رقیب (naive، [ETS](12-glossary.md#term-ets)، ridge) به‌طور پایدار بهتر است. اگر همه‌ی این‌ها برقرار نیست، همان `statsforecast` (کتابخانه‌ی پایتونی پیش‌بینی آماری، شامل `AutoETS` و naive) و یک مدل سبک کافی است.

<a id="mlops"></a>

### 4.5 MLOps و feature store

- **چیست:** **[MLOps](12-glossary.md#term-mlops)** یعنی مهندسی نگهداری مدل در تولید: ثبت آزمایش‌ها، ثبت نسخه‌ی مدل، پایش، خط لوله‌ی [آموزش دوباره](12-glossary.md#term-retrain). **feature store** جایی است که ویژگی‌ها یک بار تعریف می‌شوند و هم موقع آموزش هم موقع سرویس‌دهی از همان تعریف استفاده می‌کنند (تا نتیجه‌ی آموزش و سرویس با هم بخواند و ناهماهنگی پیش نیاید).
- **کی ارزش دارد:** وقتی چند مدل و چند تیم داری و ویژگی‌های مشترک و گران محاسبه می‌شوند. برای یک مدل سبک و یک سرویس، همان [manifest](12-glossary.md#term-manifest) و [registry](12-glossary.md#term-registry) ساده‌ی [فصل 9](09-model-lifecycle.md) کافی است.
- **اولین قدم:** ابزارهایی مثل MLflow (ثبت آزمایش و مدل)، Feast (feature store) و Evidently (پایش [drift](12-glossary.md#term-drift)) را مرور کن؛ همه متن‌باز و دارای مستندات‌اند (منابع).

### 4.6 ارزیابی در مقیاس

وقتی مدل مهم می‌شود، ارزیابی هم باید جدی شود:

- مجموعه‌ی test منجمد و نسخه‌بندی‌شده ([فصل 9](09-model-lifecycle.md)).
- بازه‌ی اطمینان برای تفاوت دو مدل (paired [bootstrap](12-glossary.md#term-bootstrap)؛ [فصل 8](08-calibration.md) و [پروژه](project/07-promotion-and-monitoring.md)).
- ارزیابی جدا برای زیرگروه‌ها، مثلاً بر اساس طول متن یا سال.
- پایش مداوم بعد از انتشار.

مثال برای «زیرگروه‌ها». فرض کن accuracy کل 0.90 است و 20٪ نظرها کوتاه (زیر 5 کلمه) هستند:

</div>

```text
group          share   accuracy
short texts     0.20     0.70
long texts      0.80     0.95
overall         0.20 * 0.70 + 0.80 * 0.95 = 0.14 + 0.76 = 0.90
```

<div dir="rtl">

عدد کل 0.90 خوب به نظر می‌رسد، ولی برای یک‌پنجم کاربران مدل در 30٪ موارد اشتباه می‌کند. یک مدل بزرگ‌تر ممکن است overall را از 0.90 به 0.91 ببرد و زیرگروه کوتاه را بدتر کند؛ بدون جدول زیرگروه این دیده نمی‌شود. زیرگروه‌ها را از روی ستون‌هایی که از قبل داری (طول، سال، منبع داده) بساز و برای هرکدام تعداد نمونه را هم گزارش کن، چون زیرگروه کوچک نتیجه‌ی نویزی می‌دهد.

قاعده‌ی کلی: **مدل بزرگ‌تر ارزیابی دقیق‌تر می‌خواهد، نه کمتر.**

</div>

<div dir="rtl">

<a id="sec-5"></a>

## 5. نمودار تصمیم

</div>

![نمودار تصمیم برای رفتن از مدل سبک به مدل سنگین‌تر](figures/ch11_decision.svg)

<div dir="rtl">

<a id="sec-6"></a>

## 6. چک‌لیست: «باید از مدل سبک فراتر بروم؟»

ردیف‌های 1 تا 4 همان چهار عدد بخش 1‌اند؛ ردیف‌های 5 و 6 آمادگی عملیاتی را می‌سنجند. فقط وقتی «بله» بگو که **همه‌ی** ردیف‌ها برقرار باشند.

| # | سؤال | معیار قابل‌اندازه‌گیری | آستانه‌ی نمونه ([threshold](12-glossary.md#term-threshold)؛ مال خودت را بگذار) |
|---|---|---|---|
| 1 | فاصله واقعی است؟ | سود مدل جدید نسبت به مدل سبک روی **همان test منجمد**، با بازه‌ی اطمینان (CI) bootstrap جفتی که 0 را شامل نشود | CI تفاوت معیار بالاتر از 0 |
| 2 | فاصله پول می‌ارزد؟ | سود × حجم × هزینه‌ی هر خطا از هزینه‌ی سالانه‌ی اجرای مدل بزرگ‌تر، بیشتر است | حساب در تمرین 2 |
| 3 | داده کافی است و به سقف رسیده؟ | تعداد نمونه‌ی برچسب‌خورده در هر کلاس کافی است و منحنی یادگیری (کیفیت بر حسب تعداد داده‌ی آموزش) تقریباً تخت شده (داده‌ی بیشتر دیگر کمک زیادی نمی‌کند) | بررسی در تمرین 1 |
| 4 | در بودجه جا می‌شود؟ | تأخیر p95 و اندازه‌ی مدل داخل بودجه‌ی سرویس | مثلاً زیر 50 میلی‌ثانیه و زیر 100 مگابایت (سرویس تو تعیین می‌کند) |
| 5 | می‌توانی نگهداری کنی؟ | نسخه‌بندی، shadow، rollback و پایش drift وجود دارند (فصل 9) | هر چهار تا پیش از انتشار اول |
| 6 | اول داده را درست کردی؟ | [نشت](12-glossary.md#term-leakage)، تکراری‌ها و [نویز برچسب](12-glossary.md#term-label-noise) بررسی شده‌اند (پروژه) | بله |

</div>

<div dir="rtl">

> **یادآوری: میانگین، median و percentile در این فصل**
>
> **چیست؟** فرض کن از 100 درخواست، 90 تا 10 میلی‌ثانیه و 10 تا 500 میلی‌ثانیه طول کشیده‌اند. میانگین، مجموع را بر تعداد تقسیم می‌کند. median عدد وسط است. p95 عددی است که 95 درصد درخواست‌ها با همان زمان یا سریع‌تر جواب گرفته‌اند (percentile 95). یعنی زمان‌ها را از کم به زیاد مرتب کن و عدد جایگاه 95 از 100 را بخوان.
>
> **چرا اینجا؟** در ردیف 4 چک‌لیست باید بودجه‌ی تأخیر ببندیم. اگر عدد غلط انتخاب شود، کاربرانی که کندترین جواب را می‌گیرند دیده نمی‌شوند.
>
> **چطور؟** میانگین: `0.9 × 10 + 0.1 × 500 = 59` میلی‌ثانیه. median برابر 10 است. p95 برابر 500 است، چون در فهرست مرتب‌شده 90 عدد اول 10 و بقیه 500‌اند و جایگاه 95 در میان 500‌هاست. یعنی یک نفر از هر ده نفر نیم ثانیه منتظر مانده. میانگین کندترین‌ها را پنهان می‌کند و median هم همین‌طور. دام رایج: بودجه‌ی تأخیر را روی میانگین نبند؛ آن را روی p95 (یا p99) ببند.
>
> برای جزئیات بیشتر: [فصل 1، میانگین در برابر median](01-stats-ml-fundamentals.md#mean-vs-median) و [percentile و quantile](01-stats-ml-fundamentals.md#quantile)
>
> **خودآزمایی:** اگر بودجه‌ی تأخیر 100 میلی‌ثانیه باشد و فقط میانگین را نگاه کنیم، مثال بالا قبول می‌شود یا رد؟ چرا این گمراه‌کننده است؟

<details>
<summary dir="rtl">جواب</summary>

<div dir="rtl">

قبول می‌شود، چون 59 از 100 کمتر است. ولی یک نفر از هر ده نفر 500 میلی‌ثانیه منتظر می‌ماند. p95 برابر 500 این مشکل را نشان می‌دهد و میانگین پنهانش می‌کند.

</div>

</details>

<a id="sec-7"></a>

## 7. اشتباه‌های رایج

- **مقایسه‌ی ناعادلانه:** مدل جدید را با دقت تنظیم می‌کنی و مدل سبک را با پیش‌فرض‌ها. یا هر کدام را روی test جدا می‌سنجی. هر دو باید روی یک test و با یک معیار سنجیده شوند.
- **تنظیم روی test:** بعد از هر آزمایش به test نگاه می‌کنی و بهترین را برمی‌داری. از validation استفاده کن و test را یک بار در پایان باز کن ([فصل 1](01-stats-ml-fundamentals.md#train-val-test)).
- **فقط accuracy:** در مسئله‌ی [نامتوازن](12-glossary.md#term-class-imbalance) accuracy فریبنده است؛ هزینه‌ی خطا را هم حساب کن ([فصل 8](08-calibration.md)).
- **نادیده گرفتن تأخیر یک درخواست:** زمان پیش‌بینی دسته‌ای (batch) با زمان یک درخواست فرق دارد. تمرین 3 نشان می‌دهد پیش‌بینی برای یک عنوان تکی، حتی در همین مدل سبک، بیش از ده میلی‌ثانیه (عمدتاً سربار کتابخانه) طول می‌کشد؛ برای همین در [فصل 9](09-model-lifecycle.md) مدل به [TypeScript](12-glossary.md#term-typescript) منتقل شد.
- **باور به «بزرگ‌تر یعنی بهتر» بدون آزمایش.** این فصل یک مثال مخالف نشان داد، نه یک قانون مخالف.

<a id="sec-8"></a>

## 8. تمرین‌ها

داده و کد همان است که بالا دیدی. حل همه‌ی تمرین‌ها در یک فایل است (`code/ch11_exercises.py`، در انتهای همین بخش).

**تمرین 1 (منحنی یادگیری).** مدل A را با 2 هزار، 10 هزار، 40 هزار و همه‌ی داده‌ی آموزش بساز و macro-F1 روی test را بگیر. آیا هنوز با داده‌ی بیشتر بهتر می‌شود؟ این به کدام ردیف چک‌لیست مربوط است؟

</div>

<details>
<summary dir="rtl">حل تمرین 1</summary>

<div dir="rtl">

`train.sample(n=n, random_state=SEED)` برای هر اندازه. خروجی اجرای واقعی:

</div>

```text
Exercise 1: training size -> macro-F1 on test
    2000 titles: macro-F1 = 0.448
   10000 titles: macro-F1 = 0.581
   40000 titles: macro-F1 = 0.647
   81252 titles: macro-F1 = 0.676
```

<div dir="rtl">

منحنی هنوز بالا می‌رود، ولی شیبش کم شده است: از 40 هزار به 81 هزار عنوان فقط حدود 0.03 بالا رفته است (0.647 به 0.676). (عدد آخر 0.676 با 0.682 جدول بخش 2 کمی فرق دارد، چون اینجا `sample` ترتیب داده را عوض می‌کند و `SGDClassifier` به ترتیب داده حساس است.)

برای ردیف 3 چک‌لیست: داده‌ی بیشتر هنوز کمی کمک می‌کند، پس قبل از رفتن سراغ مدل سنگین‌تر، جمع‌آوری برچسب بیشتر یک گزینه‌ی ارزان‌تر است.

</div>

</details>

<div dir="rtl">

**تمرین 2 (ارزش پولی).** فرض کن ماهانه یک میلیون عنوان داری و مدل جدیدی 2 درصد accuracy بیشتر می‌دهد. اگر هر خطا 0.01 واحد پول خرج داشته باشد، ماهانه چقدر صرفه‌جویی می‌شود؟ (اعداد فرضی‌اند.) این عدد را با هزینه‌ی ماهانه‌ی یک GPU مقایسه کن.

</div>

<details>
<summary dir="rtl">حل تمرین 2</summary>

<div dir="rtl">

محاسبه: `1_000_000 × 0.02 × 0.01`. خروجی اجرای واقعی:

</div>

```text
Exercise 2: 1,000,000 titles/month, +2% accuracy, 0.01 per error -> saves 200 per month
```

<div dir="rtl">

یعنی 200 واحد پول در ماه. اگر هزینه‌ی ماهانه‌ی فقط یک GPU از این بیشتر باشد، با این فرض‌ها ارزش ندارد. (هزینه‌ی GPU را خودت از ارائه‌دهنده‌ات بگیر؛ ما عددی نمی‌گوییم.) نکته: با حجم و هزینه‌ی خطای بیشتر نتیجه عوض می‌شود، پس این محاسبه را با اعداد واقعی خودت تکرار کن.

</div>

</details>

<div dir="rtl">

**تمرین 3 (تأخیر یک درخواست).** میانگین زمان `predict` برای **یک** عنوان را با 200 تکرار اندازه بگیر. چرا با زمان دسته‌ای بخش 2 فرق دارد؟

</div>

<details>
<summary dir="rtl">حل تمرین 3</summary>

<div dir="rtl">

یک حلقه‌ی 200 تایی با `model.predict([one])`. خروجی اجرای واقعی:

</div>

```text
Exercise 3: single-title predict, mean of 200 calls: 14.44 ms (accuracy of this model on test: 0.700)
```

<div dir="rtl">

در بخش 2 پیش‌بینی دسته‌ای برای هر هزار عنوان حدود 60 میلی‌ثانیه شد، اما یک عنوان تکی بیش از ده میلی‌ثانیه طول می‌کشد (در چند اجرای ما بین 13 و 45 میلی‌ثانیه، بسته به بار دستگاه). علت محتمل: سربار ثابت [pipeline](12-glossary.md#term-pipeline) و کتابخانه برای هر فراخوانی (فرضیه، اینجا پروفایل نکردیم). عدد دقیق هر بار فرق می‌کند؛ فقط مرتبه‌ی بزرگی معتبر است.

نتیجه‌ی عملی: اگر سرویس تو درخواست‌به‌درخواست جواب می‌دهد، تأخیر را **تکی** اندازه بگیر. همین دلیل است که در فصل 9 و پروژه، وزن‌ها به [JSON](12-glossary.md#term-json) رفتند و در TypeScript محاسبه شدند.

</div>

</details>

<div dir="rtl">

**تمرین 4 (جایی که درخت‌ها باید بدرخشند).** روی داده‌ی Telco فصل 8 با همان [split](12-glossary.md#term-split)، رگرسیون لجستیک و `HistGradientBoostingClassifier` را با roc_auc و [Brier](12-glossary.md#term-brier-score) مقایسه کن. (roc_auc: اگر یک نمونه‌ی مثبت و یک منفی را تصادفی برداریم، با چه احتمالی مدل به مثبت نمره‌ی بالاتر می‌دهد؛ 0.5 یعنی شانسی و 1 یعنی کامل، [فصل 1](01-stats-ml-fundamentals.md#roc-pr). Brier میانگین مربع خطای احتمال است و کمتر بهتر است، [فصل 8](08-calibration.md).) آیا نتیجه با انتظارت می‌خواند؟

</div>

<details>
<summary dir="rtl">حل تمرین 4</summary>

<div dir="rtl">

پیش‌پردازش یکسان از `ch08_data.py`، فقط مدل عوض می‌شود. خروجی اجرای واقعی:

</div>

```text
Exercise 4: Telco churn, test set
  logistic regression    roc_auc=0.8430  brier=0.1377
  HistGradientBoosting   roc_auc=0.8283  brier=0.1450
```

<div dir="rtl">

رگرسیون لجستیک هم roc_auc بالاتر (0.8430 در برابر 0.8283) و هم Brier بهتر (0.1377 در برابر 0.1450؛ کمتر یعنی بهتر) دارد. یعنی روی این داده و با تنظیم پیش‌فرض، درخت‌ها هیچ برتری‌ای نشان ندادند. این نتیجه مطلق نیست: تنظیم [hyperparameter](12-glossary.md#term-hyperparameter)ها ممکن است فاصله را عوض کند. مهم این است که بدون اندازه‌گیری نمی‌شد فهمید.

</div>

</details>

<details>
<summary dir="rtl">فایل کامل حل تمرین‌ها (<bdi>code/ch11_exercises.py</bdi>)</summary>

```python
"""Chapter 11 exercise solutions (run: uv run python code/ch11_exercises.py)."""
import time

from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression, SGDClassifier
from sklearn.metrics import accuracy_score, brier_score_loss, f1_score, roc_auc_score
from sklearn.pipeline import make_pipeline

from ch02_common import SEED, hashed_features, load_news, normalize_fa
from ch08_data import load_telco, make_preprocessor, split_three

news = load_news()
train, test = news["train"], news["test"]
for df in (train, test):
    df["norm"] = df.title.map(normalize_fa)
train = train.drop_duplicates("norm")
test = test[~test.norm.isin(set(train.norm))].reset_index(drop=True)


def light_model():
    return make_pipeline(hashed_features(2**18),
                         SGDClassifier(loss="log_loss", alpha=1e-6, max_iter=20, tol=None, random_state=SEED))


# Exercise 1: learning curve. Does the light model still improve with more data?
print("Exercise 1: training size -> macro-F1 on test")
for n in (2_000, 10_000, 40_000, len(train)):
    sub = train.sample(n=n, random_state=SEED)
    m = light_model().fit(sub.norm, sub.y)
    print(f"  {n:>6d} titles: macro-F1 = {f1_score(test.y, m.predict(test.norm), average='macro'):.3f}")

# Exercise 2: is a +2 point accuracy gain worth a bigger model? (hypothetical numbers, plain arithmetic)
titles_per_month = 1_000_000
gain = 0.02
cost_per_error = 0.01  # invented: 1 cent of manual work per wrong title
saved = titles_per_month * gain * cost_per_error
print(f"\nExercise 2: {titles_per_month:,} titles/month, +{gain:.0%} accuracy, "
      f"{cost_per_error} per error -> saves {saved:,.0f} per month")

# Exercise 3: latency of ONE title (what an API call pays), not a batch.
model = light_model().fit(train.norm, train.y)
one = test.norm.iloc[0]
runs = 200
t0 = time.perf_counter()
for _ in range(runs):
    model.predict([one])
per_call = (time.perf_counter() - t0) / runs * 1000
print(f"\nExercise 3: single-title predict, mean of {runs} calls: {per_call:.2f} ms "
      f"(accuracy of this model on test: {accuracy_score(test.y, model.predict(test.norm)):.3f})")

# Exercise 4: where trees belong. Tabular data (Telco churn, chapter 08): logistic regression vs
# gradient boosting on the same split. Same preprocessing; the model is the only difference.
X, y = load_telco()
X_train, X_cal, X_test, y_train, y_cal, y_test = split_three(X, y)
print("\nExercise 4: Telco churn, test set")
for name, clf in [("logistic regression", LogisticRegression(max_iter=1000)),
                  ("HistGradientBoosting", HistGradientBoostingClassifier(random_state=SEED))]:
    pipe = make_pipeline(make_preprocessor(X), clf).fit(X_train, y_train)
    p = pipe.predict_proba(X_test)[:, 1]
    print(f"  {name:22s} roc_auc={roc_auc_score(y_test, p):.4f}  brier={brier_score_loss(y_test, p):.4f}")
```

</details>

<div dir="rtl">

<a id="sec-9"></a>

## 9. جمع‌بندی

- هر پله‌ی بالاتر یک **فرضیه** است که باید روی همان test و همان معیار با پله‌ی قبل مقایسه شود.
- پیش از عوض کردن مدل، **ویژگی‌ها و داده** را بررسی کن؛ در آزمایش ما تغییر ویژگی (فشرده‌سازی با SVD) بیشتر از تغییر مدل اثر داشت.
- چک‌لیست بخش 6 را با اعداد خودت پر کن: فاصله‌ی واقعی، ارزش پولی، داده، بودجه، توان نگهداری.
- مدل سبک شکست نیست؛ نقطه‌ی شروعی است که **هر مدل بعدی باید از آن بهتر باشد**.

</div>

<div dir="rtl">

<a id="sec-10"></a>

## منابع

همه‌ی پیوندها در زمان نوشتن (7 دسامبر 2026) باز شدند.

</div>

<div dir="rtl">

- scikit-learn، `HistGradientBoostingClassifier`: <https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.HistGradientBoostingClassifier.html>
- scikit-learn، `TruncatedSVD`: <https://scikit-learn.org/stable/modules/generated/sklearn.decomposition.TruncatedSVD.html>
- scikit-learn، `NearestNeighbors`: <https://scikit-learn.org/stable/modules/generated/sklearn.neighbors.NearestNeighbors.html>
- LightGBM: <https://lightgbm.readthedocs.io/en/stable/>
- XGBoost: <https://xgboost.readthedocs.io/en/stable/>
- Grinsztajn, Oyallon, Varoquaux: Why do tree-based models still outperform deep learning on tabular data? <https://arxiv.org/abs/2207.08815>
- Zeng et al.: Are Transformers Effective for Time Series Forecasting? <https://arxiv.org/abs/2205.13504>
- Sentence Transformers: <https://sbert.net/>
- مدل `paraphrase-multilingual-MiniLM-L12-v2`: <https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2>
- مدل `multilingual-e5-small`: <https://huggingface.co/intfloat/multilingual-e5-small>
- مدل ParsBERT: <https://huggingface.co/HooshvareLab/bert-base-parsbert-uncased> ؛ مقاله: <https://arxiv.org/abs/2005.12515>
- FAISS (wiki): <https://github.com/facebookresearch/faiss/wiki>
- Hugging Face Transformers: <https://huggingface.co/docs/transformers/index>
- Snorkel، نظارت ضعیف: Ratner et al., Snorkel: Rapid Training Data Creation with Weak Supervision. <https://arxiv.org/abs/1711.10160>
- Google، Rules of Machine Learning: <https://developers.google.com/machine-learning/guides/rules-of-ml>
- Sculley et al.، Hidden Technical Debt in Machine Learning Systems: <https://papers.nips.cc/paper_files/paper/2015/hash/86df7dcfd896fcaf2674f757a2463eba-Abstract.html>
- MLflow: <https://mlflow.org/docs/latest/>
- Feast: <https://docs.feast.dev/>
- Evidently: <https://docs.evidentlyai.com/>
- ONNX Runtime: <https://onnxruntime.ai/docs/>
- Nixtla statsforecast: <https://nixtlaverse.nixtla.io/statsforecast/index.html>

</div>

<!-- nav-footer -->
---

<div dir="rtl">

قبلی: [چالش 7 — مدل جدید بیاید یا نه؟ promotion، rollback و مانیتورینگ](project/07-promotion-and-monitoring.md) · [فهرست دوره](README.md) · بعدی: [واژه‌نامه](12-glossary.md)

<sub>[یادستان](https://yaadestan.com) — <bdi>https://yaadestan.com</bdi></sub>

</div>
<!-- /nav-footer -->

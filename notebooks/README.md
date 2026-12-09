<div dir="rtl">

# دوره‌ی ویدیویی: یادگیری ماشین سبک

برای هر قسمت ویدیو یک notebook آماده است که در Colab اجرا می‌شود. توضیح‌های داخل notebook کوتاه‌اند
و فقط نکته‌های هر قدم را یادآوری می‌کنند؛ توضیح کامل در ویدیو و در [متن آموزش](https://yaadestan.github.io/light-ml-tutorial/) است.

- 37 قسمت، در مجموع حدود 16 ساعت و 58 دقیقه.
- اول سلول **Setup** را اجرا کن: هر notebook **کاملاً مستقل** است (نیازی به `git clone` مخزن ندارد)؛ توابع کمکی مورد نیاز را از داخل خود notebook استخراج می‌کند، بسته‌های لازم را نصب می‌کند و داده‌ها را مستقیم از منبع اصلی دانلود و با SHA-256 بررسی می‌کند.
- اگر Setup گفت Restart session بزن، از منوی Runtime همین کار را بکن و Setup را دوباره اجرا کن (یعنی نسخه‌ی قدیمی یک کتابخانه به‌روز شد).
- هر notebook جدا اجرا می‌شود و به قسمت قبلی نیازی ندارد.


### شروع و پایتون برای داده

| قسمت | عنوان | مدت تقریبی | Colab |
|---|---|---|---|
| 01 | Colab و اولین مدل: rule در برابر آمار در برابر مدل | 25 دقیقه | [باز کن](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/01-colab-and-first-model.ipynb) |
| 02 | پایتون برای برنامه‌نویس TypeScript و numpy | 25 دقیقه | [باز کن](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/02-python-numpy.ipynb) |
| 03 | DataFrame با pandas و polars، و نمودار | 25 دقیقه | [باز کن](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/03-dataframes-and-plots.ipynb) |

### فصل 1: آمار و مبانی ML

| قسمت | عنوان | مدت تقریبی | Colab |
|---|---|---|---|
| 04 | آمار توصیفی: میانگین، پراکندگی، صدک و همبستگی | 30 دقیقه | [باز کن](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/04-descriptive-stats.ipynb) |
| 05 | احتمال، Bayes و sigmoid | 25 دقیقه | [باز کن](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/05-probability-bayes-sigmoid.ipynb) |
| 06 | n-gram: متن را عدد کنیم | 20 دقیقه | [باز کن](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/06-ngrams.ipynb) |
| 07 | Split، leakage، overfitting و cross-validation | 30 دقیقه | [باز کن](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/07-split-leakage-overfitting.ipynb) |
| 08 | معیارهای ارزیابی، baseline و seasonality | 30 دقیقه | [باز کن](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/08-metrics-and-baselines.ipynb) |

### فصل 2: طبقه‌بندی متن

| قسمت | عنوان | مدت تقریبی | Colab |
|---|---|---|---|
| 09 | طبقه‌بندی متن با n-gram و هش (داده‌ی خبر ~90MB؛ اجرای اول چند دقیقه) | 30 دقیقه | [باز کن](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/09-ngram-text-classification.ipynb) |
| 10 | abstain و تحلیل احساس فارسی | 30 دقیقه | [باز کن](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/10-abstain-and-persian-sentiment.ipynb) |
| 11 | SMS اسپم، threshold و بازبینی انسانی | 25 دقیقه | [باز کن](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/11-sms-spam-threshold.ipynb) |

### فصل 3: تطبیق فازی و entity resolution

| قسمت | عنوان | مدت تقریبی | Colab |
|---|---|---|---|
| 12 | شباهت رشته‌ها و تطبیق فازی نام‌های فارسی | 28 دقیقه | [باز کن](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/12-string-similarity.ipynb) |
| 13 | dedupe و خوشه‌بندی نام‌های فارسی | 15 دقیقه | [باز کن](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/13-persian-dedupe.ipynb) |
| 14 | entity resolution روی Abt-Buy: blocking و خوشه‌بندی | 25 دقیقه | [باز کن](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/14-entity-resolution-abt-buy.ipynb) |

### فصل 4: تشخیص ناهنجاری

| قسمت | عنوان | مدت تقریبی | Colab |
|---|---|---|---|
| 15 | تشخیص ناهنجاری: مبانی با PM2.5 تهران | 25 دقیقه | [باز کن](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/15-anomaly-detection-basics.ipynb) |
| 16 | ناهنجاری‌های واقعی و baseline هر ایستگاه | 25 دقیقه | [باز کن](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/16-real-extremes-and-stations.ipynb) |
| 17 | ناهنجاری روی NAB با برچسب واقعی | 30 دقیقه | [باز کن](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/17-nab-benchmark.ipynb) |

### فصل 5: پیش‌بینی سری زمانی

| قسمت | عنوان | مدت تقریبی | Colab |
|---|---|---|---|
| 18 | پیش‌بینی: baselineها و backtest (اجرای اول backtest حدود 5 دقیقه) | 30 دقیقه | [باز کن](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/18-forecasting-baselines-backtest.ipynb) |
| 19 | ETS، رویدادها و forecast gate (backtest حدود 2 دقیقه) | 30 دقیقه | [باز کن](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/19-ets-events-and-gate.ipynb) |
| 20 | بازه‌ی پیش‌بینی و پوشش واقعی (اجرای اول حدود 5 دقیقه) | 25 دقیقه | [باز کن](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/20-prediction-intervals.ipynb) |

### فصل 6: رفتار تکرارشونده

| قسمت | عنوان | مدت تقریبی | Colab |
|---|---|---|---|
| 21 | تشخیص رفتار تکرارشونده با تلورانس | 25 دقیقه | [باز کن](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/21-recurring-events-cadence.ipynb) |
| 22 | رفتار تکرارشونده روی داده‌ی واقعی (داده‌ی ~0.5GB) | 30 دقیقه | [باز کن](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/22-cadence-on-real-data.ipynb) |

### فصل 7: quantile و سقف پیشنهادی

| قسمت | عنوان | مدت تقریبی | Colab |
|---|---|---|---|
| 23 | پیشنهاد سقف با quantile | 30 دقیقه | [باز کن](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/23-quantile-suggestions.ipynb) |
| 24 | سطح هشدار آلودگی هوا با quantile | 25 دقیقه | [باز کن](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/24-quantile-alerts-pm25.ipynb) |

### فصل 8: calibration

| قسمت | عنوان | مدت تقریبی | Colab |
|---|---|---|---|
| 25 | احتمال‌هایی که بشود به آن‌ها اعتماد کرد | 25 دقیقه | [باز کن](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/25-calibration-basics.ipynb) |
| 26 | آستانه از روی هزینه، shadow mode و پایش calibration (داده‌ی ~0.5GB) | 35 دقیقه | [باز کن](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/26-calibration-threshold-shadow.ipynb) |

### فصل 9: چرخه‌ی عمر مدل

| قسمت | عنوان | مدت تقریبی | Colab |
|---|---|---|---|
| 27 | نسخه‌بندی داده، champion/challenger و shadow | 30 دقیقه | [باز کن](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/27-versioning-and-promotion.ipynb) |
| 28 | drift، حریم خصوصی و export مدل | 30 دقیقه | [باز کن](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/28-drift-privacy-export.ipynb) |

### فصل 10 و 11: پروژه‌ی پایانی و قدم بعد

| قسمت | عنوان | مدت تقریبی | Colab |
|---|---|---|---|
| 29 | پروژه‌ی capstone: مسیریاب نظرها (حدود 2 دقیقه) | 35 دقیقه | [باز کن](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/29-capstone-review-router.ipynb) |
| 30 | کِی مدل سبک کافی است؟ (داده‌ی خبر ~90MB؛ چند دقیقه) | 25 دقیقه | [باز کن](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/30-when-light-is-enough.ipynb) |

### پروژه‌ی واقعی: سرویس triage نظرها

| قسمت | عنوان | مدت تقریبی | Colab |
|---|---|---|---|
| P1 | پروژه‌ی واقعی: داده‌ی خام کثیف (داده‌ی ~0.5GB) | 30 دقیقه | [باز کن](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/p1-messy-data.ipynb) |
| P2 | پروژه‌ی واقعی: برچسب، نشت داده و نویز (داده‌ی ~0.5GB) | 30 دقیقه | [باز کن](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/p2-labels-and-leakage.ipynb) |
| P3 | پروژه‌ی واقعی: تقسیم زمانی و baselineها (داده‌ی ~0.5GB) | 25 دقیقه | [باز کن](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/p3-split-and-baselines.ipynb) |
| P4 | پروژه‌ی واقعی: threshold از روی هزینه و calibration (داده‌ی ~0.5GB) | 25 دقیقه | [باز کن](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/p4-threshold-and-calibration.ipynb) |
| P5 | پروژه‌ی واقعی: تحلیل خطا و drift (داده‌ی ~0.5GB) | 25 دقیقه | [باز کن](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/p5-errors-and-drift.ipynb) |
| P6 | پروژه‌ی واقعی: کوچک‌کردن مدل و آماده‌سازی برای سرویس (داده‌ی ~0.5GB) | 30 دقیقه | [باز کن](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/p6-package-and-serve.ipynb) |
| P7 | پروژه‌ی واقعی: promotion، rollback و مانیتورینگ (داده‌ی ~0.5GB) | 35 دقیقه | [باز کن](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/p7-promotion-and-monitoring.ipynb) |

## برای نگه‌داری

notebookها از روی اسکریپت‌های `tools/build_*.py` ساخته می‌شوند (با `tools/nbkit.py`) و همه بدون خروجی ذخیره شده‌اند.
بعد از تغییر در کد فصل‌ها:

</div>

```bash
uv run --with nbformat python notebooks/tools/build_04-descriptive-stats.py      # rebuild one notebook
uv run --with nbclient --with ipykernel --with nbformat --with river --with skl2onnx --with onnxruntime python notebooks/tools/nbkit.py run notebooks/*.ipynb  # execute all, report failures
uv run --with nbformat python notebooks/tools/make_index.py                         # rewrite this index
```

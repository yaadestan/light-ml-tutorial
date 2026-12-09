<div dir="rtl">

# چالش 6 — مدل را کوچک کنیم و در یک سرویس TypeScript بنشانیم

</div>

<div dir="rtl">

> **هدف:** مدلی که در Python آموزش دیده را به یک فایل [JSON](../12-glossary.md#term-json) حدود 80 کیلوبایتی تبدیل کنیم، آن را در یک سرویس Node/[TypeScript](../12-glossary.md#term-typescript) اجرا کنیم، و با تست خودکار ثابت کنیم که جواب سرویس با جواب Python یکی است.

[برگشت به نقشه‌ی پروژه](README.md) · [چالش قبل: تحلیل خطا و drift](05-errors-and-drift.md)

<a id="sec-1"></a>

## ماجرا

بک‌اند شرکت با TypeScript نوشته شده است. تیم زیرساخت نمی‌خواهد برای یک مدل کوچک یک سرویس Python جدا، یک صف و یک Docker image نگه‌داری کند. پرسش این است: «آیا می‌شود مدل را همان‌جا در Node اجرا کرد؟».

برای یک [مدل خطی](../12-glossary.md#term-linear-model) جواب بله است، به شرط اینکه سه خطر را کنترل کنیم:

- اندازه‌ی مدل
- تفاوت ظریف بین دو زبان
- رفتار سرویس در برابر ورودی بد

<a id="sec-2"></a>

## مفاهیم این فصل

- **مدل خطی چیست؟** مدل ما (یک مدل خطی، مثل [LogisticRegression](../12-glossary.md#term-logistic-regression)) برای هر [ویژگی](../12-glossary.md#term-feature) یک **وزن** دارد. امتیاز یک نظر را این‌طور حساب می‌کنیم:
  - وزن‌های ویژگی‌هایی را که در نظر هست جمع می‌کنیم.
  - یک عدد ثابت اضافه می‌کنیم ([intercept](../12-glossary.md#term-weight)، یعنی همان bias).
  - یعنی `امتیاز = مجموع وزن‌ها + intercept`.
  - بعد با تابع [sigmoid](../12-glossary.md#term-sigmoid) امتیاز را به احتمال تبدیل می‌کنیم. sigmoid هر عدد را به بازه‌ی 0 تا 1 می‌برد. جزئیات: [مبانی، sigmoid](../01-stats-ml-fundamentals.md#sigmoid).
  - مثال با عددهای فرضی: اگر «سرد» وزن `+2` داشته باشد و «عالی» وزن `-3`، نظری که فقط «سرد» دارد امتیاز `+2` می‌گیرد. امتیاز بالا یعنی «شکایت‌بودن محتمل‌تر»، پس این نظر به سمت «منفی» (شکایت) می‌رود.
  - نتیجه: مدل در عمل فقط **یک فهرست از اعداد** است و اجرای آن چند خط کد است.
- **[pruning](../12-glossary.md#term-pruning) (هرس):** وزن‌هایی که قدر مطلقشان کوچک است تقریباً اثری ندارند. صفرشان می‌کنیم و فقط وزن‌های مهم را نگه می‌داریم.
  - مثال (عددهای فرضی): وزن‌های `0.9200`، `-0.3100`، `0.0450`، `0.0004` و `-0.0001` با آستانه‌ی `0.01` به سه وزن غیرصفر می‌رسند و دو تای آخر حذف می‌شوند. اگر مدل 262144 وزن داشته باشد و بیشترشان کوچک باشند، فایل بسیار کوچک‌تر می‌شود.
  - خطر: آستانه‌ی خیلی بزرگ وزن‌های مفید را هم می‌برد. پس بعد از هرس، دقت را دوباره روی validation می‌سنجیم و بزرگ‌ترین آستانه‌ای را نگه می‌داریم که افت قابل‌چشم‌پوشی دارد.
- **[quantization](../12-glossary.md#term-quantization) (کوانتیزه‌کردن):** به‌جای یک عدد اعشاری 8 بایتی برای هر وزن، فقط یک عدد صحیح بین منفی 127 و مثبت 127 نگه می‌داریم. در حافظه‌ی باینری هر عدد بین `-127` تا `+127` فقط 1 بایت است (`int8`) و در فایل متنی JSON هم عددهای کوتاه 1 تا 3 رقمی خیلی کمتر از اعشاری‌های 16 رقمی جا می‌گیرند. برای همه‌ی وزن‌ها یک ضریب مقیاس مشترک هم ذخیره می‌کنیم.
  - ضریب مقیاس: `scale = بزرگ‌ترین |وزن| ÷ 127`.
  - هر وزن را بر `scale` تقسیم و به نزدیک‌ترین عدد صحیح گرد می‌کنیم.
  - مثال: وزن `0.35` با مقیاس `0.1535` می‌شود `2.28` که به `2` گرد می‌شود؛ در بازگشت `2 × 0.1535 = 0.307` می‌گیریم؛ یک خطای کوچک گردکردن در ازای کوچک شدن شدید فایل.
- **[hashing trick](../12-glossary.md#term-hashing-trick):** هر [n-gram](../12-glossary.md#term-ngram) با یک تابع [hash](../12-glossary.md#term-hash) به یکی از 262144 خانه نگاشت می‌شود. پس لازم نیست فهرست کلمه‌ها را در مدل نگه داریم.
  - هزینه‌اش «برخورد» (collision) است: دو n-gram متفاوت ممکن است به یک خانه بیفتند و وزن مشترک بگیرند. اگر 100,000 n-gram متفاوت را در 262144 خانه بریزیم (مثل پرتاب تصادفی 100 هزار توپ در 262 هزار سطل)، حدود 32٪ آن‌ها خانه‌شان را با n-gram دیگری شریک‌اند. معمولاً چون بیشترشان نادر و کم‌اثرند، دقت کم تغییر می‌کند؛ ولی با خانه‌های کمتر این اثر بزرگ‌تر می‌شود. جزئیات: [فصل 2](../02-text-classification.md). برای اینکه TypeScript همان خانه را بسازد، باید همان تابع hash ([MurmurHash3](../12-glossary.md#term-murmurhash)) را دقیقاً با همان جزئیات پیاده کنیم.
- **[parity test](../12-glossary.md#term-parity-test):** تستی که ثابت می‌کند دو پیاده‌سازی (Python و TypeScript) روی همان ورودی همان خروجی را می‌دهند. ما یک فایل **[golden](../12-glossary.md#term-golden-samples)** (طلایی) می‌سازیم: چند صد متن، به‌علاوه‌ی احتمالی که Python برایشان حساب کرده. TypeScript باید دقیقاً همان احتمال‌ها را بدهد.
- **[idempotent](../12-glossary.md#term-idempotent) بودن:** اگر یک درخواست دوبار برسد (مثلاً retry شبکه)، جواب یکی است و هیچ حالتی عوض نمی‌شود. مثل فشردن دکمه‌ی «روشن» یک چراغ که از قبل روشن است. سرویس ما فقط یک تابع خالص از متن است، پس این ویژگی رایگان است.
- **چرا JSON و نه [ONNX](../12-glossary.md#term-onnx)؟** در [فصل 9](../09-model-lifecycle.md#onnx) ONNX را دیدیم، قالب استانداردی که مدل را در زبان‌های دیگر اجرا می‌کند. برای یک مدل خطی لازم نیست، به دو دلیل:
  - یک کتابخانه‌ی اجرایی بزرگ به سرویس اضافه می‌کند.
  - پیش‌پردازش متن (نرمال‌سازی و hash) را باز هم باید خودمان در TypeScript بنویسیم.
  - با JSON تمام منطق در کمتر از 150 خط کد (`router.ts`) می‌ماند که می‌شود خواند و تست کرد.
  - اگر مدل بزرگ‌تر و غیرخطی بود، ONNX انتخاب بهتری می‌شد.
- **Node و TypeScript:** Node نسخه‌ی 24 فایل‌های `.ts` را مستقیم اجرا می‌کند. فقط «نوع‌ها» را حذف می‌کند. سینتکس‌های مخصوص TypeScript که کد تولید می‌کنند (مثل `enum` یا نوشتن `private` در پارامتر constructor) پشتیبانی نمی‌شوند. همین باعث شد در `router.ts` ویژگی‌ها را صریحاً تعریف کنیم.

</div>

<!-- data-box: snappfood-comments -->

<div dir="rtl">

**داده‌ها.** دانلود و بررسی [SHA-256](../12-glossary.md#term-sha-256) با یک دستور انجام می‌شود (اسکریپت‌ها خودشان هم در صورت نبودن داده آن را می‌گیرند). جزئیات هر مجموعه‌داده:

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

<div dir="rtl">

اگر دانلود خودکار جواب نداد (فیلتر، proxy، آفلاین)، فایل‌ها را با مرورگر از «Direct file URL» بگیر و دقیقاً در مسیر `data/<name>/` بگذار؛ بعد `uv run python code/get_data.py --verify` را اجرا کن تا هش فایل‌ها چک شود.

</div>

<!-- /data-box -->

<div dir="rtl">

<a id="prune-quantize"></a>

## قدم اول: آموزش، هرس، کوانتیزه و خروجی JSON

اسکریپت `p06_package.py` سه کار می‌کند:

- مدل [champion](../12-glossary.md#term-champion-challenger) را آموزش می‌دهد (روی داده‌ی 2020 تا 2022).
- [threshold](../12-glossary.md#term-threshold) را با کمترین هزینه روی [validation](../12-glossary.md#term-train-val-test) انتخاب می‌کند.
- وزن‌ها را هرس و کوانتیزه می‌کند.

> **یادآوری: sigmoid و امتیاز مدل در این فصل**
>
> **چیست؟** مدل خطی ابتدا یک «امتیاز» می‌سازد: جمع وزن‌های ویژگی‌های حاضر به‌علاوه‌ی intercept. امتیاز هر عددی می‌تواند باشد. sigmoid آن را به احتمالی بین 0 و 1 می‌برد: `1 / (1 + exp(-z))`. امتیاز 0 می‌شود 0.5. امتیاز مثبت بزرگ نزدیک 1 می‌شود و امتیاز منفی بزرگ نزدیک 0.
>
> **یک مثال کوچک.** نظری امتیاز 0 می‌گیرد. sigmoid می‌دهد 0.5. نظر دیگری امتیاز منفی 4 می‌گیرد و sigmoid حدود 0.02 می‌دهد.
>
> **چرا اینجا؟** سرویس TypeScript باید دقیقاً همین تبدیل را انجام دهد، وگرنه احتمال‌ها با Python فرق می‌کنند و تست parity رد می‌شود. همچنین هرس و کوانتیزه کردن وزن‌ها امتیاز را کمی عوض می‌کند و باید بدانیم این تغییر چطور به احتمال می‌رسد.
>
> **چطور؟** در کد `Xm @ W + bias` امتیاز را می‌سازد و `1 / (1 + np.exp(-z))` همان sigmoid است. threshold ما 0.14 است (آستانه‌ی هزینه‌ی چالش 4). با معکوس sigmoid، این معادل امتیازی حدود منفی 1.8 است (`ln(0.14 / 0.86)` که 0.86 همان `1 - 0.14` است). یعنی هر نظری که امتیازش از حدود منفی 1.8 بالاتر باشد، به پشتیبانی می‌رود. چون sigmoid صعودی است، مقایسه‌ی امتیاز با منفی 1.8 و مقایسه‌ی احتمال با 0.14 نتیجه‌ی یکسان می‌دهند. بعد از هرس و int8، بیشترین فاصله‌ی احتمال یک نظر با مدل کامل 0.114 شد (در خروجی پایین‌تر می‌بینی). دام: خروجی را «احتمال کاملاً درست» ندان؛ در بخش «خواندن خروجی» همین فصل می‌بینی که `p` فقط یک امتیاز مرتب‌شده است.
>
> برای جزئیات بیشتر: [فصل 1، sigmoid و log-odds](../01-stats-ml-fundamentals.md#sigmoid)
>
> **خودآزمایی:** اگر امتیاز یک نظر 0 باشد، با threshold برابر 0.14 نظر به پشتیبانی می‌رود یا نه؟
>
> <details>
> <summary dir="rtl">جواب</summary>
>
> <div dir="rtl">
>
> می‌رود. sigmoid در امتیاز 0 برابر 0.5 است و 0.5 از 0.14 بزرگ‌تر است.
>
> </div>
>
> </details>

**هر مرحله‌ی کوچک‌سازی را با هزینه‌ی واقعی روی validation می‌سنجیم.** «هزینه» همان معیار [چالش 4](04-threshold-and-calibration.md) است: هر هشدار اشتباه 1 واحد و هر شکایت از دست‌رفته 8 واحد (عددهای ساختگی خودمان). بزرگ‌ترین هرسی را می‌پذیریم که هزینه را بیش از 0.5٪ بالا نبرد.

</div>

```python
"""Project chapter 6: make the model small and export it for the TypeScript service.

Steps: train the champion, prune near-zero weights, quantize to int8, write model.json + golden.json,
and prove that a pure-Python scorer working from the JSON gives the same probabilities as scikit-learn.
Run: uv run python code/project/p06_package.py      (needs p03_split_baselines.py first)
"""
import gzip
import json
import sys
import time
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.utils import murmurhash3_32

sys.path.insert(0, str(Path(__file__).resolve().parent))
import plib  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
sp = pd.read_parquet(plib.OUT / "split_sample.parquet")
tr, va, te = (sp[sp.split == k] for k in ("train", "val", "test"))
va, te = va[va.rating != 6], te[te.rating != 6]
Xtr, Xva, Xte = (plib.featurize(d.norm) for d in (tr, va, te))
yv, yt = va.y.to_numpy(), te.y.to_numpy()
C_FP, C_FN = 1.0, 8.0                                  # the invented costs of challenge 4
cost = lambda y, flag: float(C_FP * ((flag == 1) & (y == 0)).sum() + C_FN * ((flag == 0) & (y == 1)).sum()) / len(y) * 1000

model = LogisticRegression(C=4, max_iter=300).fit(Xtr, tr.y)
grid = np.linspace(0.02, 0.98, 97)
pv = model.predict_proba(Xva)[:, 1]
tau = float(grid[int(np.argmin([cost(yv, (pv >= t).astype(int)) for t in grid]))])   # cost-optimal on validation
print(f"champion trained on {len(tr)} rows; decision threshold (lowest validation cost): {tau:.2f}")

w, b = model.coef_[0], float(model.intercept_[0])
nz = int((w != 0).sum())
joblib.dump(model, plib.OUT / "model_sklearn.joblib")
print(f"weights: {len(w)} slots, {nz} non-zero | scikit-learn pickle {(plib.OUT / 'model_sklearn.joblib').stat().st_size / 1e6:.2f} MB")


def decisions(Xm, W, bias):
    p = 1 / (1 + np.exp(-(Xm @ W + bias)))
    return p, (p >= tau).astype(int)


p_full, d_full = decisions(Xte, w, b)
print(f"full model on test: cost/1000 {cost(yt, d_full):.1f}, F1 {plib.prf(yt, d_full)[2]:.3f}")

# ---- prune: drop weights with a tiny absolute value; keep the biggest pruning that costs <= 0.5% on VALIDATION ----
base_val = cost(yv, decisions(Xva, w, b)[1])
chosen = 0.0
print("\nprune threshold | kept weights | validation cost/1000 (full model: %.1f)" % base_val)
for min_abs in (0.0, 0.02, 0.05, 0.1, 0.2, 0.3, 0.5):
    keep = np.abs(w) > min_abs
    c = cost(yv, decisions(Xva, np.where(keep, w, 0.0), b)[1])
    print(f"  |w| > {min_abs:<4}   {int(keep.sum()):9d}      {c:.1f}")
    if c <= base_val * 1.005:
        chosen = min_abs
keep = np.abs(w) > chosen
index = np.flatnonzero(keep)
scale = float(np.abs(w[index]).max() / 127)
q = np.round(w[index] / scale).astype(int)                 # int8 range [-127, 127]
w_q = np.zeros_like(w)
w_q[index] = q * scale
p_q, d_q = decisions(Xte, w_q, b)
print(f"\nchosen prune threshold {chosen}: {len(index)} weights kept; int8 scale {scale:.5f}")
print(f"after prune + int8 on test: cost/1000 {cost(yt, d_q):.1f} (full {cost(yt, d_full):.1f}), "
      f"decisions that changed {np.mean(d_q != d_full):.4f}, max |p - p_full| {np.abs(p_q - p_full).max():.4f}")

# ---- write the artifact ---------------------------------------------------------------------------------------------
artifact = {"name": "review-triage", "version": "1.0.0", "features": "v1", "nFeatures": plib.N_FEATURES,
            "intercept": b, "scale": scale, "index": index.tolist(), "q": q.tolist(), "threshold": tau,
            "trainedOn": f"{tr.ts.min():%Y-%m-%d}..{tr.ts.max():%Y-%m-%d}", "trainRows": int(len(tr))}
path = plib.OUT / "model.json"
path.write_text(json.dumps(artifact, separators=(",", ":")), encoding="utf-8")
print(f"model.json: {path.stat().st_size / 1e3:.0f} KB")
print(f"model.json gzip: {len(gzip.compress(path.read_bytes())) / 1e3:.0f} KB")

# ---- a Python scorer that reads ONLY the JSON (the reference for the TypeScript twin) --------------------
art = json.loads(path.read_text(encoding="utf-8"))
dense = np.zeros(art["nFeatures"])
dense[art["index"]] = np.array(art["q"]) * art["scale"]
hasher = plib.make_hasher()


def score(texts):
    z = hasher.transform([plib.prepare(t) for t in texts]) @ dense + art["intercept"]
    return 1 / (1 + np.exp(-z))


# ---- golden samples: tricky inputs + real test comments, with the probabilities Python computes ----------------
tricky = ["غذا عالی بود، ممنون!", "غذا سرد بود و دیر رسید", "كيفيت بد بود ۱۲۳", "می\u200cخواستم بگم  افتضاح بود", "", "   ", "!!!",
          "عالییییییی", "good food, bad delivery", "سرد😡😡", "İstanbul kebab", "ab" * 400, "خیلی بد " * 80, "٠١٢٣ ۴۵۶۷ 89", "ي" * 5]
golden_texts = tricky + te.text.sample(300, random_state=plib.SEED).tolist()
golden = [{"text": t, "p": float(p)} for t, p in zip(golden_texts, score(golden_texts))]
# Hash vectors computed by scikit-learn: the TypeScript MurmurHash3 must reproduce them exactly.
hash_inputs = ["", "a", "hello", "c: ک", "w:عالی", "w:خیلی بد", "c:ال", "تست ۱۲۳", "x" * 37]
hashes = [{"s": s_, "h": int(murmurhash3_32(s_, seed=0, positive=False))} for s_ in hash_inputs]
(plib.OUT / "golden.json").write_text(json.dumps({"samples": golden, "hashes": hashes}, ensure_ascii=False), encoding="utf-8")
print(f"golden.json: {len(golden)} samples, {len(hashes)} hash vectors")
p_ref = score(te.text.tolist())
print(f"JSON-only Python scorer vs in-memory pruned+int8 model on {len(te)} test rows: max |diff| = {np.abs(p_ref - p_q).max():.2e}")

# ---- speed and memory (order of magnitude only; the numbers vary between machines) ---------------------------
sample = te.text.sample(500, random_state=plib.SEED).tolist()
t0 = time.perf_counter()
for t in sample:
    model.predict_proba(hasher.transform([plib.prepare(t)]))
t_sk = (time.perf_counter() - t0) / len(sample) * 1000
t0 = time.perf_counter()
for t in sample:
    score([t])
t_js = (time.perf_counter() - t0) / len(sample) * 1000
print(f"single-comment latency in Python: scikit-learn {t_sk:.2f} ms | JSON scorer {t_js:.2f} ms (the TypeScript twin is timed in bench.ts)")
```

<div dir="rtl">

چند نکته برای خواندن کد:

- `Xm @ W + bias` ضرب ماتریسی است. برای هر نظر، وزن ویژگی‌های حاضر را جمع می‌کند و عدد ثابت را اضافه می‌کند.
- `1 / (1 + np.exp(-z))` همان sigmoid است.
- `np.abs(w) > min_abs` یک ماسک درست/نادرست می‌سازد.
- `np.where(keep, w, 0.0)` وزن‌های حذف‌شده را صفر می‌کند.
- `np.flatnonzero(keep)` شماره‌ی جایگاه وزن‌های باقی‌مانده را می‌دهد. فقط همین‌ها در JSON ذخیره می‌شوند.
- `np.round(w / scale)` وزن را به نزدیک‌ترین عدد صحیح گرد می‌کند.
- `joblib.dump` مدل کامل را برای مقایسه و فصل بعد روی دیسک می‌نویسد.
- `murmurhash3_32` همان تابع hash خود scikit-learn است و مقدارهایش «پاسخ درست» تست TypeScript می‌شوند.
- `gzip.compress` فقط برای اندازه‌گیری حجم فشرده است.

خروجی:

</div>

```text
champion trained on 150000 rows; decision threshold (lowest validation cost): 0.14
weights: 262144 slots, 210682 non-zero | scikit-learn pickle 2.10 MB
full model on test: cost/1000 116.9, F1 0.817

prune threshold | kept weights | validation cost/1000 (full model: 123.1)
  |w| > 0.0       210682      123.1
  |w| > 0.02      112013      123.1
  |w| > 0.05       63060      123.2
  |w| > 0.1        31176      123.3
  |w| > 0.2        13825      123.5
  |w| > 0.3         8805      123.7
  |w| > 0.5         4901      124.1

chosen prune threshold 0.3: 8805 weights kept; int8 scale 0.15355
after prune + int8 on test: cost/1000 118.1 (full 116.9), decisions that changed 0.0044, max |p - p_full| 0.1141
model.json: 81 KB
model.json gzip: 30 KB
golden.json: 315 samples, 9 hash vectors
JSON-only Python scorer vs in-memory pruned+int8 model on 53074 test rows: max |diff| = 0.00e+00
single-comment latency in Python: scikit-learn 1.15 ms | JSON scorer 0.80 ms (the TypeScript twin is timed in bench.ts)
```

<div dir="rtl">

### خواندن خروجی

</div>

![معماری بسته‌بندی مدل در پایتون و اجرای سرویس در Node/TypeScript](../figures/p06_export_architecture.svg)

<div dir="rtl">

مدل 262144 جایگاه دارد که 210682 تایش غیرصفر است. فایل [pickle](../12-glossary.md#term-pickle) در [scikit-learn](../12-glossary.md#term-scikit-learn) حدود 2.1 مگابایت می‌شود.

**هرس تقریباً بی‌هزینه است.** حتی اگر همه‌ی وزن‌هایی را که قدر مطلقشان تا 0.3 است حذف کنیم، هزینه روی validation فقط از 123.1 به 123.7 می‌رسد (حدود 0.5٪ بیشتر) و تنها 8805 وزن می‌ماند.

**اندازه‌ی فایل.** بعد از کوانتیزه‌کردن به int8، فایل `model.json` فقط **81 کیلوبایت** است. با gzip به 30 کیلوبایت می‌رسد. gzip همان فشرده‌سازی‌ای است که سرور وب معمولاً روی پاسخ‌ها اعمال می‌کند.

</div>

![اندازه و F1 مدل کامل، هرس‌شده و هرس‌شده با int8: اندازه 26 برابر کوچک‌تر و F1 تقریباً ثابت](../figures/p06_quantize_tradeoff.png)

<div dir="rtl">

**اثر روی test:**

- هزینه‌ی هر 1000 نظر از 116.9 به 118.1 می‌رود.
- 0.44٪ از تصمیم‌ها عوض می‌شود.
- بیشترین فاصله‌ی احتمال یک نظر منفرد با مدل کامل 0.114 است.

این فاصله برای یک نظر مرزی ممکن است تصمیم را عوض کند. برای همین هزینه‌ی کلی را معیار گرفتیم و نه فاصله‌ی تک‌تک احتمال‌ها.

آستانه‌ی تصمیم (0.14) هم داخل `model.json` ذخیره می‌شود (فیلد `threshold`). پس وزن‌ها و آستانه همیشه با هم نسخه‌بندی می‌شوند و سرویس به عددی بیرون از فایل مدل نیاز ندارد.

**چرا مدل calibrate‌شده را export نکردیم؟** در [چالش 4](04-threshold-and-calibration.md) calibration را آزمودیم، ولی اینجا همان مدل خام را بسته‌بندی می‌کنیم. دلیلش این است:

- آستانه‌ی 0.14 مستقیم روی احتمال‌های **خام** و روی validation پیدا شده است. پس برای همین امتیازها درست تنظیم شده و به calibration نیاز ندارد.
- در چالش 4 calibration هزینه را فقط حدود 4٪ کم کرد (121 به 116)، و مدل خام با آستانه‌ی validation هم به 117 رسید. این فایده‌ی کوچک به‌اندازه‌ی یک نگاشت اضافه در فایل JSON نیست. نگاشت isotonic یک تابع پله‌ای است و باید هم در Python و هم در TypeScript پیاده شود و با golden test برابری‌اش را ثابت کنیم.
- معنی‌اش برای کاربر سرویس: عدد `p` خروجی یک **امتیاز** است، نه یک احتمال کاملاً درست. فقط برای مقایسه با `threshold` همین فایل خوب است. آن را به مشتری به شکل «90٪ مطمئنیم» نشان نده.

اگر روزی calibration را اضافه کنی، آستانه را هم دوباره روی احتمال‌های calibrate‌شده‌ی validation انتخاب کن (نظری: `1/9`)، چون آستانه‌ی 0.14 مال امتیاز خام است.

یک نکته: [F1](../12-glossary.md#term-f1) این اسکریپت (0.817) از 0.861 چالش‌های 3 و 5 کمتر است. دلیلش این است که آن عدد با threshold بهترین F1 (0.43) بود. اینجا threshold هزینه (0.14) را گذاشته‌ایم که عمداً شکایت‌های بیشتری می‌فرستد و [precision](../12-glossary.md#term-precision) را پایین می‌آورد ([چالش 4](04-threshold-and-calibration.md)).

سطر آخر: یک [scorer](../12-glossary.md#term-scorer) پایتونی که **فقط از `model.json` می‌خواند** دقیقاً همان احتمال‌های مدل هرس‌شده را می‌دهد (اختلاف صفر روی 53074 نظر). این scorer مرجع TypeScript است.

سرعت یک نظر در Python:

- با sklearn حدود 1 میلی‌ثانیه (در اجراهای ما بین 0.5 و 1.2).
- با scorer مبتنی بر JSON حدود 0.8 میلی‌ثانیه (در اجراهای ما بین 0.35 و 0.8).

این اعداد بین ماشین‌ها و اجراها تا حدود دو برابر فرق می‌کنند. فقط مرتبه‌ی بزرگی و نسبت دو عدد مهم است.

<a id="sec-4"></a>

## قدم دوم: کد TypeScript

برای اجرای این بخش Node نسخه‌ی 24 یا بالاتر لازم است ([فصل 0](../00-setup.md)). با `node --version` در ترمینال چک کن؛ باید `v24` یا بالاتر چاپ شود.

سه فایل داریم: `router.ts` (هسته‌ی امتیازدهی)، `server.ts` (سرویس [HTTP](../12-glossary.md#term-http)) و `router.test.ts` (تست‌ها).

> **یادآوری: نرمال‌سازی و n-gram در این فصل**
>
> **چیست؟** نرمال‌سازی یعنی چند شکل نوشتن را به یک شکل برسانیم (مثلاً ي عربی به ی فارسی، نیم‌فاصله به فاصله، رقم فارسی به لاتین). n-gram تکه‌ی پشت‌سرهم از متن است، مثلاً هر 2 تا 4 نویسه‌ی داخل کلمه، و هر کلمه‌ی تنها و هر جفت کلمه. هر n-gram با hash به یک ستون می‌رود.
>
> **یک مثال کوچک.** کلمه‌ی «می‌شود» با نیم‌فاصله یک رشته است. بعد از نرمال‌سازی دو کلمه‌ی «می» و «شود» می‌شود. n-gram‌هایشان فرق می‌کند، پس اگر یکی از دو طرف این مرحله را انجام ندهد، ستون‌ها فرق می‌کنند.
>
> **چرا اینجا؟** مدل در Python از n-gram‌های متن نرمال‌شده یاد گرفته است. اگر TypeScript حتی یک نویسه را متفاوت نرمال کند، n-gram‌ها عوض می‌شوند، در ستون دیگری می‌افتند و وزن دیگری می‌گیرند. جواب‌ها آرام آرام از Python دور می‌شوند و کسی متوجه نمی‌شود.
>
> **چطور؟** `router.ts` همان سه مرحله را تکرار می‌کند: `normalize`، کاهش حرف‌های تکراری و برش به 400 نویسه، و بعد n-gram و hash. یکی از تست‌ها همین را می‌سنجد: ورودی با ي عربی، رقم‌های فارسی و نیم‌فاصله باید به «کیفیت 123 می شود» تبدیل شود. golden test هم 315 نمونه و 9 بردار hash دارد تا هر تفاوتی را فوراً نشان دهد. توجه: ترتیب مهم است. اگر اول برش بدهیم و بعد نرمال کنیم، متن کوتاه‌شده با Python فرق می‌کند.
>
> برای جزئیات بیشتر: [فصل 1، ZWNJ و نرمال‌سازی](../01-stats-ml-fundamentals.md#zwnj) و [n-gram](../01-stats-ml-fundamentals.md#ngram)
>
> **خودآزمایی:** چرا نباید نرمال‌سازی را فقط در Python نگه داریم و در سرویس نادیده بگیریم؟
>
> <details>
> <summary dir="rtl">جواب</summary>
>
> <div dir="rtl">
>
> چون مدل روی متن نرمال‌شده آموزش دیده است. بدون نرمال‌سازی، سرویس ورودی‌ای می‌دهد که مدل هرگز ندیده و احتمال‌ها اشتباه می‌شوند.
>
> </div>
>
> </details>

`router.ts` شش چیز را دقیقاً مثل Python انجام می‌دهد:

- نرمال‌سازی
- کوتاه‌کردن حرف‌های تکراری (collapse): «عالیییی» می‌شود «عالیی»
- برش به 400 نویسه
- ساخت n-gram‌ها
- MurmurHash3
- جمع وزن‌ها

اگر TypeScript را می‌شناسی، این جدول را رد کن و مستقیم برو سراغ کد. اگر بیشتر Python بلدی، این جدول برای خواندن TypeScript کافی است. لازم نیست هر خط را حفظ کنی؛ هدف دیدن «همان کار Python با نوشتار دیگر» است.

| Python | TypeScript |
|---|---|
| `def f(x: str) -> int:` | `function f(x: string): number {` (تایپ بعد از نام می‌آید و بلوک‌ها با `{ }` هستند) |
| `d.get(k, 0)` روی dict | `m.get(k) ?? 0` روی `Map` (`??` یعنی «اگر خالی بود این را بگذار») |
| `for w in words:` | `for (const w of words) {` |
| `import x` | `import { x } from "..."`؛ `export` یعنی «از بیرون فایل قابل استفاده است» |
| `re.compile("...")` | `/.../gu` ([regex](../12-glossary.md#term-regex) بین دو `/` نوشته می‌شود) |
| `list[str]` | `string[]` (فهرستی از رشته‌ها)؛ `type X = {...}` فقط شکل یک شیء را توصیف می‌کند |

در بخش MurmurHash3، عملگرهای `<<`، `>>>` و `^` عمل‌های بیتی روی اعداد 32 بیتی‌اند. لازم نیست آن‌ها را بفهمی. همین تابع را با تست خودکار (پایین‌تر) در برابر scikit-learn می‌سنجیم.

</div>

```typescript
// The scoring core of the review-triage service. It must give the SAME probability as the Python
// scorer (code/project/p06_package.py): same normalization, same features, same hashing.
import { readFileSync } from "node:fs";

export type Artifact = {
  name: string;
  version: string;
  features: string;
  nFeatures: number;
  intercept: number;
  scale: number;
  index: number[];
  q: number[];
  threshold: number;
  trainedOn: string; // training date range, e.g. "2020-01-01..2022-12-31" (informational)
  trainRows: number;
};

export type Decision = { p: number; route: "support" | "auto"; modelVersion: string };

// ---- 1) text preparation (mirror of plib.normalize + collapse_repeats + [:400]) ----------------
const CHAR_MAP: Record<string, string> = {
  "ي": "ی", "ى": "ی", "ك": "ک", "\u200c": " ", "\u200d": " ",
};
const PERSIAN_DIGITS = "۰۱۲۳۴۵۶۷۸۹";
const ARABIC_DIGITS = "٠١٢٣٤٥٦٧٨٩";
const JUNK = /[ً-ْـ]/gu;
const NOT_WORD = /[^ء-غف-يپچژکگی0-9a-z ]/gu;

function asciiDigit(ch: string): string {
  const p = PERSIAN_DIGITS.indexOf(ch);
  if (p >= 0) return String(p);
  const a = ARABIC_DIGITS.indexOf(ch);
  return a >= 0 ? String(a) : ch;
}

export function normalize(text: string): string {
  let t = Array.from(text).map(asciiDigit).join("").toLowerCase();
  t = Array.from(t).map((ch) => CHAR_MAP[ch] ?? ch).join("");
  t = t.replace(JUNK, "").replace(NOT_WORD, " ").replace(/ +/g, " ");
  return t.trim();
}

export function prepare(text: string): string {
  return normalize(text).replace(/(.)\1{2,}/gsu, "$1$1").slice(0, 400);
}

// ---- 2) features v1: char 2-4 grams inside words + words + word bigrams ---------------------------------
export function analyzer(norm: string): string[] {
  const words = norm ? norm.split(" ") : [];
  const feats: string[] = [];
  for (const w of words) {
    const padded = Array.from(` ${w} `); // code points, like Python string indexing
    for (const n of [2, 3, 4]) {
      for (let i = 0; i + n <= padded.length; i++) feats.push("c:" + padded.slice(i, i + n).join(""));
    }
  }
  for (const w of words) feats.push("w:" + w);
  for (let i = 0; i + 1 < words.length; i++) feats.push("w:" + words[i] + " " + words[i + 1]);
  return feats;
}

// ---- 3) MurmurHash3 x86 32-bit, seed 0, signed result (what scikit-learn's HashingVectorizer uses) -----------
export function murmur3(str: string, seed = 0): number {
  const data = new TextEncoder().encode(str);
  let h = seed >>> 0;
  const nblocks = data.length >> 2;
  for (let i = 0; i < nblocks; i++) {
    let k = data[4 * i] | (data[4 * i + 1] << 8) | (data[4 * i + 2] << 16) | (data[4 * i + 3] << 24);
    k = Math.imul(k, 0xcc9e2d51);
    k = (k << 15) | (k >>> 17);
    k = Math.imul(k, 0x1b873593);
    h ^= k;
    h = (h << 13) | (h >>> 19);
    h = (Math.imul(h, 5) + 0xe6546b64) | 0;
  }
  let k1 = 0;
  const tail = nblocks * 4;
  switch (data.length & 3) {
    case 3: k1 ^= data[tail + 2] << 16; // falls through
    case 2: k1 ^= data[tail + 1] << 8; // falls through
    case 1:
      k1 ^= data[tail];
      k1 = Math.imul(k1, 0xcc9e2d51);
      k1 = (k1 << 15) | (k1 >>> 17);
      k1 = Math.imul(k1, 0x1b873593);
      h ^= k1;
  }
  h ^= data.length;
  h ^= h >>> 16;
  h = Math.imul(h, 0x85ebca6b);
  h ^= h >>> 13;
  h = Math.imul(h, 0xc2b2ae35);
  h ^= h >>> 16;
  return h | 0;
}

// ---- 4) the model ---------------------------------------------------------------------------------------------
export class TriageModel {
  private readonly weights = new Map<number, number>();
  private readonly a: Artifact;

  // No "parameter property" shorthand: Node strips types but does not compile TypeScript-only syntax.
  constructor(a: Artifact) {
    this.a = a;
  }

  static load(path: string): TriageModel {
    const a = JSON.parse(readFileSync(path, "utf8")) as Artifact;
    if (a.features !== "v1" || a.index.length !== a.q.length) throw new Error("unsupported or corrupt model file");
    return new TriageModel(a).init();
  }

  init(): this {
    this.a.index.forEach((idx, i) => this.weights.set(idx, this.a.q[i] * this.a.scale));
    return this;
  }

  get version(): string {
    return this.a.version;
  }

  score(text: string): number {
    const x = new Map<number, number>();
    for (const f of analyzer(prepare(text))) {
      const h = murmur3(f);
      const idx = Math.abs(h) % this.a.nFeatures; // abs of the signed hash, like scikit-learn
      x.set(idx, (x.get(idx) ?? 0) + (h >= 0 ? 1 : -1)); // alternate_sign
    }
    let sq = 0;
    for (const v of x.values()) sq += v * v;
    const norm = Math.sqrt(sq) || 1; // empty text: all-zero vector, avoid dividing by zero
    let z = this.a.intercept;
    for (const [idx, v] of x) z += (v / norm) * (this.weights.get(idx) ?? 0);
    return 1 / (1 + Math.exp(-z));
  }

  route(text: string): Decision {
    const p = this.score(text);
    return { p, route: p >= this.a.threshold ? "support" : "auto", modelVersion: this.a.version };
  }
}
```

<div dir="rtl">

چند نکته‌ی ریز که اگر درست نباشند، سرویس بی‌صدا جواب متفاوت می‌دهد:

- در JavaScript طول یک ایموجی (`"😡".length`) برابر `2` است (چون JS بر اساس واحدهای UTF-16 می‌شمارد)، ولی در Python برابر `1` است. اگر نظر ایموجی داشته باشد، برش متن و ساخت n-gram بین دو زبان از هم جدا می‌شود. با `Array.from(text)` ایموجی‌ها هم مثل Python یک نویسه (code point) شمرده می‌شوند. (بعد از [نرمال‌سازی](../12-glossary.md#term-normalization) ایموجی‌ها حذف می‌شوند، ولی این کد برای ورودی خام هم باید درست باشد.)
- MurmurHash3 بیت‌به‌بیت پیاده شده و خروجی آن **عدد علامت‌دار 32 بیتی** است؛ scikit-learn از قدر مطلق این عدد برای انتخاب خانه و از علامتش برای علامت مقدار استفاده می‌کند (`alternate_sign`).
- یک نظر خالی بردار صفر می‌دهد. طول بردار صفر است و تقسیم بر صفر خطا می‌دهد، پس `|| 1` گذاشته‌ایم.

سرویس HTTP برنامه‌ای است که روی یک **پورت** (مثلاً 8099) منتظر درخواست می‌ماند. مثل پیشخوان یک مغازه که مشتری‌ها به آن مراجعه می‌کنند. هر درخواست دو چیز دارد:

- یک **متد**: `GET` برای خواندن و `POST` برای فرستادن داده.
- یک مسیر، مثل `/route`.

هر پاسخ هم یک **کد وضعیت** دارد که می‌گوید چه شد:

- 200 یعنی موفق.
- 4xx یعنی خطای کلاینت (ورودی بد).
- 5xx یعنی خطای سرور.

کدهای این سرویس را در فهرست بعد از کد می‌بینی ([HTTP](../12-glossary.md#term-http)).

</div>

```typescript
// A tiny HTTP service around the model. Run:  node code/project/service/server.ts [port]
//   port        optional, 1..65535, default 8080
//   MODEL_PATH  optional environment variable: path of model.json (default: outputs/project/model.json)
// POST /route  {"text": "..."}  ->  {"p": 0.93, "route": "support", "modelVersion": "1.0.0"}
// GET  /health ->  {"status": "ok", "modelVersion": "1.0.0"}
// Stop with Ctrl+C (SIGINT) or SIGTERM: running requests finish, then the process exits.
import { createServer, type Server, type ServerResponse } from "node:http";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { TriageModel } from "./router.ts";

export const MAX_TEXT_CHARS = 5000;
// The body cap follows the text cap: in the worst case every UTF-16 unit of the text is sent as a
// \uXXXX escape (6 bytes; json.dump does this to every Persian letter), plus room for the JSON around it.
export const MAX_BODY_BYTES = MAX_TEXT_CHARS * 6 + 1024; // protects memory without rejecting a valid comment

function send(res: ServerResponse, status: number, body: unknown, headers: Record<string, string> = {}): void {
  const data = JSON.stringify(body);
  res.writeHead(status, { "content-type": "application/json; charset=utf-8", "content-length": Buffer.byteLength(data), ...headers });
  res.end(data);
}

export function createService(model: TriageModel): Server {
  const server = createServer((req, res) => {
    const path = (req.url ?? "").split("?")[0]; // the query string is not part of the route
    if (path === "/health") {
      if (req.method !== "GET") return send(res, 405, { error: "method_not_allowed" }, { allow: "GET" });
      return send(res, 200, { status: "ok", modelVersion: model.version });
    }
    if (path !== "/route") return send(res, 404, { error: "not_found" });
    if (req.method !== "POST") return send(res, 405, { error: "method_not_allowed" }, { allow: "POST" });
    // Media type only: case-insensitive, parameters (charset) ignored, "application/jsonp" is not JSON.
    const mediaType = (req.headers["content-type"] ?? "").split(";")[0].trim().toLowerCase();
    if (mediaType !== "application/json") return send(res, 415, { error: "json_required" });

    const chunks: Buffer[] = [];
    let size = 0;
    let rejected = false;
    req.on("error", () => {
      rejected = true; // the client reset or aborted the connection: nobody is left to answer
      chunks.length = 0;
    });
    req.on("data", (c: Buffer) => {
      size += c.length;
      if (size > MAX_BODY_BYTES && !rejected) {
        rejected = true;
        send(res, 413, { error: "body_too_large" });
        req.destroy(); // stop reading: never buffer an unbounded body
      } else if (!rejected) chunks.push(c);
    });
    req.on("end", () => {
      if (rejected) return;
      let body: unknown;
      try {
        body = JSON.parse(Buffer.concat(chunks).toString("utf8"));
      } catch {
        return send(res, 400, { error: "invalid_json" });
      }
      const text = (body as { text?: unknown } | null)?.text;
      if (typeof text !== "string") return send(res, 422, { error: "text_must_be_a_string" });
      if (text.length > MAX_TEXT_CHARS) return send(res, 413, { error: "text_too_long" });
      send(res, 200, model.route(text)); // pure function of the text: retries and duplicates are harmless
    });
  });
  server.requestTimeout = 5000; // never wait forever for a slow client
  server.headersTimeout = 3000;
  return server;
}

// Strict port parsing: Number("abc") would be NaN and Number("") 0 (a random port), so validate the text.
export function parsePort(arg: string | undefined): number {
  const text = arg ?? "8080";
  const port = /^\d{1,5}$/.test(text) ? Number(text) : NaN;
  if (!(port >= 1 && port <= 65535)) throw new Error(`invalid port ${JSON.stringify(text)}: use a whole number from 1 to 65535`);
  return port;
}

const isMain = process.argv[1] && fileURLToPath(import.meta.url) === process.argv[1];
if (isMain) {
  const fail = (message: string): never => {
    console.error(`error: ${message}`);
    process.exit(2);
  };
  const here = dirname(fileURLToPath(import.meta.url));
  const modelPath = process.env.MODEL_PATH ?? join(here, "..", "..", "..", "outputs", "project", "model.json");
  let port = 8080;
  try {
    port = parsePort(process.argv[2]);
  } catch (e) {
    fail((e as Error).message);
  }
  let model: TriageModel | undefined;
  try {
    model = TriageModel.load(modelPath);
  } catch (e) {
    fail(`cannot load the model from ${modelPath} (${(e as Error).message}). Run p06_package.py first or set MODEL_PATH.`);
  }
  const server = createService(model as TriageModel);
  server.on("error", (e: NodeJS.ErrnoException) => fail(`cannot listen on port ${port}: ${e.code ?? e.message}`));
  server.listen(port, () => console.log(`triage service on :${port}, model ${(model as TriageModel).version}`));

  // Graceful shutdown on Ctrl+C (SIGINT) and SIGTERM: stop accepting, finish running requests, then exit.
  let stopping = false;
  const shutdown = (signal: string): void => {
    if (stopping) return process.exit(1); // second signal: stop now
    stopping = true;
    console.log(`${signal} received, finishing running requests`);
    server.close(() => process.exit(0));
    server.closeIdleConnections();
    setTimeout(() => process.exit(1), 10_000).unref(); // a stuck request must not block shutdown forever
  };
  process.on("SIGTERM", () => shutdown("SIGTERM"));
  process.on("SIGINT", () => shutdown("SIGINT"));
}
```

<div dir="rtl">

سرویس چند محافظ ساده دارد که هر کدام جلوی یک خطر واقعی را می‌گیرد:

- **ورودی نامعتبر** در مرز سیستم رد می‌شود: JSON خراب (400)، `text` که رشته نیست (422)، متن بیش از 5000 نویسه (413)، نوع محتوای اشتباه (415)، متد اشتباه (405).
- **بدنه‌ی بزرگ:** سرویس بیش از `MAX_BODY_BYTES` بایت از بدنه را نمی‌خواند و اتصال را قطع می‌کند؛ پس یک کلاینت بدخواه نمی‌تواند حافظه را پر کند. این سقف از سقف متن می‌آید: اگر هر حرف به شکل `\uXXXX` فرستاده شود (همان کاری که `json.dump` با فارسی می‌کند)، هر حرف 6 بایت است. پس سقف بدنه `5000 × 6 + 1024` یعنی حدود 31 کیلوبایت است. اگر سقف بدنه را مثلاً 16 کیلوبایت می‌گذاشتیم، متن فارسی بیش از 2728 حرف رد می‌شد، حتی با اینکه زیر 5000 نویسه بود.
- **timeout:** `requestTimeout` و `headersTimeout` جلوی کلاینت‌های کند را می‌گیرند.
- **خاموشی تمیز:** با `Ctrl+C` (سیگنال `SIGINT`) یا `SIGTERM` درخواست‌های در حال اجرا تمام می‌شوند و بعد فرایند بسته می‌شود. بعد از 10 ثانیه، اگر درخواستی گیر کرده باشد، فرایند به‌زور بسته می‌شود. سیگنال دوم هم فوراً می‌بندد.
- **مسیر و متد:** `?x=1` ته آدرس نادیده گرفته می‌شود. متد اشتباه روی `/health` و `/route` پاسخ 405 با هدر `Allow` می‌گیرد. نوع محتوا باید دقیقاً `application/json` باشد (بزرگی و کوچکی حرف و `charset` مهم نیست؛ `application/jsonp` رد می‌شود).
- **ورودی خط فرمان:** پورت باید عدد صحیح 1 تا 65535 باشد؛ وگرنه سرویس با یک پیام روشن بسته می‌شود. فایل مدل از متغیر محیطی `MODEL_PATH` خوانده می‌شود و اگر نباشد، `outputs/project/model.json` است.
- **حریم خصوصی:** متن نظر لاگ نمی‌شود.

<a id="explain-prediction"></a>

**پاسخ سرویس دلیل ندارد.** `route` فقط `p`، مسیر (`support` یا `auto`) و نسخه‌ی مدل را برمی‌گرداند و هیچ توضیحی درباره‌ی دلیل تصمیم نمی‌دهد. اپراتور پشتیبانی «support» می‌بیند ولی نمی‌داند مدل به کدام قسمت نظر واکنش نشان داده است. این را در سرویس پیاده نکرده‌ایم، ولی افزودنش ساده است و دلیلش خود مدل خطی است:

- امتیاز نظر دقیقاً جمع سهم ویژگی‌هاست: `z = intercept + مجموع (مقدار ویژگی × وزن)`. حلقه‌ی آخر `score` در `router.ts` همین سهم‌ها را یکی‌یکی جمع می‌زند.
- اگر هر سهم را به‌جای فقط جمع‌کردن، همراه نام ویژگی (مثلاً `w:سرد`) در یک فهرست نگه داریم، می‌توانیم فهرست را مرتب کنیم و در پاسخ یک فیلد اختیاری مثل `reasons` با چند ویژگی بالاترین سهم مثبت (آن‌هایی که نظر را به سمت «شکایت» برده‌اند) و شاید یکی دو سهم منفی برگردانیم. بهتر است فقط ویژگی‌های کلمه‌ای (پیشوند `w:`) را نشان بدهیم، چون تکه‌ی حرفی مثل `c:بد ` برای آدم‌ها خوانا نیست.

برای اپراتور سه فایده دارد:

- در چند ثانیه می‌بیند چه کلمه‌ای نظر را فرستاده است و تصمیم می‌گیرد زود جوابش را بدهد یا ردش کند.
- خطاهای شناخته‌شده را زود می‌شناسد: اگر دلیل فقط «ناراضی» باشد و نظر «هیچ وقت ناراضی نبودم» باشد، مدل نفی را نفهمیده است (چالش 5) و اپراتور می‌داند نباید به این هشدار اعتماد کند.
- اعتماد به سرویس بیشتر می‌شود و بازخورد اپراتور («این دلیل بی‌ربط بود») مواد خام تحلیل خطای بعدی است.

چند احتیاط:

- سهم‌ها در مقیاس امتیاز (log-odds) هستند، نه احتمال، و فقط می‌گویند مدل چه چیزی را دیده، نه اینکه چرا مشتری ناراضی بوده است.
- به‌خاطر hashing، دو n-gram که در یک خانه افتاده‌اند وزن مشترک دارند؛ و n-gram با وزن هرس‌شده سهم صفر دارد. پس فهرست دلیل‌ها فقط تقریبی است و باید جمع سهم‌ها را با همان `model.json` بسنجیم.
- دلیل‌ها تکه‌هایی از متن مشتری‌اند. همان قاعده‌ی «متن نظر لاگ نمی‌شود» برای آن‌ها هم برقرار است.
- فیلد جدید باید اختیاری و افزودنی باشد تا کلاینت‌های قدیمی نشکنند، و باید در قرارداد پاسخ ثبت شود. یک تست parity هم لازم است: `intercept` به‌علاوه‌ی مجموع همه‌ی سهم‌ها باید برابر امتیاز `z` شود.
- تعداد دلیل‌ها را محدود کن (مثلاً 3) تا اندازه‌ی پاسخ و زمان مرتب‌سازی کم بماند.

یک نکته‌ی ساختاری هم هست: `createService` فقط سرور را می‌سازد و گوش نمی‌دهد. شرط `isMain` پایین فایل فقط وقتی `listen` را صدا می‌زند که فایل را مستقیم با `node server.ts` اجرا کرده باشیم. به همین دلیل تست‌ها می‌توانند همین فایل را `import` کنند و سرور را روی یک پورت آزاد (`listen(0)`) بالا بیاورند، بدون اینکه سرور دومی راه بیفتد.

حالا تست‌ها:

</div>

```typescript
// Run:  node --test code/project/service/router.test.ts   (after p06_package.py created outputs/project/model.json)
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import type { AddressInfo } from "node:net";
import { dirname, join } from "node:path";
import { after, before, describe, test } from "node:test";
import { fileURLToPath } from "node:url";
import { createService, MAX_BODY_BYTES, MAX_TEXT_CHARS, parsePort } from "./server.ts";
import { murmur3, normalize, prepare, TriageModel } from "./router.ts";

const out = join(dirname(fileURLToPath(import.meta.url)), "..", "..", "..", "outputs", "project");
const model = TriageModel.load(join(out, "model.json"));
const golden = JSON.parse(readFileSync(join(out, "golden.json"), "utf8")) as {
  samples: { text: string; p: number }[];
  hashes: { s: string; h: number }[];
};

describe("parity with Python", () => {
  test("MurmurHash3 matches scikit-learn", () => {
    for (const { s, h } of golden.hashes) assert.equal(murmur3(s), h, `hash of ${JSON.stringify(s)}`);
  });

  test("probabilities match on every golden sample", () => {
    let maxDiff = 0;
    for (const g of golden.samples) maxDiff = Math.max(maxDiff, Math.abs(model.score(g.text) - g.p));
    assert.ok(maxDiff < 1e-9, `max difference ${maxDiff}`);
  });
});

describe("text preparation", () => {
  test("Arabic letters, ZWNJ and digits are unified", () => {
    assert.equal(normalize("كيفيت ۱۲۳ می\u200cشود"), "کیفیت 123 می شود");
  });
  test("repeated letters are collapsed and long text is cut", () => {
    assert.equal(prepare("عالییییی"), "عالیی");
    assert.equal(prepare("a".repeat(1000)).length, 2);
    assert.equal(prepare("ab ".repeat(500)).length, 400);
  });
  test("empty input does not crash and is deterministic", () => {
    assert.equal(model.score(""), model.score("   "));
    assert.equal(model.score("!!!"), model.score(""));
  });
});

describe("HTTP service", () => {
  const server = createService(model);
  let base = "";
  before(async () => {
    await new Promise<void>((ok) => server.listen(0, "127.0.0.1", ok));
    base = `http://127.0.0.1:${(server.address() as AddressInfo).port}`;
  });
  after(() => {
    server.close();
    server.closeAllConnections(); // do not wait for fetch keep-alive sockets
  });

  const post = (body: string, type = "application/json") =>
    fetch(`${base}/route`, { method: "POST", headers: { "content-type": type }, body });

  test("routes a clear complaint to support and praise to auto", async () => {
    const bad = await (await post(JSON.stringify({ text: "غذا سرد و بیات بود، افتضاح" }))).json();
    const good = await (await post(JSON.stringify({ text: "عالی بود، ممنون" }))).json();
    assert.equal(bad.route, "support");
    assert.equal(good.route, "auto");
    assert.equal(bad.modelVersion, model.version);
  });

  test("same request, same answer (safe to retry)", async () => {
    const a = await (await post(JSON.stringify({ text: "دیر رسید" }))).json();
    const b = await (await post(JSON.stringify({ text: "دیر رسید" }))).json();
    assert.deepEqual(a, b);
  });

  test("rejects bad input at the boundary", async () => {
    assert.equal((await post("{not json")).status, 400);
    assert.equal((await post(JSON.stringify({ text: 5 }))).status, 422);
    assert.equal((await post(JSON.stringify({ text: "x".repeat(6000) }))).status, 413);
    assert.equal((await post("{}", "text/plain")).status, 415);
    assert.equal((await fetch(`${base}/route`)).status, 405);
    assert.equal((await fetch(`${base}/nope`)).status, 404);
  });

  test("routing details: query string, 405 with Allow, exact media type", async () => {
    assert.equal((await fetch(`${base}/health?x=1`)).status, 200);
    const wrong = await fetch(`${base}/health`, { method: "POST" });
    assert.equal(wrong.status, 405);
    assert.equal(wrong.headers.get("allow"), "GET");
    assert.equal((await fetch(`${base}/route`)).headers.get("allow"), "POST");
    assert.equal((await post("{\"text\":\"x\"}", "Application/JSON; charset=utf-8")).status, 200); // case-insensitive
    assert.equal((await post("{\"text\":\"x\"}", "application/jsonp")).status, 415);
  });

  test("the longest allowed text fits the body cap even when every letter is sent as a 6-byte escape", async () => {
    const BS = String.fromCharCode(92); // the backslash that starts a JSON unicode escape
    const letter = String.fromCharCode(0x0639); // a Persian letter: json.dump sends it as 6 ASCII bytes
    const escaped = (n: number) => `{"text":"${(BS + "u0639").repeat(n)}"}`;
    assert.ok(Buffer.byteLength(escaped(MAX_TEXT_CHARS)) <= MAX_BODY_BYTES, "body cap is smaller than the text cap");
    const ok = await post(escaped(MAX_TEXT_CHARS));
    assert.equal(ok.status, 200);
    assert.deepEqual(await ok.json(), model.route(letter.repeat(MAX_TEXT_CHARS)));
    const tooLong = await post(escaped(MAX_TEXT_CHARS + 1));
    assert.equal(tooLong.status, 413);
    assert.equal(((await tooLong.json()) as { error: string }).error, "text_too_long");
  });

  test("a huge body is refused (413, or the connection is cut)", async () => {
    // The server stops reading after MAX_BODY_BYTES (~31 KB), so the client may see either the 413 or a reset connection.
    const outcome = await post(JSON.stringify({ text: "x".repeat(40_000) })).then((r) => r.status, () => "reset");
    assert.ok(outcome === 413 || outcome === "reset", String(outcome));
  });

  test("port argument is validated", () => {
    assert.equal(parsePort(undefined), 8080);
    assert.equal(parsePort("8099"), 8099);
    for (const bad of ["abc", "", "0", "70000", "80.5", "-1", "1e3"]) assert.throws(() => parsePort(bad), /invalid port/, bad);
  });

  test("health endpoint", async () => {
    const h = await (await fetch(`${base}/health`)).json();
    assert.deepEqual(h, { status: "ok", modelVersion: model.version });
  });
});
```

<div dir="rtl">

اجرای تست‌ها (بعد از اجرای `p06_package.py`):

<div dir="ltr">

```bash
node --test code/project/service/router.test.ts
```

</div>

</div>

```text
▶ parity with Python
  ✔ MurmurHash3 matches scikit-learn (0.8806ms)
  ✔ probabilities match on every golden sample (52.0881ms)
✔ parity with Python (54.0203ms)
▶ text preparation
  ✔ Arabic letters, ZWNJ and digits are unified (0.2008ms)
  ✔ repeated letters are collapsed and long text is cut (0.5074ms)
  ✔ empty input does not crash and is deterministic (0.2031ms)
✔ text preparation (1.2294ms)
▶ HTTP service
  ✔ routes a clear complaint to support and praise to auto (37.891ms)
  ✔ same request, same answer (safe to retry) (5.8777ms)
  ✔ rejects bad input at the boundary (12.2187ms)
  ✔ routing details: query string, 405 with Allow, exact media type (6.3226ms)
  ✔ the longest allowed text fits the body cap even when every letter is sent as a 6-byte escape (6.649ms)
  ✔ a huge body is refused (413, or the connection is cut) (2.9963ms)
  ✔ port argument is validated (0.8499ms)
  ✔ health endpoint (6.6585ms)
✔ HTTP service (96.7142ms)
ℹ tests 13
ℹ suites 3
ℹ pass 13
ℹ fail 0
ℹ cancelled 0
ℹ skipped 0
ℹ todo 0
ℹ duration_ms 353.4272
```

<div dir="rtl">

در فایل تست `describe` یک گروه تست می‌سازد و `test` یک تست تکی. `before` و `after` یک بار قبل و بعد از همه‌ی تست‌های گروه اجرا می‌شوند (اینجا سرور را بالا می‌آورند و می‌بندند). `fetch` درخواست HTTP می‌فرستد و `await` منتظر پاسخ می‌ماند.

سه گروه تست داریم:

- **Parity:** 9 بردار hash که با scikit-learn تولید شده‌اند و 315 نمونه‌ی golden باید با اختلاف کمتر از `1e-9` برابر شوند. این 315 نمونه شامل 15 ورودی دست‌ساز است (بعضی عمداً عجیب‌اند: رشته‌ی خالی، ایموجی، `İ` ترکی، 800 نویسه‌ی تکراری، ارقام عربی و فارسی) و 300 نظر واقعی test. هر دو بخش پاس شدند.
- **آماده‌سازی متن:** نمونه‌های کوچک.
- **سرویس HTTP:** مسیر خوب، تکرار درخواست و همه‌ی ورودی‌های بد.

تست بدنه‌ی بزرگ عمداً هر دو پایان را می‌پذیرد (413 یا قطع اتصال). چون سرور بعد از `MAX_BODY_BYTES` (حدود 31 کیلوبایت) خواندن را متوقف می‌کند و کلاینت ممکن است به‌جای پاسخ، reset ببیند.

<a id="run-service"></a>

### اجرای سرویس

<div dir="ltr">

```bash
node code/project/service/server.ts 8099
```

</div>

پورت پیش‌فرض 8080 است. برای مدل دیگری، مسیرش را در `MODEL_PATH` بگذار.

سرویس تا وقتی ترمینال باز است کار می‌کند (با `Ctrl+C` بسته می‌شود؛ سرویس درخواست‌های در حال اجرا را تمام می‌کند و بعد خارج می‌شود). از یک ترمینال دیگر، با [`curl`](../12-glossary.md#term-curl) آن را صدا بزن. curl ابزار خط فرمان برای فرستادن درخواست HTTP است.

نکته‌ی مهم: متن فارسی را مستقیم در خط فرمان ویندوز ننویس، نه در `curl` و نه در `python -c`، چون کدگذاری‌اش خراب می‌شود و مدل متن دیگری می‌بیند. ما همین را دیدیم: احتمال «عالی بود، ممنون» به‌جای 0.000002 شد 0.076.

به‌جایش حرف‌های فارسی را در دستور Python با `\uXXXX` بنویس (کد هر حرف در [Unicode](../12-glossary.md#term-unicode)). خود دستور فقط [ASCII](../12-glossary.md#term-ascii) می‌شود و `json.dump` هم آن را در فایل JSON به همین شکل می‌نویسد:

<div dir="ltr">

```bash
uv run python -c "import json; json.dump({'text': '\u063a\u0630\u0627 \u0633\u0631\u062f \u0648 \u0628\u06cc\u0627\u062a \u0628\u0648\u062f\u060c \u0627\u0641\u062a\u0636\u0627\u062d'}, open('bad.json', 'w'))"
uv run python -c "import json; json.dump({'text': '\u0639\u0627\u0644\u06cc \u0628\u0648\u062f\u060c \u0645\u0645\u0646\u0648\u0646'}, open('good.json', 'w'))"
curl -s -w " (HTTP %{http_code})\n" -X POST localhost:8099/route -H "content-type: application/json" -d "@bad.json"
```

</div>

گزینه‌ی `-w` کد وضعیت HTTP را بعد از پاسخ چاپ می‌کند (`curl -s` به‌تنهایی فقط بدنه را نشان می‌دهد). دو نکته برای PowerShell:

- به‌جای `curl` بنویس `curl.exe`، چون `curl` در آن یک نام مستعار برای فرمان دیگری است.
- `"@bad.json"` را حتماً داخل کوتیشن بگذار، چون `@` به‌تنهایی در PowerShell معنای دیگری دارد.

نتیجه‌ی واقعی این اجرا:

</div>

```text
$ curl -s -w " (HTTP %{http_code})\n" localhost:8099/health
{"status":"ok","modelVersion":"1.0.0"} (HTTP 200)
$ curl -s -w " (HTTP %{http_code})\n" -X POST localhost:8099/route -H "content-type: application/json" -d "@bad.json"   # complaint
{"p":0.9974239395332606,"route":"support","modelVersion":"1.0.0"} (HTTP 200)
$ ... same for a praise
{"p":0.0000019999328371694236,"route":"auto","modelVersion":"1.0.0"} (HTTP 200)
$ ... invalid JSON
{"error":"invalid_json"} (HTTP 400)
$ ... text is a number
{"error":"text_must_be_a_string"} (HTTP 422)
```

<div dir="rtl">

نظر «غذا سرد و بیات بود، افتضاح» به `support` می‌رود (احتمال 0.997) و «عالی بود، ممنون» به `auto` (احتمال 0.000002).

فایل `bench.ts` زمان یک امتیازدهی را در TypeScript اندازه می‌گیرد. مراحلش این‌هاست:

- اول مدل را بارگذاری می‌کند.
- یک دور همه‌ی متن‌های golden را برای «گرم‌شدن» (warm-up، تا موتور V8 مسیر داغ کد را پیش از زمان‌سنجی بهینه کند) امتیاز می‌دهد.
- بعد 20 دور کامل را زمان می‌گیرد و میانگین یک امتیازدهی را چاپ می‌کند.

</div>

```typescript
// Timing of the TypeScript scorer. Run: node code/project/service/bench.ts
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { TriageModel } from "./router.ts";

const out = join(dirname(fileURLToPath(import.meta.url)), "..", "..", "..", "outputs", "project");
const t0 = performance.now();
const model = TriageModel.load(join(out, "model.json"));
console.log(`load model: ${(performance.now() - t0).toFixed(0)} ms`);
const texts = (JSON.parse(readFileSync(join(out, "golden.json"), "utf8")) as { samples: { text: string }[] }).samples.map((s) => s.text);
for (const t of texts) model.score(t); // warm-up
const N = 20;
const t1 = performance.now();
for (let i = 0; i < N; i++) for (const t of texts) model.score(t);
const per = (performance.now() - t1) / (N * texts.length);
console.log(`score one comment: ${per.toFixed(3)} ms (${texts.length} different texts x ${N} rounds)`);
console.log(`memory: rss ${(process.memoryUsage().rss / 1e6).toFixed(0)} MB`);
```

<div dir="rtl">

خروجی:

</div>

```text
load model: 2 ms
score one comment: 0.111 ms (315 different texts x 20 rounds)
memory: rss 84 MB
```

<div dir="rtl">

بارگذاری مدل چند میلی‌ثانیه است. امتیازدهی هر نظر کسری از میلی‌ثانیه است (حدود 0.1 میلی‌ثانیه در اجرای ما). حافظه‌ی کل فرایند (`rss`، یعنی حافظه‌ی اشغال‌شده در RAM) حدود 75 تا 85 مگابایت است (در دو اجرای ما 84 و 75) که بیشتر مال خود Node است.

اعداد زمان بین اجراها تغییر می‌کنند. آنچه ثابت است مرتبه‌ی بزرگی آن‌هاست: کمتر از یک میلی‌ثانیه، بدون سرویس جدا و بدون شبکه‌ی داخلی.

<a id="sec-5"></a>

## اشتباهات رایج

- **پیاده‌سازی تقریباً یکسان.** اگر در normalize فقط یک نویسه فرق کند، یک n-gram به خانه‌ی دیگری می‌رود و جواب‌ها آرام آرام از هم دور می‌شوند. [golden test](../12-glossary.md#term-golden-samples) برای همین است.
- **کوانتیزه‌کردن بدون اندازه‌گیری هزینه.** هر مرحله‌ی کوچک‌سازی باید با معیار واقعی (اینجا هزینه) ارزیابی شود، نه با «حس» اینکه اندازه‌ی فایل مهم‌تر است.
- **اعتماد به `string.length`.** برای ایموجی‌ها (و نویسه‌های خارج از BMP)، تعداد code point و تعداد واحد UTF-16 یکی نیست.
- **سرویسی که ورودی را باور می‌کند.** هر فیلد را در مرز سیستم اعتبارسنجی کن، حتی در یک سرویس «داخلی».
- **نگه‌داشتن مدل و تست در دو جا.** `model.json` و `golden.json` باید با هم تولید و با هم نسخه‌بندی شوند (این‌ها را در [فصل 9](../09-model-lifecycle.md) با [manifest](../12-glossary.md#term-manifest) و [checksum](../12-glossary.md#term-checksum) می‌بینی).

<a id="sec-6"></a>

## تمرین‌ها

**تمرین 1.** هرس را سخت‌تر کن: 0.5 و 1.0. چند وزن می‌ماند (یعنی فایل چقدر کوچک می‌شود) و [F1](../12-glossary.md#term-f1) روی test چه می‌شود؟

<details>
<summary dir="rtl">حل</summary>

<div dir="ltr">

```text
|w| > 0.3:   8805 weights, test F1 0.814, flagged 0.276
|w| > 0.5:   4901 weights, test F1 0.815, flagged 0.274
|w| > 1.0:   1816 weights, test F1 0.809, flagged 0.277
```

</div>

با آستانه‌ی 0.5 فقط 4901 وزن می‌ماند و F1 روی test تقریباً همان است (0.815 در برابر 0.814). با 1.0 فقط 1816 وزن می‌ماند و F1 به 0.809 می‌رسد. پس برای این مدل می‌توان خیلی سخت‌تر هرس کرد. ولی ما با قاعده‌ی «حداکثر 0.5٪ هزینه‌ی بیشتر روی validation» همان 0.3 را انتخاب کردیم. اگر اندازه‌ی فایل برایت مهم‌تر است، قاعده را عوض کن و دوباره اندازه بگیر.

</details>

**تمرین 2.** یک تست به `router.test.ts` اضافه کن که ثابت کند متنی که عبارت «abc » در آن 200 بار تکرار شده و متنی که همان عبارت در آن 300 بار تکرار شده احتمال یکسان می‌دهند. چرا باید برابر شوند؟

<details>
<summary dir="rtl">حل</summary>

متن بعد از `prepare` به 400 نویسه بریده می‌شود، پس هر متنی که 400 نویسه‌ی اول آن همان باشد (بعد از نرمال‌سازی و collapse) همان بردار را می‌سازد. یک راه نوشتن تست:

<div dir="ltr">

```ts
test("long inputs are cut at 400 characters", () => {
  assert.equal(model.score("abc ".repeat(200)), model.score("abc ".repeat(300)));
});
```

</div>

(اگر این تست در پیاده‌سازی خودت رد شد، ترتیب سه مرحله‌ی `normalize`، collapse و `slice` را بررسی کن؛ این ترتیب نباید عوض شود.)

</details>

**تمرین 3 (فکری).** اگر بخواهیم همین سرویس را برای یک مدل با «ویژگی‌های نسخه‌ی 2» (چالش 5) به‌روز کنیم، چه چیزهایی باید همزمان عوض شوند؟

<details>
<summary dir="rtl">حل</summary>

سه چیز باید با هم عوض شوند:

- تابع analyzer در `router.ts` (افزودن ویژگی‌های `a:`).
- فیلد `features` در فایل مدل و بررسی آن در `TriageModel.load`.
- فایل golden.

چون `load` الان فقط `features: "v1"` را می‌پذیرد، اگر کسی فایل v2 را به سرویس قدیمی بدهد، به‌جای جواب اشتباه خطای صریح می‌گیرد. این همان فایده‌ی نسخه‌دار بودن قرارداد است.

</details>

</div>

<a id="sec-7"></a>

<div dir="rtl">

## منابع

</div>

<div dir="rtl">

- Node.js — [Running TypeScript natively](https://nodejs.org/api/typescript.html)، [`node:test`](https://nodejs.org/api/test.html)، [`node:http`](https://nodejs.org/api/http.html)
- scikit-learn — [`HashingVectorizer`](https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.HashingVectorizer.html)، [`murmurhash3_32`](https://scikit-learn.org/stable/modules/generated/sklearn.utils.murmurhash3_32.html)
- MurmurHash3 — [مشخصات الگوریتم](https://github.com/aappleby/smhasher/blob/master/src/MurmurHash3.cpp)
- MDN — [`Math.imul`](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Math/imul)، [`Array.from`](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Array/from)

</div>

<!-- nav-footer -->
---

<div dir="rtl">

قبلی: [چالش 5 — تحلیل خطا و drift: مدل کجا اشتباه می‌کند و آیا زمان آن را خراب می‌کند؟](05-errors-and-drift.md) · [فهرست دوره](../README.md) · بعدی: [چالش 7 — مدل جدید بیاید یا نه؟ promotion، rollback و مانیتورینگ](07-promotion-and-monitoring.md)

<sub>[یادستان](https://yaadestan.com) — <bdi>https://yaadestan.com</bdi></sub>

</div>
<!-- /nav-footer -->

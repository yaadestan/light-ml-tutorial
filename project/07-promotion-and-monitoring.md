<div dir="rtl">

# چالش 7 — مدل جدید بیاید یا نه؟ promotion، rollback و مانیتورینگ

</div>

<div dir="rtl">

> **هدف:** برای تصمیم «مدل جدید جای مدل فعلی را بگیرد یا نه» یک قاعده‌ی از پیش‌نوشته و قابل‌دفاع داشته باشیم، یک راه امن برای برگشت داشته باشیم، و مدل زنده را هفته‌به‌هفته مانیتور کنیم تا اگر دنیا عوض شد زود بفهمیم.

[برگشت به نقشه‌ی پروژه](README.md) · [چالش قبل: بسته‌بندی و سرویس](06-package-and-serve.md)

<a id="sec-1"></a>

## ماجرا

مدل فعلی با داده‌ی 2020 تا 2022 آموزش دیده است. یک سال گذشته و داده‌ی تازه‌ای داریم (2023، همان validation). یک همکار مدل جدیدی با داده‌ی بیشتر آموزش داده و [F1](../12-glossary.md#term-f1) آن روی [test](../12-glossary.md#term-train-val-test) با آستانه‌ی هزینه‌ی 0.14 کمی بالاتر است (0.822 در برابر 0.813). آیا باید جایگزین شود؟ یک مهندس محتاط می‌پرسد: «این بهبود واقعی است یا نویز؟ اگر بدتر شد چطور برمی‌گردیم؟ و اصلاً از کجا بفهمیم دنیا عوض شده؟»

<a id="concepts"></a>

## مفاهیم این فصل

- **[champion](../12-glossary.md#term-champion-challenger) و challenger:** champion مدلی است که الان در [production](../12-glossary.md#term-production) کار می‌کند. challenger مدل نامزدی است که می‌خواهد جای آن را بگیرد. مثل قهرمان فعلی یک مسابقه و حریفی که می‌خواهد او را کنار بزند.
- **[shadow deployment](../12-glossary.md#term-shadow-mode):** challenger هم روی همان ترافیک واقعی امتیاز می‌دهد، ولی تصمیمش به مشتری نمی‌رسد. فقط ثبت می‌شود تا با champion مقایسه شود. اینجا آن را با بازپخش test شبیه‌سازی می‌کنیم.
- **paired [bootstrap](../12-glossary.md#term-bootstrap):** در دنیای واقعی فقط یک مجموعه‌ی test داریم و نمی‌توانیم هزار بار دوره‌ی test جدید جمع کنیم تا ببینیم تفاوت دو مدل چقدر نوسان دارد. bootstrap با قرعه‌کشی مجدد از همان ردیف‌های test، هزار «نسخه‌ی ممکن» از یک دوره‌ی test دیگر شبیه‌سازی می‌کند:
  - از همین ردیف‌های test یک نمونه‌ی هم‌اندازه با جایگزینی می‌گیریم (یعنی یک ردیف می‌تواند چند بار بیاید و ردیفی ممکن است اصلاً نیاید).
  - هر بار برای هر دو مدل **همان** ردیف‌ها را به‌کار می‌بریم. به همین دلیل اسمش «paired» است.
  - تفاوت هزینه‌ی دو مدل (`challenger - champion`) را روی آن نمونه حساب می‌کنیم. چون هزینه‌ی کمتر بهتر است، عدد منفی به نفع challenger است و مثبت به ضرر آن.
  - این کار را هزار بار تکرار می‌کنیم و از هزار تفاوت، بازه‌ی 95٪ میانی را می‌سازیم.
  - مثال: اگر بازه‌ی تفاوت هزینه `[-4.54, +0.34]` باشد، یعنی هم حالت «بهتر» (منفی) و هم حالت «بدتر» (مثبت) ممکن است و «صفر» (هیچ تفاوتی نیست) وسط بازه قرار دارد؛ پس برتری واقعی ثابت نشده است.
- **قاعده‌ی [promotion](../12-glossary.md#term-promotion):** شرط‌هایی که **قبل از دیدن نتیجه** نوشته می‌شوند. مثلاً: «فقط وقتی جایگزین کن که تمام بازه‌ی تفاوت هزینه زیر صفر باشد و [recall](../12-glossary.md#term-recall) بیش از 0.01 افت نکرده باشد».
- **[registry](../12-glossary.md#term-registry) و [compare-and-set](../12-glossary.md#term-compare-and-set):** registry فایلی است که می‌گوید کدام نسخه زنده است.
  - مثل دو برنامه‌نویس که همزمان یک فایل را باز می‌کنند: اگر نفر دوم بدون دیدن تغییر نفر اول ذخیره کند، کار نفر اول بی‌صدا پاک می‌شود (*lost update*). با compare-and-set موقع تغییر می‌گوییم «من نسخه‌ی `n` را دیده‌ام؛ فقط اگر هنوز همان نسخه است، آن را به `n+1` عوض کن»، وگرنه رد می‌شود.
- **rollback:** برگشت به نسخه‌ی قبلی، که آن هم یک تغییر ثبت‌شده با همان قاعده‌ی compare-and-set است.
- **[label delay](../12-glossary.md#term-label-delay):** [برچسب](../12-glossary.md#term-label) واقعی (مثلاً امتیاز) بعداً می‌رسد، ولی ورودی‌ها و خروجی‌های مدل همان لحظه در دسترس‌اند. پس دو دسته مانیتور داریم:
  - بدون برچسب: [PSI](../12-glossary.md#term-psi) امتیازها، سهم [OOV](../12-glossary.md#term-oov)، سهم ارسال به پشتیبانی. این‌ها فوری‌اند.
  - با برچسب: recall و F1. این‌ها دیر می‌رسند.
- **PSI و OOV:** PSI عددی است که جابه‌جایی توزیع را می‌سنجد و OOV سهم کلمه‌های ندیده‌شده است. یادآوری کوتاه (توضیح کامل در [چالش 5](05-errors-and-drift.md)):
  - PSI مجموع `(c - r) × ln(c / r)` روی سطل‌هاست؛ r سهم مرجع و c سهم تازه. مثال دو سطلی: مرجع `0.5 / 0.5` و تازه `0.8 / 0.2` به PSI حدود 0.416 می‌رسد (بالای 0.25 یعنی تغییر بزرگ).
  - OOV: اگر در هفته‌ی مرجع 3٪ کلمه‌ها ندیده‌شده بودند و این هفته 7٪، چون 7٪ بیشتر از دو برابر 3٪ است این هفته از نظر OOV «بد» حساب می‌شود.
- **قاعده‌ی هشدار:**
  - «هفته‌ی بد» هفته‌ای است که PSI امتیازهایش از 0.1 بالاتر برود یا سهم OOV از دو برابر OOV مرجع بیشتر شود. هر دو مرجع (توزیع امتیازهای مرجع برای PSI، و نرخ OOV مرجع) فقط از validation محاسبه می‌شوند، یعنی از داده‌ی قبل از انتشار.
  - فقط وقتی هشدار می‌دهیم که دو هفته‌ی پشت‌سرهم بد باشند.
  - دلیلش این است که یک هفته‌ی غیرعادی (مثلاً تعطیلات) هشدار الکی ندهد.
  - مثال (عددهای فرضی): PSI پنج هفته‌ی پشت‌سرهم `0.05، 0.12، 0.04، 0.13، 0.15` است. هفته‌های 2، 4 و 5 «بد»اند، ولی هفته‌ی 2 تنهاست (هفته‌ی 3 خوب بود) و هشدار نمی‌دهد. هشدار در هفته‌ی 5 می‌آید، چون هفته‌های 4 و 5 پشت‌سرهم بد بوده‌اند.
  - هزینه‌ی این قاعده: یک هفته تأخیر در هشدار. اگر تغییر خطرناک‌تر باشد می‌شود آستانه‌ی PSI را بالاتر برد و برای مقدار خیلی بزرگ (مثلاً بالای 0.25) همان هفته‌ی اول هشدار داد.

</div>

![نمودار PSI پنج هفته با آستانه‌ی 0.1: هفته‌های 2 و 4 و 5 بدند، هفته‌ی 2 تنهاست و هشدار نمی‌دهد، و هشدار در هفته‌ی 5 می‌آید چون هفته‌های 4 و 5 پشت‌سرهم بد بوده‌اند](../figures/p07_psi_alert.png)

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

<a id="promotion-rule"></a>

## بخش اول: champion در برابر challenger

**champion همان چیزی است که سرویس واقعاً اجرا می‌کند.** در [چالش 6](06-package-and-serve.md) مدل را هرس و به int8 تبدیل کردیم و در `model.json` گذاشتیم. سرویس Node همین فایل را می‌خواند، نه pickle کامل scikit-learn. این دو مدل کمی فرق دارند (هزینه‌ی test: 118.1 برای `model.json` و 116.9 برای pickle کامل). اگر champion را از pickle می‌خواندیم، با مدلی مقایسه می‌کردیم که در production وجود ندارد. پس فایل کوچک `served.py` فقط `model.json` را می‌خواند و همان `predict_proba` را می‌دهد؛ بقیه‌ی کد فرقی بین champion و یک مدل scikit-learn نمی‌بیند.

</div>

```python
"""The model that is actually served: read ONLY model.json (pruned, int8 weights), like the TypeScript service does."""
from __future__ import annotations

import json

import numpy as np

import plib


class ServedModel:
    """Duck-types `predict_proba(X)` of a scikit-learn classifier, but with the exported (deployed) weights."""

    def __init__(self, path=None):
        art = json.loads((path or plib.OUT / "model.json").read_text(encoding="utf-8"))
        self.threshold = art["threshold"]
        self.intercept = art["intercept"]
        self.dense = np.zeros(art["nFeatures"])
        self.dense[art["index"]] = np.array(art["q"]) * art["scale"]       # dequantized int8 weights

    def predict_proba(self, X) -> np.ndarray:
        p = 1 / (1 + np.exp(-(X @ self.dense + self.intercept)))
        return np.column_stack([1 - p, p])
```

<div dir="rtl">

بقیه‌ی این بخش اسکریپت `p07_promotion.py` است.

</div>

```python
"""Project chapter 7 (part 1): champion vs challenger. Shadow comparison, paired bootstrap, promotion rule, rollback.

Run: uv run python code/project/p07_promotion.py     (needs p06_package.py first)
"""
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

sys.path.insert(0, str(Path(__file__).resolve().parent))
import plib  # noqa: E402
from served import ServedModel  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
sp = pd.read_parquet(plib.OUT / "split_sample.parquet")
tr, va, te = (sp[sp.split == k] for k in ("train", "val", "test"))
tr_new = pd.concat([tr, va[va.rating != 6]])          # challenger = same recipe + one more year of data
te = te[te.rating != 6].reset_index(drop=True)
champion = ServedModel()                              # the champion is what the service really runs: pruned int8 weights from model.json
tau = champion.threshold
Xte = plib.featurize(te.norm)
challenger = LogisticRegression(C=4, max_iter=300).fit(plib.featurize(tr_new.norm), tr_new.y)
print(f"champion: trained on {len(tr)} rows (2020-2022) | challenger: {len(tr_new)} rows (2020-2023) | same threshold {tau:.2f}")
print("(the champion is scored from model.json = what the service runs; the challenger is still full precision)")

y = te.y.to_numpy()
fc = (champion.predict_proba(Xte)[:, 1] >= tau).astype(int)
fh = (challenger.predict_proba(Xte)[:, 1] >= tau).astype(int)
C_FP, C_FN = 1.0, 8.0
loss = lambda flag: C_FP * ((flag == 1) & (y == 0)) + C_FN * ((flag == 0) & (y == 1))    # cost of each row

# ---- 1) shadow view: both models score the same stream, only the champion's decision is used ------------------
dis = fc != fh
print(f"\n[1] shadow: {len(te)} comments, the two models disagree on {dis.sum()} ({dis.mean():.2%})")
print(f"    on the disagreements the champion is right {np.mean(fc[dis] == y[dis]):.3f} of the time, the challenger {np.mean(fh[dis] == y[dis]):.3f}")

# ---- 2) paired bootstrap: resample the SAME rows for both models ---------------------------------------------------------
rng = np.random.default_rng(plib.SEED)
d_cost = (loss(fh) - loss(fc))
rec = lambda flag, idx: ((flag[idx] == 1) & (y[idx] == 1)).sum() / max(1, (y[idx] == 1).sum())
diffs_cost, diffs_rec = [], []
for _ in range(1000):
    idx = rng.integers(0, len(y), len(y))
    diffs_cost.append(d_cost[idx].mean() * 1000)
    diffs_rec.append(rec(fh, idx) - rec(fc, idx))
lo, hi = np.percentile(diffs_cost, [2.5, 97.5])
rlo, rhi = np.percentile(diffs_rec, [2.5, 97.5])
print(f"\n[2] cost per 1000 comments: champion {loss(fc).mean() * 1000:.1f}, challenger {loss(fh).mean() * 1000:.1f}")
print(f"    paired bootstrap of (challenger - champion): cost {d_cost.mean() * 1000:+.2f}, 95% interval [{lo:+.2f}, {hi:+.2f}]")
print(f"    recall difference {np.mean(diffs_rec):+.4f}, 95% interval [{rlo:+.4f}, {rhi:+.4f}]")
print(f"    champion F1 {plib.prf(y, fc)[2]:.3f} | challenger F1 {plib.prf(y, fh)[2]:.3f}")

# ---- 3) the promotion rule is written BEFORE looking at the result ---------------------------------------------------------
promote = hi < 0 and rlo > -0.01
print(f"\n[3] rule: promote only if the whole cost interval is below 0 and recall does not drop by more than 0.01")
print(f"    decision: {'PROMOTE the challenger' if promote else 'KEEP the champion (no clear gain)'}")


# ---- 4) a registry with compare-and-set and rollback ----------------------------------------------------------------------
class Registry:
    """Which model version is live. `promote` only succeeds if the caller saw the current state (no lost updates)."""

    def __init__(self, path: Path):
        self.path = path
        if not path.exists():
            self._write({"revision": 0, "current": None, "history": []})

    def read(self) -> dict:
        return json.loads(self.path.read_text(encoding="utf-8"))

    def _write(self, state: dict) -> None:
        tmp = self.path.with_suffix(".part")
        tmp.write_text(json.dumps(state), encoding="utf-8")
        os.replace(tmp, self.path)                               # atomic: readers never see half a file

    def promote(self, version: str, expected_revision: int) -> None:
        s = self.read()
        if s["revision"] != expected_revision:
            raise RuntimeError(f"conflict: registry is at revision {s['revision']}, you saw {expected_revision}")
        self._write({"revision": s["revision"] + 1, "current": version,
                     "history": s["history"] + ([s["current"]] if s["current"] else [])})

    def rollback(self, expected_revision: int) -> None:
        s = self.read()
        if s["revision"] != expected_revision or not s["history"]:
            raise RuntimeError("conflict or nothing to roll back to")
        self._write({"revision": s["revision"] + 1, "current": s["history"][-1], "history": s["history"][:-1]})


(plib.OUT / "registry.json").unlink(missing_ok=True)   # start the demo from an empty registry
reg = Registry(plib.OUT / "registry.json")
reg.promote("1.0.0", 0)
seen = reg.read()["revision"]                         # two operators both look at revision 1 ...
reg.promote("1.1.0", seen)                              # ... the first one wins
try:
    reg.promote("1.1.1", seen)                          # ... the second one is told to look again
except RuntimeError as e:
    print(f"\n[4] second promote refused: {e}")
print("    state after promote:", reg.read())
reg.rollback(reg.read()["revision"])
print("    state after rollback:", reg.read())
```

<div dir="rtl">

چند نکته برای خواندن کد:

- `loss(flag)` هزینه‌ی هر ردیف را برمی‌گرداند. میانگینش ضرب‌در 1000 همان «هزینه برای هر 1000 نظر» است.
- `rng.integers(0, len(y), len(y))` فهرستی از شماره‌ردیف‌ها می‌سازد که در آن هر شماره ممکن است چند بار بیاید یا اصلاً نیاید. این همان نمونه‌گیری با جایگزینی است.
- `d_cost[idx]` و `rec(fh, idx)` برای هر دو مدل همین ردیف‌ها را برمی‌دارند، یعنی «paired» است.
- `np.percentile(..., [2.5, 97.5])` از هزار عدد، بازه‌ی 95٪ میانی را می‌دهد.
- `class Registry` یک کلاس پایتون است: بسته‌ای از داده (`self.path`) و تابع‌هایی که روی آن کار می‌کنند. `self` همان `this` در [TypeScript](../12-glossary.md#term-typescript) است.
- `raise RuntimeError(...)` مثل `throw` خطا پرتاب می‌کند و `try / except` مثل `try / catch` آن را می‌گیرد.
- `unlink(missing_ok=True)` فایل registry دفعه‌ی قبل را پاک می‌کند تا دمو هر بار از صفر شروع شود.
- در `served.py`، `np.column_stack([1 - p, p])` دو ستون کنار هم می‌چسباند تا خروجی مثل `predict_proba` scikit-learn شکل «احتمال کلاس 0، احتمال کلاس 1» داشته باشد. «duck-typing» یعنی هر شیئی که همین تابع را با همین شکل داشته باشد، برای بقیه‌ی کد جای مدل scikit-learn می‌نشیند.

خروجی:

</div>

```text
champion: trained on 150000 rows (2020-2022) | challenger: 193953 rows (2020-2023) | same threshold 0.14
(the champion is scored from model.json = what the service runs; the challenger is still full precision)

[1] shadow: 53074 comments, the two models disagree on 527 (0.99%)
    on the disagreements the champion is right 0.224 of the time, the challenger 0.776

[2] cost per 1000 comments: champion 118.1, challenger 115.9
    paired bootstrap of (challenger - champion): cost -2.19, 95% interval [-4.54, +0.34]
    recall difference -0.0024, 95% interval [-0.0039, -0.0009]
    champion F1 0.813 | challenger F1 0.822

[3] rule: promote only if the whole cost interval is below 0 and recall does not drop by more than 0.01
    decision: KEEP the champion (no clear gain)

[4] second promote refused: conflict: registry is at revision 2, you saw 1
    state after promote: {'revision': 2, 'current': '1.1.0', 'history': ['1.0.0']}
    state after rollback: {'revision': 3, 'current': '1.0.0', 'history': []}
```

<div dir="rtl">

### خواندن نتیجه

> **یادآوری: صدک و بازه‌ی 95٪ در bootstrap این فصل**
>
> **چیست؟** صدک 2.5 مقداری است که فقط 2.5٪ داده‌ها از آن کوچک‌ترند. صدک 97.5 مقداری است که فقط 2.5٪ از آن بزرگ‌ترند. بین این دو، 95٪ داده‌ها قرار می‌گیرند. اگر 1000 عدد مرتب‌شده داشته باشیم، 25 عدد کوچک‌ترین و 25 عدد بزرگ‌ترین را کنار می‌گذاریم و مرز باقی‌مانده بازه‌ی 95٪ است.
>
> **چرا اینجا؟** اختلاف هزینه‌ی دو مدل روی یک test فقط یک عدد است و نمی‌دانیم نویز دارد یا نه. بدون بازه، عدد `-2.19` وسوسه می‌کند که بگوییم challenger بهتر است. بازه می‌گوید چقدر به این عدد می‌شود اعتماد کرد.
>
> **چطور؟** bootstrap هزار بار اختلاف هزینه را روی نمونه‌های دوباره‌گیری‌شده حساب می‌کند. `np.percentile(..., [2.5, 97.5])` از آن هزار عدد بازه را می‌دهد. نتیجه برای هزینه: اختلاف `-2.19` و بازه‌ی `[-4.54, +0.34]`. چون صفر در بازه است، برتری ثابت نشده. برای recall اختلاف `-0.0024` و بازه‌ی `[-0.0039, -0.0009]` است. صفر در آن نیست، پس این کاهش کوچک ولی واقعی است. قاعده‌ی promotion دقیقاً از همین بازه استفاده می‌کند. دام: «عدد میانگین منفی است پس challenger بهتر است». باید کل بازه را دید.
>
> برای جزئیات بیشتر: [فصل 1، percentile و quantile](../01-stats-ml-fundamentals.md#quantile)
>
> **خودآزمایی:** اگر بازه‌ی اختلاف هزینه `[-5.0, -1.0]` می‌بود، قاعده‌ی ما چه تصمیمی می‌گرفت؟ (فرض کن recall هم خوب است.)
>
> <details>
> <summary dir="rtl">جواب</summary>
>
> <div dir="rtl">
>
> بازه کاملاً زیر صفر است، پس شرط اول برقرار است و challenger جایگزین می‌شد.
>
> </div>
>
> </details>

- **shadow:** روی 53074 نظر، دو مدل فقط در 527 مورد (0.99٪) تصمیم متفاوت دارند. در همین موارد challenger 77.6٪ درست می‌گوید و champion 22.4٪. این نشانه‌ی خوبی است، ولی فقط 527 مورد پشت این برتری است و کوچک‌بودن این تعداد همان چیزی است که بازه‌ی عریض هزینه در ادامه نشان می‌دهد.
- **هزینه:** champion برابر 118.1 و challenger برابر 115.9 به ازای هر 1000 نظر. تفاوت `-2.19` است، ولی بازه‌ی 95٪ آن یعنی `[-4.54, +0.34]` صفر را شامل می‌شود. پس نمی‌توان گفت این تفاوت واقعی است.
- **recall:** تفاوت `-0.0024` است و بازه‌اش `[-0.0039, -0.0009]`. این بازه صفر را شامل نمی‌شود، پس challenger واقعاً کمی recall کمتری دارد. این افت به‌تنهایی جلوی جایگزینی را نمی‌گیرد، چون از مرز قاعده‌ی ما یعنی `0.01` خیلی کوچک‌تر است (بدترین حد بازه `-0.0039` است و از `-0.01` بالاتر می‌ماند، پس شرط recall برقرار است). ولی جهتش را باید دید: challenger کمی شکایت کمتری می‌گیرد.
- **تصمیم طبق قاعده‌ی از پیش‌نوشته:** `KEEP the champion`. F1 بالاتر (0.822 در برابر 0.813) در همان ابتدا وسوسه‌انگیز بود. ولی F1 در [threshold](../12-glossary.md#term-threshold) 0.14 همه‌ی ماجرا نیست. هزینه، که معیار اصلی ماست، بهبود روشنی نشان نمی‌دهد.

این نتیجه‌ی «بی‌حادثه» دقیقاً همان چیزی است که می‌خواستیم. بدون قاعده، یک همکار مشتاق با F1 بالاتر مدل را عوض می‌کرد و یک ریسک انتشار بی‌دلیل ایجاد می‌شد.

چهار محدودیت صادقانه داریم:

- threshold مدل challenger را روی [validation](../12-glossary.md#term-train-val-test) دوباره تنظیم نکردیم (همان 0.14 را گذاشتیم).
- challenger هنوز «بسته‌بندی» نشده و با وزن‌های کامل امتیاز می‌دهد، ولی champion هرس‌شده و int8 است. بخشی از فاصله‌ی هزینه (118.1 در برابر 115.9) شاید فقط اثر همین بسته‌بندی باشد. اگر challenger هم می‌خواست به production برود، باید با همان مسیر چالش 6 بسته می‌شد و مقایسه‌ی نهایی با نسخه‌ی بسته‌شده تکرار می‌شد.
- این مقایسه فقط روی ردیف‌های با برچسب روشن است.
- **مدلی که سرویس می‌دهد calibrate نشده است.** چالش 6 همان `LogisticRegression` خام را با threshold برابر 0.14 صادر می‌کند. در [چالش 4](04-threshold-and-calibration.md) calibration را فقط سنجیدیم: در threshold نظری هزینه از 121 به 116 رسید و threshold پیداشده روی validation همان فایده را برای مدل خام داد (117). پس برای «تصمیم» لازم نبود. ولی `p` سرویس یک **امتیاز مرتب‌کننده** است، نه احتمال قابل‌اتکا. نمی‌شود آن را به مشتری به‌شکل «با اطمینان 90٪ منفی» نشان داد. اگر لازم شد، calibrator جدا روی validation برازش می‌شود و قبل از انتشار همان مسیر promotion را می‌گذراند.

### registry و rollback

بخش چهارم اسکریپت یک registry کوچک می‌سازد. ماجرا این‌طور پیش می‌رود:

- دو اپراتور هر دو revision شماره‌ی 1 را می‌بینند.
- اولی نسخه‌ی `1.1.0` را زنده می‌کند و revision به 2 می‌رسد.
- دومی با همان دیدِ قدیمی تلاش می‌کند و پیام `conflict` می‌گیرد: باید دوباره وضعیت را ببیند.
- بعد از یک rollback، `current` دوباره `1.0.0` است و revision به 3 رسیده است. ثبت می‌شود که یک برگشت اتفاق افتاده، نه اینکه تاریخچه پاک شود.

نوشتن فایل با `os.replace` اتمیک است و خواننده هرگز نیمه‌فایل نمی‌بیند. این registry فقط یک دمو است؛ در یک سیستم واقعی همین قرارداد را روی پایگاه داده با `UPDATE ... WHERE revision = ?` پیاده کن.

<a id="sec-4"></a>

## بخش دوم: مانیتورینگ و یک drift شبیه‌سازی‌شده

در [چالش 5](05-errors-and-drift.md) دیدیم که در داده‌ی واقعی [drift](../12-glossary.md#term-data-drift) مهمی وجود ندارد. ولی مانیتورینگی که هرگز نشان داده نشده کار می‌کند، فقط امید است. پس یک تغییر **ساختگی** تزریق می‌کنیم.

از هفته‌ی 30 جریان، مشتری‌ها چهار کلمه‌ی بسیار رایج را با حروف لاتین می‌نویسند (فقط وقتی خودِ کلمه است، نه وقتی تکه‌ای از کلمه‌ی بلندتر است):

- «عالی» به «aali»
- «خوب» به «khob»
- «ممنون» به «mamnoon»
- «خوشمزه» به «khoshmaze»

نظرها واقعی‌اند ولی این تغییر املا را خودمان وارد می‌کنیم. پس **شبیه‌سازی** است و نتیجه‌اش را نباید به‌عنوان یافته‌ی واقعی درباره‌ی مشتری‌ها خواند. چیزی که واقعی است، رفتار کد مانیتورینگ است.

این بخش اسکریپت `p08_monitoring.py` است.

</div>

```python
"""Project chapter 7 (part 2): monitor the live model week by week, catch a (simulated) vocabulary shift, decide on retraining.

Real comments are replayed in time order. From week 30 of the stream we SIMULATE a shift: customers start
writing four very common words in Latin letters ("aali" instead of "عالی"). The drift is artificial, but the
monitoring code and the numbers it produces are real.
Run: uv run python code/project/p08_monitoring.py      (needs p06_package.py first)
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

sys.path.insert(0, str(Path(__file__).resolve().parent))
import plib  # noqa: E402
from served import ServedModel  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
sp = pd.read_parquet(plib.OUT / "split_sample.parquet")
tr, va, te = (sp[sp.split == k] for k in ("train", "val", "test"))
va, te = va[va.rating != 6], te[te.rating != 6].sort_values("ts").reset_index(drop=True)
champion = ServedModel()                       # the model the service really runs (pruned int8 weights from model.json)
tau = champion.threshold

SHIFT = {"عالی": "aali", "خوب": "khob", "ممنون": "mamnoon", "خوشمزه": "khoshmaze"}
shift = lambda s: " ".join(SHIFT.get(w, w) for w in s.split(" "))      # whole words only, never inside a longer word
te["week"] = ((te.ts - te.ts.min()).dt.days // 7).astype(int)
te["norm_live"] = [shift(s) if w >= 30 else s for s, w in zip(te.norm, te.week)]   # what the service would see

# ---- reference statistics, frozen at deployment time (computed on the validation year) ---------------------------------
ref_p = champion.predict_proba(plib.featurize(va.norm))[:, 1]
vocab = {w for s in tr.norm for w in s.split()}
ref_oov = float(np.mean([w not in vocab for s in va.norm for w in s.split()]))     # also from validation: no test data in the reference
print(f"reference: {len(va)} validation comments, vocabulary of {len(vocab)} words, OOV rate {ref_oov:.3f}, threshold {tau:.2f}")

te["p"] = champion.predict_proba(plib.featurize(te.norm_live))[:, 1]
rows = []
for w, g in te.groupby("week"):
    if len(g) < 200:      # the last weeks of the sample are too small to judge
        continue
    toks = [t for s in g.norm_live for t in s.split()]
    flag = (g.p >= tau).astype(int)
    rows.append({"week": w, "n": len(g), "flagged": flag.mean(), "psi": plib.psi(ref_p, g.p.to_numpy()),
                 "oov": float(np.mean([t not in vocab for t in toks])), "recall": plib.prf(g.y, flag)[1],
                 "f1": plib.prf(g.y, flag)[2]})
mon = pd.DataFrame(rows)
print("\n[1] weekly monitor (inputs are available at once; recall/F1 need labels that arrive later)")
print(mon.iloc[[0, 10, 20, 28, 29, 30, 31, 32, 35, 40]].round(3).to_string(index=False))

# ---- alert rule: PSI above 0.1 or OOV rate above twice the reference level, in two weeks in a row -----------------
bad = (mon.psi > 0.1) | (mon.oov > 2 * ref_oov)
alert = bad & bad.shift(1, fill_value=False)
print(f"\n[2] reference OOV rate {ref_oov:.3f} (validation); first alert at week {int(mon[alert].week.min())} (the shift starts at week 30)")
single = bad                                                                 # variant: alert after ONE bad week
print(f"    variant 'one bad week is enough': first alert at week {int(mon[single].week.min())}, "
      f"false alerts before week 30: {int(single[mon.week < 30].sum())}")
before, after = mon[mon.week < 30], mon[mon.week >= 30]
print(f"    false alerts before week 30: {int(alert[mon.week < 30].sum())} | weeks flagged after: {int(alert[mon.week >= 30].sum())} of {len(after)}")
print(f"    mean recall before {before.recall.mean():.3f} -> after {after.recall.mean():.3f}; mean F1 {before.f1.mean():.3f} -> {after.f1.mean():.3f}")

# ---- the retraining decision: train again on data that includes the new spelling ----------------------------------
rng = np.random.default_rng(plib.SEED)
aug = tr.copy()
pick = rng.random(len(aug)) < 0.3                                       # 30% of the old comments, rewritten the new way
aug.loc[pick, "norm"] = [shift(s) for s in aug.norm[pick]]
fix = LogisticRegression(C=4, max_iter=300).fit(plib.featurize(pd.concat([tr, aug[pick]]).norm), pd.concat([tr, aug[pick]]).y)
late = te[te.week >= 30]
for name, m in (("champion (not retrained)", champion), ("retrained with the new spelling", fix)):
    f = (m.predict_proba(plib.featurize(late.norm_live))[:, 1] >= tau).astype(int)
    P, R, F = plib.prf(late.y, f)
    print(f"[3] {name:34s} on the shifted weeks: precision {P:.3f} recall {R:.3f} F1 {F:.3f}")
early = te[te.week < 30]
for name, m in (("champion", champion), ("retrained", fix)):
    f = (m.predict_proba(plib.featurize(early.norm))[:, 1] >= tau).astype(int)
    print(f"    {name:10s} on the UNshifted weeks (retraining must not hurt them): F1 {plib.prf(early.y, f)[2]:.3f}")
```

<div dir="rtl">

چند نکته برای خواندن کد:

- `shift` متن را با `split(" ")` به کلمه‌ها می‌شکند، هر کلمه را در دیکشنری `SHIFT` جست‌وجو می‌کند (`SHIFT.get(w, w)`: اگر نبود، همان کلمه) و دوباره با فاصله می‌چسباند. چون کل کلمه جایگزین می‌شود، «عالیه» دست نمی‌خورد و به «aaliه» (نصفه لاتین و نصفه فارسی) تبدیل نمی‌شود؛ یک مشتری واقعی هم همین‌طور نمی‌نویسد.
- مرجع مانیتورینگ (`ref_p` و `ref_oov`) فقط از validation می‌آید، یعنی از داده‌ی قبل از انتشار. test فقط «جریان زنده» است و هیچ آماری از آن وارد مرجع نمی‌شود.
- `te["week"]` شماره‌ی هفته از اولین نظر test است. `.dt.days` تعداد روزِ فاصله‌ی دو تاریخ را می‌دهد و `// 7` آن را بر 7 تقسیم می‌کند و فقط بخش صحیح را نگه می‌دارد.
- `te.groupby("week")` هر هفته را جدا پردازش می‌کند. هفته‌های کمتر از 200 نظر کنار گذاشته می‌شوند.
- `bad.shift(1, fill_value=False)` همان ستون است با یک هفته تأخیر. پس `bad & bad.shift(1)` یعنی «این هفته و هفته‌ی قبل هر دو بد بوده‌اند».
- `mon.iloc[[0, 10, ...]]` فقط چند ردیف نمونه را برای چاپ برمی‌دارد.
- در بخش [retrain](../12-glossary.md#term-retrain)، `pick` سی درصد ردیف‌های train را به‌تصادف انتخاب می‌کند. همان تغییر املا را روی متن‌شان اعمال می‌کنیم و این نسخه‌های بازنویسی‌شده را کنار نسخه‌های اصلی به آموزش می‌دهیم (`pd.concat`).

خروجی:

</div>

```text
reference: 43953 validation comments, vocabulary of 29738 words, OOV rate 0.010, threshold 0.14

[1] weekly monitor (inputs are available at once; recall/F1 need labels that arrive later)
 week    n  flagged   psi   oov  recall    f1
    0  920    0.278 0.009 0.012   0.974 0.843
   10  970    0.309 0.010 0.011   0.983 0.851
   20  921    0.273 0.009 0.012   0.976 0.774
   28  904    0.309 0.014 0.010   0.972 0.846
   29 1064    0.305 0.004 0.011   0.983 0.840
   30 1117    0.344 1.032 0.012   0.985 0.688
   31 1050    0.344 1.070 0.012   0.983 0.765
   32 1073    0.324 1.058 0.010   0.986 0.742
   35  980    0.302 1.022 0.010   0.994 0.703
   40 1116    0.308 1.009 0.010   0.971 0.732

[2] reference OOV rate 0.010 (validation); first alert at week 31 (the shift starts at week 30)
    variant 'one bad week is enough': first alert at week 30, false alerts before week 30: 0
    false alerts before week 30: 0 | weeks flagged after: 23 of 24
    mean recall before 0.981 -> after 0.983; mean F1 0.820 -> 0.719
[3] champion (not retrained)           on the shifted weeks: precision 0.569 recall 0.982 F1 0.721
[3] retrained with the new spelling    on the shifted weeks: precision 0.690 recall 0.974 F1 0.808
    champion   on the UNshifted weeks (retraining must not hurt them): F1 0.821
    retrained  on the UNshifted weeks (retraining must not hurt them): F1 0.830
```

<div dir="rtl">

### خواندن نتیجه

</div>

![نمودار هفتگی مانیتورینگ زنده: جهش PSI در هفته‌ی 30 و افت بی‌سروصدای F1 با وجود recall ثابت](../figures/p07_monitoring_week30.png)

<div dir="rtl">

> **یادآوری: توزیع، PSI و OOV در مانیتورینگ این فصل**
>
> **چیست؟** توزیع یعنی مقدارها چطور پخش شده‌اند. PSI می‌گوید پخش‌شدن امتیازهای این هفته چقدر با پخش‌شدن امتیازهای مرجع فرق دارد. واژگان فهرست کلمه‌هایی است که مدل در آموزش دیده. OOV سهم کلمه‌های هفته است که در این فهرست نیستند.
>
> **چرا اینجا؟** برچسب‌ها دیر می‌رسند، ولی امتیازها و کلمه‌ها همان لحظه در دسترس‌اند. برای زودتر فهمیدن اینکه دنیا عوض شده، دو آشکارساز مکمل لازم است. هر کدام یک نوع تغییر را می‌بیند و دیگری را نه.
>
> **چطور؟** مرجع از validation می‌آید: 43,953 نظر، واژگان 29,738 کلمه، OOV برابر 0.010. قبل از هفته‌ی 30، PSI بین 0.004 و 0.032 و OOV حدود 0.01 است. از هفته‌ی 30 PSI به حدود 1.0 می‌پرد ولی OOV تکان نمی‌خورد (0.010 تا 0.012). چرا؟ «aali» در آموزش 21 بار دیده شده، پس برای مدل ناشناخته نیست، فقط نادر است. ولی کلمه‌ی «عالی» که قبلاً بسیار رایج بود حالا کم می‌آید، پس شکل توزیع امتیازها عوض می‌شود و PSI آن را می‌گیرد. دام: «OOV پایین یعنی همه‌چیز خوب است». باید هر دو را با هم ببینیم.
>
> برای جزئیات بیشتر: [فصل 1، توزیع‌ها و histogram](../01-stats-ml-fundamentals.md#distributions) و [واژگان](../01-stats-ml-fundamentals.md#vocabulary)
>
> **خودآزمایی:** اگر مشتری‌ها ناگهان کلمه‌هایی بنویسند که هرگز در آموزش نبوده‌اند، کدام آشکارساز اول بالا می‌رود، PSI یا OOV؟
>
> <details>
> <summary dir="rtl">جواب</summary>
>
> <div dir="rtl">
>
> OOV، چون مستقیم سهم کلمه‌های ندیده را می‌شمارد. PSI هم ممکن است بالا برود، ولی OOV برای این نوع تغییر حساس‌تر است.
>
> </div>
>
> </details>

- **قبل از هفته‌ی 30** همه‌چیز آرام است: PSI حدود 0.004 تا 0.032 (همیشه زیر 0.1)، OOV حدود 0.01 (برابر مرجع validation)، و هیچ هشدار الکی‌ای نداریم.
  - F1 هفتگی حتی بدون drift نوسان دارد. هفته‌ی 20 فقط 0.774 است.
  - دلیلش این است که سهم شکایت‌ها در آن هفته کمتر بود (0.179 در برابر 0.236 در هفته‌ی 10)، و [precision](../12-glossary.md#term-precision) به سهم کلاس‌ها حساس است. چرا؟ فرض کن مدل همیشه همه‌ی شکایت‌ها را می‌گیرد و 5٪ نظرهای مثبت را اشتباه می‌فرستد. در هفته‌ای با 200 شکایت و 800 مثبت، 40 هشدار اشتباه کنار 200 شکایت درست داریم (`precision = 83٪`)؛ اما در هفته‌ای با 50 شکایت و 950 مثبت، حدود 48 هشدار اشتباه کنار فقط 50 شکایت درست داریم (`precision = 51٪`)، بدون اینکه مدل ذره‌ای بدتر شده باشد.
  - برای همین هشدار را روی PSI و OOV گذاشتیم، نه روی یک F1 تک‌هفته‌ای.
- **از هفته‌ی 30** PSI ناگهان حدود 1.0 تا 1.1 می‌شود. این بسیار بالاتر از 0.25 است که «تغییر بزرگ» حساب می‌شود.
  - سهم OOV تقریباً تکان نمی‌خورد (0.010 تا 0.012). دلیلش این است که «aali» و «khob» به شکل لاتین هم در داده‌ی آموزش بوده‌اند و برای مدل «ناشناخته» نیستند، فقط نادرند («aali» در داده‌ی آموزش 21 بار آمده و «عالی» 57809 بار). این هم درس است: OOV اینجا این drift را نمی‌گیرد و PSI می‌گیرد. برای همین قاعده‌ی هشدار هر دو را دارد.
  - اولین هشدار طبق قاعده‌ی «دو هفته‌ی پشت‌سرهم» در هفته‌ی 31 صادر می‌شود. یعنی با یک هفته تأخیر نسبت به شروع تغییر. این قیمت جلوگیری از هشدار الکی است.
  - بعد از آن 23 هفته از 24 هفته هشدار فعال است.
- **اثر روی کیفیت** (با برچسب‌هایی که دیرتر می‌رسند):
  - recall تقریباً ثابت می‌ماند (0.981 و بعد 0.983).
  - [precision](../12-glossary.md#term-precision) سقوط می‌کند (0.569).
  - F1 [میانگین](../12-glossary.md#term-mean) از 0.820 به 0.719 می‌رسد.
  - علت محتمل (فرضیه، چون آن را جداگانه اندازه نگرفته‌ایم): «عالی» و «خوب» قبلاً قوی‌ترین نشانه‌های مثبت بودند و حالا برای مدل ناشناخته‌اند. پس نظرهای مثبت دیگر به‌اندازه‌ی قبل از threshold پایین نمی‌مانند و بیشتر آن‌ها بی‌دلیل به پشتیبانی می‌رسند.
  - این همان خرابی ساکت است که بدون مانیتورینگ ماه‌ها پنهان می‌ماند: recall سالم است و فقط صف پشتیبانی پر از نظرهای بی‌مورد می‌شود.
- **تصمیم [retrain](../12-glossary.md#term-retrain):**
  - نسخه‌ی بازنویسی‌شده‌ی 30٪ از نظرهای قدیمی را با املای جدید به داده‌ی آموزش اضافه می‌کنیم. به این کار [augmentation](../12-glossary.md#term-augmentation) می‌گویند: ساختن مثال‌های تازه از مثال‌های موجود.
  - بعد دوباره آموزش می‌دهیم. F1 روی هفته‌های تغییریافته از 0.721 به 0.808 می‌رسد.
  - روی هفته‌های بدون تغییر هم بدتر نمی‌شود (0.830 در برابر 0.821).
  - پس در این سناریو retrain می‌ارزد. ولی قبل از انتشار باید همان مسیر بخش اول (قاعده‌ی promotion و shadow) را طی کند.

<a id="sec-5"></a>

## جمع‌بندی پروژه

در هفت چالش این کارها را کردیم:

1. داده‌ی خام را بازجویی کردیم.
2. نشت ستاره و تکراری‌ها را گرفتیم و [برچسب‌های مبهم](../12-glossary.md#term-label-noise) را کنار گذاشتیم.
3. تقسیم و [baseline](../12-glossary.md#term-baseline) را درست انتخاب کردیم و دیدیم Naive [Bayes](../12-glossary.md#term-bayes) ساده F1 برابر 0.826 می‌گیرد.
4. threshold را از هزینه ساختیم و [calibration](../12-glossary.md#term-calibration) را سنجیدیم.
5. خطاها را خواندیم و فهمیدیم بخشی از «[false alarm](../12-glossary.md#term-false-alarm)»ها شکایت پنهان‌اند. همچنین دیدیم در داده‌ی بعد از آموزش (2023 تا ژانویه‌ی 2025) [drift](../12-glossary.md#term-drift) مهمی نیست.
6. مدل را به 81 کیلوبایت رساندیم و در [Node](../12-glossary.md#term-typescript) بردیم.
7. برای انتشار و مانیتورینگ قاعده نوشتیم.

مهم‌تر از هر عدد، **روش** است: هر تصمیم با یک اندازه‌گیری و یک قاعده‌ی از پیش‌نوشته.

<a id="sec-6"></a>

## اشتباهات رایج

- **نوشتن قاعده‌ی promotion بعد از دیدن نتیجه.** هر قاعده‌ای که بعد از دیدن عدد نوشته شود، به‌طور ناخودآگاه به نفع مدل جدید خم می‌شود.
- **مقایسه‌ی دو مدل با ردیف‌های متفاوت.** paired bootstrap فقط وقتی معنا دارد که هر دو مدل روی ردیف‌های یکسان ارزیابی شوند.
- **انتظار برای برچسب.** برچسب دیر می‌رسد؛ مانیتور بدون برچسب (PSI، OOV، میانگین امتیاز) را از روز اول بگذار.
- **هشدار روی یک هفته.** یک هفته‌ی غیرعادی (تعطیلات) هشدار الکی می‌دهد؛ شرط «دو هفته‌ی پشت‌سرهم» یا میانگین متحرک بگذار.
- **retrain بی‌دلیل یا دیرهنگام.** هر دو خطرناک‌اند. شواهد (PSI، OOV، کیفیت) تعیین‌کننده‌اند، نه تقویم.

<a id="sec-7"></a>

## تمرین‌ها

**تمرین 1.** وقتی drift‌ای نداریم، PSI یک «هفته‌ی» 1000 نظری از دوره‌ی test چند بار از 0.1 رد می‌شود؟ (200 هفته‌ی تصادفی بساز.)

<details>
<summary dir="rtl">حل</summary>

<div dir="ltr">

```python
# pv: model scores of the validation rows (the PSI reference), pt: scores of the test rows (as in p04)
rng = np.random.default_rng(42)
fals = 0
for _ in range(200):
    cur = rng.choice(pt, 1000, replace=False)       # a random "week" of 1000 test comments
    fals += plib.psi(pv, cur) > 0.1
print(f"weeks with PSI > 0.1 out of 200 random 1000-comment weeks drawn from the test period: {fals}")
```

</div>

(نسخه‌ی کامل در `p09_exercises.py`.) خروجی:

<div dir="ltr">

```text
weeks with PSI > 0.1 out of 200 random 1000-comment weeks drawn from the test period: 0
```

</div>

صفر بار از 200. یعنی آستانه‌ی 0.1 برای هفته‌های 1000 نظری در این مسئله هشدار الکی نمی‌دهد. اگر داده‌ی هفتگی تو کمتر است (مثلاً 100 نظر)، PSI نویز بیشتری دارد و باید آستانه را بالاتر ببری؛ همین آزمایش را با نمونه‌ی کوچک‌تر تکرار کن.

</details>

**تمرین 2.** قاعده‌ی هشدار را از «دو هفته‌ی پشت‌سرهم» به «یک هفته» تغییر بده. اولین هشدار چه زمانی می‌آید و آیا هشدار الکی هم پیدا می‌شود؟

<details>
<summary dir="rtl">حل</summary>

خود اسکریپت این حالت را هم چاپ می‌کند (خط `variant`). با قاعده‌ی «یک هفته‌ی بد کافی است» اولین هشدار در هفته‌ی 30 می‌آید، یعنی یک هفته زودتر از قاعده‌ی دو هفته‌ای که هفته‌ی 31 بود. قبل از هفته‌ی 30 هم هیچ هشدار الکی‌ای نداریم (0 مورد). یعنی در این داده حساسیت بیشتر بدون هزینه بود.

ولی در داده‌ی تو که هفته‌های پرنوسان (مثل تعطیلات) دارد ممکن است این‌طور نباشد. هر دو قاعده را روی چند ماه گذشته امتحان کن و تعداد هشدار الکی را بشمار.

</details>

**تمرین 3 (فکری).** اگر challenger به‌جای 193953 نظر روی همان 150000 نظر قبلی با یک هایپرپارامتر ([hyperparameter](../12-glossary.md#term-hyperparameter)؛ تنظیمی مثل `C` که پیش از آموزش تعیین می‌شود) دیگر آموزش دیده باشد، قاعده‌ی promotion را عوض می‌کنی؟

<details>
<summary dir="rtl">حل</summary>

نه. قاعده به منشأ challenger کاری ندارد؛ فقط به شواهد روی داده‌ی نگه‌داشته‌شده نگاه می‌کند.

ولی اگر هم‌زمان چند challenger آزمودی، باید حواست به «تعدد مقایسه‌ها» باشد. هرچه تعداد نامزدها بیشتر باشد، شانس اینکه یکی فقط از روی اقبال خوب به نظر برسد بیشتر است. آستانه را سخت‌تر کن یا تأییدش را روی یک بخش تازه‌ی دیگر از زمان تکرار کن.

</details>

</div>

<a id="sec-8"></a>

<div dir="rtl">

## منابع

</div>

<div dir="rtl">

- NumPy — [`numpy.random.Generator.integers`](https://numpy.org/doc/stable/reference/random/generated/numpy.random.Generator.integers.html) (نمونه‌گیری bootstrap)
- Python — [`os.replace`](https://docs.python.org/3/library/os.html#os.replace) (تعویض اتمیک فایل)
- scikit-learn — [`LogisticRegression`](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LogisticRegression.html)
- جزئیات champion/challenger، shadow و drift با مثال کوچک‌تر: [فصل 9](../09-model-lifecycle.md)

</div>

<!-- nav-footer -->
---

<div dir="rtl">

قبلی: [چالش 6 — مدل را کوچک کنیم و در یک سرویس TypeScript بنشانیم](06-package-and-serve.md) · [فهرست دوره](../README.md) · بعدی: [فصل 11: بعد از این چه؟ کجا مدل سبک کافی نیست](../11-what-next.md)

<sub>[یادستان](https://yaadestan.com) — <bdi>https://yaadestan.com</bdi></sub>

</div>
<!-- /nav-footer -->

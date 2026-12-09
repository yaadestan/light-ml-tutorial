<div dir="rtl">

# فصل 9: چرخه‌ی عمر مدل در production

</div>

<div dir="rtl">

> **هدف:** یاد بگیری یک مدل سبک را مثل یک «محصول نرم‌افزاری» نگه‌داری کنی. یعنی داده‌اش نسخه داشته باشد؛ تست نهایی‌اش دست‌نخورده بماند؛ مدل جدید فقط با شواهد جای مدل قبلی را بگیرد؛ تغییر دنیا، که به آن «[رانش داده](12-glossary.md#term-data-drift)» ([drift](12-glossary.md#term-drift)) می‌گویند، به‌موقع فهمیده شود؛ حریم خصوصی رعایت شود؛ و در آخر مدل داخل یک سرویس [TypeScript](12-glossary.md#term-typescript)/Node اجرا شود.

تا اینجا مدل ساختیم و ارزیابی کردیم. ولی مدلی که یک بار روی لپ‌تاپ خوب جواب داده، هنوز «محصول» نیست. «محصول» یعنی مدلی که در [production](12-glossary.md#term-production) (محیط واقعی و زنده‌ای که کاربران از آن استفاده می‌کنند) کار می‌کند و تو می‌توانی سه سؤال را درباره‌اش جواب بدهی:

1. *این مدل با کدام داده ساخته شد و می‌توانم دقیقاً همان را دوباره بسازم؟*
2. *مدل جدید واقعاً بهتر است یا فقط به‌نظر می‌آید؟ اگر بدتر شد چطور برگردم؟*
3. *شش ماه بعد که دنیا عوض شد، از کجا بفهمم؟*

این فصل برای همین سه سؤال است. سناریوی ما فیلتر پیامک [اسپم](12-glossary.md#term-spam-ham) (SMS Spam Collection) است، چون کوچک است و با لپ‌تاپ در چند ثانیه اجرا می‌شود. هر چیزی که اینجا یاد می‌گیری درباره‌ی هر مدل سبک دیگری هم صدق می‌کند. اگر مدل متنی این فصل ([tf-idf](12-glossary.md#term-tf-idf) و [logistic regression](12-glossary.md#term-logistic-regression)) برایت تازه است، دو جا را ببین: tf-idf در [فصل 3، بخش 1، زیربخش «TF-IDF و cosine»](03-fuzzy-matching.md#er-intuition) توضیح داده شده، و مدل خطی روی متن (با sigmoid و threshold) در [فصل 2](02-text-classification.md) و [مبانی](01-stats-ml-fundamentals.md#sigmoid). دقت کن که فصل 2 برای ساخت ویژگی از hashing استفاده می‌کند، نه tf-idf. هر جا از آن‌ها چیزی لازم باشد، همین‌جا هم کوتاه یادآوری می‌کنیم.

</div>

<a id="sec-1"></a>

<div dir="rtl">

## نقشه‌ی فصل و ترتیب اجرا

</div>

<div dir="rtl">

اسکریپت‌ها را به‌ترتیب شماره اجرا کن، چون بعضی خروجی قبلی را می‌خوانند (در پوشه‌ی `outputs/ch09/`). همه‌ی دستورها از ریشه‌ی پروژه (کنار `pyproject.toml`) اجرا می‌شوند.

</div>

![چرخه‌ی عمر مدل: نسخه‌بندی، split زمانی، champion/challenger، shadow، drift، حریم خصوصی، export](figures/ch09_lifecycle.svg)

<div dir="rtl">

| اسکریپت | چه می‌کند | به چه نیاز دارد |
|---|---|---|
| `code/ch09_lib.py` | توابع مشترک: خواندن داده، [shard](12-glossary.md#term-data-versioning)، manifest، [PSI](12-glossary.md#term-psi) | - |
| `code/ch09_01_versioning.py` | shard‌های immutable، manifest، [checksum](12-glossary.md#term-checksum)، [split زمانی](12-glossary.md#term-temporal-split) | - |
| `code/ch09_02_promotion.py` | [champion/challenger](12-glossary.md#term-champion-challenger)، قانون [promotion](12-glossary.md#term-promotion)، [registry](12-glossary.md#term-registry)، rollback | خروجی 01 |
| `code/ch09_03_shadow.py` | [shadow deployment](12-glossary.md#term-shadow-mode) | خروجی 02 |
| `code/ch09_04_drift.py` | PSI، [KS](12-glossary.md#term-ks-test)، [ADWIN](12-glossary.md#term-adwin)، [یادگیری آنلاین](12-glossary.md#term-online-learning) با [river](12-glossary.md#term-river) | خروجی 02 |
| `code/ch09_05_privacy.py` | [masking](12-glossary.md#term-masking) و [k-anonymity](12-glossary.md#term-k-anonymity) | - |
| `code/ch09_06_export.py` | export به [JSON](12-glossary.md#term-json) و [ONNX](12-glossary.md#term-onnx) | خروجی 01 |
| `code/ch09_07_sample_size.py` | عرض بازه‌ی bootstrap بر حسب n، آزمون علامت برای shadow، PSI طول در برابر امتیاز | خروجی 02 |
| `code/ch09_score.ts` | امتیازدهی در Node با وزن‌های JSON | خروجی 06 |
| `code/ch09_score_onnx.mjs` | امتیازدهی در Node با onnxruntime-node | خروجی 06 و `npm install` |
| `code/ch09_exercises.py` | حل تمرین‌ها | خروجی 02 |

</div>

```bash
uv run python code/ch09_01_versioning.py
uv run python code/ch09_02_promotion.py
uv run python code/ch09_03_shadow.py
uv run python code/ch09_04_drift.py
uv run python code/ch09_05_privacy.py
uv run python code/ch09_06_export.py
uv run python code/ch09_07_sample_size.py
node code/ch09_score.ts
```

<div dir="rtl">

دو اسکریپت آخر (`.ts` و `.mjs`) پایتون نیستند و با Node.js اجرا می‌شوند (نسخه‌ی 24 یا بالاتر). این بخش برای تو که برنامه‌نویس TypeScript هستی آشناترین بخش فصل است: همان مدلی را که در پایتون آموزش دادیم در یک سرویس Node اجرا می‌کنیم و عدد خروجی را با پایتون مقایسه می‌کنیم. اگر Node نصب نیست، این بخش را (بخش 7) رد کن؛ بقیه‌ی فصل به آن نیاز ندارد ([نصب Node در راه‌اندازی](00-setup.md#setup-env)).

> **دو نکته‌ی صادقانه درباره‌ی داده.** (1) مجموعه‌داده‌ی SMS هیچ ستون زمان ندارد؛ ما ترتیب فایل را به‌عنوان یک «زمان ساختگی» (`ts`) به کار می‌بریم تا مکانیک [split](12-glossary.md#term-split) زمانی را تمرین کنیم. در پروژه‌ی واقعی باید زمان واقعی رویداد را داشته باشی. (2) مجموعه‌داده فرستنده ندارد؛ در بخش حریم خصوصی `user` را ساختگی (تصادفی با [seed](12-glossary.md#term-seed) ثابت) می‌سازیم و صریحاً می‌گوییم ساختگی است. هر جا نتیجه‌ای «شبیه‌سازی» باشد، در متن همین را می‌نویسیم.

</div>

<!-- data-box: sms-spam -->

<div dir="rtl">

**داده‌ها.** دانلود و بررسی [SHA-256](12-glossary.md#term-sha-256) با یک دستور انجام می‌شود (اسکریپت‌ها خودشان هم در صورت نبودن داده آن را می‌گیرند). جزئیات هر مجموعه‌داده:

</div>

| `sms-spam` | SMS Spam Collection (en) |
|---|---|
| Source page | <https://archive.ics.uci.edu/dataset/228/sms+spam+collection> |
| Direct file URL | <https://archive.ics.uci.edu/static/public/228/sms+spam+collection.zip> |
| Licence | CC BY 4.0 - <https://creativecommons.org/licenses/by/4.0/> |
| Size | 203.4 KB download, 483.8 KB on disk |
| Command | `uv run python code/get_data.py sms-spam` |
| Manual download | save as `data/sms-spam/sms+spam+collection.zip`; then unzip it inside `data/sms-spam/` and delete the zip, so that these files exist: `SMSSpamCollection`, `readme` |
| Offline copy | `datasets/sms-spam/` is tracked in git (the licence allows redistribution), so the scripts also work offline |

<div dir="rtl">

اگر دانلود خودکار جواب نداد (فیلتر، proxy، آفلاین)، فایل‌ها را با مرورگر از «Direct file URL» بگیر و دقیقاً در مسیر `data/<name>/` بگذار (اگر فایل zip است، آن را داخل همان پوشه باز کن)؛ بعد `uv run python code/get_data.py --verify` را اجرا کن تا هش فایل‌ها چک شود. نسخه‌ی آفلاین مجموعه‌داده‌هایی که مجوزشان اجازه می‌دهد در پوشه‌ی `datasets/` هست و اسکریپت‌ها در نبود `data/` خودکار از آن استفاده می‌کنند.

</div>

<!-- /data-box -->

---

<a id="versioning"></a>

<div dir="rtl">

## 1. نسخه‌بندی داده: shard‌های immutable، manifest و checksum

</div>

<div dir="rtl">

### شهود

فرض کن دو هفته پیش مدلی ساختی و حالا کسی می‌پرسد «با چه داده‌ای؟». اگر داده یک فایل `train.csv` است که هر کس گاهی یک ردیف به آن اضافه یا اصلاح می‌کند، جواب نداری. راه‌حل شبیه کاری است که Git و Docker می‌کنند:

- داده را به **shard** (تکه‌های کوچک فایل؛ ما از فایل‌های `.jsonl` استفاده می‌کنیم که هر خطشان یک ردیف JSON است) می‌شکنیم و هر shard بعد از نوشته‌شدن **هرگز تغییر نمی‌کند** (immutable). داده‌ی جدید یعنی shard جدید.
- یک **[manifest](12-glossary.md#term-manifest)** (فهرست) می‌نویسیم: اسم هر shard، تعداد ردیف، بازه‌ی زمانی، و **sha256** محتوایش. sha256 یک تابع [hash](12-glossary.md#term-hash) است: هر محتوا را به یک «اثر انگشت» 64 نویسه‌ای تبدیل می‌کند و اگر حتی یک بایت عوض شود، اثر انگشت کاملاً فرق می‌کند. به همین اثر انگشت **[checksum](12-glossary.md#term-checksum)** هم می‌گویند.
- **شناسه‌ی نسخه‌ی مجموعه‌داده** = sha256 خودِ manifest. پس نسخه یعنی «این دقیقاً همان مجموعه‌ی بایت‌ها».

مثال کوچک: manifest نسخه‌ی v1 سه shard دارد با hash‌های `a1…`, `b2…`, `c3…`. برای v2 یک shard چهارم اضافه می‌کنیم و manifest جدید می‌نویسیم. سه shard قبلی دست‌نخورده‌اند، پس مدل‌های آموزش‌دیده روی v1 همچنان قابل بازتولیدند و هر کس بخواهد می‌تواند «v2 منهای v1» را دقیق بگیرد.

</div>

![shardهای ثابت و manifest هر نسخه با sha256؛ v2 یک shard تازه اضافه می‌کند](figures/ch09_versioning.svg)

<div dir="rtl">

برای اینکه هیچ‌وقت روی داده‌ی خراب آموزش ندهی، تابع `load_split` قبل از خواندن، checksum همه‌ی shard‌ها را وارسی می‌کند و در صورت اختلاف همان لحظه با خطای صریح متوقف می‌شود (به این رفتار fail fast می‌گویند).

### تکراری‌ها و نشت داده (leakage)

در SMS پیام‌های دقیقاً تکراری زیادی هست. فرض کن یکی از آن‌ها در [train](12-glossary.md#term-train-val-test) باشد و نسخه‌ی عیناً مشابهش در test. آن‌وقت به‌جای اینکه ببینیم مدل چیزی یاد گرفته یا نه، فقط حافظه‌اش را امتحان کرده‌ایم. به این اتفاق [نشت داده](12-glossary.md#term-leakage) (leakage) می‌گویند ([مبانی، leakage](01-stats-ml-fundamentals.md#leakage)). پس در `load_sms` تکراری‌های دقیق را حذف می‌کنیم (اولی می‌ماند). تعداد بعد از حذف: 5171 پیام (از 5574 ردیف خام فایل).

> **یادآوری: نشت داده (leakage) در این فصل**
>
> **چیست؟** فرض کن یک پیام اسپم دقیقاً یکسان دو بار در فایل آمده است. یک نسخه در train می‌افتد و نسخه‌ی دیگر در test. مدل پیام test را قبلاً دیده است، پس فقط آن را به یاد می‌آورد. نشت داده یعنی اطلاعاتی از test (یا از آینده) به آموزش راه پیدا کند.
>
> **چرا اینجا؟** test باید نشان بدهد مدل با پیام **تازه** چه می‌کند. اگر تکراری‌ها بمانند، عدد test از واقعیت بهتر می‌شود و ما به مدل بیش از حد اعتماد می‌کنیم. این خطا در خروجی هیچ هشداری نمی‌دهد، فقط عدد را قشنگ‌تر نشان می‌دهد.
>
> **چطور؟** قدم 1: فایل خام 5574 ردیف دارد. قدم 2: `load_sms` با `drop_duplicates(subset="text", keep="first")` ردیف‌هایی را حذف می‌کند که ستون `text` آن‌ها با ردیف قبلی یکسان است (`keep="first"` یعنی نسخه‌ی اول می‌ماند). قدم 3: 5171 ردیف می‌ماند، یعنی 403 ردیف تکراری حذف شده است. بعد از این می‌توانیم split کنیم. دام رایج: این کار فقط تکراری‌های **دقیق** را می‌گیرد؛ دو پیام که یک حرفشان فرق دارد هنوز هر دو می‌مانند.
>
> برای جزئیات بیشتر: [فصل 1، data leakage](01-stats-ml-fundamentals.md#leakage)
>
> **خودآزمایی:** اگر تکراری‌ها را حذف نمی‌کردیم، precision و recall روی test معمولاً بهتر دیده می‌شد یا بدتر؟

<details>
<summary dir="rtl">جواب</summary>

<div dir="rtl">

بهتر. مدل بعضی پیام‌های test را قبلاً در train دیده بود، پس عدد خوش‌بینانه می‌شد و با داده‌ی واقعی و تازه همخوان نبود.

</div>

</details>

</div>

<div dir="rtl">

### کد: توابع مشترک

</div>

```python
"""Chapter 09 helpers: SMS data loading, immutable shards, manifest + checksums."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd

import common


def load_sms() -> pd.DataFrame:
    """Return the SMS Spam Collection as columns: ts (int), label (0 ham / 1 spam), text.

    The dataset has NO timestamps. We use the file order as a *pseudo* timeline,
    only to practise temporal splitting mechanics. Exact duplicate texts are dropped
    (keeping the first) because duplicates across splits are a classic leakage source.
    """
    folder = common.dataset_dir("sms-spam")
    df = pd.read_csv(folder / "SMSSpamCollection", sep="\t", header=None,
                     names=["label", "text"], quoting=3, encoding="utf-8")  # quoting=3: treat " as ordinary text
    df = df.drop_duplicates(subset="text", keep="first").reset_index(drop=True)
    df["label"] = (df["label"] == "spam").astype(int)
    df.insert(0, "ts", range(len(df)))
    return df


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):  # read 1 MiB at a time
            h.update(chunk)
    return h.hexdigest()


def write_shards(df: pd.DataFrame, folder: Path, shard_size: int, start_index: int = 0) -> list[dict]:
    """Write df as immutable JSON-lines shards. Existing shard files are never overwritten."""
    folder.mkdir(parents=True, exist_ok=True)
    entries = []
    for i, lo in enumerate(range(0, len(df), shard_size)):
        part = df.iloc[lo:lo + shard_size]
        path = folder / f"shard-{start_index + i:04d}.jsonl"
        if path.exists():
            raise FileExistsError(f"{path} already exists: shards are immutable")
        part.to_json(path, orient="records", lines=True, force_ascii=False)
        os.chmod(path, 0o444)  # read-only on disk: a guard rail, not real security
        entries.append({"file": path.name, "rows": len(part), "ts_min": int(part.ts.min()),
                        "ts_max": int(part.ts.max()), "sha256": sha256_file(path)})
    return entries


def write_manifest(folder: Path, shards: list[dict], splits: dict, version: str) -> str:
    """Write manifest.json and return the dataset version id (sha256 of its content)."""
    manifest = {"version": version, "schema": {"ts": "int", "label": "int", "text": "str"},
                "shards": shards, "splits": splits}
    body = json.dumps(manifest, indent=2, sort_keys=True)
    path = folder / "manifest.json"
    path.write_text(body, encoding="utf-8")
    return hashlib.sha256(body.encode("utf-8")).hexdigest()


def verify_manifest(folder: Path) -> list[str]:
    """Return a list of problems (empty list = dataset intact)."""
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    problems = []
    for s in manifest["shards"]:
        p = folder / s["file"]
        if not p.exists():
            problems.append(f"missing {s['file']}")
        elif sha256_file(p) != s["sha256"]:
            problems.append(f"checksum mismatch {s['file']}")
    return problems


def load_split(folder: Path, split: str) -> pd.DataFrame:
    """Load the shards that belong to a named split ('train' / 'val' / 'test')."""
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    problems = verify_manifest(folder)
    if problems:  # never train or evaluate on data that fails its checksum
        raise RuntimeError(f"dataset corrupted: {problems}")
    names = manifest["splits"][split]
    return pd.concat([pd.read_json(folder / n, lines=True) for n in names], ignore_index=True)


def psi(ref, cur, bins=10, eps=1e-4):
    """Population Stability Index. Bin edges come from the REFERENCE quantiles only."""
    edges = np.quantile(ref, np.linspace(0, 1, bins + 1))
    edges[0], edges[-1] = -np.inf, np.inf
    edges = np.unique(edges)
    r = np.histogram(ref, edges)[0] / len(ref)
    c = np.histogram(cur, edges)[0] / len(cur)
    r, c = np.clip(r, eps, None), np.clip(c, eps, None)  # eps: an empty bin must not give log(0)
    return float(np.sum((c - r) * np.log(c / r)))
```

<div dir="rtl">

### کد: اسکریپت اول

</div>

```python
"""Chapter 09 / part 1: immutable shards, manifest + checksums, temporal split, frozen test set."""
import shutil

import ch09_lib as lib
import common

df = lib.load_sms()
print("rows after dedupe:", len(df), "| spam share: %.3f" % df.label.mean())

# ---- 1) v1: first 4000 rows as 1000-row shards, split by TIME (shard order) ----
folder = common.out_dir() / "ch09" / "dataset_v1"
if folder.exists():  # re-runnable demo: unlock read-only files, then delete
    for p in folder.glob("*"):
        p.chmod(0o666)
    shutil.rmtree(folder)
v1 = df.iloc[:4000]
shards = lib.write_shards(v1, folder, shard_size=1000)
names = [s["file"] for s in shards]
splits = {"train": names[:2], "val": names[2:3], "test": names[3:]}  # oldest -> newest
v1_id = lib.write_manifest(folder, shards, splits, version="v1")
print("v1 version id:", v1_id[:16], "| shards:", names)
print("verify:", lib.verify_manifest(folder) or "OK")

for split in ("train", "val", "test"):
    part = lib.load_split(folder, split)
    print(f"{split:5s} rows={len(part):5d} ts=[{part.ts.min()}, {part.ts.max()}] spam={part.label.mean():.3f}")

# ---- 2) the frozen benchmark is read-only: writing to it fails ----
try:
    (folder / names[3]).write_text("oops")
except PermissionError:
    print("write to frozen shard -> PermissionError (good)")

# ---- 3) tampering is detected by the checksum ----
tamper = common.out_dir() / "ch09" / "dataset_v1_tampered"
if tamper.exists():
    for p in tamper.glob("*"):
        p.chmod(0o666)
    shutil.rmtree(tamper)
shutil.copytree(folder, tamper)
victim = tamper / names[0]
victim.chmod(0o666)
victim.write_text(victim.read_text(encoding="utf-8").replace("free", "FREE", 1), encoding="utf-8")
print("tampered copy ->", lib.verify_manifest(tamper))

# ---- 4) v2 = v1 shards (untouched) + one new shard; a NEW manifest, old one unchanged ----
folder2 = common.out_dir() / "ch09" / "dataset_v2"
if folder2.exists():
    for p in folder2.glob("*"):
        p.chmod(0o666)
    shutil.rmtree(folder2)
shutil.copytree(folder, folder2)
new = lib.write_shards(df.iloc[4000:5000], folder2, shard_size=1000, start_index=4)
splits2 = {"train": names[:3], "val": [new[0]["file"]], "test": names[3:]}  # same frozen test shard
v2_id = lib.write_manifest(folder2, shards + new, splits2, version="v2")
print("v2 version id:", v2_id[:16], "| frozen test shard identical:",
      shards[3]["sha256"] == [s for s in shards + new if s["file"] == names[3]][0]["sha256"])
print("v1 still verifies:", lib.verify_manifest(folder) or "OK")
```

<div dir="rtl">

خروجی واقعی:

</div>

```text
rows after dedupe: 5171 | spam share: 0.126
v1 version id: 99cedbd43b773301 | shards: ['shard-0000.jsonl', 'shard-0001.jsonl', 'shard-0002.jsonl', 'shard-0003.jsonl']
verify: OK
train rows= 2000 ts=[0, 1999] spam=0.139
val   rows= 1000 ts=[2000, 2999] spam=0.116
test  rows= 1000 ts=[3000, 3999] spam=0.126
write to frozen shard -> PermissionError (good)
tampered copy -> ['checksum mismatch shard-0000.jsonl']
v2 version id: f80c840de824d044 | frozen test shard identical: True
v1 still verifies: OK
```

<div dir="rtl">

چند نکته از خروجی:

- split به‌صورت **زمانی** است: train = دو shard اول، val = shard سوم، test = shard چهارم. یعنی همیشه از گذشته به آینده.
- shard تست read-only شد و نوشتن در آن `PermissionError` داد. این فقط یک نرده‌ی محافظ است (امنیت واقعی نیست)؛ محافظ واقعی همان checksum در manifest است.
- نسخه‌ی دست‌کاری‌شده با `checksum mismatch` گرفته شد.
- manifest ‏v2 یک shard جدید دارد، ولی shard تست همان است. تست «منجمد» (frozen) یعنی همین.

</div>

---

<a id="sec-3"></a>

<div dir="rtl">

## 2. split زمانی و benchmark منجمد

</div>

<div dir="rtl">

### چرا split تصادفی گاهی دروغ می‌گوید؟

هر مجموعه‌داده را برای آموزش به سه بخش train، validation و test تقسیم می‌کنیم؛ توضیح کامل در [مبانی](01-stats-ml-fundamentals.md#train-val-test) آمده است. در production مدل همیشه روی **آینده** کار می‌کند. اگر داده را تصادفی بُر بزنی، ردیف‌های «فردا» در train می‌افتند و مدل از آینده نشت می‌گیرد و نتیجه‌ی test خوش‌بینانه می‌شود ([مبانی، split زمانی](01-stats-ml-fundamentals.md#temporal-split)). پس:

- **train**: قدیمی‌ترین بخش.
- **validation (val)**: بعدی؛ برای انتخاب تنظیم‌های مدل ([hyperparameter](12-glossary.md#term-hyperparameter)، مثل `C`) و [آستانه](12-glossary.md#term-threshold)‌ی تصمیم (threshold: عددی که اگر احتمال اسپم‌بودن از آن بیشتر باشد، پیام را اسپم اعلام می‌کنیم).
- **test**: جدیدترین بخش؛ فقط برای گزارش نهایی.

> **یادآوری: train / validation / test، split زمانی و peeking در این فصل**
>
> **چیست؟** فرض کن یک کتاب تمرین داری. حل تمرین‌ها یعنی train، یک آزمون آزمایشی برای تنظیم روش مطالعه یعنی validation، و آزمون نهایی یک بار در آخر یعنی test. اگر جواب آزمون نهایی را از قبل ببینی، نمره‌ات چیزی را نشان نمی‌دهد. split زمانی یعنی قدیمی‌ترین ردیف‌ها train باشند و جدیدترین‌ها test.
>
> **چرا اینجا؟** مدل در production پیام‌های **فردا** را می‌بیند. اگر ردیف‌ها را تصادفی قاطی کنیم، پیام‌های «فردا» در train می‌افتند و test بیش از واقعیت آسان می‌شود. اگر هم بارها با test مدل را تنظیم کنیم (peeking)، test تبدیل به val می‌شود و دیگر داوری بی‌طرف نیست.
>
> **چطور؟** داده‌ی ما تاریخ ندارد، پس ترتیب فایل را زمان فرض می‌کنیم (`ts`). خروجی `ch09_01_versioning.py`: train دارای 2000 ردیف با `ts` از 0 تا 1999 و سهم اسپم 0.139؛ val دارای 1000 ردیف (`ts` از 2000 تا 2999) با سهم اسپم 0.116؛ test دارای 1000 ردیف (`ts` از 3000 تا 3999) با سهم اسپم 0.126، یعنی 126 پیام اسپم. انتخاب `C` و threshold فقط روی val انجام می‌شود و test فقط یک بار در آخر خوانده می‌شود.
>
> برای جزئیات بیشتر: [فصل 1، train / validation / test](01-stats-ml-fundamentals.md#train-val-test)، [split زمانی](01-stats-ml-fundamentals.md#temporal-split) و [overfitting](01-stats-ml-fundamentals.md#overfitting)
>
> **خودآزمایی:** اگر ده بار با نگاه به test مدل را تغییر بدهی و بهترین را نگه داری، چه چیزی خراب می‌شود؟

<details>
<summary dir="rtl">جواب</summary>

<div dir="rtl">

عدد test دیگر صادقانه نیست. تو عملاً مدل را به test عادت داده‌ای (overfit به test)، پس عدد نهایی بالاتر از کیفیت واقعی روی داده‌ی تازه نشان داده می‌شود.

</div>

</details>

<a id="frozen-benchmark"></a>

### benchmark منجمد (frozen)

test را یک بار می‌سازی، hash آن را در manifest ثبت می‌کنی و **هرگز برای تنظیم مدل سراغش نمی‌روی**. اگر هر بار با test مدل را «بهتر» کنی، test عملاً تبدیل به val می‌شود و دیگر عدد صادقانه‌ای ندارد (به این می‌گویند *peeking*، یعنی overfit شدن به test؛ [مبانی، overfitting](01-stats-ml-fundamentals.md#overfitting)). قانون عملی:

1. همه‌ی انتخاب‌ها (threshold، C، [feature](12-glossary.md#term-feature)) فقط با val.
2. test فقط برای تصمیم نهایی «promote بشود یا نه».
3. وقتی test واقعاً لو رفت (مثلاً چون بارها از آن استفاده شد)، یک test جدید از داده‌ی تازه‌تر بساز و نسخه‌اش را عوض کن.

در این فصل split بر پایه‌ی shard است (`splits` در manifest). این را هم در نظر داشته باش که *تعداد اسپم‌ها در val کم است* (حدود 116 پیام)؛ پس هر threshold که روی آن انتخاب شود نویزی است. این موضوع در بخش بعد دیده می‌شود.

</div>

---

<a id="champion-challenger"></a>

<div dir="rtl">

## 3. champion / challenger: چه موقع مدل جدید جای قبلی را بگیرد؟

</div>

<div dir="rtl">

**[champion](12-glossary.md#term-champion-challenger)** مدل فعلی در production است و **challenger** نامزد جایگزین. قانون [promotion](12-glossary.md#term-promotion) را *قبل از دیدن نتیجه* می‌نویسیم، وگرنه ناخودآگاه آن را با نتیجه تنظیم می‌کنیم.

> **یادآوری: n-gram در این فصل**
>
> **چیست؟** فرض کن کلمه‌ی «free» را به مدل می‌دهیم. مدل عدد می‌فهمد، نه حرف. پس کلمه را به تکه‌های پشت‌سرهم از نویسه‌ها می‌شکنیم. هر تکه‌ی n نویسه‌ای یک n-gram است. اگر دو سر کلمه یک فاصله بگذاریم (« free »)، تکه‌های 3 نویسه‌ای این‌ها هستند: «&nbsp;fr»، «fre»، «ree» و «ee&nbsp;». یعنی 4 تکه.
>
> **چرا اینجا؟** قرار است challenger را با champion مقایسه کنیم. champion فقط کلمه‌های کامل را می‌بیند. اگر یک اسپمر بنویسد «fr33» به‌جای «free»، کلمه‌ی کامل عوض شده و مدل آن را نمی‌شناسد. ولی تکه‌ی «&nbsp;fr» (فاصله و fr) هم در «free» هست و هم در «fr33»، پس تکه‌های نویسه‌ای هنوز بخشی از شباهت را نگه می‌دارند و مدل کمی در برابر غلط املایی مقاوم‌تر است.
>
> **چطور؟** challenger از `TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5))` استفاده می‌کند. یعنی برای هر کلمه تکه‌های 3 و 4 و 5 نویسه‌ای می‌سازد. برای «free» با آن دو فاصله، خروجی `build_analyzer` دقیقاً 9 تکه است: 4 تکه‌ی 3 نویسه‌ای، 3 تکه‌ی 4 نویسه‌ای و 2 تکه‌ی 5 نویسه‌ای. champion با `ngram_range=(1, 2)` کلمه‌های تکی و جفتی می‌گیرد. دام رایج: n-gram بزرگ‌تر همیشه بهتر نیست، چون تعداد تکه‌ها زیاد می‌شود و هر تکه کمتر تکرار می‌شود.
>
> برای جزئیات بیشتر: [فصل 1، n-gram](01-stats-ml-fundamentals.md#ngram)
>
> **خودآزمایی:** از «ok» با دو فاصله دور آن (« ok ») چند تکه‌ی 3 نویسه‌ای به دست می‌آید؟

<details>
<summary dir="rtl">جواب</summary>

<div dir="rtl">

دو تکه: «&nbsp;ok» و «ok&nbsp;». کلمه‌ی « ok » چهار نویسه دارد (با دو فاصله) و تعداد تکه‌های 3 نویسه‌ای برابر 4 منهای 3 به‌علاوه‌ی 1 است، یعنی 2.

</div>

</details>


> **یادآوری: sigmoid و احتمال در این فصل**
>
> **چیست؟** logistic regression برای هر پیام یک «امتیاز» می‌سازد (جمع وزن‌دار ویژگی‌ها). امتیاز می‌تواند هر عددی باشد، مثلاً منفی 2 یا 5. تابع sigmoid هر امتیاز را به عددی بین 0 و 1 می‌برد که آن را احتمال اسپم‌بودن می‌خوانیم. مثلاً امتیاز 0 می‌شود 0.5، امتیاز 2 می‌شود حدود 0.881 و امتیاز منفی 2 می‌شود حدود 0.119.
>
> **چرا اینجا؟** threshold روی «احتمال» تعریف می‌شود. بدون sigmoid امتیاز خام هیچ سقف و کفی ندارد و نمی‌شود گفت «از 0.5 بیشتر یعنی اسپم».
>
> **چطور؟** `predict_proba(...)[:, 1]` همان احتمال اسپم است. بعد threshold آن را به تصمیم «اسپم یا نه» تبدیل می‌کند. دام رایج: این احتمال همیشه راست نیست. اگر مدل برای ده پیام 0.9 بدهد، این‌طور نیست که حتماً 9 تای آن‌ها اسپم باشند. درستی احتمال‌ها موضوع [فصل 8](08-calibration.md) است.
>
> برای جزئیات بیشتر: [فصل 1، sigmoid](01-stats-ml-fundamentals.md#sigmoid)
>
> **خودآزمایی:** امتیازی که sigmoid آن را 0.5 می‌کند چند است؟

<details>
<summary dir="rtl">جواب</summary>

<div dir="rtl">

صفر. در امتیاز 0 مدل کاملاً مردد است و نه به اسپم و نه به غیر اسپم تمایل دارد.

</div>

</details>


> **یادآوری: precision، recall و threshold در این فصل**
>
> **چیست؟** فرض کن مدل 121 پیام را اسپم اعلام کرده و از این 121 پیام، 114 تا واقعاً اسپم بودند. precision یعنی از آنچه اسپم خواندیم، چند درصد درست بود. recall یعنی از اسپم‌های واقعی، چند درصد را گرفتیم. threshold عددی است که اگر احتمال اسپم از آن بیشتر باشد، پیام را اسپم اعلام می‌کنیم.
>
> **چرا اینجا؟** اسپم‌ها حدود 13٪ داده‌اند، پس accuracy فریبنده است: مدلی که همه‌چیز را «غیر اسپم» بگوید روی test حدود 0.874 درست است ولی recall آن صفر است. هدف ما این است که پیام عادی کاربر در پوشه‌ی اسپم گم نشود (precision بالا) و تا جای ممکن اسپم‌ها هم گرفته شوند (recall بالا). threshold همین تعادل را تنظیم می‌کند.
>
> **چطور؟** روی test منجمد، champion با threshold برابر 0.219 این شمارش‌ها را دارد: 126 پیام اسپم واقعی، 114 تا درست گرفته شد، 7 پیام عادی به‌اشتباه اسپم شد و 12 اسپم از دست رفت. پس precision برابر 114 تقسیم بر 121 است، یعنی 0.942، و recall برابر 114 تقسیم بر 126 است، یعنی 0.905. تابع `pick_threshold` روی val کمترین threshold را می‌گیرد که precision به 0.98 یا بیشتر برسد. «کمترین» یعنی بیشترین recall زیر همان نرده‌ی محافظ. روی val، 104 از 106 پیام درست بود (precision برابر 0.981)، ولی روی test فقط 0.942 شد.
>
> برای جزئیات بیشتر: [فصل 1، precision و recall](01-stats-ml-fundamentals.md#precision-recall) و [accuracy](01-stats-ml-fundamentals.md#accuracy)
>
> **خودآزمایی:** اگر threshold را از 0.219 بالاتر ببریم، precision و recall معمولاً چه می‌شوند؟

<details>
<summary dir="rtl">جواب</summary>

<div dir="rtl">

مدل سخت‌گیرتر می‌شود و پیام کمتری را اسپم اعلام می‌کند. precision معمولاً بالا می‌رود یا ثابت می‌ماند، و recall پایین می‌آید یا ثابت می‌ماند. (این قاعده درباره‌ی یک مدل ثابت است؛ مقایسه‌ی دو مدل مختلف در بخش بعد قاعده‌ی دیگری می‌خواهد.)

</div>

</details>

در کد:

- champion: tf-idf روی کلمه‌های تکی و جفتی + logistic regression.
  - tf-idf هر پیام را به یک بردار عددی تبدیل می‌کند و به کلمه‌های نادرتر وزن بیشتری می‌دهد.
  - logistic regression یک [مدل خطی](12-glossary.md#term-linear-model) است: برای هر ویژگی یک وزن دارد و جمع وزن‌دار را به احتمال تبدیل می‌کند.
  - tf-idf در [فصل 3، بخش 1](03-fuzzy-matching.md#er-intuition) (زیربخش «TF-IDF و cosine») توضیح داده شده است. مدل خطی در [فصل 2](02-text-classification.md) و [مبانی](01-stats-ml-fundamentals.md#sigmoid) آمده؛ ولی فصل 2 ویژگی‌ها را با hashing می‌سازد و از tf-idf استفاده نمی‌کند.
  - سه گزینه‌ی کد را همین‌جا بخوان. `min_df=2` یعنی n-gramی که در کمتر از 2 پیام آمده نادیده گرفته شود. `sublinear_tf=True` یعنی شمارش `tf` به `1 + ln(tf)` تبدیل شود تا کلمه‌ی تکراری وزن بیش‌ازحد نگیرد (فصل 3 همین را دارد). `C=10` سخت‌گیری [regularization](12-glossary.md#term-regularization) را تعیین می‌کند: `C` بزرگ‌تر یعنی مدل آزادتر است که وزن‌های بزرگ بگیرد (در فصل 10 هم می‌بینی).
- challenger: tf-idf روی [char n-gram](12-glossary.md#term-char-ngram)‌های 3 تا 5، یعنی تکه‌های پشت‌سرهم 3 تا 5 نویسه‌ای. مثلاً کلمه‌ی «free» که دو سرش یک فاصله می‌گیرد (« free »)، شامل تکه‌هایی مثل «&nbsp;fr»، «fre»، «ree»، «free» و «free&nbsp;» می‌شود. این تکه‌ها در برابر غلط املایی و املای عمداً دستکاری‌شده مقاوم‌ترند ([مبانی، n-gram](01-stats-ml-fundamentals.md#ngram)).
- هر مدل threshold خودش را روی **val** می‌گیرد: کمترین threshold که [precision](12-glossary.md#term-precision) را <bdi>≥ 0.98</bdi> کند. precision یعنی از پیام‌هایی که اسپم خواندیم، چند درصدشان واقعاً اسپم بود. precision پایین یعنی پیام عادیِ کاربر در پوشه‌ی اسپم گم می‌شود، پس این معیار «نرده‌ی محافظ» ماست. [recall](12-glossary.md#term-recall) یعنی از اسپم‌های واقعی چند درصد را گرفتیم ([مبانی](01-stats-ml-fundamentals.md#precision-recall)).
- مقایسه روی test منجمد با **[bootstrap](12-glossary.md#term-bootstrap) جفتی** (چون فقط یک مجموعه‌ی test داریم و نمی‌توانیم 2000 بار از دنیای واقعی 1000 پیام تازه جمع کنیم، از همین test با جایگزینی نمونه‌برداری می‌کنیم تا شبیه‌سازی کنیم «اگر 1000 پیام کمی متفاوت می‌رسید، اختلاف دو مدل چقدر تکان می‌خورد؟»):
  1. 2000 بار از ردیف‌های test نمونه‌ای هم‌اندازه با جایگزینی می‌گیریم (ممکن است یک ردیف چند بار بیاید). برای هر دو مدل از *همان* نمونه استفاده می‌کنیم.
  2. هر بار تفاوت recall را حساب می‌کنیم.
  3. 95٪ میانی این 2000 عدد «بازه‌ی 95٪» تفاوت است؛ اگر در کل این بازه یک مدل بهتر بود، یعنی برتری‌اش شانسی نیست.
- قانون: challenger فقط وقتی promote می‌شود که هر سه شرط برقرار باشد:
  1. precision آن روی test <bdi>≥ 0.97</bdi> باشد.
  2. حد پایین بازه‌ی تفاوت recall از <bdi>-0.01</bdi> بزرگ‌تر باشد، یعنی بدتر نشده باشد.
  3. [میانگین](12-glossary.md#term-mean) تفاوت از 0 بزرگ‌تر باشد.
- **هشدار: چند نامزد روی یک test.** اگر چند challenger را روی همان test بسنجی و بهترینشان را برداری، برنده بهتر از واقعیت دیده می‌شود. دلیلش ساده است: هر عدد test کمی نویز دارد و از میان چند عدد نویزی، بزرگ‌ترین معمولاً هم از شانس خوب کمک گرفته است (مثل اینکه چند بار سکه بیندازی و فقط بهترین دور را گزارش کنی). به این مشکل «مقایسه‌ی چندگانه» می‌گویند. راه‌حل همان قاعده‌ی benchmark منجمد است: **test برای هر تصمیم یک بار خوانده می‌شود.** نامزدها را با val غربال کن و فقط یک یا دو نفر نهایی را سراغ test ببر. اگر چند نامزد را روی test دیده‌ای، بازه‌ی اطمینان برنده را خوش‌بینانه حساب کن و برای تصمیم بعدی test تازه بساز.

</div>

![قانون promotion روی نتیجه‌ی واقعی: شرط دقت برقرار است ولی شرط recall برقرار نیست، پس challenger جایگزین نمی‌شود](figures/ch09_promotion_gate.png)

<div dir="rtl">

- **[registry](12-glossary.md#term-registry)**: یک فایل [JSON](12-glossary.md#term-json) با `current` و `history`.
  - promote با بررسی خوش‌بینانه (optimistic check) انجام می‌شود. یعنی هر تغییر می‌گوید: «من فکر می‌کنم current برابر X است؛ اگر نیست، رد کن». به این الگو [compare-and-set](12-glossary.md#term-compare-and-set) هم می‌گویند.
  - اگر دو نفر هم‌زمان promote کنند، دومی خطا می‌گیرد و مدل اشتباهی جایگزین نمی‌شود.
  - نوشتن اتمیک است (`os.replace`)، پس خواننده هیچ‌وقت فایل نیمه‌نوشته نمی‌بیند.
- **rollback** (برگشت به نسخه‌ی قبلی) را *قبل از اینکه لازمش شود* تمرین می‌کنیم.
- **ذخیره‌ی مدل:** [joblib](12-glossary.md#term-joblib) مدل آموزش‌دیده‌ی scikit-learn را روی دیسک می‌نویسد (`joblib.dump(model, path)`) و برمی‌گرداند (`joblib.load(path)`). برای استفاده‌ی خودمان روی همین ماشین خوب است. برای فرستادن مدل به جای دیگر راه بهتری در بخش 7 می‌بینی؛ دلیلش این است که فایل joblib/pickle خطر امنیتی دارد.

**مثال دست‌ساز برای bootstrap جفتی.** برای اینکه سه قدم بالا دیده شوند، فرض کن test فقط 6 پیام اسپم دارد (برای سادگی فقط ردیف‌های اسپم را نمونه می‌گیریم، چون recall فقط از آن‌ها ساخته می‌شود). هر مدل هر پیام را گرفته (1) یا نگرفته (0):

</div>

```text
spam message         1  2  3  4  5  6     recall
champion caught      1  1  1  0  1  0     4/6 = 0.667
challenger caught    1  1  0  0  0  0     2/6 = 0.333
difference         0  0 -1  0 -1  0     mean = -0.333  (challenger - champion)
```

<div dir="rtl">

«جفتی» یعنی تفاوت را **برای هر پیام** حساب می‌کنیم و بعد نمونه می‌گیریم؛ پس اگر پیامی برای هر دو مدل سخت بود، اثرش در تفاوت خنثی می‌شود. حالا شش پیام را با جایگزینی نمونه می‌گیریم (سه نمونه‌ی نمایشی):

</div>

```text
resample (message numbers)   differences            mean difference
[5, 1, 2, 2, 2, 5]           [-1,  0,  0,  0,  0, -1]   -0.333
[6, 4, 1, 1, 2, 3]           [ 0,  0,  0,  0,  0, -1]   -0.167
[4, 3, 2, 1, 5, 5]           [ 0, -1,  0,  0, -1, -1]   -0.500
... repeated 2000 times -> the middle 95% of the 2000 means: [-0.667, 0.000]
```

<div dir="rtl">

بازه‌ی 95٪ برابر `[-0.667, 0.000]` شد. قانون promotion را روی آن بخوان: حد پایین (`-0.667`) از `-0.01` پایین‌تر است، پس challenger بدتر شده و promote نمی‌شود. بازه‌ی عریض هم یک پیام دارد: با 6 پیام هیچ نتیجه‌ی قابل‌اعتمادی نداریم؛ بازه‌ی کوتاه `[-0.129, -0.034]` در نتیجه‌ی واقعی پایین فقط با test بزرگ‌تر به دست آمد. پس قبل از bootstrap بپرس test چند نمونه‌ی مثبت دارد (حساب دقیق‌تر در [جعبه‌ی «چند نمونه لازم است؟»](#sample-size) بعد از خروجی واقعی).

</div>

```python
"""Chapter 09 / part 2: champion vs challenger on the frozen benchmark, promotion rule, rollback."""
import json
import os

import joblib
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import precision_recall_curve
from sklearn.pipeline import make_pipeline

import ch09_lib as lib
import common

folder = common.out_dir() / "ch09" / "dataset_v1"
train, val, test = (lib.load_split(folder, s) for s in ("train", "val", "test"))
models_dir = common.out_dir() / "ch09" / "models"
models_dir.mkdir(parents=True, exist_ok=True)


def make_champion():  # word 1-2 grams
    return make_pipeline(TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True),
                         LogisticRegression(C=10, max_iter=1000))


def make_challenger():  # char n-grams (robust to typos / obfuscation)
    return make_pipeline(TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), min_df=2,
                                         sublinear_tf=True),
                         LogisticRegression(C=10, max_iter=1000))


def pick_threshold(y, p, min_precision=0.98):
    """Lowest threshold whose precision on `y` is >= min_precision (max recall under the guardrail)."""
    prec, rec, thr = precision_recall_curve(y, p)
    ok = np.where(prec[:-1] >= min_precision)[0]
    return float(thr[ok[0]]) if len(ok) else 1.0


def prec_rec(y, p, thr):
    pred = p >= thr
    tp = int((pred & (y == 1)).sum())
    return tp / max(int(pred.sum()), 1), tp / int((y == 1).sum())


scores, thresholds = {}, {}
for name, factory in (("champion", make_champion), ("challenger", make_challenger)):
    model = factory().fit(train.text, train.label)
    joblib.dump(model, models_dir / f"{name}.joblib")
    thr = pick_threshold(val.label.to_numpy(), model.predict_proba(val.text)[:, 1])
    p_test = model.predict_proba(test.text)[:, 1]
    scores[name] = (thr, p_test)
    thresholds[name] = thr
    pr, rc = prec_rec(test.label.to_numpy(), p_test, thr)
    print(f"{name:10s} threshold={thr:.3f}  TEST precision={pr:.3f} recall={rc:.3f}")

# Both thresholds are saved: the registry only keeps promoted versions, but the shadow test
# (ch09_03) needs the challenger's threshold too.
(models_dir / "thresholds.json").write_text(json.dumps(thresholds, indent=2))

# ---- promotion rule: paired bootstrap of the recall difference on the frozen test set ----
y = test.label.to_numpy()
rng = np.random.default_rng(common.SEED)
diffs, precs = [], []
for _ in range(2000):
    idx = rng.integers(0, len(y), len(y))  # same resample for both models = paired
    yb = y[idx]
    if yb.sum() == 0:
        continue
    (pc, rc_c), (pn, rc_n) = (prec_rec(yb, scores[n][1][idx], scores[n][0]) for n in ("champion", "challenger"))
    diffs.append(rc_n - rc_c)
    precs.append(pn)
lo, hi = np.percentile(diffs, [2.5, 97.5])
pr_n, _ = prec_rec(y, scores["challenger"][1], scores["challenger"][0])
print(f"recall diff (challenger - champion): mean={np.mean(diffs):+.3f}  95% CI=[{lo:+.3f}, {hi:+.3f}]")

# Rule: precision guardrail AND the CI must not show a regression worse than 1 point AND mean gain > 0.
promote_ok = pr_n >= 0.97 and lo > -0.01 and np.mean(diffs) > 0
print("promote challenger?", promote_ok)

# ---- registry with optimistic concurrency + atomic write + rollback ----
REG = models_dir / "registry.json"


def read_registry():
    return json.loads(REG.read_text()) if REG.exists() else {"current": None, "history": []}


def write_registry(reg):
    tmp = REG.with_suffix(".tmp")
    tmp.write_text(json.dumps(reg, indent=2))
    os.replace(tmp, REG)  # atomic: readers never see a half-written file


def promote(version, threshold, expected_current):
    reg = read_registry()
    if reg["current"] != expected_current:  # someone else promoted meanwhile -> refuse
        raise RuntimeError(f"conflict: current is {reg['current']}, expected {expected_current}")
    reg["history"].append({"version": version, "threshold": threshold})
    reg["current"] = version
    write_registry(reg)


def rollback(expected_current):
    reg = read_registry()
    if reg["current"] != expected_current or len(reg["history"]) < 2:
        raise RuntimeError("nothing to roll back or conflict")
    reg["history"].pop()
    reg["current"] = reg["history"][-1]["version"]
    write_registry(reg)


if REG.exists():
    REG.unlink()
promote("champion", scores["champion"][0], expected_current=None)
if promote_ok:
    promote("challenger", scores["challenger"][0], expected_current="champion")
print("registry current:", read_registry()["current"])
try:
    promote("challenger", 0.5, expected_current="stale-version")
except RuntimeError as e:
    print("stale promote refused:", e)
# Rollback drill (do it BEFORE you need it): force-promote the other model, then roll back.
before = read_registry()["current"]
other = "challenger" if before == "champion" else "champion"
promote(other, scores[other][0], expected_current=before)
print("forced promote, current:", read_registry()["current"])
rollback(expected_current=other)
print("after rollback current:", read_registry()["current"])
```

<div dir="rtl">

خروجی واقعی:

</div>

```text
champion   threshold=0.219  TEST precision=0.942 recall=0.905
challenger threshold=0.468  TEST precision=1.000 recall=0.825
recall diff (challenger - champion): mean=-0.079  95% CI=[-0.129, -0.034]
promote challenger? False
registry current: champion
stale promote refused: conflict: current is champion, expected stale-version
forced promote, current: challenger
after rollback current: champion
```

<div dir="rtl">

### چطور این خروجی را بخوانیم

- برای champion، آستانه را (threshold) روی val طوری گرفتیم که precision به <bdi>≥ 0.98</bdi> برسد، ولی روی test **0.942** شد. این همان نویز val است: val فقط حدود 116 اسپم دارد. درس: threshold‌ای که روی یک val کوچک انتخاب شده تضمین نیست و بعد از deploy هم باید precision را مانیتور کنی.
- challenger روی test دقیقاً precision = 1.000 ولی recall کمتر (0.825 در برابر 0.905) دارد. یعنی یکی از مدل‌ها سخت‌گیرتر عمل کرده (precision بالاتر، recall پایین‌تر) و دیگری آسان‌گیرتر؛ بنابراین مقایسه‌ی recall به‌تنهایی بدون در نظر گرفتن precision کاملاً منصفانه نیست. ولی طبق قانونی که از قبل نوشتیم، بازه‌ی 95٪ تفاوت recall برابر <bdi>[-0.129, -0.034]</bdi> است؛ کل بازه منفی است و حد پایین آن از <bdi>-0.01</bdi> هم پایین‌تر است، پس کاهش recall واقعی است. **تصمیم: promote نمی‌شود.** این هم یک نتیجه‌ی کاملاً معتبر است: challenger ضعیف‌تر بود و champion می‌ماند.
- «promote با `expected_current` اشتباه» رد شد (conflict) و rollback کار کرد.

<a id="sample-size"></a>

> **چند نمونه لازم است؟ (اندازه‌ی نمونه و عرض بازه)**
>
> **قاعده:** عرض بازه‌ی اطمینان تقریباً با `1 / sqrt(n)` کم می‌شود. یعنی برای نصف‌کردن عرض، داده را **چهار برابر** کن؛ دو برابر کردن کافی نیست.
>
> **n چیست؟** recall فقط از پیام‌های اسپم ساخته می‌شود. پس n اینجا 1000 پیام test نیست، بلکه **126 پیام اسپم** test است. بازه‌ی واقعی ما <bdi>[-0.129, -0.034]</bdi> است و عرضش `0.095` است.
>
> **محاسبه با عدد خودمان:** برای نصف‌کردن عرض (به حدود 0.048) به `4 × 126 = 504` اسپم نیاز داریم. با سهم اسپم 12.6٪ یعنی حدود `504 / 0.126 = 4000` پیام test. اگر بخواهی تفاوتی به کوچکی 0.02 را از صفر جدا کنی، نیمه‌ی عرض بازه باید زیر 0.02 باشد. نیمه‌ی عرض فعلی 0.0475 است، پس به `126 × (0.0475 / 0.02)^2 ≈ 711` اسپم، یعنی حدود 5600 پیام نیاز داریم.
>
> **راستی‌آزمایی:** `code/ch09_07_sample_size.py` همان bootstrap جفتی را روی زیرنمونه‌هایی از 126 اسپم تکرار می‌کند (200 زیرنمونه برای هر اندازه، میانگین عرض). نتیجه: با 32 اسپم عرض 0.173، با 63 اسپم 0.129، و با 126 اسپم 0.092. از 32 به 126 (چهار برابر) عرض به 0.53 برابر رسید؛ قانون `1 / sqrt(n)` می‌گوید 0.50. (0.092 و 0.095 فقط به‌خاطر تعداد تکرار bootstrap اندکی فرق دارند.)
>
> **معنایش برای shadow mode:** در shadow فقط موردهای اختلاف اطلاعات دارند. در بخش بعد از 1000 پیام فقط 5 اختلاف داشتیم و champion در 4 تا درست بود. آزمون علامت (اگر دو مدل برابر بودند، هر اختلاف مثل شیر یا خط است) برای 4 از 5 مقدار `p = 0.375` می‌دهد، یعنی هیچ نتیجه‌ای نداریم. با همان نسبت 80٪ به 20٪، 12 از 15 اختلاف `p = 0.035` می‌دهد و 16 از 20 مقدار `p = 0.012`. پس اگر تفاوت واقعاً این‌قدر یک‌طرفه باشد، دوره‌ی shadow باید دست‌کم **15 اختلاف** جمع کند. اگر نسبت واقعی نزدیک‌تر باشد (مثلاً 60٪ به 40٪)، به حدود 100 اختلاف یا بیشتر نیاز داری. با نرخ اختلاف 0.5٪ یعنی `15 / 0.005 = 3000` پیام (این نرخ روی val و خوش‌بینانه است). مدت shadow = تعداد پیام لازم تقسیم بر ترافیک روزانه، به‌علاوه‌ی تأخیر رسیدن برچسب‌ها. اگر ترافیک کم است، یا تفاوت واقعی دو مدل کوچک است، صبر کن؛ زود promote کردن بر پایه‌ی چند اختلاف شرط‌بندی است.

</div>

<details>
<summary dir="rtl">کد و خروجی واقعی (<bdi>code/ch09_07_sample_size.py</bdi>)</summary>

```python
"""Chapter 09 / part 7: how wide is the paired-bootstrap interval, and how does it shrink with n?

Reuses the champion/challenger test scores of ch09_02. We re-run the same paired bootstrap on
random subsamples of the frozen test set (size m), and measure the 95% interval width.
Width should shrink like 1/sqrt(m): quadrupling the data halves the width.
"""
import json

import joblib
import numpy as np
import pandas as pd

import ch09_lib as lib
import common

folder = common.out_dir() / "ch09" / "dataset_v1"
models = common.out_dir() / "ch09" / "models"
test = lib.load_split(folder, "test")
thr = json.loads((models / "thresholds.json").read_text())
y = test.label.to_numpy()
# caught[name][i] = 1 if the model flags message i as spam (recall only needs the spam rows)
caught = {n: (joblib.load(models / f"{n}.joblib").predict_proba(test.text)[:, 1] >= thr[n]).astype(int)
          for n in ("champion", "challenger")}
d_all = (caught["challenger"] - caught["champion"])  # per-message difference (paired)


def ci_width(diff_spam, rng, reps=2000):
    """Paired bootstrap of the mean recall difference over the spam rows only."""
    n = len(diff_spam)
    means = diff_spam[rng.integers(0, n, (reps, n))].mean(axis=1)
    lo, hi = np.percentile(means, [2.5, 97.5])
    return lo, hi, hi - lo


spam_idx = np.where(y == 1)[0]
print("test messages:", len(y), "| spam messages (n_pos):", len(spam_idx))
lo, hi, w = ci_width(d_all[spam_idx], np.random.default_rng(common.SEED))
print(f"full spam set      n_pos={len(spam_idx):3d}  CI=[{lo:+.3f}, {hi:+.3f}]  width={w:.3f}")

# Subsample the spam rows (without replacement) 200 times per size and average the width.
rng = np.random.default_rng(common.SEED)
base = None
for m in (32, 63, 126):
    widths = []
    for _ in range(200):
        sub = rng.choice(spam_idx, size=m, replace=False)
        widths.append(ci_width(d_all[sub], rng, reps=500)[2])
    w_m = float(np.mean(widths))
    base = base or w_m
    print(f"subsample n_pos={m:3d}  mean width={w_m:.3f}  ratio to n_pos=32: {w_m / base:.2f}"
          f"  (1/sqrt law: {np.sqrt(32 / m):.2f})")

# Back-of-envelope: width ~ c / sqrt(n_pos). Using the full-data width, n needed to halve / reach +-0.02.
n_pos = len(spam_idx)
print("n_pos to halve the width:", 4 * n_pos, "| test size at 12.6% spam:", round(4 * n_pos / 0.126))

# Shadow mode: only the disagreements carry information (ch09_03: 5 disagreements, champion right in 4).
# Exact two-sided sign test: if both models were equally good, each disagreement is a fair coin flip.
from scipy.stats import binomtest

print("sign test 4 of 5 :  p=%.3f" % binomtest(4, 5).pvalue)
for n_d in (10, 15, 20):
    k = round(0.8 * n_d)  # same 80/20 split as the 4-vs-1 we saw
    print(f"sign test {k} of {n_d}:  p={binomtest(k, n_d).pvalue:.3f}")
print("messages needed for 15 disagreements at a 0.5%% disagreement rate: %d" % (15 / 0.005))

# Label shift vs what PSI sees (same simulated campaign as ch09_04: 30% spam instead of ~13%).
val = lib.load_split(folder, "val")
champ = joblib.load(models / "champion.joblib")
spam_t, ham_t = test[test.label == 1], test[test.label == 0]
campaign = pd.concat([spam_t.sample(300, replace=True, random_state=1), ham_t.sample(700, replace=True, random_state=1)])
len_psi = lib.psi(val.text.str.len().to_numpy(), campaign.text.str.len().to_numpy())
score_psi = lib.psi(champ.predict_proba(val.text)[:, 1], champ.predict_proba(campaign.text)[:, 1])
print(f"campaign (label shift only): PSI on message length = {len_psi:.3f} | PSI on champion score = {score_psi:.3f}")
```

```text
test messages: 1000 | spam messages (n_pos): 126
full spam set      n_pos=126  CI=[-0.127, -0.032]  width=0.095
subsample n_pos= 32  mean width=0.173  ratio to n_pos=32: 1.00  (1/sqrt law: 1.00)
subsample n_pos= 63  mean width=0.129  ratio to n_pos=32: 0.75  (1/sqrt law: 0.71)
subsample n_pos=126  mean width=0.092  ratio to n_pos=32: 0.53  (1/sqrt law: 0.50)
n_pos to halve the width: 504 | test size at 12.6% spam: 4000
sign test 4 of 5 :  p=0.375
sign test 8 of 10:  p=0.109
sign test 12 of 15:  p=0.035
sign test 16 of 20:  p=0.012
messages needed for 15 disagreements at a 0.5% disagreement rate: 3000
campaign (label shift only): PSI on message length = 0.102 | PSI on champion score = 0.209
```

<div dir="rtl">

بازه‌ی خط دوم خروجی (`[-0.127, -0.032]`) با `[-0.129, -0.034]` فصل کمی فرق دارد، چون اینجا فقط ردیف‌های اسپم نمونه‌گیری می‌شوند؛ عرض هر دو 0.095 است.

</div>

</details>

---

<a id="shadow"></a>

<div dir="rtl">

## 4. Shadow deployment

</div>

<div dir="rtl">

گاهی تست آفلاین کافی نیست؛ می‌خواهی مدل جدید را روی **ترافیک واقعی** ببینی بدون اینکه روی کاربر اثر بگذارد. این همان **shadow deployment** است: champion جواب کاربر را می‌دهد، challenger هم روی همان ورودی اجرا می‌شود و فقط نتیجه‌اش **لاگ** می‌شود. بعداً که [برچسب](12-glossary.md#term-label) واقعی رسید، فقط روی موردهایی که دو مدل اختلاف داشتند نگاه می‌کنی کدام درست بود.

نکات طراحی که در کد رعایت شده:

- مسیر shadow داخل `try/except` است: خطای challenger هرگز نباید جواب اصلی را خراب کند. در production باید یک **timeout** (سقف زمان انتظار؛ بعد از آن کار رها می‌شود) هم داشته باشد و بعد از ارسال پاسخ به کاربر (یا به‌صورت async) اجرا شود.
- لاگ فقط append می‌شود (append-only: ردیف تازه به انتها اضافه می‌شود و ردیف قبلی هرگز ویرایش نمی‌شود، پس بعداً می‌شود به آن اعتماد کرد).
- اینجا ترافیک = shard مربوط به val که پیام‌به‌پیام تکرار می‌شود. چون threshold‌ها هم روی همین val انتخاب شده‌اند، اعداد خوش‌بینانه‌اند؛ هدف نمایش مکانیک است.

</div>

![معماری استقرار سایه‌ای (Shadow Deployment) برای آزمون ایمن مدل جدید](figures/ch09_shadow_deploy.svg)

![درخواست به champion و کپی آن به challenger می‌رود؛ کاربر فقط جواب champion را می‌بیند و بعد از رسیدن برچسب‌ها قانون می‌گوید challenger promote نمی‌شود](figures/ch09_shadow_deploy_anim.svg)

```python
"""Chapter 09 / part 3: shadow deployment. The champion answers; the challenger only gets logged."""
import json

import joblib
import numpy as np

import ch09_lib as lib
import common

folder = common.out_dir() / "ch09" / "dataset_v1"
models = common.out_dir() / "ch09" / "models"
reg = json.loads((models / "registry.json").read_text())
champion = joblib.load(models / "champion.joblib")
challenger = joblib.load(models / "challenger.joblib")
# Thresholds of BOTH models were saved by ch09_02 (the registry only knows promoted versions).
thr = json.loads((models / "thresholds.json").read_text())

# "Live traffic" = the validation shard, replayed message by message.
traffic = lib.load_split(folder, "val")
log = []  # in production: an append-only table, written AFTER the response is sent
for text, label in zip(traffic.text, traffic.label):
    p_champ = champion.predict_proba([text])[0, 1]
    answer = p_champ >= thr["champion"]          # <- the only thing the user ever sees
    try:                                         # shadow path must never break the main path
        p_chal = challenger.predict_proba([text])[0, 1]
        shadow, ok = bool(p_chal >= thr["challenger"]), True
    except Exception:
        shadow, ok = False, False                # keep a plain bool; `ok` marks "no shadow answer"
    log.append((bool(answer), shadow, ok, int(label)))

# Compare only the messages where the challenger actually answered; report the failures.
failures = sum(1 for r in log if not r[2])
log = [r for r in log if r[2]]
print("messages:", len(log), "| shadow failures:", failures)
ans = np.array([r[0] for r in log], dtype=bool)
sh = np.array([r[1] for r in log], dtype=bool)
y = np.array([r[3] for r in log])
print("disagreement rate: %.3f" % (ans != sh).mean())
print("champion-only spam flags:", int((ans & ~sh).sum()), "| challenger-only flags:", int((~ans & sh).sum()))
# When the labels arrive later, look ONLY at the disagreements: who was right?
d = ans != sh
print("on disagreements -> champion correct:", int((ans[d] == y[d]).sum()),
      "| challenger correct:", int((sh[d] == y[d]).sum()), "| of", int(d.sum()))
```

```text
messages: 1000 | shadow failures: 0
disagreement rate: 0.005
champion-only spam flags: 4 | challenger-only flags: 1
on disagreements -> champion correct: 4 | challenger correct: 1 | of 5
```

<div dir="rtl">

فقط 5 مورد اختلاف از 1000 پیام (0.5٪) داشتیم و champion در 4 تا از 5 تا درست بود. اگر challenger برای پیامی خطا بدهد، آن پیام در مقایسه نمی‌آید و تعداد خطاها جدا چاپ می‌شود (اینجا 0)؛ مسیر shadow هرگز نباید جواب کاربر را خراب کند. آستانه‌ی هر دو مدل را `ch09_02_promotion.py` در `thresholds.json` می‌نویسد (registry فقط نسخه‌های promote‌شده را نگه می‌دارد). این عدد کوچک است؛ برای تصمیم واقعی باید دوره‌ی shadow آن‌قدر طول بکشد که تعداد اختلاف‌ها معنادار شود (چقدر؟ [جعبه‌ی «چند نمونه لازم است؟»](#sample-size) در بخش 3).

</div>

---

<a id="drift"></a>

<div dir="rtl">

## 5. مانیتورینگ drift

</div>

<div dir="rtl">

**Drift (رانش داده)** یعنی داده‌ی واقعی بعد از آموزش با داده‌ی آموزش فرق کرده است. اگر فقط توزیع ورودی عوض شود، به آن data drift می‌گویند؛ اگر رابطه‌ی ورودی با برچسب عوض شود، [concept drift](12-glossary.md#term-concept-drift). مدل خراب نمی‌شود؛ دنیا عوض می‌شود.

سه شکل رایج رانش را از هم جدا کن، چون هر کدام را با ابزار دیگری می‌بینی:

- **[covariate shift](12-glossary.md#term-covariate-shift)** (تغییر توزیع ورودی): خود پیام‌ها فرق می‌کنند ولی رابطه‌ی «این پیام اسپم است یا نه» همان می‌ماند. مثال: کاربران ناگهان پیام‌های بلندتر و پر از لینک می‌فرستند؛ همان پیام بلند، قبل و بعد، همان‌قدر اسپم بود. این همان «data drift» بالاست.
- **[label shift](12-glossary.md#term-label-shift)** (تغییر سهم کلاس‌ها): سهم اسپم عوض می‌شود ولی ظاهر هر اسپم و هر پیام عادی همان می‌ماند. مثال: کمپین شبیه‌سازی‌شده‌ی همین بخش که سهم اسپم را از حدود 13٪ به 30٪ می‌برد.
- **concept drift** (تغییر رابطه): ورودی مثل قبل است ولی جواب درست عوض شده. مثال: متنی مثل یک تبلیغ که قبلاً پیام عادی حساب می‌شد، حالا با تغییر قانون یا رفتار فرستنده‌ها باید اسپم حساب شود.

ربطش به PSI: PSI روی **ورودی‌ها** (مثلاً طول پیام) مستقیم covariate shift را می‌بیند. label shift را هم گاهی می‌بیند، ولی ضعیف‌تر: در کمپین ما PSI طول پیام (val در برابر کمپین) 0.102 شد، در حالی که PSI روی **امتیاز** مدل 0.209 بود (همان عدد جدول پایین؛ هر دو را `code/ch09_07_sample_size.py` چاپ می‌کند). امتیاز مدل خلاصه‌ی همه‌ی ویژگی‌هایی است که مدل برایشان وزن دارد، پس به جابه‌جایی سهم کلاس‌ها حساس‌تر است. هیچ‌کدام concept drift را نمی‌بینند، چون هم ورودی و هم امتیاز می‌توانند ثابت بمانند؛ برای آن به برچسب واقعی (حتی دیررس) و شمارش خطا نیاز داری.

چون برچسب واقعی معمولاً دیر می‌رسد، اول ورودی و خروجی مدل را مانیتور می‌کنیم: طول پیام و **امتیاز (score)** مدل.

سه ابزار:

**[PSI](12-glossary.md#term-psi) (Population Stability Index).** مقدارهای مرجع (مثلاً امتیازهای مدل روی val) را به 10 بازه ([bin](12-glossary.md#term-bin)) تقسیم می‌کنیم، طوری که هر بازه 10٪ از مرجع را بگیرد. یعنی مرز بازه‌ها [quantile](12-glossary.md#term-percentile)‌ها هستند ([مبانی، quantile](01-stats-ml-fundamentals.md#quantile)). بعد می‌بینیم چه سهمی از داده‌ی جدید در هر بازه افتاده. اگر سهم یک بازه در مرجع `r` و در داده‌ی جدید `c` باشد:


</div>

```
PSI = sum over bins of (c - r) * ln(c / r)
```

<div dir="rtl">

اگر سهم جدید `c` با مرجع `r` برابر باشد، `c - r = 0` و `ln(1) = 0` پس PSI صفر است (هیچ تغییری نیست). اگر `c > r` باشد هر دو عامل مثبت‌اند و اگر `c < r` باشد هر دو منفی‌اند، پس حاصل‌ضرب همیشه مثبت است و هرچه سهم سطل‌ها بیشتر جابه‌جا شود PSI بزرگ‌تر می‌شود. مثال دستی: فرض کن فقط دو bin داریم. سهم آن‌ها در مرجع 0.5 و 0.5 بوده و در داده‌ی جدید 0.4 و 0.6 شده است:

</div>

```text
bin 1: (0.4 - 0.5) * ln(0.4 / 0.5) = 0.0223
bin 2: (0.6 - 0.5) * ln(0.6 / 0.5) = 0.0182
PSI = 0.0223 + 0.0182 = 0.0405
```

<div dir="rtl">

PSI برابر 0.0405 یعنی تغییر ناچیز. اگر یک کمپین اسپم بیاید، سهم امتیازهای بالا زیاد می‌شود و PSI بالا می‌رود.

> **یادآوری: quantile و percentile در این فصل**
>
> **چیست؟** quantile عددی است که سهم مشخصی از داده کوچک‌تر یا مساوی آن است. مثال: در پنج امتیاز مرجع `[0.1, 0.2, 0.3, 0.4, 0.5]` سهم 0.4 از داده کوچک‌تر یا مساوی 0.2 است و سهم 0.6 کوچک‌تر یا مساوی 0.3. میانه‌ی این پنج عدد 0.3 است. percentile همان quantile است که با درصد گفته می‌شود: 50 برابر میانه.
>
> **چرا اینجا؟** PSI باید سهم داده در هر بازه را مقایسه کند. اگر بازه‌ها را هم‌عرض بکشیم و امتیازها در یک گوشه جمع شده باشند، بیشتر بازه‌ها تقریباً خالی می‌مانند و `ln(c / r)` برای سهم صفر تعریف‌نشده است. بازه‌های quantile این مشکل را ندارند.
>
> **چطور؟** مرز بازه‌ها را از روی **امتیازهای مرجع** (val) می‌سازیم: مرزها همان percentile‌های 10 و 20 تا 90 هستند. پس هر بازه در مرجع دقیقاً 10٪ داده دارد، یعنی `r = 0.1` برای همه. فقط سهم داده‌ی جدید (`c`) تغییر می‌کند. اگر فقط دو بازه بودند، مرز همان میانه بود و `r = 0.5` می‌شد، مثل مثال دو‌بازه‌ای بالا. دام رایج: مرزها را از داده‌ی جدید نمی‌گیریم، وگرنه سهم‌ها همیشه برابر می‌شدند و PSI همیشه نزدیک صفر بود.
>
> برای جزئیات بیشتر: [فصل 1، percentile و quantile](01-stats-ml-fundamentals.md#quantile)
>
> **خودآزمایی:** اگر همه‌ی امتیازهای جدید از بالاترین مرز مرجع بیشتر باشند، سهم داده‌ی جدید در آخرین بازه چقدر است؟

<details>
<summary dir="rtl">جواب</summary>

<div dir="rtl">

برابر 1، در حالی که در مرجع 0.1 بود. این جابه‌جایی بزرگ PSI را بالا می‌برد و هشدار می‌دهد.

</div>

</details>

قاعده‌ی تجربی رایج: کمتر از 0.1 پایدار، 0.1 تا 0.25 زیر نظر، بیشتر از 0.25 بررسی. این قاعده یک *rule of thumb* (قاعده‌ی سرانگشتی) است نه قانون آماری، و به تعداد bin‌ها حساس است (تمرین 1).

</div>

![ده بازه‌ی هم‌سهم در مرجع؛ با رسیدن داده‌ی تازه سهم بازه‌های بالا زیاد می‌شود و PSI از 0.000 به 0.129 و بعد 0.266 می‌رسد](figures/ch09_psi_drift_anim.svg)

<div dir="rtl">

توزیع امتیازهای تازه را جابه‌جا کن و ببین PSI کی از 0.1 و 0.25 رد می‌شود.

</div>

<div class="lab" data-lab="psi"></div>

<div dir="rtl">

**آزمون KS** (`scipy.stats.ks_2samp`). این آزمون دو نمونه را مقایسه می‌کند. هر دو را مرتب می‌کند و برای هرکدام نمودار «سهم تجمعی» را می‌کشد، یعنی سهم داده‌هایی که از هر مقدار کوچک‌ترند. بیشترین فاصله‌ی این دو نمودار، آماره‌ی KS است. اگر هر دو نمونه از یک توزیع آمده باشند، این فاصله کوچک است. عدد بین 0 و 1 است و 0 یعنی دو نمودار کاملاً یکی‌اند.

</div>

![توزیع امتیاز مرجع و داده‌ی تازه، سهم هر bin و PSI، و بیشترین فاصله‌ی دو نمودار تجمعی (KS)](figures/ch09_drift.png)

<div dir="rtl">

آزمون یک [p-value](12-glossary.md#term-p-value) هم می‌دهد: احتمال دیدن چنین فاصله‌ای، اگر دو نمونه در واقع از یک توزیع بودند. مراقب باش: با نمونه‌ی بزرگ، حتی تفاوت‌های بی‌اهمیت هم p کوچک می‌دهند؛ مثل این است که قد مردم دو شهر را اندازه بگیری: با 10 نفر، اختلاف 1 میلی‌متر اصلاً معلوم نمی‌شود؛ ولی با 1 میلیون نفر، آزمون با قطعیت (`p` خیلی کوچک) می‌گوید «بله، 1 میلی‌متر فرق دارند» (از نظر آماری واقعی است اما در عمل بی‌اهمیت). پس هم‌زمان به اندازه‌ی اثر (خود مقدار آماره‌ی KS و PSI) نگاه کن.

مثال کوچک برای KS: امتیازهای مرجع و داده‌ی تازه، هر کدام 5 عدد:

</div>

```text
reference = [0.1, 0.2, 0.3, 0.4, 0.5]
current   = [0.3, 0.5, 0.6, 0.7, 0.9]

value   share of reference <= value   share of current <= value   gap
0.2            0.4                          0.0                    0.4
0.3            0.6                          0.2                    0.4
0.4            0.8                          0.2                    0.6   <- largest
0.5            1.0                          0.4                    0.6   <- largest
0.6            1.0                          0.6                    0.4
KS statistic = 0.6          p-value = 0.357
```

<div dir="rtl">

فاصله‌ی 0.6 بزرگ است (داده‌ی تازه به‌وضوح بالاتر رفته)، ولی p-value برابر 0.357 است، چون با 5 نمونه نمی‌شود مطمئن بود. حالت برعکس در نمونه‌ی بزرگ پیش می‌آید: تفاوت ناچیز است اما p کوچک می‌شود (در [فصل 10](10-capstone.md) روی طول نظرها PSI برابر 0.030 است ولی p-value آزمون KS برابر 0.00829). استفاده‌ی عملی: KS را روی یک ویژگی یا روی امتیاز مدل در هر هفته بگیر، **اندازه‌ی** آماره (و PSI) را برای هشدار به کار ببر و p-value را فقط به‌عنوان کمک.

**[ADWIN](12-glossary.md#term-adwin)** (از کتابخانه‌ی river، کتابخانه‌ای پایتونی برای یادگیری روی جریان داده). روی جریان داده کار می‌کند، یعنی داده‌ای که یکی‌یکی می‌رسد، مثل پیام‌هایی که یکی‌یکی وارد سرور می‌شوند. ADWIN یک پنجره‌ی با اندازه‌ی متغیر از آخرین مقدارها نگه می‌دارد. وقتی میانگین دو نیمه‌ی پنجره دیگر یکی نیست، `drift_detected` را روشن می‌کند. پارامتر `delta` حساسیت را تعیین می‌کند: `delta` بزرگ‌تر یعنی حساس‌تر، یعنی زودتر هشدار می‌دهد ولی هشدار اشتباه هم بیشتر می‌شود. تمرین 3 همین را نشان می‌دهد.

**یادگیری آنلاین با river.** در یادگیری آنلاین مدل با هر نمونه‌ی تازه به‌روز می‌شود، نه با یک آموزش یک‌باره. ویژگی‌ها را با `BagOfWords` می‌سازیم (شمارش ساده‌ی کلمه‌ها و جفت‌کلمه‌ها در هر پیام، بدون وزن tf-idf). پیام‌ها را یکی‌یکی به مدل می‌دهیم (`learn_one`) و برای ارزیابی از روش **[prequential](12-glossary.md#term-prequential)** استفاده می‌کنیم: اول برای پیام پیش‌بینی می‌گیریم، بعد از آن یاد می‌گیریم (test-then-train). پس هر پیام همیشه پیش از آنکه مدل آن را ببیند امتحان می‌شود، نه بعد از آن.

</div>

```python
"""Chapter 09 / part 4: drift monitoring (PSI, KS test, river ADWIN) + river online learning."""
import json

import joblib
import numpy as np
from river import compose, drift, feature_extraction, linear_model, metrics
from scipy.stats import ks_2samp

import ch09_lib as lib
import common

rng = np.random.default_rng(common.SEED)
folder = common.out_dir() / "ch09" / "dataset_v1"
train, val, test = (lib.load_split(folder, s) for s in ("train", "val", "test"))
models = common.out_dir() / "ch09" / "models"
model = joblib.load(models / "champion.joblib")
THR = json.loads((models / "thresholds.json").read_text())["champion"]  # the threshold the service really uses


def report(name, ref, cur):
    stat, p = ks_2samp(ref, cur)
    print(f"{name:34s} PSI={lib.psi(ref, cur):.3f}  KS={stat:.3f} (p={p:.3g})")


# --- 1) monitor two cheap signals: message length and the model's score ---
len_tr, len_va, len_te = (d.text.str.len().to_numpy() for d in (train, val, test))
sc_tr, sc_va, sc_te = (model.predict_proba(d.text)[:, 1] for d in (train, val, test))
print("-- real splits (no big drift expected) --")
report("length  train vs val", len_tr, len_va)
report("length  train vs test", len_tr, len_te)
# Reference scores come from VAL: the model has never seen it (train scores are over-confident).
report("score   val vs test", sc_va, sc_te)

# --- 2) simulated incident: a spam campaign triples the spam share ---
spam, ham = test[test.label == 1], test[test.label == 0]
campaign = np.concatenate([spam.text.sample(300, replace=True, random_state=1),
                           ham.text.sample(700, replace=True, random_state=1)])
sc_camp = model.predict_proba(campaign)[:, 1]
print("-- simulated campaign (30% spam instead of ~13%) --")
report("score   val vs campaign", sc_va, sc_camp)
print("rule of thumb for PSI: <0.1 stable, 0.1-0.25 watch, >0.25 investigate")

# --- 3) river ADWIN on a stream of 'predicted spam' bits (champion's threshold, not 0.5) ---
stream = np.concatenate([(model.predict_proba(test.text.sample(2000, replace=True, random_state=2))[:, 1] >= THR),
                         (sc_camp >= THR)]).astype(float)
adwin = drift.ADWIN(delta=0.002)
for i, x in enumerate(stream):
    adwin.update(x)
    if adwin.drift_detected:
        print(f"ADWIN drift at message {i} (campaign starts at 2000)")
        break
else:
    print("ADWIN: no drift detected")

# --- 4) river online learning: learn one message at a time (prequential evaluation) ---
online = compose.Pipeline(feature_extraction.BagOfWords(ngram_range=(1, 2)),
                          linear_model.LogisticRegression())
acc, rec = metrics.Accuracy(), metrics.Recall()
for text, y in zip(train.text, train.label):  # test-then-train: predict first, then learn
    p = online.predict_one(text)
    if p is not None:
        acc.update(bool(y), bool(p))
        rec.update(bool(y), bool(p))
    online.learn_one(text, bool(y))
print("river prequential on train stream:", acc, rec)
ok = [online.predict_one(t) == bool(y) for t, y in zip(test.text, test.label)]
print("river accuracy on frozen test: %.3f" % np.mean(ok))
```

```text
-- real splits (no big drift expected) --
length  train vs val               PSI=0.025  KS=0.054 (p=0.0376)
length  train vs test              PSI=0.016  KS=0.040 (p=0.222)
score   val vs test                PSI=0.008  KS=0.025 (p=0.914)
-- simulated campaign (30% spam instead of ~13%) --
score   val vs campaign            PSI=0.209  KS=0.178 (p=2.98e-14)
rule of thumb for PSI: <0.1 stable, 0.1-0.25 watch, >0.25 investigate
ADWIN drift at message 2015 (campaign starts at 2000)
river prequential on train stream: Accuracy: 88.85% Recall: 22.30%
river accuracy on frozen test: 0.936
```

<div dir="rtl">

### تفسیر و محدودیت‌ها

- روی split‌های واقعی تفاوت کوچک است (PSI حدود 0.01 تا 0.03)؛ پس رانش بزرگی نداریم. توجه کن که امتیاز مرجع را از **val** گرفتیم نه train، چون مدل روی train آموزش دیده و امتیازهایش بیش‌ازحد مطمئن است.
- KS برای طول پیام train در برابر val، مقدار p برابر 0.0376 داد (زیر 0.05، یعنی «تفاوت معنادار»). ولی PSI فقط 0.025 و خودِ آماره‌ی KS فقط 0.054 است. p-value با بزرگ‌شدن نمونه زودتر کوچک می‌شود، حتی وقتی تفاوت عملاً ناچیز است؛ برای همین کنار آن اندازه‌ی اثر را هم می‌خوانیم.
- **کمپین اسپم شبیه‌سازی است**: 30٪ اسپم به‌جای حدود 13٪ (با نمونه‌گیری با جایگزینی از test). PSI به 0.209 رسید (زیر نظر) و KS معنادار شد.
- ADWIN تغییری را که از پیام 2000 شروع می‌شود، در پیام **2015** تشخیص داد. (این جریان هم ساختگی است: 2000 پیام عادی و بعد 1000 پیام کمپین پشت سر هم.)
- مدل آنلاین river در prequential روی train دقت 88.85٪ ولی recall فقط 22.30٪ داشت، یعنی با تنظیمات پیش‌فرض (و بدون آماده‌سازی ویژگی‌ها) ضعیف است. روی test منجمد دقت 0.936 داد، ولی فقط حدود 13٪ test اسپم است و دقت ([accuracy](12-glossary.md#term-accuracy)) به‌تنهایی گمراه‌کننده است: یک مدل «همیشه ham» هم حدود 0.87 می‌گیرد. یادگیری آنلاین ابزار خوبی برای تطبیق مداوم است، ولی تنظیم و ارزیابی‌اش جدی‌تر از چیزی است که این demo نشان می‌دهد.

</div>

---

<a id="privacy"></a>

<div dir="rtl">

## 6. حریم خصوصی: masking و k-anonymity

</div>

<div dir="rtl">

دو خطر وجود دارد:

1. اطلاعات شناسایی‌پذیر شخصی ([PII](12-glossary.md#term-pii)؛ مثل شماره، ایمیل، لینک) در داده‌ی آموزش یا لاگ بماند.
2. مدل یا **واژه‌نامه‌ای** ([lexicon](12-glossary.md#term-lexicon)؛ فهرست کلمه‌ها) که برای کلاینت می‌فرستیم، توکن‌های نادر و قابل‌ردیابی یک کاربر را لو بدهد. توکن همان تکه‌ی متن است، معمولاً یک کلمه.

- **[Masking](12-glossary.md#term-masking)**: قبل از ذخیره یا آموزش، الگوهای PII را با برچسب عوض کن (`<PHONE>`, `<EMAIL>`, `<URL>`, `<NUM>`). [regex](12-glossary.md#term-regex)‌ها کامل نیستند؛ یک لایه‌اند نه تضمین.
- **[k-anonymity](12-glossary.md#term-k-anonymity) برای واژه‌نامه**: هر توکن را فقط وقتی ارسال کن که **حداقل k کاربر متفاوت** آن را به کار برده باشند. توکنی که فقط یک نفر نوشته (مثلاً اسم یا شماره‌ی ناقص) شناسه‌ی آن شخص است. مثلاً اگر k برابر 10 باشد و فقط 2 نفر یک شماره‌ی ناقص را نوشته باشند، آن توکن ارسال نمی‌شود. مهم: شمردن *کاربر متفاوت* است، نه تعداد دفعات؛ یک کاربر پرحرف نباید آستانه را رد کند.

مثال با `k = 3`. چهار توکن داریم؛ برای هرکدام هم تعداد پیام و هم تعداد کاربر متفاوت را می‌شماریم:

</div>

```text
token        messages   distinct users   decision (k = 3)
"free"          40            25          keep   (25 >= 3)
"prize"          6             3          keep   (3 >= 3)
"win"            9             2          drop   (2 < 3)
"0912345"        5             1          drop   (1 < 3)   <- one person's partial phone number
```

<div dir="rtl">

اگر به‌جای کاربر، پیام می‌شمردیم، `"0912345"` با 5 پیام و `"win"` با 9 پیام از آستانه‌ی 3 رد می‌شدند، در حالی که هر دو را فقط یک یا دو نفر نوشته‌اند. دقت کن k بزرگ‌تر حفاظت بیشتر ولی واژه‌نامه‌ی کوچک‌تر (و معمولاً دقت کمی کمتر) می‌دهد؛ k را با اندازه‌ی کاربران و خطر لو رفتن تنظیم کن.

</div>

![k-anonymity با k برابر 3: شمردن کاربر متفاوت، نه پیام؛ توکن‌هایی که فقط 2 یا 1 نفر نوشته‌اند حذف می‌شوند](figures/ch09_kanonymity.png)

<div dir="rtl">

یادآوری مهم: k-anonymity جایگزین differential privacy (روشی ریاضی و قوی‌تر برای حفظ حریم خصوصی) نیست و در برابر مهاجمی که اطلاعات جانبی دارد تضمین کامل نمی‌دهد؛ فقط یک حداقل منطقی است.

</div>

```python
"""Chapter 09 / part 5: PII masking and a k-anonymity filter for shipped lexicons."""
import re
from collections import defaultdict

import numpy as np

import ch09_lib as lib
import common

# ---- 1) mask obvious PII BEFORE anything is stored or used for training ----
PII = [
    (re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+"), "<EMAIL>"),
    (re.compile(r"(?:https?://|www\.)\S+", re.I), "<URL>"),
    # 9+ digits, separators allowed. (?<![\w-]) / (?![\w-]) stop it from eating part of a longer token
    # ("2020-01-01" has only 8 digits, so it is not a phone; the year still falls under <NUM> below).
    (re.compile(r"(?<![\w-])\+?\d(?:[ ().-]?\d){8,}(?![\w-])"), "<PHONE>"),
    (re.compile(r"\b\d{4,}\b"), "<NUM>"),                 # other long numbers (ids, codes)
]


def mask(text: str) -> str:
    for rx, token in PII:
        text = rx.sub(token, text)
    return text


for t in ["Call me on 07123 456789 or mail bob@example.com",
          "Visit www.win-prizes.co.uk now, code 884217",
          "Date: 2020-01-01, order 12-34 ok",
          "Ring 0800 123 4567 or +44 20 7946 0958.",
          "ok see you at 6"]:
    print(repr(t), "->", repr(mask(t)))

# ---- 2) k-anonymity for a shipped lexicon: keep a token only if >= k DISTINCT users used it ----
df = lib.load_sms()
df["text"] = df.text.map(mask)
rng = np.random.default_rng(common.SEED)
df["user"] = rng.integers(0, 300, len(df))  # SYNTHETIC user ids: the dataset has no sender field

token_rx = re.compile(r"[a-z0-9<>]+")
users_of = defaultdict(set)
for text, user in zip(df.text.str.lower(), df.user):
    for tok in set(token_rx.findall(text)):
        users_of[tok].add(user)

print("distinct tokens:", len(users_of))
for k in (1, 5, 10, 20):
    kept = [t for t, u in users_of.items() if len(u) >= k]
    print(f"k={k:2d}: tokens kept={len(kept):5d} ({len(kept) / len(users_of):.1%})")

dropped = sorted(t for t, u in users_of.items() if len(u) == 1)[:8]
print("examples of single-user tokens (would be dropped):", dropped)
```

```text
'Call me on 07123 456789 or mail bob@example.com' -> 'Call me on <PHONE> or mail <EMAIL>'
'Visit www.win-prizes.co.uk now, code 884217' -> 'Visit <URL> now, code <NUM>'
'Date: 2020-01-01, order 12-34 ok' -> 'Date: <NUM>-01-01, order 12-34 ok'
'Ring 0800 123 4567 or +44 20 7946 0958.' -> 'Ring <PHONE> or <PHONE>.'
'ok see you at 6' -> 'ok see you at 6'
distinct tokens: 8249
k= 1: tokens kept= 8249 (100.0%)
k= 5: tokens kept= 1662 (20.1%)
k=10: tokens kept=  951 (11.5%)
k=20: tokens kept=  532 (6.4%)
examples of single-user tokens (would be dropped): ['000pes', '077xxx', '078', '0789xxxxxxx', '0796xxxxxx', '08452810075over18', '08700435505150p', '08704439680ts']
```

<div dir="rtl">

خط‌های سوم و چهارم خروجی الگوی `<PHONE>` را محک می‌زنند. الگو باید حداقل 9 رقم پشت‌سرهم (با فاصله یا خط‌تیره بین آن‌ها) را بگیرد و به رقم‌های چسبیده به یک توکن بلندتر دست نزند: تاریخ `2020-01-01` فقط 8 رقم دارد و تلفن حساب نمی‌شود (فقط سال آن را `<NUM>` می‌پوشاند) و `12-34` هم دست‌نخورده می‌ماند. نسخه‌ی اول الگو بدون این قیدها کل تاریخ را `<PHONE>` می‌کرد.

با `k=10` فقط 11.5٪ توکن‌ها می‌مانند، ولی (تمرین 2) این‌ها بخش بزرگی از متن را پوشش می‌دهند. یادآوری: `user` در این اسکریپت **ساختگی** است (300 کاربر تصادفی)، پس اعداد دقیق مربوط به این شبیه‌سازی‌اند؛ مکانیزم است که اهمیت دارد.

</div>

---

<a id="ts-serving"></a>

<div dir="rtl">

## 7. فرستادن مدل به یک سرویس TypeScript

</div>

<div dir="rtl">

دو راه داریم و هر دو را اجرا کردیم:

</div>

![دو راه export مدل: JSON با TypeScript و ONNX با onnxruntime-node، با golden test روی 305 نمونه](figures/ch09_export_routes.svg)

<div dir="rtl">

**راه الف: وزن‌ها در JSON، امتیازدهی با TypeScript.** برای مدل خطی (tf-idf + logistic regression) کل مدل چند [آرایه](12-glossary.md#term-array) است:

- [vocabulary](12-glossary.md#term-vocabulary): فهرست کلمه‌ها.
- idf: وزن نادربودن هر کلمه.
- ضرایب: وزن هر ویژگی.
- intercept: عدد ثابت.

در TS همان فرمول را می‌نویسیم. در فرمول زیر `tf` یعنی تعداد دفعاتی که آن کلمه در پیام آمده و `||x||2` یعنی طول بردار (ریشه‌ی مجموع مربع درایه‌ها). تقسیم بر آن، یعنی L2 [normalization](12-glossary.md#term-normalization)، طول همه‌ی بردارها را 1 می‌کند تا پیام بلند فقط به‌خاطر بلندی نمره‌ی بزرگ‌تری نگیرد:

</div>

```
tokens   = lowercase(text).match(/[a-z0-9]+/g)    (runs of Latin letters/digits)
terms    = unigrams + bigrams (joined by a space)
x[i]     = tf * idf[i]         (only terms found in vocab)
x        = x / ||x||2          (L2 normalisation)
z        = intercept + sum(x[i] * coef[i])
p(spam)  = 1 / (1 + exp(-z))   (the logistic function)
```

<div dir="rtl">

مزیت‌ها: بدون وابستگی، خوانا، قابل‌اشکال‌یابی، و فقط 245 کیلوبایت.

ریسک: هر جا [tokenization](12-glossary.md#term-token) پایتون و TS فرق کند، جواب فرق می‌کند. راه‌حل: **[golden samples](12-glossary.md#term-golden-samples)**، یعنی فایلی از ورودی‌ها به‌همراه احتمالی که پایتون داد. تست TS باید همان را بازتولید کند. در این نمونه‌ها رشته‌ی خالی، فاصله، ایموجی و حرف‌های غیر [ASCII](12-glossary.md#term-ascii) هم گذاشته‌ایم.

**راه ب: [ONNX](12-glossary.md#term-onnx).** یک فرمت استاندارد برای ذخیره‌ی مدل است که مستقل از کتابخانه‌ی آموزش کار می‌کند. با `skl2onnx` مدل را به این فرمت تبدیل می‌کنیم و با `onnxruntime` (موتور اجرای فایل‌های ONNX؛ در پایتون یا به‌صورت `onnxruntime-node`) اجرا می‌کنیم. برای مدل‌های پیچیده‌تر ([ensemble](12-glossary.md#term-ensemble)، یعنی ترکیب چند مدل، یا خط‌لوله‌ی چندمرحله‌ای) راحت‌تر است.

### یک کشف مهم (و چرا golden test واجب است)

اول مدل را با `sublinear_tf=True` ساختیم. این گزینه شمارش هر کلمه را به `1 + log(شمارش)` تبدیل می‌کند. نتیجه: ONNX با sklearn تا **0.0104** اختلاف داشت (بیشینه‌ی اختلاف روی 300 پیام)، بدون هیچ خطا یا هشدار. با `sublinear_tf=False` اختلاف حدود **<bdi>1e-07</bdi>** شد (فقط گرد شدن [float32](12-glossary.md#term-float32)).

نتیجه‌ی تجربی: در این نسخه‌ها، تبدیل‌گر تنظیم `sublinear_tf` را عملاً اعمال نکرد (علت داخلی را در کد کتابخانه بررسی نکردیم؛ فقط اختلاف را اندازه گرفتیم).

درس: **هر تبدیل را با نمونه‌های طلایی تست کن**؛ در صفحه‌ی «supported» مستندات skl2onnx که ما خواندیم اشاره‌ای به این محدودیت ندیدیم. برای همین در اسکریپت `SUBLINEAR = False` گذاشته‌ایم (می‌توانی آن را `True` کنی و اختلاف را خودت ببینی). نسخه‌ی JSON/TS هر دو حالت را درست حساب می‌کند.

### کشف دوم: یک نمونه‌ی لبه‌ای که ONNX را خراب می‌کرد

در نسخه‌ی اول فقط روی 300 پیام تست ONNX را چک می‌کردیم و پنج نمونه‌ی دست‌نویس (متن خالی، ایموجی و ...) را کنار گذاشته بودیم. وقتی همه‌ی 305 نمونه را چک کردیم، یکی از آن پنج نمونه جواب را برعکس کرد:

```text
"café İstanbul 😀 win cash"
sklearn  P(spam) = 0.2319   (ham)
ONNX     P(spam) = 0.6014   (spam)
```

علت: هر دو مدل ابتدا متن را lowercase می‌کنند، ولی با قاعده‌ی متفاوت. پایتون (و جاوااسکریپت) قاعده‌ی کامل یونیکد را اجرا می‌کنند: `İ` (I بزرگ با نقطه) به `i` به‌اضافه‌ی علامت `U+0307` تبدیل می‌شود، پس توکن `i` ساخته می‌شود و `i` در vocabulary هست. گراف ONNX از `StringNormalizer` استفاده می‌کند که `İ` را به `i` نمی‌رساند. توکن `i` گم می‌شود و احتمال عوض می‌شود. در ONNX `win cash` تنها همان 0.6014 را می‌دهد (آزمایش ما). TS این مشکل را نداشت چون `toLowerCase()` در JS هم همان قاعده‌ی پایتون را دارد.

راه‌حل: نرمال‌سازی مشترک **قبل از هر سه مسیر** (آموزش، TS، ONNX). در یونیکد می‌شود حروف دارای علامت (مثل `é`) را به دو تکه شکست: حرف پایه (`e`) و علامت ترکیبی روی آن (که در یونیکد دسته‌ی `M` یا Mark نام دارد). `NFKD` این شکستن را انجام می‌دهد (`é` می‌شود `e` به‌اضافه‌ی `U+0301`، `İ` می‌شود `I` به‌اضافه‌ی `U+0307`) و بعد ما دسته‌ی `M` را پاک می‌کنیم. بعد از آن lowercase روی حرف ساده در هر سه یکی است. همین تابع در پایتون (`prep`) و در TS (`text.normalize("NFKD").replace(/\p{M}/gu, "")`) هست و golden test **همه‌ی 305 نمونه** را با هر دو مسیر مقایسه می‌کند؛ اگر اختلاف از `1e-5` بیشتر شود، اسکریپت پایتون با `assert` و اسکریپت Node با `process.exit(1)` بلند خطا می‌دهند، نه اینکه نمونه‌ای را بی‌صدا رد کنند. یک اثر جانبی: `café` حالا `cafe` شده و vocabulary از 4405 به 4421 رسیده است. **هشدار برای فارسی:** این `prep` مخصوص متن لاتین (`[a-z0-9]+`) است؛ آن را کورکورانه به پایپ‌لاین فارسی کپی نکن، چون `NFKD` حرف «آ» را به «ا» + مد می‌شکند و با حذف دسته‌ی `M` کلمه‌هایی مثل «آمار» به «امار» و «مسئله» به «مسيله» خراب می‌شوند (برای فارسی از همان `normalize_fa` فصل‌های قبل استفاده کن).

درس: نمونه‌های لبه‌ای را هرگز از تست حذف نکن؛ دقیقاً همان‌ها جایی‌اند که دو پیاده‌سازی از هم جدا می‌شوند.

</div>

```python
"""Chapter 09 / part 6: export a tiny model for a TypeScript service (JSON weights and ONNX)."""
import json
import time
import unicodedata

import numpy as np
import pandas as pd
import onnxruntime as ort
from skl2onnx import to_onnx
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score
from sklearn.pipeline import make_pipeline

import ch09_lib as lib
import common

SUBLINEAR = False  # set True to see the ONNX mismatch discussed in the chapter


def prep(text: str) -> str:
    """Shared pre-processing, applied BEFORE every scorer (sklearn, JSON/TS, ONNX).

    Why: ONNX lowercases one code point at a time, Python/JS use full Unicode rules. They differ on
    "İ" (capital I with dot): Python gives "i" + U+0307 (token "i"), ONNX does not produce "i" at all, so that token is lost.
    NFKD splits letters from accents ("é" -> "e" + U+0301, "İ" -> "I" + U+0307); we drop the marks.
    Note: this is for Latin/English text ([a-z0-9]+). Do NOT copy NFKD + drop-M blindly to Persian/Arabic,
    where NFKD decomposes آ -> ا + madda and ئ -> ي + hamza.
    """
    return "".join(c for c in unicodedata.normalize("NFKD", text) if not unicodedata.category(c).startswith("M"))


folder = common.out_dir() / "ch09" / "dataset_v1"
train = lib.load_split(folder, "train")
val = lib.load_split(folder, "val")
test = lib.load_split(folder, "test")
fit = pd.concat([train, val], ignore_index=True)

# A model that is easy to port: lowercase -> tokens [a-z0-9]+ -> word 1-2 grams -> tf-idf -> LR.
vec = TfidfVectorizer(token_pattern=r"[a-z0-9]+", ngram_range=(1, 2), min_df=3, sublinear_tf=SUBLINEAR)
clf = LogisticRegression(C=10, max_iter=1000)
pipe = make_pipeline(vec, clf).fit(fit.text.map(prep), fit.label)
p_test = pipe.predict_proba(test.text.map(prep))[:, 1]
print("vocabulary size:", len(vec.vocabulary_), "| test average precision: %.3f" % average_precision_score(test.label, p_test))

# ---- 1) JSON export: everything the scorer needs, nothing else ----
artifact = {
    "version": "sms-tfidf-lr-1",
    "tokenPattern": "[a-z0-9]+",
    "ngramRange": [1, 2],
    "sublinearTf": SUBLINEAR,
    "vocab": {term: int(i) for term, i in vec.vocabulary_.items()},
    "idf": [float(x) for x in vec.idf_],
    "coef": [float(x) for x in clf.coef_[0]],
    "intercept": float(clf.intercept_[0]),
    "preprocess": "NFKD, then drop combining marks (category M)",
    "threshold": 0.5,
}
out = common.out_dir() / "ch09"
(out / "sms_model.json").write_text(json.dumps(artifact), encoding="utf-8")
print("sms_model.json size: %.1f KB" % ((out / "sms_model.json").stat().st_size / 1024))

# Golden samples: inputs + the probability Python produced. The TS test must reproduce them.
edge = ["", "   ", "FREE entry!!! Call 08001234567 NOW", "café İstanbul \U0001F600 win cash", "URGENT! you have won 1000"]
texts = edge + list(test.text.head(300))
golden = [{"text": t, "p": float(p)} for t, p in zip(texts, pipe.predict_proba([prep(t) for t in texts])[:, 1])]
(out / "sms_golden.json").write_text(json.dumps(golden), encoding="utf-8")
print("golden samples:", len(golden))

# ---- 2) ONNX export + check against scikit-learn ----
onx = to_onnx(pipe, np.array(["hello world"]), options={id(clf): {"zipmap": False}}, target_opset=17)
(out / "sms_model.onnx").write_bytes(onx.SerializeToString())
print("sms_model.onnx size: %.1f KB" % ((out / "sms_model.onnx").stat().st_size / 1024))
sess = ort.InferenceSession(str(out / "sms_model.onnx"), providers=["CPUExecutionProvider"])
inp = sess.get_inputs()[0]
print("onnx input:", inp.name, inp.shape, inp.type, "| outputs:", [o.name for o in sess.get_outputs()])
# Check ALL golden samples, edge cases included (empty text, emoji, "İ"), never a convenient subset.
labels, probs = sess.run(None, {inp.name: np.array([prep(t) for t in texts])})
p_onnx = probs[:, 1]
p_skl = np.array([g["p"] for g in golden])
worst = np.abs(p_onnx - p_skl).max()
print("max |onnx - sklearn| on all %d golden samples: %.2e" % (len(golden), worst))
assert worst < 1e-5, "ONNX and sklearn disagree: %d samples" % (np.abs(p_onnx - p_skl) >= 1e-5).sum()  # fail loudly

# ---- 3) how fast is one message? (single-message latency, the service use case) ----
t0 = time.perf_counter()
for t in test.text.head(300):
    pipe.predict_proba([prep(t)])
t1 = time.perf_counter()
for t in test.text.head(300):
    sess.run(None, {inp.name: np.array([prep(t)])})
t2 = time.perf_counter()
print("per message: sklearn %.2f ms | onnxruntime %.2f ms" % ((t1 - t0) / 300 * 1e3, (t2 - t1) / 300 * 1e3))
```

```text
vocabulary size: 4421 | test average precision: 0.967
sms_model.json size: 245.4 KB
golden samples: 305
sms_model.onnx size: 135.5 KB
onnx input: X [None] tensor(string) | outputs: ['label', 'probabilities']
max |onnx - sklearn| on all 305 golden samples: 1.21e-07
per message: sklearn 0.60 ms | onnxruntime 0.05 ms
```

<div dir="rtl">

`average precision` (میانگین دقت) یک عدد بین 0 و 1 است که کل منحنی precision-recall را خلاصه می‌کند (به 1 نزدیک‌تر یعنی بهتر)؛ اینجا فقط برای اطمینان از سالم‌بودن مدل قابل‌حمل چاپ شده است. دو گزینه‌ی `to_onnx`: `options={id(clf): {"zipmap": False}}` می‌گوید احتمال‌ها را به‌صورت آرایه‌ی ساده برگردان، نه فهرستی از دیکشنری‌ها؛ و `target_opset=17` نسخه‌ی مجموعه‌ی عملگرهای ONNX را ثابت می‌کند تا فایل با runtimeهای معمول خوانده شود. خروجی `max |onnx - sklearn|` همان بررسی «golden» برای مسیر ONNX است.

حالا اسکریپت TypeScript. چند نکته‌ی طراحی:

- Node نسخه‌ی 24 و بالاتر فایل `.ts` را مستقیم اجرا می‌کند (**type stripping**: فقط تایپ‌ها پاک می‌شوند). ما 24.21 را آزمودیم؛ برخی نسخه‌های 22 هم این قابلیت را دارند، ولی چون فقط 24 را آزمودیم «24 یا بالاتر» را شرط می‌گیریم. پس فقط سینتکس «قابل‌پاک‌شدن» مجاز است: `enum`، parameter property (`constructor(private x)`) و namespace با کد اجرایی خطا می‌دهند. ما اول با parameter property نوشتیم و خطای `ERR_UNSUPPORTED_TYPESCRIPT_SYNTAX` گرفتیم، سپس اصلاح کردیم.
- برای `import`/`export` به سبک ESM (سیستم ماژول استاندارد جاوااسکریپت) در فایل `.ts`، نزدیک‌ترین `package.json` باید `"type": "module"` داشته باشد (فایل `code/package.json` همین را دارد).
- بدون `tsc` و بدون `tsconfig.json` اجرا می‌شود: Node فقط تایپ‌ها را پاک می‌کند و **تایپ‌ها را چک نمی‌کند**. اگر چک تایپ می‌خواهی، جداگانه `tsc --noEmit` بزن. اگر فایل `.ts` دیگری را import کنی، پسوند `.ts` را در مسیر بنویس (`from "./x.ts"`).
- بسته‌ای که `node_modules` می‌خواهد (`onnxruntime-node`) فقط در `code/package.json` با نسخه‌ی ثابت اعلام شده است؛ `ch09_score.ts` هیچ بسته‌ی بیرونی ندارد.
- بلوک `main()` فقط وقتی اجرا می‌شود که فایل را مستقیم با `node` بزنیم (شرط `isMain`)؛ پس فایل دیگری می‌تواند `LinearTextModel` را import کند بی‌آنکه تست و `process.exit` اجرا شود.
- `predict` تابعی خالص (pure) است؛ حالت قابل‌تغییر ندارد پس هم‌زمانی مشکلی ایجاد نمی‌کند.
- `Map` به‌جای شیء ساده برای vocabulary، تا توکن‌هایی مثل `constructor` به prototype برخورد نکنند.

</div>

```ts
// Scores messages with the JSON artifact exported by ch09_06_export.py and checks parity
// with the probabilities Python produced. Run: node code/ch09_score.ts   (Node >= 24 strips types)
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

type Artifact = {
  version: string;
  tokenPattern: string;
  ngramRange: [number, number];
  sublinearTf: boolean;
  vocab: Record<string, number>;
  idf: number[];
  coef: number[];
  intercept: number;
  preprocess?: string;
  threshold: number;
};

export class LinearTextModel {
  private readonly a: Artifact;
  private readonly vocab: Map<string, number>;
  private readonly tokenRx: RegExp;

  // No "parameter properties": Node's type stripping only supports erasable TypeScript syntax.
  constructor(a: Artifact) {
    this.a = a;
    this.vocab = new Map(Object.entries(a.vocab)); // Map: no prototype-key surprises ("constructor")
    this.tokenRx = new RegExp(a.tokenPattern, "g");
  }

  get threshold(): number {
    return this.a.threshold;
  }

  /** Probability of the positive class. Pure function: safe to call concurrently. */
  predict(text: string): number {
    // Same pre-processing as the Python side: NFKD, then drop combining marks (Unicode category M).
    const clean = text.normalize("NFKD").replace(/\p{M}/gu, "");
    const tokens = clean.toLowerCase().match(this.tokenRx) ?? [];
    const counts = new Map<number, number>();
    const [lo, hi] = this.a.ngramRange;
    for (let n = lo; n <= hi; n++) {
      for (let i = 0; i + n <= tokens.length; i++) {
        const idx = this.vocab.get(tokens.slice(i, i + n).join(" "));
        if (idx !== undefined) counts.set(idx, (counts.get(idx) ?? 0) + 1);
      }
    }
    // tf-idf with L2 normalisation, exactly like TfidfVectorizer
    let sumSq = 0;
    const weights: [number, number][] = [];
    for (const [idx, tf] of counts) {
      const w = (this.a.sublinearTf ? 1 + Math.log(tf) : tf) * this.a.idf[idx];
      weights.push([idx, w]);
      sumSq += w * w;
    }
    const norm = Math.sqrt(sumSq) || 1;
    let z = this.a.intercept;
    for (const [idx, w] of weights) z += (w / norm) * this.a.coef[idx];
    return 1 / (1 + Math.exp(-z));
  }
}

// Run the parity test only when this file is the entry point, so other modules can import the class.
const isMain = process.argv[1] !== undefined && fileURLToPath(import.meta.url) === process.argv[1];
function main(): void {
  const here = dirname(fileURLToPath(import.meta.url));
  const dir = join(here, "..", "outputs", "ch09");
  const model = new LinearTextModel(JSON.parse(readFileSync(join(dir, "sms_model.json"), "utf8")));
  const golden: { text: string; p: number }[] = JSON.parse(readFileSync(join(dir, "sms_golden.json"), "utf8"));

  let maxDiff = 0;
  for (const g of golden) maxDiff = Math.max(maxDiff, Math.abs(model.predict(g.text) - g.p));
  console.log(`samples: ${golden.length}, max |ts - python| = ${maxDiff.toExponential(2)}`);

  const t0 = performance.now();
  for (let r = 0; r < 20; r++) for (const g of golden) model.predict(g.text);
  const per = (performance.now() - t0) / (20 * golden.length);
  console.log(`avg latency per message: ${(per * 1000).toFixed(1)} us`);
  console.log("spam?", model.predict("URGENT! you have won 1000 call now") > model.threshold);

  if (maxDiff > 1e-9) {
    console.error("PARITY FAILED");
    process.exit(1);
  }
}

if (isMain) main();
```

```text
samples: 305, max |ts - python| = 3.33e-16
avg latency per message: 7.5 us
spam? true
```

<div dir="rtl">

روی 305 نمونه، بیشینه‌ی اختلاف TS و پایتون <bdi>3.33e-16</bdi> است (یعنی تا دقت ماشین یکی). سرعت: بسته به ماشین و اجرا، از چند میکروثانیه تا چند ده میکروثانیه برای هر پیام در Node (در سه اجرای ما 7.5 و 15.8 و 16.2 میکروثانیه). (اعداد [latency](12-glossary.md#term-latency) ماشین‌به‌ماشین فرق می‌کنند؛ فقط رتبه‌ی بزرگی مهم است. در اجرای ما sklearn برای یک پیام حدود 0.6 تا 2 میلی‌ثانیه و onnxruntime-python حدود 0.05 تا 0.16 میلی‌ثانیه بود، چون هزینه‌ی sklearn بیشتر سربار فراخوانی پایتون است.)

<a id="onnx"></a>

### ONNX در Node

اسکریپت `code/ch09_score_onnx.mjs` را با `onnxruntime-node` اجرا کردیم. نسخه‌ی این بسته (<bdi>1.31.1</bdi>) در `code/package.json` ثابت شده و `code/package-lock.json` نسخه‌ی دقیق همه‌ی وابستگی‌هایش را نگه می‌دارد، پس `npm install` همان نسخه‌ای را نصب می‌کند که خروجی‌های این فصل با آن گرفته شده‌اند. این بسته حدود 300 مگابایت است و فقط همین اسکریپت به آن نیاز دارد؛ بقیه‌ی اسکریپت‌های Node بدون آن کار می‌کنند. نصب (یک بار):

</div>

```bash
npm install --prefix code
node code/ch09_score_onnx.mjs
```

```js
// Scores messages with the ONNX file through onnxruntime-node and compares with Python.
// Setup (once):  npm install --prefix code (onnxruntime-node 1.31.1, pinned in package.json)   Run: node code/ch09_score_onnx.mjs
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import * as ort from "onnxruntime-node";

const dir = join(dirname(fileURLToPath(import.meta.url)), "..", "outputs", "ch09");
const golden = JSON.parse(readFileSync(join(dir, "sms_golden.json"), "utf8"));
const session = await ort.InferenceSession.create(join(dir, "sms_model.onnx"));

// Same pre-processing as Python (see prep() in ch09_06_export.py): NFKD, then drop combining marks.
const prep = (t) => t.normalize("NFKD").replace(/\p{M}/gu, "");

let maxDiff = 0;
for (const g of golden) { // ALL samples, including the hand-written edge cases (empty text, emoji, "İ")
  const input = new ort.Tensor("string", [prep(g.text)], [1]);
  const out = await session.run({ [session.inputNames[0]]: input });
  const probs = out.probabilities.data; // [P(ham), P(spam)] as float32
  maxDiff = Math.max(maxDiff, Math.abs(Number(probs[1]) - g.p));
}
console.log(`inputs: ${session.inputNames} outputs: ${session.outputNames}`);
console.log(`samples: ${golden.length}, max |onnx-node - python| = ${maxDiff.toExponential(2)}`);
if (maxDiff > 1e-5) { // float32 rounding is ~1e-7; anything bigger is a real mismatch
  console.error("PARITY FAILED");
  process.exit(1);
}
```

```text
inputs: X outputs: label,probabilities
samples: 305, max |onnx-node - python| = 7.77e-8
```

<div dir="rtl">

بیشینه‌ی اختلاف روی هر 305 نمونه (از جمله نمونه‌های لبه‌ای) <bdi>7.77e-8</bdi> است (float32). نسخه‌ی npm که نصب می‌شود 1.31.1 است، در حالی که پکیج پایتون 1.32.0 است؛ فایل ONNX با هر دو خوانده شد.

نکته‌هایی درباره‌ی نصب: `npm` همراه Node نصب می‌شود. `npm install` فقط پوشه‌ی `code/node_modules` را می‌سازد (نسخه‌ی بسته از قبل در `code/package.json` و `code/package-lock.json` نوشته شده است). اگر نخواستی، می‌توانی بعداً آن پوشه را پاک کنی. در نصب ممکن است npm هشدار `install-scripts` بدهد؛ اگر خروجی بالا را گرفتی، نصب درست بوده است.

**کدام را انتخاب کنم؟** مدل خطی ساده → JSON + TS (کوچک، شفاف). چند مرحله‌ای یا غیرخطی (درخت، ensemble) → ONNX. در هر دو حالت golden test نگه دار. ضمناً برای فرستادن مدل به سرویس دیگر یا به کاربر از `pickle` و `joblib` استفاده نکن: فایل [pickle](12-glossary.md#term-pickle) هنگام خواندن می‌تواند کد دلخواه اجرا کند (مستندات sklearn درباره‌ی persistence هم همین هشدار را می‌دهد).

</div>

---

<a id="sec-9"></a>

<div dir="rtl">

## چک‌لیست ارزیابی درست

</div>

<div dir="rtl">

- split زمانی، نه تصادفی (وقتی زمان وجود دارد).
- تکراری‌ها و نشت بین train/test را حذف کن (و بشمار).
- همه‌ی tuning‌ها با val؛ test فقط یک بار.
- مقایسه‌ی مدل‌ها با بازه‌ی اطمینان (bootstrap جفتی)، نه یک عدد.
- threshold را روی داده‌ی کافی انتخاب کن و بعد از deploy واقعیت را مانیتور کن.
- هر export (ONNX/JSON) را با golden samples تست کن.

</div>

<a id="sec-10"></a>

<div dir="rtl">

## اشتباهات رایج

</div>

<div dir="rtl">

1. **ویرایش یک shard قدیمی** («فقط یک ردیف»): manifest را بی‌اعتبار می‌کند و بازتولیدپذیری را از بین می‌برد. هر تغییری باید در یک shard جدید بیاید.
2. **استفاده از test برای tuning** و بعد گزارش همان عدد.
3. **promote بدون rollback آماده**: اگر نمی‌توانی در یک دقیقه برگردی، آماده‌ی promote نیستی.
4. **promote هم‌زمان بدون بررسی نسخه** (دو نفر، دو مدل)؛ `expected_current` برای جلوگیری از همین است.
5. **اعتماد به p-value در نمونه‌ی بزرگ** برای تشخیص drift؛ اندازه‌ی اثر و PSI را هم ببین.
6. **امتیاز مرجع از داده‌ی آموزش**: بیش‌ازحد مطمئن است؛ از val بگیر.
7. **فرض اینکه export درست است**، بدون golden test (نمونه‌اش: اختلاف بی‌صدای 0.0104).
8. **فرستادن همه‌ی توکن‌ها** به کلاینت بدون فیلتر k-anonymity.

</div>

<a id="sec-11"></a>

<div dir="rtl">

## تمرین‌ها

</div>

<div dir="rtl">

حل‌ها در `code/ch09_exercises.py` هست و خروجی زیر از اجرای واقعی آن است:

</div>

```text
E1 bins= 5 PSI=0.124
E1 bins=10 PSI=0.209
E1 bins=20 PSI=0.238
E2 k= 5: tokens kept  1691, share of all token occurrences covered 87.1%
E2 k=10: tokens kept   961, share of all token occurrences covered 81.1%
E2 k=50: tokens kept   220, share of all token occurrences covered 60.9%
E3 delta=0.1   : first detection at message 2079
E3 delta=0.002 : first detection at message 2207
E3 delta=1e-05 : first detection at message 2271
```

<div dir="rtl">

**تمرین 1.** PSI کمپین شبیه‌سازی‌شده را با 5، 10 و 20 bin حساب کن. چه می‌بینی و یعنی چه؟

<details>
<summary dir="rtl">حل</summary>

با `lib.psi(s_val, s_camp, bins=bins)` (نام‌ها از `code/ch09_exercises.py`؛ همان امتیازهای val و کمپین بخش 5): نتیجه‌ها 0.124، 0.209 و 0.238 بود (خطوط E1 در خروجی). PSI به تعداد bin‌ها وابسته است و با bin بیشتر بزرگ‌تر می‌شود، پس آستانه‌های `0.1` و `0.25` را برای هر سیستم با bin ثابت و مشخص اعمال کن، و در گزارش بنویس چند bin داشتی.

</details>

**تمرین 2.** با k برابر 5، 10 و 50 حساب کن چند توکن می‌ماند و این توکن‌ها چند درصد از *کل رخدادهای توکن* در متن‌ها را پوشش می‌دهند.

<details>
<summary dir="rtl">حل</summary>

برای هر توکن دو چیز نگه می‌داریم: مجموعه‌ی کاربرانش و تعداد کل رخدادش. نتیجه (خطوط E2):

- `k=5`: 1691 توکن و 87.1٪ پوشش.
- `k=10`: 961 توکن و 81.1٪.
- `k=50`: 220 توکن و 60.9٪.

یعنی با نگه‌داشتن حدود 11٪ از توکن‌های متمایز (`k=10`: 961 از 8745 توکن) بیش از 80٪ متن پوشش داده می‌شود: هزینه‌ی حریم خصوصی کم است. (کاربران ساختگی‌اند. اعداد این بخش با خروجی بخش 6 کمی فرق دارد چون اینجا توکن‌سازی ساده‌ی `[a-z0-9]+` است و `<PHONE>` و امثالش را جدا نمی‌کند.)

</details>

**تمرین 3.** پارامتر `delta` در ADWIN را روی `0.1` و `0.002` و `1e-5` بگذار (جریان: 2000 پیام با نرخ اسپم 13٪ و بعد 1000 پیام با 30٪). اولین تشخیص کجاست؟

<details>
<summary dir="rtl">حل</summary>

نتیجه (خطوط E3):

- `delta=0.1`: تشخیص در پیام 2079.
- `delta=0.002`: تشخیص در پیام 2207.
- `delta=1e-05`: تشخیص در پیام 2271.

`delta` بزرگ‌تر یعنی حساس‌تر: زودتر هشدار می‌دهد ولی احتمال هشدار اشتباه بیشتر است. هر سه بعد از شروع تغییر (پیام 2000) هشدار دادند؛ هیچ‌کدام قبل از آن. (اعداد با پیام 2015 بخش 5 یکی نیست، چون آن جریان از خروجی واقعی مدل ساخته شده بود و این یکی از بیت‌های تصادفی با نرخ اسپم داده‌شده؛ فقط ترتیب «delta بزرگ‌تر، تشخیص زودتر» را مقایسه کن.)

</details>

**تمرین 4 (فکری).** چرا در نسخه‌ی v2 ما shard تست را عوض نکردیم؟ اگر عوض می‌کردیم چه می‌شد؟

<details>
<summary dir="rtl">حل</summary>

اگر test عوض شود، عدد مدل‌های v1 و v2 با دو خط‌کش مختلف اندازه گرفته می‌شود و مقایسه‌ی «v2 بهتر است» بی‌معناست. test را فقط وقتی عوض کن که آگاهانه یک [benchmark](12-glossary.md#term-benchmark) جدید بسازی و *همه‌ی مدل‌ها* (champion هم) را دوباره روی آن بسنجی.

</details>

</div>

<a id="sec-12"></a>

<div dir="rtl">

## منابع

</div>

<div dir="rtl">

- scikit-learn: [TfidfVectorizer](https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.TfidfVectorizer.html)، [precision_recall_curve](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.precision_recall_curve.html)، [Model persistence](https://scikit-learn.org/stable/modules/model_persistence.html) (نسخه‌ی 1.9.1 در این پروژه)
- SciPy: [`scipy.stats.ks_2samp`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.ks_2samp.html) (نسخه‌ی 1.18.1)
- river: [ADWIN](https://riverml.xyz/latest/api/drift/ADWIN/)، [LogisticRegression](https://riverml.xyz/latest/api/linear-model/LogisticRegression/)، [BagOfWords](https://riverml.xyz/latest/api/feature-extraction/BagOfWords/) (نسخه‌ی 0.27.0)
- sklearn-onnx: [مستندات](https://onnx.ai/sklearn-onnx/) (نسخه‌ی 1.20.0)
- ONNX Runtime: [Node.js](https://onnxruntime.ai/docs/get-started/with-javascript/node.html)
- Node.js: [Running TypeScript natively](https://nodejs.org/api/typescript.html)
- Python: [hashlib](https://docs.python.org/3/library/hashlib.html)
- k-anonymity: Sweeney، [مقاله‌ی اصلی](https://dataprivacylab.org/dataprivacy/projects/kanonymity/kanonymity.pdf) و [توضیح ویکی‌پدیا](https://en.wikipedia.org/wiki/K-anonymity)
- ADWIN: Bifet & Gavaldà (2007)، «Learning from time-changing data with adaptive windowing» (به نقل از مستندات river)
- داده: [SMS Spam Collection (UCI)](https://archive.ics.uci.edu/dataset/228/sms+spam+collection): مجوز CC BY 4.0 طبق صفحه‌ی UCI

</div>

<!-- nav-footer -->
---

<div dir="rtl">

قبلی: [فصل 8: احتمال‌هایی که بشود به آن‌ها اعتماد کرد (Calibration)](08-calibration.md) · [فهرست دوره](README.md) · بعدی: [فصل 10: پروژه‌ی پایانی، مسیریاب نظرات فارسی (Review Router)](10-capstone.md)

<sub>[یادستان](https://yaadestan.com) — <bdi>https://yaadestan.com</bdi></sub>

</div>
<!-- /nav-footer -->

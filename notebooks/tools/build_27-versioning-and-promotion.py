import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
from nbkit import build, md, code

NEXT = "https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/28-drift-privacy-export.ipynb"

cells = [
md("""### نقشه‌ی مسیر
- مدل بعد از deploy تازه شروع زندگی‌اش است: نسخه‌بندی، مقایسه، promote، shadow.
- شکل زیر را مرور کن؛ در این قسمت سه بخش اول را اجرا می‌کنیم."""),
code("""from IPython.display import SVG, display
display(SVG(filename=str(ROOT / "figures" / "ch09_lifecycle.svg")))"""),

md("""### گام ۱: داده‌ی SMS با خط زمانی ساختگی
- داده timestamp ندارد؛ ترتیب فایل را «زمان» فرض می‌کنیم.
- متن‌های تکراری حذف شده‌اند (منبع classic نشت داده)."""),
code("""import shutil
import pandas as pd
import ch09_lib as lib
import common

df = lib.load_sms()
print("rows after dedupe:", len(df), "| spam share: %.3f" % df.label.mean())
df.head()"""),

md("""### گام ۲: shardهای immutable و manifest
- ۴۰۰۰ ردیف اول → ۴ shard هزارتایی؛ split بر اساس زمان (قدیمی‌تر = train).
- آخرین shard = benchmark منجمد (test).
- شناسه‌ی نسخه = sha256 محتوای manifest."""),
code("""def rmtree_force(folder):
    # re-runnable demo: unlock read-only shards, then delete the folder
    if folder.exists():
        for p in folder.glob("*"):
            p.chmod(0o666)
        shutil.rmtree(folder)

folder = common.out_dir() / "ch09" / "dataset_v1"
rmtree_force(folder)
shards = lib.write_shards(df.iloc[:4000], folder, shard_size=1000)
names = [s["file"] for s in shards]
splits = {"train": names[:2], "val": names[2:3], "test": names[3:]}  # oldest -> newest
v1_id = lib.write_manifest(folder, shards, splits, version="v1")
print("v1 version id:", v1_id[:16])
print("verify:", lib.verify_manifest(folder) or "OK")
pd.DataFrame(shards)"""),

md("""### گام ۳: هر split چه چیزی دارد؟
- بازه‌ی `ts` هر split را ببین: همپوشانی ندارند.
- سهم spam تقریباً ثابت است، ولی دقیقاً یکی نیست."""),
code("""rows = []
for split in ("train", "val", "test"):
    part = lib.load_split(folder, split)
    rows.append({"split": split, "rows": len(part), "ts_min": part.ts.min(), "ts_max": part.ts.max(),
                 "spam_share": round(part.label.mean(), 3)})
pd.DataFrame(rows)"""),

md("""### گام ۴: benchmark قفل است و دست‌کاری لو می‌رود
- نوشتن روی shard فقط‌خواندنی خطا می‌دهد.
- یک کپی را عمداً خراب می‌کنیم؛ checksum آن را می‌گیرد."""),
code("""try:
    (folder / names[3]).write_text("oops")
except PermissionError:
    print("write to frozen shard -> PermissionError (good)")

tamper = common.out_dir() / "ch09" / "dataset_v1_tampered"
rmtree_force(tamper)
shutil.copytree(folder, tamper)
victim = tamper / names[0]
victim.chmod(0o666)
victim.write_text(victim.read_text(encoding="utf-8").replace("free", "FREE", 1), encoding="utf-8")
print("tampered copy ->", lib.verify_manifest(tamper))"""),

md("""### گام ۵: نسخه‌ی v2
- shardهای v1 دست‌نخورده می‌مانند؛ فقط یک shard تازه + manifest تازه.
- test منجمد در هر دو نسخه یکی است."""),
code("""from IPython.display import SVG, display
folder2 = common.out_dir() / "ch09" / "dataset_v2"
rmtree_force(folder2)
shutil.copytree(folder, folder2)
new = lib.write_shards(df.iloc[4000:5000], folder2, shard_size=1000, start_index=4)
splits2 = {"train": names[:3], "val": [new[0]["file"]], "test": names[3:]}  # same frozen test shard
v2_id = lib.write_manifest(folder2, shards + new, splits2, version="v2")
print("v2 version id:", v2_id[:16], "| frozen test shard identical:",
      shards[3]["sha256"] == [s for s in shards + new if s["file"] == names[3]][0]["sha256"])
print("v1 still verifies:", lib.verify_manifest(folder) or "OK")
display(SVG(filename=str(ROOT / "figures" / "ch09_versioning.svg")))"""),

md("""🎯 **خودت امتحان کن**
- یک shard از v2 را دست‌کاری کن و `verify_manifest` را روی v2 اجرا کن. کدام فایل گزارش می‌شود؟"""),
code("""# TODO: tamper with one shard of folder2 (like in step 4) and print lib.verify_manifest(folder2)
# print(lib.verify_manifest(folder2))"""),

md("""### گام ۶: champion و challenger
- champion: n-gram کلمه‌ای؛ challenger: n-gram حرفی (مقاوم به غلط املایی).
- آستانه فقط روی val انتخاب می‌شود (حداقل precision برابر `0.98`)؛ test فقط برای گزارش."""),
code("""import json, os
import joblib
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import precision_recall_curve
from sklearn.pipeline import make_pipeline

train, val, test = (lib.load_split(folder, s) for s in ("train", "val", "test"))
models_dir = common.out_dir() / "ch09" / "models"
models_dir.mkdir(parents=True, exist_ok=True)

def make_champion():  # word 1-2 grams
    return make_pipeline(TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True),
                         LogisticRegression(C=10, max_iter=1000))

def make_challenger():  # char n-grams (robust to typos / obfuscation)
    return make_pipeline(TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), min_df=2, sublinear_tf=True),
                         LogisticRegression(C=10, max_iter=1000))

def pick_threshold(y, p, min_precision=0.98):
    \"\"\"Lowest threshold whose precision on y is >= min_precision (max recall under the guardrail).\"\"\"
    prec, rec, thr = precision_recall_curve(y, p)
    ok = np.where(prec[:-1] >= min_precision)[0]
    return float(thr[ok[0]]) if len(ok) else 1.0

def prec_rec(y, p, thr):
    pred = p >= thr
    tp = int((pred & (y == 1)).sum())
    return tp / max(int(pred.sum()), 1), tp / int((y == 1).sum())

scores, rows = {}, []
for name, factory in (("champion", make_champion), ("challenger", make_challenger)):
    model = factory().fit(train.text, train.label)
    joblib.dump(model, models_dir / f"{name}.joblib")
    thr = pick_threshold(val.label.to_numpy(), model.predict_proba(val.text)[:, 1])
    p_test = model.predict_proba(test.text)[:, 1]
    scores[name] = (thr, p_test)
    pr, rc = prec_rec(test.label.to_numpy(), p_test, thr)
    rows.append({"model": name, "threshold": round(thr, 3), "test_precision": round(pr, 3), "test_recall": round(rc, 3)})
pd.DataFrame(rows)"""),

md("""### گام ۷: قانون promote (از قبل نوشته شده)
- bootstrap جفتی روی تفاوت recall؛ هر دو مدل روی همان نمونه‌ی resample.
- شرط: precision حداقل `0.97` و حد پایین بازه > `-0.01` و میانگین بهبود مثبت.
- نتیجه‌ی نامطلوب (promote نشدن) هم نتیجه‌ی معتبر است."""),
code("""y = test.label.to_numpy()
rng = np.random.default_rng(common.SEED)
diffs = []
for _ in range(2000):
    idx = rng.integers(0, len(y), len(y))  # same resample for both models = paired
    yb = y[idx]
    if yb.sum() == 0:
        continue
    (_, rc_c), (_, rc_n) = (prec_rec(yb, scores[n][1][idx], scores[n][0]) for n in ("champion", "challenger"))
    diffs.append(rc_n - rc_c)
lo, hi = np.percentile(diffs, [2.5, 97.5])
pr_n, _ = prec_rec(y, scores["challenger"][1], scores["challenger"][0])
print(f"recall diff (challenger - champion): mean={np.mean(diffs):+.3f}  95% CI=[{lo:+.3f}, {hi:+.3f}]")
promote_ok = pr_n >= 0.97 and lo > -0.01 and np.mean(diffs) > 0
print("promote challenger?", promote_ok)"""),

md("""### گام ۸: registry با قفل خوش‌بینانه
- `expected_current`: اگر کس دیگری وسط کار promote کرده باشد، رد می‌شود.
- نوشتن atomic (فایل موقت + `os.replace`).
- rollback را قبل از نیازش تمرین کن."""),
code("""REG = models_dir / "registry.json"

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
print("registry current:", read_registry()["current"])"""),

md("""### گام ۹: conflict و rollback
- promote با نسخه‌ی کهنه باید رد شود.
- مدل دیگر را به‌زور promote می‌کنیم و برمی‌گردانیم."""),
code("""try:
    promote("challenger", 0.5, expected_current="stale-version")
except RuntimeError as e:
    print("stale promote refused:", e)
before = read_registry()["current"]
other = "challenger" if before == "champion" else "champion"
promote(other, scores[other][0], expected_current=before)
print("forced promote, current:", read_registry()["current"])
rollback(expected_current=other)
print("after rollback current:", read_registry()["current"])"""),

md("""### گام ۱۰: shadow deployment
- champion جواب می‌دهد؛ challenger فقط لاگ می‌شود و هرگز مسیر اصلی را خراب نمی‌کند (`try/except`).
- «ترافیک زنده» = shard اعتبارسنجی که پیام‌به‌پیام پخش می‌شود."""),
code("""champion = joblib.load(models_dir / "champion.joblib")
challenger = joblib.load(models_dir / "challenger.joblib")
thr = {name: scores[name][0] for name in ("champion", "challenger")}  # each model's own val threshold

traffic = lib.load_split(folder, "val")
log = []  # in production: an append-only table, written AFTER the response is sent
for text, label in zip(traffic.text, traffic.label):
    answer = champion.predict_proba([text])[0, 1] >= thr["champion"]   # the only thing the user sees
    try:                                                              # shadow path must never break the main path
        shadow, ok = bool(challenger.predict_proba([text])[0, 1] >= thr["challenger"]), True
    except Exception:
        shadow, ok = False, False                                     # `ok` marks "no shadow answer"
    log.append((bool(answer), shadow, ok, int(label)))
failures = sum(1 for r in log if not r[2])
log = [r for r in log if r[2]]  # compare only messages where the challenger answered
print("messages logged:", len(log), "| shadow failures:", failures)"""),

md("""### گام ۱۱: فقط اختلاف‌ها را نگاه کن
- وقتی برچسب‌ها رسیدند، فقط پیام‌هایی که دو مدل نظر متفاوت دادند مهم‌اند.
- روی آن‌ها چه کسی درست می‌گفت؟"""),
code("""ans = np.array([r[0] for r in log], dtype=bool); sh = np.array([r[1] for r in log], dtype=bool); yy = np.array([r[3] for r in log])
d = ans != sh
print("disagreement rate: %.3f" % d.mean())
print("champion-only spam flags:", int((ans & ~sh).sum()), "| challenger-only flags:", int((~ans & sh).sum()))
print("on disagreements -> champion correct:", int((ans[d] == yy[d]).sum()),
      "| challenger correct:", int((sh[d] == yy[d]).sum()), "| of", int(d.sum()))"""),

md("""🎯 **خودت امتحان کن**
- آستانه‌ی minimum precision را از `0.98` به `0.95` بیاور. recall و تصمیم promote چه می‌شود؟"""),
code("""# TODO: call pick_threshold(val.label.to_numpy(), champion.predict_proba(val.text)[:, 1], min_precision=0.95)
# and compare with the value used above"""),

md("""### جمع‌بندی
- داده را immutable و با manifest/checksum نسخه‌بندی کن؛ test منجمد بماند.
- قبل از دیدن نتیجه قانون promote را بنویس؛ promote نشدن هم نتیجه‌ی معتبر است.
- shadow و rollback بدون ریسک برای کاربر؛ **قسمت بعد:** drift، حریم خصوصی و export.

[قسمت بعد: drift، حریم خصوصی و export](""" + NEXT + ")"),
]

build("notebooks/27-versioning-and-promotion.ipynb", number="27", title="نسخه‌بندی داده، champion/challenger و shadow",
      chapter="فصل 9، بخش‌های ۱ تا ۴|09-model-lifecycle.html",
      goals=["نسخه‌بندی داده با shard و manifest", "مقایسه‌ی champion و challenger و قانون promote", "registry، rollback و shadow"],
      packages=[], datasets=["sms-spam"], cells=cells)

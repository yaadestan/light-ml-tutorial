import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
from nbkit import build, md, code

NEXT = "https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/29-capstone-review-router.ipynb"

cells = [
md("""### گام ۰: آماده‌سازی
- این قسمت ادامه‌ی قسمت قبل است؛ داده‌ی v1 و مدل champion را اینجا دوباره می‌سازیم تا نوت‌بوک مستقل باشد.
- اگر قبلاً قسمت ۲۷ را اجرا کرده‌ای، همان فایل‌ها بازنویسی می‌شوند (نتیجه یکسان است)."""),
code("""import shutil
import joblib
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
import ch09_lib as lib
import common

df = lib.load_sms()
folder = common.out_dir() / "ch09" / "dataset_v1"
if folder.exists():
    for p in folder.glob("*"):
        p.chmod(0o666)
    shutil.rmtree(folder)
shards = lib.write_shards(df.iloc[:4000], folder, shard_size=1000)
names = [s["file"] for s in shards]
lib.write_manifest(folder, shards, {"train": names[:2], "val": names[2:3], "test": names[3:]}, version="v1")
train, val, test = (lib.load_split(folder, s) for s in ("train", "val", "test"))

model = make_pipeline(TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True),
                      LogisticRegression(C=10, max_iter=1000)).fit(train.text, train.label)
# the champion's operating threshold (lowest threshold with val precision >= 0.98), as in notebook 27
from sklearn.metrics import precision_recall_curve
prec, _, thr_all = precision_recall_curve(val.label, model.predict_proba(val.text)[:, 1])
THR = float(thr_all[np.where(prec[:-1] >= 0.98)[0][0]])
print("champion ready | train/val/test:", len(train), len(val), len(test), "| threshold: %.3f" % THR)"""),

md("""### گام ۱: drift یعنی چه؟
- شکل را ببین: توزیع مرجع، توزیع تازه، سهم هر bin (PSI) و بیشترین فاصله‌ی نمودار تجمعی (KS)."""),
code("""from IPython.display import Image, display
display(Image(filename=str(ROOT / "figures" / "ch09_drift.png")))"""),

md("""### گام ۲: دو سیگنال ارزان
- طول پیام و امتیاز مدل را بین مرجع و داده‌ی تازه مقایسه می‌کنیم.
- مرجع امتیاز = val (مدل train را بیش‌ازحد مطمئن می‌بیند).
- قاعده‌ی PSI: زیر `0.1` پایدار، `0.1` تا `0.25` مراقب باش، بالای `0.25` بررسی کن."""),
code("""from scipy.stats import ks_2samp

def report(name, ref, cur):
    stat, p = ks_2samp(ref, cur)
    return {"comparison": name, "PSI": round(lib.psi(ref, cur), 3), "KS": round(stat, 3), "p": float(f"{p:.3g}")}

len_tr, len_va, len_te = (d.text.str.len().to_numpy() for d in (train, val, test))
sc_tr, sc_va, sc_te = (model.predict_proba(d.text)[:, 1] for d in (train, val, test))
pd.DataFrame([report("length train vs val", len_tr, len_va),
              report("length train vs test", len_tr, len_te),
              report("score val vs test", sc_va, sc_te)])"""),

md("""### گام ۳: حادثه‌ی شبیه‌سازی‌شده
- یک کمپین اسپم سهم spam را از حدود ۱۳٪ به ۳۰٪ می‌رساند.
- PSI و KS باید بالا بروند."""),
code("""spam, ham = test[test.label == 1], test[test.label == 0]
campaign = np.concatenate([spam.text.sample(300, replace=True, random_state=1),
                           ham.text.sample(700, replace=True, random_state=1)])
sc_camp = model.predict_proba(campaign)[:, 1]
pd.DataFrame([report("score val vs campaign", sc_va, sc_camp)])"""),

md("""### گام ۴: ADWIN روی جریان پیش‌بینی‌ها
- کمپین از پیام شماره‌ی ۲۰۰۰ شروع می‌شود؛ ADWIN کِی هشدار می‌دهد؟
- تأخیر تشخیص طبیعی است."""),
code("""from river import drift
stream = np.concatenate([(model.predict_proba(test.text.sample(2000, replace=True, random_state=2))[:, 1] >= THR),
                         (sc_camp >= THR)]).astype(float)
adwin = drift.ADWIN(delta=0.002)
for i, x in enumerate(stream):
    adwin.update(x)
    if adwin.drift_detected:
        print(f"ADWIN drift at message {i} (campaign starts at 2000)")
        break
else:
    print("ADWIN: no drift detected")"""),

md("""### گام ۵: یادگیری آنلاین با river
- پیام‌به‌پیام: اول پیش‌بینی، بعد یادگیری (prequential).
- در آخر روی test منجمد می‌سنجیم."""),
code("""from river import compose, feature_extraction, linear_model, metrics
online = compose.Pipeline(feature_extraction.BagOfWords(ngram_range=(1, 2)), linear_model.LogisticRegression())
acc, rec = metrics.Accuracy(), metrics.Recall()
for text, y in zip(train.text, train.label):  # test-then-train
    p = online.predict_one(text)
    if p is not None:
        acc.update(bool(y), bool(p)); rec.update(bool(y), bool(p))
    online.learn_one(text, bool(y))
print("river prequential on train stream:", acc, rec)
ok = [online.predict_one(t) == bool(y) for t, y in zip(test.text, test.label)]
print("river accuracy on frozen test: %.3f" % np.mean(ok))"""),

md("""🎯 **خودت امتحان کن**
- تعداد bin را روی ۵ و ۲۰ بگذار. PSI چقدر عوض می‌شود؟ (پاسخ کتاب: `0.124` و `0.238` در برابر `0.209`)"""),
code("""# TODO: for bins in (5, 10, 20): print(bins, lib.psi(sc_va, sc_camp, bins=bins))
"""),

md("""### گام ۶: حریم خصوصی: ماسک PII
- قبل از ذخیره یا آموزش، ایمیل، URL، تلفن و عددهای بلند را ماسک کن.
- ترتیب regexها مهم است."""),
code("""import re
from collections import defaultdict

PII = [
    (re.compile(r"[\\w.+-]+@[\\w-]+\\.[\\w.]+"), "<EMAIL>"),
    (re.compile(r"(?:https?://|www\\.)\\S+", re.I), "<URL>"),
    # 9+ digits, separators allowed; the look-arounds stop it from eating part of a longer token (dates stay)
    (re.compile(r"(?<![\\w-])\\+?\\d(?:[ ().-]?\\d){8,}(?![\\w-])"), "<PHONE>"),
    (re.compile(r"\\b\\d{4,}\\b"), "<NUM>"),                 # other long numbers (ids, codes)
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
    print(repr(t), "->", repr(mask(t)))"""),

md("""### گام ۷: k-anonymity برای لغت‌نامه‌ی ارسالی
- توکن را فقط وقتی نگه دار که حداقل `k` کاربر **متفاوت** آن را به کار برده باشند.
- شناسه‌ی کاربر اینجا ساختگی است (داده فرستنده ندارد).
- هرچه `k` بزرگ‌تر، حریم بهتر و پوشش کمتر."""),
code("""dfm = lib.load_sms()
dfm["text"] = dfm.text.map(mask)
rng = np.random.default_rng(common.SEED)
dfm["user"] = rng.integers(0, 300, len(dfm))  # SYNTHETIC user ids

token_rx = re.compile(r"[a-z0-9<>]+")
users_of = defaultdict(set)
for text, user in zip(dfm.text.str.lower(), dfm.user):
    for tok in set(token_rx.findall(text)):
        users_of[tok].add(user)

rows = []
for k in (1, 5, 10, 20):
    kept = [t for t, u in users_of.items() if len(u) >= k]
    rows.append({"k": k, "tokens_kept": len(kept), "share": f"{len(kept) / len(users_of):.1%}"})
print("distinct tokens:", len(users_of))
print("single-user tokens (would be dropped):", sorted(t for t, u in users_of.items() if len(u) == 1)[:8])
pd.DataFrame(rows)"""),

md("""### گام ۸: مدلی که حمل‌کردنش آسان باشد
- tokenizer ساده (`[a-z0-9]+`)، n-gram یک تا دو، tf-idf، رگرسیون لجستیک.
- هر چیزی که scorer لازم دارد در یک JSON می‌رود، نه بیشتر."""),
code("""import json, time, unicodedata
from sklearn.metrics import average_precision_score

# Shared pre-processing for sklearn, TS and ONNX: NFKD, then drop combining marks.
# Needed because ONNX lowercases per code point and does not turn the dotted capital I (U+0130) into 'i'.
def prep(text: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFKD", text) if not unicodedata.category(c).startswith("M"))

SUBLINEAR = False  # True shows the ONNX mismatch discussed in the chapter
fit = pd.concat([train, val], ignore_index=True)
vec = TfidfVectorizer(token_pattern=r"[a-z0-9]+", ngram_range=(1, 2), min_df=3, sublinear_tf=SUBLINEAR)
clf = LogisticRegression(C=10, max_iter=1000)
pipe = make_pipeline(vec, clf).fit(fit.text.map(prep), fit.label)
p_test = pipe.predict_proba(test.text.map(prep))[:, 1]
print("vocabulary size:", len(vec.vocabulary_), "| test average precision: %.3f" % average_precision_score(test.label, p_test))

artifact = {
    "version": "sms-tfidf-lr-1", "tokenPattern": "[a-z0-9]+", "ngramRange": [1, 2], "sublinearTf": SUBLINEAR,
    "vocab": {term: int(i) for term, i in vec.vocabulary_.items()},
    "idf": [float(x) for x in vec.idf_], "coef": [float(x) for x in clf.coef_[0]],
    "intercept": float(clf.intercept_[0]), "preprocess": "NFKD, then drop combining marks (category M)", "threshold": 0.5,
}
out = common.out_dir() / "ch09"
(out / "sms_model.json").write_text(json.dumps(artifact), encoding="utf-8")
print("sms_model.json size: %.1f KB" % ((out / "sms_model.json").stat().st_size / 1024))
print({k: (v if k not in ("vocab", "idf", "coef") else f"... {len(v)} items") for k, v in artifact.items()})"""),

md("""### گام ۹: golden sample
- ورودی‌ها + احتمالی که Python داد؛ تست سرویس TypeScript باید همین را بازتولید کند.
- لبه‌ها (رشته‌ی خالی، emoji، حروف غیر ASCII) را حتماً بگذار.
- **نکته:** اجرای Node/TypeScript در Colab ممکن نیست؛ کد `ch09_score.ts` در ریپو هست و در ویدیو جدا نشان داده می‌شود."""),
code("""edge = ["", "   ", "FREE entry!!! Call 08001234567 NOW", "café İstanbul \\U0001F600 win cash", "URGENT! you have won 1000"]
texts = edge + list(test.text.head(300))
golden = [{"text": t, "p": float(p)} for t, p in zip(texts, pipe.predict_proba([prep(t) for t in texts])[:, 1])]
(out / "sms_golden.json").write_text(json.dumps(golden), encoding="utf-8")
print("golden samples:", len(golden))
pd.DataFrame(golden[:5])"""),

md("""### گام ۱۰: خروجی ONNX و مقایسه با scikit-learn
- ONNX برای زبان‌های دیگر؛ اینجا با `onnxruntime` در Python بررسی می‌کنیم (معادل Node).
- اختلاف بیشینه باید در حد خطای اعشاری باشد."""),
code("""import onnxruntime as ort
from skl2onnx import to_onnx

onx = to_onnx(pipe, np.array(["hello world"]), options={id(clf): {"zipmap": False}}, target_opset=17)
(out / "sms_model.onnx").write_bytes(onx.SerializeToString())
print("sms_model.onnx size: %.1f KB" % ((out / "sms_model.onnx").stat().st_size / 1024))
sess = ort.InferenceSession(str(out / "sms_model.onnx"), providers=["CPUExecutionProvider"])
inp = sess.get_inputs()[0]
print("onnx input:", inp.name, inp.shape, inp.type, "| outputs:", [o.name for o in sess.get_outputs()])
# ALL golden samples, edge cases included (empty text, emoji, dotted capital I): never a convenient subset
labels, probs = sess.run(None, {inp.name: np.array([prep(t) for t in texts])})
p_skl = np.array([g["p"] for g in golden])
worst = np.abs(probs[:, 1] - p_skl).max()
print("max |onnx - sklearn| on all %d golden samples: %.2e" % (len(golden), worst))
assert worst < 1e-5, "ONNX and sklearn disagree"  # fail loudly"""),

md("""### گام ۱۱: سرعت یک پیام
- سرویس معمولاً پیام‌به‌پیام جواب می‌دهد، نه batch.
- زمان‌ها به ماشین بستگی دارند؛ نسبت‌ها مهم‌اند."""),
code("""t0 = time.perf_counter()
for t in test.text.head(300):
    pipe.predict_proba([prep(t)])
t1 = time.perf_counter()
for t in test.text.head(300):
    sess.run(None, {inp.name: np.array([prep(t)])})
t2 = time.perf_counter()
print("per message: sklearn %.2f ms | onnxruntime %.2f ms" % ((t1 - t0) / 300 * 1e3, (t2 - t1) / 300 * 1e3))"""),

md("""🎯 **خودت امتحان کن**
- `k` را روی ۵، ۱۰ و ۵۰ بگذار و ببین چه سهمی از *کل رخدادهای توکن* پوشش داده می‌شود (تمرین ۲ فصل).
- `SUBLINEAR = True` را امتحان کن و اختلاف ONNX را ببین."""),
code("""# TODO: count token occurrences (not just distinct tokens) and compute the covered share for k in (5, 10, 50)
"""),

md("""### جمع‌بندی
- drift را با PSI/KS روی سیگنال‌های ارزان و ADWIN روی جریان بسنج؛ آستانه‌ها را از قبل بنویس.
- PII را قبل از ذخیره ماسک کن و برای لغت‌نامه‌های ارسالی k-anonymity بگذار.
- export (JSON/ONNX) همیشه با golden test؛ **قسمت بعد:** پروژه‌ی capstone.

[قسمت بعد: capstone، مسیریاب نظرها](""" + NEXT + ")"),
]

build("notebooks/28-drift-privacy-export.ipynb", number="28", title="drift، حریم خصوصی و export مدل",
      chapter="فصل 9، بخش‌های ۵ تا ۷|09-model-lifecycle.html",
      goals=["سنجش drift با PSI، KS و ADWIN", "ماسک PII و k-anonymity", "export به JSON و ONNX با golden test"],
      packages=["river", "skl2onnx", "onnxruntime"], datasets=["sms-spam"], cells=cells)

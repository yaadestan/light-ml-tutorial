import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
from nbkit import build, md, code

cells = [
md("""
### آماده‌سازی (prepare)
- به `split_sample.parquet` نیاز داریم؛ اگر نیست، قسمت‌های قبلی خودکار اجرا می‌شوند.
- سرویس TypeScript را در Colab اجرا نمی‌کنیم (kernel پایتون است)؛ فقط آنچه export می‌شود را می‌سازیم و می‌خوانیم.
"""),
code("""
# PREPARE: rebuild earlier project outputs only if they are missing (fresh runtime)
sys.path.insert(0, str(ROOT / "code" / "project"))
import gzip, json, time
import joblib
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from sklearn.linear_model import LogisticRegression
from sklearn.utils import murmurhash3_32
import plib

def ensure(artifact, *scripts):
    if not (plib.OUT / artifact).exists():
        for s in scripts:
            r = subprocess.run([sys.executable, str(ROOT / "code" / "project" / s)], capture_output=True, text=True, encoding="utf-8")
            print(s, "->", "ok" if r.returncode == 0 else r.stderr[-800:])
            r.check_returncode()
    print(artifact, "ready")

ensure("split_sample.parquet", "p00_prepare.py", "p01_clean.py", "p03_split_baselines.py")
sp = pd.read_parquet(plib.OUT / "split_sample.parquet")
tr, va, te = (sp[sp.split == k] for k in ("train", "val", "test"))
va, te = va[va.rating != 6], te[te.rating != 6]
Xtr, Xva, Xte = (plib.featurize(d.norm) for d in (tr, va, te))
yv, yt = va.y.to_numpy(), te.y.to_numpy()
"""),
md("""
### قدم ۱: champion و threshold
- مدل را آموزش می‌دهیم و threshold با کمترین هزینه‌ی validation را برمی‌داریم (هزینه‌های ۱ و ۸ از قسمت ۴).
- هدف: مدلی کوچک که یک سرویس TypeScript بدون Python اجرا کند.
"""),
code("""
C_FP, C_FN = 1.0, 8.0
cost = lambda y, flag: float(C_FP * ((flag == 1) & (y == 0)).sum() + C_FN * ((flag == 0) & (y == 1)).sum()) / len(y) * 1000

model = LogisticRegression(C=4, max_iter=300).fit(Xtr, tr.y)
grid = np.linspace(0.02, 0.98, 97)
pv = model.predict_proba(Xva)[:, 1]
tau = float(grid[int(np.argmin([cost(yv, (pv >= t).astype(int)) for t in grid]))])   # cost-optimal on validation
print(f"champion trained on {len(tr)} rows; decision threshold (lowest validation cost): {tau:.2f}")

w, b = model.coef_[0], float(model.intercept_[0])
joblib.dump(model, plib.OUT / "model_sklearn.joblib")
print(f"weights: {len(w)} slots, {int((w != 0).sum())} non-zero | scikit-learn pickle {(plib.OUT / 'model_sklearn.joblib').stat().st_size / 1e6:.2f} MB")

def decisions(Xm, W, bias):
    p = 1 / (1 + np.exp(-(Xm @ W + bias)))
    return p, (p >= tau).astype(int)

p_full, d_full = decisions(Xte, w, b)
print(f"full model on test: cost/1000 {cost(yt, d_full):.1f}, F1 {plib.prf(yt, d_full)[2]:.3f}")
"""),
md("""
### قدم ۲: هرس وزن‌های ناچیز
- بزرگ‌ترین هرسی را می‌خواهیم که هزینه‌ی **validation** را بیش از ۰٫۵٪ بالا نبرد.
- جدول: چند وزن می‌ماند و هزینه چقدر است.
"""),
code("""
base_val = cost(yv, decisions(Xva, w, b)[1])
chosen, rows = 0.0, []
for min_abs in (0.0, 0.02, 0.05, 0.1, 0.2, 0.3, 0.5):
    keep = np.abs(w) > min_abs
    c = cost(yv, decisions(Xva, np.where(keep, w, 0.0), b)[1])
    rows.append((min_abs, int(keep.sum()), c))
    if c <= base_val * 1.005:
        chosen = min_abs
prune = pd.DataFrame(rows, columns=["|w| >", "kept weights", "validation cost/1000"])
display(prune.round(2))
print(f"full model validation cost/1000: {base_val:.1f}; chosen prune threshold: {chosen}")
fig, ax = plt.subplots(figsize=(6, 3)); ax.semilogy(prune["|w| >"], prune["kept weights"], "o-"); ax.set_xlabel("prune threshold |w|"); ax.set_ylabel("kept weights"); plt.tight_layout(); plt.show()
"""),
md("""
### قدم ۳: کوانتیزه به int8
- وزن‌های باقی‌مانده را به عدد صحیح ‌[-۱۲۷, ۱۲۷] با یک scale تبدیل می‌کنیم.
- بررسی: تصمیم‌ها چقدر عوض شدند و بیشترین اختلاف احتمال چقدر است.
"""),
code("""
keep = np.abs(w) > chosen
index = np.flatnonzero(keep)
scale = float(np.abs(w[index]).max() / 127)
q = np.round(w[index] / scale).astype(int)                 # int8 range [-127, 127]
w_q = np.zeros_like(w)
w_q[index] = q * scale
p_q, d_q = decisions(Xte, w_q, b)
print(f"chosen prune threshold {chosen}: {len(index)} weights kept; int8 scale {scale:.5f}")
print(f"after prune + int8 on test: cost/1000 {cost(yt, d_q):.1f} (full {cost(yt, d_full):.1f}), "
      f"decisions that changed {np.mean(d_q != d_full):.4f}, max |p - p_full| {np.abs(p_q - p_full).max():.4f}")
"""),
md("""
### قدم ۴: نوشتن artifact (`model.json`)
- فقط ایندکس‌ها، وزن‌های int8، scale، intercept و threshold؛ بدون pickle و بدون وابستگی به Python.
- اندازه‌ی فایل و نسخه‌ی gzip.
"""),
code("""
artifact = {"name": "review-triage", "version": "1.0.0", "features": "v1", "nFeatures": plib.N_FEATURES,
            "intercept": b, "scale": scale, "index": index.tolist(), "q": q.tolist(), "threshold": tau,
            "trainedOn": f"{tr.ts.min():%Y-%m-%d}..{tr.ts.max():%Y-%m-%d}", "trainRows": int(len(tr))}
path = plib.OUT / "model.json"
path.write_text(json.dumps(artifact, separators=(",", ":")), encoding="utf-8")
print(f"model.json: {path.stat().st_size / 1e3:.0f} KB | gzip: {len(gzip.compress(path.read_bytes())) / 1e3:.0f} KB")
print({k: v for k, v in artifact.items() if k not in ("index", "q")})
"""),
md("""
### قدم ۵: scorer پایتونیِ فقط-JSON
- این تابع مرجعِ «دوقلوی TypeScript» است: فقط `model.json` را می‌خواند.
- هر ورودی عجیب باید همان احتمال را بدهد؛ پس golden samples می‌سازیم.
"""),
code("""
art = json.loads(path.read_text(encoding="utf-8"))
dense = np.zeros(art["nFeatures"])
dense[art["index"]] = np.array(art["q"]) * art["scale"]
hasher = plib.make_hasher()

def score(texts):
    z = hasher.transform([plib.prepare(t) for t in texts]) @ dense + art["intercept"]
    return 1 / (1 + np.exp(-z))

p_ref = score(te.text.tolist())
print(f"JSON-only scorer vs in-memory pruned+int8 model on {len(te)} test rows: max |diff| = {np.abs(p_ref - p_q).max():.2e}")
"""),
md("""
### قدم ۶: golden samples و hash vectorها
- ورودی‌های سخت (خالی، ایموجی، لاتین، طولانی) + ۳۰۰ نظر واقعی با احتمال محاسبه‌شده‌ی پایتون.
- hash‌های murmur3 که TypeScript باید **دقیقاً** تکرار کند.
"""),
code("""
tricky = ["غذا عالی بود، ممنون!", "غذا سرد بود و دیر رسید", "كيفيت بد بود ۱۲۳", "می\\u200cخواستم بگم  افتضاح بود", "", "   ", "!!!",
          "عالییییییی", "good food, bad delivery", "سرد😡😡", "İstanbul kebab", "ab" * 400, "خیلی بد " * 80, "٠١٢٣ ۴۵۶۷ 89", "ي" * 5]
golden_texts = tricky + te.text.sample(300, random_state=plib.SEED).tolist()
golden = [{"text": t, "p": float(p)} for t, p in zip(golden_texts, score(golden_texts))]
hash_inputs = ["", "a", "hello", "c: ک", "w:عالی", "w:خیلی بد", "c:ال", "تست ۱۲۳", "x" * 37]
hashes = [{"s": s_, "h": int(murmurhash3_32(s_, seed=0, positive=False))} for s_ in hash_inputs]
(plib.OUT / "golden.json").write_text(json.dumps({"samples": golden, "hashes": hashes}, ensure_ascii=False), encoding="utf-8")
print(f"golden.json: {len(golden)} samples, {len(hashes)} hash vectors")
pd.DataFrame(hashes).head(5)
"""),
md("""
### سرعت و حافظه
- تأخیر یک نظر در پایتون: scikit-learn در برابر scorer فقط-JSON (فقط مرتبه‌ی بزرگی؛ به ماشین بستگی دارد).
"""),
code("""
sample = te.text.sample(500, random_state=plib.SEED).tolist()
t0 = time.perf_counter()
for t in sample:
    model.predict_proba(hasher.transform([plib.prepare(t)]))
t_sk = (time.perf_counter() - t0) / len(sample) * 1000
t0 = time.perf_counter()
for t in sample:
    score([t])
t_js = (time.perf_counter() - t0) / len(sample) * 1000
print(f"single-comment latency in Python: scikit-learn {t_sk:.2f} ms | JSON scorer {t_js:.2f} ms")
"""),
md("""
### سرویس TypeScript (فقط توضیح)
- پوشه‌ی `code/project/service` شامل `router.ts`، `server.ts`، تست و benchmark است و در Colab اجرا نمی‌شود (kernel پایتون است).
- سرویس فقط `model.json` را می‌خواند، همین prepare/hash/score را با MurmurHash3 دوباره می‌نویسد و با `golden.json` تست می‌شود.
- فایل‌ها را ببین (کد کامل در فصل): در اینجا فقط لیستشان را نشان می‌دهیم.
"""),
code("""
svc = ROOT / "code" / "project" / "service"
for f in sorted(svc.iterdir()):
    print(f"{f.name:16s} {f.stat().st_size:6d} bytes")
print("\\nartifacts exported for the service:")
for n in ("model.json", "golden.json"):
    print(f"  {n:12s} {(plib.OUT / n).stat().st_size / 1e3:8.0f} KB")
print("\\nfirst lines of router.ts:\\n" + "\\n".join((svc / "router.ts").read_text(encoding="utf-8").splitlines()[:15]))
"""),
md("""
### 🎯 خودت امتحان کن
هرس را سخت‌تر کن (`0.5` و `1.0`): چند وزن می‌ماند و F1 روی test چه می‌شود؟
"""),
code("""
# TODO: for min_abs in (0.5, 1.0): keep = np.abs(w) > min_abs; score test with decisions(Xte, np.where(keep, w, 0.0), b)
# and print kept weights, plib.prf(yt, d)[2] and the flagged share d.mean()
"""),
md("""
### جمع‌بندی
- مدل خطی هرس‌شده و int8 به چند ده کیلوبایت JSON می‌رسد و تصمیم‌ها تقریباً عوض نمی‌شوند.
- یک scorer مرجع پایتونی + golden samples تضمین می‌کند سرویس TypeScript همان عدد را بدهد.
- هرس را روی validation انتخاب کن، نه test.

[قسمت بعد: promotion و مانیتورینگ (Colab)](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/p7-promotion-and-monitoring.ipynb)
"""),
]
build("notebooks/p6-package-and-serve.ipynb", number="P6", title="پروژه‌ی واقعی: کوچک‌کردن مدل و آماده‌سازی برای سرویس",
      chapter="چالش ۶: بسته‌بندی و سرویس|project/06-package-and-serve.html",
      goals=["مدل را هرس و کوانتیزه کنیم", "artifact بدون Python (JSON) بسازیم", "با golden samples درستی دوقلوی TypeScript را تضمین کنیم"],
      packages=[], datasets=["snappfood-comments"], cells=cells)

import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
from nbkit import build, md, code

cells = [
md("""
### آماده‌سازی (prepare)
- به `model.json` قسمت ۶ نیاز داریم؛ اگر نیستند، قسمت‌های قبلی خودکار اجرا می‌شوند (چند دقیقه).
"""),
code("""
# PREPARE: rebuild earlier project outputs only if they are missing (fresh runtime)
sys.path.insert(0, str(ROOT / "code" / "project"))
import json, os
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from sklearn.linear_model import LogisticRegression
import plib
from served import ServedModel

def ensure(artifact, *scripts):
    if not (plib.OUT / artifact).exists():
        for s in scripts:
            r = subprocess.run([sys.executable, str(ROOT / "code" / "project" / s)], capture_output=True, text=True, encoding="utf-8")
            print(s, "->", "ok" if r.returncode == 0 else r.stderr[-800:])
            r.check_returncode()
    print(artifact, "ready")

ensure("model.json", "p00_prepare.py", "p01_clean.py", "p03_split_baselines.py", "p06_package.py")
sp = pd.read_parquet(plib.OUT / "split_sample.parquet")
tr, va, te = (sp[sp.split == k] for k in ("train", "val", "test"))
champion = ServedModel()          # the champion is what the service really runs: pruned int8 weights read from model.json
tau = champion.threshold
print("threshold from the exported artifact:", tau)
"""),
md("""
### بخش اول: champion در برابر challenger
- champion = مدلی که سرویس واقعاً اجرا می‌کند (`model.json`: هرس‌شده و int8، آموزش ۲۰۲۰–۲۰۲۲)؛ challenger = همان دستور با یک سال داده‌ی بیشتر، هنوز با وزن‌های کامل (بسته‌بندی نشده).
- مدلی که سرویس می‌دهد calibrate نشده است؛ `p` یک امتیاز است و threshold از هزینه روی validation آمده (چالش ۴).
- هر دو با **همان threshold** سنجیده می‌شوند تا فقط داده فرق کند.
"""),
code("""
va_, te_ = va[va.rating != 6], te[te.rating != 6].reset_index(drop=True)
tr_new = pd.concat([tr, va_])          # challenger = same recipe + one more year of data
Xte = plib.featurize(te_.norm)
challenger = LogisticRegression(C=4, max_iter=300).fit(plib.featurize(tr_new.norm), tr_new.y)
print(f"champion: trained on {len(tr)} rows (2020-2022) | challenger: {len(tr_new)} rows (2020-2023) | same threshold {tau:.2f}")

y = te_.y.to_numpy()
fc = (champion.predict_proba(Xte)[:, 1] >= tau).astype(int)
fh = (challenger.predict_proba(Xte)[:, 1] >= tau).astype(int)
C_FP, C_FN = 1.0, 8.0
loss = lambda flag: C_FP * ((flag == 1) & (y == 0)) + C_FN * ((flag == 0) & (y == 1))    # cost of each row
"""),
md("""
### ۱) نمای shadow
- هر دو مدل همان جریان را امتیاز می‌دهند؛ فقط تصمیم champion اعمال می‌شود.
- روی نظرهایی که دو مدل اختلاف دارند، کدام بیشتر درست می‌گوید؟
"""),
code("""
dis = fc != fh
print(f"shadow: {len(te_)} comments, the two models disagree on {dis.sum()} ({dis.mean():.2%})")
print(f"on the disagreements the champion is right {np.mean(fc[dis] == y[dis]):.3f} of the time, the challenger {np.mean(fh[dis] == y[dis]):.3f}")
"""),
md("""
### ۲) bootstrap جفت‌شده
- ردیف‌ها یک‌بار بازنمونه‌گیری می‌شوند و **برای هر دو مدل** استفاده می‌شوند (paired).
- بازه‌ی ۹۵٪ تفاوت هزینه و recall را ببین؛ صفر داخل بازه است یا نه؟
"""),
code("""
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
print(f"cost per 1000 comments: champion {loss(fc).mean() * 1000:.1f}, challenger {loss(fh).mean() * 1000:.1f}")
print(f"paired bootstrap of (challenger - champion): cost {d_cost.mean() * 1000:+.2f}, 95% interval [{lo:+.2f}, {hi:+.2f}]")
print(f"recall difference {np.mean(diffs_rec):+.4f}, 95% interval [{rlo:+.4f}, {rhi:+.4f}]")
print(f"champion F1 {plib.prf(y, fc)[2]:.3f} | challenger F1 {plib.prf(y, fh)[2]:.3f}")
plt.figure(figsize=(6, 3)); plt.hist(diffs_cost, bins=40); plt.axvline(0, color="k", ls="--")
plt.xlabel("cost difference per 1000 (challenger - champion)"); plt.title("Paired bootstrap"); plt.tight_layout(); plt.show()
"""),
md("""
### ۳) قاعده‌ی promotion — قبل از دیدن نتیجه نوشته شده
- «کل بازه‌ی هزینه زیر صفر باشد و recall بیش از ۰٫۰۱ نیفتد.»
- اگر شواهد روشن نیست، champion می‌ماند؛ مدل جدید بودن دلیل نیست.
"""),
code("""
promote = hi < 0 and rlo > -0.01
print("rule: promote only if the whole cost interval is below 0 and recall does not drop by more than 0.01")
print("decision:", "PROMOTE the challenger" if promote else "KEEP the champion (no clear gain)")
"""),
md("""
### ۴) registry با compare-and-set و rollback
- `promote` فقط وقتی موفق است که صدازننده revision فعلی را دیده باشد (جلوی lost update).
- نوشتن اتمی با `os.replace`؛ دو اپراتور هم‌زمان: اولی برنده، دومی خطا می‌گیرد.
"""),
code("""
class Registry:
    \"\"\"Which model version is live. `promote` only succeeds if the caller saw the current state (no lost updates).\"\"\"

    def __init__(self, path):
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
"""),
code("""
(plib.OUT / "registry.json").unlink(missing_ok=True)   # start the demo from an empty registry
reg = Registry(plib.OUT / "registry.json")
reg.promote("1.0.0", 0)
seen = reg.read()["revision"]                         # two operators both look at revision 1 ...
reg.promote("1.1.0", seen)                              # ... the first one wins
try:
    reg.promote("1.1.1", seen)                          # ... the second one is told to look again
except RuntimeError as e:
    print(f"second promote refused: {e}")
print("state after promote: ", reg.read())
reg.rollback(reg.read()["revision"])
print("state after rollback:", reg.read())
"""),
md("""
### بخش دوم: مانیتورینگ و drift شبیه‌سازی‌شده
- نظرهای واقعی به ترتیب زمان پخش می‌شوند؛ از هفته‌ی ۳۰ چهار کلمه‌ی پرتکرار با حروف لاتین نوشته می‌شوند («aali» به‌جای «عالی»).
- drift ساختگی است، ولی کد مانیتورینگ و اعدادش واقعی‌اند.
"""),
code("""
te_m = te_.sort_values("ts").reset_index(drop=True)
SHIFT = {"عالی": "aali", "خوب": "khob", "ممنون": "mamnoon", "خوشمزه": "khoshmaze"}
shift = lambda s: " ".join(SHIFT.get(w, w) for w in s.split(" "))      # whole words only, never inside a longer word
te_m["week"] = ((te_m.ts - te_m.ts.min()).dt.days // 7).astype(int)
te_m["norm_live"] = [shift(s) if w >= 30 else s for s, w in zip(te_m.norm, te_m.week)]   # what the service would see

# reference statistics, frozen at deployment time (validation year)
ref_p = champion.predict_proba(plib.featurize(va_.norm))[:, 1]
vocab = {w for s in tr.norm for w in s.split()}
ref_oov = float(np.mean([w not in vocab for s_ in va_.norm for w in s_.split()]))     # also from validation: no test data in the reference
print(f"reference: {len(va_)} validation comments, vocabulary of {len(vocab)} words, OOV rate {ref_oov:.3f}, threshold {tau:.2f}")
"""),
md("""
### مانیتور هفتگی
- ورودی‌ها (PSI امتیاز، نرخ OOV، سهم flagged) فوراً در دسترس‌اند؛ recall و F1 به برچسبِ دیررس نیاز دارند.
- ببین کدام ستون‌ها بعد از هفته‌ی ۳۰ تکان می‌خورند.
"""),
code("""
te_m["p"] = champion.predict_proba(plib.featurize(te_m.norm_live))[:, 1]
rows = []
for w, g in te_m.groupby("week"):
    if len(g) < 200:      # the last weeks of the sample are too small to judge
        continue
    toks = [t for s in g.norm_live for t in s.split()]
    flag = (g.p >= tau).astype(int)
    rows.append({"week": w, "n": len(g), "flagged": flag.mean(), "psi": plib.psi(ref_p, g.p.to_numpy()),
                 "oov": float(np.mean([t not in vocab for t in toks])), "recall": plib.prf(g.y, flag)[1],
                 "f1": plib.prf(g.y, flag)[2]})
mon = pd.DataFrame(rows)
display(mon.iloc[[0, 10, 20, 28, 29, 30, 31, 32, 35, 40]].round(3).reset_index(drop=True))
fig, ax = plt.subplots(1, 3, figsize=(12, 3))
for a, col in zip(ax, ("psi", "oov", "recall")):
    a.plot(mon.week, mon[col]); a.axvline(30, color="r", ls="--"); a.set_title(col); a.set_xlabel("week")
plt.tight_layout(); plt.show()
"""),
md("""
### قاعده‌ی هشدار
- «PSI بیش از ۰٫۱ یا OOV بیش از دو برابر سطح مرجع، دو هفته‌ی پشت‌سرهم».
- مقایسه با «یک هفته کافی است»: هشدار زودتر، ولی هشدار الکی هم می‌آید؟
"""),
code("""
bad = (mon.psi > 0.1) | (mon.oov > 2 * ref_oov)
alert = bad & bad.shift(1, fill_value=False)
print(f"reference OOV rate {ref_oov:.3f} (validation); first alert at week {int(mon[alert].week.min())} (the shift starts at week 30)")
single = bad                                                                 # variant: alert after ONE bad week
print(f"variant 'one bad week is enough': first alert at week {int(mon[single].week.min())}, "
      f"false alerts before week 30: {int(single[mon.week < 30].sum())}")
before, after = mon[mon.week < 30], mon[mon.week >= 30]
print(f"false alerts before week 30: {int(alert[mon.week < 30].sum())} | weeks flagged after: {int(alert[mon.week >= 30].sum())} of {len(after)}")
print(f"mean recall before {before.recall.mean():.3f} -> after {after.recall.mean():.3f}; mean F1 {before.f1.mean():.3f} -> {after.f1.mean():.3f}")
"""),
md("""
### تصمیم: دوباره آموزش بدهیم؟
- ۳۰٪ نظرهای قدیمی را با املای جدید بازنویسی و به train اضافه می‌کنیم.
- هم روی هفته‌های shift‌شده بهتر شود، هم روی هفته‌های بدون shift بدتر نشود.
"""),
code("""
rng = np.random.default_rng(plib.SEED)
aug = tr.copy()
pick = rng.random(len(aug)) < 0.3                                       # 30% of the old comments, rewritten the new way
aug.loc[pick, "norm"] = [shift(s) for s in aug.norm[pick]]
both = pd.concat([tr, aug[pick]])
fix = LogisticRegression(C=4, max_iter=300).fit(plib.featurize(both.norm), both.y)
late, early = te_m[te_m.week >= 30], te_m[te_m.week < 30]
rows = []
for name, m in (("champion (not retrained)", champion), ("retrained with the new spelling", fix)):
    f_late = (m.predict_proba(plib.featurize(late.norm_live))[:, 1] >= tau).astype(int)
    f_early = (m.predict_proba(plib.featurize(early.norm))[:, 1] >= tau).astype(int)
    P, R, F = plib.prf(late.y, f_late)
    rows.append((name, P, R, F, plib.prf(early.y, f_early)[2]))
pd.DataFrame(rows, columns=["model", "precision (shifted)", "recall (shifted)", "F1 (shifted)", "F1 (unshifted)"]).set_index("model").round(3)
"""),
md("""
### 🎯 خودت امتحان کن (تمرین ۱ فصل ۷)
وقتی drift نداریم، PSI یک «هفته‌ی» ۱۰۰۰ نظری از دوره‌ی test چند بار از ۰٫۱ رد می‌شود؟ (۲۰۰ هفته‌ی تصادفی بساز.)
"""),
code("""
# TODO: draw 200 random samples of 1000 test scores and count plib.psi(ref_p, sample) > 0.1
pt = champion.predict_proba(plib.featurize(te_.norm))[:, 1]
rng = np.random.default_rng(plib.SEED)
fals = 0
# for _ in range(200):
#     cur = rng.choice(pt, 1000, replace=False)
#     fals += plib.psi(ref_p, cur) > 0.1
print("false PSI alarms out of 200:", fals)
"""),
md("""
### 🎯 تمرین دوم (تمرین فکری فصل ۷)
اگر challenger به‌جای نظرهای بیشتر، روی همان داده با یک hyperparameter دیگر (`C`) آموزش دیده بود، قاعده‌ی promotion را عوض می‌کردی؟ یک `C` دیگر امتحان کن و دوباره bootstrap بزن.
"""),
code("""
# TODO: fit LogisticRegression(C=...) on `tr` only, then rerun the paired bootstrap against the champion
"""),
md("""
### جمع‌بندی
- مدل جدید فقط وقتی جایگزین شود که بازه‌ی اطمینان جفت‌شده، طبق قاعده‌ی از-قبل-نوشته، برد را نشان دهد؛ registry باید compare-and-set و rollback داشته باشد. (یادت باشد اینجا champion از فایل بسته‌بندی‌شده‌ی `int8` امتیاز گرفت و challenger هنوز با دقت کامل بود؛ در محیط واقعی قبل از ترفیع نهایی، challenger را هم بسته‌بندی کن تا مقایسه کاملاً هم‌تراز باشد.)
- مانیتورینگ بدون برچسب (PSI، OOV) هشدار می‌دهد؛ recall و F1 دیر می‌رسند.
- با این قسمت پروژه تمام شد: داده، برچسب، تقسیم، threshold، خطا، سرویس و چرخه‌ی عمر.

[بازگشت به فهرست قسمت‌ها](https://github.com/yaadestan/light-ml-tutorial/tree/main/notebooks)
"""),
]
build("notebooks/p7-promotion-and-monitoring.ipynb", number="P7", title="پروژه‌ی واقعی: promotion، rollback و مانیتورینگ",
      chapter="چالش ۷: promotion و مانیتورینگ|project/07-promotion-and-monitoring.html",
      goals=["champion و challenger را آماری مقایسه کنیم", "registry با rollback بسازیم", "drift را با مانیتورینگ هفتگی بگیریم"],
      packages=[], datasets=["snappfood-comments"], cells=cells)

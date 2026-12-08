import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
from nbkit import build, md, code

cells = [
md("""### مرحله ۰: ایمپورت‌ها
- دیتای انگلیسی SMS Spam؛ دو کلاس نامتوازن (spam حدود ۱۳٪)."""),
code("""import re, time
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
from sklearn.linear_model import LogisticRegression, SGDClassifier
from sklearn.metrics import average_precision_score, classification_report, fbeta_score, make_scorer, precision_recall_curve
from sklearn.model_selection import TunedThresholdClassifierCV, train_test_split
from sklearn.pipeline import make_pipeline
from ch02_common import SEED, hashed_features, load_sms, precision_recall_at"""),

md("""### گام ۱: نگاه به داده و دام تکراری‌ها
- پیام تکراری بین train و test نشت است و نمره را خوش‌بینانه می‌کند.
- اول dedupe، بعد split."""),
code('''df = load_sms()
print("rows:", len(df), "| spam share:", round(df.y.mean(), 3))
print("exact duplicate texts:", int(df.text.duplicated().sum()))
leaky_tr, leaky_te = train_test_split(df, test_size=0.2, stratify=df.y, random_state=SEED)
print("test rows also in train (naive split):", int(leaky_te.text.isin(leaky_tr.text).sum()), "of", len(leaky_te))

df = df.drop_duplicates("text").reset_index(drop=True)
train, test = train_test_split(df, test_size=0.2, stratify=df.y, random_state=SEED)
print("after dedupe:", len(df), "->", len(train), "train /", len(test), "test")'''),

md("""### گام ۲: چهار مدل یکسان‌نما
- SGD و LogisticRegression، هرکدام با و بدون `class_weight="balanced"`.
- precision و recall را در threshold ۰٫۵ و AP را (مستقل از threshold) نگاه کنید."""),
code('''def evaluate(name, model):
    t0 = time.perf_counter()
    model.fit(train.text, train.y)
    fit_s = time.perf_counter() - t0
    proba = model.predict_proba(test.text)[:, 1]
    p, r, n = precision_recall_at(test.y, proba, 0.5)
    return model, {"model": name, "precision": p, "recall": r, "flagged": n,
                   "AP": average_precision_score(test.y, proba), "fit_s": fit_s}

cfg = [("SGD log_loss", SGDClassifier(loss="log_loss", alpha=1e-5, max_iter=50, tol=None, random_state=SEED)),
       ("SGD balanced", SGDClassifier(loss="log_loss", alpha=1e-5, max_iter=50, tol=None, class_weight="balanced", random_state=SEED)),
       ("LogReg C=10", LogisticRegression(C=10, max_iter=1000)),
       ("LogReg C=10 balanced", LogisticRegression(C=10, max_iter=1000, class_weight="balanced"))]
models, rows = {}, []
for name, clf in cfg:
    models[name], row = evaluate(name, make_pipeline(hashed_features(), clf))
    rows.append(row)
display(pd.DataFrame(rows).round(3))'''),

md("""### گزارش و اندازه‌ی مدل
- مدل منتخب: LogReg با `C=10`.
- وزن‌های غیرصفر = چیزی که باید deploy شود؛ مدل بسیار کوچک است."""),
code('''best = models["LogReg C=10"]
pred = (best.predict_proba(test.text)[:, 1] >= 0.5).astype(int)
print(classification_report(test.y, pred, target_names=["ham", "spam"], digits=3))
coef = best[-1].coef_.ravel()
print("hash buckets:", coef.size, "| non-zero:", int((coef != 0).sum()), "| dense float32: %.1f MB" % (coef.size * 4 / 1e6))'''),

md("""### بخش threshold: سه‌تکه کردن داده
- train ۶۰٪ / validation ۲۰٪ / test ۲۰٪. threshold فقط روی validation انتخاب می‌شود."""),
code('''rest, test = train_test_split(df, test_size=0.2, stratify=df.y, random_state=SEED)
train, val = train_test_split(rest, test_size=0.25, stratify=rest.y, random_state=SEED)
print("train/val/test:", len(train), len(val), len(test))
model = make_pipeline(hashed_features(), LogisticRegression(C=10, max_iter=1000)).fit(train.text, train.y)
p_val = model.predict_proba(val.text)[:, 1]
p_test = model.predict_proba(test.text)[:, 1]

rows = [dict(threshold=t, **dict(zip(["precision", "recall", "flagged"], precision_recall_at(test.y, p_test, t))))
        for t in (0.3, 0.5, 0.7, 0.9)]
display(pd.DataFrame(rows).round(3))'''),

md("""### انتخاب t_hi: precision حداقل ۰٫۹۹
- کمترین آستانه‌ای روی validation که precision ≥ ۰٫۹۹ باشد.
- روی test فقط گزارش می‌کنیم."""),
code('''prec, rec, thr = precision_recall_curve(val.y, p_val)
ok = np.where(prec[:-1] >= 0.99)[0]   # prec has one more element than thr
if ok.size == 0:  # no threshold reaches the precision target on validation
    raise SystemExit("no threshold gives precision >= 0.99 on validation; lower the target or improve the model")
t_hi = float(thr[ok[0]])
p, r, n = precision_recall_at(test.y, p_test, t_hi)
print(f"t_hi (validation) = {t_hi:.3f} -> test precision={p:.3f} recall={r:.3f} flagged={n}")
plt.plot(rec[:-1], prec[:-1]); plt.axhline(0.99, color="r", ls="--")
plt.xlabel("recall"); plt.ylabel("precision"); plt.title("precision-recall (validation)"); plt.show()'''),

md("""### باند بازبینی انسانی (review band)
- بالای `t_hi` خودکار spam؛ زیر `t_lo` خودکار ham؛ بین این دو را انسان می‌بیند.
- به تعداد خطاهای خودکار و coverage نگاه کنید."""),
code('''spam_scores = np.sort(p_val[val.y == 1])
t_lo = float(spam_scores[int(0.01 * len(spam_scores))])
decision = np.where(p_test >= t_hi, "spam", np.where(p_test < t_lo, "ham", "review"))
print(f"t_lo (validation) = {t_lo:.3f}")
summary = pd.DataFrame({"n": pd.Series(decision).value_counts(),
                        "true_spam_inside": pd.Series(test.y.to_numpy()).groupby(decision).sum()})
display(summary)
auto = decision != "review"
wrong = int(((decision == "spam") & (test.y == 0)).sum() + ((decision == "ham") & (test.y == 1)).sum())
print(f"coverage = {auto.mean():.3f}, errors among automatic decisions = {wrong}")'''),
code('''from IPython.display import Image, display
display(Image(filename=str(ROOT / "figures" / "ch02_threshold_band.png")))'''),

md("""### sklearn خودش threshold را تنظیم می‌کند
- `TunedThresholdClassifierCV` با `cv="prefit"` روی داده‌ی validation.
- F0.5 یعنی precision مهم‌تر از recall."""),
code('''f_half = make_scorer(fbeta_score, beta=0.5)
tuned = TunedThresholdClassifierCV(model, scoring=f_half, cv="prefit", refit=False, thresholds=200)
tuned.fit(val.text, val.y)
p, r, n = precision_recall_at(test.y, tuned.predict_proba(test.text)[:, 1], tuned.best_threshold_)
print(f"best_threshold_={tuned.best_threshold_:.3f} -> test precision={p:.3f} recall={r:.3f}")'''),

md("""### بخش قواعد دستی در برابر مدل
- چند regex ساده؛ دقت هرکدام را روی validation اندازه می‌گیریم (نه حدس)."""),
code('''RULES = {
    "money_word": re.compile(r"\\b(?:free|win|won|prize|claim|cash|guaranteed|urgent)\\b", re.I),
    "pound_amount": re.compile(r"£\\s?\\d+"),
    "short_code": re.compile(r"\\b\\d{5}\\b"),
    "url": re.compile(r"(?:www\\.|https?://)", re.I),
    "call_number": re.compile(r"\\bcall\\b.*\\b\\d{9,}\\b", re.I),
}
def rule_hits(texts):
    return pd.DataFrame({name: texts.str.contains(rx) for name, rx in RULES.items()})

hits_val = rule_hits(val.text)
rows = [{"rule": n, "fires": int(hits_val[n].sum()),
         "precision": val.y[hits_val[n]].mean() if hits_val[n].any() else np.nan,
         "recall_spam": hits_val[n][val.y == 1].mean()} for n in RULES]
display(pd.DataFrame(rows).round(3))
good = [n for n in RULES if hits_val[n].any() and val.y[hits_val[n]].mean() >= 0.9]
print("rules kept (precision >= 0.9 on validation):", good)'''),

md("""### ترکیب قاعده و مدل
- جدول اختلاف (rule × model) روی validation؛ در هر خانه رأی اکثریت برچسب‌های واقعی.
- نتیجه روی test را با هم مقایسه کنید."""),
code('''def frame(part):
    out = part.copy()
    out["rule"] = rule_hits(part.text)[good].any(axis=1).astype(int)
    out["model"] = (model.predict_proba(part.text)[:, 1] >= 0.5).astype(int)
    return out

v, t = frame(val), frame(test)
cells_ = v.groupby(["rule", "model"]).y.agg(n="size", spam_share="mean")
display(cells_.round(3))
verdict = (cells_.spam_share > 0.5).astype(int).to_dict()
t["combined"] = [verdict.get((r, m), m) for r, m in zip(t.rule, t.model)]

rows = []
for name in ("rule", "model", "combined"):
    pr = t[name]
    tp = int(((pr == 1) & (t.y == 1)).sum()); fp = int(((pr == 1) & (t.y == 0)).sum()); fn = int(((pr == 0) & (t.y == 1)).sum())
    rows.append({"who": name, "precision": tp / (tp + fp), "recall": tp / (tp + fn), "tp": tp, "fp": fp, "fn": fn})
display(pd.DataFrame(rows).round(3))
for _, row in t[t.rule != t.model].head(4).iterrows():
    print(f"rule={row.rule} model={row.model} truth={row.y} | {row.text[:70]!r}")'''),

md("""### 🎯 خودت امتحان کن
تمرین ۲ فصل: مدل را با `partial_fit` در ۱۰ دسته‌ی کوچک آموزش بده و AP را بعد از دسته‌های ۱، ۵ و ۱۰ بسنج."""),
code('''# TODO: online learning with SGDClassifier.partial_fit (the hashed vectorizer is stateless: no fit needed)
vec = hashed_features(2**18)
clf = SGDClassifier(loss="log_loss", alpha=1e-5, random_state=SEED)
order = np.random.default_rng(SEED).permutation(len(train))
for i, idx in enumerate(np.array_split(order, 10), start=1):
    batch = train.iloc[idx]
    # clf.partial_fit(vec.transform(batch.text), batch.y, classes=[0, 1])
    pass'''),

md("""### جمع‌بندی
- اول dedupe بعد split؛ threshold را روی validation انتخاب کن، نه test.
- دو آستانه = خودکار + صف بازبینی انسانی؛ به‌جای یک خط تند.
- قاعده‌های دستی را با precision اندازه‌گیری‌شده وزن بده و با مدل ترکیب کن.

قسمت بعد: [شباهت رشته‌ها و fuzzy matching](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/12-string-similarity.ipynb)"""),
]
build("notebooks/11-sms-spam-threshold.ipynb", number="11", title="SMS اسپم، threshold و بازبینی انسانی",
      chapter="فصل ۲، بخش‌های ۶ تا ۹|02-text-classification.html",
      goals=["baseline و دام تکراری/عدم‌توازن", "threshold و باند بازبینی", "قواعد دستی در برابر مدل"],
      packages=[], datasets=["sms-spam"], cells=cells)

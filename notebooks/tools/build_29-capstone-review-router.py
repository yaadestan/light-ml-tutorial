import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
from nbkit import build, md, code

NEXT = "https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/30-when-light-is-enough.ipynb"

cells = [
md("""### سناریو و مسیر
- مسیریاب نظرها: هر نظر فارسی را منفی / مثبت / خنثی می‌کند، و وقتی مطمئن نیست **abstain** می‌کند.
- شکل را ببین: نرمال‌سازی ← مدل ← calibration ← abstain ← مقصد."""),
code("""from IPython.display import SVG, display
display(SVG(filename=str(ROOT / "figures" / "ch10_router.svg")))"""),

md("""### گام ۱: نرمال‌سازی فارسی
- ی/ک عربی، نیم‌فاصله، ارقام فارسی و عربی، اعراب و emoji یکدست می‌شوند.
- بدون این، «كيفيت» و «کیفیت» دو کلمه‌ی متفاوتند."""),
code("""from ch10_text import analyzer, normalize
for t in ["كيفيت عالي بود!!!", "می‌خوام  ۱۲۳ تا", "محصول؛ Great 👍"]:
    print(repr(t), "->", repr(normalize(t)))"""),

md("""### گام ۲: ویژگی‌ها با hashing trick
- n-gram حرفی ۲ تا ۴ داخل کلمه + کلمه‌ی ۱ تا ۲تایی، هش‌شده در `2**16` سطل.
- بدون vocabulary: حافظه ثابت، مدل کوچک."""),
code("""print(analyzer(normalize("عالی بود"))[:12], "...", len(analyzer(normalize("عالی بود"))), "features")"""),

md("""### گام ۳: داده با انضباط
- حذف تکراری، حذف ردیف‌های test که در train هم هستند (نشت)، split پایدار با هش متن.
- به برچسب‌ها نگاه کن: test تمیز تقریباً neutral ندارد."""),
code("""import sys
import numpy as np
import pandas as pd
from ch10_text import N_FEATURES, ece, load_splits, make_hasher, psi
import common

LABELS = ["negative", "positive", "neutral"]
hasher = make_hasher()
fit, val, te, info = load_splits()
print(f"train rows {info['train_rows']} | duplicates dropped {info['dups']} | test rows {info['test_rows']} "
      f"| leaked test rows dropped {info['leak']} | frozen test {len(te)}")
print("benchmark sha256:", info["bench_sha"], "| neutral in raw test:", info["raw_test_neutral"],
      "-> after leakage control:", int((te.label == 2).sum()))
pd.DataFrame({n: d.label.value_counts(normalize=True).reindex([0, 1, 2], fill_value=0).round(3)
              for n, d in (("fit", fit), ("val", val), ("test", te))}).set_axis(LABELS)"""),

md("""### گام ۴: انتخاب `C` با val
- چند مقدار `C`؛ معیار log-loss روی val (نه test).
- ممکن است چند ثانیه تا یک دقیقه طول بکشد (۴ بار آموزش روی ۲۲ هزار نظر)."""),
code("""from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, log_loss

X_fit, X_val, X_te = (hasher.transform(d.norm) for d in (fit, val, te))
y_fit, y_val, y_te = (d.label.to_numpy() for d in (fit, val, te))
best, rows = None, []
for C in (1, 3, 10, 30):
    m = LogisticRegression(C=C, max_iter=2000).fit(X_fit, y_fit)
    ll = log_loss(y_val, m.predict_proba(X_val))
    rows.append({"C": C, "val_logloss": round(ll, 4), "val_acc": round(accuracy_score(y_val, m.predict(X_val)), 3)})
    if best is None or ll < best[0]:
        best = (ll, C, m)
_, C, model = best
print("chosen C:", C)
pd.DataFrame(rows)"""),

md("""### گام ۵: calibration با temperature
- مدل را منجمد می‌کنیم و فقط یک عدد `beta` را روی نیمه‌ی اول val می‌آموزیم.
- نیمه‌ی دوم val برای سنجش و انتخاب آستانه است (هیچ‌وقت همان ردیف‌ها).
- این مدل از قبل تقریباً calibrated بود؛ سود کوچک است و صادقانه می‌گوییم.
- اگر روی Colab خطای `temperature` یا `FrozenEstimator` گرفتی، `scikit-learn` را به نسخه‌ی ۱.۸ یا بالاتر ارتقا بده."""),
code("""from scipy.special import softmax
from sklearn.calibration import CalibratedClassifierCV
from sklearn.frozen import FrozenEstimator

half = np.arange(len(val)) % 2 == 0
cal = CalibratedClassifierCV(FrozenEstimator(model), method="temperature").fit(X_val[half], y_val[half])
beta = float(cal.calibrated_classifiers_[0].calibrators[0].beta_)
p_raw, p_cal = model.predict_proba(X_val[~half]), cal.predict_proba(X_val[~half])
# Temperature scaling is just softmax(beta * logits); verified here because TypeScript re-implements it.
assert np.allclose(softmax(model.decision_function(X_val[~half]) * beta, axis=1), p_cal)
print(f"beta={beta:.3f} | ECE raw={ece(y_val[~half], p_raw):.3f} -> calibrated={ece(y_val[~half], p_cal):.3f} "
      f"| log-loss {log_loss(y_val[~half], p_raw):.3f} -> {log_loss(y_val[~half], p_cal):.3f}")
from IPython.display import Image, display
display(Image(filename=str(ROOT / "figures" / "ch10_temperature.png")))"""),

md("""### گام ۶: آستانه‌ی abstain
- کمترین اطمینانی که دقتِ *پذیرفته‌شده‌ها* را به هدف `0.85` برساند.
- مبادله: پوشش (چند درصد خودکار) در برابر دقت."""),
code("""TARGET = 0.85
conf_b, hit_b = p_cal.max(axis=1), p_cal.argmax(axis=1) == y_val[~half]
tau = next((t for t in np.arange(0.40, 0.99, 0.01) if hit_b[conf_b >= t].mean() >= TARGET), 0.99)
tau = round(float(tau), 2)  # np.arange gives 0.6100000000000002; store the clean value
print(f"tau={tau:.2f} | val-B coverage {np.mean(conf_b >= tau):.2f} | accepted accuracy {hit_b[conf_b >= tau].mean():.3f}")"""),

md("""### گام ۷: قانون دستی یا مدل؟
- قانون ساده‌ی کلمات منفی را با **دقت اندازه‌گیری‌شده** روی val مقایسه می‌کنیم، فقط جایی که با مدل اختلاف دارد.
- قانون می‌بازد؛ پس مدل می‌ماند."""),
code("""NEG_WORDS = ["افتضاح", "مزخرف", "بدترین", "نخرید", "بی کیفیت", "پشیمون", "کلاهبردار", "تقلبی"]
rule_neg = lambda s: any(w in s for w in NEG_WORDS)
pv = cal.predict_proba(X_val)
pred_v, rule_v = pv.argmax(axis=1), val.norm.map(rule_neg).to_numpy()
fires = rule_v & (pred_v != 0)
print(f"rule fires {int(rule_v.sum())} times; disagreements {int(fires.sum())}; "
      f"rule precision there {np.mean(y_val[fires] == 0):.3f} vs model {np.mean(y_val[fires] == pred_v[fires]):.3f}")
RULE_WINS = bool(fires.sum() > 0 and np.mean(y_val[fires] == 0) > np.mean(y_val[fires] == pred_v[fires]))
print("rule overrides model?", RULE_WINS)"""),

md("""### گام ۸: گزارش نهایی روی benchmark منجمد
- test فقط یک بار لمس می‌شود.
- دقت کل در برابر دقت روی پذیرفته‌شده‌ها؛ کلاس neutral ارزیابی نمی‌شود چون نمونه ندارد."""),
code("""pt = cal.predict_proba(X_te)
def decide(proba, norm, rule_wins):
    # Reference decision (label index, confidence); the TypeScript Router.route() must match it.
    # If the rule wins and fires, the label becomes negative and the confidence is the probability of THAT label.
    pred = proba.argmax(axis=1)
    if rule_wins:
        pred = np.where(np.array([rule_neg(n) for n in norm]) & (pred != 0), 0, pred)
    return pred, proba[np.arange(len(pred)), pred]

pred_t, conf_t = decide(pt, te.norm, RULE_WINS)
accept = conf_t >= tau
print(f"accuracy (no abstain): {accuracy_score(y_te, pred_t):.3f}")
print(f"coverage at tau: {accept.mean():.3f} | accuracy on accepted: {accuracy_score(y_te[accept], pred_t[accept]):.3f}")
print(f"ECE {ece(y_te, pt):.3f} | log-loss {log_loss(y_te, pt, labels=[0, 1, 2]):.3f}")
rows = []
for k, name in enumerate(LABELS):
    m = y_te == k
    rows.append({"class": name, "n_true": int(m.sum()),
                 "recall": round(float(np.mean(pred_t[m] == k)), 3) if m.sum() >= 30 else "n/a (too few)",
                 "predicted_share": round(float(np.mean(pred_t == k)), 3)})
pd.DataFrame(rows)"""),

md("""### گام ۹: drift بین fit و test
- PSI طول متن و امتیاز اطمینان؛ مقدارها کوچکند.
- تفاوت توزیع برچسب‌ها اثر ساختار benchmark است، نه drift تولید."""),
code("""from scipy.stats import ks_2samp
print(f"length PSI={psi(fit.norm.str.len(), te.norm.str.len()):.3f} "
      f"KS p={ks_2samp(fit.norm.str.len(), te.norm.str.len()).pvalue:.3g}")
print(f"score PSI(val vs test)={psi(pv.max(axis=1), pt.max(axis=1)):.3f}")"""),

md("""🎯 **خودت امتحان کن**
- هدف دقت abstain را از `0.85` به `0.90` ببر. `tau` و پوشش چه می‌شوند؟ (تمرین‌های ablation کتاب را هم ببین.)"""),
code("""# TODO: recompute tau with TARGET = 0.90 and print coverage on val-B
# TARGET = 0.90
"""),

md("""### گام ۱۰: هرس مدل
- هر ویژگی سه وزن دارد؛ اگر بزرگ‌ترین قدر مطلقش کم باشد صفر می‌شود.
- شدت هرس را با val انتخاب می‌کنیم: بیشترین هرس که دقت را بیش از `0.002` کم نکند."""),
code("""from scipy import sparse
W = model.coef_.T                                  # (n_features, 3)
intercept = np.round(model.intercept_, 6)

def pruned(min_abs):
    keep = np.where(np.abs(W).max(axis=1) >= min_abs)[0]
    Wp = np.zeros_like(W)
    Wp[keep] = np.round(W[keep], 4)
    return keep, Wp

def exported_proba(X, Wp):
    z = ((X @ sparse.csr_array(Wp)).toarray() + intercept) * beta
    z -= z.max(axis=1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=1, keepdims=True)

base_acc = accuracy_score(y_val, pv.argmax(axis=1))
chosen, rows = 0.0, []
for min_abs in (0.02, 0.05, 0.1, 0.2, 0.3):
    keep, Wp = pruned(min_abs)
    acc = accuracy_score(y_val, exported_proba(X_val, Wp).argmax(axis=1))
    rows.append({"min_abs": min_abs, "features_kept": len(keep), "val_acc": round(acc, 3), "full": round(base_acc, 3)})
    if base_acc - acc <= 0.002:
        chosen = min_abs
print("chosen prune threshold:", chosen)
pd.DataFrame(rows)"""),

md("""### گام ۱۱: فایل JSON برای سرویس Node
- فقط ویژگی‌های باقی‌مانده، `beta`، `tau` و لیست کلمات.
- سرویس TypeScript (`ch10_score.ts`) در Colab اجرا نمی‌شود؛ اینجا معادل Python آن را می‌سنجیم و golden نمونه می‌سازیم.
- محدودیت شناخته‌شده: `tau` روی مدل کامل انتخاب شده، نه مدل هرس‌شده."""),
code("""import json
keep, Wp = pruned(chosen)
art = {"version": "dksf-hash-lr-1", "nFeatures": N_FEATURES, "labels": LABELS, "beta": beta,
       "tau": float(tau), "ruleWins": RULE_WINS, "negWords": NEG_WORDS,
       "intercept": intercept.tolist(), "index": keep.tolist(),
       "weights": [[float(x) for x in Wp[i]] for i in keep]}
out = common.out_dir() / "ch10"
out.mkdir(exist_ok=True)
(out / "router_model.json").write_text(json.dumps(art, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
print(f"exported {len(keep)} of {N_FEATURES} features, file {(out / 'router_model.json').stat().st_size / 1024:.0f} KB")
pe = exported_proba(X_te, Wp)
print(f"pruned vs full: test accuracy {accuracy_score(y_te, pe.argmax(axis=1)):.3f} vs {accuracy_score(y_te, pt.argmax(axis=1)):.3f} "
      f"| max prob diff {np.abs(pe - pt).max():.4f}")"""),

md("""### گام ۱۲: golden sample
- ورودی‌های لبه‌ای (خالی، لاتین، ی عربی) + احتمال‌های Python؛ تست TypeScript باید دقیقاً همین را بدهد."""),
code("""from ch10_text import normalize
rule_cases = ["محصول عالی بود ولی بدترین بسته‌بندی را داشت", "کیفیت خوب، فقط نخرید اگر عجله دارید", "ارسال سریع بود، مزخرف نبود"]
golden = ["محصول عالی بود، ممنون!", "افتضاح بود؛ اصلاً نخرید", "كيفيت متوسط ۱۲۳", "", "ok"] + rule_cases + list(te.text.head(200))
g_norm = [normalize(t) for t in golden]
gp = exported_proba(hasher.transform(g_norm), Wp)
# decisions under the exported policy AND with "rule wins" forced on, so the TS rule path is tested too
d_exp, c_exp = decide(gp, g_norm, RULE_WINS)
d_rule, c_rule = decide(gp, g_norm, True)
records = [{"text": t, "p": [float(x) for x in p], "label": LABELS[a], "confidence": float(b),
            "ruleLabel": LABELS[c], "ruleConfidence": float(d)}
           for t, p, a, b, c, d in zip(golden, gp, d_exp, c_exp, d_rule, c_rule)]
(out / "router_golden.json").write_text(json.dumps(records, ensure_ascii=False), encoding="utf-8")
print("golden samples:", len(golden), "| rule policy changes the label for", sum(r["label"] != r["ruleLabel"] for r in records))
pd.DataFrame([{"text": t, **dict(zip(LABELS, np.round(p, 3)))} for t, p in zip(golden[:5], gp[:5])])"""),

md("""🎯 **خودت امتحان کن (ablation)**
- فقط ویژگی‌های کلمه‌ای یا فقط حرفی؟ `n_features` کوچک‌تر؟ بدون normalize؟ همه روی val (نه test)."""),
code("""# TODO: build a HashingVectorizer with n_features=2**12 and compare val accuracy
# from sklearn.feature_extraction.text import HashingVectorizer
"""),

md("""### جمع‌بندی
- انضباط داده (dedupe، نشت، benchmark منجمد) مهم‌تر از مدل است.
- calibration، abstain و مقایسه‌ی قانون با مدل را با اندازه‌گیری روی val تصمیم بگیر.
- مدل هرس‌شده با JSON کوچک و golden test به سرویس می‌رود؛ **قسمت بعد:** کِی مدل سبک کافی نیست.

[قسمت بعد: کِی مدل سبک کافی است؟](""" + NEXT + ")"),
]

build("notebooks/29-capstone-review-router.ipynb", number="29", title="پروژه‌ی capstone: مسیریاب نظرها",
      chapter="فصل 10، همه‌ی بخش‌ها|10-capstone.html",
      goals=["نرمال‌سازی فارسی و ویژگی‌های hashing", "calibration، abstain و مقایسه‌ی قانون با مدل", "هرس مدل و export با golden sample"],
      packages=[], datasets=["dksf-sentiment"], cells=cells)

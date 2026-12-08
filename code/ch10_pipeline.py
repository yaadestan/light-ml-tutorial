"""Chapter 10 capstone: a review router for Persian text (negative / positive / neutral).

Pipeline: normalize -> hashed char+word n-grams -> multinomial logistic regression
-> temperature calibration -> abstain below a threshold -> rules vs model -> drift check
-> prune + export to JSON for a TypeScript scorer.
Run: uv run python code/ch10_pipeline.py        (then: node code/ch10_score.ts)
"""
import json
import sys

import joblib
import numpy as np
from scipy import sparse
from scipy.special import softmax
from scipy.stats import ks_2samp
from sklearn.calibration import CalibratedClassifierCV
from sklearn.frozen import FrozenEstimator
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, log_loss

import common
from ch10_text import N_FEATURES, ece, load_splits, make_hasher, normalize, psi

sys.stdout.reconfigure(encoding="utf-8")  # Persian output on Windows consoles
LABELS = ["negative", "positive", "neutral"]
hasher = make_hasher()

# ----------------------------------------------------------------------------------
# 1) Data discipline: dedupe, leakage control, deterministic split, frozen benchmark
# ----------------------------------------------------------------------------------
fit, val, te, info = load_splits()
print(f"train rows {info['train_rows']} | exact duplicates dropped {info['dups']} | test rows {info['test_rows']} "
      f"| test rows also in train (leak, dropped) {info['leak']} | frozen test {len(te)}")
print("benchmark sha256:", info["bench_sha"])
print(f"fit {len(fit)} | val {len(val)} | test {len(te)}")
for name, d in (("fit", fit), ("val", val), ("test", te)):
    print(f"label share {name:4s} (neg/pos/neu):", np.round(d.label.value_counts(normalize=True).reindex([0, 1, 2], fill_value=0).values, 3).tolist())
print("neutral rows in the raw test file:", info["raw_test_neutral"], "-> after leakage control:", int((te.label == 2).sum()))

X_fit, X_val, X_te = (hasher.transform(d.norm) for d in (fit, val, te))
y_fit, y_val, y_te = (d.label.to_numpy() for d in (fit, val, te))

# ----------------------------------------------------------------------------------
# 2) Model + calibration (temperature scaling fitted on VAL only, model frozen)
# ----------------------------------------------------------------------------------
best = None
for C in (1, 3, 10, 30):
    m = LogisticRegression(C=C, max_iter=2000).fit(X_fit, y_fit)
    ll = log_loss(y_val, m.predict_proba(X_val))
    print(f"C={C:<3} val log-loss={ll:.4f} val acc={accuracy_score(y_val, m.predict(X_val)):.3f}")
    if best is None or ll < best[0]:
        best = (ll, C, m)
_, C, model = best
print("chosen C:", C)

# Calibrate on half of val, choose the abstain threshold on the other half (never the same rows).
half = np.arange(len(val)) % 2 == 0
cal = CalibratedClassifierCV(FrozenEstimator(model), method="temperature").fit(X_val[half], y_val[half])
beta = float(cal.calibrated_classifiers_[0].calibrators[0].beta_)
p_raw, p_cal = model.predict_proba(X_val[~half]), cal.predict_proba(X_val[~half])
# Temperature scaling is just softmax(beta * logits); we re-implement it in TypeScript, so verify it here.
assert np.allclose(softmax(model.decision_function(X_val[~half]) * beta, axis=1), p_cal)
print(f"temperature beta={beta:.3f} | val(B) ECE raw={ece(y_val[~half], p_raw):.3f} -> calibrated="
      f"{ece(y_val[~half], p_cal):.3f} | log-loss {log_loss(y_val[~half], p_raw):.3f} -> {log_loss(y_val[~half], p_cal):.3f}")

# ----------------------------------------------------------------------------------
# 3) Abstain threshold: the lowest confidence whose ACCEPTED accuracy reaches the target
# ----------------------------------------------------------------------------------
TARGET = 0.85
conf_b, hit_b = p_cal.max(axis=1), p_cal.argmax(axis=1) == y_val[~half]
tau = next((t for t in np.arange(0.40, 0.99, 0.01) if hit_b[conf_b >= t].mean() >= TARGET), 0.99)
tau = round(float(tau), 2)  # np.arange gives 0.6100000000000002; store the clean value the product would show
print(f"abstain threshold tau={tau:.2f} (val-B coverage {np.mean(conf_b >= tau):.2f}, "
      f"accepted accuracy {hit_b[conf_b >= tau].mean():.3f})")

# ----------------------------------------------------------------------------------
# 4) Rules vs model, decided by measured precision on VAL (negative class only)
# ----------------------------------------------------------------------------------
NEG_WORDS = ["افتضاح", "مزخرف", "بدترین", "نخرید", "بی کیفیت", "پشیمون", "کلاهبردار", "تقلبی"]
rule_neg = lambda s: any(w in s for w in NEG_WORDS)
pv = cal.predict_proba(X_val)
pred_v, rule_v = pv.argmax(axis=1), val.norm.map(rule_neg).to_numpy()
fires = rule_v & (pred_v != 0)  # disagreement: rule says negative, model says something else
print(f"val: rule fires {int(rule_v.sum())} times; disagreements {int(fires.sum())}; "
      f"rule precision there {np.mean(y_val[fires] == 0):.3f} vs model precision there "
      f"{np.mean(y_val[fires] == pred_v[fires]):.3f}")
RULE_WINS = bool(fires.sum() > 0 and np.mean(y_val[fires] == 0) > np.mean(y_val[fires] == pred_v[fires]))
print("policy: rule overrides model on disagreement ->", RULE_WINS)

# ----------------------------------------------------------------------------------
# 5) Final report on the frozen benchmark (touched once), + drift check
# ----------------------------------------------------------------------------------
pt = cal.predict_proba(X_te)


def decide(proba, norm, rule_wins):
    """Reference decision (label index, confidence). The TypeScript Router.route() must match it exactly.
    Rule policy: when a negative word appears and the model disagrees, the label becomes negative and the
    confidence becomes the model's calibrated probability OF THAT LABEL (never the old, higher max)."""
    pred = proba.argmax(axis=1)
    if rule_wins:
        pred = np.where(np.array([rule_neg(n) for n in norm]) & (pred != 0), 0, pred)
    return pred, proba[np.arange(len(pred)), pred]


pred_t, conf_t = decide(pt, te.norm, RULE_WINS)
accept = conf_t >= tau
print("\n== FROZEN TEST ==")
print(f"accuracy (all, no abstain): {accuracy_score(y_te, pred_t):.3f}")
print(f"coverage at tau: {accept.mean():.3f} | accuracy on accepted: {accuracy_score(y_te[accept], pred_t[accept]):.3f}")
print(f"ECE {ece(y_te, pt):.3f} | log-loss {log_loss(y_te, pt, labels=[0, 1, 2]):.3f}")
for k, name in enumerate(LABELS):
    m = y_te == k
    if m.sum() < 30:  # too few rows to say anything: the cleaned benchmark has no real neutral class
        print(f"  {name:8s}: only {int(m.sum())} row(s) in the benchmark -> not evaluated "
              f"(but the model predicts it for {np.mean(pred_t == k):.1%} of rows)")
        continue
    print(f"  recall {name:8s}: {np.mean(pred_t[m] == k):.3f} (n={int(m.sum())}) | "
          f"predicted share {np.mean(pred_t == k):.3f} vs true share {m.mean():.3f}")

print("\n== DRIFT fit vs test ==")
print(f"length PSI={psi(fit.norm.str.len(), te.norm.str.len()):.3f} "
      f"KS p={ks_2samp(fit.norm.str.len(), te.norm.str.len()).pvalue:.3g}")
print(f"score  PSI(val vs test)={psi(pv.max(axis=1), pt.max(axis=1)):.3f}")
print("label share fit vs test shifted a lot: that is the benchmark itself, not production drift")

# ----------------------------------------------------------------------------------
# 6) Prune + export (the file a Node service loads) and a Python reference scorer
# ----------------------------------------------------------------------------------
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


# Choose how hard to prune using VAL only: the biggest pruning that costs <= 0.002 accuracy.
base_acc = accuracy_score(y_val, pv.argmax(axis=1))
chosen = 0.0
for min_abs in (0.02, 0.05, 0.1, 0.2, 0.3):
    keep, Wp = pruned(min_abs)
    acc = accuracy_score(y_val, exported_proba(X_val, Wp).argmax(axis=1))
    print(f"prune |w|<{min_abs:<4}: features kept {len(keep):6d}, val acc {acc:.3f} (full {base_acc:.3f})")
    if base_acc - acc <= 0.002:
        chosen = min_abs
keep, Wp = pruned(chosen)
art = {"version": "dksf-hash-lr-1", "nFeatures": N_FEATURES, "labels": LABELS, "beta": beta,
       "tau": float(tau), "ruleWins": RULE_WINS, "negWords": NEG_WORDS,
       "intercept": intercept.tolist(), "index": keep.tolist(),
       "weights": [[float(x) for x in Wp[i]] for i in keep]}
out = common.out_dir() / "ch10"
out.mkdir(exist_ok=True)
(out / "router_model.json").write_text(json.dumps(art, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
print(f"\nprune threshold {chosen}: exported {len(keep)} of {N_FEATURES} features, file {(out / 'router_model.json').stat().st_size / 1024:.0f} KB")

pe = exported_proba(X_te, Wp)
print(f"pruned model vs full: test accuracy {accuracy_score(y_te, pe.argmax(axis=1)):.3f} vs "
      f"{accuracy_score(y_te, pt.argmax(axis=1)):.3f} | max prob diff {np.abs(pe - pt).max():.4f}")

# Golden samples: probabilities AND decisions. Two policies are recorded: the exported one (RULE_WINS) and
# "rule wins" forced on, so the rule path is tested in TypeScript even while the exported policy is "model wins".
rule_cases = ["محصول عالی بود ولی بدترین بسته‌بندی را داشت", "کیفیت خوب، فقط نخرید اگر عجله دارید", "ارسال سریع بود، مزخرف نبود"]
golden = ["محصول عالی بود، ممنون!", "افتضاح بود؛ اصلاً نخرید", "كيفيت متوسط ۱۲۳", "", "ok"] + rule_cases + list(te.text.head(200))
g_norm = [normalize(t) for t in golden]
gp = exported_proba(hasher.transform(g_norm), Wp)
d_exp, c_exp = decide(gp, g_norm, RULE_WINS)
d_rule, c_rule = decide(gp, g_norm, True)
records = [{"text": t, "p": [float(x) for x in p], "label": LABELS[a], "confidence": float(b),
            "ruleLabel": LABELS[c], "ruleConfidence": float(d)}
           for t, p, a, b, c, d in zip(golden, gp, d_exp, c_exp, d_rule, c_rule)]
(out / "router_golden.json").write_text(json.dumps(records, ensure_ascii=False), encoding="utf-8")
print(f"golden: rule policy changes the label for {sum(r['label'] != r['ruleLabel'] for r in records)} of {len(records)} samples")
joblib.dump({"model": model, "cal": cal}, out / "router_sklearn.joblib")
print("golden samples:", len(golden))

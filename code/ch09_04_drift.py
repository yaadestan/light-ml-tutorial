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

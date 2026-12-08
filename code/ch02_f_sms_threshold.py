"""Chapter 02 / part F: confidence thresholds and an 'abstain / review' band."""
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import fbeta_score, make_scorer, precision_recall_curve
from sklearn.model_selection import TunedThresholdClassifierCV, train_test_split
from sklearn.pipeline import make_pipeline

from ch02_common import SEED, hashed_features, load_sms, precision_recall_at

df = load_sms().drop_duplicates("text").reset_index(drop=True)

# train 60% / validation 20% / test 20%. Thresholds are chosen on validation ONLY.
rest, test = train_test_split(df, test_size=0.2, stratify=df.y, random_state=SEED)
train, val = train_test_split(rest, test_size=0.25, stratify=rest.y, random_state=SEED)
print("train/val/test:", len(train), len(val), len(test))

model = make_pipeline(hashed_features(), LogisticRegression(C=10, max_iter=1000))
model.fit(train.text, train.y)
p_val = model.predict_proba(val.text)[:, 1]
p_test = model.predict_proba(test.text)[:, 1]

# --- 1) precision/recall at a few fixed thresholds (on test, just to look)
print("\nthreshold  precision  recall  flagged")
for t in (0.3, 0.5, 0.7, 0.9):
    p, r, n = precision_recall_at(test.y, p_test, t)
    print(f"{t:9.1f}  {p:9.3f}  {r:6.3f}  {n:7d}")

# --- 2) pick the LOWEST threshold on validation whose precision is >= 0.99
prec, rec, thr = precision_recall_curve(val.y, p_val)
# prec and rec have one more element than thr (a last point with precision=1), hence prec[:-1]
ok = np.where(prec[:-1] >= 0.99)[0]
if ok.size == 0:  # no threshold reaches the precision target on validation
    raise SystemExit("no threshold gives precision >= 0.99 on validation; lower the target or improve the model")
t_hi = float(thr[ok[0]])
p, r, n = precision_recall_at(test.y, p_test, t_hi)
print(f"\nt_hi chosen on validation = {t_hi:.3f}")
print(f"test @ t_hi: precision={p:.3f} recall={r:.3f} flagged={n}")

# --- 3) abstain band: auto-spam above t_hi, auto-ham below t_lo, human review in between
# t_lo: the highest threshold that still lets through at most 1% of validation spam as ham.
spam_scores = np.sort(p_val[val.y == 1])
t_lo = float(spam_scores[int(0.01 * len(spam_scores))])
decision = np.where(p_test >= t_hi, "spam", np.where(p_test < t_lo, "ham", "review"))
print(f"t_lo chosen on validation = {t_lo:.3f}")
for d in ("spam", "ham", "review"):
    m = decision == d
    spam_in = int(test.y[m].sum())
    print(f"{d:7s} n={int(m.sum()):4d}  true spam inside={spam_in:3d}")
auto = decision != "review"
wrong = int(((decision == "spam") & (test.y == 0)).sum() + ((decision == "ham") & (test.y == 1)).sum())
print(f"coverage (decided automatically) = {auto.mean():.3f}, errors among them = {wrong}")

# --- 4) sklearn can tune a threshold for you: cv='prefit' (with refit=False) reuses the already fitted model,
# and the data given to .fit() must differ from the training data (we pass validation).
f_half = make_scorer(fbeta_score, beta=0.5)  # beta<1 weighs precision more than recall
tuned = TunedThresholdClassifierCV(model, scoring=f_half, cv="prefit", refit=False, thresholds=200)
tuned.fit(val.text, val.y)
p, r, n = precision_recall_at(test.y, tuned.predict_proba(test.text)[:, 1], tuned.best_threshold_)
print(f"\nTunedThresholdClassifierCV (F0.5): best_threshold_={tuned.best_threshold_:.3f} "
      f"-> test precision={p:.3f} recall={r:.3f}")

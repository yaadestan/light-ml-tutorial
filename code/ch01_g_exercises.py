"""Chapter 01: solutions of the four exercises (printed in the chapter inside <details>)."""
import numpy as np
from scipy import stats
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import mean_absolute_error, precision_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from ch01_common import SEED, load_bike_day, load_dksf_train, load_sms, load_telco

print("=== Exercise 1: review length (chars) per label ===")
df = load_dksf_train()
df["chars"] = df["text"].str.len()
names = {0: "negative", 1: "positive", 2: "neutral"}
for label, g in df.groupby("label"):
    v = g["chars"].to_numpy()
    print(f"{names[label]:9s} n={len(v):5d} mean={v.mean():6.1f} median={np.median(v):5.1f} "
          f"MAD={stats.median_abs_deviation(v):5.1f}")

print("\n=== Exercise 2: Bayes for the word 'urgent' in SMS ===")
sms = load_sms()
has = sms["text"].str.contains("urgent", case=False)
spam = sms["y"] == 1
prior = spam.mean()
like_spam = (has & spam).sum() / spam.sum()
like_ham = (has & ~spam).sum() / (~spam).sum()
post = like_spam * prior / (like_spam * prior + like_ham * (1 - prior))
print(f"P(urgent|spam)={like_spam:.4f} P(urgent|ham)={like_ham:.4f}")
print(f"Bayes P(spam|urgent)={post:.4f}  direct count={(has & spam).sum() / has.sum():.4f}  (n with 'urgent'={has.sum()})")

print("\n=== Exercise 3: the lowest threshold with precision >= 0.70 (Telco) ===")
telco = load_telco()
X = telco[["tenure", "MonthlyCharges", "TotalCharges", "SeniorCitizen"]].fillna(0.0)
y = (telco["Churn"] == "Yes").astype(int)
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, stratify=y, random_state=SEED)
proba = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)).fit(Xtr, ytr).predict_proba(Xte)[:, 1]
for t in np.arange(0.30, 0.801, 0.05):
    pred = (proba >= t).astype(int)
    p = precision_score(yte, pred, zero_division=0)
    print(f"t={t:.2f} precision={p:.3f} flagged={pred.sum()}")
    if p >= 0.70:
        print(f"-> first threshold on this grid with precision >= 0.70: {t:.2f}")
        break

print("\n=== Exercise 4: a third baseline, mean of the last 7 days (bike, last 60 days) ===")
bike = load_bike_day()
y_all = bike["cnt"].to_numpy(dtype=float)
train, test = y_all[:-60], y_all[-60:]
hist = np.concatenate([train, test])
avg7 = np.array([hist[i - 7:i].mean() for i in range(len(train), len(hist))])
naive = hist[len(train) - 1:-1]
scale = np.abs(np.diff(train)).mean()
for name, f in [("naive", naive), ("mean of last 7 days", avg7)]:
    mae = mean_absolute_error(test, f)
    print(f"{name:20s} MAE={mae:7.1f} MASE={mae / scale:.3f}")

"""Chapter 01, part E: classification and regression metrics, baselines, seasonality."""
import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (average_precision_score, confusion_matrix, f1_score,
                             mean_absolute_error, precision_score, recall_score,
                             roc_auc_score, root_mean_squared_error)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from ch01_common import SEED, load_bike_day, load_sms, load_telco

print("--- accuracy lies under imbalance (SMS spam) ---")
sms = load_sms()
print(f"spam share={sms.y.mean():.3f}; 'always say ham' accuracy={(sms.y == 0).mean():.3f}, spam found=0")

print("\n--- a tiny confusion matrix, by hand and by sklearn ---")
y_true = np.array([1, 1, 1, 1, 0, 0, 0, 0, 0, 0])
y_pred = np.array([1, 1, 0, 0, 1, 0, 0, 0, 0, 0])
tn, fp, fn, tp = confusion_matrix(y_true, y_pred).ravel()
print(f"TP={tp} FP={fp} FN={fn} TN={tn}")
print(f"precision = TP/(TP+FP) = {tp}/{tp + fp} = {tp / (tp + fp):.3f}   (sklearn {precision_score(y_true, y_pred):.3f})")
print(f"recall    = TP/(TP+FN) = {tp}/{tp + fn} = {tp / (tp + fn):.3f}   (sklearn {recall_score(y_true, y_pred):.3f})")
p, r = tp / (tp + fp), tp / (tp + fn)
print(f"F1 = 2PR/(P+R) = {2 * p * r / (p + r):.3f}   (sklearn {f1_score(y_true, y_pred):.3f})")

print("\n--- Telco churn: baseline vs logistic regression ---")
telco = load_telco()
X = telco[["tenure", "MonthlyCharges", "TotalCharges", "SeniorCitizen"]].fillna(0.0)
y = (telco["Churn"] == "Yes").astype(int)
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, stratify=y, random_state=SEED)
base = DummyClassifier(strategy="most_frequent").fit(Xtr, ytr)
print(f"majority-class baseline: accuracy={base.score(Xte, yte):.3f} recall={recall_score(yte, base.predict(Xte)):.3f}")
model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)).fit(Xtr, ytr)
proba = model.predict_proba(Xte)[:, 1]
print(f"ROC-AUC={roc_auc_score(yte, proba):.3f}  PR-AUC(average precision)={average_precision_score(yte, proba):.3f}  "
      f"(PR-AUC of a random model = churn rate = {yte.mean():.3f})")
print("threshold  precision  recall   F1   flagged")
for t in [0.2, 0.3, 0.5, 0.7]:
    pred = (proba >= t).astype(int)
    print(f"{t:9.1f}  {precision_score(yte, pred):9.3f}  {recall_score(yte, pred):6.3f}  "
          f"{f1_score(yte, pred):.3f}  {pred.sum():6d}")

print("\n--- regression metrics on 4 numbers, by hand ---")
actual = np.array([100.0, 120.0, 80.0, 110.0])
forecast = np.array([90.0, 130.0, 85.0, 100.0])
err = forecast - actual
print("errors:", err)
print(f"MAE  = mean|e|          = {np.abs(err).mean():.2f}  (sklearn {mean_absolute_error(actual, forecast):.2f})")
print(f"RMSE = sqrt(mean(e^2))  = {np.sqrt((err ** 2).mean()):.2f}  (sklearn {root_mean_squared_error(actual, forecast):.2f})")
print(f"MAPE = mean(|e|/actual) = {(np.abs(err) / actual).mean() * 100:.2f}%")
print(f"WAPE = sum|e|/sum(actual) = {np.abs(err).sum() / actual.sum() * 100:.2f}%")
naive_scale = np.abs(np.diff(actual)).mean()  # in-sample error of 'repeat the previous value'
print(f"MASE = MAE / naive MAE = {np.abs(err).mean():.2f} / {naive_scale:.2f} = {np.abs(err).mean() / naive_scale:.3f}")
print("MAPE trap: actual=1, forecast=11 gives", f"{abs(11 - 1) / 1 * 100:.0f}% while actual=1000, forecast=1010 gives {abs(1010 - 1000) / 1000 * 100:.0f}%")

print("\n--- baselines for a time series (daily bike rentals, last 60 days as test) ---")
bike = load_bike_day()
y_all = bike["cnt"].to_numpy(dtype=float)
train, test = y_all[:-60], y_all[-60:]
history = np.concatenate([train, test])
naive = history[len(train) - 1:-1]       # one-day-ahead: yesterday's value
seasonal = history[len(train) - 7:-7]    # one-day-ahead: same weekday last week
scale = np.abs(np.diff(train)).mean()
for name, f in [("naive (yesterday)", naive), ("seasonal naive (7 days ago)", seasonal)]:
    mae = mean_absolute_error(test, f)
    print(f"{name:28s} MAE={mae:7.1f} WAPE={np.abs(test - f).sum() / test.sum():.3f} MASE={mae / scale:.3f}")

print("\n--- seasonality and trend ---")
bike["weekday_name"] = bike["dteday"].dt.day_name()
order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
wk = bike.groupby("weekday_name")["cnt"].mean().reindex(order).round(0)
print("mean rentals by weekday:\n" + wk.to_string())
by_year = bike.groupby(bike["dteday"].dt.year)["cnt"].mean().round(0)
print("mean rentals by year:\n" + by_year.to_string())
by_month = bike.groupby(bike["dteday"].dt.month)["cnt"].mean().round(0)
print("mean rentals by month:", by_month.astype(int).tolist())

"""Chapter 01, part D: splits, leakage, overfitting, cross-validation."""
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import (KFold, StratifiedKFold, TimeSeriesSplit,
                                     cross_val_score, train_test_split)
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler
from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeClassifier

from ch01_common import SEED, load_bike_day, load_telco

telco = load_telco()
num_cols = ["tenure", "MonthlyCharges", "TotalCharges", "SeniorCitizen"]
X = telco[num_cols].fillna(0.0)
y = (telco["Churn"] == "Yes").astype(int)
print(f"telco rows={len(X)}  churn rate={y.mean():.3f}")

print("\n--- train / validation / test (60/20/20), stratified ---")
X_tmp, X_test, y_tmp, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=SEED)
X_train, X_val, y_train, y_val = train_test_split(X_tmp, y_tmp, test_size=0.25, stratify=y_tmp, random_state=SEED)
for name, part in [("train", y_train), ("val", y_val), ("test", y_test)]:
    print(f"{name:5s} n={len(part):4d} churn rate={part.mean():.3f}")

print("\n--- overfitting: tree depth vs accuracy ---")
print("depth  train_acc  val_acc")
for depth in [1, 2, 4, 8, 16, None]:
    tree = DecisionTreeClassifier(max_depth=depth, random_state=SEED).fit(X_train, y_train)
    print(f"{str(depth):>5}  {tree.score(X_train, y_train):9.3f}  {tree.score(X_val, y_val):7.3f}")

print("\n--- overfitting, polynomial version: 20 noisy points of a sine ---")
rng = np.random.default_rng(SEED)
xs = np.sort(rng.uniform(0, 1, 20))[:, None]
ys = np.sin(2 * np.pi * xs[:, 0]) + rng.normal(0, 0.25, 20)
xv = np.linspace(0.02, 0.98, 200)[:, None]
yv = np.sin(2 * np.pi * xv[:, 0])  # the noise-free truth
for degree in [1, 3, 15]:
    m = make_pipeline(PolynomialFeatures(degree), StandardScaler(), LinearRegression()).fit(xs, ys)
    tr = mean_absolute_error(ys, m.predict(xs))
    va = mean_absolute_error(yv, m.predict(xv))
    print(f"degree={degree:2d} train MAE={tr:.3f}  error vs truth={va:.3f}")

print("\n--- cross-validation: 5 folds ---")
model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
for name, cv in [("KFold", KFold(5, shuffle=True, random_state=SEED)),
                 ("StratifiedKFold", StratifiedKFold(5, shuffle=True, random_state=SEED))]:
    scores = cross_val_score(model, X, y, cv=cv, scoring="accuracy")
    print(f"{name:16s} folds={np.round(scores, 3)} mean={scores.mean():.3f} std={scores.std():.3f}")

print("\n--- leakage: choosing features on ALL data before splitting ---")
Xn = rng.normal(size=(100, 2000))     # 2000 columns of pure noise
yn = rng.integers(0, 2, 100)           # random labels: nothing can be learned
cv = StratifiedKFold(5, shuffle=True, random_state=SEED)
lm = LogisticRegression(max_iter=1000)
Xsel = SelectKBest(f_classif, k=20).fit_transform(Xn, yn)   # WRONG: sees the labels of every fold
wrong = cross_val_score(lm, Xsel, yn, cv=cv).mean()
right = cross_val_score(make_pipeline(SelectKBest(f_classif, k=20), lm), Xn, yn, cv=cv).mean()
print(f"leaky selection accuracy={wrong:.3f}  honest pipeline accuracy={right:.3f}  (truth: 0.5)")

print("\n--- temporal split on a time series (daily bike rentals) ---")
bike = load_bike_day()
feats = ["instant", "temp", "hum", "windspeed", "weekday", "workingday"]
Xb, yb = bike[feats], bike["cnt"]
rf = RandomForestRegressor(n_estimators=200, random_state=SEED, n_jobs=1)
shuffled = cross_val_score(rf, Xb, yb, cv=KFold(5, shuffle=True, random_state=SEED),
                           scoring="neg_mean_absolute_error")
ts = cross_val_score(rf, Xb, yb, cv=TimeSeriesSplit(5), scoring="neg_mean_absolute_error")
print(f"random KFold MAE={-shuffled.mean():.0f}   TimeSeriesSplit MAE={-ts.mean():.0f}")
print("TimeSeriesSplit folds (train rows -> test rows):")
for tr, te in TimeSeriesSplit(5).split(Xb):
    print(f"  train 0..{tr[-1]:3d} -> test {te[0]}..{te[-1]}")

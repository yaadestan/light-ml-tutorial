"""Chapter 11 exercise solutions (run: uv run python code/ch11_exercises.py)."""
import time

from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression, SGDClassifier
from sklearn.metrics import accuracy_score, brier_score_loss, f1_score, roc_auc_score
from sklearn.pipeline import make_pipeline

from ch02_common import SEED, hashed_features, load_news, normalize_fa
from ch08_data import load_telco, make_preprocessor, split_three

news = load_news()
train, test = news["train"], news["test"]
for df in (train, test):
    df["norm"] = df.title.map(normalize_fa)
train = train.drop_duplicates("norm")
test = test[~test.norm.isin(set(train.norm))].reset_index(drop=True)


def light_model():
    return make_pipeline(hashed_features(2**18),
                         SGDClassifier(loss="log_loss", alpha=1e-6, max_iter=20, tol=None, random_state=SEED))


# Exercise 1: learning curve. Does the light model still improve with more data?
print("Exercise 1: training size -> macro-F1 on test")
for n in (2_000, 10_000, 40_000, len(train)):
    sub = train.sample(n=n, random_state=SEED)
    m = light_model().fit(sub.norm, sub.y)
    print(f"  {n:>6d} titles: macro-F1 = {f1_score(test.y, m.predict(test.norm), average='macro'):.3f}")

# Exercise 2: is a +2 point accuracy gain worth a bigger model? (hypothetical numbers, plain arithmetic)
titles_per_month = 1_000_000
gain = 0.02
cost_per_error = 0.01  # invented: 1 cent of manual work per wrong title
saved = titles_per_month * gain * cost_per_error
print(f"\nExercise 2: {titles_per_month:,} titles/month, +{gain:.0%} accuracy, "
      f"{cost_per_error} per error -> saves {saved:,.0f} per month")

# Exercise 3: latency of ONE title (what an API call pays), not a batch.
model = light_model().fit(train.norm, train.y)
one = test.norm.iloc[0]
runs = 200
t0 = time.perf_counter()
for _ in range(runs):
    model.predict([one])
per_call = (time.perf_counter() - t0) / runs * 1000
print(f"\nExercise 3: single-title predict, mean of {runs} calls: {per_call:.2f} ms "
      f"(accuracy of this model on test: {accuracy_score(test.y, model.predict(test.norm)):.3f})")

# Exercise 4: where trees belong. Tabular data (Telco churn, chapter 08): logistic regression vs
# gradient boosting on the same split. Same preprocessing; the model is the only difference.
X, y = load_telco()
X_train, X_cal, X_test, y_train, y_cal, y_test = split_three(X, y)
print("\nExercise 4: Telco churn, test set")
for name, clf in [("logistic regression", LogisticRegression(max_iter=1000)),
                  ("HistGradientBoosting", HistGradientBoostingClassifier(random_state=SEED))]:
    pipe = make_pipeline(make_preprocessor(X), clf).fit(X_train, y_train)
    p = pipe.predict_proba(X_test)[:, 1]
    print(f"  {name:22s} roc_auc={roc_auc_score(y_test, p):.4f}  brier={brier_score_loss(y_test, p):.4f}")

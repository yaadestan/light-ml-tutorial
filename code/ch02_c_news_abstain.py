"""Chapter 02 / part C: confidence threshold and an 'abstain' answer for the news-title classifier."""
import numpy as np
import pandas as pd
from sklearn.linear_model import SGDClassifier
from sklearn.metrics import accuracy_score, classification_report
from sklearn.pipeline import make_pipeline

from ch02_common import SEED, hashed_features, load_dksf, load_news, normalize_fa

ALPHA = 1e-6  # chosen on the dev split in ch02_b_news_baseline.py

news = load_news()
train, dev, test = news["train"], news["dev"], news["test"]
for df in (train, dev, test):
    df["norm"] = df.title.map(normalize_fa)
train = train.drop_duplicates("norm")
in_train = set(train.norm)
dev = dev[~dev.norm.isin(in_train)].drop_duplicates("norm").reset_index(drop=True)
test = test[~test.norm.isin(in_train | set(dev.norm))].drop_duplicates("norm").reset_index(drop=True)

model = make_pipeline(
    hashed_features(2**18),
    SGDClassifier(loss="log_loss", alpha=ALPHA, max_iter=20, tol=None, random_state=SEED),
).fit(train.norm, train.y)


def answers(df):
    """Top class, its probability, and whether the top class is right."""
    proba = model.predict_proba(df.norm)
    top_class = model.classes_[proba.argmax(axis=1)]
    return top_class, proba.max(axis=1), top_class == df.y.to_numpy()


_, conf_dev, ok_dev = answers(dev)

# 1) Choose the threshold on DEV: the lowest one for which the answered titles are >= 85% right.
TARGET = 0.85
grid = np.round(np.arange(0.30, 0.99, 0.01), 2)
t_star = next((float(t) for t in grid if (conf_dev >= t).any() and ok_dev[conf_dev >= t].mean() >= TARGET), None)
if t_star is None:  # no threshold on the grid reaches the target: stop with a clear message
    raise SystemExit(f"no threshold in the grid gives accuracy >= {TARGET} on dev; lower TARGET or improve the model")
print(f"threshold chosen on dev for accuracy >= {TARGET}: {t_star:.2f}")

# 2) Report on TEST, once.
pred_test, conf_test, ok_test = answers(test)
print(f"\nTEST, no abstaining: accuracy={ok_test.mean():.3f} (majority baseline "
      f"{(test.y == train.y.value_counts().idxmax()).mean():.3f})")
print("\nthreshold  coverage  accuracy-on-answered   sent to a human")
for t in (0.0, 0.4, 0.5, 0.6, t_star, 0.8):
    keep = conf_test >= t
    print(f"{t:9.2f}  {keep.mean():8.3f}  {ok_test[keep].mean():20.3f}  {int((~keep).sum()):15d}")

keep = conf_test >= t_star
print(f"\nPer-class report on the answered test titles (threshold {t_star:.2f}):")
print(classification_report(test.y[keep], pred_test[keep], digits=3, zero_division=0))

# 3) Which classes lose most titles to abstaining?
share = pd.DataFrame({"y": test.y, "answered": keep}).groupby("y").answered.mean().round(3)
print("share of titles answered, per true class:")
print(share.sort_values().to_string())

# 4) Look at a few titles the model refuses to answer: they really are ambiguous.
rng = np.random.default_rng(SEED)
refused = np.flatnonzero(~keep)
print("\nrefused titles (true category -> best guess):")
for i in rng.choice(refused, 5, replace=False):
    print(f"  {test.category[i]} -> {pred_test[i]} ({conf_test[i]:.2f}) | {test.title[i]}")

# 5) 'other' as a real class vs abstaining: how often does the model answer 'other'?
print(f"\nanswered 'other': {(pred_test == 'other').mean():.3f} of test titles "
      f"(true share {(test.y == 'other').mean():.3f}); accuracy overall {accuracy_score(test.y, pred_test):.3f}")

# 6) Out-of-scope input: short shop/food reviews are NOT news. A good abstain rule should refuse most of them.
reviews = pd.concat(load_dksf(), ignore_index=True).text
reviews = reviews[reviews.str.len().between(20, 60)].drop_duplicates().sample(2000, random_state=SEED)
conf_reviews = model.predict_proba(reviews.map(normalize_fa)).max(axis=1)
print(f"\nreviews answered at threshold {t_star:.2f}: {(conf_reviews >= t_star).mean():.3f} "
      f"(news titles: {keep.mean():.3f}); median confidence reviews={np.median(conf_reviews):.2f}, "
      f"news={np.median(conf_test):.2f}")

"""Chapter 02 / part E2: explain ONE prediction of the hashed SMS model (weight x value per n-gram)."""
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.utils import murmurhash3_32

from ch02_common import SEED, hashed_features, load_sms

df = load_sms().drop_duplicates("text").reset_index(drop=True)
train, test = train_test_split(df, test_size=0.2, stratify=df.y, random_state=SEED)
model = make_pipeline(hashed_features(), LogisticRegression(C=10, max_iter=1000))
model.fit(train.text, train.y)
union, clf = model[0], model[-1]
coef, bias = clf.coef_.ravel(), float(clf.intercept_[0])


def explain_one(text: str, top: int = 8):
    """Return (score, rows). Each row: (block, n-gram, column, value, weight, weight*value)."""
    x = union.transform([text]).tocsr()          # 1 x (2 * n_features), the model's real input
    rows, offset = [], 0
    for block, vec in union.transformer_list:
        n = vec.n_features
        for gram in sorted(set(vec.build_analyzer()(text))):   # the same n-grams the vectorizer made
            # Re-hash the n-gram exactly like HashingVectorizer does (murmur3, seed 0, abs, modulo).
            col = offset + abs(murmurhash3_32(gram, seed=0, positive=False)) % n
            value = float(x[0, col])
            rows.append((block, gram, col, value, float(coef[col]), float(coef[col]) * value))
        offset += n
    # Two n-grams can collide in one column; keep each column once (the sum below stays exact).
    seen, uniq = set(), []
    for r in rows:
        if r[2] not in seen:
            seen.add(r[2])
            uniq.append(r)
    uniq.sort(key=lambda r: -abs(r[5]))
    score = bias + sum(r[5] for r in uniq)
    return score, uniq[:top], uniq


if __name__ == "__main__":
    pick = test[(test.y == 1) & (test.text.str.len() < 110)]
    for p, text in zip(model.predict_proba(pick.text)[:, 1], pick.text):
        if 0.9 < p < 0.99:
            break
    print("message:", text)
    score, top, allrows = explain_one(text)
    p_hand = 1 / (1 + np.exp(-score))
    print(f"intercept={bias:+.3f} | sum of weight*value={score - bias:+.3f} | score={score:+.3f} "
          f"| probability(spam) by hand={p_hand:.3f} | predict_proba={model.predict_proba([text])[0, 1]:.3f}")
    print(f"columns hit: {len(allrows)} | check decision_function: {float(model.decision_function([text])[0]):+.3f}")
    print("\nblock  n-gram            column   value   weight  weight*value")
    for block, gram, col, value, w, c in top:
        print(f"{block:5s}  {gram!r:16s} {col:7d}  {value:.3f}  {w:+.3f}  {c:+.3f}")

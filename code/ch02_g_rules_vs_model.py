"""Chapter 02 / part G: hand-written rules vs the model. Disagreements are settled by MEASURED precision."""
import re

import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline

from ch02_common import SEED, hashed_features, load_sms

df = load_sms().drop_duplicates("text").reset_index(drop=True)
rest, test = train_test_split(df, test_size=0.2, stratify=df.y, random_state=SEED)
train, val = train_test_split(rest, test_size=0.25, stratify=rest.y, random_state=SEED)

RULES = {
    "money_word": re.compile(r"\b(?:free|win|won|prize|claim|cash|guaranteed|urgent)\b", re.I),
    "pound_amount": re.compile(r"£\s?\d+"),
    "short_code": re.compile(r"\b\d{5}\b"),
    "url": re.compile(r"(?:www\.|https?://)", re.I),
    "call_number": re.compile(r"\bcall\b.*\b\d{9,}\b", re.I),
}


def rule_hits(texts: pd.Series) -> pd.DataFrame:
    return pd.DataFrame({name: texts.str.contains(rx) for name, rx in RULES.items()})


# 1) Measure every rule on the validation set (never on test).
hits_val = rule_hits(val.text)
print("rule              fires  precision  recall(spam)")
for name in RULES:
    fired = hits_val[name]
    prec = val.y[fired].mean() if fired.any() else float("nan")
    rec = fired[val.y == 1].mean()
    print(f"{name:16s} {int(fired.sum()):5d}  {prec:9.3f}  {rec:.3f}")

# 2) Combine: a message is 'rule spam' if a rule with precision >= 0.9 on validation fires.
good = [n for n in RULES if hits_val[n].any() and val.y[hits_val[n]].mean() >= 0.9]
print("rules kept (precision >= 0.9 on validation):", good)

model = make_pipeline(hashed_features(), LogisticRegression(C=10, max_iter=1000))
model.fit(train.text, train.y)


def frame(part: pd.DataFrame) -> pd.DataFrame:
    out = part.copy()
    out["rule"] = rule_hits(part.text)[good].any(axis=1).astype(int)
    out["model"] = (model.predict_proba(part.text)[:, 1] >= 0.5).astype(int)
    return out


v, t = frame(val), frame(test)

# 3) Disagreement table on validation: in each (rule, model) cell, what share is really spam?
cells = v.groupby(["rule", "model"]).y.agg(n="size", spam_share="mean")
print("\nvalidation cells (rule, model):\n", cells.round(3))

# Decision per cell = majority label observed on validation (spam_share > 0.5).
verdict = (cells.spam_share > 0.5).astype(int).to_dict()
t["combined"] = [verdict.get((r, m), m) for r, m in zip(t.rule, t.model)]


def report(name: str, pred) -> None:
    tp = int(((pred == 1) & (t.y == 1)).sum())
    fp = int(((pred == 1) & (t.y == 0)).sum())
    fn = int(((pred == 0) & (t.y == 1)).sum())
    print(f"{name:10s} precision={tp / (tp + fp):.3f} recall={tp / (tp + fn):.3f} (tp={tp}, fp={fp}, fn={fn})")


print("\nTEST set:")
report("rules", t.rule)
report("model", t.model)
report("combined", t.combined)
print("\ntest disagreements:", int((t.rule != t.model).sum()), "messages; examples:")
for _, row in t[t.rule != t.model].head(4).iterrows():
    print(f"  rule={row.rule} model={row.model} truth={row.y} | {row.text[:70]!r}")

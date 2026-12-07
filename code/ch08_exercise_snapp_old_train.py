"""Chapter 08 - exercise 4: what if the model was trained on OLD reviews (2018-2019)?

Run: uv run python code/ch08_exercise_snapp_old_train.py
We test on the same 2024-2025 slice as the chapter and look at calibration, with and without
re-calibrating on the 2023 slice.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.calibration import CalibratedClassifierCV
from sklearn.feature_extraction.text import HashingVectorizer
from sklearn.frozen import FrozenEstimator
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, log_loss, roc_auc_score
from sklearn.pipeline import make_pipeline

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ch08_snapp_data import load_labeled, time_split  # noqa: E402
from common import SEED  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
df = load_labeled()
parts = time_split(df)
old = df[(df.created >= "2018-01-01") & (df.created < "2020-01-01")]
old = old.sample(n=min(80_000, len(old)), random_state=SEED)
print(f"old training slice 2018-2019: n={len(old):,}  unhappy share={old.y.mean():.3f}")

for name, train in [("trained on 2021-2022 (chapter)", parts["train"]), ("trained on 2018-2019 (old)", old)]:
    model = make_pipeline(
        HashingVectorizer(analyzer="char_wb", ngram_range=(2, 4), n_features=2**18, alternate_sign=False),
        LogisticRegression(C=3.0, max_iter=300),
    ).fit(train.text.to_numpy(), train.y.to_numpy())
    x_te, y_te = parts["test"].text.to_numpy(), parts["test"].y.to_numpy()
    raw = model.predict_proba(x_te)[:, 1]
    cal = CalibratedClassifierCV(FrozenEstimator(model), method="sigmoid")
    cal.fit(parts["cal"].text.to_numpy(), parts["cal"].y.to_numpy())
    fixed = cal.predict_proba(x_te)[:, 1]
    print(f"\n{name}  (real unhappy share on test: {y_te.mean():.3f})")
    print(f"  raw       brier={brier_score_loss(y_te, raw):.4f} logloss={log_loss(y_te, raw):.4f} "
          f"roc_auc={roc_auc_score(y_te, raw):.4f} mean p={raw.mean():.3f}")
    print(f"  + sigmoid brier={brier_score_loss(y_te, fixed):.4f} logloss={log_loss(y_te, fixed):.4f} "
          f"roc_auc={roc_auc_score(y_te, fixed):.4f} mean p={fixed.mean():.3f}")

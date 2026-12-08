"""The model that is actually served: read ONLY model.json (pruned, int8 weights), like the TypeScript service does."""
from __future__ import annotations

import json

import numpy as np

import plib


class ServedModel:
    """Duck-types `predict_proba(X)` of a scikit-learn classifier, but with the exported (deployed) weights."""

    def __init__(self, path=None):
        art = json.loads((path or plib.OUT / "model.json").read_text(encoding="utf-8"))
        self.threshold = art["threshold"]
        self.intercept = art["intercept"]
        self.dense = np.zeros(art["nFeatures"])
        self.dense[art["index"]] = np.array(art["q"]) * art["scale"]       # dequantized int8 weights

    def predict_proba(self, X) -> np.ndarray:
        p = 1 / (1 + np.exp(-(X @ self.dense + self.intercept)))
        return np.column_stack([1 - p, p])

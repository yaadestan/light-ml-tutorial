"""Chapter 01, part F: one picture for underfitting / good fit / overfitting."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler

from ch01_common import SEED

rng = np.random.default_rng(SEED)
xs = np.sort(rng.uniform(0, 1, 20))[:, None]
ys = np.sin(2 * np.pi * xs[:, 0]) + rng.normal(0, 0.25, 20)
grid = np.linspace(0, 1, 300)[:, None]

fig, axes = plt.subplots(1, 3, figsize=(12, 3.4), sharey=True)
for ax, (degree, title) in zip(axes, [(1, "degree 1: underfitting (high bias)"),
                                      (3, "degree 3: about right"),
                                      (15, "degree 15: overfitting (high variance)")]):
    m = make_pipeline(PolynomialFeatures(degree), StandardScaler(), LinearRegression()).fit(xs, ys)
    ax.scatter(xs[:, 0], ys, color="#444", s=18, label="training points")
    ax.plot(grid[:, 0], np.sin(2 * np.pi * grid[:, 0]), color="#2a9d8f", lw=1.5, label="truth")
    ax.plot(grid[:, 0], m.predict(grid), color="#e76f51", lw=2, label="model")
    ax.set_title(title, fontsize=10)
    ax.set_ylim(-1.8, 1.8)
axes[0].legend(fontsize=8)
fig.tight_layout()
dest = Path(__file__).resolve().parent.parent / "figures" / "ch01_bias_variance.png"
dest.parent.mkdir(exist_ok=True)
fig.savefig(dest, dpi=110)
print("saved", dest.name)

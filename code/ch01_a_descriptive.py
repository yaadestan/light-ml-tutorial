"""Chapter 01, part A: descriptive statistics on Persian review lengths."""
import numpy as np
import pandas as pd
from scipy import stats

from ch01_common import SEED, load_dksf_train

df = load_dksf_train()
df["words"] = df["text"].str.split().str.len()
print("rows:", len(df))
print("label counts:\n", df["label"].value_counts().sort_index().to_string())

x = df["words"].to_numpy()
print("\n--- mean vs median (words per review) ---")
print(f"mean={x.mean():.2f} median={np.median(x):.1f} max={x.max()}")

print("\n--- spread ---")
print(f"variance={x.var(ddof=1):.1f} std={x.std(ddof=1):.2f}")
q1, q2, q3 = np.percentile(x, [25, 50, 75])
print(f"quartiles: {q1} {q2} {q3}  IQR={q3 - q1}")
print("p90 / p99:", np.percentile(x, [90, 99]))
mad = stats.median_abs_deviation(x)
print(f"MAD (raw)={mad}  MAD scaled for normal={stats.median_abs_deviation(x, scale='normal'):.2f}")
print(f"10% trimmed mean={stats.trim_mean(x, 0.1):.2f}")

print("\n--- breakdown point: one wild value ---")
rng = np.random.default_rng(SEED)
small = rng.integers(8, 14, size=11).astype(float)  # eleven typical values
dirty = np.append(small, 100000.0)
for name, arr in [("clean", small), ("with one 100000", dirty)]:
    print(f"{name:16s} mean={arr.mean():10.1f} median={np.median(arr):5.1f} "
          f"std={arr.std(ddof=1):10.1f} MAD={stats.median_abs_deviation(arr):4.1f}")

print("\n--- shape: skewness ---")
print(f"skew(words)={stats.skew(x):.2f}  skew(log1p(words))={stats.skew(np.log1p(x)):.2f}")
counts, edges = np.histogram(x, bins=[0, 5, 10, 20, 40, 80, 160, 10_000])
for c, lo, hi in zip(counts, edges[:-1], edges[1:]):
    print(f"{int(lo):>5}-{int(hi):<6} {'#' * int(60 * c / counts.max()):60s} {c}")

print("\n--- a normal sample for comparison ---")
n = rng.normal(100, 15, 10000)
print(f"mean={n.mean():.1f} median={np.median(n):.1f} skew={stats.skew(n):.2f}")
within = np.mean(np.abs(n - n.mean()) < n.std())
print(f"share within 1 std: {within:.3f} (theory 0.683)")

print("\n--- counts: Poisson-like (exclamation marks per review) ---")
ex = df["text"].str.count("!")
print(f"mean={ex.mean():.3f} var={ex.var():.3f}  (Poisson would have mean ~ var)")
pz = rng.poisson(ex.mean(), len(ex))
print(f"a true Poisson sample with the same mean: mean={pz.mean():.3f} var={pz.var(ddof=1):.3f}")
print("-> variance >> mean means 'overdispersed': a few reviews scream a lot")

print("\n--- correlation: Pearson vs Spearman ---")
df["chars"] = df["text"].str.len()
print(f"words vs chars   pearson={df.words.corr(df.chars):.3f} spearman={df.words.corr(df.chars, method='spearman'):.3f}")
a = np.arange(1, 31, dtype=float)
b = np.exp(a / 5)  # perfectly monotonic but curved
print(f"monotonic curve  pearson={np.corrcoef(a, b)[0, 1]:.3f} spearman={stats.spearmanr(a, b).statistic:.3f}")
b2 = b.copy(); b2[-1] = -500.0   # one corrupted point
print(f"curve + 1 outlier pearson={np.corrcoef(a, b2)[0, 1]:.3f} spearman={stats.spearmanr(a, b2).statistic:.3f}")
print("length vs label (0 neg, 1 pos, 2 neu), mean words:")
print(df.groupby("label")["words"].mean().round(2).to_string())

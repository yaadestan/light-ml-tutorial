"""Chapter 00a, part B: numpy arrays, vectorization, broadcasting, boolean masks.
Run:  uv run python code/ch00a_b_numpy.py
"""
import time

import numpy as np

rng = np.random.default_rng(42)  # modern seeded generator (use this, not np.random.seed)

# 1) array basics
a = np.array([3, 1, 4, 1, 5, 9, 2, 6])
print("a:", a, "| dtype:", a.dtype, "| shape:", a.shape)
print("mean/median/std:", a.mean(), np.median(a), round(a.std(), 3))
print("a * 2:", a * 2, "(applies to every element, no loop)")

# 2) vectorization vs python loop
x = rng.normal(size=1_000_000)
t0 = time.perf_counter()
s_loop = 0.0
for v in x:
    s_loop += v * v
t_loop = time.perf_counter() - t0
t0 = time.perf_counter()
s_vec = float(np.dot(x, x))
t_vec = time.perf_counter() - t0
print(f"sum of squares equal: {np.isclose(s_loop, s_vec)} | loop is ~{t_loop / t_vec:.0f}x slower (varies by machine)")

# 3) boolean masks (like arr.filter, but vectorized)
temps = np.array([12.5, 31.0, 18.2, 40.1, 25.0])
mask = temps > 20
print("mask:", mask, "| selected:", temps[mask], "| count:", mask.sum())
temps_fixed = np.where(temps > 35, 35.0, temps)  # clip outliers
print("clipped at 35:", temps_fixed)

# 4) broadcasting: shapes (3,1) and (1,4) combine into (3,4)
rows = np.array([[1], [2], [3]])
cols = np.array([[10, 20, 30, 40]])
print("broadcast (3,1)+(1,4):\n", rows + cols)

# 5) a real use: standardize every column of a matrix with one expression
m = rng.normal(loc=[0, 100, 5], scale=[1, 20, 0.5], size=(1000, 3))
z = (m - m.mean(axis=0)) / m.std(axis=0)  # (1000,3) - (3,) broadcasts over rows
print("column means after:", z.mean(axis=0).round(6), "| stds:", z.std(axis=0).round(6))

# 6) axis: axis=0 collapses rows (per column), axis=1 collapses columns (per row)
print("axis=0 sums:", np.array([[1, 2], [3, 4]]).sum(axis=0), "| axis=1 sums:", np.array([[1, 2], [3, 4]]).sum(axis=1))

# 7) NaN is contagious; use nan-aware functions
w = np.array([1.0, np.nan, 3.0])
print("mean:", w.mean(), "| nanmean:", np.nanmean(w))

# 8) a boolean mean is a proportion; ddof: population (0, numpy default) vs sample (1, pandas default)
print("share of temps above 20:", np.mean(temps > 20), "(True counts as 1, False as 0)")
small = np.array([2.0, 4.0, 6.0])
print("std ddof=0:", round(small.std(), 3), "| ddof=1:", round(small.std(ddof=1), 3))

# 9) sklearn wants a 2-D X (rows = samples, columns = features): [:, None] adds the column axis
v = np.array([1.0, 2.0, 3.0])
print("shape before/after [:, None]:", v.shape, v[:, None].shape)

# 10) floats in ranges: arange EXCLUDES the stop, so to include 0.80 put the stop a little past it
print("stop=0.80 :", len(np.arange(0.30, 0.80, 0.05)), "values, last", round(np.arange(0.30, 0.80, 0.05)[-1], 2))
grid = np.arange(0.30, 0.801, 0.05)
print("stop=0.801:", len(grid), "values, last", round(grid[-1], 2), "| raw last value:", grid[-1], "| == 0.8:", grid[-1] == 0.8)

"""Chapter 07 (part 1) - quantiles by hand, interpolation methods, robust summaries.

Run from the project root:  uv run python code/ch07_quantiles_basics.py
No download needed: tiny hand-made numbers.
"""
import numpy as np
import pandas as pd
from scipy import stats
from scipy.stats import mstats

from ch07_nice import nice_ceiling

# Weekly kWh of one household; the 5th value is a holiday week (house empty).
weeks = np.array([52.0, 48.0, 55.0, 50.0, 4.0, 51.0, 49.0, 53.0, 47.0, 54.0])

print("sorted:", np.sort(weeks))
print(f"mean            = {weeks.mean():.2f}")
print(f"median          = {np.median(weeks):.2f}")
print(f"10% trimmed mean= {stats.trim_mean(weeks, 0.1):.2f}")
print(f"winsorized mean = {mstats.winsorize(weeks, limits=(0.1, 0.1)).mean():.2f}")
mad = stats.median_abs_deviation(weeks, scale="normal")  # MAD * 1.4826
print(f"robust sigma (scaled MAD) = {mad:.2f}   plain std = {weeks.std(ddof=1):.2f}")

# P80 by the default method, and what 'method=' changes on a tiny sample.
print("\nP80 with different methods (numpy):")
for m in ["linear", "lower", "higher", "nearest", "midpoint", "inverted_cdf", "weibull"]:
    print(f"  {m:<13} {np.quantile(weeks, 0.8, method=m):.2f}")

# pandas: only 'interpolation' (linear, lower, higher, midpoint, nearest).
s = pd.Series(weeks)
print("\npandas P80 linear:", round(s.quantile(0.8), 2), " higher:", s.quantile(0.8, interpolation="higher"))

# 'mean + 2 sigma' vs P80 on data with an outlier week.
print(f"\nmean + 2*std       = {weeks.mean() + 2 * weeks.std(ddof=1):.2f}")
print(f"median + 0.84*MADs = {np.median(weeks) + 0.8416 * mad:.2f}   (normal P80 with robust sigma)")
print(f"empirical P80      = {np.quantile(weeks, 0.8):.2f}")

# Nice rounding: round UP to a multiple of a friendly 1-2-5 step (see ch07_nice.py).

print("\nnice_ceiling examples:")
for v in [0.87, 3.2, 17.4, 53.2, 61.6, 94.0, 101.0, 1234.0]:
    print(f"  {v:>7} -> {nice_ceiling(v):g}")

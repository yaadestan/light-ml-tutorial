"""Chapter 04 - code behind the exercise solutions."""
from __future__ import annotations

import numpy as np
from scipy.stats import median_abs_deviation

from ch04_b_detectors import BUDGET, inject, load, merge_alerts, recall, split
from common import SEED


def exercise_1(last: float = 95.0) -> None:
    x = np.array([10, 11, 9, 10, 12, 10, 11, last])
    z = (x - x.mean()) / x.std(ddof=1)
    med, mad = np.median(x), median_abs_deviation(x, scale="normal")
    rz = (x - med) / mad
    print(f"last value = {last:g}:  classic z = {z[-1]:.2f}   robust z = {rz[-1]:.1f}   (median={med}, scaled MAD={mad:.3f})")


def evaluate(bucket: str, robust: bool = True, log: bool = False, corrupt: bool = False, fixed: float | None = None) -> None:
    """Threshold = 99.9th percentile on the calibration year (or a fixed z), then +80 spikes and false alerts."""
    df = load()
    if corrupt:   # a stuck sensor: two winter weeks of 400 ug/m3 inside the FIT period
        bad = (df.timestamp >= "2015-01-05") & (df.timestamp < "2015-01-19")
        df.loc[bad, "pm25"] = 400.0
    fit, calib, test = split(df)
    f = (lambda v: np.log(v)) if log else (lambda v: v)
    g = fit.assign(v=f(fit.pm25)).groupby(bucket).v
    if robust:
        center, scale = g.median(), g.apply(lambda s: median_abs_deviation(s, scale="normal"))
    else:
        center, scale = g.mean(), g.std()
    scale = scale.clip(lower=0.05 if log else 1.0)
    score = lambda d: ((f(d.pm25) - d[bucket].map(center).fillna(center.median())) / d[bucket].map(scale).fillna(scale.median())).abs()
    thr = fixed if fixed is not None else float(np.nanquantile(score(calib), BUDGET))
    weeks = (test.timestamp.max() - test.timestamp.min()).days / 7
    fa = len(merge_alerts(test.timestamp[score(test) > thr])) / weeks
    inj, spans = inject(test, length=1, size=80, n=40, seed=SEED)
    rec = recall(merge_alerts(inj.timestamp[score(inj) > thr]), spans)
    kind = ("median/MAD" if robust else "mean/std") + (" on log" if log else "")
    tag = "  (fit period contains a stuck sensor)" if corrupt else ""
    print(f"bucket={bucket:3s} {kind:18s} thr={thr:5.2f}  false alerts/week={fa:.2f}  recall of +80 spikes={rec:.2f}{tag}")


if __name__ == "__main__":
    print("Exercise 1");  exercise_1()
    print("Exercise 1, variant with 60");  exercise_1(60.0)
    print("\nExercise 2: mean/std instead of median/MAD, clean fit period and corrupted one")
    evaluate("hm");                           evaluate("hm", robust=False)
    evaluate("hm", corrupt=True);             evaluate("hm", robust=False, corrupt=True)
    print("\nExercise 2b: the same four runs with a FIXED threshold z > 4 (no calibration)")
    evaluate("hm", fixed=4.0);                evaluate("hm", robust=False, fixed=4.0)
    evaluate("hm", corrupt=True, fixed=4.0);  evaluate("hm", robust=False, corrupt=True, fixed=4.0)
    print("\nExercise 3: the weekday matters little, the month matters a lot")
    evaluate("hw");  evaluate("hm")
    print("\nExercise 4: scoring on log(pm25)")
    evaluate("hm", log=True)

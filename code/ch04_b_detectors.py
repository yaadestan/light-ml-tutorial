"""Chapter 04 - robust anomaly detection on the real Tehran hourly PM2.5 series.

The series has no labels, so we evaluate with INJECTED anomalies whose time, size and
shape we choose (known truth), plus the false alarms on the untouched real test data.
Temporal split:  fit 2013-03-21..2018-03-20  ->  calibration 2018-03-21..2019-03-20  ->  test 2019-03-21..
Every detector gets the same label-free alarm budget: the threshold is the 99.9th
percentile of its own scores on the calibration year (about 9 flagged hours per year).
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import median_abs_deviation
from sklearn.ensemble import IsolationForest

from ch04_pm25 import load_pm25_hourly
from common import SEED

FIT_START = pd.Timestamp("2013-03-21")   # 2011-2012 has ~10% missing hours, we start after it
FIT_END = pd.Timestamp("2018-03-21")
CALIB_END = pd.Timestamp("2019-03-21")
BUDGET = 0.999                            # calibration quantile used as threshold
MERGE_GAP = pd.Timedelta("3h")            # flagged hours closer than 3 h form ONE alert
SPACING = 72                              # injected events are at least 72 h apart


def load() -> pd.DataFrame:
    df = load_pm25_hourly()
    df = df[df.timestamp >= FIT_START].dropna(subset=["pm25"]).reset_index(drop=True)
    df["hour"] = df.timestamp.dt.hour
    df["dow"] = df.timestamp.dt.day_of_week          # 0 = Monday
    df["month"] = df.timestamp.dt.month
    df["hw"] = df.dow * 24 + df.hour                 # bucket: weekday x hour = 168 buckets
    df["hm"] = (df.month - 1) * 24 + df.hour         # bucket: month x hour   = 288 buckets
    return df


def split(df: pd.DataFrame):
    fit = df[df.timestamp < FIT_END]
    calib = df[(df.timestamp >= FIT_END) & (df.timestamp < CALIB_END)]
    test = df[df.timestamp >= CALIB_END].reset_index(drop=True)
    return fit, calib, test


def make_detectors(fit: pd.DataFrame) -> dict:
    """Each detector is a function: DataFrame -> anomaly score (bigger = more anomalous)."""
    mu, sd = fit.pm25.mean(), fit.pm25.std()
    med = fit.pm25.median()
    mad = median_abs_deviation(fit.pm25, scale="normal")  # 1.4826 * MAD, comparable to a std
    dets = {
        "A global z (mean/std)": lambda d: ((d.pm25 - mu) / sd).abs(),
        "B global robust z": lambda d: ((d.pm25 - med) / mad).abs(),
    }
    for key, label in [("hw", "C robust z, weekday x hour"), ("hm", "D robust z, month x hour")]:
        g = fit.groupby(key).pm25
        bmed = g.median()
        bmad = g.apply(lambda s: median_abs_deviation(s, scale="normal")).clip(lower=1.0)
        # a bucket never seen in fit would map to NaN (and a NaN threshold silences every alert):
        # fall back to the global median/MAD for such buckets
        dets[label] = lambda d, k=key, m=bmed, s=bmad: ((d.pm25 - d[k].map(m).fillna(med)) / d[k].map(s).fillna(mad)).abs()
    feats = lambda d: d[["pm25", "hour", "dow", "month"]].to_numpy()
    forest = IsolationForest(n_estimators=200, random_state=SEED).fit(feats(fit))
    dets["E IsolationForest (raw)"] = lambda d: pd.Series(-forest.score_samples(feats(d)), index=d.index)
    return dets


def merge_alerts(times: pd.Series) -> list[tuple[pd.Timestamp, pd.Timestamp]]:
    out: list[list[pd.Timestamp]] = []
    for t in times:
        if out and t - out[-1][1] <= MERGE_GAP:
            out[-1][1] = t
        else:
            out.append([t, t])
    return [(a, b) for a, b in out]


def inject(test: pd.DataFrame, length: int, size: float, n: int, seed: int):
    """Add `size` ug/m3 to `length` consecutive hours at n random places; return (copy, spans)."""
    rng = np.random.default_rng(seed)
    # `length` rows must really be `length` consecutive hours: skip starts that cross a gap in the series
    ts = test.timestamp.to_numpy()
    contiguous = (ts[length - 1:] - ts[: len(ts) - length + 1]) == np.timedelta64(length - 1, "h")
    starts: list[int] = []
    for i in rng.permutation(len(test) - length):
        if contiguous[i] and all(abs(i - s) >= SPACING for s in starts):
            starts.append(int(i))
        if len(starts) == n:
            break
    out = test.copy()
    spans = []
    for s in sorted(starts):
        out.iloc[s : s + length, out.columns.get_loc("pm25")] += size  # positional: no index assumptions
        spans.append((test.timestamp.iloc[s], test.timestamp.iloc[s + length - 1]))
    return out, spans


def recall(alerts, spans) -> float:
    hit = sum(any(a <= e and b >= s for a, b in alerts) for s, e in spans)
    return hit / len(spans)


def threshold_for_budget(scores: np.ndarray, times: pd.Series, max_alerts: int) -> float:
    """A threshold whose number of merged alerts on the clean series is <= max_alerts (bisection).

    Lowering the threshold usually adds alerts, but it can also MERGE two alerts into one, so the
    count is not strictly monotone. The bisection therefore keeps `hi` always feasible (count <= max_alerts)
    and returns a threshold close to the smallest feasible one, not a guaranteed minimum.
    """
    lo, hi = float(scores.min()), float(scores.max())
    for _ in range(50):
        mid = (lo + hi) / 2
        if len(merge_alerts(times[scores > mid])) > max_alerts:
            lo = mid
        else:
            hi = mid
    return hi


def main() -> None:
    df = load()
    fit, calib, test = split(df)
    weeks = (test.timestamp.max() - test.timestamp.min()).days / 7
    print(f"fit rows={len(fit)}  calibration rows={len(calib)}  test rows={len(test)}  test weeks={weeks:.0f}")
    print(f"pm25 in fit period: median={fit.pm25.median():.1f}  scaled MAD={median_abs_deviation(fit.pm25, scale='normal'):.1f}  "
          f"mean={fit.pm25.mean():.1f}  std={fit.pm25.std():.1f}")

    print(f"median pm25 by period: fit {fit.pm25.median():.1f}, calibration {calib.pm25.median():.1f}, test {test.pm25.median():.1f}")
    dets = make_detectors(fit)
    scenarios = [("spike 1h +40", 1, 40), ("spike 1h +80", 1, 80), ("spike 1h +160", 1, 160),
                 ("burst 6h +20", 6, 20), ("burst 6h +40", 6, 40)]
    budget = round(0.1 * weeks)  # 0.1 false alerts per week = about one per 10 weeks
    print(f"\n1) Same false-alert budget for everybody: {budget} alerts in {weeks:.0f} weeks on the real test data")
    print(f"{'detector':30s} {'thr':>6s} " + " ".join(f"{n:>14s}" for n, _, _ in scenarios))
    for name, fn in dets.items():
        scores = fn(test).to_numpy()
        thr = threshold_for_budget(scores, test.timestamp, budget)
        row = f"{name:30s} {thr:6.2f} "
        for i, (_, length, size) in enumerate(scenarios):
            injected, spans = inject(test, length, size, n=40, seed=SEED + i)
            alerts = merge_alerts(injected.timestamp[fn(injected) > thr])
            row += f"{recall(alerts, spans):14.2f} "
        print(row)

    print("\n2) A deployable rule: threshold = 99.9th percentile of the calibration year (no test data used)")
    print(f"{'detector':30s} {'thr':>6s} {'false alerts/week':>18s}")
    for name, fn in dets.items():
        thr = float(np.nanquantile(fn(calib), BUDGET))
        n_alerts = len(merge_alerts(test.timestamp[fn(test) > thr]))
        print(f"{name:30s} {thr:6.2f} {n_alerts / weeks:18.2f}")


if __name__ == "__main__":
    main()

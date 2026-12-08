"""Chapter 04 - robust anomaly detection on the NAB nyc_taxi series.

We compare five detectors under ONE label-free rule:
    alert  <=>  score is more extreme than anything seen in the calibration slice.
Temporal split:  fit (Jul-Sep)  ->  calibration (Sep 29-Oct 26)  ->  test (from Oct 27).
Labels (NAB windows) are only used afterwards, to measure.
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
from scipy.stats import median_abs_deviation
from sklearn.ensemble import IsolationForest

from common import SEED, dataset_file

SERIES = "realKnownCause/nyc_taxi.csv"   # key inside combined_windows.json
FIT_END = pd.Timestamp("2014-09-29")    # baselines are learned on data before this
TRAIN_END = pd.Timestamp("2014-10-27")  # calibration slice ends here (first window: 2014-10-30)
MERGE_GAP = pd.Timedelta("3h")           # flags closer than 3h belong to one alert


def load():
    csv = dataset_file("nab", "nyc_taxi.csv")
    win = dataset_file("nab", "combined_windows.json")
    df = pd.read_csv(csv, parse_dates=["timestamp"])
    # Bucket = weekday x half-hour slot -> 7 * 48 = 336 buckets.
    df["slot"] = df.timestamp.dt.day_of_week * 48 + df.timestamp.dt.hour * 2 + df.timestamp.dt.minute // 30
    df["hour"] = df.timestamp.dt.hour + df.timestamp.dt.minute / 60
    df["dow"] = df.timestamp.dt.day_of_week
    with open(win, encoding="utf-8") as fh:
        windows = [(pd.Timestamp(a), pd.Timestamp(b)) for a, b in json.load(fh)[SERIES]]
    return df, windows


def alerts_from_flags(times: pd.Series) -> list[tuple[pd.Timestamp, pd.Timestamp]]:
    """Merge flagged timestamps closer than MERGE_GAP into (start, end) alerts."""
    out: list[list[pd.Timestamp]] = []
    for t in times:
        if out and t - out[-1][1] <= MERGE_GAP:
            out[-1][1] = t
        else:
            out.append([t, t])
    return [(a, b) for a, b in out]


def evaluate(alerts, windows):
    detected, delays = 0, []
    for a, b in windows:
        hits = [s for s, e in alerts if s <= b and e >= a]
        if hits:
            detected += 1
            delays.append((max(min(hits), a) - a).total_seconds() / 3600)
    false_alarms = sum(1 for s, e in alerts if not any(s <= b and e >= a for a, b in windows))
    return detected, false_alarms, (float(np.median(delays)) if delays else float("nan"))


def main() -> None:
    df, windows = load()
    train = df[df.timestamp < FIT_END]
    calib = df[(df.timestamp >= FIT_END) & (df.timestamp < TRAIN_END)]
    test = df[df.timestamp >= TRAIN_END].copy()
    print(f"fit rows={len(train)}  calibration rows={len(calib)}  test rows={len(test)}  windows={len(windows)}")

    # --- Detector A: classic z-score with GLOBAL mean/std
    mu, sd = train.value.mean(), train.value.std()
    score_a = lambda d: ((d.value - mu) / sd).abs()

    # --- Detector B: robust z-score with GLOBAL median/MAD
    med = train.value.median()
    mad = median_abs_deviation(train.value, scale="normal")  # 1.4826 * MAD
    score_b = lambda d: ((d.value - med) / mad).abs()

    # --- Detector C: robust z-score with per-bucket (weekday x half-hour) median/MAD
    g = train.groupby("slot").value
    slot_med = g.median()
    slot_mad = g.apply(lambda s: median_abs_deviation(s, scale="normal")).clip(lower=1.0)
    score_c = lambda d: ((d.value - d.slot.map(slot_med)) / d.slot.map(slot_mad)).abs()

    # --- Detectors D/E: IsolationForest, raw features vs. seasonal-residual feature
    feats_d = lambda d: d[["value", "hour", "dow"]].to_numpy()
    feats_e = lambda d: np.column_stack([(d.value - d.slot.map(slot_med)) / d.slot.map(slot_mad), d.hour, d.dow])
    if_d = IsolationForest(n_estimators=200, random_state=SEED).fit(feats_d(train))
    if_e = IsolationForest(n_estimators=200, random_state=SEED).fit(feats_e(train))
    score_d = lambda d: -if_d.score_samples(feats_d(d))  # higher = more anomalous
    score_e = lambda d: -if_e.score_samples(feats_e(d))

    detectors = {
        "A global z (mean/std)": score_a,
        "B global robust z": score_b,
        "C seasonal robust z": score_c,
        "D IsolationForest raw": score_d,
        "E IsolationForest + seasonal residual": score_e,
    }
    print(f"\n{'detector':40s} {'thr':>7s} {'windows':>8s} {'false alerts':>13s} {'median delay h':>15s}")
    for name, fn in detectors.items():
        # label-free rule: max score on the calibration slice. It only works if that slice is clean:
        # one unlabeled anomaly inside it lifts the threshold above everything (see the text)
        thr = float(np.max(fn(calib)))
        flagged = test.loc[fn(test) > thr, "timestamp"]
        alerts = alerts_from_flags(flagged)
        det, fa, delay = evaluate(alerts, windows)
        print(f"{name:40s} {thr:7.2f} {det:>5d}/5 {fa:>13d} {delay:15.1f}")

    # --- Sensitivity of the seasonal robust z to its threshold
    print("\nSeasonal robust z: sweep of the threshold")
    print(f"{'thr':>5s} {'windows':>8s} {'false alerts':>13s} {'flagged points':>15s}")
    sc = score_c(test)
    for thr in [3.5, 5, 8, 10, 15, 20]:
        alerts = alerts_from_flags(test.loc[sc > thr, "timestamp"])
        det, fa, _ = evaluate(alerts, windows)
        print(f"{thr:5.1f} {det:>5d}/5 {fa:>13d} {int((sc > thr).sum()):>15d}")

    # --- Explainability: every alert of detector C can say WHY ("expected X, saw Y")
    print("\nThe 6 strongest alerts of detector C, with the explanation a human needs")
    top = test.assign(expected=test.slot.map(slot_med), z=((test.value - test.slot.map(slot_med)) / test.slot.map(slot_mad)))
    top = top.reindex(top.z.abs().sort_values(ascending=False).index).head(6)
    print(top[["timestamp", "value", "expected", "z"]].round({"expected": 0, "z": 1}).to_string(index=False))


if __name__ == "__main__":
    main()

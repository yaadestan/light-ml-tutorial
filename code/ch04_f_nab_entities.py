"""Chapter 04 - per-entity rolling baselines on several NAB series, and where they fail.

One function, applied per entity (here: per NAB series). Each entity gets its OWN
median/MAD computed from its own PAST only (rolling window, shifted by one step so
the current point never contributes to its own baseline).
"""
from __future__ import annotations

import json

import pandas as pd
from scipy.stats import median_abs_deviation

from common import dataset_file

SERIES = [
    "ec2_request_latency_system_failure",
    "machine_temperature_system_failure",
    "ambient_temperature_system_failure",
    "cpu_utilization_asg_misconfiguration",
]
MERGE_GAP = pd.Timedelta("3h")


def rolling_robust_z(s: pd.Series, window: int) -> pd.Series:
    med = s.rolling(window, min_periods=window // 2).median().shift(1)
    mad = s.rolling(window, min_periods=window // 2).apply(
        lambda x: median_abs_deviation(x, scale="normal"), raw=True
    ).shift(1)
    return ((s - med) / mad.clip(lower=1e-6)).abs()


def merge(times, gap=MERGE_GAP):
    out = []
    for t in times:
        if out and t - out[-1][1] <= gap:
            out[-1][1] = t
        else:
            out.append([t, t])
    return out


def run(name: str, windows_all: dict, window: int, thr: float, k: int):
    csv = dataset_file("nab", f"{name}.csv")
    s = pd.read_csv(csv, parse_dates=["timestamp"]).set_index("timestamp").value
    wins = [(pd.Timestamp(a), pd.Timestamp(b)) for a, b in windows_all[f"realKnownCause/{name}.csv"]]
    z = rolling_robust_z(s, window)
    flag = ((z > thr).astype(int).rolling(k).sum() == k)  # k consecutive points over the threshold
    alerts = merge(list(s.index[flag.fillna(False)]))
    detected = sum(any(a <= b_ and e >= a_ for a, e in alerts) for a_, b_ in wins)
    false_alerts = sum(not any(a <= b_ and e >= a_ for a_, b_ in wins) for a, e in alerts)
    return detected, len(wins), false_alerts, len(s)


def main() -> None:
    win_json = dataset_file("nab", "combined_windows.json")
    with open(win_json, encoding="utf-8") as fh:
        windows_all = json.load(fh)

    print("Same function, one baseline per entity (rolling window = 288 points, thr = 8, k = 1)")
    print(f"{'entity':40s} {'points':>7s} {'windows':>8s} {'false alerts':>13s}")
    for name in SERIES:
        det, n, fa, size = run(name, windows_all, window=288, thr=8, k=1)
        print(f"{name:40s} {size:7d} {det:>5d}/{n:<2d} {fa:>13d}")

    print("\nHard case: machine_temperature (5-min data) - window length x threshold")
    print(f"{'window':>7s} {'thr':>5s} {'windows':>8s} {'false alerts':>13s}")
    for window in [288, 2016]:
        for thr in [6, 10, 20]:
            det, n, fa, _ = run("machine_temperature_system_failure", windows_all, window, thr, k=1)
            print(f"{window:7d} {thr:5d} {det:>5d}/{n:<2d} {fa:>13d}")


if __name__ == "__main__":
    main()

"""Chapter 04 - one baseline per entity: Tehran monitoring stations.

An "entity" is whatever has its own normal level (a user, a device, a station).
We compare ONE shared baseline (pooled over all stations) with one baseline PER station,
with the same detector (robust z, month x hour bucket), the same threshold rule and
injected spikes of +120 ug/m3 (40 per station, known truth).
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import median_abs_deviation

from ch04_b_detectors import BUDGET, CALIB_END, FIT_END, FIT_START, inject, merge_alerts, recall
from ch04_pm25 import load_pm25_stations
from common import SEED

MIN_COMPLETE = 0.80   # keep stations with at least 80% of their hours observed since FIT_START


def station_frame(s: pd.Series) -> pd.DataFrame:
    d = s.dropna().rename("pm25").reset_index()
    d["hm"] = (d.timestamp.dt.month - 1) * 24 + d.timestamp.dt.hour
    return d


def fit_baseline(fit: pd.DataFrame) -> tuple[pd.Series, pd.Series]:
    g = fit.groupby("hm").pm25
    return g.median(), g.apply(lambda x: median_abs_deviation(x, scale="normal")).clip(lower=1.0)


def main() -> None:
    st = load_pm25_stations()
    st = st[st.index >= FIT_START]
    st = st[st.notna().mean().loc[lambda c: c >= MIN_COMPLETE].index]
    frames = {name: station_frame(st[name]) for name in st.columns}
    print(f"{len(frames)} stations with >= {MIN_COMPLETE:.0%} complete hours")

    parts = {}
    for name, d in frames.items():
        parts[name] = (d[d.timestamp < FIT_END], d[(d.timestamp >= FIT_END) & (d.timestamp < CALIB_END)],
                       d[d.timestamp >= CALIB_END].reset_index(drop=True))
    shared = fit_baseline(pd.concat([p[0] for p in parts.values()]))   # ONE baseline for everybody
    own = {n: fit_baseline(p[0]) for n, p in parts.items()}            # one baseline PER station

    def z(d, base):
        return ((d.pm25 - d.hm.map(base[0]).fillna(base[0].median())) / d.hm.map(base[1]).fillna(base[1].median())).abs()

    results = {}
    for label, get_base in [("shared", lambda n: shared), ("per station", lambda n: own[n])]:
        thr = float(np.nanquantile(np.concatenate([z(p[1], get_base(n)) for n, p in parts.items()]), BUDGET))
        rows = []
        for i, (n, (fit, calib, test)) in enumerate(parts.items()):
            weeks = (test.timestamp.max() - test.timestamp.min()).days / 7
            fa = len(merge_alerts(test.timestamp[z(test, get_base(n)) > thr])) / weeks
            inj, spans = inject(test, length=1, size=120, n=40, seed=SEED + i)
            rec = recall(merge_alerts(inj.timestamp[z(inj, get_base(n)) > thr]), spans)
            rows.append({"station": n, "median": fit.pm25.median(), "false/week": fa, "recall": rec})
        results[label] = (thr, pd.DataFrame(rows).set_index("station"))

    both = results["shared"][1].join(results["per station"][1], suffixes=(" shared", " own")).round(2)
    print(f"\nthreshold shared = {results['shared'][0]:.2f}, per station = {results['per station'][0]:.2f}")
    print(both.sort_values("median shared").to_string())
    for label, (_, r) in results.items():
        print(f"{label:12s} mean recall = {r.recall.mean():.2f}   mean false alerts/week = {r['false/week'].mean():.2f}   "
              f"worst-station false alerts/week = {r['false/week'].max():.2f}   worst-station recall = {r.recall.min():.2f}")


if __name__ == "__main__":
    main()

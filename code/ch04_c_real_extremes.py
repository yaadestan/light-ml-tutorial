"""Chapter 04 - what does the best detector flag on the REAL test data? (no labels: we only look)

Detector D (robust z per month x hour bucket) with the deployable calibration rule.
For every alert we print the explanation a human needs: when, how long, what we saw, what we expected.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import median_abs_deviation

from ch04_b_detectors import BUDGET, load, merge_alerts, split


def main() -> None:
    df = load()
    fit, calib, test = split(df)
    g = fit.groupby("hm").pm25
    med, mad = fit.pm25.median(), max(1.0, float(median_abs_deviation(fit.pm25, scale="normal")))
    bmed = g.median()
    bmad = g.apply(lambda s: median_abs_deviation(s, scale="normal")).clip(lower=1.0)
    z = lambda d: (d.pm25 - d.hm.map(bmed).fillna(med)) / d.hm.map(bmad).fillna(mad)   # signed: + means "dirtier than expected"
    thr = float(np.nanquantile(z(calib).abs(), BUDGET))
    test = test.assign(expected=test.hm.map(bmed), z=z(test))
    alerts = merge_alerts(test.timestamp[test.z.abs() > thr])
    print(f"threshold |z| > {thr:.2f}  ->  {len(alerts)} alerts in {len(test) / 8766:.1f} years")

    rows = []
    for a, b in alerts:
        part = test[(test.timestamp >= a) & (test.timestamp <= b)]
        peak = part.loc[part.z.abs().idxmax()]
        rows.append({"start": a, "hours": len(part), "jalali": f"{int(peak.jy)}/{int(peak.jm):02d}/{int(peak.jd):02d}",
                     "peak_pm25": round(peak.pm25), "expected": round(peak.expected), "z": round(peak.z, 1)})
    out = pd.DataFrame(rows)
    print("\nThe 8 strongest alerts")
    print(out.reindex(out.z.abs().sort_values(ascending=False).index).head(8).to_string(index=False))
    print("\nAlerts by sign and by calendar month (all years together)")
    out["direction"] = np.where(out.z > 0, "too high", "too low")
    print(out.groupby("direction").size().to_string())
    print(out.groupby(out.start.dt.month).size().reindex(range(1, 13), fill_value=0).to_string())

    # Hypothesis check: five of the nine alerts fall in the last days of Esfand (March). The evening of the
    # Tuesday before the last Wednesday of Esfand is the eve of Chaharshanbe Suri (bonfires and fireworks).
    # Look at that evening in EVERY year.
    full = pd.concat([fit, calib, test]).assign(z=lambda d: (d.pm25 - d.hm.map(bmed).fillna(med)) / d.hm.map(bmad).fillna(mad))
    last_wed = full[(full.jm == 12) & (full.dow == 2)].groupby("jy").jd.max()   # dow 2 = Wednesday
    last_tue = last_wed - 1                                                        # its eve, Tuesday evening
    print("\nEvening (18:00-23:00) of Chaharshanbe Suri eve, every year (in-sample for 1392-1396)")
    print(f"{'year':>5s} {'date':>10s} {'max pm25':>9s} {'max z':>6s}")
    for jy, jd in last_tue.items():
        ev = full[(full.jy == jy) & (full.jm == 12) & (full.jd == jd) & (full.hour >= 18)]
        print(f"{jy:5d} {ev.timestamp.iloc[0].date()!s:>10s} {ev.pm25.max():9.0f} {ev.z.max():6.1f}")


if __name__ == "__main__":
    main()

"""Chapter 05 - a known scheduled event: Nowruz (1-13 Farvardin, 21 March - 2 April).

Before we teach the model about an event we MEASURE it. For every Jalali year we compare the mean
PM2.5 of the 13 holiday days with a control period: the days -25..-12 before 1 Farvardin and +18..+30 after it.
(Control days sit in the same season, so the slow yearly pattern cancels out.)
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from ch04_pm25 import load_pm25_hourly


def main() -> None:
    h = load_pm25_hourly()
    h = h[h.timestamp >= "2013-03-21"]
    d = h.groupby(h.timestamp.dt.normalize()).agg(pm=("pm25", "mean"), jy=("jy", "first"), jm=("jm", "first"), jd=("jd", "first"))
    rows = []
    for t in d.index[(d.jm == 1) & (d.jd == 1)]:
        off = (d.index - t).days
        holiday = d.pm[(off >= 0) & (off <= 12)].mean()
        control = d.pm[((off >= -25) & (off <= -12)) | ((off >= 18) & (off <= 30))].mean()
        rows.append({"jalali_year": int(d.jy[t]), "holiday_mean": holiday, "control_mean": control, "ratio": holiday / control})
    r = pd.DataFrame(rows).set_index("jalali_year")
    print(r.round(2).to_string())
    print(f"\nmedian ratio = {r.ratio.median():.2f}, min = {r.ratio.min():.2f}, max = {r.ratio.max():.2f}, "
          f"years with ratio < 1: {(r.ratio < 1).sum()} of {len(r)}")

    # Which day-offsets form the dip? Median ratio of every day to its year's control mean.
    ctl = r.control_mean
    prof = {}
    for t in d.index[(d.jm == 1) & (d.jd == 1)]:
        for o in range(-4, 20):
            day = t + pd.Timedelta(days=o)
            if day in d.index:
                prof.setdefault(o, []).append(d.pm[day] / ctl[int(d.jy[t])])
    p = pd.Series({o: float(np.median(v)) for o, v in prof.items()}).sort_index()
    print("\nmedian ratio to control by day offset (0 = 1 Farvardin; day 12 = 13 Farvardin)")
    print(p.round(2).to_string())


if __name__ == "__main__":
    main()

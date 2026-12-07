"""Chapter 05 - second example: UCI Bike Sharing (2 years, daily) - two lessons the Tehran series cannot give.

1. The "two cycles" trap: with only TWO years, a yearly seasonal component has two observations per
   day of the year, so a decomposition can memorise it.
2. Scheduled events handled SEPARATELY (public holidays): clean the past, forecast, multiply by a factor.
   Recipe per forecast origin (data up to the cutoff only):
     a. replace past holiday values by the median of the same weekday +-1 and +-2 weeks (holidays excluded)
     b. fit AutoETS on the cleaned series
     c. holiday factor = median(actual / cleaned value) over past holidays
     d. forecast, then multiply the horizon days that are holidays by the factor
"""
from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
from statsforecast import StatsForecast
from statsforecast.models import AutoETS
from statsmodels.tsa.seasonal import MSTL

from ch05_backtest import CONFIGS, get_cv, load, score_table, wape

warnings.filterwarnings("ignore")
H = CONFIGS["bike"]["H"]


def clean_holidays(train: pd.DataFrame) -> tuple[pd.DataFrame, float]:
    """Return (series with holidays replaced, holiday factor). `train` has ds, y, event."""
    y = train.set_index("ds").y
    is_hol = train.set_index("ds").event.astype(bool)
    cleaned, ratios = y.copy(), []
    for t in y.index[is_hol]:
        neigh = [t + pd.Timedelta(days=d) for d in (-14, -7, 7, 14)]
        vals = [y[n] for n in neigh if n in y.index and not is_hol[n]]
        if len(vals) >= 2:
            cleaned[t] = float(np.median(vals))
            ratios.append(y[t] / cleaned[t])
    out = train.copy()
    out["y"] = cleaned.to_numpy()
    return out, (float(np.median(ratios)) if ratios else 1.0)


def main() -> None:
    df = load("bike")
    cv = get_cv(df, "bike")
    print(f"{len(df)} days, {len(cv.cutoff.unique())} windows of {H} days")
    print(score_table(cv, df).round(3).to_string())

    print("\n--- 1. the two-cycles trap")
    y = np.log(df.set_index("ds").y.asfreq("D"))
    weekly = MSTL(y, periods=(7,)).fit()
    both = MSTL(y, periods=(7, 365)).fit()
    print(f"std of log(y):                         {y.std():.3f}")
    print(f"std of remainder, weekly season only:  {weekly.resid.std():.3f}")
    print(f"std of remainder, weekly + yearly:     {both.resid.std():.3f}   # suspiciously small")

    print("\n--- 2. holidays as a separate scheduled event")
    cutoffs = sorted(cv.cutoff.unique())
    sf = StatsForecast(models=[AutoETS(season_length=7)], freq="D", n_jobs=1)
    hol_days = set(df.loc[df.event == 1, "ds"])
    rows = []
    for c in cutoffs:
        train = df[df.ds <= c]
        truth = df[(df.ds > c) & (df.ds <= c + pd.Timedelta(days=H))].set_index("ds").y
        raw = sf.forecast(df=train[["unique_id", "ds", "y"]], h=H).set_index("ds").AutoETS
        clean, factor = clean_holidays(train)
        base = sf.forecast(df=clean[["unique_id", "ds", "y"]], h=H).set_index("ds").AutoETS
        adj = base.copy()
        for d in adj.index:
            if d in hol_days:
                adj[d] = base[d] * factor
        rows.append(pd.DataFrame({"y": truth, "raw": raw, "cleaned": base, "cleaned+factor": adj,
                                  "is_holiday": [d in hol_days for d in truth.index], "factor": factor}))
    r = pd.concat(rows)
    print(f"windows={len(cutoffs)}  points={len(r)}  holiday points={int(r.is_holiday.sum())}")
    print(f"holiday factor estimated at the last origin: {r.factor.iloc[-1]:.3f}")
    print(f"{'variant':16s} {'WAPE all':>9s} {'WAPE holidays':>14s} {'WAPE non-holidays':>18s}")
    for v in ["raw", "cleaned", "cleaned+factor"]:
        h, n = r[r.is_holiday], r[~r.is_holiday]
        print(f"{v:16s} {wape(r.y, r[v]):9.3f} {wape(h.y, h[v]):14.3f} {wape(n.y, n[v]):18.3f}")


if __name__ == "__main__":
    main()

"""Chapter 05 - 80% prediction intervals and their REAL coverage (Tehran daily PM2.5, 7-day horizon).

Point forecast: the light ridge model ("Light"). Recipes, all evaluated on the same later windows:
  1. residual         : forecast +- z * std of past out-of-sample errors (assumes normal errors)
  2. conformal        : forecast * exp(+-q), q = conformal quantile of ALL past |log(y / forecast)|
  3. conformal_recent : same, but only the last 12 finished windows (adapts to change)
  4. parametric (AutoETS) : the interval that statsforecast computes from the ETS model itself (other point model)
For window j we only use windows i <= j - H/STEP (they are fully observed at cutoff_j).
"""
from __future__ import annotations

import math
import warnings

import numpy as np
import pandas as pd
from scipy.stats import norm
from statsforecast import StatsForecast
from statsforecast.models import AutoETS

from ch05_backtest import CONFIGS, load
from ch05_light import get_full_cv
from common import out_dir

warnings.filterwarnings("ignore")
C = CONFIGS["pm25"]
H, STEP = C["H"], C["STEP"]
LEVEL = 80
LAG = math.ceil(H / STEP)   # window i is finished at cutoff_j when cutoff_i + H <= cutoff_j, i.e. j - i >= H / STEP
MIN_FINISHED = 12   # the loop starts at j = MIN_FINISHED + LAG, so the first evaluated window has 13 finished windows (91 errors)
RECENT = 12


def conformal_quantile(scores: np.ndarray, level: float) -> float:
    """Split-conformal quantile: the ceil((n+1)*level)-th smallest score (finite-sample correction)."""
    n = len(scores)
    k = min(n, math.ceil((n + 1) * level))
    return float(np.sort(scores)[k - 1])


def autoets_level_cv(df: pd.DataFrame) -> pd.DataFrame:
    cache = out_dir() / "ch05_cv_pm25_level80.csv"
    if cache.exists():
        return pd.read_csv(cache, parse_dates=["ds", "cutoff"])
    sf = StatsForecast(models=[AutoETS(season_length=7)], freq="D", n_jobs=1)
    cv = sf.cross_validation(df=df[["unique_id", "ds", "y"]], h=H, step_size=STEP, n_windows=C["N_WINDOWS"],
                             input_size=C["INPUT_SIZE"], level=[LEVEL])
    cv.to_csv(cache, index=False)
    return cv


def main() -> None:
    df, cv = get_full_cv("pm25")
    cv_ets = autoets_level_cv(df)
    cutoffs = sorted(cv.cutoff.unique())
    p = LEVEL / 100
    z = norm.ppf(0.5 + p / 2)
    rel = lambda d: np.abs(np.log(d.y / d.Light)).to_numpy()

    rows = []
    for j in range(MIN_FINISHED + LAG, len(cutoffs)):
        past = cv[cv.cutoff.isin(cutoffs[: j - LAG + 1])]
        cur = cv[cv.cutoff == cutoffs[j]]
        sd = float((past.y - past.Light).std())
        q = conformal_quantile(rel(past), p)
        recent = cv[cv.cutoff.isin(cutoffs[max(0, j - LAG - RECENT + 1) : j - LAG + 1])]
        q2 = conformal_quantile(rel(recent), p)
        ets = cv_ets[cv_ets.cutoff == cutoffs[j]]
        bounds = {
            "residual": (cur.Light - z * sd, cur.Light + z * sd),
            "conformal": (cur.Light * np.exp(-q), cur.Light * np.exp(q)),
            "conformal_recent": (cur.Light * np.exp(-q2), cur.Light * np.exp(q2)),
        }
        for name, (lo, hi) in bounds.items():
            rows.append(pd.DataFrame({"method": name, "step": (cur.ds - cur.cutoff).dt.days, "covered": ((cur.y >= lo) & (cur.y <= hi)).astype(float), "width": hi - lo}))
        rows.append(pd.DataFrame({"method": "parametric (AutoETS)", "step": (ets.ds - ets.cutoff).dt.days,
                                  "covered": ((ets.y >= ets["AutoETS-lo-80"]) & (ets.y <= ets["AutoETS-hi-80"])).astype(float),
                                  "width": ets["AutoETS-hi-80"] - ets["AutoETS-lo-80"]}))
    res = pd.concat(rows)
    print(f"nominal coverage = {LEVEL}%, evaluated points per method = {len(res) // 4}")
    print(res.groupby("method").agg(coverage=("covered", "mean"), mean_width=("width", "mean")).round(3).to_string())

    res["horizon"] = pd.cut(res.step, [0, 2, 5, 7], labels=["day 1-2", "day 3-5", "day 6-7"])
    print("\ncoverage by horizon bucket")
    print(res.pivot_table(index="method", columns="horizon", values="covered", aggfunc="mean", observed=True).round(3).to_string())

    # Coverage should hold in every season, not only on average: split the evaluated points by winter vs rest.
    ds = pd.concat([cv[cv.cutoff == cutoffs[j]].ds for j in range(MIN_FINISHED + LAG, len(cutoffs))]).reset_index(drop=True)
    sub = res[res.method == "conformal_recent"].reset_index(drop=True)
    winter = ds.dt.month.isin([12, 1, 2]).to_numpy()
    print(f"\nconformal_recent coverage in Dec-Feb: {sub.covered[winter].mean():.3f}  (n={winter.sum()}),  other months: {sub.covered[~winter].mean():.3f}  (n={(~winter).sum()})")


if __name__ == "__main__":
    main()

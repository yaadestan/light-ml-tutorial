"""Chapter 05 - data loading and the rolling-origin backtest.

Main example : Tehran daily PM2.5 (Persian-context series, 9 years)   -> name "pm25"
Second example: UCI Bike Sharing daily totals (2 years)               -> name "bike"

Run:  uv run python code/ch05_backtest.py
Other ch05 scripts import the loaders, `get_cv` and the metric helpers from here.
"""
from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
from statsforecast import StatsForecast
from statsforecast.models import MSTL, AutoETS, Naive, SeasonalNaive

from ch04_pm25 import load_pm25_hourly
from common import dataset_file, out_dir

warnings.filterwarnings("ignore")  # statsforecast is chatty about short series

# One entry per dataset: horizon H, step between forecast origins, number of origins, training length cap.
CONFIGS = {
    "pm25": dict(H=7, STEP=7, N_WINDOWS=120, INPUT_SIZE=1095),   # 120 weekly origins = the last 2.3 years
    "bike": dict(H=14, STEP=7, N_WINDOWS=24, INPUT_SIZE=None),
}
MIN_HOURS = 18                    # a day counts only if at least 18 of its 24 hourly values exist
MODELS = ["Naive", "SeasonalNaive", "AutoETS", "MSTL"]


def load_pm25_daily() -> pd.DataFrame:
    """Daily mean PM2.5 of Tehran (long format: unique_id, ds, y) from 2013-03-21 (1 Farvardin 1392)."""
    h = load_pm25_hourly()
    h = h[h.timestamp >= "2013-03-21"].set_index("timestamp")
    g = h.pm25.resample("D")
    daily = g.mean().where(g.count() >= MIN_HOURS)       # too few hours -> the day is missing, not a biased mean
    jal = h[["jm", "jd"]].resample("D").first()
    assert daily.notna().all(), "missing days would need an explicit gap policy"
    return pd.DataFrame({
        "unique_id": "pm25", "ds": daily.index, "y": daily.to_numpy(),
        # Nowruz holidays: 1..13 Farvardin (a scheduled event, known years in advance)
        "event": ((jal.jm == 1) & (jal.jd <= 13)).to_numpy().astype(int),
    })


def load_bike() -> pd.DataFrame:
    day = pd.read_csv(dataset_file("bike-sharing", "day.csv"), parse_dates=["dteday"])
    return pd.DataFrame({"unique_id": "bike", "ds": day.dteday, "y": day.cnt.astype(float), "event": day.holiday})


def load(name: str) -> pd.DataFrame:
    return {"pm25": load_pm25_daily, "bike": load_bike}[name]()


def get_cv(df: pd.DataFrame, name: str) -> pd.DataFrame:
    """Rolling-origin cross-validation of the four statsforecast models (cached in outputs/)."""
    cache = out_dir() / f"ch05_cv_{name}.csv"
    if cache.exists():
        return pd.read_csv(cache, parse_dates=["ds", "cutoff"])
    c = CONFIGS[name]
    sf = StatsForecast(
        models=[
            Naive(),
            SeasonalNaive(season_length=7),
            AutoETS(season_length=7),
            # MSTL = Multiple Seasonal-Trend decomposition using LOESS: weekly + yearly seasonality
            # are removed, the remaining trend is forecast with ETS (no season).
            MSTL(season_length=[7, 365], trend_forecaster=AutoETS(model="ZZN")),
        ],
        freq="D",
        n_jobs=1,
    )
    cv = sf.cross_validation(df=df[["unique_id", "ds", "y"]], h=c["H"], step_size=c["STEP"],
                             n_windows=c["N_WINDOWS"], input_size=c["INPUT_SIZE"])
    cv.to_csv(cache, index=False)
    return cv


# ---------------------------------------------------------------- metrics
def wape(y, f) -> float:
    return float(np.abs(y - f).sum() / np.abs(y).sum())


def smape(y, f) -> float:
    return float(np.mean(2 * np.abs(y - f) / (np.abs(y) + np.abs(f))))


def mase_window(y, f, history: np.ndarray, m: int = 7) -> float:
    """MAE of the forecast divided by the in-sample MAE of the seasonal-naive forecast."""
    scale = np.mean(np.abs(history[m:] - history[:-m]))
    return float(np.mean(np.abs(y - f)) / scale)


def score_table(cv: pd.DataFrame, df: pd.DataFrame, models=MODELS) -> pd.DataFrame:
    rows = []
    for m in models:
        mases = []
        for cutoff, g in cv.groupby("cutoff"):
            history = df.loc[df.ds <= cutoff, "y"].to_numpy()
            mases.append(mase_window(g.y.to_numpy(), g[m].to_numpy(), history))
        rows.append({
            "model": m,
            "MAE": float(np.abs(cv.y - cv[m]).mean()),
            "WAPE": wape(cv.y, cv[m]),
            "sMAPE": smape(cv.y, cv[m]),
            "MASE": float(np.mean(mases)),
        })
    return pd.DataFrame(rows).set_index("model")


def main() -> None:
    df = load("pm25")
    print(f"{len(df)} days: {df.ds.min().date()} .. {df.ds.max().date()}  "
          f"(mean {df.y.mean():.1f}, min {df.y.min():.1f}, max {df.y.max():.1f} ug/m3)")
    cv = get_cv(df, "pm25")
    cutoffs = sorted(cv.cutoff.unique())
    print(f"{len(cutoffs)} windows, first cutoff {pd.Timestamp(cutoffs[0]).date()}, "
          f"last cutoff {pd.Timestamp(cutoffs[-1]).date()}, rows {len(cv)}")
    print(score_table(cv, df).round(3).to_string())

    # How does error grow with the horizon? (day 1 .. day 7 after the cutoff)
    cv = cv.assign(step=(cv.ds - cv.cutoff).dt.days)
    print("\nMAE (ug/m3) by horizon day")
    by_step = cv.groupby("step").apply(
        lambda g: pd.Series({m: np.abs(g.y - g[m]).mean() for m in MODELS}), include_groups=False
    )
    print(by_step.loc[[1, 3, 7]].round(1).to_string())


if __name__ == "__main__":
    main()

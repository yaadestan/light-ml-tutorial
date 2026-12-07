"""Chapter 05 - the same rolling-origin backtest with statsmodels ETSModel (Holt-Winters family).

We model log(y): PM2.5 changes multiplicatively (a smog day is "x1.5", not "+15"), and in log space an
ADDITIVE ETS model is a multiplicative one in the original units.
"""
from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
from statsmodels.tsa.exponential_smoothing.ets import ETSModel

from ch05_backtest import CONFIGS, get_cv, load, wape

warnings.filterwarnings("ignore")
C = CONFIGS["pm25"]

CONFIGS_ETS = {
    # name: (trend, damped_trend, seasonal)
    "A,N,N  (level only)": (None, False, None),
    "A,N,A  (level + weekly season)": (None, False, "add"),
    "A,Ad,A (damped trend + weekly season)": ("add", True, "add"),
}


def fit(y_log: pd.Series, trend, damped, seasonal):
    model = ETSModel(y_log, error="add", trend=trend, damped_trend=damped,
                     seasonal=seasonal, seasonal_periods=7 if seasonal else None)
    return model.fit(disp=False)


def main() -> None:
    df = load("pm25")
    cv = get_cv(df, "pm25")
    cutoffs = sorted(cv.cutoff.unique())
    series = df.set_index("ds").y.asfreq("D")
    log_y = np.log(series)

    # 1) which configuration does the information criterion like on the last training set?
    last_train = log_y[log_y.index <= cutoffs[-1]].iloc[-C["INPUT_SIZE"]:]
    print("AIC on the last training window (lower is better)")
    for name, (t, d, s) in CONFIGS_ETS.items():
        print(f"  {name:40s} AIC={fit(last_train, t, d, s).aic:9.1f}")

    # 2) rolling-origin backtest on the same windows as the statsforecast cross_validation
    preds = {name: [] for name in CONFIGS_ETS}
    truth = []
    for c in cutoffs:
        train = log_y[log_y.index <= c].iloc[-C["INPUT_SIZE"]:]
        truth.append(series[(series.index > c) & (series.index <= c + pd.Timedelta(days=C["H"]))])
        for name, (t, d, s) in CONFIGS_ETS.items():
            preds[name].append(np.exp(fit(train, t, d, s).forecast(C["H"])))
    y = pd.concat(truth)
    print(f"\nBacktest WAPE ({len(cutoffs)} windows x {C['H']} days), lower is better")
    for name in CONFIGS_ETS:
        print(f"  {name:40s} WAPE={wape(y.to_numpy(), pd.concat(preds[name]).to_numpy()):.3f}")
    print(f"  {'statsforecast AutoETS (for reference)':40s} WAPE={wape(cv.y, cv.AutoETS):.3f}")
    print(f"  {'Naive (for reference)':40s} WAPE={wape(cv.y, cv.Naive):.3f}")

    # 3) a parametric 80% interval from statsmodels for the last window
    res = fit(last_train, None, False, None)
    pred = res.get_prediction(start=len(last_train), end=len(last_train) + C["H"] - 1).summary_frame(alpha=0.2)
    print("\nFirst 3 days of the last forecast (A,N,N), with the 80% interval (back-transformed)")
    print(np.exp(pred[["mean", "pi_lower", "pi_upper"]]).head(3).round(1).to_string())


if __name__ == "__main__":
    main()

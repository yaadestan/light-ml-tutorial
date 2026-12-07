"""Chapter 05 - MAPIE (v1) EnbPI intervals for ONE-day-ahead forecasts, with and without online update.

Point model: Ridge regression on log(y) with lag features. The interval is built by MAPIE's
TimeSeriesRegressor (EnbPI = ensemble batch prediction intervals, built for time series).
"""
from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
from mapie.metrics.regression import regression_coverage_score, regression_mean_width_score
from mapie.regression import TimeSeriesRegressor
from mapie.subsample import BlockBootstrap
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from ch05_backtest import load
from common import SEED

warnings.filterwarnings("ignore")
ALPHA = 0.2                            # 80% intervals
TEST_START = pd.Timestamp("2021-03-21")  # the last year is the test set


def build_features(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
    d = df.set_index("ds")
    y = np.log(d.y)
    X = pd.DataFrame(index=y.index)
    X["lag1"], X["lag2"], X["lag7"] = y.shift(1), y.shift(2), y.shift(7)   # known when we forecast tomorrow
    doy = X.index.dayofyear.to_numpy()
    X["sin1"], X["cos1"] = np.sin(2 * np.pi * doy / 365.25), np.cos(2 * np.pi * doy / 365.25)
    X["dow"] = X.index.day_of_week
    X["event"] = d.event
    X = X.dropna()
    return X, y.loc[X.index]


def main() -> None:
    X, y = build_features(load("pm25"))
    train, test = X.index < TEST_START, X.index >= TEST_START
    model = make_pipeline(StandardScaler(), Ridge(alpha=1.0))
    cv = BlockBootstrap(n_resamplings=20, n_blocks=10, overlapping=False, random_state=SEED)
    y_true = np.exp(y[test].to_numpy())

    def make() -> TimeSeriesRegressor:
        return TimeSeriesRegressor(model, method="enbpi", cv=cv, agg_function="mean", n_jobs=1)

    # (a) calibrate once, never update
    m = make().fit(X[train], y[train])
    pred_a, pis_a = m.predict(X[test], confidence_level=1 - ALPHA, ensemble=True)
    # (b) after every day, feed the observed value back (the calibration errors slide forward)
    m = make().fit(X[train], y[train])
    Xt, yt = X[test], y[test]
    pred_b, pis_b = np.zeros(len(Xt)), np.zeros((len(Xt), 2, 1))
    p0, i0 = m.predict(Xt.iloc[:1], confidence_level=1 - ALPHA, ensemble=True)
    pred_b[:1], pis_b[:1] = p0, i0
    for step in range(1, len(Xt)):
        m.update(Xt.iloc[step - 1 : step], yt.iloc[step - 1 : step])
        p, i = m.predict(Xt.iloc[step : step + 1], confidence_level=1 - ALPHA, ensemble=True)
        pred_b[step : step + 1], pis_b[step : step + 1] = p, i

    print(f"train days={train.sum()}  test days={test.sum()}  nominal coverage={1 - ALPHA:.0%}")
    mae = np.mean(np.abs(y_true - np.exp(pred_a)))
    naive_mae = np.mean(np.abs(y_true - np.exp(X.loc[test, "lag1"].to_numpy())))
    print(f"1-day-ahead MAE (ug/m3): ridge = {mae:.2f}   naive (yesterday) = {naive_mae:.2f}")
    for name, pis in [("EnbPI, no update", pis_a), ("EnbPI, with update", pis_b)]:
        lo, hi = np.exp(pis[:, 0, 0]), np.exp(pis[:, 1, 0])   # back to ug/m3
        iv = np.stack([lo, hi], axis=1)[:, :, None]
        cov = regression_coverage_score(y_true, iv)[0]
        width = regression_mean_width_score(iv)[0]
        print(f"{name:20s} coverage={cov:.3f}  mean width={width:.1f}")


if __name__ == "__main__":
    main()

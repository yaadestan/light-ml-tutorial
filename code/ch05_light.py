"""Chapter 05 - a "light" model: direct multi-horizon ridge regression on log(y).

For every horizon k = 1..H we fit one small linear model
    log y(t+k) ~ log y(t) + mean(log y over the last 7 days) + yearly sin/cos (2 harmonics)
                 + weekday dummies + event flag of the TARGET day
Everything on the right-hand side is known when we forecast, so no recursion is needed.
The event flag (Nowruz holidays) is a scheduled event: it is known years in advance.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from ch05_backtest import CONFIGS, get_cv, load, score_table, wape

K_HARMONICS = 2


def calendar(ds: pd.Series, event: np.ndarray, use_event: bool) -> np.ndarray:
    """Features of the TARGET day (known in advance)."""
    doy = ds.dt.dayofyear.to_numpy()
    cols = []
    for k in range(1, K_HARMONICS + 1):
        cols += [np.sin(2 * np.pi * k * doy / 365.25), np.cos(2 * np.pi * k * doy / 365.25)]
    dow = ds.dt.day_of_week.to_numpy()
    cols += [(dow == d).astype(float) for d in range(1, 7)]   # Monday is the reference
    if use_event:
        cols.append(event.astype(float))
    return np.column_stack(cols)


def event_flags(dates: pd.Series, df: pd.DataFrame, future_event=None) -> np.ndarray:
    """Event flag of the target days. A real forecast goes beyond the last row of `df`, so the flag must
    come from a calendar function `future_event(dates)`; in a backtest the dates are still inside `df`."""
    if future_event is not None:
        return np.asarray(future_event(dates), dtype=int)
    known = df.set_index("ds").event.reindex(dates)
    if known.isna().any():
        raise ValueError("event flag unknown for dates after the data ends: pass future_event=<calendar function>")
    return known.to_numpy()


def forecast_window(df: pd.DataFrame, cutoff: pd.Timestamp, H: int, use_event: bool,
                    future_event=None) -> np.ndarray:
    """Forecast the H days after `cutoff` using ONLY data up to `cutoff`."""
    d = df[df.ds <= cutoff].reset_index(drop=True)
    ly = np.log(d.y.to_numpy())
    last7 = pd.Series(ly).rolling(7).mean().to_numpy()
    out = np.empty(H)
    for k in range(1, H + 1):
        # training origins t whose target t+k is already observed (t+k <= last index)
        t = np.arange(6, len(d) - k)
        tgt = d.iloc[t + k]
        X = np.column_stack([ly[t], last7[t], calendar(tgt.ds, tgt.event.to_numpy(), use_event)])
        model = make_pipeline(StandardScaler(), Ridge(alpha=1.0)).fit(X, ly[t + k])
        fut = pd.Series([cutoff + pd.Timedelta(days=k)])
        ev = event_flags(fut, df, future_event) if use_event else np.zeros(1)   # only the event model needs it
        x_now = np.column_stack([[ly[-1]], [last7[-1]], calendar(fut, ev, use_event)])
        out[k - 1] = np.exp(model.predict(x_now)[0])
    return out


def add_light(cv: pd.DataFrame, df: pd.DataFrame, name: str) -> pd.DataFrame:
    """Return cv with extra columns Light (with event flag) and LightNoEvent, same windows."""
    H = CONFIGS[name]["H"]
    cv = cv.sort_values(["cutoff", "ds"]).reset_index(drop=True)
    for col, use_event in [("Light", True), ("LightNoEvent", False)]:
        cv[col] = np.concatenate([forecast_window(df, c, H, use_event) for c in sorted(cv.cutoff.unique())])
    return cv


def get_full_cv(name: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    df = load(name)
    return df, add_light(get_cv(df, name), df, name)


def main() -> None:
    df, cv = get_full_cv("pm25")
    print(score_table(cv, df, ["Naive", "SeasonalNaive", "AutoETS", "MSTL", "LightNoEvent", "Light"]).round(3).to_string())
    ev = cv.merge(df[["ds", "event"]], on="ds")
    print("\nWAPE on Nowruz days (1-13 Farvardin) vs all other days")
    for m in ["Naive", "AutoETS", "LightNoEvent", "Light"]:
        e, o = ev[ev.event == 1], ev[ev.event == 0]
        print(f"  {m:13s} Nowruz days (n={len(e)}): {wape(e.y, e[m]):.3f}   other days (n={len(o)}): {wape(o.y, o[m]):.3f}")


if __name__ == "__main__":
    main()

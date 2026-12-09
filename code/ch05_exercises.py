"""Chapter 05 - code behind the exercise solutions."""
from __future__ import annotations

import warnings

import numpy as np
import pandas as pd

import ch05_gate
import ch05_light
from ch05_backtest import mase_window, smape, wape
from ch05_intervals import LAG, MIN_FINISHED, conformal_quantile
from ch05_light import get_full_cv

warnings.filterwarnings("ignore")


def exercise_1() -> None:
    """Metrics by hand on 4 days with a seasonal period of 4 (toy numbers)."""
    history = np.array([100, 120, 90, 110, 104, 126, 92, 112], dtype=float)  # 2 "weeks" of 4 days
    y = np.array([108, 130, 95, 118], dtype=float)
    f = np.array([104, 126, 92, 112], dtype=float)                           # seasonal naive = last "week"
    print(f"MAE={np.mean(np.abs(y - f)):.2f}  WAPE={wape(y, f):.3f}  sMAPE={smape(y, f):.3f}  "
          f"MASE={mase_window(y, f, history, m=4):.3f}")


def exercise_2(cv: pd.DataFrame) -> None:
    """Make the gate stricter or looser: K (how many windows it looks at) and the margin."""
    for k, margin in [(8, 0.95), (16, 0.95), (8, 1.0), (8, 0.8)]:
        r = ch05_gate.run_gate(cv, "Light", k=k, margin=margin)
        shown = r[r.show]
        w = shown.abs_err_candidate.sum() / shown.abs_y.sum() if len(shown) else float("nan")
        print(f"K={k:2d} margin={margin}: shown {len(shown):3d}/{len(r)}  WAPE on shown windows = {w:.3f}")


def exercise_3(cv: pd.DataFrame) -> None:
    """Conformal intervals on ABSOLUTE errors instead of relative ones (80%)."""
    cutoffs = sorted(cv.cutoff.unique())
    covered, widths = [], []
    for j in range(MIN_FINISHED + LAG, len(cutoffs)):
        past = cv[cv.cutoff.isin(cutoffs[: j - LAG + 1])]
        cur = cv[cv.cutoff == cutoffs[j]]
        q = conformal_quantile((past.y - past.Light).abs().to_numpy(), 0.8)
        covered += list(((cur.y >= cur.Light - q) & (cur.y <= cur.Light + q)))
        widths.append(2 * q)
    print(f"absolute-error conformal: coverage={np.mean(covered):.3f}  mean width={np.mean(widths):.1f}")


def exercise_5(df: pd.DataFrame) -> None:
    """Lag-1 and lag-7 autocorrelation of the daily series, and of the day-to-day changes."""
    y = df.set_index("ds").y
    print(f"lag-1 autocorrelation = {y.autocorr(1):.3f}   lag-7 = {y.autocorr(7):.3f}   "
          f"lag-1 of the day-to-day changes = {y.diff().autocorr(1):.3f}")


def exercise_4(df: pd.DataFrame, cv: pd.DataFrame) -> None:
    """Ablation: how many yearly sin/cos harmonics does the light model need? (0 = none at all)"""
    base = cv[["unique_id", "ds", "cutoff", "y"]]
    for k in (0, 1, 2, 4):
        ch05_light.K_HARMONICS = k
        out = ch05_light.add_light(base, df, "pm25")
        print(f"yearly harmonics = {k}:  WAPE = {wape(out.y, out.Light):.3f}")
    ch05_light.K_HARMONICS = 2


if __name__ == "__main__":
    data, cv_all = get_full_cv("pm25")
    print("Exercise 1");  exercise_1()
    print("\nExercise 2"); exercise_2(cv_all)
    print("\nExercise 3"); exercise_3(cv_all)
    print("\nExercise 4"); exercise_4(data, cv_all)
    print("\nExercise 5"); exercise_5(data)

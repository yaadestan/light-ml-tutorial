"""Chapter 05 - what is inside the series? Decomposition with statsmodels MSTL (weekly + yearly seasonality).

We work on log(y): effects of weather and season are multiplicative ("x1.4"), and in logs they become additive.
"""
from __future__ import annotations

import numpy as np
from statsmodels.tsa.seasonal import MSTL

from ch05_backtest import load


def main() -> None:
    df = load("pm25")
    y = np.log(df.set_index("ds").y.asfreq("D"))
    res = MSTL(y, periods=(7, 365)).fit()
    print(f"std of log(y):                 {y.std():.3f}")
    print(f"std of the weekly component:   {res.seasonal['seasonal_7'].std():.3f}")
    print(f"std of the yearly component:   {res.seasonal['seasonal_365'].std():.3f}")
    print(f"std of the trend:              {res.trend.std():.3f}")
    print(f"std of the remainder:          {res.resid.std():.3f}")

    names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    wk = np.exp(res.seasonal["seasonal_7"].groupby(y.index.day_of_week).mean())
    print("\nweekly pattern, multiplier vs an average day:   " + "  ".join(f"{n} {v:.2f}" for n, v in zip(names, wk)))
    yr = np.exp(res.seasonal["seasonal_365"].groupby(y.index.month).mean())
    print("yearly pattern, multiplier by Gregorian month:  " + "  ".join(f"{m} {v:.2f}" for m, v in yr.items()))
    tr = np.exp(res.trend).resample("YS").mean()
    print("\nyearly level (exp of the trend, ug/m3):  " + "  ".join(f"{d.year} {v:.1f}" for d, v in tr.items()))


if __name__ == "__main__":
    main()

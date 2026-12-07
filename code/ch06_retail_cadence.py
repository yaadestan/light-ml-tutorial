"""Chapter 06 - recurring purchases in UCI Online Retail II, evaluated on a held-out period.

Run from the project root:  uv run python code/ch06_retail_cadence.py
The first run parses a 45 MB Excel file (about 2-3 minutes) and caches a CSV next to it.
Dataset: UCI "Online Retail II" (CC BY 4.0), a UK online gift-ware wholesaler, 2009-2011.
"""
from __future__ import annotations

from datetime import date, timedelta

import numpy as np
import pandas as pd
import polars as pl

from ch06_cadence import cadence_stats
from common import dataset_dir

FOLDER = dataset_dir("online-retail-ii")  # data/online-retail-ii/ (downloaded + SHA-256 checked)
CACHE = FOLDER / "events_clean.csv"
CUTOFF = pd.Timestamp("2011-06-30")  # we "stand" here and look only at the past
HORIZON_DAYS = 60                    # predictions whose date falls in the next 60 days are scored


def load_events() -> pd.DataFrame:
    """One row per (customer, product, day) with the total quantity bought that day."""
    if CACHE.exists():
        return pd.read_csv(CACHE, parse_dates=["day"])
    xlsx = FOLDER / "online_retail_II.xlsx"
    sheets = pd.read_excel(xlsx, sheet_name=None, engine="openpyxl", dtype={"Invoice": str, "StockCode": str})
    df = pd.concat(sheets.values(), ignore_index=True)
    df = df.dropna(subset=["Customer ID"])
    df = df[~df["Invoice"].str.startswith("C")]               # cancellations / returns
    df = df[(df["Quantity"] > 0) & (df["Price"] > 0)]
    df = df[df["StockCode"].str.match(r"^\d{5}")]             # real products (drop POST, M, DOT...)
    df["customer"] = df["Customer ID"].astype(int)
    df["day"] = df["InvoiceDate"].dt.normalize()
    ev = (
        df.groupby(["customer", "StockCode", "day"], as_index=False)["Quantity"].sum()
        .rename(columns={"StockCode": "product", "Quantity": "qty"})
    )
    ev.to_csv(CACHE, index=False)
    return ev


events = load_events()
print(f"events (customer x product x day): {len(events):,}   "
      f"customers: {events.customer.nunique():,}   products: {events['product'].nunique():,}")
print(f"date range: {events.day.min().date()} .. {events.day.max().date()}")

# Optional detour: the same 'gap between purchases' computation in polars, to show both give
# the same numbers (polars 2.x: group_by + diff over a sorted column).
pl_gaps = (
    pl.from_pandas(events)
    .sort(["customer", "product", "day"])
    .with_columns((pl.col("day").diff().over(["customer", "product"]).dt.total_days()).alias("gap"))
    .drop_nulls("gap")["gap"]
    .sum()
)
pd_ev = events.sort_values(["customer", "product", "day"])
pd_gaps = pd_ev.groupby(["customer", "product"])["day"].diff().dt.days.dropna().sum()
print(f"sum of all gaps: polars={pl_gaps:.0f} pandas={pd_gaps:.0f} equal={int(pl_gaps) == int(pd_gaps)}")

# ---- Detect on the past only ------------------------------------------------------
past = events[events.day <= CUTOFF]
future = events[events.day > CUTOFF]
first_after = future.groupby(["customer", "product"])["day"].min()
qty_after = future.sort_values("day").groupby(["customer", "product"])["qty"].first()

EVAL_TOL = 7  # days: one fixed yardstick for every method, so comparisons are fair

rows = []
for (cust, prod), g in past.groupby(["customer", "product"]):
    days = [d.date() for d in g["day"]]
    c = cadence_stats(days)  # None if < 5 events or median gap < 5 days
    if c is None:
        continue
    last = max(days)
    rows.append(
        {
            "customer": cust, "product": prod, "n_events": c.n_events,
            "has_cadence": c.share_on_time >= 0.6,
            "label": c.label, "period": c.period_days, "share": c.share_on_time,
            "confidence": c.confidence,
            # the date prediction is identical for gated and ungated pairs:
            "pred_date": pd.Timestamp(c.next_date(last)),
            "typ_qty": float(g["qty"].median()),
            "last_qty": float(g.sort_values("day")["qty"].iloc[-1]),
        }
    )
pairs = pd.DataFrame(rows)
print(f"\npairs with >= 5 purchase days and median gap >= 5d before the cutoff: {len(pairs):,}")
print(f"  accepted as recurring (share on time >= 0.6): {pairs.has_cadence.sum():,} ({pairs.has_cadence.mean():.1%})")
print("  labels:", pairs[pairs.has_cadence].label.value_counts().head(6).to_dict())

# ---- Score: only pairs whose predicted date falls inside the evaluation horizon ----
end = CUTOFF + timedelta(days=HORIZON_DAYS)
scored = pairs[pairs.pred_date.between(CUTOFF + timedelta(days=1), end)].copy()
key = list(zip(scored["customer"], scored["product"]))
scored["actual_date"] = [first_after.get(k, pd.NaT) for k in key]
scored["actual_qty"] = [qty_after.get(k, np.nan) for k in key]
scored["err_days"] = (scored.actual_date - scored.pred_date).dt.days
scored["hit"] = scored.err_days.abs() <= EVAL_TOL  # NaN (no purchase yet) compares False

print(f"\nscored pairs (predicted date in the next {HORIZON_DAYS} days): {len(scored):,}")
groups = [
    ("ungated: every pair", scored),
    ("gated: detector said 'recurring'", scored[scored.has_cadence]),
    ("rejected by the detector", scored[~scored.has_cadence]),
]
for name, sub in groups:
    print(f"  {name:<36} n={len(sub):>5}  hit rate (+-{EVAL_TOL}d)={sub.hit.mean():.3f}  "
          f"bought at all={sub.actual_date.notna().mean():.3f}")

print("\nhit rate by share of on-time gaps (the detector's evidence):")
print(scored.groupby(pd.cut(scored.share, [-0.01, 0.2, 0.4, 0.6, 0.8, 1.0]), observed=True)
      .agg(n=("hit", "size"), hit_rate=("hit", "mean")).round(3))
print("hit rate by number of past purchase days:")
print(scored.groupby(pd.cut(scored.n_events, [4, 5, 6, 8, 12, 1000]), observed=True)
      .agg(n=("hit", "size"), hit_rate=("hit", "mean")).round(3))
print("hit rate by median gap (days):")
print(scored.groupby(pd.cut(scored.period, [0, 10, 20, 40, 80, 1000]), observed=True)
      .agg(n=("hit", "size"), hit_rate=("hit", "mean")).round(3))

# Quantity, scored on pairs that did buy in the window: is the typical quantity within 25%?
q = scored[scored.actual_qty.notna()]
within = lambda pred: float(((q.actual_qty - pred).abs() <= 0.25 * q.actual_qty).mean())
print(f"\nquantity (n={len(q)} pairs that bought): within 25% of actual -> "
      f"median-of-history {within(q.typ_qty):.3f}  last-value {within(q.last_qty):.3f}")

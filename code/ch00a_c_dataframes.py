"""Chapter 00a, part C: pandas and polars side by side (Persian reviews + bike sharing).
Run:  uv run python code/ch00a_c_dataframes.py
"""
import sys

import pandas as pd
import polars as pl

import common

sys.stdout.reconfigure(encoding="utf-8")
pd.set_option("display.width", 140)
pd.set_option("display.max_colwidth", 50)

train_path = common.dataset_file("dksf-sentiment", "train.parquet")
test_path = common.dataset_file("dksf-sentiment", "test.parquet")
LABELS = {0: "negative", 1: "positive", 2: "neutral"}

print("=== 1. load + inspect ===")
pdf = pd.read_parquet(train_path)
pldf = pl.read_parquet(train_path)
print("pandas  shape:", pdf.shape, "| polars shape:", pldf.shape)
print(pdf.dtypes.to_dict())
print(pldf.schema)

print("\n=== 2. add a column, select, filter ===")
pdf["n_chars"] = pdf["text"].str.len()
pdf["label_name"] = pdf["label"].map(LABELS)
long_neg_pd = pdf[(pdf["label"] == 0) & (pdf["n_chars"] > 300)]
pldf = pldf.with_columns(
    pl.col("text").str.len_chars().alias("n_chars"),
    pl.col("label").replace_strict(LABELS, return_dtype=pl.String).alias("label_name"),
)
long_neg_pl = pldf.filter((pl.col("label") == 0) & (pl.col("n_chars") > 300))
print("long negative reviews: pandas", len(long_neg_pd), "| polars", long_neg_pl.height)
# `and` / `or` / `not` cannot work on whole columns; use & | ~ and put EVERY comparison in parentheses
# (without them, `&` binds tighter than `==` and `>` and the expression breaks).
try:
    pdf[(pdf["label"] == 0) and (pdf["n_chars"] > 300)]
except ValueError as err:
    print("`and` on columns fails:", str(err).split(".")[0])
neg_or_long = pdf[(pdf["label"] == 0) | (pdf["n_chars"] > 300)]
not_long_neg = pdf[~((pdf["label"] == 0) & (pdf["n_chars"] > 300))]
print("negative OR long:", len(neg_or_long), "| all rows except long negatives:", len(not_long_neg))

print("\n=== 3. groupby / aggregate ===")
g_pd = pdf.groupby("label_name").agg(n=("text", "size"), median_chars=("n_chars", "median")).sort_index()
print(g_pd)
g_pl = (pldf.group_by("label_name")
        .agg(pl.len().alias("n"), pl.col("n_chars").median().alias("median_chars"))
        .sort("label_name"))
print(g_pl)

print("\n=== 4. join / merge: attach a per-label weight table ===")
weights = pd.DataFrame({"label_name": ["negative", "positive", "neutral"], "weight": [1.0, 1.0, 2.0]})
joined_pd = pdf.merge(weights, on="label_name", how="left")
joined_pl = pldf.join(pl.from_pandas(weights), on="label_name", how="left")
print("pandas weight sum:", joined_pd["weight"].sum(), "| polars weight sum:", joined_pl["weight"].sum())

print("\n=== 5. missing values + sorting ===")
tmp = pd.DataFrame({"x": [3.0, None, 1.0, None, 5.0]})
print("isna count:", int(tmp["x"].isna().sum()), "| fillna(median):", tmp["x"].fillna(tmp["x"].median()).tolist())
print("sorted desc:", tmp.sort_values("x", ascending=False)["x"].tolist(), "(NaN goes last)")
tl = pl.DataFrame({"x": [3.0, None, 1.0, None, 5.0]})
print("polars null_count:", tl["x"].null_count(), "| fill_null(median):", tl["x"].fill_null(tl["x"].median()).to_list())

print("\n=== 6. time index (bike sharing, daily) ===")
day = common.dataset_file("bike-sharing", "day.csv")
bike = pd.read_csv(day, parse_dates=["dteday"]).set_index("dteday")["cnt"]
print(bike.head(3).to_dict())
print("date range:", bike.index.min().date(), "->", bike.index.max().date(), "| rows:", len(bike))
monthly = bike.resample("MS").sum()  # MS = month start
print("monthly sums, first 3:", monthly.head(3).to_dict())
roll7 = bike.rolling(7).mean()  # first 6 values are NaN: window not full yet
print("rolling-7 NaNs:", int(roll7.isna().sum()), "| value on 2011-01-08:", round(roll7.loc["2011-01-08"], 1))
print("by weekday (0=Monday) median:", bike.groupby(bike.index.day_of_week).median().to_dict())

# polars group_by_dynamic / rolling_* assume the time column is sorted and do NOT sort it for you
bl = pl.read_csv(day, try_parse_dates=True).select("dteday", "cnt").sort("dteday")
monthly_pl = bl.group_by_dynamic("dteday", every="1mo").agg(pl.col("cnt").sum())
print("polars monthly sums, first 3:", monthly_pl.head(3)["cnt"].to_list())
roll_pl = bl.with_columns(pl.col("cnt").rolling_mean(window_size=7).alias("roll7"))
print("polars rolling-7 nulls:", roll_pl["roll7"].null_count())
assert monthly.head(3).tolist() == monthly_pl.head(3)["cnt"].to_list()
print("pandas and polars agree on monthly sums: True")

print("\n=== 7. lazy polars (query plan, runs once) ===")
lazy = (pl.scan_parquet(train_path)
        .filter(pl.col("label") != 2)
        .group_by("label").agg(pl.len().alias("n"))
        .sort("label"))
print(lazy.collect())

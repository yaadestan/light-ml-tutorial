"""Chapter 00a exercise solutions. Run:  uv run python code/ch00a_e_exercises.py"""
import sys

import numpy as np
import pandas as pd
import polars as pl

import common

sys.stdout.reconfigure(encoding="utf-8")
rev = pd.read_parquet(common.dataset_file("dksf-sentiment", "train.parquet"))
day = common.dataset_file("bike-sharing", "day.csv")
bike = pd.read_csv(day, parse_dates=["dteday"]).set_index("dteday")["cnt"]

print("--- Exercise 1: days above the 90th percentile (numpy, pandas, polars) ---")
thr = np.quantile(bike.to_numpy(), 0.9)
n_np = int((bike.to_numpy() > thr).sum())
n_pd = int((bike > bike.quantile(0.9)).sum())
dfp = pl.read_csv(day)
n_pl = dfp.filter(pl.col("cnt") > pl.col("cnt").quantile(0.9)).height
print("threshold:", thr, "| counts:", n_np, n_pd, n_pl)

print("--- Exercise 2: positive share by review-length quartile ---")
sub = rev[rev["label"] != 2].copy()
sub["len_q"] = pd.qcut(sub["text"].str.len(), 4, labels=["Q1 short", "Q2", "Q3", "Q4 long"])
print(sub.groupby("len_q", observed=True)["label"].mean().round(3).to_dict())

print("--- Exercise 3: how many reviews contain a ZWNJ, per label (polars) ---")
res = (pl.from_pandas(rev).with_columns(pl.col("text").str.contains("\u200c").alias("has_zwnj"))
       .group_by("label").agg(pl.col("has_zwnj").mean().round(3).alias("share"), pl.len().alias("n"))
       .sort("label"))
print(res)

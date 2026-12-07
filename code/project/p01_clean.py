"""Project chapter 1: messy raw data. Audit the raw file, then clean it step by step (with a row waterfall).

Run: uv run python code/project/p01_clean.py     (needs p00_prepare.py first; it runs it if missing)
Output: outputs/project/clean.parquet
"""
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import plib  # noqa: E402
import p00_prepare  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
raw = pd.read_parquet(p00_prepare.main())
print(f"raw rows: {len(raw)}")

# A tiny worked example of the text pipeline used everywhere in this project:
demo = "كيفيت غذا ۱۲۳ عاااالیییی بود!!"      # Arabic yeh/kaf, Persian digits, stretched letters, punctuation
print("before:", repr(demo))
print("after: ", repr(plib.prepare(demo)))

# ---- 1) wrong types: ids that are not numbers, timestamps that do not parse --------------------
bad_id = pd.to_numeric(raw.commentId, errors="coerce").isna()
print(f"\n[types] commentId that is not a number: {int(bad_id.sum())} rows (the id column contains a piece of comment text)")
print(f"[types] createdDate that failed to parse: {int(raw.createdDate.isna().sum())} rows | rating missing: {int(raw.rating.isna().sum())}")

# ---- 2) letters, ZWNJ, digits: how inconsistent is the writing? ------------------------------
t = raw.commentText.dropna()
share = lambda pat: float(t.str.contains(pat, regex=True).mean())
print("\n[writing] share of comments containing ...")
print(f"  Arabic yeh (ي)  {share('ي'):.3f} | Arabic kaf (ك) {share('ك'):.3f} | ZWNJ {share(chr(0x200c)):.3f}")
print(f"  Persian digits  {share('[۰-۹]'):.3f} | Arabic digits   {share('[٠-٩]'):.3f} | ASCII digits {share('[0-9]'):.3f}")
sample = t.sample(300_000, random_state=plib.SEED)
vocab_raw = len({w for s in sample for w in s.split()})
vocab_norm = len({w for s in sample for w in plib.normalize(s).split()})
print(f"[writing] distinct words in a 300000-comment sample: raw {vocab_raw} -> normalized {vocab_norm} "
      f"({1 - vocab_norm / vocab_raw:.1%} fewer)")

# ---- 3) missing, empty, extreme lengths -------------------------------------------------------
n_miss = int(raw.commentText.isna().sum())
n_blank = int((raw.commentText.fillna("x").str.strip() == "").sum())
ln = t.str.len()
print(f"\n[text] missing {n_miss} ({n_miss / len(raw):.1%}), blank {n_blank}")
print(f"[text] length: median {int(ln.median())}, p99 {int(ln.quantile(.99))}, p99.9 {int(ln.quantile(.999))}, max {int(ln.max())}")
print(f"[text] one or two characters only: {int((ln <= 2).sum())}")
print("[text] missing share by year:", {int(y): round(float(g.commentText.isna().mean()), 3)
                                         for y, g in raw.groupby(raw.createdDate.dt.year) if y >= 2020})

# ---- 4) duplicates and repeats ------------------------------------------------------------------
print(f"\n[dups] comment texts that already appeared earlier (exact): {int(t.duplicated().sum())} ({t.duplicated().mean():.1%})")
top = t.value_counts().head(3)
print("[dups] most frequent texts:", [(k, int(v)) for k, v in top.items()])
rep = raw.dropna(subset=["commentText"]).groupby(["customer", "commentText"]).size()
print(f"[dups] one customer sending the same text 3+ times: {int((rep >= 3).sum())} (customer, text) pairs, max {int(rep.max())} times")

# ---- 5) the scale of `rating` changed (this decides which years we can use) ----------------
print("\n[scale] rating values by year (share of rows):")
tab = pd.crosstab(raw.createdDate.dt.year, raw.rating, normalize="index").round(2)
print(tab.loc[2018:2024].to_string())

# ---- 6) the cleaning pipeline with a waterfall ----------------------------------------------------
steps = [("raw", len(raw))]
df = raw[~bad_id & raw.createdDate.notna()].copy()
steps.append(("drop broken rows (type errors)", len(df)))
df = df[df.commentText.notna()]
steps.append(("drop missing text", len(df)))
df = df[df.feeling.isin(["HAPPY", "SAD"])]
steps.append(("keep only HAPPY / SAD labels", len(df)))
df = df[df.createdDate >= "2020-01-01"]
steps.append(("keep 2020-01-01 onward (stable rating scale)", len(df)))
df["norm"] = [plib.prepare(s) for s in df.commentText]
df = df[df.norm.str.len() >= 2]
steps.append(("drop texts that are empty after normalization", len(df)))
print("\n[waterfall]")
prev = None
for name, n in steps:
    print(f"  {name:48s} {n:8d}" + ("" if prev is None else f"  ({n - prev:+d})"))
    prev = n

df = df.rename(columns={"createdDate": "ts", "commentText": "text", "code": "vendor"})
df["y"] = (df.feeling == "SAD").astype("int8")            # 1 = negative review (what support wants)
df["year"] = df.ts.dt.year.astype("int16")
df = df.sort_values("ts", kind="stable").reset_index(drop=True)
df["seen_before"] = df.duplicated("norm").astype("int8")      # same normalized text appeared earlier
print(f"\n[clean] rows {len(df)} | negative share {df.y.mean():.3f} | unique normalized texts {df.norm.nunique()} "
      f"| rows whose text already appeared before {int(df.seen_before.sum())} ({df.seen_before.mean():.1%})")
print("[clean] negative share by year:", {int(y): round(float(v), 3) for y, v in df.groupby("year").y.mean().items()})

cols = ["commentId", "ts", "year", "customer", "text", "norm", "y", "rating", "rate", "status", "vendor", "seen_before"]
dest = plib.OUT / "clean.parquet"
tmp = dest.with_suffix(".parquet.part")
df[cols].to_parquet(tmp, index=False)
os.replace(tmp, dest)
print("saved", dest.name)

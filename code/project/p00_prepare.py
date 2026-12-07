"""Project step 0: load the raw SnappFood comments once, drop/hash personal fields, cache a compact parquet.

Run: uv run python code/project/p00_prepare.py
Output: outputs/project/reviews_raw.parquet  (atomic write; later scripts reuse it)
"""
import hashlib
import os
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # make `import common` work
import common  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")

USE = ["commentId", "createdDate", "customerId", "commentText", "rating", "rate", "feeling", "status",
       "expeditionType", "code"]
SALT = "light-ml-tutorial"  # a fixed salt: the hash only has to be stable, not secret


def pseudonym(x) -> str:
    """Stable pseudonym of a customer id. The raw id never leaves this function."""
    if pd.isna(x):
        return ""
    return hashlib.sha256(f"{SALT}:{int(x)}".encode()).hexdigest()[:12]


def main() -> Path:
    out = common.out_dir() / "project"
    out.mkdir(exist_ok=True)
    dest = out / "reviews_raw.parquet"
    if dest.exists():
        print(f"cached: {dest.name} ({dest.stat().st_size / 1e6:.0f} MB)")
        return dest
    src = common.dataset_file("snappfood-comments", "comments.csv")
    # Only the columns we need; `sender` (a first name) is never read at all.
    df = pd.read_csv(src, usecols=USE, dtype={"commentId": "string", "commentText": "string", "feeling": "string",
                                              "expeditionType": "string", "code": "string"})
    df["customer"] = df.pop("customerId").map(pseudonym)       # hash, then the raw id is gone
    df["createdDate"] = pd.to_datetime(df["createdDate"], errors="coerce")
    tmp = dest.with_suffix(".parquet.part")
    df.to_parquet(tmp, index=False)
    os.replace(tmp, dest)                                         # atomic: no half-written cache
    print(f"rows: {len(df)}  columns: {list(df.columns)}  -> {dest.name} ({dest.stat().st_size / 1e6:.0f} MB)")
    return dest


if __name__ == "__main__":
    main()

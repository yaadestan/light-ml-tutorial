"""Chapter 09 helpers: SMS data loading, immutable shards, manifest + checksums."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd

import common


def load_sms() -> pd.DataFrame:
    """Return the SMS Spam Collection as columns: ts (int), label (0 ham / 1 spam), text.

    The dataset has NO timestamps. We use the file order as a *pseudo* timeline,
    only to practise temporal splitting mechanics. Exact duplicate texts are dropped
    (keeping the first) because duplicates across splits are a classic leakage source.
    """
    folder = common.dataset_dir("sms-spam")
    df = pd.read_csv(folder / "SMSSpamCollection", sep="\t", header=None,
                     names=["label", "text"], quoting=3, encoding="utf-8")  # quoting=3: treat " as ordinary text
    df = df.drop_duplicates(subset="text", keep="first").reset_index(drop=True)
    df["label"] = (df["label"] == "spam").astype(int)
    df.insert(0, "ts", range(len(df)))
    return df


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):  # read 1 MiB at a time
            h.update(chunk)
    return h.hexdigest()


def write_shards(df: pd.DataFrame, folder: Path, shard_size: int, start_index: int = 0) -> list[dict]:
    """Write df as immutable JSON-lines shards. Existing shard files are never overwritten."""
    folder.mkdir(parents=True, exist_ok=True)
    entries = []
    for i, lo in enumerate(range(0, len(df), shard_size)):
        part = df.iloc[lo:lo + shard_size]
        path = folder / f"shard-{start_index + i:04d}.jsonl"
        if path.exists():
            raise FileExistsError(f"{path} already exists: shards are immutable")
        part.to_json(path, orient="records", lines=True, force_ascii=False)
        os.chmod(path, 0o444)  # read-only on disk: a guard rail, not real security
        entries.append({"file": path.name, "rows": len(part), "ts_min": int(part.ts.min()),
                        "ts_max": int(part.ts.max()), "sha256": sha256_file(path)})
    return entries


def write_manifest(folder: Path, shards: list[dict], splits: dict, version: str) -> str:
    """Write manifest.json and return the dataset version id (sha256 of its content)."""
    manifest = {"version": version, "schema": {"ts": "int", "label": "int", "text": "str"},
                "shards": shards, "splits": splits}
    body = json.dumps(manifest, indent=2, sort_keys=True)
    path = folder / "manifest.json"
    path.write_text(body, encoding="utf-8")
    return hashlib.sha256(body.encode("utf-8")).hexdigest()


def verify_manifest(folder: Path) -> list[str]:
    """Return a list of problems (empty list = dataset intact)."""
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    problems = []
    for s in manifest["shards"]:
        p = folder / s["file"]
        if not p.exists():
            problems.append(f"missing {s['file']}")
        elif sha256_file(p) != s["sha256"]:
            problems.append(f"checksum mismatch {s['file']}")
    return problems


def load_split(folder: Path, split: str) -> pd.DataFrame:
    """Load the shards that belong to a named split ('train' / 'val' / 'test')."""
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    problems = verify_manifest(folder)
    if problems:  # never train or evaluate on data that fails its checksum
        raise RuntimeError(f"dataset corrupted: {problems}")
    names = manifest["splits"][split]
    return pd.concat([pd.read_json(folder / n, lines=True) for n in names], ignore_index=True)


def psi(ref, cur, bins=10, eps=1e-4):
    """Population Stability Index. Bin edges come from the REFERENCE quantiles only."""
    edges = np.quantile(ref, np.linspace(0, 1, bins + 1))
    edges[0], edges[-1] = -np.inf, np.inf
    edges = np.unique(edges)
    r = np.histogram(ref, edges)[0] / len(ref)
    c = np.histogram(cur, edges)[0] / len(cur)
    r, c = np.clip(r, eps, None), np.clip(c, eps, None)  # eps: an empty bin must not give log(0)
    return float(np.sum((c - r) * np.log(c / r)))

"""Shared helpers: dataset download/cache under ../data and a fixed seed."""
from __future__ import annotations

import io
import sys
import zipfile
from pathlib import Path

import requests

SEED = 42
ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
OUT_DIR = ROOT / "outputs"  # figures / exported artifacts (git-ignored too)


def _ensure(p: Path) -> Path:
    p.mkdir(parents=True, exist_ok=True)
    return p


def download(url: str, name: str, timeout: int = 120) -> Path:
    """Download `url` once into data/<name>; later calls reuse the cached file."""
    dest = _ensure(DATA_DIR) / name
    if dest.exists() and dest.stat().st_size > 0:
        return dest
    resp = requests.get(url, timeout=timeout)
    resp.raise_for_status()
    dest.write_bytes(resp.content)
    return dest


def download_zip(url: str, folder: str, timeout: int = 300) -> Path:
    """Download a zip and extract it into data/<folder>/ (cached)."""
    dest = _ensure(DATA_DIR) / folder
    if dest.exists() and any(dest.iterdir()):
        return dest
    resp = requests.get(url, timeout=timeout)
    resp.raise_for_status()
    dest.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(io.BytesIO(resp.content)) as zf:
        zf.extractall(dest)
    return dest


def out_dir() -> Path:
    return _ensure(OUT_DIR)


# ---------------------------------------------------------------------------
# Registry-based datasets (see code/datasets_registry.py and code/get_data.py)
# ---------------------------------------------------------------------------
def dataset_dir(name: str) -> Path:
    """Folder with the verified files of dataset `name` (SHA-256 checked).

    Order: data/<name>/ (complete + hash ok) -> datasets/<name>/ (tracked offline copy, if the
    licence allows one) -> download into data/<name>/. Set LIGHTML_OFFLINE=1 to forbid the
    network. Progress messages go to stderr so a script's stdout stays clean.
    """
    import get_data  # sibling module in code/

    get_data.LOG = sys.stderr
    try:
        return get_data.ensure_dataset(name, prefer_bundled=True, quiet=True)
    finally:
        get_data.LOG = None


def dataset_file(name: str, filename: str) -> Path:
    """Path of one file inside dataset `name` (downloads the dataset first if needed)."""
    p = dataset_dir(name) / filename
    if not p.is_file():
        raise FileNotFoundError(f"{filename!r} is not part of dataset {name!r}: see code/datasets_registry.py")
    return p

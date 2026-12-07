"""Download the tutorial datasets into data/<name>/ (verified, resumable).

Usage (from the project root):
    uv run python code/get_data.py --list
    uv run python code/get_data.py sms-spam bike-sharing
    uv run python code/get_data.py all                 # everything except the LARGE datasets
    uv run python code/get_data.py all --include-large
    uv run python code/get_data.py --verify            # only check hashes of what is on disk
    uv run python code/get_data.py nab --force         # download again

Design notes (why it looks like this):
  * every file is written to "<file>.part" and renamed only after the SHA-256 matched
    (a crash never leaves a half file that looks complete);
  * an interrupted download resumes with an HTTP Range request;
  * network calls have timeouts and a bounded number of retries with exponential
    backoff and jitter; a mirror URL is tried when the main URL fails;
  * a hash mismatch is never retried silently: the file is kept as "<file>.bad".

Messages are bilingual (Persian | English).
Exit code: 0 = all requested datasets are available, 1 = at least one failed, 2 = usage error.
"""
from __future__ import annotations

import argparse
import hashlib
import os
import random
import sys
import time
import zipfile
from pathlib import Path

import requests

try:  # use the operating-system trust store (corporate proxies / custom CAs); optional
    import truststore

    truststore.inject_into_ssl()
except Exception:  # pragma: no cover - plain certifi is used instead
    pass

from datasets_registry import REGISTRY

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
BUNDLED_DIR = ROOT / "datasets"  # small redistributable copies tracked in git
LARGE_BYTES = 100 * 1000 * 1000
RETRIES = 4
CONNECT_TIMEOUT = 20
READ_TIMEOUT = 90
UA = {"User-Agent": "light-ml-tutorial/1.0", "Accept-Encoding": "identity"}


class DatasetError(RuntimeError):
    pass


LOG = None  # stream for messages; common.dataset_dir sets it to stderr so script output stays clean


def _out():
    return LOG or sys.stdout


def say(fa: str, en: str) -> None:
    print(f"{fa}  |  {en}", file=_out(), flush=True)


# ---------------------------------------------------------------- registry helpers
def final_files(entry: dict) -> list[dict]:
    """Files that must exist in data/<name>/ when the dataset is complete."""
    return entry["provides"] if entry.get("provides") else entry["files"]


def download_bytes(entry: dict) -> int:
    return sum(f["size_bytes"] or 0 for f in entry["files"])


def disk_bytes(entry: dict) -> int:
    return sum(f["size_bytes"] or 0 for f in final_files(entry))


def is_large(entry: dict) -> bool:
    return download_bytes(entry) > LARGE_BYTES


def human(n: int) -> str:
    x = float(n)
    for unit in ("B", "KB", "MB", "GB"):
        if x < 1000 or unit == "GB":
            return f"{x:.0f} {unit}" if unit == "B" else f"{x:.1f} {unit}"
        x /= 1000
    return str(n)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while chunk := fh.read(1 << 20):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------- completeness check
def check_dir(entry: dict, base: Path) -> list[str]:
    """Return a list of problems ([] means complete and every hash matches)."""
    problems = []
    for f in final_files(entry):
        p = base / f["filename"]
        if not p.is_file():
            problems.append(f"missing: {f['filename']}")
        elif f["size_bytes"] is not None and p.stat().st_size != f["size_bytes"]:
            problems.append(f"wrong size: {f['filename']} ({p.stat().st_size} != {f['size_bytes']})")
        elif f["sha256"] is not None and sha256_file(p) != f["sha256"]:
            problems.append(f"hash mismatch: {f['filename']}")
    return problems


# ---------------------------------------------------------------- download engine
def _progress(name: str, done: int, total: int | None, state: dict) -> None:
    now = time.time()
    tty = _out().isatty()
    if now - state["t"] < (0.5 if tty else 5) and not (total and done >= total):
        return
    state["t"] = now
    pct = f" {100 * done / total:5.1f}%" if total else ""
    line = f"    {name}: {human(done)}" + (f" / {human(total)}" if total else "") + pct
    if tty:
        print("\r" + line + "   ", end="", file=_out(), flush=True)
    else:
        print(line, file=_out(), flush=True)


def _fetch(url: str, part: Path, expected_size: int | None, label: str) -> None:
    """Download url into part, resuming if part already has bytes. Retries on network errors."""
    last: Exception | None = None
    for attempt in range(1, RETRIES + 1):
        try:
            pos = part.stat().st_size if part.exists() else 0
            headers = dict(UA)
            if pos:
                headers["Range"] = f"bytes={pos}-"
            with requests.get(url, stream=True, headers=headers, timeout=(CONNECT_TIMEOUT, READ_TIMEOUT)) as r:
                if r.status_code == 416 and pos:  # the .part is already complete; hash check decides
                    return
                r.raise_for_status()
                if pos and r.status_code == 206:
                    mode = "ab"
                else:  # server ignored Range (or fresh start): begin again
                    mode, pos = "wb", 0
                length = r.headers.get("Content-Length")
                total = pos + int(length) if length and length.isdigit() else expected_size
                if pos:
                    say(f"    ادامه از {human(pos)}", f"    resuming at {human(pos)}")
                state = {"t": 0.0}
                with open(part, mode) as fh:
                    for chunk in r.iter_content(1 << 20):
                        fh.write(chunk)
                        pos += len(chunk)
                        _progress(label, pos, total, state)
                if _out().isatty():
                    print(file=_out())
                if total and part.stat().st_size < total:
                    raise requests.ConnectionError("connection closed early")
            return
        except (requests.RequestException, OSError) as e:
            last = e
            status = getattr(getattr(e, "response", None), "status_code", None)
            if status is not None and 400 <= status < 500 and status not in (408, 429):
                break  # a client error (404, 403...) will not fix itself: do not retry
            if attempt == RETRIES:
                break
            wait = min(30.0, 2.0 ** attempt) + random.uniform(0, 1)  # backoff + jitter
            say(f"    خطای شبکه ({type(e).__name__})؛ تلاش دوباره {attempt}/{RETRIES - 1} پس از {wait:.0f} ثانیه",
                f"    network error ({type(e).__name__}); retry {attempt}/{RETRIES - 1} in {wait:.0f}s")
            time.sleep(wait)
    raise DatasetError(f"download failed: {url}: {last}")


def fetch_verified(f: dict, dest: Path) -> None:
    """Download f to dest (via dest.part), verify SHA-256, rename. Tries the mirror on failure."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    part = dest.with_name(dest.name + ".part")
    urls = [f["url"]] + ([f["mirror_url"]] if f.get("mirror_url") else [])
    errors = []
    for i, url in enumerate(urls):
        if i:
            say("  آدرس اصلی کار نکرد؛ تلاش با mirror", "  main URL failed; trying the mirror")
        try:
            _fetch(url, part, f["size_bytes"], dest.name)
        except DatasetError as e:
            errors.append(str(e))
            continue
        if f["sha256"] is not None:
            got = sha256_file(part)
            if got != f["sha256"]:
                bad = dest.with_name(dest.name + ".bad")
                os.replace(part, bad)
                errors.append(f"SHA-256 mismatch for {url}: expected {f['sha256']}, got {got} (kept as {bad.name})")
                continue
        else:
            say("  هشدار: هش ثبت نشده", "  warning: no hash recorded in the registry")
        os.replace(part, dest)
        return
    raise DatasetError(" ; ".join(errors))


def _extract(zip_path: Path, target: Path) -> None:
    root = target.resolve()
    with zipfile.ZipFile(zip_path) as zf:
        for m in zf.infolist():
            if m.is_dir() or m.filename.startswith("__MACOSX/") or m.filename.endswith(".DS_Store"):
                continue
            out = (target / m.filename).resolve()
            if root not in out.parents:  # zip-slip protection
                raise DatasetError(f"unsafe path in zip: {m.filename}")
            out.parent.mkdir(parents=True, exist_ok=True)
            tmp = out.with_name(out.name + ".part")
            with zf.open(m) as src, open(tmp, "wb") as dst:
                while chunk := src.read(1 << 20):
                    dst.write(chunk)
            os.replace(tmp, out)


def manual_steps(name: str) -> str:
    e = REGISTRY[name]
    zipped = any(f.get("extract") for f in e["files"])
    lines = [f"دانلود دستی / manual download for '{name}' (folder: {DATA_DIR / name}):"]
    for f in e["files"]:
        lines.append(f"  - {f['url']}  ->  {f['filename']}")
    if zipped:
        lines.append("  zip را در همان پوشه باز کنید و zip را پاک کنید / unzip it in that folder and delete the zip")
    lines.append("  فایل‌های لازم / expected files: " + ", ".join(f["filename"] for f in final_files(e)))
    lines.append("  بعد / then: uv run python code/get_data.py --verify")
    return "\n".join(lines)


def _offline() -> bool:
    return os.environ.get("LIGHTML_OFFLINE", "") not in ("", "0")


def ensure_dataset(name: str, *, force: bool = False, prefer_bundled: bool = False, quiet: bool = False) -> Path:
    """Make data/<name>/ complete and return the folder to read from.

    prefer_bundled=True (used by common.dataset_dir) lets a verified copy in datasets/<name>/ win
    over a download. Set LIGHTML_OFFLINE=1 to forbid any network access.
    """
    if name not in REGISTRY:
        raise DatasetError(f"unknown dataset '{name}'. Known: {', '.join(REGISTRY)}")
    e = REGISTRY[name]
    base = DATA_DIR / name
    bundled = BUNDLED_DIR / name
    if not force:
        if base.is_dir() and not check_dir(e, base):
            if not quiet:
                say(f"[{name}] از قبل موجود و تایید شده", f"[{name}] already present and verified")
            return base
        if e.get("bundled") and bundled.is_dir() and not check_dir(e, bundled):
            if prefer_bundled or _offline():
                if not quiet:
                    say(f"[{name}] استفاده از نسخه آفلاین datasets/{name}", f"[{name}] using the offline copy in datasets/{name}")
                return bundled
    if _offline():
        raise DatasetError(f"[{name}] LIGHTML_OFFLINE is set and no complete local copy exists.\n{manual_steps(name)}")

    say(f"[{name}] دانلود ({human(download_bytes(e))})", f"[{name}] downloading ({human(download_bytes(e))})")
    base.mkdir(parents=True, exist_ok=True)
    try:
        for f in e["files"]:
            dest = base / f["filename"]
            if f.get("extract"):
                if force or check_dir({"files": [f], "provides": []}, base):
                    fetch_verified(f, dest)
                _extract(dest, base)
                dest.unlink()  # extracted files are verified below; the zip is not needed any more
            else:
                if force or check_dir({"files": [f], "provides": []}, base):
                    fetch_verified(f, dest)
        problems = check_dir(e, base)
        if problems:
            raise DatasetError("; ".join(problems))
    except (DatasetError, zipfile.BadZipFile) as err:
        if e.get("bundled") and bundled.is_dir() and not check_dir(e, bundled):
            say(f"[{name}] دانلود ناموفق؛ نسخه آفلاین datasets/{name} استفاده می‌شود",
                f"[{name}] download failed; falling back to the offline copy in datasets/{name}")
            return bundled
        raise DatasetError(f"[{name}] {err}\n{manual_steps(name)}") from err
    say(f"[{name}] آماده است: {base}", f"[{name}] ready: {base}")
    return base


# ---------------------------------------------------------------- CLI
def cmd_list() -> None:
    print(f"{'name':20} {'download':>9} {'on disk':>9}  {'licence':38} flags")
    for n, e in REGISTRY.items():
        flags = []
        if is_large(e):
            flags.append("LARGE")
        if e.get("bundled"):
            flags.append("offline-copy")
        if not e["redistributable"]:
            flags.append("not-redistributable")
        print(f"{n:20} {human(download_bytes(e)):>9} {human(disk_bytes(e)):>9}  {(e['licence_name'][:35] + ('...' if len(e['licence_name']) > 35 else '')):38}  {','.join(flags)}")
        print(f"{'':20} {e['title']}  [{e['language']}; chapters {', '.join(e['chapters'])}]")
        print(f"{'':20} {e['source_page']}")


def cmd_verify(names: list[str]) -> int:
    bad = 0
    for n in names:
        e = REGISTRY[n]
        for label, base in (("data", DATA_DIR / n), ("datasets", BUNDLED_DIR / n)):
            if not base.is_dir():
                continue
            problems = check_dir(e, base)
            if problems:
                bad += 1
                say(f"[{n}] ناقص یا خراب ({label}): {problems}", f"[{n}] BAD ({label}/): {problems}")
            else:
                say(f"[{n}] سالم ({label}/)", f"[{n}] OK ({label}/)")
    return 1 if bad else 0


def main(argv: list[str] | None = None) -> int:
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")
        except Exception:
            pass
    ap = argparse.ArgumentParser(description="Download and verify the tutorial datasets.")
    ap.add_argument("names", nargs="*", help="dataset names, or 'all'")
    ap.add_argument("--list", action="store_true", help="show datasets, sizes, licences")
    ap.add_argument("--verify", action="store_true", help="only check SHA-256 of files already on disk")
    ap.add_argument("--force", action="store_true", help="download again even if present")
    ap.add_argument("--yes", action="store_true", help="do not ask before downloading LARGE datasets")
    ap.add_argument("--include-large", action="store_true", help="'all' also fetches LARGE datasets")
    a = ap.parse_args(argv)

    if a.list:
        cmd_list()
        return 0
    if not a.names and not a.verify:
        ap.print_usage()
        return 2
    explicit = [n for n in a.names if n != "all"]
    unknown = [n for n in explicit if n not in REGISTRY]
    if unknown:
        say(f"نام ناشناخته: {unknown}", f"unknown dataset(s): {unknown}; use --list")
        return 2
    wants_all = "all" in a.names or (a.verify and not a.names)
    names = list(REGISTRY) if wants_all else explicit
    if a.verify:
        return cmd_verify(names)

    failures = []
    for n in names:
        e = REGISTRY[n]
        if is_large(e):
            if wants_all and n not in explicit and not a.include_large:
                say(f"[{n}] حجیم است ({human(download_bytes(e))}) و رد شد؛ از --include-large استفاده کنید",
                    f"[{n}] LARGE ({human(download_bytes(e))}) skipped; use --include-large or name it explicitly")
                continue
            if not (a.yes or a.include_large) and sys.stdin.isatty():
                try:
                    answer = input(f"[{n}] {human(download_bytes(e))} - ادامه؟ continue? [y/N] ").strip().lower()
                except EOFError:  # no real terminal attached: do not guess, ask for --yes
                    answer = ""
                if answer != "y":
                    say(f"[{n}] رد شد (برای تایید از --yes استفاده کنید)", f"[{n}] skipped (use --yes to confirm)")
                    continue
        try:
            ensure_dataset(n, force=a.force)
        except DatasetError as err:
            failures.append(n)
            say("خطا:", "ERROR:")
            print(err, file=sys.stderr, flush=True)
    if failures:
        say(f"ناموفق: {failures}", f"failed: {failures}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

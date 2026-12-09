"""Build and check self-contained Colab notebooks for the video series.

Every notebook is 100% standalone (no `git clone` of the tutorial repository): at build time,
nbkit scans the notebook's cells, detects which helper modules from `code/` (and `code/project/`)
it needs, and embeds a tiny compressed bundle directly into the Setup cell along with
`common.py`, `get_data.py`, and `datasets_registry.py`. On Colab (or anywhere standalone), the
Setup cell unpacks the helpers into a local work folder, installs only missing packages, and
downloads/verifies the requested datasets directly from their upstream sources.

Usage from a builder script:
    from nbkit import md, code, build
    build("notebooks/04-descriptive-stats.ipynb", title=..., chapter=..., goals=[...],
          packages=["rapidfuzz"], datasets=["dksf-sentiment"], cells=[md(...), code(...)])
Check:  uv run --with nbclient --with ipykernel --with nbformat python notebooks/tools/nbkit.py run <file.ipynb>...
"""
from __future__ import annotations

import base64
import json
import re
import sys
import zlib
from pathlib import Path

import nbformat
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook

REPO = "yaadestan/light-ml-tutorial"
SITE = "https://yaadestan.github.io/light-ml-tutorial"
COLAB = f"https://colab.research.google.com/github/{REPO}/blob/main/notebooks"
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
CODE_DIR = ROOT_DIR / "code"
# packages that a fresh Colab runtime does not have (numpy, pandas, scikit-learn, scipy,
# statsmodels, matplotlib, polars, requests are already there)
# minimum versions enforced on Colab: the versions the chapter outputs were produced with
MIN_VERSIONS = {"scikit-learn": "1.9", "pandas": "3.0"}
COLAB_MISSING = {"rapidfuzz", "statsforecast", "mapie", "river", "skl2onnx", "onnxruntime", "truststore"}


def rtl(text: str) -> str:
    """Persian markdown wrapped so Colab and Jupyter render it right to left."""
    return f'<div dir="rtl">\n\n{text.strip()}\n\n</div>'


def md(text: str, persian: bool = True):
    return new_markdown_cell(rtl(text) if persian else text.strip())


def code(src: str):
    return new_code_cell(src.strip())


def _collect_local_files(cells: list, datasets: list[str]) -> dict[str, str]:
    """Recursively collect only the local helper/script files referenced by this notebook."""
    avail: dict[str, Path] = {}
    for p in CODE_DIR.rglob("*.py"):
        if p.parent == CODE_DIR:
            avail[p.stem] = p
        elif p.parent == CODE_DIR / "project":
            avail[p.stem] = p
            avail[f"project/{p.name}"] = p
    needed: set[Path] = {CODE_DIR / "common.py"}
    if datasets:
        needed.update({CODE_DIR / "get_data.py", CODE_DIR / "datasets_registry.py"})

    def scan_text(src: str) -> list[Path]:
        found: list[Path] = []
        for mod in re.findall(r"(?:from|import)\s+([a-zA-Z0-9_]+)", src):
            if mod in avail:
                found.append(avail[mod])
        for fname in re.findall(r"['\"]([a-zA-Z0-9_/.-]+\.(?:py|ts|mjs))['\"]", src):
            for base in (CODE_DIR, CODE_DIR / "project", CODE_DIR / "project" / "service"):
                cand = (base / fname).resolve()
                if cand.is_file() and CODE_DIR in cand.parents:
                    found.append(cand)
        return found

    queue: list[Path] = []
    for c in cells:
        if c.get("cell_type") == "code":
            for p in scan_text(c.get("source", "")):
                if p not in needed:
                    needed.add(p)
                    queue.append(p)
    while queue:
        cur = queue.pop()
        for p in scan_text(cur.read_text(encoding="utf-8")):
            if p not in needed:
                needed.add(p)
                queue.append(p)

    bundle: dict[str, str] = {}
    for p in sorted(needed):
        rel = p.relative_to(ROOT_DIR).as_posix()
        bundle[rel] = p.read_text(encoding="utf-8")
    return bundle


def setup_cell(packages: list[str], datasets: list[str], cells: list = ()):
    unknown = set(packages) - COLAB_MISSING
    if unknown:
        raise ValueError(f"not needed on Colab (already installed) or unknown: {sorted(unknown)}")
    extra = ", ".join(repr(p) for p in packages)
    data = (f'subprocess.run([sys.executable, str(ROOT / "code" / "get_data.py"), {", ".join(repr(d) for d in datasets)}], check=True)\n'
            if datasets else "")
    bundle_dict = _collect_local_files(list(cells), list(datasets))
    payload = base64.b64encode(zlib.compress(json.dumps(bundle_dict).encode("utf-8"), 9)).decode("ascii")
    return new_code_cell(f'''# Setup (standalone): no repo clone needed. Unpacks embedded helper modules, installs missing packages, downloads datasets.
import base64, json, os, re, subprocess, sys, zlib
from pathlib import Path

_BUNDLE = "{payload}"

def _unpack(root: Path) -> None:
    files = json.loads(zlib.decompress(base64.b64decode(_BUNDLE)).decode("utf-8"))
    for rel, content in files.items():
        dest = root / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        if not dest.exists():
            dest.write_text(content, encoding="utf-8")

if "google.colab" in sys.modules:
    from importlib.metadata import version
    ROOT = Path("/content/light-ml-work")
    _unpack(ROOT)
    def older(name, need):
        return [int(x) for x in re.findall(r"\\d+", version(name))[:2]] < [int(x) for x in need.split(".")]
    upgrade = [f"{{n}}>={{v}}" for n, v in {MIN_VERSIONS!r}.items() if older(n, v)]
    if upgrade or [{extra}]:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", *upgrade, {extra}], check=True)
    if upgrade and any(m in sys.modules for m in ("numpy", "pandas", "sklearn", "scipy")):
        raise SystemExit("کتابخانه‌ها به‌روز شدند. از منوی Runtime گزینه‌ی Restart session را بزن و همین سلول را دوباره اجرا کن.")
else:
    ROOT = next((p for p in [Path.cwd(), *Path.cwd().parents] if (p / "code" / "get_data.py").exists()), None)
    if ROOT is None:
        ROOT = Path.cwd() / "light-ml-work"
        _unpack(ROOT)
sys.path.insert(0, str(ROOT / "code"))
os.chdir(ROOT / "code")
{data}print("ready (standalone):", ROOT)''')


def header(file_name: str, title: str, chapter: str, goals: list[str], number: str):
    badge = f"[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)]({COLAB}/{file_name})"
    links = "، ".join(f"[{name}]({SITE}/{page})" for name, page in chapter_links(chapter))
    goal_lines = "\n".join(f"- {g}" for g in goals)
    return new_markdown_cell(f'''{badge}

<div dir="rtl">

# قسمت {number}: {title}

متن کامل: {links}

**در این قسمت:**

{goal_lines}

</div>''')


def chapter_links(chapter: str) -> list[tuple[str, str]]:
    """chapter = 'name|page.html' pairs separated by ';'."""
    return [tuple(part.split("|", 1)) for part in chapter.split(";")]


def build(path: str, *, number: str, title: str, chapter: str, goals: list[str],
          packages: list[str] = (), datasets: list[str] = (), cells: list = ()) -> None:
    out = Path(path)
    nb = new_notebook()
    nb.metadata = {"kernelspec": {"name": "python3", "display_name": "Python 3"},
                   "language_info": {"name": "python"}, "colab": {"provenance": []}}
    nb.cells = [header(out.name, title, chapter, goals, number), setup_cell(list(packages), list(datasets), list(cells)), *cells]
    out.parent.mkdir(parents=True, exist_ok=True)
    # written without outputs (the video starts from a clean notebook); LF endings on every OS
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(nbformat.writes(nb) + "\n")
    print("wrote", out)


def run(paths: list[str], timeout: int = 900) -> int:
    """Execute notebooks in a scratch copy (outputs are not saved back). Exit code 1 if any cell fails."""
    from nbclient import NotebookClient

    failed = 0
    for p in paths:
        nb = nbformat.read(p, as_version=4)
        try:
            NotebookClient(nb, timeout=timeout, kernel_name="python3",
                           resources={"metadata": {"path": str(Path(p).resolve().parent)}}).execute()
            print("OK  ", p)
        except Exception as exc:  # report and continue with the next notebook
            failed += 1
            print("FAIL", p, "\n", str(exc)[-3000:])
    return 1 if failed else 0


if __name__ == "__main__":
    # Windows consoles default to cp1252: a failure message with Persian text must still print
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if len(sys.argv) > 2 and sys.argv[1] == "run":
        sys.exit(run(sys.argv[2:]))
    print(__doc__)

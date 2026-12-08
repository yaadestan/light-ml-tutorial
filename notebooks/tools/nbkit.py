"""Build and check the Colab notebooks of the video series.

Every notebook starts with the same setup cell: on Colab it clones the tutorial repository and
installs only the packages Colab lacks; locally it finds the repository from the working folder.
Then `code/` is put on sys.path, so a notebook imports the chapter modules exactly as the
chapter scripts do (their data paths are resolved from their own file, and a missing dataset is
downloaded and SHA-256 checked by code/get_data.py on first use).

Usage from a builder script:
    from nbkit import md, code, build
    build("notebooks/04-descriptive-stats.ipynb", title=..., chapter=..., goals=[...],
          packages=["rapidfuzz"], datasets=["dksf-sentiment"], cells=[md(...), code(...)])
Check:  uv run --with nbclient --with ipykernel --with nbformat python notebooks/tools/nbkit.py run <file.ipynb>...
"""
from __future__ import annotations

import sys
from pathlib import Path

import nbformat
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook

REPO = "yaadestan/light-ml-tutorial"
SITE = "https://yaadestan.github.io/light-ml-tutorial"
COLAB = f"https://colab.research.google.com/github/{REPO}/blob/main/notebooks"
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


def setup_cell(packages: list[str], datasets: list[str]):
    unknown = set(packages) - COLAB_MISSING
    if unknown:
        raise ValueError(f"not needed on Colab (already installed) or unknown: {sorted(unknown)}")
    extra = ", ".join(repr(p) for p in packages)
    data = (f'subprocess.run([sys.executable, str(ROOT / "code" / "get_data.py"), {", ".join(repr(d) for d in datasets)}], check=True)\n'
            if datasets else "")
    return new_code_cell(f'''# Setup: run this cell first. On Colab it downloads the tutorial; locally it uses your copy.
import os, re, subprocess, sys
from pathlib import Path

if "google.colab" in sys.modules:
    from importlib.metadata import version
    ROOT = Path("/content/light-ml-tutorial")
    if not ROOT.exists():
        subprocess.run(["git", "clone", "-q", "--depth", "1", "https://github.com/{REPO}.git", str(ROOT)], check=True)
    # The chapter outputs were made with these versions; an older Colab copy may differ or lack features.
    def older(name, need):
        return [int(x) for x in re.findall(r"\\d+", version(name))[:2]] < [int(x) for x in need.split(".")]
    upgrade = [f"{{n}}>={{v}}" for n, v in {MIN_VERSIONS!r}.items() if older(n, v)]
    if upgrade or [{extra}]:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", *upgrade, {extra}], check=True)
    if upgrade and any(m in sys.modules for m in ("numpy", "pandas", "sklearn", "scipy")):
        # an old copy is already loaded in this session; only a restart loads the new one
        raise SystemExit("کتابخانه‌ها به‌روز شدند. از منوی Runtime گزینه‌ی Restart session را بزن و همین سلول را دوباره اجرا کن.")
else:
    ROOT = next(p for p in [Path.cwd(), *Path.cwd().parents] if (p / "code" / "get_data.py").exists())
sys.path.insert(0, str(ROOT / "code"))
os.chdir(ROOT / "code")
{data}print("ready:", ROOT)''')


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
    nb.cells = [header(out.name, title, chapter, goals, number), setup_cell(list(packages), list(datasets)), *cells]
    out.parent.mkdir(parents=True, exist_ok=True)
    nbformat.write(nb, out)  # written without outputs: the video starts from a clean notebook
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

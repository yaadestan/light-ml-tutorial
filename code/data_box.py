"""Build the "داده‌ها" (data) box that every chapter shows, from code/datasets_registry.py.

    uv run python code/data_box.py sms-spam bike-sharing      # print the box as Markdown
    uv run python code/data_box.py --update 01-stats-ml-fundamentals.md

--update refreshes every block of the form
    <!-- data-box: sms-spam,bike-sharing -->
    ...text that --update rewrites...
    <!-- /data-box -->
so the licence, size and URLs in the chapters can never drift from the registry.
Persian prose goes inside <div dir="rtl">, the English table stays left-to-right outside it.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from datasets_registry import REGISTRY
from get_data import disk_bytes, download_bytes, final_files, human, is_large

INTRO = """<div dir="rtl">

**داده‌ها.** دانلود و بررسی SHA-256 با یک دستور انجام می‌شود (اسکریپت‌ها خودشان هم در صورت نبودن داده آن را می‌گیرند). جزئیات هر مجموعه‌داده:

</div>
"""

OUTRO = """<div dir="rtl">

اگر دانلود خودکار جواب نداد (فیلتر، proxy، آفلاین)، فایل‌ها را با مرورگر از «Direct file URL» بگیر و دقیقا در مسیر `data/<name>/` بگذار{unzip}؛ بعد `uv run python code/get_data.py --verify` را اجرا کن تا هش فایل‌ها چک شود.{bundled}

</div>
"""


def one(name: str) -> str:
    e = REGISTRY[name]
    urls = "<br>".join(f"<{f['url']}>" for f in e["files"])
    size = f"{human(download_bytes(e))} download, {human(disk_bytes(e))} on disk" + (" (LARGE)" if is_large(e) else "")
    files = ", ".join(f"`{f['filename']}`" for f in final_files(e))
    zipped = any(f.get("extract") for f in e["files"])
    saves = "<br>".join(f"save as `data/{name}/{f['filename']}`" for f in e["files"])
    manual = (saves + (f"; then unzip it inside `data/{name}/` and delete the zip, so that these files exist: {files}"
                       if zipped else ""))
    if e["bundled"]:
        offline = f"`datasets/{name}/` is tracked in git (the licence allows redistribution), so the scripts also work offline"
    else:
        offline = "none (the licence does not clearly allow redistribution, so the data is only downloaded)"
    rows = [
        ("Source page", f"<{e['source_page']}>"),
        ("Direct file URL", urls),
        ("Licence", f"{e['licence_name']} - <{e['licence_url']}>"),
        ("Size", size),
        ("Command", f"`uv run python code/get_data.py {name}`"),
        ("Manual download", manual),
        ("Offline copy", offline),
    ]
    out = [f"| `{name}` | {e['title']} ({e['language']}) |", "|---|---|"]
    out += [f"| {k} | {v} |" for k, v in rows]
    return "\n".join(out) + "\n"


def box(names: list[str]) -> str:
    bundled = [n for n in names if REGISTRY[n]["bundled"]]
    zipped = any(f.get("extract") for n in names for f in REGISTRY[n]["files"])
    unzip = " (اگر فایل zip است، آن را داخل همان پوشه باز کن)" if zipped else ""
    extra = ""
    if bundled:
        extra = " نسخه‌ی آفلاین مجموعه‌داده‌هایی که مجوزشان اجازه می‌دهد در پوشه‌ی `datasets/` هست و اسکریپت‌ها در نبود `data/` خودکار از آن استفاده می‌کنند."
    return INTRO + "\n" + "\n".join(one(n) for n in names) + "\n" + OUTRO.format(bundled=extra, unzip=unzip)


PATTERN = re.compile(r"(<!-- data-box: ([a-z0-9,\- ]+) -->\n)(.*?)(<!-- /data-box -->)", re.S)


def update(path: Path) -> int:
    text = path.read_text(encoding="utf-8")

    def repl(m: re.Match) -> str:
        names = [n.strip() for n in m.group(2).split(",") if n.strip()]
        for n in names:
            if n not in REGISTRY:
                raise SystemExit(f"unknown dataset {n!r} in {path}")
        return m.group(1) + "\n" + box(names) + "\n" + m.group(4)

    new, n = PATTERN.subn(repl, text)
    if n:
        path.write_text(new, encoding="utf-8", newline="\n")
    print(f"{path.name}: {n} data box(es) refreshed")
    return n


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    args = sys.argv[1:]
    if args[:1] == ["--update"]:
        for f in args[1:]:
            update(Path(f))
    elif args:
        print(box(args))
    else:
        print(__doc__)

"""Write notebooks/README.md (the video-series index) from the notebooks' own header cells."""
import re
import sys
from pathlib import Path

import nbformat

sys.path.insert(0, str(Path(__file__).parent))
from nbkit import COLAB  # noqa: E402

# estimated video length per episode, in minutes (from building and running each notebook)
MINUTES = {"01": 25, "02": 25, "03": 25, "04": 30, "05": 25, "06": 20, "07": 30, "08": 30, "09": 30, "10": 30,
           "11": 25, "12": 28, "13": 15, "14": 25, "15": 25, "16": 25, "17": 30, "18": 30, "19": 30, "20": 25,
           "21": 25, "22": 30, "23": 30, "24": 25, "25": 25, "26": 35, "27": 30, "28": 30, "29": 35, "30": 25,
           "p1": 30, "p2": 30, "p3": 25, "p4": 25, "p5": 25, "p6": 30, "p7": 35}
# heavy first runs on a fresh Colab runtime (download or long computation)
SLOW = {"09": "داده‌ی خبر ~90MB؛ اجرای اول چند دقیقه", "18": "اجرای اول backtest حدود 5 دقیقه",
        "19": "backtest حدود 2 دقیقه", "20": "اجرای اول حدود 5 دقیقه", "22": "داده‌ی ~0.5GB", "26": "داده‌ی ~0.5GB",
        "29": "حدود 2 دقیقه", "30": "داده‌ی خبر ~90MB؛ چند دقیقه", **{f"p{i}": "داده‌ی ~0.5GB" for i in range(1, 8)}}
SECTIONS = [("01", "شروع و پایتون برای داده"), ("04", "فصل 1: آمار و مبانی ML"), ("09", "فصل 2: طبقه‌بندی متن"),
            ("12", "فصل 3: تطبیق فازی و entity resolution"), ("15", "فصل 4: تشخیص ناهنجاری"),
            ("18", "فصل 5: پیش‌بینی سری زمانی"), ("21", "فصل 6: رفتار تکرارشونده"), ("23", "فصل 7: quantile و سقف پیشنهادی"),
            ("25", "فصل 8: calibration"), ("27", "فصل 9: چرخه‌ی عمر مدل"), ("29", "فصل 10 و 11: پروژه‌ی پایانی و قدم بعد"),
            ("p1", "پروژه‌ی واقعی: سرویس triage نظرها")]

here = Path(__file__).resolve().parent.parent
rows, total = [], 0
for nb_path in sorted(here.glob("*.ipynb"), key=lambda p: (p.stem[0] == "p", p.stem)):
    key = nb_path.stem.split("-")[0]
    head = nbformat.read(nb_path, as_version=4).cells[0].source
    title = re.search(r"^# قسمت [^:]+: (.+)$", head, re.M).group(1)
    for start, name in SECTIONS:
        if key == start:
            rows.append(f"\n### {name}\n\n| قسمت | عنوان | مدت تقریبی | Colab |\n|---|---|---|---|")
    note = f" ({SLOW[key]})" if key in SLOW else ""
    rows.append(f"| {key.upper()} | {title}{note} | {MINUTES[key]} دقیقه | [باز کن]({COLAB}/{nb_path.name}) |")
    total += MINUTES[key]

text = f'''<div dir="rtl">

# دوره‌ی ویدیویی: یادگیری ماشین سبک

برای هر قسمت ویدیو یک notebook آماده است که در Colab اجرا می‌شود. توضیح‌های داخل notebook کوتاه‌اند
و فقط نکته‌های هر قدم را یادآوری می‌کنند؛ توضیح کامل در ویدیو و در [متن آموزش](https://yaadestan.github.io/light-ml-tutorial/) است.

- {len([r for r in rows if r.startswith("| ")])} قسمت، در مجموع حدود {total // 60} ساعت و {total % 60} دقیقه.
- اول سلول **Setup** را اجرا کن: هر notebook **کاملاً مستقل** است (نیازی به `git clone` مخزن ندارد)؛ توابع کمکی مورد نیاز را از داخل خود notebook استخراج می‌کند، بسته‌های لازم را نصب می‌کند و داده‌ها را مستقیم از منبع اصلی دانلود و با SHA-256 بررسی می‌کند.
- اگر Setup گفت Restart session بزن، از منوی Runtime همین کار را بکن و Setup را دوباره اجرا کن (یعنی نسخه‌ی قدیمی یک کتابخانه به‌روز شد).
- هر notebook جدا اجرا می‌شود و به قسمت قبلی نیازی ندارد.

{chr(10).join(rows)}

## برای نگه‌داری

notebookها از روی اسکریپت‌های `tools/build_*.py` ساخته می‌شوند (با `tools/nbkit.py`) و همه بدون خروجی ذخیره شده‌اند.
بعد از تغییر در کد فصل‌ها:

</div>

```bash
uv run --with nbformat python notebooks/tools/build_04-descriptive-stats.py      # rebuild one notebook
uv run --with nbclient --with ipykernel --with nbformat --with river --with skl2onnx --with onnxruntime python notebooks/tools/nbkit.py run notebooks/*.ipynb  # execute all, report failures
uv run --with nbformat python notebooks/tools/make_index.py                         # rewrite this index
```
'''
(here / "README.md").write_text(text, encoding="utf-8", newline="\n")
print("wrote", here / "README.md")

"""Tiny demo of normalize() and analyzer() from ch10_text.py."""
import sys

from ch10_text import analyzer, normalize

sys.stdout.reconfigure(encoding="utf-8")
for t in ["كيفيت عالي بود!!!", "می‌خوام  ۱۲۳ تا", "محصول؛ Great 👍"]:
    print(repr(t), "->", repr(normalize(t)))
print(analyzer(normalize("عالی بود")))

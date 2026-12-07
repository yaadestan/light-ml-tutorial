"""Chapter 09 / part 5: PII masking and a k-anonymity filter for shipped lexicons."""
import re
from collections import defaultdict

import numpy as np

import ch09_lib as lib
import common

# ---- 1) mask obvious PII BEFORE anything is stored or used for training ----
PII = [
    (re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+"), "<EMAIL>"),
    (re.compile(r"(?:https?://|www\.)\S+", re.I), "<URL>"),
    (re.compile(r"\+?\d[\d\s().-]{7,}\d"), "<PHONE>"),   # 9+ digits, with separators allowed
    (re.compile(r"\b\d{4,}\b"), "<NUM>"),                 # other long numbers (ids, codes)
]


def mask(text: str) -> str:
    for rx, token in PII:
        text = rx.sub(token, text)
    return text


for t in ["Call me on 07123 456789 or mail bob@example.com",
          "Visit www.win-prizes.co.uk now, code 884217",
          "ok see you at 6"]:
    print(repr(t), "->", repr(mask(t)))

# ---- 2) k-anonymity for a shipped lexicon: keep a token only if >= k DISTINCT users used it ----
df = lib.load_sms()
df["text"] = df.text.map(mask)
rng = np.random.default_rng(common.SEED)
df["user"] = rng.integers(0, 300, len(df))  # SYNTHETIC user ids: the dataset has no sender field

token_rx = re.compile(r"[a-z0-9<>]+")
users_of = defaultdict(set)
for text, user in zip(df.text.str.lower(), df.user):
    for tok in set(token_rx.findall(text)):
        users_of[tok].add(user)

print("distinct tokens:", len(users_of))
for k in (1, 5, 10, 20):
    kept = [t for t, u in users_of.items() if len(u) >= k]
    print(f"k={k:2d}: tokens kept={len(kept):5d} ({len(kept) / len(users_of):.1%})")

dropped = sorted(t for t, u in users_of.items() if len(u) == 1)[:8]
print("examples of single-user tokens (would be dropped):", dropped)

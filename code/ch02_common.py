"""Shared helpers for chapter 02: data loading, Persian normalization, the hashed feature pipeline."""
from __future__ import annotations

import re
import sys

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import HashingVectorizer
from sklearn.pipeline import FeatureUnion

from common import SEED, dataset_dir, dataset_file, out_dir  # noqa: F401  (SEED is re-exported)

# Windows consoles default to cp1252: make printing Persian text safe.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ZWNJ = chr(0x200C)  # zero-width non-joiner (نیم‌فاصله)

# ---------------------------------------------------------------- data loaders


def load_sms() -> pd.DataFrame:
    """SMS Spam Collection -> columns text, y (1 = spam, 0 = ham)."""
    path = dataset_file("sms-spam", "SMSSpamCollection")
    # quoting=3 means "treat quote characters as normal text" (SMS texts contain stray quotes)
    df = pd.read_csv(path, sep="\t", header=None, names=["label", "text"], quoting=3, encoding="utf-8")
    df["y"] = (df["label"] == "spam").astype(int)
    return df[["text", "y"]]


def load_dksf() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Digikala/SnappFood comments: label 0 = negative, 1 = positive, 2 = neutral."""
    train = pd.read_parquet(dataset_file("dksf-sentiment", "train.parquet"))
    test = pd.read_parquet(dataset_file("dksf-sentiment", "test.parquet"))
    return train, test


# The 9 big news topics we want to recognise; every other category is merged into "other".
NEWS_TOPICS = ["Oil-Energy", "Local", "Economy", "International", "Society", "Sports",
               "Science-Technology", "Politics", "Art-Culture"]
NEWS_DROPPED = "Banking-Insurance"  # dropped: this tutorial stays away from banking topics


def load_news() -> dict[str, pd.DataFrame]:
    """PnSummary news titles -> {'train','dev','test'} with columns title, category, y.

    Reading the 350 MB of CSV text takes a while, so the two columns we need are cached
    once as a small parquet file in outputs/ (written atomically).
    """
    cache = out_dir() / "ch02_news_titles.parquet"
    if not cache.exists():
        root = dataset_dir("pn-summary") / "pn_summary"
        parts = []
        for split in ("train", "dev", "test"):
            df = pd.read_csv(root / f"{split}.csv", sep="\t", usecols=["title", "category"])
            df["split"] = split
            parts.append(df)
        tmp = cache.with_suffix(".tmp")
        pd.concat(parts, ignore_index=True).to_parquet(tmp)
        tmp.replace(cache)
    all_df = pd.read_parquet(cache)
    all_df = all_df[all_df.category != NEWS_DROPPED].copy()
    all_df["y"] = np.where(all_df.category.isin(NEWS_TOPICS), all_df.category, "other")
    return {s: g.drop(columns="split").reset_index(drop=True) for s, g in all_df.groupby("split")}


# ---------------------------------------------------------------- Persian normalization
_AR_TO_FA = {
    0x064A: "ی",  # ARABIC LETTER YEH -> Persian yeh
    0x0649: "ی",  # ALEF MAKSURA -> Persian yeh
    0x0643: "ک",  # ARABIC LETTER KAF -> Persian keheh
    0x0623: "ا",  # alef with hamza above -> alef
    0x0625: "ا",  # alef with hamza below -> alef
    0x0624: "و",  # waw with hamza -> waw
    0x0629: "ه",  # teh marbuta -> heh
}
# Persian digits U+06F0..U+06F9 and Arabic-Indic digits U+0660..U+0669 -> ASCII 0..9
_DIGITS = {0x06F0 + i: str(i) for i in range(10)} | {0x0660 + i: str(i) for i in range(10)}
# harakat U+064B..U+065F, superscript alef U+0670 and tatweel U+0640
_DIACRITICS = re.compile("[" + chr(0x064B) + "-" + chr(0x065F) + chr(0x0670) + chr(0x0640) + "]")
_SPACES = re.compile(r"\s+")


def normalize_fa(text: str) -> str:
    """Map Arabic letter variants to Persian, digits to ASCII, ZWNJ to a space, strip marks."""
    text = text.translate(_AR_TO_FA).translate(_DIGITS)
    text = _DIACRITICS.sub("", text)
    text = text.replace(ZWNJ, " ").replace(chr(0xFFFD), " ")  # ZWNJ and broken bytes
    return _SPACES.sub(" ", text).strip()


def to_arabic_keyboard(text: str) -> str:
    """Simulate typing on an Arabic keyboard layout: Persian yeh/kaf become Arabic yeh/kaf."""
    return text.replace("ی", chr(0x064A)).replace("ک", chr(0x0643))


# ---------------------------------------------------------------- features
def hashed_features(n_features: int = 2**18, char: bool = True, word: bool = True) -> FeatureUnion:
    """Char n-grams (3-5, word-bounded) + word 1-2 grams, both hashed into n_features buckets.

    HashingVectorizer is stateless: there is no vocabulary to store or fit.
    alternate_sign=False keeps all values non-negative (easier to read weights).
    `char` / `word` switch each block off (used for the ablation study).
    """
    blocks = []
    if char:
        blocks.append(("char", HashingVectorizer(analyzer="char_wb", ngram_range=(3, 5), lowercase=True,
                                                 n_features=n_features, alternate_sign=False, norm="l2")))
    if word:
        blocks.append(("word", HashingVectorizer(analyzer="word", ngram_range=(1, 2), lowercase=True,
                                                 n_features=n_features, alternate_sign=False, norm="l2",
                                                 token_pattern=r"(?u)\b\w+\b")))
    return FeatureUnion(blocks)


def precision_recall_at(y_true, proba, threshold: float) -> tuple[float, float, int]:
    """Precision/recall of the positive class when predicting positive for proba >= threshold."""
    pred = np.asarray(proba) >= threshold
    y_true = np.asarray(y_true).astype(bool)
    tp = int((pred & y_true).sum())
    fp = int((pred & ~y_true).sum())
    fn = int((~pred & y_true).sum())
    precision = tp / (tp + fp) if tp + fp else float("nan")
    recall = tp / (tp + fn) if tp + fn else float("nan")
    return precision, recall, int(pred.sum())

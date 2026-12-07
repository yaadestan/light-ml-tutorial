"""Chapter 02 / part A: char n-grams, ZWNJ, the hashing trick and the sigmoid, on tiny Persian examples."""
import math

from sklearn.feature_extraction.text import CountVectorizer, HashingVectorizer
from sklearn.utils import murmurhash3_32

# ch02_common.py is the shared helper file of this chapter (shown in section 2).
from ch02_common import ZWNJ, normalize_fa, to_arabic_keyboard


def char_grams(text: str, n: int = 3) -> list[str]:
    """The char_wb n-grams of one text (each word is padded with one space on both sides).

    CountVectorizer counts n-grams; here we only use it to list them.
    """
    cv = CountVectorizer(analyzer="char_wb", ngram_range=(n, n), lowercase=False)
    cv.fit([text])
    return sorted(cv.get_feature_names_out())


def jaccard(a: set, b: set) -> float:
    """Share of n-grams that two texts have in common: |A and B| / |A or B|."""
    return len(a & b) / len(a | b)  # a & b = items in both sets, a | b = items in either


# 1) The 3-grams of one word. The spaces are the "word boundary" markers of char_wb.
print("3-grams of 'کتاب':", [g.replace(" ", "_") for g in char_grams("کتاب")])

# 2) Why char n-grams help: related forms of one word share many pieces.
pairs = [("کتاب", "کتاب" + ZWNJ + "ها"), ("کتاب", "کتابی"), ("کتاب", "دفتر")]
print("\nJaccard overlap of 3-gram sets (1 = identical, 0 = nothing shared):")
for a, b in pairs:
    print(f"  {a} vs {b}: {jaccard(set(char_grams(a)), set(char_grams(b))):.2f}")

# 3) ZWNJ and spelling variants: same word, different bytes.
word = "می" + ZWNJ + "خواهم"
print("\nsplit() keeps the word whole:", word.split())
# token_pattern is a regular expression: \w+ means "a run of letters or digits"
vec_words = CountVectorizer(analyzer="word", token_pattern=r"(?u)\b\w+\b").fit([word])
print("regex \\w+ cuts it at the ZWNJ:", list(vec_words.get_feature_names_out()))
print("after normalize_fa:", repr(normalize_fa(word)))

arabic = to_arabic_keyboard("کتاب فارسی")
print("\nsame text, Arabic keyboard:", len("کتاب فارسی"), "chars each, equal?", arabic == "کتاب فارسی")
raw_overlap = jaccard(set(char_grams("کتاب فارسی")), set(char_grams(arabic)))
norm_overlap = jaccard(set(char_grams("کتاب فارسی")), set(char_grams(normalize_fa(arabic))))
print(f"3-gram Jaccard without normalization: {raw_overlap:.2f}, with normalization: {norm_overlap:.2f}")

# 4) The hashing trick: bucket = |murmurhash3_32(gram)| mod n_features. No vocabulary needed.
n_features = 2**10
hv = HashingVectorizer(analyzer="char_wb", ngram_range=(3, 3), n_features=n_features,
                       alternate_sign=False, norm=None)
row = hv.transform(["کتاب"])
buckets_sklearn = sorted(int(i) for i in row.indices)  # the columns that hold a non-zero value
# murmurhash3_32 is the hash function scikit-learn uses; it can return a negative number, hence abs()
buckets_manual = sorted(abs(murmurhash3_32(g, seed=0, positive=False)) % n_features for g in char_grams("کتاب"))
print("\nbuckets chosen by sklearn:", buckets_sklearn)
print("buckets computed by hand :", buckets_manual, "| equal:", buckets_sklearn == buckets_manual)

# 5) The model: score = bias + sum of weights of the present n-grams; sigmoid turns it into a probability.
for score in (-4, -1, 0, 1, 4):
    print(f"score {score:+d} -> probability {1 / (1 + math.exp(-score)):.3f}")

"""Chapter 03 / part A: the similarity measures, on tiny hand-made Persian examples."""
from rapidfuzz import fuzz, process
from rapidfuzz.distance import Levenshtein
from sklearn.feature_extraction.text import TfidfVectorizer

from ch03_common import ZWNJ, normalize_fa, to_arabic_keyboard

master = "شرکت ملی نفت ایران"
variants = {
    "reordered words": "ملی نفت ایران شرکت",
    "one word dropped": "شرکت نفت ایران",
    "different company": "شرکت ملی گاز ایران",
}

# 1) RapidFuzz scorers return 0..100. Every row compares the master name with one variant.
scorers = {"ratio": fuzz.ratio, "token_sort": fuzz.token_sort_ratio, "token_set": fuzz.token_set_ratio,
           "partial": fuzz.partial_ratio, "WRatio": fuzz.WRatio}
print(f"{'variant':20s}" + "".join(f"{n:>11s}" for n in scorers))
for label, text in variants.items():
    print(f"{label:20s}" + "".join(f"{fn(master, text):11.1f}" for fn in scorers.values()))

# 2) Edit distance: how many single-character edits turn one string into the other?
print("\nLevenshtein('تهران', 'طهران') =", Levenshtein.distance("تهران", "طهران"))
print("normalized similarity (0..1)  =", round(Levenshtein.normalized_similarity("تهران", "طهران"), 3))

# 3) Normalization first: Arabic keyboard letters and ZWNJ make equal names look different.
a = "نورس" + ZWNJ + "هیدرو کرمان"
b = to_arabic_keyboard(a).replace(ZWNJ, "")
print("\nsame company, ratio on raw text       :", round(fuzz.ratio(a, b), 1))
print("same company, ratio after normalize_fa:", round(fuzz.ratio(normalize_fa(a), normalize_fa(b)), 1))


# 4) Jaccard on character 3-grams: |A and B| / |A or B|  (word boundaries marked with spaces)
def trigrams(s: str) -> set[str]:
    s = f" {s} "
    return {s[i:i + 3] for i in range(len(s) - 2)}


def jaccard(x: str, y: str) -> float:
    gx, gy = trigrams(x), trigrams(y)
    return len(gx & gy) / len(gx | gy) if gx | gy else 0.0  # two empty strings share nothing


print("\nJaccard(char 3-grams), typo      :", round(jaccard("شرکت بازرگانی کاوه", "شرکت بازرگانی کاو"), 3))
print("Jaccard(char 3-grams), different :", round(jaccard("شرکت بازرگانی کاوه", "سازمان حمل و نقل"), 3))

# 5) Cosine similarity of TF-IDF vectors over char n-grams (rare n-grams weigh more).
names = ["شرکت بازرگانی کاوه", "بازرگانی کاوه", "شرکت حمل و نقل البرز"]
tfidf = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 4)).fit(names)
m = tfidf.transform(names)
print("cosine(0,1) =", round(float((m[0] @ m[1].T).toarray()[0, 0]), 3),
      "| cosine(0,2) =", round(float((m[0] @ m[2].T).toarray()[0, 0]), 3))

# 6) process.extractOne: the best match for a query among many candidates.
choices = ["شرکت بازرگانی کاوه", "شرکت حمل و نقل البرز", "سازمان بنادر و کشتیرانی"]
query = to_arabic_keyboard("بازرگانی کاوه")
print("\nextractOne:", process.extractOne(query, choices, processor=normalize_fa))
print("score_cutoff=99 ->", process.extractOne(query, choices, processor=normalize_fa, score_cutoff=99))

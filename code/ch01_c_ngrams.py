"""Chapter 01, part C: word and character n-grams, with Persian and ZWNJ."""
from sklearn.feature_extraction.text import CountVectorizer

import ch01_common  # noqa: F401  (configures UTF-8 stdout)

ZWNJ = "\u200c"  # the invisible zero-width non-joiner character
text = "می" + ZWNJ + "خواهم کتاب"  # "mi-khaham ketab" (I want a book), written with a ZWNJ

print("text:", text, "| length in code points:", len(text))
print("code points:", [f"U+{ord(c):04X}" for c in text[:3]])
print("split() tokens:", text.split(), "<- ZWNJ is NOT whitespace, so the verb stays one token")
print("with ZWNJ -> space:", text.replace(ZWNJ, " ").split())

def ngrams(s: str, n: int) -> list[str]:
    return [s[i:i + n] for i in range(len(s) - n + 1)]

print("\n--- char 3-grams of a short word ---")
print(ngrams("کتاب", 3))
print("--- word bigrams ---")
words = "این کتاب خیلی خوب است".split()
print([" ".join(words[i:i + 2]) for i in range(len(words) - 1)])

print("\n--- why char n-grams like typos and inflection ---")
a, b = "کتابها", "کتابهای"   # 'books' vs 'books of'
va = set(ngrams(f" {a} ", 3))
vb = set(ngrams(f" {b} ", 3))
print("word-level overlap:", len({a} & {b}))
print(f"char 3-gram Jaccard: {len(va & vb) / len(va | vb):.2f} ({len(va & vb)} shared of {len(va | vb)})")

print("\n--- the same with scikit-learn ---")
docs = ["کتاب خوب", "کتابهای خوب"]
for analyzer, rng in [("word", (1, 1)), ("char_wb", (3, 3))]:
    cv = CountVectorizer(analyzer=analyzer, ngram_range=rng)
    m = cv.fit_transform(docs)
    shared = int(((m[0] > 0).multiply(m[1] > 0)).sum())
    print(f"{analyzer:8s} features={m.shape[1]:2d} shared by both docs={shared}")

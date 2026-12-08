import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
from nbkit import build, md, code, COLAB

NEXT = f"{COLAB}/07-split-leakage-overfitting.ipynb"

cells = [
md("""
### قدم ۱: واژگان ML
- model، feature، label، parameter، hyperparameter.
- متن باید عدد شود؛ n-gram ساده‌ترین راه است.
"""),
code("""
terms = {
    "feature": "an input number the model sees (e.g. count of a word)",
    "label": "the answer we want to predict (e.g. negative/positive)",
    "parameter": "a number the model LEARNS (weights)",
    "hyperparameter": "a number YOU choose (e.g. C, n-gram range)",
}
for k, v in terms.items():
    print(f"{k:15s} {v}")
"""),
md("""
### قدم ۲: یونیکد و ZWNJ
- «می‌خواهم» با نیم‌فاصله نوشته می‌شود؛ ZWNJ فضای خالی نیست.
- ببین: `split()` آن را یک توکن می‌بیند؛ بعد از تبدیل به فاصله دو توکن می‌شود.
"""),
code("""
import ch01_common  # noqa: F401  (configures UTF-8 stdout)
ZWNJ = "\\u200c"   # the invisible zero-width non-joiner character
text = "می" + ZWNJ + "خواهم کتاب"   # "mi-khaham ketab" (I want a book)

print("text:", text, "| length in code points:", len(text))
print("code points:", [f"U+{ord(c):04X}" for c in text[:3]])
print("split() tokens:", text.split(), "<- ZWNJ is NOT whitespace, so the verb stays one token")
print("with ZWNJ -> space:", text.replace(ZWNJ, " ").split())
"""),
md("""
### قدم ۳: n-gram حرفی و کلمه‌ای
- تابع `ngrams` پنجره‌ی n تایی روی رشته می‌لغزاند.
- ببین: ۳-gramهای «کتاب» و bigramهای یک جمله.
"""),
code("""
def ngrams(s: str, n: int) -> list[str]:
    return [s[i:i + n] for i in range(len(s) - n + 1)]

print("char 3-grams:", ngrams("کتاب", 3))
words = "این کتاب خیلی خوب است".split()
print("word bigrams:", [" ".join(words[i:i + 2]) for i in range(len(words) - 1)])
"""),
md("""
### قدم ۴: چرا n-gram حرفی با غلط املایی و صرف سازگار است
- «کتابها» و «کتابهای» در سطح کلمه هیچ اشتراکی ندارند.
- در سطح ۳-gram حرفی، بخش بزرگی مشترک است (Jaccard).
"""),
code("""
a, b = "کتابها", "کتابهای"   # 'books' vs 'books of'
va = set(ngrams(f" {a} ", 3))
vb = set(ngrams(f" {b} ", 3))
print("word-level overlap:", len({a} & {b}))
print(f"char 3-gram Jaccard: {len(va & vb) / len(va | vb):.2f} ({len(va & vb)} shared of {len(va | vb)})")
"""),
md("""
### قدم ۵: همین کار با scikit-learn
- `CountVectorizer` با `analyzer="word"` یا `"char_wb"`.
- ببین: تعداد ویژگی‌ها و ویژگی‌های مشترک دو سند.
"""),
code("""
from sklearn.feature_extraction.text import CountVectorizer

docs = ["کتاب خوب", "کتابهای خوب"]
for analyzer, rng in [("word", (1, 1)), ("char_wb", (3, 3))]:
    cv = CountVectorizer(analyzer=analyzer, ngram_range=rng)
    m = cv.fit_transform(docs)
    shared = int(((m[0] > 0).multiply(m[1] > 0)).sum())
    print(f"{analyzer:8s} features={m.shape[1]:2d} shared by both docs={shared}")
"""),
code("""
cv = CountVectorizer(analyzer="char_wb", ngram_range=(3, 3))
m = cv.fit_transform(docs)
import pandas as pd
pd.DataFrame(m.toarray(), columns=cv.get_feature_names_out(), index=["doc 1", "doc 2"])
"""),
md("""
### 🎯 خودت امتحان کن
- دو جمله‌ی فارسی دیگر انتخاب کن (یکی با غلط املایی) و Jaccard ۳-gram حرفی را حساب کن.
- با `ngram_range=(2, 4)` در `CountVectorizer` هم امتحان کن.
"""),
code("""
s1, s2 = "خیلی عالی بود", "خیلی عالیی بود"   # TODO: try your own pair
v1, v2 = set(ngrams(f" {s1} ", 3)), set(ngrams(f" {s2} ", 3))
print("Jaccard:", round(len(v1 & v2) / len(v1 | v2), 2))
"""),
md(f"""
### جمع‌بندی
- ZWNJ حرف است نه فاصله؛ نرمال‌سازی قبل از n-gram لازم است.
- n-gram حرفی در برابر غلط املایی و صرف مقاوم‌تر از کلمه است.
- قسمت بعد: [split، leakage و overfitting]({NEXT})
"""),
]

build("notebooks/06-ngrams.ipynb", number="6", title="n-gram: متن را عدد کنیم",
      chapter="فصل 1، بخش ج|01-stats-ml-fundamentals.html#sec-3",
      goals=["واژگان ML", "ZWNJ و نرمال‌سازی فارسی", "n-gram کلمه‌ای و حرفی"],
      packages=[], datasets=[], cells=cells)

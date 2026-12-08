import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
from nbkit import build, md, code, COLAB

NEXT = f"{COLAB}/06-ngrams.ipynb"

cells = [
md("""
### قدم ۱: داده‌ی SMS spam
- پیام‌های SMS با برچسب spam/ham.
- رویداد: «پیام spam است» و «کلمه‌ی free دارد».
"""),
code("""
import numpy as np
import pandas as pd
from IPython.display import Image, display
from ch01_common import load_sms

sms = load_sms()
n = len(sms)
spam = sms["y"] == 1
free = sms["text"].str.contains("free", case=False)
print(f"messages={n}  P(spam)={spam.mean():.4f}")
print(f"P(contains 'free')={free.mean():.4f}")
sms.sample(5, random_state=1)
"""),
md("""
### قدم ۲: احتمال شرطی
- `P(A|B) = P(A و B) / P(B)`.
- ببین: `P(free|spam)` خیلی بزرگ‌تر از `P(free|ham)` است.
"""),
code("""
p_free_given_spam = (free & spam).sum() / spam.sum()
p_free_given_ham = (free & ~spam).sum() / (~spam).sum()
print(f"P(free | spam)={p_free_given_spam:.4f}   P(free | ham)={p_free_given_ham:.4f}")
direct = (free & spam).sum() / free.sum()
print(f"P(spam | free) counted directly = {direct:.4f}")
"""),
md("""
### قدم ۳: قضیه‌ی Bayes
- جهت شرط را برعکس می‌کنیم: از `P(free|spam)` به `P(spam|free)`.
- ببین: جواب با شمارش مستقیم یکی است.
- prior مهم است: اگر نصف پیام‌ها spam بود، همان کلمه معنای بیشتری دارد.
"""),
code("""
p_spam, p_free = spam.mean(), free.mean()
bayes = p_free_given_spam * p_spam / p_free
print(f"P(spam | free) = P(free|spam) * P(spam) / P(free) = {bayes:.4f}")

prior2 = 0.5
post2 = p_free_given_spam * prior2 / (p_free_given_spam * prior2 + p_free_given_ham * (1 - prior2))
print(f"P(spam | free, prior=0.5) = {post2:.4f}")
"""),
md("""
### قدم ۴: استقلال
- اگر مستقل بودند `P(A و B) = P(A)P(B)`.
- ببین: برای free و call برابر نیست؛ Naive Bayes به‌اشتباه استقلال را فرض می‌کند.
"""),
code("""
call = sms["text"].str.contains("call", case=False)
print(f"P(free and call)={(free & call).mean():.4f} vs P(free)*P(call)={free.mean() * call.mean():.4f}")
"""),
md("""
### قدم ۵: sigmoid
- هر عدد حقیقی `z` را به بازه‌ی (۰،۱) می‌برد.
- ببین: `z=0` یعنی ۰٫۵؛ مقدارهای بزرگ به ۱ و ۰ نزدیک می‌شوند.
"""),
code("""
def sigmoid(z):
    return 1.0 / (1.0 + np.exp(-z))

for z in [-6, -2, 0, 2, 6]:
    print(f"z={z:>3}  sigmoid={sigmoid(z):.4f}")
display(Image(ROOT / "figures" / "ch01_sigmoid.png"))
"""),
md("""
### قدم ۶: odds و log-odds
- `odds = p/(1-p)`، و log-odds = لگاریتم آن؛ sigmoid برعکس log-odds است.
- ببین: ستون `back` همان `p` اولیه است.
"""),
code("""
rows = []
for p in [0.01, 0.5, 0.9, 0.99]:
    odds = p / (1 - p)
    rows.append({"p": p, "odds": odds, "log_odds": np.log(odds), "back": sigmoid(np.log(odds))})
pd.DataFrame(rows).round(3)
"""),
md("""
### قدم ۷: مدل لجستیک با دست
- `z = bias + مجموع وزن × ویژگی` و بعد sigmoid.
- این همان کاری است که logistic regression می‌کند؛ فقط وزن‌ها را از داده یاد می‌گیرد.
"""),
code("""
w = {"free": 2.5, "call": 0.8}
bias = -3.0
rows = []
for has_free, has_call in [(0, 0), (1, 0), (1, 1)]:
    z = bias + w["free"] * has_free + w["call"] * has_call
    rows.append({"free": has_free, "call": has_call, "z": z, "P(spam)": sigmoid(z)})
pd.DataFrame(rows).round(3)
"""),
md("""
### 🎯 خودت امتحان کن
- تمرین ۲ فصل: Bayes را برای کلمه‌ی `urgent` حساب کن و با شمارش مستقیم مقایسه کن.
"""),
code("""
has = sms["text"].str.contains("urgent", case=False)
like_spam = (has & spam).sum() / spam.sum()
like_ham = (has & ~spam).sum() / (~spam).sum()
print(f"P(urgent|spam)={like_spam:.4f} P(urgent|ham)={like_ham:.4f}")
# TODO: posterior P(spam | urgent) with Bayes, then compare with (has & spam).sum() / has.sum()
"""),
md(f"""
### جمع‌بندی
- Bayes یعنی بازنگری باور با شواهد؛ prior مهم است.
- logistic regression یعنی جمع وزن‌دار + sigmoid.
- قسمت بعد: [n-gram]({NEXT})
"""),
]

build("notebooks/05-probability-bayes-sigmoid.ipynb", number="5", title="احتمال، Bayes و sigmoid",
      chapter="فصل 1، بخش ب|01-stats-ml-fundamentals.html#sec-2",
      goals=["احتمال شرطی و استقلال روی SMS spam", "قضیه‌ی Bayes و نقش prior", "sigmoid، log-odds و مدل لجستیک با دست"],
      packages=[], datasets=["sms-spam"], cells=cells)

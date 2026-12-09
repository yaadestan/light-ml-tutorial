<div dir="rtl">

# فصل 0a: پایتون برای داده، مخصوص برنامه‌نویس TypeScript

> **هدف:** تا پایان این فصل بتوانی با پایتون یک فایل داده را بخوانی، فیلتر و گروه‌بندی کنی، با [numpy](12-glossary.md#term-numpy) محاسبه‌ی برداری انجام بدهی و یک نمودار بکشی. فرض می‌کنیم برنامه‌نویسی را خوب بلدی ولی با ابزارهای داده در پایتون آشنا نیستی.

[فصل قبل: راه‌اندازی](00-setup.md) · [فهرست دوره](README.md) · فصل بعد: [فصل 0b، توابع کمکی و فایل‌های مشترک](00b-helpers-and-files.md)

</div>

---

<div dir="rtl">

<a id="script-vs-notebook"></a>

## 1. اسکریپت یا notebook؟

در این دوره **همه‌چیز اسکریپت است**: یک فایل `.py` که با `uv run python code/xxx.py` اجرا می‌شود و خروجی را چاپ می‌کند. سه دلیل دارد:

- اسکریپت تکرارپذیر است: هر کس آن را اجرا کند همان نتیجه را می‌گیرد.
- تفاوت‌هایش (diff) در git تمیز دیده می‌شود.
- می‌توان آن را در CI اجرا کرد (اجرای خودکار آزمون‌ها روی سرور).

این‌ها دقیقاً همان چیزهایی هستند که از کد backend می‌خواهی.

<bdi>[Notebook](12-glossary.md#term-notebook)</bdi> (مثل Jupyter) برای **کاوش تعاملی** خوب است: یک سلول را اجرا می‌کنی، نتیجه را می‌بینی و دوباره تغییرش می‌دهی. اگر دوست داشتی، بدون اضافه‌شدن چیزی به پروژه می‌توانی آن را اجرا کنی:

</div>

```bash
uv run --with jupyter jupyter lab     # installs jupyter only for this run, nothing is added to pyproject.toml
```

<div dir="rtl">

ما فقط دستور `uv run --with jupyter jupyter --version` را آزمایش کردیم. نصب شد و نسخه‌ها چاپ شدند (<bdi>jupyterlab</bdi> نسخه‌ی `4.6.7`). رابط مرورگر را باز نکرده‌ایم.

قاعده‌ی خوب این است: کاوش در notebook انجام شود، و هر چیزی که ارزش نگه‌داشتن دارد به یک اسکریپت منتقل شود.

</div>

---

<div dir="rtl">

<a id="py-vs-ts"></a>

## 2. پایتون در مقابل TypeScript

لازم نیست پایتون را «کامل» یاد بگیری. جدول زیر بخشی از پایتون را که در این دوره لازم است کنار معادل آشنایش در [TypeScript](12-glossary.md#term-typescript) می‌گذارد. همه‌ی این‌ها در اسکریپت زیر اجرا شده‌اند. اگر TypeScript نمی‌شناسی، ستون چپ را نادیده بگیر؛ ستون Python و توضیح فارسی بعد از اسکریپت کافی است.

</div>

| TypeScript | Python | Note |
|---|---|---|
| `const a = [1,2,3]` | `a = [1, 2, 3]` | list; no `const`, rebinding is allowed |
| `{ tea: 80 }` / `Map` | `{"tea": 80}` (dict) | `d.get("k", default)` instead of `d?.k ?? default` |
| `new Set([1,2])` | `{1, 2}` | set literal |
| `arr.filter(f).map(g)` | `[g(x) for x in arr if f(x)]` | list comprehension |
| `` `n=${n}` `` | `f"n={n}"` | format spec: `f"{x:.2f}"`, `f"{x:.1%}"` |
| `null` / `undefined` | `None` | only one "nothing" value |
| `arr.slice(0,2)`, `arr.at(-1)`, `[...arr].reverse()` | `a[:2]`, `a[-1]`, `a[::-1]` | negative indexes and slices are built in |
| `const [a, ...rest] = arr` | `a, *rest = arr` | unpacking |
| `interface` / `type` | `@dataclass` class | types are hints only, not checked at runtime |
| `a === b` | `a == b` (value), `a is b` (identity) | no `===` |
| `[]` is truthy | `[]` is **falsy** | empty list, dict, string, 0, None are falsy |
| `Number` (double) | `int` (unbounded) and `float` | `2 ** 100` works; `//` is floor division |
| `async/await` | not needed in this course | everything here is synchronous |

<div dir="rtl">

دو تفاوت بیشتر از بقیه دردسر می‌سازند:

1. `[]` در شرط **false** حساب می‌شود (برخلاف JS).
2. آرگومان پیش‌فرضی که تغییرپذیر (mutable) باشد، مثل `acc=[]`، بین فراخوانی‌ها **مشترک** می‌ماند.

هر دو را در اسکریپت زیر می‌بینی؛ انتهای خروجی را ببین.

</div>

```python
"""Chapter 00a, part A: the Python you need, shown next to what you know from TypeScript.
Run:  uv run python code/ch00a_a_python_for_ts_devs.py
"""
import math
from dataclasses import dataclass
from pathlib import Path

# list / dict / set  <->  Array / Object(Map) / Set
prices = [120, 80, 300, 45]
by_name = {"tea": 80, "coffee": 120}
unique = {1, 2, 2, 3}
print(prices, by_name, unique)

# comprehension  <->  arr.filter(...).map(...)
cheap_doubled = [p * 2 for p in prices if p < 100]
print("cheap_doubled:", cheap_doubled)
name_len = {k: len(k) for k in by_name}  # dict comprehension
print("name_len:", name_len)

# f-string  <->  template literal
n, ratio = 3, 0.8765
print(f"n={n} ratio={ratio:.2f} pct={ratio:.1%}")

# None  <->  null/undefined ; no `undefined`, and dict.get() instead of obj?.key
print("missing key ->", by_name.get("juice"), "| with default ->", by_name.get("juice", 0))

# slicing and negative index  <->  arr.slice(), arr.at(-1)
print("first two:", prices[:2], "| last:", prices[-1], "| reversed:", prices[::-1])

# unpacking / tuples  <->  destructuring
lo, hi = min(prices), max(prices)
(first, *rest) = prices
print("lo, hi:", lo, hi, "| first, rest:", first, rest)

# typing is optional and NOT checked at runtime (like TS types, but only for tools)
@dataclass
class Review:  # <-> interface/type with a constructor
    text: str
    label: int | None = None  # `int | None` <-> number | null


r = Review("عالی بود", 1)
print(r, "| equality is by value:", r == Review("عالی بود", 1))

# truthiness: empty list, 0, "", None are falsy (like JS, but [] and {} ARE falsy here)
print("bool([]) =", bool([]), "| bool([0]) =", bool([0]))

# == compares values; `is` compares identity; there is no === ; 0.1+0.2 trap is the same as JS
print("0.1+0.2 == 0.3 ->", 0.1 + 0.2 == 0.3)

# integers never overflow, // is floor division, ** is power
print("7 // 2 =", 7 // 2, "| -7 // 2 =", -7 // 2, "| 2 ** 100 =", 2**100)

# floats: never == ; compare with a tolerance, or round to the digits you care about
print("isclose(0.1+0.2, 0.3):", math.isclose(0.1 + 0.2, 0.3), "| round(0.1+0.2, 2) == 0.3:", round(0.1 + 0.2, 2) == 0.3)

# `{}` is an EMPTY DICT (not an empty set); an empty set is set()
print("type({}):", type({}).__name__, "| type(set()):", type(set()).__name__)

# list.sort() sorts IN PLACE and returns None; sorted() returns a new list
nums = [3, 1, 2]
print("nums.sort() returns:", nums.sort(), "| nums now:", nums, "| sorted(..., reverse=True):", sorted(nums, reverse=True))

# a one-element tuple needs the comma: (8,) is a tuple, (8) is just the number 8
print("type((8,)):", type((8,)).__name__, "| type((8)):", type((8)).__name__)

# pathlib: `/` joins path parts (it is not division here)
print("Path('data') / 'day.csv' ->", (Path("data") / "day.csv").as_posix())

# assert RAISES when the condition is false (console.assert only logs and the program goes on)
try:
    assert 1 + 1 == 3, "arithmetic broke"
except AssertionError as err:
    print("assert raised AssertionError:", err)

# mutable default argument trap
def bad(x, acc=[]):  # the same list is shared between calls!
    acc.append(x)
    return acc


print("bad(1):", bad(1), "| bad(2):", bad(2))
```

```bash
uv run python code/ch00a_a_python_for_ts_devs.py
```

```text
[120, 80, 300, 45] {'tea': 80, 'coffee': 120} {1, 2, 3}
cheap_doubled: [160, 90]
name_len: {'tea': 3, 'coffee': 6}
n=3 ratio=0.88 pct=87.6%
missing key -> None | with default -> 0
first two: [120, 80] | last: 45 | reversed: [45, 300, 80, 120]
lo, hi: 45 300 | first, rest: 120 [80, 300, 45]
Review(text='عالی بود', label=1) | equality is by value: True
bool([]) = False | bool([0]) = True
0.1+0.2 == 0.3 -> False
7 // 2 = 3 | -7 // 2 = -4 | 2 ** 100 = 1267650600228229401496703205376
isclose(0.1+0.2, 0.3): True | round(0.1+0.2, 2) == 0.3: True
type({}): dict | type(set()): set
nums.sort() returns: None | nums now: [1, 2, 3] | sorted(..., reverse=True): [3, 2, 1]
type((8,)): tuple | type((8)): int
Path('data') / 'day.csv' -> data/day.csv
assert raised AssertionError: arithmetic broke
bad(1): [1, 2] | bad(2): [1, 2]
```

<div dir="rtl">

دو نکته در خروجی:

- `-7 // 2` برابر `-4` شد. تقسیم صحیح به سمت منفی بی‌نهایت گرد می‌کند، نه به سمت صفر. علامت `/` برعکس همیشه عدد اعشاری می‌دهد (`7 / 2` می‌شود `3.5`). پس برای «خارج‌قسمت صحیح» باید `//` بنویسی.
- `bad(1)` و `bad(2)` هر دو `[1, 2]` چاپ شدند. چرا `bad(1)` هم `2` داشت؟ چون پایتون قبل از اجرای `print`، اول هر دو آرگومان `bad(1)` و `bad(2)` را حساب می‌کند و هر دو به **یک لیست مشترک** اشاره دارند (مقدار پیش‌فرض `[]` فقط یک‌بار هنگام تعریف تابع ساخته می‌شود). وقتی `bad(2)` عدد `2` را اضافه کرد، همان لیستِ برگشتیِ `bad(1)` هم تغییر کرد. در JS مقدار پیش‌فرض `acc = []` در هر فراخوانی دوباره ساخته می‌شود؛ در پایتون فقط یک بار، موقع تعریف تابع.

راه درست این است:

</div>

```python
def good(x, acc=None):
    if acc is None:
        acc = []
    acc.append(x)
    return acc
```

<div dir="rtl">

اصطلاح‌های اسکریپت، کوتاه:

- **list comprehension** (`[p * 2 for p in prices if p < 100]`): ساختن یک لیست جدید در یک خط. یعنی «برای هر `p` در `prices` که کمتر از 100 است، `p * 2` را بگذار». `{k: len(k) for k in by_name}` همین کار را برای dict می‌کند.
- **f-string** (`f"{ratio:.2f}"`): رشته‌ای که با `f` شروع می‌شود و مقدار متغیرها را داخل `{}` می‌گیرد. `:.2f` یعنی «دو رقم اعشار» و `:.1%` یعنی «درصد با یک رقم اعشار». مثلاً 0.8765 با `:.1%` می‌شود `87.6%`.
- **`(first, *rest) = prices`** (unpacking): عنصر اول در `first` و بقیه در لیست `rest` می‌روند.
- **`@dataclass`**: کلاسی که فقط داده نگه می‌دارد و `__init__` و مقایسه‌ی `==` را خودش می‌سازد. `int | None` یعنی «عدد صحیح یا هیچ». `label` همان برچسب نظر است که در بخش 4 می‌بینی.
- **falsy:** مقداری که در `if` مثل `False` رفتار می‌کند: `[]`، `{}`، `""`، `0` و `None`. لیست `[0]` خالی نیست، پس `True` است.
- **`0.1 + 0.2 == 0.3` نادرست است.** رایانه اعداد اعشاری را دودویی و با تقریب ذخیره می‌کند، پس `0.1 + 0.2` در واقع `0.30000000000000004` است. هیچ‌وقت اعشاری‌ها را با `==` مقایسه نکن. دو راه‌حل داریم و در فصل‌های بعد هر دو را می‌بینی: مقایسه با تلورانس (`math.isclose` یا در numpy `np.isclose`)، و گرد کردن به رقمی که برایت مهم است (`round(0.1 + 0.2, 2) == 0.3`). مثلاً در فصل 2 آستانه‌ای که از داده درمی‌آید را با `round(float(t_star), 2)` گرد می‌کنیم تا چاپ و مقایسه‌اش تمیز باشد. مثال دیگرش `np.arange` است که پایین‌تر در بخش numpy آمده.
- **`{}` دیکشنری خالی است، نه مجموعه‌ی خالی.** set خالی را باید `set()` نوشت؛ فقط `{1, 2}` (با عضو) set است.
- **`list.sort()` لیست را سر جایش مرتب می‌کند و `None` برمی‌گرداند.** پس `nums = nums.sort()` لیستت را به `None` تبدیل می‌کند. اگر لیست جدید می‌خواهی `sorted(nums)` بنویس (برخلاف `arr.sort()` در JS که خود آرایه را برمی‌گرداند).
- **تاپل یک‌عنصری ویرگول می‌خواهد:** `(8,)` تاپل است و `(8)` فقط عدد 8 است (پرانتز در پایتون فقط گروه‌بندی است). همین علامت را در shape آرایه‌ها می‌بینی: `(8,)` یعنی 8 عنصر در یک بُعد.
- **`/` روی `Path` تقسیم نیست:** `Path("data") / "day.csv"` دو تکه‌ی مسیر را به هم می‌چسباند (در کدهای دوره زیاد می‌بینی). `as_posix()` فقط مسیر را با `/` چاپ می‌کند تا خروجی روی ویندوز هم همان باشد.
- **`assert` در پایتون خطا می‌اندازد** (`AssertionError`) و برنامه را متوقف می‌کند، اما `console.assert` در JS فقط پیام می‌نویسد و برنامه ادامه می‌دهد. به همین دلیل در اسکریپت‌های دوره `assert` یعنی «اگر این درست نباشد، ادامه نده».
- **`b = a` کپی نمی‌سازد.** فقط اسم دومی برای همان لیست می‌گذارد. کپی واقعی `a.copy()` یا `list(a)` است.

</div>

<details>
<summary dir="rtl">جواب</summary>

<div dir="rtl">

**خودآزمایی:** بعد از `a = [3, 1, 2]` و `b = a` و `b.sort()`، مقدار `a` چیست؟

**جواب:** `[1, 2, 3]`. `a` و `b` یک لیست‌اند و `sort()` همان را سر جایش مرتب می‌کند. اگر `a` را دست‌نخورده می‌خواستی، `b = a.copy()` یا `b = sorted(a)` می‌نوشتی.

</div>

</details>

---

<div dir="rtl">

<a id="numpy"></a>

## 3. numpy: آرایه‌ها و محاسبه‌ی برداری

<bdi>numpy</bdi> پایه‌ی همه‌ی کتابخانه‌های داده در پایتون است. ایده‌ی اصلی‌اش **[vectorization](12-glossary.md#term-vectorization)** (محاسبه‌ی برداری) است. به‌جای نوشتن حلقه روی تک‌تک عنصرها، یک عملیات را روی کل [آرایه](12-glossary.md#term-array) می‌نویسی و حلقه‌ی واقعی در کد C اجرا می‌شود. نتیجه هم کوتاه‌تر است و هم صدها برابر سریع‌تر.

مثال: فرض کن قیمت 100 هزار کالا را داری و می‌خواهی روی همه‌شان 10٪ تخفیف بدهی. با حلقه باید برای هر کالا یک بار ضرب را در پایتون اجرا کنی. با numpy فقط می‌نویسی `prices * 0.9`.

مفاهیم این بخش:

- **[dtype](12-glossary.md#term-dtype) و shape:** هر آرایه یک نوع واحد دارد (`int64`، `float64`) و یک شکل. `(8,)` یعنی 8 عنصر و `(1000, 3)` یعنی 1000 ردیف و 3 ستون.
- **boolean mask:** `temps > 20` یک آرایه‌ی `True/False` می‌دهد و `temps[mask]` فقط عنصرهای `True` را برمی‌گرداند. معادل `filter` است، ولی برداری. مثال: از دمای 5 شهر فقط شهرهای بالای 20 درجه را جدا می‌کنی.
- **[broadcasting](12-glossary.md#term-broadcasting):** قاعده‌ای که اجازه می‌دهد آرایه‌هایی با شکل‌های متفاوت با هم ترکیب شوند. شکل‌ها از آخر مقایسه می‌شوند و بُعدی که اندازه‌اش `1` است به اندازه‌ی بُعد دیگر کش می‌آید. مثلاً `(3,1) + (1,4)` می‌شود `(3,4)`. مثال کاربردی: می‌خواهی از هر ستون یک جدول میانگین همان ستون را کم کنی. میانگین‌ها یک ردیف‌اند و numpy آن را خودکار برای همه‌ی ردیف‌ها تکرار می‌کند.
- **axis:** `axis=0` یعنی ردیف‌ها را روی هم جمع کن (یک نتیجه برای هر ستون) و `axis=1` یعنی ستون‌ها را جمع کن (یک نتیجه برای هر ردیف). مثال: اگر جدول فروش، ردیفش یک روز و ستونش یک محصول باشد، `axis=0` فروش کل هر محصول را می‌دهد و `axis=1` فروش کل هر روز را.
- **[NaN](12-glossary.md#term-nan)** (مخفف «Not a Number»، یعنی مقدار گمشده یا نامعتبر) مسری است. [میانگین](12-glossary.md#term-mean) آرایه‌ای که یک `nan` دارد خودش `nan` می‌شود. به‌جایش `np.nanmean` را به کار ببر.
- **[seed](12-glossary.md#term-seed):** `np.random.default_rng(42)` یک مولد عدد تصادفی با seed ثابت می‌سازد تا نتیجه‌ها در هر اجرا یکی باشند. این روش جدید و پیشنهادی numpy است.

</div>

```python
"""Chapter 00a, part B: numpy arrays, vectorization, broadcasting, boolean masks.
Run:  uv run python code/ch00a_b_numpy.py
"""
import time

import numpy as np

rng = np.random.default_rng(42)  # modern seeded generator (use this, not np.random.seed)

# 1) array basics
a = np.array([3, 1, 4, 1, 5, 9, 2, 6])
print("a:", a, "| dtype:", a.dtype, "| shape:", a.shape)
print("mean/median/std:", a.mean(), np.median(a), round(a.std(), 3))
print("a * 2:", a * 2, "(applies to every element, no loop)")

# 2) vectorization vs python loop
x = rng.normal(size=1_000_000)
t0 = time.perf_counter()
s_loop = 0.0
for v in x:
    s_loop += v * v
t_loop = time.perf_counter() - t0
t0 = time.perf_counter()
s_vec = float(np.dot(x, x))
t_vec = time.perf_counter() - t0
print(f"sum of squares equal: {np.isclose(s_loop, s_vec)} | loop is ~{t_loop / t_vec:.0f}x slower (varies by machine)")

# 3) boolean masks (like arr.filter, but vectorized)
temps = np.array([12.5, 31.0, 18.2, 40.1, 25.0])
mask = temps > 20
print("mask:", mask, "| selected:", temps[mask], "| count:", mask.sum())
temps_fixed = np.where(temps > 35, 35.0, temps)  # clip outliers
print("clipped at 35:", temps_fixed)

# 4) broadcasting: shapes (3,1) and (1,4) combine into (3,4)
rows = np.array([[1], [2], [3]])
cols = np.array([[10, 20, 30, 40]])
print("broadcast (3,1)+(1,4):\n", rows + cols)

# 5) a real use: standardize every column of a matrix with one expression
m = rng.normal(loc=[0, 100, 5], scale=[1, 20, 0.5], size=(1000, 3))
z = (m - m.mean(axis=0)) / m.std(axis=0)  # (1000,3) - (3,) broadcasts over rows
print("column means after:", z.mean(axis=0).round(6), "| stds:", z.std(axis=0).round(6))

# 6) axis: axis=0 collapses rows (per column), axis=1 collapses columns (per row)
print("axis=0 sums:", np.array([[1, 2], [3, 4]]).sum(axis=0), "| axis=1 sums:", np.array([[1, 2], [3, 4]]).sum(axis=1))

# 7) NaN is contagious; use nan-aware functions
w = np.array([1.0, np.nan, 3.0])
print("mean:", w.mean(), "| nanmean:", np.nanmean(w))

# 8) a boolean mean is a proportion; ddof: population (0, numpy default) vs sample (1, pandas default)
print("share of temps above 20:", np.mean(temps > 20), "(True counts as 1, False as 0)")
small = np.array([2.0, 4.0, 6.0])
print("std ddof=0:", round(small.std(), 3), "| ddof=1:", round(small.std(ddof=1), 3))

# 9) sklearn wants a 2-D X (rows = samples, columns = features): [:, None] adds the column axis
v = np.array([1.0, 2.0, 3.0])
print("shape before/after [:, None]:", v.shape, v[:, None].shape)

# 10) floats in ranges: arange EXCLUDES the stop, so to include 0.80 put the stop a little past it
print("stop=0.80 :", len(np.arange(0.30, 0.80, 0.05)), "values, last", round(np.arange(0.30, 0.80, 0.05)[-1], 2))
grid = np.arange(0.30, 0.801, 0.05)
print("stop=0.801:", len(grid), "values, last", round(grid[-1], 2), "| raw last value:", grid[-1], "| == 0.8:", grid[-1] == 0.8)
```

```bash
uv run python code/ch00a_b_numpy.py
```

```text
a: [3 1 4 1 5 9 2 6] | dtype: int64 | shape: (8,)
mean/median/std: 3.875 3.5 2.571
a * 2: [ 6  2  8  2 10 18  4 12] (applies to every element, no loop)
sum of squares equal: True | loop is ~399x slower (varies by machine)
mask: [False  True False  True  True] | selected: [31.  40.1 25. ] | count: 3
clipped at 35: [12.5 31.  18.2 35.  25. ]
broadcast (3,1)+(1,4):
 [[11 21 31 41]
 [12 22 32 42]
 [13 23 33 43]]
column means after: [ 0. -0. -0.] | stds: [1. 1. 1.]
axis=0 sums: [4 6] | axis=1 sums: [3 7]
mean: nan | nanmean: 2.0
share of temps above 20: 0.6 (True counts as 1, False as 0)
std ddof=0: 1.633 | ddof=1: 2.0
shape before/after [:, None]: (3,) (3, 1)
stop=0.80 : 10 values, last 0.75
stop=0.801: 11 values, last 0.8 | raw last value: 0.7999999999999998 | == 0.8: False
```

<div dir="rtl">

حلقه‌ی پایتون در این اجرا حدود چند صد برابر کندتر بود. عدد دقیق به ماشین و اجرا بستگی دارد؛ اگر عدد تو مثلاً 150 یا 600 شد اشکالی ندارد. آنچه ثابت است مرتبه‌ی بزرگی است.

در سطر «column means» یک `-0.` می‌بینی. این فقط یک صفر منفی بسیار کوچک است که از خطای اعشاری می‌آید و مشکلی نیست.

توضیح چند خط اسکریپت:

- `a.mean()` میانگین، `np.median(a)` مقدار وسط و `a.std()` [انحراف معیار](12-glossary.md#term-standard-deviation) است. انحراف معیار معیار پراکندگی داده‌ها دور میانگین است و در فصل 1 دقیق‌تر یاد می‌گیریم.

</div>

```python
rng.normal(size=1_000_000)
```

<div dir="rtl">

یک میلیون عدد تصادفی از توزیع نرمال (زنگوله‌ای، با میانگین 0 و انحراف معیار 1) می‌سازد. `_` در `1_000_000` فقط برای خوانایی است. `np.dot(x, x)` مجموع مربع‌های عنصرها را می‌دهد و `np.isclose` دو عدد اعشاری را با تقریب کوچک مقایسه می‌کند.

</div>

```python
np.where(شرط, الف, ب)
```

<div dir="rtl">

برای هر عنصر، اگر شرط درست بود `الف` و وگرنه `ب` را برمی‌دارد. اینجا دمای بالای 35 را روی 35 نگه می‌دارد.

دو بخش دیگر اسکریپت:

- بخش 5 اسکریپت **استانداردسازی** است ([z-score](12-glossary.md#term-z-score)). از هر ستون میانگینش را کم می‌کنیم و بر انحراف معیارش تقسیم می‌کنیم، تا هر ستون میانگین 0 و انحراف معیار 1 شود (در خروجی `[0 0 0]` و `[1 1 1]`). `m.mean(axis=0)` شکل `(3,)` دارد و numpy آن را مثل یک ردیف به همه‌ی 1000 ردیف اعمال می‌کند (broadcasting).
- در `axis`، آرایه‌ی `[[1, 2], [3, 4]]` با `axis=0` ستون‌ها را جمع می‌کند (`1+3` و `2+4`، یعنی `[4 6]`) و با `axis=1` ردیف‌ها را (`[3 7]`).

#### چند تله‌ی دیگر در numpy (بخش‌های 8 تا 10 اسکریپت)

- **میانگین آرایه‌ی بولی نسبت است.** `True` برابر 1 و `False` برابر 0 حساب می‌شود، پس `np.mean(temps > 20)` سهم دماهای بالای 20 را می‌دهد (3 از 5، یعنی `0.6`). همین ترفند در فصل‌های بعد برای «چند درصد درست بود؟» به کار می‌رود.
- **`ddof` (درجه‌ی آزادی اصلاحی).** انحراف معیار دو نسخه دارد: تقسیم بر `n` (`ddof=0`، پیش‌فرض numpy و برای «کل جمعیت») و تقسیم بر `n - 1` (`ddof=1`، برای وقتی که فقط یک نمونه از جمعیت داری). برای `[2, 4, 6]` میانگین 4 است و مجموع مربع فاصله‌ها `4 + 0 + 4 = 8`:

</div>

```text
ddof=0:  sqrt(8 / 3) = 1.633
ddof=1:  sqrt(8 / 2) = 2.0
```

<div dir="rtl">

تله این است که پیش‌فرض‌ها فرق دارند: `np.std` و `a.std()` در numpy با `ddof=0` کار می‌کنند، ولی `Series.std()` در pandas (`Series` یک ستون جدول pandas است، بخش 4) و `.std()` در polars با `ddof=1`. برای داده‌ی کم (چند ده تا) فرق محسوس است؛ برای هزاران نمونه ناچیز. هر وقت دو کتابخانه را مقایسه می‌کنی، `ddof` را صریح بنویس.
- **sklearn ماتریس دوبعدی می‌خواهد.** ورودی `X` باید شکل `(تعداد نمونه، تعداد ویژگی)` داشته باشد. اگر فقط یک ویژگی داری و آرایه‌ات `(3,)` است، `v[:, None]` یک محور تازه اضافه می‌کند و آن را `(3, 1)` می‌کند (معادل `v.reshape(-1, 1)` که `-1` یعنی «این بُعد را خودت حساب کن»، و در TypeScript مثل `v.map(x => [x])`). `:` یعنی «همه‌ی عنصرها» و `None` یعنی «یک محور جدید با اندازه‌ی 1». برای یک نمونه‌ی تنها هم `x.reshape(1, -1)` بنویس.
- **`predict_proba(X)[:, 1]`.** این متد در sklearn برای هر ردیف یک ردیف احتمال برمی‌گرداند، یک ستون برای هر کلاس به ترتیب `clf.classes_`؛ پس شکلش `(n, 2)` است و `[:, 1]` یعنی «همه‌ی ردیف‌ها، فقط ستون دوم»، یعنی احتمال کلاس 1 (مثلاً «مثبت»). مثال کوچک با 4 ردیف و یک ویژگی: `X` برابر 1، 2، 3 و 4 است و برچسب دو ردیف اول 0 و دو ردیف آخر 1 است. خروجی زیر خروجی واقعی همین کد است:

</div>

```python
import numpy as np
from sklearn.linear_model import LogisticRegression

X = np.array([[1.0], [2.0], [3.0], [4.0]])
y = np.array([0, 0, 1, 1])
clf = LogisticRegression().fit(X, y)
```

```text
clf.classes_                 = [0 1]
clf.predict_proba(X).shape   = (4, 2)
clf.predict_proba(X)[:, 1]   = [0.192 0.382 0.618 0.808]      <- P(class 1) for each of the 4 rows
```

<div dir="rtl">

- **`np.arange` با اعشاری.** `np.arange(شروع, پایان, گام)` عدد پایان را شامل نمی‌شود. پس `np.arange(0.30, 0.80, 0.05)` در 0.75 تمام می‌شود (10 مقدار) و به 0.80 نمی‌رسد. برای اینکه 0.80 هم داخل باشد، پایان را کمی بعد از آن می‌گذاریم (`0.801`؛ هر عددی بعد از 0.80 و حداکثر تا 0.85 کار می‌کند). نوشتن خودِ `0.80` جواب نمی‌داد، چون پایان شامل نمی‌شود. از طرف دیگر خطای اعشاری باعث می‌شود آخرین مقدار دقیقاً `0.8` نباشد (در خروجی `0.7999999999999998`)، پس آن را با `==` مقایسه نکن و از `np.isclose` یا `round` استفاده کن. دلیل کلی‌اش همان `0.1 + 0.2` بخش 2 است.
- **برش آرایه کپی نیست، نمایی از همان داده است (view).** اگر `x = np.array([1, 2, 3, 4])` و `s = x[:2]` و بعد `s[0] = 99` بزنی، خودِ `x` هم عوض می‌شود و `[99 2 3 4]` می‌ماند. دلیلش این است که numpy برای سرعت داده را کپی نمی‌کند. وقتی نسخه‌ی مستقل می‌خواهی `x[:2].copy()` بنویس. (برش لیست پایتون برعکس، کپی می‌سازد.)
- **dtype را آرایه تعیین می‌کند، نه مقداری که می‌گذاری.** در آرایه‌ی `int64` مثل `z = np.array([1, 2, 3])`، دستور `z[0] = 2.9` بی‌صدا `2` ذخیره می‌کند و بخش اعشاری را دور می‌اندازد. اگر ممکن است اعشاری بیاید، آرایه را از اول با `dtype=float` بساز.

#### broadcasting گام‌به‌گام

قاعده‌ی broadcasting را با یک مثال کوچک ببین: می‌خواهیم میانگین هر ستون را از ستون کم کنیم (همان کار بخش 5 اسکریپت، ولی با 2 ردیف و 3 ستون):

</div>

![تفاوت axis=0 و axis=1 و نحوه‌ی کار broadcasting در NumPy](figures/ch00a_broadcasting_axis.svg)

```text
m            shape (2, 3)  = [[1, 2, 3],
                              [4, 5, 6]]
m.mean(axis=0) shape (3,)  = [2.5, 3.5, 4.5]

compare shapes from the right:   (2, 3)
                                    (3,)   -> treated as (1, 3)
3 vs 3: equal         -> ok
2 vs 1: the 1 is stretched to 2 -> the row [2.5, 3.5, 4.5] is repeated for both rows

m - m.mean(axis=0) = [[-1.5, -1.5, -1.5],
                      [ 1.5,  1.5,  1.5]]
```

<div dir="rtl">

اگر شکل‌ها سازگار نباشند، numpy با خطا جلوی کار را می‌گیرد: جمع `np.ones(3) + np.ones(4)` پیام `operands could not be broadcast together with shapes (3,) (4,)` می‌دهد، چون 3 و 4 نه برابرند و نه یکی‌شان 1 است. این خطا مفید است، چون می‌گوید ابعادت را اشتباه فهمیده‌ای.

**تله‌ی رایج:** گاهی broadcasting بی‌صدا چیزی غیرمنتظره می‌سازد. جمع آرایه‌ی `(3, 1)` با آرایه‌ی `(3,)` خطا نمی‌دهد و نتیجه‌ی `(3, 3)` می‌دهد (هر ترکیب دو‌به‌دو)، در حالی که شاید می‌خواستی جمع عنصر به عنصر انجام شود. وقتی نتیجه شکل عجیبی دارد، اول `.shape` ورودی‌ها را چاپ کن.

</div>

<details>
<summary dir="rtl">جواب</summary>

<div dir="rtl">

**خودآزمایی:** شکل `np.ones((4, 1)) + np.ones(3)` چیست؟ خطا می‌دهد؟

**جواب:** `(4, 3)` و خطا نمی‌دهد. شکل‌ها از آخر مقایسه می‌شوند، یعنی `(4, 1)` و `(3,)` که مثل `(1, 3)` حساب می‌شود. در بُعد آخر `1` با `3` سازگار است و `1` به 3 کش می‌آید. در بُعد اول `4` با `1` سازگار است و آرایه‌ی `(3,)` 4 بار تکرار می‌شود. نتیجه جدولی با 4 ردیف و 3 ستون است.

</div>

</details>

---

<div dir="rtl">

<a id="dataframe"></a>

## 4. DataFrame: pandas و polars کنار هم

<bdi>[DataFrame](12-glossary.md#term-dataframe)</bdi> یک جدول است: ستون‌هایی با نام و نوع مشخص، مثل یک آرایه از آبجکت‌هایی که همه فیلدهای یکسان دارند. مثال واقعی: جدول سفارش‌های یک فروشگاه که هر ردیفش یک سفارش و ستون‌هایش تاریخ، مبلغ و شهر است. دو کتابخانه‌ی اصلی برایش وجود دارد:

- <bdi>[pandas](12-glossary.md#term-pandas)</bdi>: قدیمی‌تر است و همه‌جا هست. بیشتر کتابخانه‌های ML با آن کار می‌کنند، مثل [scikit-learn](12-glossary.md#term-scikit-learn) و statsmodels (کتابخانه‌ای برای مدل‌های آماری). در این دوره بیشتر کدها با pandas هستند.
- <bdi>[polars](12-glossary.md#term-polars)</bdi>: جدیدتر و سریع است. سینتکسش شبیه یک زنجیره‌ی پشت‌سرهم از متدهاست (مثل `map/filter` در JS). حالت <bdi>[lazy](12-glossary.md#term-lazy)</bdi> هم دارد: اول فقط «برنامه»‌ی کوئری ساخته می‌شود و بعد یک‌بار بهینه‌شده اجرا می‌شود. برای داده‌های بزرگ یا [pipeline](12-glossary.md#term-pipeline)های تمیز (زنجیره‌ی چندمرحله‌ای پردازش داده) عالی است.

قاعده‌ی عملی: برای کار با sklearn و statsmodels از pandas استفاده کن؛ برای پردازش‌های سنگین و تمیز، polars را امتحان کن. تبدیل بینشان ساده است (`pl.from_pandas(df)` و `df.to_pandas()`).

سه نکته درباره‌ی نسخه‌ی فعلی pandas (`3.1.2`):

- ستون‌های متنی به‌طور پیش‌فرض نوع `StringDtype` دارند (در خروجی می‌بینی).
- رفتار <bdi>Copy-on-Write</bdi> فعال است. یعنی تغییر دادن یک زیرمجموعه هرگز DataFrame اصلی را ناخواسته عوض نمی‌کند.
- pandas نام‌های قدیمی را با هشدار [deprecation](12-glossary.md#term-deprecation) علامت می‌زند، یعنی «این نام بعداً حذف می‌شود». مثلاً نام قدیمی `dayofweek` هشدار می‌دهد و باید `day_of_week` را به کار ببری.

یک نکته‌ی مهم: در `day_of_week` در pandas مقدار `0` یعنی **دوشنبه**. اگر نسخه‌ی نصب‌شده‌ی تو فرق داشت، همین مفاهیم برقرارند ولی ممکن است جزئیات خروجی کمی فرق کند.

در اسکریپت زیر هر عملیات را هم با pandas و هم با polars انجام می‌دهیم و نتیجه‌ها را مقایسه می‌کنیم:

1. خواندن [parquet](12-glossary.md#term-parquet) و دیدن [schema](12-glossary.md#term-schema) (فهرست ستون‌ها و نوعشان)
2. ساختن ستون جدید و فیلتر کردن
3. `groupby` و aggregate (گروه‌بندی و خلاصه‌کردن هر گروه با یک عدد، مثل تعداد یا [میانه](12-glossary.md#term-median))
4. [join](12-glossary.md#term-join) (چسباندن دو جدول با یک ستون مشترک)
5. مقدارهای گمشده و مرتب‌سازی
6. ایندکس زمانی روی داده‌ی Bike Sharing (کرایه‌ی روزانه‌ی دوچرخه در سال‌های 2011 و 2012):
   - `resample`: جمع یا میانگین‌گیری در بازه‌های ماهانه
   - `rolling`: میانگین پنجره‌ی متحرک
   - گروه‌بندی بر اساس روز هفته
7. polars lazy

**مجموعه‌داده‌ها:** هر نظرِ فارسی یک [برچسب](12-glossary.md#term-label) (label) دارد: منفی (0)، مثبت (1) یا خنثی (2). داده‌ها از دو منبع‌اند:

- نظرهای دیجی‌کالا و اسنپ‌فود (مجوز اعلام‌نشده، فقط برای آموزش)
- <bdi>UCI Bike Sharing</bdi> (مجوز CC BY 4.0)

هر دو در اولین اجرا خودکار دانلود می‌شوند.

</div>

<!-- data-box: dksf-sentiment,bike-sharing -->

<div dir="rtl">

**داده‌ها.** دانلود و بررسی [SHA-256](12-glossary.md#term-sha-256) با یک دستور انجام می‌شود (اسکریپت‌ها خودشان هم در صورت نبودن داده آن را می‌گیرند). جزئیات هر مجموعه‌داده:

</div>

| `dksf-sentiment` | Digikala/SnappFood comments sentiment (hezarai/sentiment-dksf) (fa) |
|---|---|
| Source page | <https://huggingface.co/datasets/hezarai/sentiment-dksf> |
| Direct file URL | <https://huggingface.co/datasets/hezarai/sentiment-dksf/resolve/main/data/train-00000-of-00001.parquet><br><https://huggingface.co/datasets/hezarai/sentiment-dksf/resolve/main/data/test-00000-of-00001.parquet> |
| Licence | Not stated on the dataset card - <https://huggingface.co/datasets/hezarai/sentiment-dksf> |
| Size | 3.7 MB download, 3.7 MB on disk |
| Command | `uv run python code/get_data.py dksf-sentiment` |
| Manual download | save as `data/dksf-sentiment/train.parquet`<br>save as `data/dksf-sentiment/test.parquet` |
| Offline copy | none (the licence does not clearly allow redistribution, so the data is only downloaded) |

| `bike-sharing` | Bike Sharing (Capital Bikeshare, Washington DC) (en) |
|---|---|
| Source page | <https://archive.ics.uci.edu/dataset/275/bike+sharing+dataset> |
| Direct file URL | <https://archive.ics.uci.edu/static/public/275/bike+sharing+dataset.zip> |
| Licence | CC BY 4.0 - <https://creativecommons.org/licenses/by/4.0/> |
| Size | 280.0 KB download, 1.2 MB on disk |
| Command | `uv run python code/get_data.py bike-sharing` |
| Manual download | save as `data/bike-sharing/bike+sharing+dataset.zip`; then unzip it inside `data/bike-sharing/` and delete the zip, so that these files exist: `Readme.txt`, `day.csv`, `hour.csv` |
| Offline copy | `datasets/bike-sharing/` is tracked in git (the licence allows redistribution), so the scripts also work offline |

<div dir="rtl">

اگر دانلود خودکار جواب نداد (فیلتر، proxy، آفلاین)، فایل‌ها را با مرورگر از «Direct file URL» بگیر و دقیقاً در مسیر `data/<name>/` بگذار (اگر فایل zip است، آن را داخل همان پوشه باز کن)؛ بعد `uv run python code/get_data.py --verify` را اجرا کن تا هش فایل‌ها چک شود. نسخه‌ی آفلاین مجموعه‌داده‌هایی که مجوزشان اجازه می‌دهد در پوشه‌ی `datasets/` هست و اسکریپت‌ها در نبود `data/` خودکار از آن استفاده می‌کنند.

</div>

<!-- /data-box -->

```python
"""Chapter 00a, part C: pandas and polars side by side (Persian reviews + bike sharing).
Run:  uv run python code/ch00a_c_dataframes.py
"""
import sys

import pandas as pd
import polars as pl

import common

sys.stdout.reconfigure(encoding="utf-8")
pd.set_option("display.width", 140)
pd.set_option("display.max_colwidth", 50)

train_path = common.dataset_file("dksf-sentiment", "train.parquet")
test_path = common.dataset_file("dksf-sentiment", "test.parquet")
LABELS = {0: "negative", 1: "positive", 2: "neutral"}

print("=== 1. load + inspect ===")
pdf = pd.read_parquet(train_path)
pldf = pl.read_parquet(train_path)
print("pandas  shape:", pdf.shape, "| polars shape:", pldf.shape)
print(pdf.dtypes.to_dict())
print(pldf.schema)

print("\n=== 2. add a column, select, filter ===")
pdf["n_chars"] = pdf["text"].str.len()
pdf["label_name"] = pdf["label"].map(LABELS)
long_neg_pd = pdf[(pdf["label"] == 0) & (pdf["n_chars"] > 300)]
pldf = pldf.with_columns(
    pl.col("text").str.len_chars().alias("n_chars"),
    pl.col("label").replace_strict(LABELS, return_dtype=pl.String).alias("label_name"),
)
long_neg_pl = pldf.filter((pl.col("label") == 0) & (pl.col("n_chars") > 300))
print("long negative reviews: pandas", len(long_neg_pd), "| polars", long_neg_pl.height)
# `and` / `or` / `not` cannot work on whole columns; use & | ~ and put EVERY comparison in parentheses
# (without them, `&` binds tighter than `==` and `>` and the expression breaks).
try:
    pdf[(pdf["label"] == 0) and (pdf["n_chars"] > 300)]
except ValueError as err:
    print("`and` on columns fails:", str(err).split(".")[0])
neg_or_long = pdf[(pdf["label"] == 0) | (pdf["n_chars"] > 300)]
not_long_neg = pdf[~((pdf["label"] == 0) & (pdf["n_chars"] > 300))]
print("negative OR long:", len(neg_or_long), "| all rows except long negatives:", len(not_long_neg))

print("\n=== 3. groupby / aggregate ===")
g_pd = pdf.groupby("label_name").agg(n=("text", "size"), median_chars=("n_chars", "median")).sort_index()
print(g_pd)
g_pl = (pldf.group_by("label_name")
        .agg(pl.len().alias("n"), pl.col("n_chars").median().alias("median_chars"))
        .sort("label_name"))
print(g_pl)

print("\n=== 4. join / merge: attach a per-label weight table ===")
weights = pd.DataFrame({"label_name": ["negative", "positive", "neutral"], "weight": [1.0, 1.0, 2.0]})
joined_pd = pdf.merge(weights, on="label_name", how="left")
joined_pl = pldf.join(pl.from_pandas(weights), on="label_name", how="left")
print("pandas weight sum:", joined_pd["weight"].sum(), "| polars weight sum:", joined_pl["weight"].sum())

print("\n=== 5. missing values + sorting ===")
tmp = pd.DataFrame({"x": [3.0, None, 1.0, None, 5.0]})
print("isna count:", int(tmp["x"].isna().sum()), "| fillna(median):", tmp["x"].fillna(tmp["x"].median()).tolist())
print("sorted desc:", tmp.sort_values("x", ascending=False)["x"].tolist(), "(NaN goes last)")
tl = pl.DataFrame({"x": [3.0, None, 1.0, None, 5.0]})
print("polars null_count:", tl["x"].null_count(), "| fill_null(median):", tl["x"].fill_null(tl["x"].median()).to_list())

print("\n=== 6. time index (bike sharing, daily) ===")
day = common.dataset_file("bike-sharing", "day.csv")
bike = pd.read_csv(day, parse_dates=["dteday"]).set_index("dteday")["cnt"]
print(bike.head(3).to_dict())
print("date range:", bike.index.min().date(), "->", bike.index.max().date(), "| rows:", len(bike))
monthly = bike.resample("MS").sum()  # MS = month start
print("monthly sums, first 3:", monthly.head(3).to_dict())
roll7 = bike.rolling(7).mean()  # first 6 values are NaN: window not full yet
print("rolling-7 NaNs:", int(roll7.isna().sum()), "| value on 2011-01-08:", round(roll7.loc["2011-01-08"], 1))
print("by weekday (0=Monday) median:", bike.groupby(bike.index.day_of_week).median().to_dict())

# polars group_by_dynamic / rolling_* assume the time column is sorted and do NOT sort it for you
bl = pl.read_csv(day, try_parse_dates=True).select("dteday", "cnt").sort("dteday")
monthly_pl = bl.group_by_dynamic("dteday", every="1mo").agg(pl.col("cnt").sum())
print("polars monthly sums, first 3:", monthly_pl.head(3)["cnt"].to_list())
roll_pl = bl.with_columns(pl.col("cnt").rolling_mean(window_size=7).alias("roll7"))
print("polars rolling-7 nulls:", roll_pl["roll7"].null_count())
assert monthly.head(3).tolist() == monthly_pl.head(3)["cnt"].to_list()
print("pandas and polars agree on monthly sums: True")

print("\n=== 7. lazy polars (query plan, runs once) ===")
lazy = (pl.scan_parquet(train_path)
        .filter(pl.col("label") != 2)
        .group_by("label").agg(pl.len().alias("n"))
        .sort("label"))
print(lazy.collect())
```

```bash
uv run python code/ch00a_c_dataframes.py
```

```text
=== 1. load + inspect ===
pandas  shape: (28602, 2) | polars shape: (28602, 2)
{'text': <StringDtype(na_value=nan)>, 'label': dtype('int64')}
Schema({'text': String, 'label': Int64})

=== 2. add a column, select, filter ===
long negative reviews: pandas 594 | polars 594
`and` on columns fails: The truth value of a Series is ambiguous
negative OR long: 11654 | all rows except long negatives: 28008

=== 3. groupby / aggregate ===
                n  median_chars
label_name                     
negative    10206          96.0
neutral      8809          83.0
positive     9587          71.0
shape: (3, 3)
┌────────────┬───────┬──────────────┐
│ label_name ┆ n     ┆ median_chars │
│ ---        ┆ ---   ┆ ---          │
│ str        ┆ u32   ┆ f64          │
╞════════════╪═══════╪══════════════╡
│ negative   ┆ 10206 ┆ 96.0         │
│ neutral    ┆ 8809  ┆ 83.0         │
│ positive   ┆ 9587  ┆ 71.0         │
└────────────┴───────┴──────────────┘

=== 4. join / merge: attach a per-label weight table ===
pandas weight sum: 37411.0 | polars weight sum: 37411.0

=== 5. missing values + sorting ===
isna count: 2 | fillna(median): [3.0, 3.0, 1.0, 3.0, 5.0]
sorted desc: [5.0, 3.0, 1.0, nan, nan] (NaN goes last)
polars null_count: 2 | fill_null(median): [3.0, 3.0, 1.0, 3.0, 5.0]

=== 6. time index (bike sharing, daily) ===
{Timestamp('2011-01-01 00:00:00'): 985, Timestamp('2011-01-02 00:00:00'): 801, Timestamp('2011-01-03 00:00:00'): 1349}
date range: 2011-01-01 -> 2012-12-31 | rows: 731
monthly sums, first 3: {Timestamp('2011-01-01 00:00:00'): 38189, Timestamp('2011-02-01 00:00:00'): 48215, Timestamp('2011-03-01 00:00:00'): 64045}
rolling-7 NaNs: 6 | value on 2011-01-08: 1341.0
by weekday (0=Monday) median: {0: 4359.0, 1: 4576.5, 2: 4642.5, 3: 4721.0, 4: 4601.5, 5: 4521.0, 6: 4334.0}
polars monthly sums, first 3: [38189, 48215, 64045]
polars rolling-7 nulls: 6
pandas and polars agree on monthly sums: True

=== 7. lazy polars (query plan, runs once) ===
shape: (2, 2)
┌───────┬───────┐
│ label ┆ n     │
│ ---   ┆ ---   │
│ i64   ┆ u32   │
╞═══════╪═══════╡
│ 0     ┆ 10206 │
│ 1     ┆ 9587  │
└───────┴───────┘
```

<div dir="rtl">

چیزهایی که باید از خروجی بگیری:

- هر دو کتابخانه از میان 28602 نظر، 594 نظر منفی بلندتر از 300 کاراکتر پیدا کردند. نتیجه یکی است و فقط سینتکس فرق دارد. pandas با `df[mask]` و ستون‌هایی که با کروشه انتخاب می‌شوند کار می‌کند و polars با `pl.col("x")` و متدهای زنجیره‌ای.
- **`&` و `|` و `~` به‌جای `and` و `or` و `not`، و پرانتز اجباری.** `and` فقط با یک مقدار True/False کار می‌کند، ولی `pdf["label"] == 0` یک ستون کامل True/False است؛ برای همین `and` خطای «The truth value of a Series is ambiguous» می‌دهد (در خروجی بالا می‌بینی). عملگرهای ستونی `&` (و)، `|` (یا) و `~` (نقیض) هستند و در polars هم همین‌طورند. هر مقایسه را باید در پرانتز بگذاری، چون `&` در اولویت از `==` و `>` قوی‌تر است: بدون پرانتز `pdf["label"] == 0 & pdf["n_chars"] > 300` اول `0 & pdf["n_chars"]` را حساب می‌کند و خطا یا نتیجه‌ی غلط می‌دهد. `~` را هم روی کل عبارتِ پرانتزدار بگذار: `~((شرط1) & (شرط2))`.
- **قبل از پنجره‌ی متحرک، داده را بر اساس زمان مرتب کن.** `rolling(7)` در pandas و `rolling_mean(window_size=7)` در polars فقط «هفت ردیف قبلی» را می‌بینند، نه «هفت روز قبلی»؛ اگر ردیف‌ها بر اساس زمان مرتب نباشند، بی‌صدا نتیجه‌ی بی‌معنا می‌دهند. polars در `group_by_dynamic` هم داده‌ی نامرتب را قبول نمی‌کند و خطای «is not sorted» می‌دهد (pandas در `resample` خودش مرتب می‌کند). در اسکریپت قبل از این‌ها `.sort("dteday")` زدیم؛ تو هم داده‌ی خودت را اول با `sort_index()` (pandas) یا `.sort("ستون زمان")` (polars) مرتب کن.
- میانه‌ی طول نظرهای منفی (96 کاراکتر) از نظرهای مثبت (71) بیشتر است. به نظر می‌رسد آدم‌ها وقتی ناراضی‌اند بیشتر می‌نویسند. چنین عددی را که از روی داده می‌سازیم و ممکن است به پیش‌بینی کمک کند «[ویژگی](12-glossary.md#term-feature)» (feature) می‌نامیم. در فصل‌های بعد با آن کار می‌کنیم.
- `import common` ماژول کمکی `code/common.py` است (ساخت کامل آن در [فصل 0b](00b-helpers-and-files.md#common-py)). `common.dataset_file(نام، فایل)` مسیر فایل را در `data/` پیدا می‌کند و اگر نبود دانلود می‌کند. `sys.stdout.reconfigure` هم برای چاپ درست فارسی در ویندوز است. تابع `common.out_dir()` پوشه‌ی `outputs/` (خروجی‌های موقت که در git نیستند) را برمی‌گرداند و اگر نبود می‌سازد.
- `.alias("n")` در polars نام ستون نتیجه را می‌گذارد و `with_columns` ستون‌های تازه را به جدول اضافه می‌کند. `roll7.loc["2011-01-08"]` در pandas یعنی «ردیفی که برچسب ایندکسش این تاریخ است».
- ستون `label_name` با `map(LABELS)` از روی عدد برچسب ساخته شد. `agg(n=("text", "size"), ...)` یعنی «برای هر گروه، تعداد ردیف‌های ستون text را با نام `n` بده». در polars `pl.len()` همان شمارش است و نوع `u32` یعنی عدد صحیح بدون علامت.
- در join، `how="left"` یعنی همه‌ی ردیف‌های جدول چپ می‌مانند و وزن مطابق `label_name` کنارشان می‌آید. مجموع وزن‌ها: فقط برچسب خنثی وزن 2 دارد و بقیه وزن 1، پس `10206 + 9587 + 2 * 8809 = 37411`.
- در بخش گمشده‌ها، میانه‌ی `3، 1، 5` برابر 3 است. برای همین هر دو جای خالی با 3 پر شدند.
- `rolling(7)` در 6 سطر اول `NaN` دارد، چون پنجره هنوز پر نشده است.
- `resample("MS")` در pandas و `group_by_dynamic(every="1mo")` در polars هر دو جمع ماهانه‌ی یکسان تولید کردند (assert در کد این را بررسی می‌کند).
- در polars، `scan_parquet` فقط «برنامه» می‌سازد و `.collect()` آن را اجرا می‌کند. برای فایل‌های بزرگ فقط ستون‌ها و ردیف‌هایی خوانده می‌شوند که لازم‌اند.

#### groupby، join، rolling و resample با جدول‌های کوچک

این چهار عملیات در تمام فصل‌ها تکرار می‌شوند. هرکدام را یک بار روی جدولی که بشود در ذهن دنبالش کرد می‌بینیم (عددها ساختگی‌اند و خروجی‌ها را با pandas اجرا کرده‌ایم).

**groupby: تقسیم، خلاصه، چسباندن.** جدول پنج سفارش:

</div>

```text
id  city    amount
1   Tehran  100
2   Tehran  300
3   Shiraz   50
4   Tehran  200
5   Shiraz  150

df.groupby("city").agg(n=("amount", "size"), median=("amount", "median"), total=("amount", "sum"))

city    n  median  total
Shiraz  2   100     200      <- rows 3, 5:  median(50, 150) = 100
Tehran  3   200     600      <- rows 1, 2, 4: median(100, 200, 300) = 200
```

<div dir="rtl">

pandas ردیف‌ها را بر اساس `city` به گروه‌ها تقسیم می‌کند، هر گروه را با یک تابع به یک عدد خلاصه می‌کند و نتیجه‌ها را در یک جدول می‌چسباند. کاربرد: «میانه‌ی طول نظر برای هر برچسب» در خروجی بالا همین بود (negative 96، positive 71). خطای رایج: `groupby` ستون گروه را به‌صورت ایندکس برمی‌گرداند، نه ستون معمولی؛ اگر ستون معمولی می‌خواهی `reset_index()` بزن.

**join: چسباندن دو جدول.** جدول سفارش‌ها (سمت چپ) و جدول منطقه‌ی هر شهر (سمت راست). شهر Tabriz در جدول سمت راست نیست:

</div>

```text
orders: (id, city) = (1, Tehran) (2, Shiraz) (3, Tabriz) (6, Tehran)
regions: (city, region) = (Tehran, north) (Shiraz, south)

how="left"  : all 4 orders stay.        id 3 gets region = NaN (no match)
how="inner" : only orders with a match. id 3 is dropped, 3 rows remain
```

<div dir="rtl">

با `left` هیچ ردیفی از جدول اصلی گم نمی‌شود و جای خالی `NaN` می‌ماند؛ با `inner` ردیف‌های بدون جفت بی‌صدا حذف می‌شوند. این حذف بی‌صدا یک منبع واقعی باگ است: بعد از هر join تعداد ردیف‌ها را با `len(df)` بررسی کن. خطر وارونه هم هست: اگر کلید در جدول سمت راست تکراری باشد، هر ردیف چپ به تعداد همه‌ی جفت‌هایش کپی می‌شود و جدول بی‌صدا بزرگ‌تر می‌شود. با `validate="many_to_one"` در `merge` این حالت به‌جای رشد بی‌صدا خطا می‌دهد.

</div>

![groupby روی پنج سفارش و join از نوع left و inner روی دو جدول کوچک](figures/ch00a_groupby_join.svg)

<div dir="rtl">

**rolling و resample: پنجره‌ی متحرک و تجمیع زمانی.** `rolling(3).mean()` میانگین هر عنصر و دو عنصر قبلش را می‌دهد. `resample("MS").sum()` ردیف‌های یک ماه را جمع می‌کند:

</div>

```text
x = [10, 20, 30, 40, 50]
x.rolling(3).mean() = [NaN, NaN, 20, 30, 40]     (10+20+30)/3 = 20, (20+30+40)/3 = 30, ...
the first 2 are NaN because the window of 3 is not full yet

daily  : Jan 30 = 5, Jan 31 = 7, Feb 1 = 3, Feb 2 = 4
resample("MS").sum():  Jan = 5 + 7 = 12,  Feb = 3 + 4 = 7
```

<div dir="rtl">

کاربرد: rolling برای صاف کردن نوسان روزانه (در نمودار دوچرخه، میانگین 28 روزه روند را نشان می‌دهد) و resample برای تبدیل داده‌ی روزانه به ماهانه. این دو فقط وقتی کار می‌کنند که ستون تاریخ از نوع تاریخ باشد، نه رشته؛ برای همین `parse_dates` مهم است.

</div>

<details>
<summary dir="rtl">جواب</summary>

<div dir="rtl">

**خودآزمایی:** جدول `orders` دو ردیف دارد (یک سفارش Tehran و یک سفارش Shiraz). جدول `regions` سه ردیف دارد: Tehran دو بار (با دو منطقه‌ی مختلف) و Shiraz یک بار. بعد از `orders.merge(regions, on="city", how="left")` چند ردیف داری؟

**جواب:** سه ردیف. سفارش Tehran با هر دو ردیف Tehran جفت می‌شود (2 ردیف) و سفارش Shiraz با یک ردیف (1 ردیف)، پس `2 + 1 = 3`. اجرای واقعی همین مثال کوچک `2` ردیف را به `3` رساند. برای گرفتن خطا به‌جای رشد بی‌صدا از `validate="many_to_one"` استفاده کن.

</div>

</details>

---

<div dir="rtl">

<a id="matplotlib"></a>

## 5. matplotlib: یک نمودار

<bdi>matplotlib</bdi> کتابخانه‌ی استاندارد نمودار در پایتون است. دو سبک کار دارد: `plt.plot(...)` که سریع است، و `fig, ax = plt.subplots()` که شیءگراست و برای کد جدی‌تر مناسب‌تر. ما همیشه نمودار را در فایل ذخیره می‌کنیم. با `matplotlib.use("Agg")` به پنجره‌ی گرافیکی نیاز نداریم، پس روی سرور هم کار می‌کند.

</div>

```python
"""Chapter 00a, part D: matplotlib. Saves the PNG to figures/ (headless, no window).
Run:  uv run python code/ch00a_d_plot.py
"""
import matplotlib

matplotlib.use("Agg")  # file backend: works on servers/CI with no display
import matplotlib.pyplot as plt
import pandas as pd

import common

bike = pd.read_csv(common.dataset_file("bike-sharing", "day.csv"), parse_dates=["dteday"]).set_index("dteday")["cnt"]

fig, axes = plt.subplots(1, 2, figsize=(11, 3.6))
axes[0].plot(bike.index, bike.values, lw=0.6, color="#6b7280", alpha=0.7, label="daily")
axes[0].plot(bike.index, bike.rolling(28).mean(), lw=2, color="#0f766e", label="28-day mean")
axes[0].set_title("Daily bike rentals")
axes[0].set_ylabel("rentals / day")
axes[0].tick_params(axis="x", rotation=25)
axes[0].legend()
by_day = bike.groupby(bike.index.day_of_week).median()
by_day.index = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
by_day.plot.bar(ax=axes[1], color="#0f766e", rot=0)
axes[1].set_xlabel("weekday")
axes[1].set_ylabel("median rentals / day")
axes[1].set_title("Median by weekday")
fig.tight_layout()
fig_dir = common.ROOT / "figures"  # tracked folder, so the chapter image also shows on the web
fig_dir.mkdir(exist_ok=True)
path = fig_dir / "ch00a_bike.png"
fig.savefig(path, dpi=110)
print("saved:", path.name, "| bytes > 10000:", path.stat().st_size > 10_000)
```

```bash
uv run python code/ch00a_d_plot.py
```

```text
saved: ch00a_bike.png | bytes > 10000: True
```

<div dir="rtl">

در کد، `plt.subplots(1, 2, figsize=(11, 3.6))` یک تصویر با یک ردیف و دو نمودار می‌سازد (`axes[0]` و `axes[1]`). اندازه‌ی تصویر `11x3.6` اینچ است. بقیه‌ی پارامترها:

- `lw` ضخامت خط است.
- `rolling(28).mean()` میانگین متحرک 28 روزه است.
- `dpi` وضوح تصویر است.

اسکریپت فایل `figures/ch00a_bike.png` را می‌سازد. پوشه‌ی `figures/` داخل git است (برخلاف `outputs/`)، پس همین تصویر در صفحه‌ی آنلاین هم دیده می‌شود:

</div>

![سمت چپ: کرایه‌ی روزانه‌ی دوچرخه و میانگین 28 روزه. سمت راست: میانه‌ی کرایه به تفکیک روز هفته](figures/ch00a_bike.png)

<div dir="rtl">

توجه کن که نمودار «میانه به تفکیک روز هفته» تقریباً صاف است. میانه‌ها بین 4334 و 4721 هستند. یعنی در این داده‌ی روزانه، که مجموع کرایه‌های کاربران ثبت‌نام‌شده و ثبت‌نام‌نشده است، الگوی هفتگی از رشد سالانه ضعیف‌تر است. این را در [فصل 5](05-forecasting.md) دقیق‌تر می‌بینی.

</div>

---

<div dir="rtl">

<a id="sec-6"></a>

## 6. اشتباه‌های رایج

- **حلقه روی ردیف‌های DataFrame** (`for i, row in df.iterrows()`) برای کارهایی که می‌شود برداری انجامشان داد، کند و بی‌دلیل است. تقریباً همیشه راه برداری وجود دارد و صدها برابر سریع‌تر است.
- **فراموش کردن `parse_dates`** هنگام خواندن [CSV](12-glossary.md#term-csv). در این حالت ستون تاریخ فقط رشته است و `resample` کار نمی‌کند.
- **بی‌توجهی به NaN.** `NaN` با هیچ مقداری، حتی با خودش، برابر نیست (`NaN != NaN`)، میانگین را `NaN` می‌کند و در مرتب‌سازی به انتهای فهرست می‌رود. پیش از محاسبه همیشه `isna().sum()` را نگاه کن.
- **تغییر ناخواسته‌ی داده‌ی اصلی.** در pandas `3.x` با Copy-on-Write این خطر کمتر شده است، اما `df["x"] = ...` خود همان `df` را تغییر می‌دهد (این عمدی است) و هر جای دیگری از برنامه که از همان `df` استفاده کند، ستون جدید را می‌بیند. اگر نسخه‌ی دست‌نخورده لازم داری، پیش از تغییر `.copy()` بگیر.
- **اشتباه گرفتن شماره‌ی روز هفته.** در pandas مقدار `0` یعنی دوشنبه، ولی در polars متد `weekday()` از `1` شروع می‌شود (دوشنبه). هر بار مستندات را بررسی کن.
- **انتساب زنجیره‌ای (chained assignment).** `df[df["x"] > 1]["y"] = 9` اول یک زیرمجموعه می‌سازد و بعد روی همان زیرمجموعه می‌نویسد، پس `df` اصلی عوض نمی‌شود (فرض کن ستون‌های `x` و `y` دارد). در pandas `3.1.2` این کار هشدار می‌دهد و `y` همچنان `[0, 0, 0]` می‌ماند. شکل درست یک مرحله‌ای است: `df.loc[df["x"] > 1, "y"] = 9`.
- **عدد تصادفی بدون seed.** نتیجه‌ی هر اجرا فرق می‌کند و نمی‌توانی باگ را دوباره بازتولید کنی.
- **encoding در ویندوز.** برای نمایش درست متن فارسی در کنسول، `PYTHONUTF8=1` را تنظیم کن یا از `sys.stdout.reconfigure(encoding="utf-8")` استفاده کن ([فصل 0](00-setup.md)).

</div>

---

<div dir="rtl">

<a id="sec-7"></a>

## 7. تمرین‌ها

اول خودت سعی کن، بعد راه‌حل را باز کن. کد جواب‌ها در `code/ch00a_e_exercises.py` است و همه اجرا شده‌اند (`uv run python code/ch00a_e_exercises.py`).

</div>

<div dir="rtl">

**تمرین 1.** در داده‌ی Bike Sharing، در چند روز مقدار `cnt` (تعداد کرایه‌ی آن روز) از [صدک](12-glossary.md#term-percentile) نود بیشتر است؟ صدک نود مقداری است که 90٪ داده‌ها از آن کوچک‌ترند. با numpy، pandas و polars حساب کن و ببین جواب‌ها یکی‌اند.

</div>

<details>
<summary dir="rtl">راه‌حل</summary>

<div dir="rtl">

هر سه روش `np.quantile(x, 0.9)` و `Series.quantile(0.9)` و `pl.col("cnt").quantile(0.9)` [آستانه](12-glossary.md#term-threshold)‌ی `7290.0` را می‌دهند. تعداد روزهای بالاتر از آن در هر سه `73` است، از 731 روز. دلیلش این است که ده درصد 731 حدود 73 است:

</div>

```text
731 * 0.1 = 73.1
```

</details>

<div dir="rtl">

**تمرین 2.** نظرها (فقط مثبت و منفی) را بر اساس طول به چهار گروه هم‌اندازه تقسیم کن. به هر گروه یک [quartile](12-glossary.md#term-quartile) می‌گویند و تابعش `pd.qcut` است. سهم نظرهای مثبت در هر گروه چقدر است؟

</div>

<details>
<summary dir="rtl">راه‌حل</summary>

<div dir="rtl">

سهم مثبت‌ها در کوتاه‌ترین گروه `0.585`، در گروه دوم `0.511`، در گروه سوم `0.421` و در بلندترین گروه `0.418` است. یعنی هرچه نظر بلندتر باشد، احتمال منفی‌بودنش بیشتر است (از گروه سوم به چهارم تقریباً ثابت می‌ماند). این همان مشاهده‌ی بالا درباره‌ی میانه‌ی طول را تأیید می‌کند.

</div>

</details>

<div dir="rtl">

**تمرین 3.** با polars حساب کن چند درصد نظرها در هر برچسب شامل [نیم‌فاصله](12-glossary.md#term-zwnj) هستند (راهنما: `pl.col("text").str.contains("\u200c")` برای هر نظر True یا False می‌دهد و میانگین ستون True/False همان سهم است؛ با `group_by("label")` و `.agg(...)` برای هر برچسب جدا بگیر). نیم‌فاصله یا ZWNJ نویسه‌ای نامرئی با کد `U+200C` است، مثل میان «می» و «شود» در «می‌شود». چرا این برای متن فارسی مهم است؟

</div>

<details>
<summary dir="rtl">راه‌حل</summary>

<div dir="rtl">

سهم نظرهای دارای نیم‌فاصله در برچسب منفی `0.12` (یعنی 12٪)، در مثبت `0.107` و در خنثی `0.059` است. نیم‌فاصله در حدود ده درصد نظرها دیده می‌شود. اگر متن را یکدست (نرمال) نکنی، «می‌شود» و «می شود» (با فاصله) دو کلمه‌ی متفاوت حساب می‌شوند. به همین دلیل در [فصل 2](02-text-classification.md) [نرمال‌سازی](12-glossary.md#term-normalization) فارسی داریم.

</div>

</details>

---

<div dir="rtl">

> **قدم بعد:** حالا ابزارهای پایتون (`numpy`، `pandas` و `matplotlib`) دستت آمده است. اگر هنوز نخوانده‌ای، بخش‌های 1 تا 3 [فصل 0b](00b-helpers-and-files.md) توضیح می‌دهد `common.py` چطور ساخته شده. بعد در [فصل 1: آمار و مبانی ML از صفر](01-stats-ml-fundamentals.md) با همین ابزارها، آمار، احتمال، `split` و معیارهای ارزیابی را از پایه و با مثال واقعی یاد می‌گیری.

<a id="sec-8"></a>

## منابع

- uv، اسکریپت‌ها و پروژه‌ها: <https://docs.astral.sh/uv/guides/scripts/>، <https://docs.astral.sh/uv/guides/projects/>
- مستندات پایتون، ساختار داده‌ها: <https://docs.python.org/3/tutorial/datastructures.html>
- مستندات پایتون، `dataclasses`: <https://docs.python.org/3/library/dataclasses.html>
- numpy، broadcasting: <https://numpy.org/doc/stable/user/basics.broadcasting.html>
- numpy، `Generator` (تولید تصادفی با seed): <https://numpy.org/doc/stable/reference/random/generator.html>
- pandas، راهنمای 10 دقیقه‌ای: <https://pandas.pydata.org/docs/user_guide/10min.html>
- pandas، groupby: <https://pandas.pydata.org/docs/user_guide/groupby.html>
- pandas، سری زمانی: <https://pandas.pydata.org/docs/user_guide/timeseries.html>
- pandas، Copy-on-Write: <https://pandas.pydata.org/docs/user_guide/copy_on_write.html>
- polars، شروع: <https://docs.pola.rs/user-guide/getting-started/>
- polars، `group_by_dynamic`: <https://docs.pola.rs/api/python/stable/reference/dataframe/api/polars.DataFrame.group_by_dynamic.html>
- matplotlib، quick start: <https://matplotlib.org/stable/users/explain/quick_start.html>
- matplotlib، backends (`Agg`): <https://matplotlib.org/stable/users/explain/figure/backends.html>
- UCI Bike Sharing: <https://archive.ics.uci.edu/dataset/275/bike+sharing+dataset>
- نظرهای دیجی‌کالا/اسنپ‌فود: <https://huggingface.co/datasets/hezarai/sentiment-dksf>

</div>

<!-- nav-footer -->
---

<div dir="rtl">

قبلی: [فصل 0: راه‌اندازی و ذهنیت «مدل سبک»](00-setup.md) · [فهرست دوره](README.md) · بعدی: [فصل 0b: راهنمای کامل توابع کمکی و فایل‌های مشترک پروژه](00b-helpers-and-files.md)

<sub>[یادستان](https://yaadestan.com) — <bdi>https://yaadestan.com</bdi></sub>

</div>
<!-- /nav-footer -->

import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
from nbkit import build, md, code, COLAB

NEXT = f"{COLAB}/03-dataframes-and-plots.ipynb"

cells = [
md("""
### قدم ۱: notebook یا اسکریپت؟
- notebook برای کشف و توضیح؛ اسکریپت برای چیزی که تکرار و تست می‌شود.
- این دوره هر دو را دارد: اسکریپت‌های `code/` و notebookهای این سری.
"""),
md("""
### قدم ۲: list، dict و set
- معادل‌ها: `list` = Array، `dict` = Object/Map، `set` = Set.
- comprehension همان `filter().map()` است.
"""),
code("""
prices = [120, 80, 300, 45]
by_name = {"tea": 80, "coffee": 120}
unique = {1, 2, 2, 3}
print(prices, by_name, unique)

cheap_doubled = [p * 2 for p in prices if p < 100]   # arr.filter(...).map(...)
print("cheap_doubled:", cheap_doubled)
name_len = {k: len(k) for k in by_name}              # dict comprehension
print("name_len:", name_len)
"""),
md("""
### قدم ۳: f-string، None و slicing
- f-string = template literal، با فرمت عدد (`.2f`، `.1%`).
- `dict.get()` به‌جای `obj?.key`.
- ایندکس منفی و slice.
"""),
code("""
n, ratio = 3, 0.8765
print(f"n={n} ratio={ratio:.2f} pct={ratio:.1%}")

print("missing key ->", by_name.get("juice"), "| with default ->", by_name.get("juice", 0))
print("first two:", prices[:2], "| last:", prices[-1], "| reversed:", prices[::-1])
"""),
md("""
### قدم ۴: unpacking و dataclass
- unpacking = destructuring.
- `dataclass` شبیه interface با constructor است؛ برابری بر اساس مقدار.
- type hintها در runtime چک نمی‌شوند.
"""),
code("""
from dataclasses import dataclass

lo, hi = min(prices), max(prices)
(first, *rest) = prices
print("lo, hi:", lo, hi, "| first, rest:", first, rest)

@dataclass
class Review:                       # <-> interface/type with a constructor
    text: str
    label: int | None = None        # `int | None` <-> number | null

r = Review("عالی بود", 1)
print(r, "| equality is by value:", r == Review("عالی بود", 1))
"""),
md("""
### قدم ۵: تله‌های پایتون
- لیست خالی falsy است (برخلاف JS).
- `0.1 + 0.2 != 0.3` مثل JS؛ با `math.isclose` یا `round` مقایسه کن.
- `{}` دیکشنری خالی است (set خالی: `set()`)؛ `list.sort()` مقدار `None` برمی‌گرداند؛ تاپل یک‌عنصری `(8,)` ویرگول می‌خواهد.
- `Path("a") / "b"` مسیر می‌چسباند؛ `assert` خطا می‌اندازد (برخلاف `console.assert`).
- `//` تقسیم صحیح به سمت پایین، `**` توان؛ عدد صحیح overflow نمی‌کند.
- آرگومان پیش‌فرض mutable بین فراخوانی‌ها مشترک است!
"""),
code("""
print("bool([]) =", bool([]), "| bool([0]) =", bool([0]))
print("0.1+0.2 == 0.3 ->", 0.1 + 0.2 == 0.3)
import math
from pathlib import Path
print("isclose:", math.isclose(0.1 + 0.2, 0.3), "| round:", round(0.1 + 0.2, 2) == 0.3)
nums = [3, 1, 2]
print("type({}):", type({}).__name__, "| nums.sort() returns:", nums.sort(), "| nums now:", nums)
print("type((8,)):", type((8,)).__name__, "| type((8)):", type((8)).__name__)
print("Path('data') / 'day.csv' ->", (Path("data") / "day.csv").as_posix())
try:
    assert 1 + 1 == 3, "arithmetic broke"
except AssertionError as err:
    print("assert raised AssertionError:", err)
print("7 // 2 =", 7 // 2, "| -7 // 2 =", -7 // 2, "| 2 ** 100 =", 2**100)

def bad(x, acc=[]):   # the same list is shared between calls!
    acc.append(x)
    return acc

print("bad(1):", bad(1), "| bad(2):", bad(2))
"""),
md("""
### 🎯 خودت امتحان کن
- `bad` را طوری درست کن که `bad(2)` فقط `[2]` برگرداند (راهنما: `acc=None`).
"""),
code("""
# TODO: fix the mutable default argument
def good(x, acc=None):
    pass
"""),
md("""
### قدم ۶: numpy، آرایه و محاسبه‌ی برداری
- آرایه با dtype و shape؛ عملیات روی کل عناصر بدون حلقه.
- generator تصادفی مدرن با seed ثابت.
"""),
code("""
import numpy as np
rng = np.random.default_rng(42)   # modern seeded generator

a = np.array([3, 1, 4, 1, 5, 9, 2, 6])
print("a:", a, "| dtype:", a.dtype, "| shape:", a.shape)
print("mean/median/std:", a.mean(), np.median(a), round(a.std(), 3))
print("a * 2:", a * 2, "(applies to every element, no loop)")
"""),
md("""
### قدم ۷: vectorization در برابر حلقه
- همان محاسبه با حلقه‌ی پایتون و با numpy.
- ببین: نتیجه یکی است، سرعت خیلی فرق دارد (روی هر ماشین متفاوت).
"""),
code("""
import time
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
"""),
md("""
### قدم ۸: mask بولی
- `temps > 20` یک آرایه‌ی True/False می‌دهد؛ با آن فیلتر می‌کنیم.
- `np.where` برای جایگزینی شرطی (مثلاً کلیپ کردن outlier).
"""),
code("""
temps = np.array([12.5, 31.0, 18.2, 40.1, 25.0])
mask = temps > 20
print("mask:", mask, "| selected:", temps[mask], "| count:", mask.sum())
temps_fixed = np.where(temps > 35, 35.0, temps)   # clip outliers
print("clipped at 35:", temps_fixed)
"""),
md("""
### قدم ۹: broadcasting و axis
- shape `(3,1)` با `(1,4)` به `(3,4)` تبدیل می‌شود.
- `axis=0` ردیف‌ها را جمع می‌کند (هر ستون)، `axis=1` ستون‌ها را (هر ردیف).
"""),
code("""
rows = np.array([[1], [2], [3]])
cols = np.array([[10, 20, 30, 40]])
print("broadcast (3,1)+(1,4):\\n", rows + cols)

m2 = np.array([[1, 2], [3, 4]])
print("axis=0 sums:", m2.sum(axis=0), "| axis=1 sums:", m2.sum(axis=1))
"""),
md("""
### قدم ۱۰: کاربرد واقعی، استانداردسازی ستون‌ها
- با یک عبارت، همه‌ی ستون‌ها میانگین ۰ و انحراف معیار ۱ می‌شوند.
- ببین: میانگین‌ها و std بعد از تبدیل.
"""),
code("""
m = rng.normal(loc=[0, 100, 5], scale=[1, 20, 0.5], size=(1000, 3))
z = (m - m.mean(axis=0)) / m.std(axis=0)   # (1000,3) - (3,) broadcasts over rows
print("column means after:", z.mean(axis=0).round(6), "| stds:", z.std(axis=0).round(6))
"""),
md("""
### قدم ۱۱: NaN مسری است
- یک NaN کل میانگین را NaN می‌کند؛ از توابع nan-aware استفاده کن.
"""),
code("""
w = np.array([1.0, np.nan, 3.0])
print("mean:", w.mean(), "| nanmean:", np.nanmean(w))
"""),
md("""
### قدم ۱۲: چند تله‌ی دیگر در numpy
- میانگین آرایه‌ی بولی نسبت است (`True` = 1).
- `ddof`: numpy به‌طور پیش‌فرض بر `n` تقسیم می‌کند (`ddof=0`)، pandas و polars بر `n - 1`.
- sklearn ماتریس دوبعدی می‌خواهد: `v[:, None]` شکل `(3,)` را `(3, 1)` می‌کند.
- `np.arange` عدد پایان را شامل نمی‌شود؛ برای اعشاری، پایان را کمی بعد از آخرین مقدار بگذار (و آخرین مقدار را با `==` مقایسه نکن).
"""),
code("""
print("share of temps above 20:", np.mean(temps > 20))
small = np.array([2.0, 4.0, 6.0])
print("std ddof=0:", round(small.std(), 3), "| ddof=1:", round(small.std(ddof=1), 3))
v = np.array([1.0, 2.0, 3.0])
print("shape before/after [:, None]:", v.shape, v[:, None].shape)
grid = np.arange(0.30, 0.801, 0.05)
print("stop=0.80:", len(np.arange(0.30, 0.80, 0.05)), "values | stop=0.801:", len(grid), "values, raw last:", grid[-1], "| == 0.8:", grid[-1] == 0.8)
"""),
md("""
### 🎯 خودت امتحان کن
- آرایه‌ی `x` (یک میلیون عدد نرمال) را بگیر و بگو چند درصد مقدارها بزرگ‌تر از ۱ هستند؛ بدون حلقه.
"""),
code("""
# TODO: share of x greater than 1, using a boolean mask
# share = ...
# print(share)
"""),
md(f"""
### جمع‌بندی
- پایتون شبیه TypeScript است، با چند تله: mutable default، falsy بودن لیست خالی، `//`.
- numpy یعنی حلقه نزن: vectorization، mask و broadcasting.
- قسمت بعد: [DataFrame و نمودار]({NEXT})
"""),
]

build("notebooks/02-python-numpy.ipynb", number="2", title="پایتون برای برنامه‌نویس TypeScript و numpy",
      chapter="فصل 0a، بخش‌های ۱ تا ۳|00a-python-for-data.html",
      goals=["معادل‌های پایتون برای مفاهیم TypeScript و تله‌های رایج", "آرایه‌های numpy، vectorization و mask", "broadcasting، axis و NaN"],
      packages=[], datasets=[], cells=cells)

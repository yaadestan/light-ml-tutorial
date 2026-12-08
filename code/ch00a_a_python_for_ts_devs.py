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

import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
from nbkit import build, md, code

cells = [
md("""
### یادداشت داده
- بخش اول روی نظرهای اسنپ‌فود است. اولین اجرا روی Colab حدود **۰٫۵ گیگابایت** دانلود می‌کند و یک cache می‌سازد (چند دقیقه).
- بخش دوم Online Retail II است (۴۵ مگابایت؛ اولین اجرا فایل Excel را می‌خواند).
"""),
md("""
### قدم 1: بارگذاری و پاک‌سازی (اسنپ‌فود)
- هر نظر را نماینده‌ی یک سفارش می‌گیریم؛ شناسه‌ی مشتری از قبل **هش** شده است (حریم خصوصی).
- ردیف‌های بدون تاریخ یا بدون مشتری حذف می‌شوند.
"""),
code("""
import numpy as np
import pandas as pd
import snapp_common

TOL_DAYS = 7              # one yardstick for all methods: |predicted gap - real gap| <= 7 days
MIN_PAST_GAPS = 3
DEV_START = pd.Timestamp("2023-04-01")   # dev period picks the gate threshold
TEST_START = pd.Timestamp("2024-04-01")  # final exam

raw = snapp_common.load_reviews()
print(f"reviews: {len(raw):,}   range: {raw.created.min().date()} .. {raw.created.max().date()}")
print("no timestamp:", raw.created.isna().sum(), "  no customer id:", (raw.cust == 0).sum())
df = raw[raw.created.notna() & (raw.cust != 0)].copy()
df["day"] = df.created.dt.normalize()
"""),
md("""
### قدم 2: رویداد = (مشتری، رستوران، روز)
- دو نظر در یک روز برای یک جفت = یک رویداد (فاصله‌ی صفر میانه را خراب می‌کند).
- ببین چند جفت اصلاً تاریخچه‌ی کافی دارند.
"""),
code("""
before = len(df)
events = df.drop_duplicates(["cust", "vendor", "day"])[["cust", "vendor", "day"]].sort_values("day")
print(f"same-day duplicates collapsed: {before - len(events):,}")
per_pair = events.groupby(["cust", "vendor"]).size()
print(per_pair.clip(upper=6).value_counts().sort_index().rename({6: "6+"}).rename_axis("review days").to_frame("pairs"))
print(f"usable pairs (>= {MIN_PAST_GAPS + 2} days): {(per_pair >= MIN_PAST_GAPS + 2).sum():,}")
"""),
md("""
### قدم 3: walk-forward روی همه‌ی جفت‌ها
- هر فاصله فقط از فاصله‌های قبلی همان جفت پیش‌بینی می‌شود.
- سه دوره: history (تا ۲۰۲۳-۰۴)، dev (انتخاب آستانه)، test (امتحان نهایی).
- ممکن است چند دقیقه طول بکشد.
"""),
code("""
from ch06_walkforward import walk_forward

wf = walk_forward(events, ["cust", "vendor"], MIN_PAST_GAPS)
dev = wf[(wf.target_day >= DEV_START) & (wf.target_day < TEST_START)]
test = wf[wf.target_day >= TEST_START]
history = wf[wf.target_day < DEV_START]
print(f"predictions: history={len(history):,}  dev={len(dev):,}  test={len(test):,}")
wf.head()
"""),
md("""
### قدم 4: سه روش، یک خط‌کش
- مقایسه: میانه‌ی جهانی گذشته، فاصله‌ی قبلی، میانه‌ی همان جفت.
- معیار: میانه‌ی خطای مطلق و نرخ برخورد در ±۷ روز.
- ببین روش «جفت» چقدر از بقیه بهتر (یا نه) است.
"""),
code("""
global_gap = float(history.gap.median())
print(f"global median gap in the past: {global_gap:.0f} days")

def score(frame, pred):
    err = (frame.gap - pred).abs()
    return float(err.median()), float((err <= TOL_DAYS).mean())

rows = []
for name, pred in [("global median gap", global_gap), ("previous gap", test.prev_gap), ("pair median gap", test.pair_median)]:
    med_err, hit = score(test, pred)
    rows.append({"method": name, "median |error| (days)": round(med_err, 1), "hit rate (+-7d)": round(hit, 3)})
pd.DataFrame(rows)
"""),
md("""
### قدم 5: آیا امتیاز نظم (`share`) سیگنال واقعی دارد؟
- جفت‌ها را بر اساس سهم فاصله‌های «سر وقت» دسته‌بندی می‌کنیم.
- انتظار: هرچه `share` بالاتر، نرخ برخورد بالاتر از میانه‌ی جهانی.
"""),
code("""
bins = pd.cut(test.share, [-0.01, 0.2, 0.4, 0.6, 0.8, 1.0])
rows = []
for interval, sub in test.groupby(bins, observed=True):
    rows.append({"share": str(interval), "n": len(sub),
                 "median |error|": round(score(sub, sub.pair_median)[0], 1),
                 "hit (pair median)": round(score(sub, sub.pair_median)[1], 3),
                 "hit (global gap)": round(score(sub, global_gap)[1], 3)})
pd.DataFrame(rows)
"""),
md("""
### قدم 6: آستانه‌ی دروازه را روی dev انتخاب کن، یک بار روی test ببین
- قانون: کوچک‌ترین `share` با نرخ برخورد ≥ ۰٫۵ و حداقل ۲۰۰ نمونه.
- test فقط یک بار دیده می‌شود، وگرنه امتحان نهایی نیست.
"""),
code("""
target_hit = 0.5
chosen = None
for thr in np.arange(0.3, 1.001, 0.05):
    sub = dev[dev.share >= thr]
    if len(sub) >= 200 and score(sub, sub.pair_median)[1] >= target_hit:
        chosen = round(float(thr), 2)
        break
print("threshold chosen on dev:", chosen)
if chosen is not None:
    d_sub, t_sub = dev[dev.share >= chosen], test[test.share >= chosen]
    t_rej = test[test.share < chosen]
    print(f"dev : accepted {len(d_sub) / len(dev):.1%}  hit rate {score(d_sub, d_sub.pair_median)[1]:.3f}")
    print(f"test: accepted {len(t_sub) / len(test):.1%}  hit rate {score(t_sub, t_sub.pair_median)[1]:.3f}  "
          f"median |error| {score(t_sub, t_sub.pair_median)[0]:.1f} days")
    print(f"test, rejected: hit rate {score(t_rej, t_rej.pair_median)[1]:.3f}")
"""),
md("""
### قدم 7: داده‌ی دوم، خرید تکراری (Online Retail II)
- سؤال برعکس: «در تاریخی که آشکارساز گفته، مشتری واقعاً دوباره خرید کرد؟»
- ایستادن در `2011-06-30` و نگاه فقط به گذشته؛ ۶۰ روز بعد را امتحان می‌کنیم.
"""),
code("""
import polars as pl
from datetime import date, timedelta
from common import dataset_dir

FOLDER = dataset_dir("online-retail-ii")
CACHE = FOLDER / "events_clean.csv"
CUTOFF = pd.Timestamp("2011-06-30")   # we "stand" here and look only at the past
HORIZON_DAYS = 60
EVAL_TOL = 7

def load_events():
    # One row per (customer, product, day). The first run parses a 45 MB Excel file (2-3 minutes).
    if CACHE.exists():
        return pd.read_csv(CACHE, parse_dates=["day"])
    sheets = pd.read_excel(FOLDER / "online_retail_II.xlsx", sheet_name=None, engine="openpyxl",
                           dtype={"Invoice": str, "StockCode": str})
    d = pd.concat(sheets.values(), ignore_index=True).dropna(subset=["Customer ID"])
    d = d[~d["Invoice"].str.startswith("C")]                  # cancellations / returns
    d = d[(d["Quantity"] > 0) & (d["Price"] > 0)]
    d = d[d["StockCode"].str.match(r"^\\d{5}")]               # real products only
    d["customer"] = d["Customer ID"].astype(int)
    d["day"] = d["InvoiceDate"].dt.normalize()
    ev = (d.groupby(["customer", "StockCode", "day"], as_index=False)["Quantity"].sum()
            .rename(columns={"StockCode": "product", "Quantity": "qty"}))
    ev.to_csv(CACHE, index=False)
    return ev

retail = load_events()
print(f"events: {len(retail):,}  customers: {retail.customer.nunique():,}  products: {retail['product'].nunique():,}")
print("date range:", retail.day.min().date(), "..", retail.day.max().date())
"""),
md("""
### قدم 8: یک نگاه کوتاه به polars
- همان «فاصله بین خریدها» را با polars هم حساب می‌کنیم؛ باید دقیقاً همان جمع را بدهد.
"""),
code("""
pl_gaps = (pl.from_pandas(retail).sort(["customer", "product", "day"])
           .with_columns(pl.col("day").diff().over(["customer", "product"]).dt.total_days().alias("gap"))
           .drop_nulls("gap")["gap"].sum())
pd_gaps = retail.sort_values(["customer", "product", "day"]).groupby(["customer", "product"])["day"].diff().dt.days.dropna().sum()
print(f"sum of all gaps: polars={pl_gaps:.0f} pandas={pd_gaps:.0f} equal={int(pl_gaps) == int(pd_gaps)}")
"""),
md("""
### قدم 9: آشکارساز روی گذشته
- برای هر جفت (مشتری، کالا) با حداقل ۵ روز خرید، `cadence_stats` را حساب می‌کنیم.
- `has_cadence` یعنی `share >= 0.6`؛ پیش‌بینی تاریخ برای همه یکی است (فقط دروازه فرق دارد).
- چند دقیقه طول می‌کشد.
"""),
code("""
from ch06_cadence import cadence_stats

past = retail[retail.day <= CUTOFF]
future = retail[retail.day > CUTOFF]
first_after = future.groupby(["customer", "product"])["day"].min()
qty_after = future.sort_values("day").groupby(["customer", "product"])["qty"].first()

rows = []
for (cust, prod), g in past.groupby(["customer", "product"]):
    days = [d.date() for d in g["day"]]
    c = cadence_stats(days)          # None if < 5 events or median gap < 5 days
    if c is None:
        continue
    rows.append({"customer": cust, "product": prod, "n_events": c.n_events,
                 "has_cadence": c.share_on_time >= 0.6, "label": c.label, "period": c.period_days,
                 "share": c.share_on_time, "pred_date": pd.Timestamp(c.next_date(max(days)))})
pairs = pd.DataFrame(rows)
print(f"pairs with >= 5 purchase days: {len(pairs):,}")
print(f"accepted as recurring: {pairs.has_cadence.sum():,} ({pairs.has_cadence.mean():.1%})")
print("labels:", pairs[pairs.has_cadence].label.value_counts().head(6).to_dict())
"""),
md("""
### قدم 10: نمره دادن روی افق ۶۰ روزه
- فقط جفت‌هایی که تاریخ پیش‌بینی‌شان در ۶۰ روز بعد از cutoff می‌افتد.
- «برخورد» = خرید واقعی در ±۷ روز از تاریخ پیش‌بینی.
- سه گروه را مقایسه کن: همه، پذیرفته‌شده، ردشده. **نتیجه‌ی منفی هم نتیجه است.**
"""),
code("""
end = CUTOFF + timedelta(days=HORIZON_DAYS)
scored = pairs[pairs.pred_date.between(CUTOFF + timedelta(days=1), end)].copy()
key = list(zip(scored["customer"], scored["product"]))
scored["actual_date"] = [first_after.get(k, pd.NaT) for k in key]
scored["err_days"] = (scored.actual_date - scored.pred_date).dt.days
scored["hit"] = scored.err_days.abs() <= EVAL_TOL    # no purchase yet -> NaN -> False

print(f"scored pairs: {len(scored):,}")
pd.DataFrame([{"group": name, "n": len(sub), "hit rate (+-7d)": round(sub.hit.mean(), 3),
               "bought at all": round(sub.actual_date.notna().mean(), 3)}
              for name, sub in [("ungated: every pair", scored),
                                ("gated: detector said recurring", scored[scored.has_cadence]),
                                ("rejected by the detector", scored[~scored.has_cadence])]])
"""),
code("""
# Does the detector's evidence (share of on-time gaps) track the hit rate?
scored.groupby(pd.cut(scored.share, [-0.01, 0.2, 0.4, 0.6, 0.8, 1.0]), observed=True).agg(n=("hit", "size"), hit_rate=("hit", "mean")).round(3)
"""),
md("""
### 🎯 خودت امتحان کن
- تمرین ۴ فصل: حداقل تاریخچه را (`min_past_gaps` = ۲، ۳، ۵) عوض کن.
- روی داده‌ی اسنپ‌فود نرخ برخورد و سهم پذیرفته‌شده‌ها را با دروازه‌ی `share >= 0.7` ببین.
- (هر اجرای `walk_forward` چند دقیقه طول می‌کشد؛ اول با یک مقدار امتحان کن.)
"""),
code("""
GATE = 0.7
for min_past in (3,):                  # TODO: try (2, 3, 5)
    wf2 = walk_forward(events, ["cust", "vendor"], min_past)
    t2 = wf2[wf2.target_day >= TEST_START]
    hit = ((t2.gap - t2.pair_median).abs() <= TOL_DAYS)
    # TODO: compute the same hit rate only on t2[t2.share >= GATE] and the share of accepted rows
    print(f"min past gaps={min_past}: test predictions={len(t2):,}  hit rate={hit.mean():.3f}")
"""),
md("""
### جمع‌بندی
- روی اسنپ‌فود، آمار هر جفت از میانه‌ی جهانی بهتر است و `share` سیگنال واقعی دارد؛ آستانه را روی dev انتخاب کردیم و یک بار روی test دیدیم.
- روی Online Retail، دروازه‌ی آشکارساز برای پیش‌بینی تاریخ **کمک چندانی نکرد**؛ یک نتیجه‌ی منفی صادقانه.
- همیشه با یک خط‌کش ثابت (±۷ روز) و ارزیابی روی دوره‌ی نگه‌داشته‌شده بسنج.

قسمت بعد: [پیشنهاد سقف با quantile](https://colab.research.google.com/github/yaadestan/light-ml-tutorial/blob/main/notebooks/23-quantile-suggestions.ipynb)
"""),
]
build("notebooks/22-cadence-on-real-data.ipynb", number="22", title="رفتار تکرارشونده روی داده‌ی واقعی",
      chapter="فصل ۶، داده‌ی واقعی ۱ و ۲|06-recurring-events.html#sec-4;فصل ۶، داده‌ی دوم|06-recurring-events.html#sec-5",
      goals=["walk-forward روی نظرهای تکراری اسنپ‌فود", "انتخاب آستانه‌ی دروازه روی dev و امتحان نهایی روی test",
             "خرید تکراری در Online Retail II و یک نتیجه‌ی منفی صادقانه"],
      packages=[], datasets=["snappfood-comments", "online-retail-ii"], cells=cells)

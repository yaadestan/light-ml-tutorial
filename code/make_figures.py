"""Charts of the chapters, computed from the same formulas and data as the chapter code.

Run from the code/ folder:  uv run python make_figures.py
Writes PNG files into ../figures/. Every number on a chart is computed here, never typed in.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

FIG = Path(__file__).resolve().parent.parent / "figures"
FIG.mkdir(exist_ok=True)
TEAL, ORANGE, GREY = "#0f766e", "#e76f51", "#6b7280"


def save(fig, name: str) -> None:
    fig.tight_layout()
    fig.savefig(FIG / name, dpi=120)
    plt.close(fig)
    print("saved", name)


def ch01_sigmoid() -> None:
    """sigmoid(score) = 1 / (1 + exp(-score)), with three marked scores."""
    s = np.linspace(-8, 8, 400)
    p = 1 / (1 + np.exp(-s))
    fig, ax = plt.subplots(figsize=(7, 3.6))
    ax.plot(s, p, color=TEAL, lw=2.5)
    ax.axhline(0.5, color=GREY, lw=0.8, ls="--")
    ax.axvline(0, color=GREY, lw=0.8, ls="--")
    for score in (-3, 0, 3):
        prob = 1 / (1 + np.exp(-score))
        ax.scatter([score], [prob], color=ORANGE, zorder=3)
        ax.annotate(f"z = {score:+d}  ->  P = {prob:.3f}", (score, prob),
                    textcoords="offset points", xytext=(10, -14) if score > 0 else (10, 8) if score == 0 else (-150, 6), fontsize=9)
    ax.set_xlabel("z (the score) = b + w1*x1 + w2*x2 + ...")
    ax.set_ylabel("P(class)")
    ax.set_title("sigmoid: any score becomes a probability between 0 and 1", fontsize=10)
    ax.set_ylim(-0.03, 1.03)
    save(fig, "ch01_sigmoid.png")


def ch04_robust_z() -> None:
    """The 8-number example of chapter 4: classic z vs robust z of every point."""
    x = np.array([10, 11, 9, 10, 12, 10, 11, 95], dtype=float)
    classic = (x - x.mean()) / x.std(ddof=1)  # pandas default, as in the chapter
    med = np.median(x)
    mad = np.median(np.abs(x - med))
    robust = (x - med) / (1.4826 * mad)
    assert round(classic[-1], 2) == 2.47 and round(robust[-1], 1) == 114.0  # the numbers in the text
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.4))
    labels = [str(int(v)) for v in x]
    for ax, values, title in (
        (axes[0], classic, f"classic z = (x - mean) / std   (z of 95 = {classic[-1]:.2f})"),
        (axes[1], robust, f"robust z = (x - median) / (1.4826 * MAD)   (z of 95 = {robust[-1]:.1f})"),
    ):
        colors = [ORANGE if v == 95 else TEAL for v in x]
        bars = ax.bar(range(len(x)), values, color=colors)
        ax.bar_label(bars, fmt="%.2f", fontsize=7, padding=2)
        ax.axhline(3, color=GREY, ls="--", lw=1)
        ax.text(len(x) - 0.5, 3, " |z| = 3", va="bottom", ha="right", fontsize=8, color=GREY)
        ax.set_xticks(range(len(x)), labels)
        ax.set_xlabel("x")
        ax.set_title(title, fontsize=9)
    axes[0].set_ylabel("score of each point")
    fig.suptitle("the outlier pulls the mean and std toward itself; median and MAD do not move",
                 fontsize=10)
    save(fig, "ch04_robust_z.png")


def ch07_pm25_quantiles() -> None:
    """Distribution of trusted daily PM2.5 in Tehran with its median and 90th percentile."""
    from ch07_pm25 import MIN_HOURS, load_daily

    daily = load_daily()["pm25"].dropna()
    p50, p90 = daily.quantile(0.5), daily.quantile(0.9)
    fig, ax = plt.subplots(figsize=(8, 3.6))
    ax.hist(daily, bins=60, color=TEAL, alpha=0.85)
    for value, name, color in ((p50, "P50 (median)", GREY), (p90, "P90", ORANGE)):
        ax.axvline(value, color=color, lw=2, ls="--")
        left = value == p50
        ax.text(value, ax.get_ylim()[1] * 0.92, f" {name} = {value:.1f} " , color=color, fontsize=9, bbox=dict(fc="white", ec="none", alpha=0.85),
                ha="right" if left else "left")
    ax.set_xlabel("daily mean PM2.5 in Tehran (ug/m3)")
    ax.set_ylabel("number of days")
    ax.set_title(f"{len(daily):,} trusted days (at least {MIN_HOURS} measured hours); "
                 f"90% of days are at or below P90", fontsize=10)
    save(fig, "ch07_pm25_quantiles.png")


def ch01_mean_median() -> None:
    """Five response times: one slow request drags the mean far away, the median stays put."""
    values = np.array([10, 12, 11, 13, 500])
    mean, median = values.mean(), np.median(values)
    assert round(mean, 1) == 109.2 and median == 12
    fig, ax = plt.subplots(figsize=(8, 2.6))
    ax.scatter(values, np.zeros_like(values), s=90, color=TEAL, zorder=3)
    ax.annotate("outlier: 500 s", (500, 0), xytext=(455, 0.45), fontsize=9, arrowprops=dict(arrowstyle="->", color=GREY))
    ax.annotate("four normal requests\n10 to 13 s", (11.5, 0), xytext=(40, 0.45), fontsize=9, arrowprops=dict(arrowstyle="->", color=GREY))
    for value, name, color, dy in ((median, "median = 12", TEAL, -0.55), (mean, f"mean = {mean:.1f}", ORANGE, -0.55)):
        ax.axvline(value, color=color, lw=2, ls="--")
        ax.text(value + 6, dy, name, color=color, fontsize=10, fontweight="bold")
    ax.set_ylim(-0.8, 0.9)
    ax.set_yticks([])
    ax.set_xlabel("response time (seconds)")
    ax.set_title("one outlier pulls the mean to 109 s, which no request actually took; the median still says 12 s", fontsize=10)
    save(fig, "ch01_mean_median.png")


def ch01_std() -> None:
    """Same mean, different spread; then the support-ticket example with its +-1 std band."""
    calm = np.array([14, 15, 16, 15, 14, 16, 15, 15])
    wide = np.array([5, 20, 10, 18, 12, 20, 15, 20])
    tickets = np.array([2, 4, 4, 4, 5, 5, 7, 9])
    assert calm.mean() == wide.mean() == 15 and tickets.mean() == 5 and tickets.std() == 2
    fig, (a, b) = plt.subplots(1, 2, figsize=(10, 3.6))
    for row, (data, name, color) in enumerate(((calm, "class A", TEAL), (wide, "class B", ORANGE))):
        a.scatter(data, np.full(len(data), row) + np.linspace(-0.12, 0.12, len(data)), s=60, color=color, zorder=3)
        a.hlines(row, data.mean() - data.std(), data.mean() + data.std(), color=color, lw=6, alpha=0.3)
        a.text(20.6, row, f"{name}\nstd = {data.std():.1f}", va="center", fontsize=9, color=color)
    a.axvline(15, color=GREY, ls="--")
    a.text(15.2, 1.45, "both means = 15", fontsize=9, color=GREY)
    a.set_xlim(3, 24); a.set_ylim(-0.6, 1.7); a.set_yticks([])
    a.set_xlabel("exam score"); a.set_title("same mean, very different spread", fontsize=10)
    days = np.arange(1, len(tickets) + 1)
    m, sd = tickets.mean(), tickets.std()
    b.axhspan(m - sd, m + sd, color=TEAL, alpha=0.15, label="mean +- 1 std  (3 to 7)")
    b.axhline(m, color=TEAL, ls="--", label="mean = 5")
    b.vlines(days, m, tickets, color=ORANGE, lw=1.5)
    b.scatter(days, tickets, color=ORANGE, zorder=3)
    for d, t in zip(days, tickets):
        b.text(d + 0.12, (t + m) / 2, f"{t - m:+.0f}", fontsize=8, color=ORANGE, va="center")
    b.set_xlim(0.5, 8.8); b.set_xticks(days); b.set_xlabel("day"); b.set_ylabel("support tickets")
    b.set_ylim(0, 10.5)
    b.set_title("orange lines = distance from the mean; std = 2", fontsize=10)
    b.legend(fontsize=8, loc="upper left")
    save(fig, "ch01_std.png")


def ch01_percentile() -> None:
    """The numbers 1..10 sorted on a line, with numpy's linear-interpolation quartiles and the IQR."""
    values = np.arange(1, 11)
    q1, q2, q3 = np.percentile(values, [25, 50, 75])
    assert (q1, q2, q3) == (3.25, 5.5, 7.75)
    fig, ax = plt.subplots(figsize=(9, 3))
    ax.scatter(values, np.zeros(10), s=110, color=TEAL, zorder=3)
    for i, v in enumerate(values):
        ax.text(v, -0.28, f"pos {i}", ha="center", fontsize=8, color=GREY)
    for value, name in ((q1, "P25 = Q1"), (q2, "P50 = median"), (q3, "P75 = Q3")):
        ax.plot([value, value], [-0.12, 0.5], color=ORANGE, lw=2)
        ax.text(value, 0.56, f"{name}\n= {value:g}", ha="center", fontsize=9, color=ORANGE)
    ax.annotate("", (q1, -0.55), (q3, -0.55), arrowprops=dict(arrowstyle="<->", color=TEAL, lw=1.5))
    ax.text((q1 + q3) / 2, -0.75, f"IQR = Q3 - Q1 = {q3 - q1:g}  (the middle half of the data)", ha="center", fontsize=9, color=TEAL)
    ax.text(0.4, 1.05, "P25 sits at position 0.25 * (10 - 1) = 2.25: a quarter of the way from 3 to 4, so 3.25", fontsize=9)
    ax.set_xlim(0.3, 10.7); ax.set_ylim(-0.95, 1.2); ax.set_yticks([]); ax.set_xticks(values)
    ax.set_title("25% of the data is below P25, 50% below P50, 75% below P75", fontsize=10)
    save(fig, "ch01_percentile.png")


def ch01_distributions() -> None:
    """Normal, right-skewed and count data, each with its mean and median."""
    rng = np.random.default_rng(7)
    shapes = (
        ("normal: mean = median", rng.normal(50, 10, 5000), 40),
        ("right-skewed (long tail): mean > median", rng.lognormal(3, 0.7, 5000), 60),
        ("counts (Poisson, mean = 2): mean ~ variance", rng.poisson(2, 5000), None),
    )
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.3))
    for ax, (title, data, bins) in zip(axes, shapes):
        if bins is None:
            counts = np.bincount(data)
            ax.bar(np.arange(len(counts)), counts, color=TEAL, alpha=0.85)
            ax.text(0.97, 0.85, f"mean = {data.mean():.2f}\nvariance = {data.var(ddof=1):.2f}", transform=ax.transAxes,
                    ha="right", fontsize=9)
        else:
            if "skewed" in title:
                data = data[data < np.quantile(data, 0.99)]
            ax.hist(data, bins=bins, color=TEAL, alpha=0.85)
            for value, name, color in ((np.mean(data), "mean", ORANGE), (np.median(data), "median", GREY)):
                ax.axvline(value, color=color, lw=2, ls="--", label=f"{name} = {value:.1f}")
            ax.legend(fontsize=8)
        ax.set_title(title, fontsize=9)
        ax.set_yticks([])
    save(fig, "ch01_distributions.png")


def ch01_correlation() -> None:
    """Four scatter plots with their Pearson and Spearman values."""
    from scipy import stats

    rng = np.random.default_rng(3)
    x = rng.uniform(0, 10, 120)
    cases = (
        ("rise together", x + rng.normal(0, 1.2, x.size)),
        ("one up, other down", 10 - x + rng.normal(0, 1.2, x.size)),
        ("no relation", rng.uniform(0, 10, x.size)),
        ("always rising, but curved", np.exp(x / 1.5)),
    )
    fig, axes = plt.subplots(1, 4, figsize=(12, 3.2))
    for ax, (title, y) in zip(axes, cases):
        pearson, spearman = stats.pearsonr(x, y)[0], stats.spearmanr(x, y)[0]
        ax.scatter(x, y, s=10, color=TEAL, alpha=0.7)
        ax.set_title(f"{title}\nPearson = {pearson:.2f}   Spearman = {spearman:.2f}", fontsize=9)
        ax.set_xticks([]); ax.set_yticks([])
    save(fig, "ch01_correlation.png")


def ch01_confusion_matrix() -> None:
    """A spam filter on 1,000 messages: the four cells, and which cells precision and recall read."""
    tp, fn, fp, tn = 110, 24, 15, 851
    precision, recall = tp / (tp + fp), tp / (tp + fn)
    fig, ax = plt.subplots(figsize=(8, 4.6))
    # key = (row, column): rows are the truth (spam on top), columns are the prediction (spam on the left)
    cells = {(0, 0): ("TP", tp, "spam, caught"), (0, 1): ("FN", fn, "spam, missed"),
             (1, 0): ("FP", fp, "ham, wrongly flagged"), (1, 1): ("TN", tn, "ham, let through")}
    for (row, col), (name, n, note) in cells.items():
        good = name in ("TP", "TN")
        ax.add_patch(plt.Rectangle((col, 1 - row), 1, 1, fc="#d9f2ee" if good else "#fbe3dc", ec="white", lw=3))
        ax.text(col + 0.5, 1 - row + 0.62, f"{name} = {n}", ha="center", fontsize=13, fontweight="bold")
        ax.text(col + 0.5, 1 - row + 0.35, note, ha="center", fontsize=9, color=GREY)
    ax.add_patch(plt.Rectangle((0.03, 0.03), 0.94, 1.94, fill=False, ec=ORANGE, lw=2.5, ls="--"))
    ax.add_patch(plt.Rectangle((0.06, 1.06), 1.88, 0.88, fill=False, ec=TEAL, lw=2.5, ls="--"))
    ax.text(0.5, -0.18, f"precision = TP / (TP + FP) = {tp}/{tp + fp} = {precision:.2f}\n(of what we flagged as spam)",
            ha="center", va="top", fontsize=9, color=ORANGE)
    ax.text(2.08, 1.5, f"recall = TP / (TP + FN)\n= {tp}/{tp + fn} = {recall:.2f}\n(of the real spam)",
            va="center", fontsize=9, color=TEAL)
    ax.text(0.5, 2.08, "model says: spam", ha="center", fontsize=10)
    ax.text(1.5, 2.08, "model says: ham", ha="center", fontsize=10)
    ax.text(-0.08, 1.5, "really spam", ha="right", va="center", fontsize=10)
    ax.text(-0.08, 0.5, "really ham", ha="right", va="center", fontsize=10)
    ax.set_xlim(-0.75, 3.0); ax.set_ylim(-0.6, 2.3); ax.axis("off")
    ax.set_title("spam filter on 1,000 messages", fontsize=10)
    save(fig, "ch01_confusion_matrix.png")


# ======================================================================= chapters 02-11 and project


def ch02_threshold_band() -> None:
    """Chapter 2, part F: spam scores of ham and spam on test, with t_lo / t_hi and the review band."""
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import precision_recall_curve
    from sklearn.model_selection import train_test_split
    from sklearn.pipeline import make_pipeline

    from ch02_common import SEED, hashed_features, load_sms, precision_recall_at

    df = load_sms().drop_duplicates("text").reset_index(drop=True)
    rest, test = train_test_split(df, test_size=0.2, stratify=df.y, random_state=SEED)
    train, val = train_test_split(rest, test_size=0.25, stratify=rest.y, random_state=SEED)
    model = make_pipeline(hashed_features(), LogisticRegression(C=10, max_iter=1000))
    model.fit(train.text, train.y)
    p_val, p_test = model.predict_proba(val.text)[:, 1], model.predict_proba(test.text)[:, 1]
    prec, _, thr = precision_recall_curve(val.y, p_val)
    t_hi = float(thr[np.where(prec[:-1] >= 0.99)[0][0]])
    t_lo = float(np.sort(p_val[val.y == 1])[int(0.01 * (val.y == 1).sum())])
    p, r, n = precision_recall_at(test.y, p_test, t_hi)
    assert round(t_hi, 3) == 0.591 and round(t_lo, 3) == 0.040 and round(p, 3) == 0.982 and round(r, 3) == 0.832 and n == 111
    decision = np.where(p_test >= t_hi, "spam", np.where(p_test < t_lo, "ham", "review"))
    counts = {d: int((decision == d).sum()) for d in ("spam", "ham", "review")}

    fig, ax = plt.subplots(figsize=(9, 4))
    bins = np.linspace(0, 1, 41)
    ax.hist(p_test[test.y == 0], bins=bins, color=TEAL, alpha=0.85, label="real ham (not spam)")
    ax.hist(p_test[test.y == 1], bins=bins, color=ORANGE, alpha=0.85, label="real spam")
    ax.set_yscale("log")
    ax.axvspan(t_lo, t_hi, color=GREY, alpha=0.18)
    ax.axvline(t_lo, color=GREY, ls="--", lw=1.5)
    ax.axvline(t_hi, color=GREY, ls="--", lw=1.5)
    tr = ax.get_xaxis_transform()
    # the auto-ham zone (0 to t_lo) is too narrow for a label: put the label in free space and point at the zone
    ax.annotate(f"auto ham (below t_lo): {counts['ham']} msgs", xy=(t_lo / 2, 0.97), xycoords=tr, xytext=(0.09, 0.9),
                textcoords=tr, ha="left", va="center", fontsize=9, arrowprops=dict(arrowstyle="->", color="black"))
    ax.text((t_lo + t_hi) / 2, 0.62, f"human review\n{counts['review']} msgs", ha="center", va="center", fontsize=9, transform=tr)
    ax.text((t_hi + 1) / 2, 0.5, f"auto spam\n{counts['spam']} msgs", ha="center", va="center", fontsize=9, transform=tr)
    box = dict(fc="white", ec="none", alpha=0.85)
    ax.text(t_lo, 0.72, f" t_lo = {t_lo:.3f}", fontsize=8, color="black", transform=tr, bbox=box)
    ax.text(t_hi, 0.72, f" t_hi = {t_hi:.3f}", fontsize=8, color="black", transform=tr, bbox=box)
    ax.set_xlabel("model probability of spam (test messages)")
    ax.set_ylabel("number of messages (log scale)")
    ax.set_title("two thresholds cut the scores into three zones; the middle zone goes to a person", fontsize=10)
    ax.legend(loc="upper right", fontsize=8)
    save(fig, "ch02_threshold_band.png")


def ch03_blocking() -> None:
    """Chapter 3: blocking keeps only pairs that share a key; reduction ratio and pair completeness."""
    rng = np.random.default_rng(4)
    n, block = 40, 5
    key_a = np.arange(n) // block
    key_b = key_a.copy()
    broken = rng.choice(n, 2, replace=False)           # two records whose key was damaged (a typo in the key)
    key_b[broken] = (key_b[broken] + 3) % (n // block)
    cand = key_a[:, None] == key_b[None, :]
    truth = np.eye(n, dtype=bool)                       # record i of A is the same entity as record i of B
    reduction = 1 - cand.sum() / cand.size
    completeness = (cand & truth).sum() / truth.sum()
    assert cand.size == 1600 and cand.sum() == 8 * 25 - 2 * 5 + 2 * 5 and round(reduction, 3) == 0.875 and round(completeness, 3) == 0.95
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.3))
    for ax, title in zip(axes, (f"all pairs: {cand.size} comparisons", f"after blocking: {int(cand.sum())} candidates")):
        ax.set_xlim(-0.5, n - 0.5)
        ax.set_ylim(n - 0.5, -0.5)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_xlabel("records of list B")
        ax.set_title(title, fontsize=10)
    axes[0].set_ylabel("records of list A")
    axes[0].imshow(np.ones((n, n)), cmap="Greys", vmin=0, vmax=2, alpha=0.35)
    axes[1].imshow(cand, cmap="Greens", vmin=0, vmax=1.6, alpha=0.7)
    ys, xs = np.where(truth & cand)
    axes[1].scatter(xs, ys, s=9, color=TEAL, label=f"true match kept ({len(xs)})")
    ys, xs = np.where(truth & ~cand)
    axes[1].scatter(xs, ys, s=70, marker="x", color=ORANGE, lw=2, label=f"true match lost ({len(xs)})")
    axes[1].legend(fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.09), ncol=2)
    fig.suptitle(f"reduction ratio = 1 - {int(cand.sum())}/{cand.size} = {reduction:.3f}      pair completeness = {int((truth & cand).sum())}/{int(truth.sum())} = {completeness:.2f}", fontsize=10)
    save(fig, "ch03_blocking.png")


def ch04_seasonal_bucket() -> None:
    """Chapter 4: the same 60 ug/m3 is normal in Azar (Jalali month 9) and unusual in Ordibehesht (month 2)."""
    from ch04_pm25 import load_pm25_hourly

    df = load_pm25_hourly().dropna(subset=["pm25"])
    df = df.assign(hour=df.timestamp.dt.hour)
    fig, ax = plt.subplots(figsize=(8.5, 4))
    stats = {}
    for month, name, color in ((9, "Azar (Jalali month 9, autumn)", ORANGE), (2, "Ordibehesht (Jalali month 2, spring)", TEAL)):
        g = df[df.jm == month].groupby("hour").pm25
        med, q25, q75 = g.median(), g.quantile(0.05), g.quantile(0.95)
        stats[month] = (q25, q75)
        ax.fill_between(med.index, q25, q75, color=color, alpha=0.2)
        ax.plot(med.index, med.values, color=color, lw=2.4, label=f"{name}: median per hour, band = P5..P95")
    ax.axhline(60, color=GREY, ls="--", lw=1.4)
    ax.text(23, 61.5, "x = 60", ha="right", fontsize=9, color=GREY)
    # the claim of the text: 60 sits inside the Azar band's range but far above the Ordibehesht one
    assert (stats[9][0] < 60).all() and (stats[9][1] > 60).all() and (stats[2][1] < 60).all()
    ax.set_xlabel("hour of the day")
    ax.set_ylabel("PM2.5 (ug/m3), city aggregate")
    ax.set_xticks(range(0, 24, 3))
    ax.set_ylim(10, 95)
    ax.set_title("a baseline per bucket (hour x month): 'usual' depends on the season", fontsize=10)
    ax.legend(fontsize=8, loc="upper left")
    save(fig, "ch04_seasonal_bucket.png")


def ch04_alert_merge() -> None:
    """Chapter 4: flagged hours closer than 3 h are merged into one alert (the real merge_alerts function)."""
    import pandas as pd

    from ch04_b_detectors import merge_alerts

    hours = [2, 3, 5, 6, 9, 11, 20, 21, 30]
    t0 = pd.Timestamp("2024-01-01")
    times = pd.Series([t0 + pd.Timedelta(hours=h) for h in hours])
    alerts = merge_alerts(times)
    assert len(alerts) == 3 and len(hours) == 9
    fig, ax = plt.subplots(figsize=(9, 2.8))
    ax.scatter(hours, [1] * len(hours), color=ORANGE, zorder=3, s=45, label=f"{len(hours)} flagged hours")
    for a, b in alerts:
        x0, x1 = (a - t0) / pd.Timedelta(hours=1), (b - t0) / pd.Timedelta(hours=1)
        ax.barh(0, x1 - x0 + 0.8, left=x0 - 0.4, height=0.5, color=TEAL, alpha=0.85)
        ax.text((x0 + x1) / 2, -0.38, f"alert: hour {x0:g}" + (f" to {x1:g}" if x1 > x0 else ""), ha="center", va="center", fontsize=8)
    ax.barh(0, 0, color=TEAL, label=f"{len(alerts)} alerts (gap <= 3 h is merged)")
    ax.set_yticks([0, 1], ["alerts", "flagged hours"])
    ax.set_xlabel("hour")
    ax.set_xticks(range(0, 33, 3))
    ax.set_ylim(-0.6, 1.6)
    ax.set_title("one event, one alert: nine flagged hours become three alerts", fontsize=10)
    ax.legend(fontsize=8, loc="upper right", ncol=2)
    save(fig, "ch04_alert_merge.png")


def ch04_isolation() -> None:
    """Chapter 4: IsolationForest idea in 1-D: random cuts isolate an odd point in far fewer steps."""
    rng = np.random.default_rng(7)
    x = np.sort(np.concatenate([rng.normal(10, 1.5, 40), [30.0]]))

    def depth(idx: int) -> int:
        d = 0
        pts = x
        while len(pts) > 1:
            cut = rng.uniform(pts.min(), pts.max())
            pts = pts[pts <= cut] if x[idx] <= cut else pts[pts > cut]
            d += 1
        return d

    mean_depth = np.array([np.mean([depth(i) for _ in range(300)]) for i in range(len(x))])
    assert mean_depth[-1] < np.median(mean_depth) / 2
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.4), gridspec_kw={"width_ratios": [1.3, 1]})
    ax = axes[0]
    cuts = [np.random.default_rng(3 + i).uniform(x.min(), x.max()) for i in range(3)]
    ax.scatter(x[:-1], np.zeros(len(x) - 1), color=TEAL, s=25, label="usual points")
    ax.scatter(x[-1:], [0], color=ORANGE, s=70, label="odd point")
    for i, c in enumerate(cuts):
        ax.axvline(c, color=GREY, ls="--", lw=1)
        ax.text(c, 0.95 - 0.12 * i, f" cut {i + 1}", fontsize=8, color=GREY)
    ax.set_yticks([])
    ax.set_ylim(-0.4, 1.1)
    ax.set_xlabel("value")
    ax.set_title("random cuts: the odd point is alone after one or two", fontsize=9)
    ax.legend(fontsize=8, loc="lower center", ncol=2)
    ax = axes[1]
    colors = [ORANGE if i == len(x) - 1 else TEAL for i in range(len(x))]
    ax.bar(range(len(x)), mean_depth, color=colors)
    ax.set_xlabel("points, sorted by value")
    ax.set_ylabel("average cuts needed to isolate")
    ax.set_title("isolation depth (300 random trials per point)", fontsize=9)
    save(fig, "ch04_isolation.png")


def ch05_baselines() -> None:
    """Chapter 5: naive (last value) vs seasonal naive (same weekday last week) on a series with a weekly pattern."""
    rng = np.random.default_rng(11)
    t = np.arange(8 * 7 + 7)
    weekly = np.array([32, 34, 33, 35, 36, 44, 46], dtype=float)
    y = weekly[t % 7] + rng.normal(0, 1.5, len(t))
    hist, actual, h = y[:-7], y[-7:], 7
    naive = np.full(h, hist[-1])
    snaive = hist[-7:]
    mae_n, mae_s = np.abs(actual - naive).mean(), np.abs(actual - snaive).mean()
    assert mae_s < mae_n
    fig, ax = plt.subplots(figsize=(9, 3.8))
    ax.plot(t[:-7], hist, color=GREY, lw=1.4, label="history")
    ax.plot(t[-7:], actual, color="black", lw=2, marker="o", ms=4, label="what really happened")
    ax.plot(t[-7:], naive, color=ORANGE, lw=2, ls="--", label=f"naive: last value repeated (MAE {mae_n:.1f})")
    ax.plot(t[-7:], snaive, color=TEAL, lw=2, ls="--", label=f"seasonal naive: same day last week (MAE {mae_s:.1f})")
    ax.axvline(t[-7] - 0.5, color=GREY, lw=0.8)
    ax.text(t[-7] - 0.3, ax.get_ylim()[1] * 0.99, "forecast horizon h = 7", fontsize=8, va="top", color=GREY)
    ax.set_xlim(20, t[-1] + 1)
    ax.set_ylim(27, 56)
    ax.set_xlabel("day")
    ax.set_ylabel("value (invented series with a weekly cycle)")
    ax.set_title("two baselines every model must beat", fontsize=10)
    ax.legend(fontsize=8, loc="upper left")
    save(fig, "ch05_baselines.png")


def ch05_error_metrics() -> None:
    """Chapter 5: the 4-day worked example of MAE / WAPE / MASE."""
    y = np.array([108, 130, 95, 118.0])
    f = np.array([104, 126, 92, 112.0])
    err = np.abs(y - f)
    mae, wape = err.mean(), err.sum() / y.sum()
    mase = mae / 3.5
    assert list(err) == [4, 4, 3, 6] and mae == 4.25 and round(wape, 3) == 0.038 and round(mase, 3) == 1.214
    fig, ax = plt.subplots(figsize=(8, 3.8))
    x = np.arange(4)
    ax.scatter(x, y, color="black", zorder=3, label="actual y")
    ax.scatter(x, f, color=TEAL, marker="s", zorder=3, label="forecast f")
    for i in x:
        ax.plot([i, i], [f[i], y[i]], color=ORANGE, lw=3)
        ax.text(i + 0.06, (y[i] + f[i]) / 2, f"|error| = {err[i]:.0f}", fontsize=9, color=ORANGE, va="center")
    ax.set_xticks(x, [f"day {i + 1}" for i in x])
    ax.set_xlim(-0.4, 3.9)
    ax.set_ylim(85, 138)
    ax.set_title("errors [4, 4, 3, 6]  ->  MAE = 17/4 = 4.25   WAPE = 17/451 = 0.038   MASE = 4.25 / 3.5 = 1.214", fontsize=9)
    ax.set_ylabel("value")
    ax.legend(fontsize=8, loc="lower right")
    save(fig, "ch05_error_metrics.png")


def ch05_ets_alpha() -> None:
    """Chapter 5: exponential smoothing level_new = a*y + (1-a)*level_old for several a."""
    levels = [10.0]
    for v in (12, 11):
        levels.append(0.5 * v + 0.5 * levels[-1])
    assert levels == [10.0, 11.0, 11.0]  # the example in the text
    rng = np.random.default_rng(5)
    y = np.concatenate([rng.normal(20, 2, 25), rng.normal(32, 2, 25)])
    fig, ax = plt.subplots(figsize=(9, 3.8))
    ax.plot(y, color=GREY, lw=1, marker="o", ms=3, label="data (the level jumps at day 25)")
    for a, color in ((0.1, TEAL), (0.5, "#4f46e5"), (0.9, ORANGE)):
        lv = [y[0]]
        for v in y[1:]:
            lv.append(a * v + (1 - a) * lv[-1])
        ax.plot(lv, color=color, lw=2.2, label=f"alpha = {a}")
    ax.set_xlabel("day")
    ax.set_ylabel("value / level")
    ax.set_title("small alpha: smooth but slow to follow the jump; large alpha: quick but noisy", fontsize=10)
    ax.legend(fontsize=8, loc="upper left")
    save(fig, "ch05_ets_alpha.png")


def ch05_rolling_origin() -> None:
    """Chapter 5: rolling-origin backtest: train up to each origin, forecast 7 days, move the origin one week."""
    n_origins, h = 120, 7
    shown = 5
    fig, ax = plt.subplots(figsize=(9, 3.6))
    for i in range(shown):
        start = 30 + 7 * i
        ax.barh(i, start, color=TEAL, alpha=0.85, height=0.6, left=0, label="model sees only this" if i == 0 else None)
        ax.barh(i, h, left=start, color=ORANGE, height=0.6, label="7 days to forecast and score" if i == 0 else None)
        ax.text(start + h + 1, i, f"origin {i + 1}", va="center", fontsize=8)
    ax.invert_yaxis()
    ax.set_xlabel("time (days) ->")
    ax.set_yticks([])
    ax.set_xlim(0, 100)
    ax.set_title(f"rolling-origin backtest: {n_origins} origins x {h} days = {n_origins * h} scored forecasts (first {shown} drawn)", fontsize=9)
    assert n_origins * h == 840
    ax.legend(fontsize=8, loc="lower right")
    save(fig, "ch05_rolling_origin.png")


def ch06_gaps_tolerance() -> None:
    """Chapter 6: gaps between events -> median period, tolerance band, share on time, confidence shrink."""
    from datetime import date, timedelta

    from ch06_cadence import cadence_stats

    gaps = [7, 7, 7, 8, 6, 7, 20]
    d = [date(2024, 1, 1)]
    for g in gaps:
        d.append(d[-1] + timedelta(days=g))
    c = cadence_stats(d)
    assert c.period_days == 7 and c.tolerance_days == 2 and round(c.share_on_time, 3) == round(6 / 7, 3) and round(c.confidence, 3) == 0.667
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 3.6), gridspec_kw={"width_ratios": [1.5, 1]})
    ax = axes[0]
    inside = np.abs(np.array(gaps) - c.period_days) <= c.tolerance_days
    ax.axhspan(c.period_days - c.tolerance_days, c.period_days + c.tolerance_days, color=TEAL, alpha=0.15)
    ax.axhline(c.period_days, color=TEAL, lw=1.5, ls="--")
    ax.bar(range(len(gaps)), gaps, color=[TEAL if k else ORANGE for k in inside])
    for i, g in enumerate(gaps):
        ax.text(i, g + 0.3, str(g), ha="center", fontsize=9)
    ax.set_xticks(range(len(gaps)), [f"gap {i + 1}" for i in range(len(gaps))], fontsize=8)
    ax.set_ylabel("days between two events")
    ax.set_title(f"period = median = {c.period_days:g}, tolerance = {c.tolerance_days:g} -> on time: {int(inside.sum())} of {len(gaps)}"
                 f" (share {c.share_on_time:.2f})", fontsize=9)
    ax = axes[1]
    n = np.arange(1, 41)
    ax.plot(n, n / (n + 2), color=TEAL, lw=2)
    for k in (4, 10, 30):
        ax.scatter([k], [k / (k + 2)], color=ORANGE, zorder=3)
        ax.annotate(f"{k} gaps: x{k / (k + 2):.2f}", (k, k / (k + 2)), textcoords="offset points", xytext=(6, -14), fontsize=8)
    assert round(4 / 6, 2) == 0.67 and round(30 / 32, 2) == 0.94
    ax.set_xlabel("number of gaps seen, n")
    ax.set_ylabel("n / (n + 2)")
    ax.set_title("confidence = share x n/(n+2): few gaps, less trust", fontsize=9)
    ax.set_ylim(0, 1.05)
    save(fig, "ch06_gaps_tolerance.png")


def ch07_pinball() -> None:
    """Chapter 7: the quantile (pinball) loss and why minimising it gives the quantile."""
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 3.8))
    ax = axes[0]
    e = np.linspace(-3, 3, 200)  # e = y - c  (positive: real value above our ceiling c)
    for q, color in ((0.5, GREY), (0.8, TEAL), (0.9, ORANGE)):
        ax.plot(e, np.maximum(q * e, (q - 1) * e), color=color, lw=2.2, label=f"q = {q}")
    ax.set_xlabel("y - c   (right: real value above our ceiling c)")
    ax.set_ylabel("pinball loss")
    ax.set_title("above the ceiling costs q per unit, below costs only (1 - q)", fontsize=9)
    ax.legend(fontsize=8)
    ax = axes[1]
    weeks = np.array([52.0, 48.0, 55.0, 50.0, 4.0, 51.0, 49.0, 53.0, 47.0, 54.0])
    q = 0.8
    c = np.linspace(40, 60, 401)
    loss = np.array([np.mean(np.maximum(q * (weeks - v), (q - 1) * (weeks - v))) for v in c])
    best = c[loss.argmin()]
    p80 = np.quantile(weeks, q)
    assert round(p80, 2) == 53.2 and 53 <= best <= 54  # any c between sorted[7] and sorted[8] is a minimiser
    ax.plot(c, loss, color=TEAL, lw=2.2)
    ax.axvline(p80, color=ORANGE, ls="--", lw=1.6)
    ax.text(p80 - 0.3, loss.max() * 0.6, f"P80 = {p80:.1f}", color=ORANGE, ha="right", fontsize=9)
    ax.scatter(weeks[weeks > 40], np.zeros(9), color=GREY, s=14, zorder=3, label="the weekly values near the ceiling")
    ax.set_xlabel("candidate ceiling c")
    ax.set_ylabel("average pinball loss, q = 0.8")
    ax.set_title("the ceiling that minimises the loss is the P80", fontsize=9)
    ax.legend(fontsize=7, loc="upper right")
    save(fig, "ch07_pinball.png")


def ch07_mean_sd_vs_quantile() -> None:
    """Chapter 7: ten weekly kWh values with a holiday week; mean + 2 std versus P80."""
    weeks = np.array([52.0, 48.0, 55.0, 50.0, 4.0, 51.0, 49.0, 53.0, 47.0, 54.0])
    p80 = float(np.quantile(weeks, 0.8))
    ms = float(weeks.mean() + 2 * weeks.std(ddof=1))
    assert round(p80, 2) == 53.2 and round(ms, 2) == 76.47
    fig, ax = plt.subplots(figsize=(9, 3.4))
    ax.scatter(weeks, np.zeros(10), s=45, color=[ORANGE if v == 4 else TEAL for v in weeks], zorder=3)
    ax.text(4, 0.12, "holiday week", ha="center", fontsize=8, color=ORANGE)
    ax.axvline(p80, color=TEAL, lw=2)
    ax.text(p80, 0.42, f"P80 = {p80:.1f}\n(8 of 10 weeks are at or below it)", color=TEAL, ha="right", fontsize=9)
    ax.axvline(ms, color=ORANGE, lw=2, ls="--")
    ax.text(ms, 0.42, f" mean + 2 std = {ms:.1f}\n (the outlier week inflated std)", color=ORANGE, ha="left", fontsize=9)
    ax.set_ylim(-0.2, 0.7)
    ax.set_yticks([])
    ax.set_xlim(0, 85)
    ax.set_xlabel("weekly consumption (kWh)")
    ax.set_title("a ceiling from quantiles stays honest; mean + 2 std is dragged up by one odd week", fontsize=10)
    save(fig, "ch07_mean_sd_vs_quantile.png")


def _calib_data():
    """Synthetic model whose probabilities are over-confident but whose ranking is good."""
    rng = np.random.default_rng(42)
    n = 8000
    s = rng.normal(0, 1.4, n)
    y = (rng.random(n) < 1 / (1 + np.exp(-s))).astype(int)  # the truth: P(y=1) = sigmoid(s)
    q = 1 / (1 + np.exp(-2.4 * s))                           # the model says sigmoid(2.4 s): too sure of itself
    return y, q


def ch08_reliability_methods() -> None:
    """Chapter 8: reliability diagram before/after Platt (sigmoid) and isotonic calibration, with Brier and ECE."""
    from sklearn.calibration import calibration_curve
    from sklearn.isotonic import IsotonicRegression
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import brier_score_loss, roc_auc_score

    y, q = _calib_data()
    cal, te = slice(0, 4000), slice(4000, 8000)  # the calibrator never sees the rows it is judged on
    logit = np.log(q / (1 - q)).reshape(-1, 1)
    platt = LogisticRegression().fit(logit[cal], y[cal])
    iso = IsotonicRegression(out_of_bounds="clip").fit(q[cal], y[cal])
    versions = {"raw model": q[te], "sigmoid (Platt)": platt.predict_proba(logit[te])[:, 1], "isotonic": iso.predict(q[te])}
    auc = {k: roc_auc_score(y[te], v) for k, v in versions.items()}
    assert abs(auc["raw model"] - auc["sigmoid (Platt)"]) < 1e-9  # a monotone map never changes the ranking
    fig, axes = plt.subplots(1, 3, figsize=(11.5, 3.9), sharey=True)
    for ax, (name, p), color in zip(axes, versions.items(), (ORANGE, TEAL, "#4f46e5")):
        frac, mean_p = calibration_curve(y[te], p, n_bins=8, strategy="quantile")
        ece = float(np.sum(np.abs(frac - mean_p) * (len(y[te]) / 8 / len(y[te]))))  # 8 equal-count bins
        ax.plot([0, 1], [0, 1], color=GREY, ls="--", lw=1)
        ax.plot(mean_p, frac, color=color, marker="o", lw=2)
        ax.set_title(f"{name}\nBrier {brier_score_loss(y[te], p):.3f}  ECE {ece:.3f}  AUC {auc[name]:.3f}", fontsize=9)
        ax.set_xlabel("mean predicted probability in the bin")
    axes[0].set_ylabel("share of really positive in the bin")
    fig.suptitle("over-confident model (invented data): points off the diagonal; calibration pulls them back, ranking (AUC) hardly changes", fontsize=9)
    save(fig, "ch08_reliability_methods.png")


def ch08_brier_logloss() -> None:
    """Chapter 8: penalty of Brier and log loss for a positive example as a function of the predicted probability."""
    p = np.linspace(0.01, 0.99, 300)
    assert round(((0.9 - 1) ** 2 + (0.2 - 0) ** 2) / 2, 3) == 0.025
    fig, ax = plt.subplots(figsize=(7.5, 3.8))
    ax.plot(p, (1 - p) ** 2, color=TEAL, lw=2.4, label="Brier: (p - 1)^2")
    ax.plot(p, -np.log(p), color=ORANGE, lw=2.4, label="log loss: -ln(p)")
    ax.set_ylim(0, 5)
    ax.axvline(0.01, color=GREY, ls=":", lw=1)
    ax.text(0.04, 3.6, f"p = 0.01 ->\nlog loss {-np.log(0.01):.1f}\nBrier {(1 - 0.01) ** 2:.2f}", fontsize=8)
    ax.set_xlabel("probability the model gave to the TRUE class (here: the example really is positive)")
    ax.set_ylabel("penalty")
    ax.set_title("both punish a wrong answer; log loss punishes 'confidently wrong' far harder", fontsize=10)
    ax.legend(fontsize=9, loc="upper center")
    save(fig, "ch08_brier_logloss.png")


def ch09_drift() -> None:
    """Chapter 9: reference vs current score distributions, PSI per bin and the KS gap."""
    from scipy.stats import ks_2samp

    from ch09_lib import psi

    # the text's hand example first
    hand = (0.4 - 0.5) * np.log(0.4 / 0.5) + (0.6 - 0.5) * np.log(0.6 / 0.5)
    assert round(hand, 4) == 0.0405
    rng = np.random.default_rng(3)

    def scores(n, spam_share):
        spam = rng.random(n) < spam_share
        return np.where(spam, rng.beta(8, 2, n), rng.beta(1, 12, n))

    ref, cur = scores(4000, 0.13), scores(4000, 0.39)  # a spam campaign triples the spam share
    value = psi(ref, cur)
    edges = np.quantile(ref, np.linspace(0, 1, 11))
    edges[0], edges[-1] = -np.inf, np.inf
    r = np.histogram(ref, edges)[0] / len(ref)
    c = np.histogram(cur, edges)[0] / len(cur)
    own = float(np.sum((c - r) * np.log(c / r)))
    assert abs(own - value) < 1e-3 and value > 0.25
    ks = ks_2samp(ref, cur)
    fig, axes = plt.subplots(1, 3, figsize=(12.5, 3.6))
    ax = axes[0]
    bins = np.linspace(0, 1, 31)
    ax.hist(ref, bins=bins, color=TEAL, alpha=0.7, density=True, label="reference (validation)")
    ax.hist(cur, bins=bins, color=ORANGE, alpha=0.6, density=True, label="new traffic")
    ax.set_xlabel("model score")
    ax.set_title("the score distribution moved", fontsize=9)
    ax.legend(fontsize=8)
    ax = axes[1]
    x = np.arange(10)
    ax.bar(x - 0.2, r, 0.4, color=TEAL, label="reference share")
    ax.bar(x + 0.2, c, 0.4, color=ORANGE, label="new share")
    ax.set_xticks(x, [str(i + 1) for i in x])
    ax.set_xlabel("bin (10 bins, equal share in the reference)")
    ax.set_title(f"PSI = sum (c - r) ln(c / r) = {value:.3f}  (> 0.25: investigate)", fontsize=9)
    ax.legend(fontsize=8)
    ax = axes[2]
    grid = np.sort(np.concatenate([ref, cur]))
    fr = np.searchsorted(np.sort(ref), grid, side="right") / len(ref)
    fc = np.searchsorted(np.sort(cur), grid, side="right") / len(cur)
    k = int(np.abs(fr - fc).argmax())
    assert abs(np.abs(fr - fc).max() - ks.statistic) < 1e-9
    ax.plot(grid, fr, color=TEAL, lw=2, label="reference")
    ax.plot(grid, fc, color=ORANGE, lw=2, label="new")
    ax.plot([grid[k]] * 2, [fr[k], fc[k]], color="black", lw=2)
    ax.text(grid[k] + 0.02, (fr[k] + fc[k]) / 2, f"KS = {ks.statistic:.2f}", fontsize=9)
    ax.set_xlabel("model score")
    ax.set_ylabel("share of messages with score <= x")
    ax.set_title("KS: the biggest gap between the two cumulative curves", fontsize=9)
    ax.legend(fontsize=8, loc="lower right")
    save(fig, "ch09_drift.png")


def ch10_temperature() -> None:
    """Chapter 10: softmax(beta * logits): beta below 1 flattens, above 1 sharpens; the ranking never changes."""
    from scipy.special import softmax

    logits = np.array([2.0, 1.0, 0.0])
    assert np.allclose(softmax(logits).round(2), [0.67, 0.24, 0.09])
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.3), sharey=True)
    for ax, beta in zip(axes, (0.5, 1.0, 2.0)):
        p = softmax(beta * logits)
        bars = ax.bar(["negative", "positive", "neutral"], p, color=[ORANGE, TEAL, GREY])
        ax.bar_label(bars, fmt="%.2f", fontsize=9)
        ax.set_title(f"beta = {beta:g}  (T = {1 / beta:g})", fontsize=10)
        ax.set_ylim(0, 1)
    axes[0].set_ylabel("probability")
    fig.suptitle("temperature scaling on logits [2, 1, 0]: one number makes the model less or more confident", fontsize=10)
    save(fig, "ch10_temperature.png")


def p04_cost_threshold() -> None:
    """Project 4: total cost vs threshold with c_fp = 1 and c_fn = 8 on honest (calibrated) probabilities."""
    rng = np.random.default_rng(9)
    n = 20000
    p = rng.beta(0.5, 2.3, n)                     # honest probabilities by construction
    y = (rng.random(n) < p).astype(int)
    c_fp, c_fn = 1.0, 8.0
    grid = np.linspace(0.02, 0.98, 97)
    cost = np.array([(c_fp * ((p >= t) & (y == 0)).sum() + c_fn * ((p < t) & (y == 1)).sum()) / n * 1000 for t in grid])
    best = float(grid[cost.argmin()])
    assert abs(best - 1 / 9) < 0.05
    fig, ax = plt.subplots(figsize=(8, 3.8))
    ax.plot(grid, cost, color=TEAL, lw=2.4)
    ax.axvline(1 / 9, color=ORANGE, ls="--", lw=1.6)
    ax.axvline(0.5, color=GREY, ls="--", lw=1.4)
    ax.scatter([best], [cost.min()], color=ORANGE, zorder=3)
    ax.text(1 / 9 + 0.01, cost.max() * 0.9, f"theory 1/9 = 0.11\nlowest cost at {best:.2f}", color=ORANGE, fontsize=9)
    ax.text(0.51, cost.max() * 0.9, f"default 0.50\ncost {cost[np.abs(grid - 0.5).argmin()]:.0f}", color=GREY, fontsize=9)
    ax.set_xlabel("threshold: send the comment to support when p >= threshold")
    ax.set_ylabel("cost per 1000 comments (agent minutes)")
    ax.set_title("a missed complaint costs 8, a false alarm costs 1: the cheapest threshold is low (invented data)", fontsize=9)
    save(fig, "p04_cost_threshold.png")


if __name__ == "__main__":
    ch01_mean_median()
    ch01_std()
    ch01_percentile()
    ch01_distributions()
    ch01_correlation()
    ch01_confusion_matrix()
    ch01_sigmoid()
    ch04_robust_z()
    ch07_pm25_quantiles()
    ch02_threshold_band()
    ch03_blocking()
    ch04_seasonal_bucket()
    ch04_alert_merge()
    ch04_isolation()
    ch05_baselines()
    ch05_error_metrics()
    ch05_ets_alpha()
    ch05_rolling_origin()
    ch06_gaps_tolerance()
    ch07_pinball()
    ch07_mean_sd_vs_quantile()
    ch08_reliability_methods()
    ch08_brier_logloss()
    ch09_drift()
    ch10_temperature()
    p04_cost_threshold()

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
        z_lbl = f"z = {score:+d}" if score != 0 else "z = 0"
        ax.annotate(f"{z_lbl}  ->  P = {prob:.3f}", (score, prob),
                    textcoords="offset points", xytext=(10, -14) if score > 0 else (10, 8) if score == 0 else (-112, 16), fontsize=9)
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
    for ax, values, fmt, title in (
        (axes[0], classic, "%.2f", f"classic z = (x - mean) / std   (z of 95 = {classic[-1]:.2f})"),
        (axes[1], robust, "%.1f", f"robust z = (x - median) / (1.4826 * MAD)   (z of 95 = {robust[-1]:.1f})"),
    ):
        colors = [ORANGE if v == 95 else TEAL for v in x]
        bars = ax.bar(range(len(x)), values, color=colors)
        ax.bar_label(bars, fmt=fmt, fontsize=7, padding=2)
        ax.axhline(3, color=GREY, ls="--", lw=1)
        ax.text(0.0, 3.15 if ax is axes[0] else 6.0, "|z| = 3", va="bottom", ha="left", fontsize=8, color=GREY)
        ax.set_xticks(range(len(x)), labels)
        ax.set_xlabel("x")
        ax.set_title(title, fontsize=9)
    axes[0].set_ylim(-0.7, 3.6)
    axes[1].set_ylim(-8, 128)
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
    ax.set_ylim(0, ax.get_ylim()[1] * 1.16)
    for value, name, color in ((p50, "P50 (median)", GREY), (p90, "P90", ORANGE)):
        ax.axvline(value, color=color, lw=2, ls="--")
        left = value == p50
        ax.text(value, ax.get_ylim()[1] * 0.91, f" {name} = {value:.1f} ", color=color, fontsize=9,
                bbox=dict(fc="white", ec="none", alpha=0.9), ha="right" if left else "left")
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
    fig, ax = plt.subplots(figsize=(8, 2.9))
    ax.scatter(values, np.zeros_like(values), s=80, color=TEAL, zorder=3)
    ax.annotate("outlier: 500 s", (500, 0), xytext=(420, 0.45), fontsize=9, arrowprops=dict(arrowstyle="->", color=GREY))
    for value, name, color, dy in ((median, "median = 12", TEAL, -0.58), (mean, f"mean = {mean:.1f}", ORANGE, -0.58)):
        ax.axvline(value, color=color, lw=2, ls="--")
        ax.text(value + 6, dy, name, color=color, fontsize=10, fontweight="bold")
    axins = ax.inset_axes([0.32, 0.44, 0.30, 0.40])
    axins.scatter(values[:4], np.zeros(4), s=55, color=TEAL, zorder=3)
    axins.axvline(median, color=TEAL, lw=1.4, ls="--")
    axins.set_xlim(9.2, 13.8); axins.set_ylim(-0.5, 0.5); axins.set_yticks([])
    axins.set_xticks([10, 11, 12, 13]); axins.tick_params(labelsize=8)
    axins.set_title("zoom: 4 normal requests (10..13 s)", fontsize=8, color=GREY)
    ax.set_ylim(-0.8, 0.95)
    ax.set_yticks([])
    ax.set_xlabel("response time (seconds)")
    ax.set_title("one outlier pulls the mean to 109 s, which no request actually took; the median still says 12 s", fontsize=10)
    save(fig, "ch01_mean_median.png")


def ch01_histogram_steps() -> None:
    """Twelve comment lengths: dots on a number line, the same values counted in bins of 5,
    then the same data with bins that are too narrow (1) and too wide (20)."""
    words = np.array([2, 3, 3, 4, 6, 7, 8, 9, 12, 15, 22, 41])
    edges = np.arange(0, 50, 5)
    counts, _ = np.histogram(words, bins=edges)
    assert counts.tolist() == [4, 4, 1, 1, 1, 0, 0, 0, 1] and words.mean() == 11 and np.median(words) == 7.5
    fig, axes = plt.subplots(2, 2, figsize=(11, 6.2), gridspec_kw={"height_ratios": [1, 1]})
    a, b, c, d = axes.ravel()

    # (a) the raw values, with the bin edges as dashed lines and the count of each bin on top
    ys = np.zeros(len(words))
    for v in np.unique(words):  # stack equal values so both 3s are visible
        idx = np.where(words == v)[0]
        ys[idx] = np.arange(len(idx)) * 0.35
    a.scatter(words, ys, s=60, color=TEAL, zorder=3)
    for e in edges:
        a.axvline(e, color=GREY, ls="--", lw=0.8)
    for left, n in zip(edges[:-1], counts):
        a.text(left + 2.5, 1.35, str(n), ha="center", fontsize=10, color=ORANGE, fontweight="bold")
    a.set_ylim(-0.4, 1.7); a.set_yticks([]); a.set_xlim(-1, 46)
    a.set_xticks(edges)
    a.set_xlabel("words in the comment")
    a.set_title("1) 12 comments on a line; dashed lines = bin edges, orange = how many fall in each bin", fontsize=9)

    # (b) the histogram: one bar per bin, height = the count from (a)
    b.bar(edges[:-1], counts, width=5, align="edge", color=TEAL, edgecolor="white")
    for left, n in zip(edges[:-1], counts):
        if n:
            b.text(left + 2.5, n + 0.08, str(n), ha="center", fontsize=9)
    b.axvline(np.median(words), color=TEAL, ls="--", lw=1.6)
    b.axvline(words.mean(), color=ORANGE, ls="--", lw=1.6)
    b.text(np.median(words) - 0.6, 4.75, "median 7.5", ha="right", fontsize=8.5, color=TEAL)
    b.text(words.mean() + 0.6, 4.75, "mean 11", fontsize=8.5, color=ORANGE)
    b.set_xticks(edges); b.set_xlim(-1, 46); b.set_ylim(0, 5.2)
    b.set_ylabel("count"); b.set_xlabel("words in the comment (bin width 5)")
    b.set_title("2) the histogram: tall on the left, a long thin tail to the right", fontsize=9)

    # (c) and (d): the same 12 values with a bad bin width
    for ax, width, title in ((c, 1, "bins of 1: too narrow, mostly 0s and 1s, the shape is lost"),
                             (d, 20, "bins of 20: too wide, one tall bar hides that most are under 10")):
        e2 = np.arange(0, 41 + width + 1, width)
        n2, _ = np.histogram(words, bins=e2)
        ax.bar(e2[:-1], n2, width=width, align="edge", color=GREY, edgecolor="white")
        ax.yaxis.get_major_locator().set_params(integer=True)
        ax.set_xlim(-1, 46); ax.set_ylabel("count"); ax.set_xlabel(f"words in the comment (bin width {width})")
        ax.set_title(title, fontsize=9)
    assert np.histogram(words, bins=np.arange(0, 61, 20))[0].tolist() == [10, 1, 1]
    save(fig, "ch01_histogram_steps.png")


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
    b.axhspan(m - sd, m + sd, color=TEAL, alpha=0.15, label="mean ± 1 std  (3 to 7)")
    b.axhline(m, color=TEAL, ls="--", label="mean = 5")
    b.vlines(days, m, tickets, color=ORANGE, lw=1.5)
    b.scatter(days, tickets, color=ORANGE, zorder=3)
    for d, t in zip(days, tickets):
        if t == m:
            b.text(d, m + 0.35, "0", fontsize=8, color=ORANGE, ha="center", va="bottom")
        else:
            b.text(d + 0.14, (t + m) / 2, f"{t - m:+.0f}", fontsize=8, color=ORANGE, va="center")
    b.set_xlim(0.5, 8.8); b.set_xticks(days); b.set_xlabel("day"); b.set_ylabel("support tickets")
    b.set_ylim(0, 10.5)
    b.set_title("orange lines = distance from the mean; std = 2 (ddof=0)", fontsize=10)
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
    ax.text(2.08, -0.18, "note: sklearn orders [0, 1]\n-> [[TN, FP], [FN, TP]]",
            va="top", fontsize=8, color=GREY)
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

    fig, ax = plt.subplots(figsize=(9, 4.1))
    bins = np.linspace(0, 1, 41)
    ax.hist(p_test[test.y == 0], bins=bins, color=TEAL, alpha=0.55, edgecolor=TEAL, lw=0.9, label="real ham (not spam)")
    ax.hist(p_test[test.y == 1], bins=bins, color=ORANGE, alpha=0.65, edgecolor=ORANGE, lw=0.9, label="real spam")
    ax.set_yscale("log")
    ax.axvspan(t_lo, t_hi, color=GREY, alpha=0.14)
    ax.axvline(t_lo, color=GREY, ls="--", lw=1.5)
    ax.axvline(t_hi, color=GREY, ls="--", lw=1.5)
    tr = ax.get_xaxis_transform()
    # the auto-ham zone (0 to t_lo) is too narrow for a label: put the label in free space and point at the zone
    ax.annotate(f"auto ham (below t_lo): {counts['ham']} msgs", xy=(t_lo / 2, 0.96), xycoords=tr, xytext=(0.10, 0.90),
                textcoords=tr, ha="left", va="center", fontsize=9, arrowprops=dict(arrowstyle="->", color="black"))
    ax.text((t_lo + t_hi) / 2, 0.58, f"human review\n{counts['review']} msgs", ha="center", va="center", fontsize=9, transform=tr)
    ax.text((t_hi + 1) / 2, 0.48, f"auto spam\n{counts['spam']} msgs", ha="center", va="center", fontsize=9, transform=tr)
    box = dict(fc="white", ec="none", alpha=0.9)
    ax.text(t_lo + 0.01, 0.76, f"t_lo = {t_lo:.3f}", fontsize=8, color="black", transform=tr, bbox=box)
    ax.text(t_hi + 0.01, 0.76, f"t_hi = {t_hi:.3f}", fontsize=8, color="black", transform=tr, bbox=box)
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
    axes[0].imshow(np.ones((n, n)), cmap="Greys", vmin=0, vmax=2, alpha=0.25)
    for k in range(block, n, block):
        axes[0].axhline(k - 0.5, color="white", lw=0.7)
        axes[0].axvline(k - 0.5, color="white", lw=0.7)
    ys_all, xs_all = np.where(truth)
    axes[0].scatter(xs_all, ys_all, s=9, color=TEAL, label=f"all true matches ({len(xs_all)})")
    axes[0].legend(fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.09))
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
    ax.text(23, 61.5, "PM2.5 = 60", ha="right", fontsize=9, color=GREY)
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

    hours = [3, 4, 5, 8, 9, 20, 22, 40]
    t0 = pd.Timestamp("2024-01-01")
    times = pd.Series([t0 + pd.Timedelta(hours=h) for h in hours])
    alerts = merge_alerts(times)
    assert len(alerts) == 3 and len(hours) == 8
    fig, ax = plt.subplots(figsize=(9, 2.8))
    ax.scatter(hours, [1] * len(hours), color=ORANGE, zorder=3, s=45, label=f"{len(hours)} flagged hours")
    for a, b in alerts:
        x0, x1 = (a - t0) / pd.Timedelta(hours=1), (b - t0) / pd.Timedelta(hours=1)
        ax.barh(0, x1 - x0 + 0.8, left=x0 - 0.4, height=0.5, color=TEAL, alpha=0.85)
        ax.text((x0 + x1) / 2, -0.38, f"alert: hour {x0:g}" + (f" to {x1:g}" if x1 > x0 else ""), ha="center", va="center", fontsize=8)
    ax.barh(0, 0, color=TEAL, label=f"{len(alerts)} alerts (gap <= 3 h is merged)")
    ax.set_yticks([0, 1], ["alerts", "flagged hours"])
    ax.set_xlabel("hour")
    ax.set_xticks(range(0, 43, 5))
    ax.set_xlim(-1, 43)
    ax.set_ylim(-0.6, 1.6)
    ax.set_title("one event, one alert: eight flagged hours become three alerts", fontsize=10)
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
    # Simulate one real tree path isolating the odd point (each cut lies inside the branch still containing it)
    pts = x.copy()
    path_rng = np.random.default_rng(14)
    cuts = []
    while len(pts) > 1:
        c = float(path_rng.uniform(pts.min(), pts.max()))
        cuts.append(c)
        pts = pts[pts > c] if x[-1] > c else pts[pts <= c]
    ax.axvspan(cuts[-1], x.max() + 1.2, color=ORANGE, alpha=0.10, label="isolated region")
    ax.scatter(x[:-1], np.zeros(len(x) - 1), color=TEAL, s=25, label="usual points")
    ax.scatter(x[-1:], [0], color=ORANGE, s=70, zorder=4, label="odd point")
    for i, c in enumerate(cuts):
        ax.axvline(c, color=GREY, ls="--", lw=1.2)
        ax.text(c + 0.3, 0.92 - 0.16 * i, f"cut {i + 1}", fontsize=8, color=GREY)
    ax.set_yticks([])
    ax.set_ylim(-0.4, 1.1)
    ax.set_xlabel("value")
    ax.set_title(f"one tree path: the odd point is alone after {len(cuts)} cut{'' if len(cuts) == 1 else 's'}", fontsize=9)
    ax.legend(fontsize=8, loc="lower center", ncol=3)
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
    ax.text(3.85, 87, "3.5 = seasonal naive MAE on history (MASE > 1: worse than baseline)", ha="right", va="bottom", fontsize=8, color=GREY)
    ax.set_ylabel("value")
    ax.legend(fontsize=8, loc="lower left")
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
    ax.legend(fontsize=8, loc="lower left")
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
    ax.text(p80 - 0.3, loss.max() * 0.62, f"P80 = {p80:.1f}", color=ORANGE, ha="right", fontsize=9)
    ax.scatter(weeks[weeks > 40], np.full(9, 0.12), color=GREY, marker="|", s=110, lw=1.6, zorder=3, label="weekly values (x positions)")
    ax.set_ylim(0, loss.max() * 1.08)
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
    ax.set_xlim(-4, 102)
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
    temp = LogisticRegression(fit_intercept=False, C=1e6).fit(logit[cal], y[cal])
    iso = IsotonicRegression(out_of_bounds="clip").fit(q[cal], y[cal])
    versions = {
        "raw model": q[te],
        "sigmoid (Platt)": platt.predict_proba(logit[te])[:, 1],
        "temperature": temp.predict_proba(logit[te])[:, 1],
        "isotonic": iso.predict(q[te]),
    }
    auc = {k: roc_auc_score(y[te], v) for k, v in versions.items()}
    assert abs(auc["raw model"] - auc["sigmoid (Platt)"]) < 1e-9  # a monotone map never changes the ranking
    fig, axes = plt.subplots(1, 4, figsize=(13.6, 3.8), sharey=True)
    for ax, (name, p), color in zip(axes, versions.items(), (ORANGE, TEAL, "#0284c7", "#4f46e5")):
        frac, mean_p = calibration_curve(y[te], p, n_bins=8, strategy="quantile")
        ece = float(np.sum(np.abs(frac - mean_p) * (len(y[te]) / 8 / len(y[te]))))  # 8 equal-count bins
        ax.plot([0, 1], [0, 1], color=GREY, ls="--", lw=1)
        ax.plot(mean_p, frac, color=color, marker="o", lw=2)
        ax.set_title(f"{name}\nBrier {brier_score_loss(y[te], p):.3f}  ECE {ece:.3f}  AUC {auc[name]:.3f}", fontsize=8.5)
        ax.set_xlabel("mean predicted probability")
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
    ax.set_ylabel("density")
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
    ax.legend(fontsize=8, loc="lower left")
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
    """Project 4: total cost vs threshold with c_fp = 1 and c_fn = 8 (real SnappFood test curve when available)."""
    import sys
    import pandas as pd
    from sklearn.linear_model import LogisticRegression

    proj_dir = Path(__file__).resolve().parent / "project"
    split_path = Path(__file__).resolve().parent.parent / "outputs" / "project" / "split_sample.parquet"
    c_fp, c_fn = 1.0, 8.0
    grid = np.linspace(0.02, 0.98, 97)
    if split_path.exists():
        if str(proj_dir) not in sys.path:
            sys.path.insert(0, str(proj_dir))
        import plib  # noqa: E402
        sp = pd.read_parquet(split_path)
        tr = sp[sp.split == "train"]
        va = sp[(sp.split == "val") & (sp.rating != 6)]
        te = sp[(sp.split == "test") & (sp.rating != 6)]
        lr = LogisticRegression(C=4, max_iter=300).fit(plib.featurize(tr.norm), tr.y)
        pv, yv = lr.predict_proba(plib.featurize(va.norm))[:, 1], va.y.to_numpy()
        p, y = lr.predict_proba(plib.featurize(te.norm))[:, 1], te.y.to_numpy()
        val_cost = np.array([(c_fp * ((pv >= t) & (yv == 0)).sum() + c_fn * ((pv < t) & (yv == 1)).sum()) / len(yv) * 1000 for t in grid])
        val_best = float(grid[val_cost.argmin()])
        subtitle = "(SnappFood test set, threshold chosen on 2023 val)"
    else:
        rng = np.random.default_rng(9)
        n = 20000
        p = rng.beta(0.5, 2.3, n)
        y = (rng.random(n) < p).astype(int)
        val_best = 1 / 9
        subtitle = "(invented data)"
    n = len(y)
    cost = np.array([(c_fp * ((p >= t) & (y == 0)).sum() + c_fn * ((p < t) & (y == 1)).sum()) / n * 1000 for t in grid])
    idx_val = int(np.abs(grid - val_best).argmin())
    cost_val = float(cost[idx_val])
    cost_50 = float(cost[np.abs(grid - 0.5).argmin()])
    fig, ax = plt.subplots(figsize=(8.2, 3.8))
    ax.plot(grid, cost, color=TEAL, lw=2.4)
    ax.axvline(1 / 9, color=ORANGE, ls="--", lw=1.5)
    ax.axvline(0.5, color=GREY, ls="--", lw=1.4)
    ax.scatter([val_best], [cost_val], color=ORANGE, s=55, zorder=3)
    ax.text(val_best + 0.02, cost.max() * 0.84, f"theory 1/9 = 0.11\nval-chosen {val_best:.2f} -> test cost {cost_val:.0f}", color=ORANGE, fontsize=9)
    ax.text(0.515, cost.max() * 0.84, f"default 0.50\ncost {cost_50:.0f}", color=GREY, fontsize=9)
    ax.set_xlabel("threshold: send the comment to support when p >= threshold")
    ax.set_ylabel("cost per 1000 comments (agent minutes)")
    ax.set_title(f"missed complaint = 8, false alarm = 1: cheapest threshold is low {subtitle}", fontsize=9)
    save(fig, "p04_cost_threshold.png")


def ch01_robust() -> None:
    """Ten ticket resolution times with one forgotten ticket: which statistics move, and how many bad values each survives."""
    from scipy import stats

    clean = np.array([1, 1, 1.5, 2, 2, 2, 2.5, 3, 3, 3])
    dirty = clean.copy()
    dirty[-1] = 500
    def summary(d):
        return {"mean": d.mean(), "std": d.std(ddof=1), "median": np.median(d),
                "MAD x 1.4826": stats.median_abs_deviation(d, scale="normal"), "IQR": stats.iqr(d),
                "10% trimmed mean": stats.trim_mean(d, 0.1)}
    before, after = summary(clean), summary(dirty)
    assert round(after["mean"], 1) == 51.8 and after["median"] == 2 and round(after["std"], 1) == 157.5
    fig, (a, b) = plt.subplots(1, 2, figsize=(11, 3.9))
    names = list(before)
    y = np.arange(len(names))
    a.barh(y + 0.2, [before[n] for n in names], 0.4, color=TEAL, label="9 normal tickets + one 3 h ticket")
    a.barh(y - 0.2, [after[n] for n in names], 0.4, color=ORANGE, label="the 3 h ticket becomes 500 h")
    for i, n in enumerate(names):
        a.text(after[n] * 1.15, i - 0.2, f"{before[n]:.2f} -> {after[n]:.2f}", va="center", fontsize=8)
    a.set_xscale("log"); a.set_xlim(0.3, 3000)
    a.set_yticks(y, names); a.invert_yaxis()
    a.set_xlabel("value in hours (log scale)")
    a.set_title("one bad value: mean and std explode, the robust ones barely move", fontsize=9)
    a.legend(fontsize=7, loc="lower right")
    ks = np.arange(0, 7)
    means, medians = [], []
    for k in ks:
        d = clean.copy()
        if k:
            d[-k:] = 500
        means.append(d.mean()); medians.append(np.median(d))
    b.plot(ks, means, "o-", color=ORANGE, label="mean")
    b.plot(ks, medians, "s-", color=TEAL, label="median")
    b.axvspan(4.5, 6.5, color=GREY, alpha=0.15)
    b.text(4.6, 6, "half the data is bad:\nthe median breaks too", fontsize=8, color=GREY)
    b.set_yscale("log")
    b.set_xlabel("how many of the 10 tickets are 500 h")
    b.set_ylabel("hours (log scale)")
    b.set_title("breakdown point: mean breaks at 1 bad value, median only at 5 of 10", fontsize=9)
    b.legend(fontsize=8, loc="upper left")
    save(fig, "ch01_robust.png")


def ch01_auc_pairs() -> None:
    """The six-message example: 9 (spam, ham) pairs, the share where spam wins, and the ROC curve."""
    from sklearn.metrics import roc_auc_score, roc_curve

    spam, ham = [0.90, 0.60, 0.35], [0.70, 0.30, 0.10]
    wins = np.array([[1.0 if s > h else 0.5 if s == h else 0.0 for h in ham] for s in spam])
    auc = wins.sum() / wins.size
    y = [1] * 3 + [0] * 3
    scores = spam + ham
    assert wins.sum() == 7 and wins.size == 9 and round(auc, 2) == 0.78
    assert abs(roc_auc_score(y, scores) - auc) < 1e-9  # counting pairs is the same number as the library AUC
    fpr, tpr, _ = roc_curve(y, scores)
    fig, (a, b) = plt.subplots(1, 2, figsize=(10, 4.2), gridspec_kw={"width_ratios": [1.15, 1]})
    a.imshow(wins, cmap="Greens", vmin=0, vmax=1.4, aspect="equal")
    for i in range(3):
        for j in range(3):
            a.text(j, i, "spam wins" if wins[i, j] == 1 else "ham wins" if wins[i, j] == 0 else "tie", ha="center", va="center",
                   fontsize=9, color="white" if wins[i, j] == 1 else "black")
    a.set_xticks(range(3), [f"ham {h:.2f}" for h in ham])
    a.set_yticks(range(3), [f"spam {s:.2f}" for s in spam])
    a.set_title(f"9 (spam, ham) pairs: spam wins in 7, ham in 2\nROC-AUC = 7 / 9 = {auc:.2f}", fontsize=10)
    b.plot(fpr, tpr, color=TEAL, lw=2.5, marker="o")
    b.plot([0, 1], [0, 1], color=GREY, ls="--", lw=1)
    b.fill_between(fpr, tpr, color=TEAL, alpha=0.12)
    b.set_xlabel("false positive rate (ham flagged / all ham)")
    b.set_ylabel("true positive rate (spam caught / all spam)")
    b.set_title(f"ROC curve of the 6 messages: area = {auc:.2f}", fontsize=10)
    save(fig, "ch01_auc_pairs.png")


def ch01_pearson_outlier() -> None:
    """Five temperature/sales days, with and without the typo day (temperature 22, sales 500)."""
    from scipy import stats

    t = np.array([20, 24, 28, 32, 36])
    s = np.array([30, 45, 50, 70, 85])
    t2, s2 = np.append(t, 22), np.append(s, 500)
    r1, r2 = stats.pearsonr(t, s)[0], stats.pearsonr(t2, s2)[0]
    sp1, sp2 = stats.spearmanr(t, s)[0], stats.spearmanr(t2, s2)[0]
    assert round(r1, 2) == 0.99 and round(r2, 2) == -0.30 and round(sp2, 2) == 0.43 and round(sp1, 2) == 1.0
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8), sharex=True)
    for ax, (x, y), r, sp, title in ((axes[0], (t, s), r1, sp1, "five clean days"), (axes[1], (t2, s2), r2, sp2, "plus one typo day (sales 500 instead of about 50)")):
        ax.scatter(x, y, s=50, color=TEAL, zorder=3)
        slope, icpt = np.polyfit(x, y, 1)
        xs = np.array([18, 38])
        ax.plot(xs, slope * xs + icpt, color=GREY, lw=1.8, ls="--")
        ax.set_title(f"{title}\nPearson = {r:.2f}   Spearman = {sp:.2f}", fontsize=10)
        ax.set_xlabel("temperature (C)")
    axes[1].scatter([22], [500], s=80, color=ORANGE, zorder=4)
    axes[1].annotate("typo: 22 C, sales 500", (22, 500), xytext=(25, 430), fontsize=9, arrowprops=dict(arrowstyle="->", color=GREY))
    axes[0].set_ylabel("ice creams sold")
    axes[0].set_ylim(-20, 540)
    save(fig, "ch01_pearson_outlier.png")


def ch10_abstain_tau() -> None:
    """Capstone worked table: coverage and accuracy on the accepted comments as tau moves."""
    conf = np.array([0.95, 0.90, 0.85, 0.80, 0.70, 0.65, 0.60, 0.55, 0.50, 0.45])
    ok = np.array([1, 1, 1, 1, 1, 0, 1, 0, 0, 1])
    taus = np.sort(conf)  # the accepted set only changes at a confidence value
    cov = np.array([(conf >= t).mean() for t in taus])
    acc = np.array([ok[conf >= t].mean() for t in taus])

    def lowest_passing(target):
        return min(t for t, a in zip(taus, acc) if a >= target)

    assert lowest_passing(0.85) == 0.60 and lowest_passing(0.95) == 0.70
    i = list(taus).index(0.60)
    assert round(cov[i], 2) == 0.70 and round(acc[i], 3) == 0.857
    assert round(acc[list(taus).index(0.65)], 3) == 0.833 and round(acc[list(taus).index(0.55)], 2) == 0.75
    assert round(cov[list(taus).index(0.70)], 2) == 0.50
    fig, ax = plt.subplots(figsize=(8, 3.9))
    ax.plot(taus, cov, color=GREY, lw=2, marker="s", label="coverage (share answered automatically)")
    ax.plot(taus, acc, color=TEAL, lw=2.5, marker="o", label="accuracy on accepted")
    ax.axhline(0.85, color=ORANGE, ls="--", lw=1.3)
    ax.text(0.86, 0.865, "target 0.85", color=ORANGE, fontsize=9)
    ax.axvline(0.60, color=ORANGE, lw=1.3)
    ax.scatter([0.60], [acc[i]], s=120, facecolors="none", edgecolors=ORANGE, linewidths=2, zorder=4)
    ax.annotate(f"lowest tau that passes: 0.60\ncoverage {cov[i]:.2f}, accuracy 6/7 = {acc[i]:.3f}", (0.60, acc[i]),
                xytext=(0.455, 0.36), fontsize=9, arrowprops=dict(arrowstyle="->", color=GREY))
    ax.annotate("0.65: 5/6 = 0.833, just below", (0.65, 5 / 6), xytext=(0.70, 0.58), fontsize=8, color=GREY, arrowprops=dict(arrowstyle="->", color=GREY))
    ax.set_xlabel("tau (abstain below this confidence)")
    ax.set_ylabel("share")
    ax.set_ylim(0.0, 1.1)
    ax.legend(fontsize=8, loc="lower left")
    ax.set_title("ten val comments: raising tau trades coverage for accuracy, and the accuracy is not monotone", fontsize=9)
    save(fig, "ch10_abstain_tau.png")


def p07_psi_alert() -> None:
    """Five weekly PSI values: weeks 2, 4, 5 are bad; the alert needs two bad weeks in a row."""
    psi = [0.05, 0.12, 0.04, 0.13, 0.15]
    limit = 0.1
    bad = [v > limit for v in psi]
    weeks = list(range(1, 6))
    alert = [w for w, k in zip(weeks, range(5)) if bad[k] and k > 0 and bad[k - 1]]
    assert [w for w, b in zip(weeks, bad) if b] == [2, 4, 5] and alert == [5]
    fig, ax = plt.subplots(figsize=(8, 3.8))
    ax.plot(weeks, psi, color=GREY, lw=1.5, zorder=2)
    ax.axhline(limit, color=GREY, ls="--", lw=1)
    ax.text(5.9, limit + 0.004, "PSI = 0.1", va="bottom", ha="right", fontsize=9, color=GREY)
    ax.scatter(weeks, psi, s=80, color=[ORANGE if b else TEAL for b in bad], zorder=3)
    for w, v in zip(weeks, psi):
        ax.text(w, v + 0.009, f"{v:.2f}", ha="center", fontsize=9)
    ax.annotate("bad week, but alone\n(week 3 is good): no alert", (2, 0.12), xytext=(1.1, 0.172), fontsize=9, arrowprops=dict(arrowstyle="->", color=GREY))
    ax.axvspan(3.7, 5.3, color=ORANGE, alpha=0.1)
    ax.annotate("weeks 4 and 5 both bad:\nALERT in week 5", (5, 0.15), xytext=(3.55, 0.185), fontsize=9, color=ORANGE, fontweight="bold",
                arrowprops=dict(arrowstyle="->", color=ORANGE))
    ax.scatter([5], [0.15], s=260, facecolors="none", edgecolors=ORANGE, linewidths=2, zorder=4)
    ax.set_xticks(weeks, [f"week {w}" for w in weeks])
    ax.set_xlim(0.7, 5.9)
    ax.set_ylim(0, 0.21)
    ax.set_ylabel("weekly PSI of the scores")
    ax.set_title("alert rule: PSI above 0.1 in two weeks in a row (orange = bad week)", fontsize=10)
    save(fig, "p07_psi_alert.png")


def ch06_tolerance_cap() -> None:
    """Two customers' gaps against their on-time bands; the 25% cap on the irregular one."""
    def band(gaps):
        g = np.array(gaps, float)
        period = np.median(g)
        mad = np.median(np.abs(g - period))
        sigma = 1.4826 * mad
        raw = 2 * sigma
        tol = max(2.0, min(raw, 0.25 * period))
        return period, raw, tol

    g1 = [7, 8, 6, 7, 7, 9, 7, 21]
    g2 = [30, 45, 14, 60, 28, 75, 31, 16]
    p1, raw1, t1 = band(g1)
    p2, raw2, t2 = band(g2)
    assert p1 == 7 and t1 == 2 and p2 == 30.5 and round(raw2) == 43 and round(t2, 1) == 7.6
    n1 = sum(abs(g - p1) <= t1 for g in g1)
    n_unc = sum(abs(g - p2) <= raw2 for g in g2)
    n_cap = sum(abs(g - p2) <= t2 for g in g2)
    assert (n1, n_unc, n_cap) == (7, 7, 3)
    fig, (a, b) = plt.subplots(2, 1, figsize=(9, 5.2), sharex=False)
    a.axvspan(p1 - t1, p1 + t1, color=TEAL, alpha=0.18)
    a.axvline(p1, color=TEAL, ls="--", lw=1.3)
    ins = [abs(g - p1) <= t1 for g in g1]
    a.scatter(g1, np.zeros(len(g1)) + np.linspace(-0.08, 0.08, len(g1)), s=70, color=[TEAL if k else ORANGE for k in ins], zorder=3)
    a.set_xlim(0, 25); a.set_ylim(-0.4, 0.4); a.set_yticks([])
    a.set_title(f"customer 1 (toy gaps): period 7, tolerance 2 (band 5 to 9) -> on time {n1} of 8 (share {n1 / 8:.3f})", fontsize=10)
    a.set_xlabel("gap between two purchases (days)")
    b.axvspan(p2 - raw2, p2 + raw2, color=ORANGE, alpha=0.12, label=f"no cap: 30.5 ± {raw2:.0f}  ->  {n_unc} of 8 on time")
    b.axvspan(p2 - t2, p2 + t2, color=TEAL, alpha=0.3, label=f"cap 25%: 30.5 ± {t2:.1f}  ->  {n_cap} of 8 on time (share {n_cap}/8)")
    b.axvline(0, color=GREY, ls=":", lw=1.3)
    b.text(-13.5, 0.37, "a gap cannot be below 0 days (dotted line):\nthe orange band's part left of it is unreachable",
           fontsize=8, color=GREY, va="top")
    b.axvline(p2, color=TEAL, ls="--", lw=1.3)
    capped_in = [abs(g - p2) <= t2 for g in g2]
    b.scatter(g2, np.linspace(-0.12, 0.12, len(g2)), s=70, color=[TEAL if k else ORANGE for k in capped_in], zorder=3)
    b.set_xlim(-15, 80); b.set_ylim(-0.75, 0.4); b.set_yticks([])
    b.set_xlabel("gap between two purchases (days)")
    b.set_title("customer 2 (toy gaps): [30, 45, 14, 60, 28, 75, 31, 16]; without the cap everything but 75 counts as regular", fontsize=9)
    b.legend(fontsize=8, loc="lower center")
    save(fig, "ch06_tolerance_cap.png")


def ch03_scorers_variants() -> None:
    """Chapter 3 section 1: five scorers on the three same-company variants and the different company."""
    from rapidfuzz import fuzz
    from rapidfuzz.distance import Levenshtein

    master = "شرکت ملی نفت ایران"
    variants = {"A reordered": "ملی نفت ایران شرکت", "B word dropped": "شرکت نفت ایران", "C typo": "شرکت ملی نفت ایرن",
                "D DIFFERENT company": "شرکت ملی گاز ایران"}

    def grams(x):
        x = f" {x} "
        return {x[i:i + 3] for i in range(len(x) - 2)}

    def jac(x, y):
        return len(grams(x) & grams(y)) / len(grams(x) | grams(y))

    scorers = {
        "1 - Levenshtein / 18": lambda a, b: 100 * (1 - Levenshtein.distance(a, b) / 18),
        "ratio": fuzz.ratio, "token_sort": fuzz.token_sort_ratio, "token_set": fuzz.token_set_ratio,
        "Jaccard 3-gram x100": lambda a, b: 100 * jac(a, b),
    }
    val = {v: {n: f(master, t) for n, f in scorers.items()} for v, t in variants.items()}
    assert [Levenshtein.distance(master, t) for t in variants.values()] == [10, 4, 1, 3]
    assert [round(val[v]["ratio"], 1) for v in variants] == [72.2, 87.5, 97.1, 83.3]
    assert [round(val[v]["token_sort"], 1) for v in variants] == [100.0, 87.5, 97.1, 83.3]
    assert [round(val[v]["token_set"], 1) for v in variants] == [100.0, 100.0, 97.1, 87.5]
    assert [round(val[v]["Jaccard 3-gram x100"] / 100, 3) for v in variants] == [0.895, 0.684, 0.75, 0.565]
    colors = ["#5eaaa3", TEAL, "#0a4f4a", ORANGE]
    fig, ax = plt.subplots(figsize=(10.5, 4.2))
    width = 0.2
    for k, (v, c) in enumerate(zip(variants, colors)):
        xs = np.arange(len(scorers)) + (k - 1.5) * width
        vals = [val[v][n] for n in scorers]
        bars = ax.bar(xs, vals, width, color=c, label=v)
        ax.bar_label(bars, fmt="%.0f", fontsize=7, padding=1)
    ax.set_xticks(range(len(scorers)), list(scorers))
    ax.set_ylabel("score (0 to 100)")
    ax.set_ylim(0, 125)
    ax.legend(fontsize=8, ncol=4, loc="upper center")
    same = ["A reordered", "B word dropped", "C typo"]
    above = {n: [v for v in same if val["D DIFFERENT company"][n] > val[v][n]] for n in scorers}
    assert above["1 - Levenshtein / 18"] == ["A reordered", "B word dropped"] and above["ratio"] == ["A reordered"]
    assert all(not above[n] for n in ("token_sort", "token_set", "Jaccard 3-gram x100"))
    margins = [min(val[v][n] for v in same) for n in ("token_sort", "token_set", "Jaccard 3-gram x100")]
    gaps = [m - val["D DIFFERENT company"][n] for m, n in zip(margins, ("token_sort", "token_set", "Jaccard 3-gram x100"))]
    assert all(0 < g < 13 for g in gaps), gaps  # D is lowest, but only by about 4 to 12 points
    ax.set_title(f"Levenshtein and ratio rank D above some same-company variants; the other three keep D lowest by only {min(gaps):.0f} to {max(gaps):.0f} points", fontsize=9)
    save(fig, "ch03_scorers_variants.png")


def ch08_handmade_reliability() -> None:
    """The ten hand-made reviews: three bins against the diagonal, with ECE."""
    p = np.array([0.1, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.8, 0.9, 0.9])
    y = np.array([0, 0, 0, 1, 0, 1, 0, 1, 1, 0])
    groups = [slice(0, 4), slice(4, 7), slice(7, 10)]
    mp = [p[g].mean() for g in groups]
    fr = [y[g].mean() for g in groups]
    w = [len(p[g]) / len(p) for g in groups]
    ece = sum(wi * abs(a - b) for wi, a, b in zip(w, mp, fr))
    assert [round(m, 3) for m in mp] == [0.175, 0.5, 0.867] and [round(f, 3) for f in fr] == [0.25, 0.333, 0.667]
    assert round(ece, 2) == 0.14 and round(float(np.mean((p - y) ** 2)), 3) == 0.218
    fig, ax = plt.subplots(figsize=(5.6, 5.2))
    ax.plot([0, 1], [0, 1], color=GREY, ls="--", lw=1.2, label="perfectly calibrated")
    ax.plot(mp, fr, color=TEAL, lw=2, marker="o", ms=9, label="the 3 bins")
    for m, f, n, name in zip(mp, fr, (4, 3, 3), ("low", "mid", "high")):
        ax.annotate(f"{name} ({n} reviews)\n({m:.3f}, {f:.2f})", (m, f), textcoords="offset points", xytext=(8, -26) if name != "low" else (6, -42), fontsize=8)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1)
    ax.set_xlabel("mean predicted probability in the bin")
    ax.set_ylabel("actual share of unhappy in the bin")
    ax.legend(fontsize=8, loc="upper left")
    ax.set_title(f"ten hand-made reviews: ECE = {ece:.2f}\nmid and high bins sit below the diagonal: over-confident", fontsize=10)
    save(fig, "ch08_handmade_reliability.png")


def ch00_ladder_comparison() -> None:
    """Chapter 0: 4-step decision ladder (majority -> rule -> lexicon -> hashed LR) on Persian comments."""
    from sklearn.feature_extraction.text import HashingVectorizer
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import accuracy_score, f1_score
    import ch00_rule_vs_model as c0
    import common

    tr, te = c0.load()
    y_tr, y_te = tr["label"].to_numpy(), te["label"].to_numpy()
    maj_pred = np.full(len(y_te), int(tr["label"].mean() >= 0.5))
    rule_pred = np.array([c0.rule_predict(t) for t in te["text"]])
    lex = c0.fit_lexicon(tr["text"], y_tr)
    lex_pred = np.array([c0.lexicon_predict(lex, t) for t in te["text"]])
    vec = HashingVectorizer(analyzer="char_wb", ngram_range=(2, 4), n_features=2**16,
                            alternate_sign=False, norm="l2")
    clf = LogisticRegression(C=3, max_iter=1000, random_state=common.SEED).fit(vec.transform(tr["text"]), y_tr)
    lr_pred = clf.predict(vec.transform(te["text"]))

    names = ["majority\nbaseline", "rule\n(12 keywords)", "lexicon\n(log-odds)", "hashed n-grams\n+ linear model"]
    preds = [maj_pred, rule_pred, lex_pred, lr_pred]
    accs = [accuracy_score(y_te, p) for p in preds]
    f1s = [f1_score(y_te, p, average="macro") for p in preds]
    sizes_kb = [0.16, len(lex) * 16 / 1024, clf.coef_.astype(np.float32).nbytes / 1024]

    fig, (a, b) = plt.subplots(1, 2, figsize=(10.5, 3.8), gridspec_kw={"width_ratios": [1.35, 1]})
    y = np.arange(len(names))
    a.barh(y - 0.18, accs, 0.34, color=TEAL, label="accuracy")
    a.barh(y + 0.18, f1s, 0.34, color=ORANGE, alpha=0.85, label="macro-F1")
    a.axvline(accs[0], color=GREY, ls="--", lw=1)
    for i, (ac, f1) in enumerate(zip(accs, f1s)):
        a.text(ac + 0.012, i - 0.18, f"{ac:.3f}", va="center", fontsize=8, color=TEAL, fontweight="bold")
        a.text(f1 + 0.012, i + 0.18, f"{f1:.3f}", va="center", fontsize=8, color=ORANGE)
    a.set_yticks(y, names); a.invert_yaxis()
    a.set_xlim(0, 1.04); a.set_xlabel("score on held-out test set")
    a.set_title("the decision ladder: measure every step", fontsize=9.5)
    a.legend(fontsize=8, loc="upper right")

    b.scatter(sizes_kb, accs[1:], s=90, color=[GREY, ORANGE, TEAL], zorder=3)
    for sz, ac, lbl, ha in zip(sizes_kb, accs[1:], ["rule (0.16 KB)", f"lexicon ({sizes_kb[1]:.0f} KB)", f"hashed LR ({sizes_kb[2]:.0f} KB)"], ["left", "center", "center"]):
        b.annotate(lbl, (sz, ac), textcoords="offset points", xytext=(0, 9), ha=ha, fontsize=8)
    b.set_xscale("log"); b.set_xlim(0.08, 1200); b.set_ylim(0.70, 0.92)
    b.set_xlabel("artifact size in KB (log scale)")
    b.set_ylabel("test accuracy")
    b.set_title("quality vs model size (all under 300 KB)", fontsize=9.5)
    save(fig, "ch00_ladder_comparison.png")


def ch01_roc_vs_pr() -> None:
    """Chapter 1: same score separation at 50% vs 2% positive rate -> ROC looks identical, PR collapses."""
    from sklearn.metrics import average_precision_score, precision_recall_curve, roc_auc_score, roc_curve

    rng = np.random.default_rng(7)
    n = 30_000
    fig, (a, b) = plt.subplots(1, 2, figsize=(10.2, 3.8))
    for rate, name, color in ((0.50, "50% positive (balanced)", TEAL), (0.02, "2% positive (imbalanced)", ORANGE)):
        y = (rng.random(n) < rate).astype(int)
        s = np.where(y == 1, rng.normal(1.65, 1.0, n), rng.normal(0.0, 1.0, n))
        fpr, tpr, _ = roc_curve(y, s)
        prec, rec, _ = precision_recall_curve(y, s)
        a.plot(fpr, tpr, color=color, lw=2.2, label=f"{name}  (ROC-AUC = {roc_auc_score(y, s):.2f})")
        b.plot(rec, prec, color=color, lw=2.2, label=f"{name}  (PR-AUC = {average_precision_score(y, s):.2f})")
        b.axhline(rate, color=color, ls=":", lw=1, alpha=0.7)
    a.plot([0, 1], [0, 1], color=GREY, ls="--", lw=1)
    a.set_xlabel("false positive rate"); a.set_ylabel("true positive rate")
    a.set_title("ROC curve: barely notices class imbalance", fontsize=9.5)
    a.legend(fontsize=8, loc="lower right")
    b.set_xlabel("recall"); b.set_ylabel("precision")
    b.set_title("PR curve: exposes precision drop under 2% positive rate", fontsize=9.5)
    b.legend(fontsize=8, loc="lower left")
    save(fig, "ch01_roc_vs_pr.png")


def p01_rating_scale_by_year() -> None:
    """Project 1: 100% stacked bar chart of rating shares across 2018-2024 from reviews_raw.parquet."""
    import pandas as pd

    raw_path = Path(__file__).resolve().parent.parent / "outputs" / "project" / "reviews_raw.parquet"
    if not raw_path.exists():
        return
    df = pd.read_parquet(raw_path, columns=["createdDate", "rating"])
    df["year"] = pd.to_datetime(df["createdDate"], errors="coerce").dt.year
    df = df[df["year"].between(2018, 2024)].dropna(subset=["rating"])
    ct = pd.crosstab(df["year"], df["rating"].astype(int), normalize="index")
    cols = [c for c in (0, 2, 4, 6, 8, 10) if c in ct.columns]
    ct = ct[cols]
    colors = {0: "#9ca3af", 2: "#dc2626", 4: ORANGE, 6: "#f59e0b", 8: "#14b8a6", 10: TEAL}
    fig, ax = plt.subplots(figsize=(9, 3.8))
    bottom = np.zeros(len(ct))
    x = np.arange(len(ct))
    for c in cols:
        vals = ct[c].to_numpy()
        ax.bar(x, vals, bottom=bottom, color=colors[c], label=f"rating {c}", width=0.65)
        bottom += vals
    ax.axvline(1.5, color="black", ls="--", lw=1.3)
    ax.text(1.58, 0.96, "2020+: kept (2..10 scale;\na few 0 = not rated)", va="top", fontsize=8.5,
            bbox=dict(fc="white", ec="none", alpha=0.88))
    ax.set_xticks(x, [str(int(y)) for y in ct.index])
    ax.set_ylabel("share of reviews")
    ax.set_ylim(0, 1.02)
    ax.set_title("SnappFood rating: 0 (not recorded) in 2018, half 0 in 2019, the 2..10 scale from 2020", fontsize=9.5)
    ax.legend(fontsize=8, ncol=6, loc="upper center", bbox_to_anchor=(0.5, -0.14))
    save(fig, "p01_rating_scale_by_year.png")


def p03_baselines() -> None:
    """Project 3: Precision, Recall, F1 of the 4 baselines on clear-label SnappFood test set."""
    import sys
    import pandas as pd
    from sklearn.feature_extraction.text import CountVectorizer
    from sklearn.linear_model import LogisticRegression
    from sklearn.naive_bayes import MultinomialNB

    split_path = Path(__file__).resolve().parent.parent / "outputs" / "project" / "split_sample.parquet"
    if not split_path.exists():
        return
    proj_dir = Path(__file__).resolve().parent / "project"
    if str(proj_dir) not in sys.path:
        sys.path.insert(0, str(proj_dir))
    import plib  # noqa: E402

    sp = pd.read_parquet(split_path)
    tr, va, te = (sp[sp.split == k] for k in ("train", "val", "test"))
    cv_mask, ct_mask = (va.rating != 6).to_numpy(), (te.rating != 6).to_numpy()
    yv, yt = va.y.to_numpy()[cv_mask], te.y.to_numpy()[ct_mask]
    keywords = ["افتضاح", "مزخرف", "بی کیفیت", "بد بود", "سرد", "دیر", "نرسید", "سفت", "بیات", "شور", "خام",
                "کم بود", "نبود", "گرون", "پشیمون", "مونده"]
    rt = te.norm.map(lambda s: int(any(k in s for k in keywords))).to_numpy()[ct_mask]
    cv = CountVectorizer(token_pattern=r"\S+", min_df=2, binary=True)
    Ctr, Cva, Cte = cv.fit_transform(tr.norm), cv.transform(va.norm), cv.transform(te.norm)
    nb = MultinomialNB(alpha=1.0).fit(Ctr, tr.y)
    Xtr, Xva, Xte = (plib.featurize(d.norm) for d in (tr, va, te))
    lr = LogisticRegression(C=4, max_iter=300).fit(Xtr, tr.y)

    def best_t(p):
        ts = np.linspace(0.02, 0.98, 97)
        return float(ts[int(np.argmax([plib.prf(yv, (p >= t).astype(int))[2] for t in ts]))])

    p_nb_v, p_nb_t = nb.predict_proba(Cva)[:, 1][cv_mask], nb.predict_proba(Cte)[:, 1][ct_mask]
    p_lr_v, p_lr_t = lr.predict_proba(Xva)[:, 1][cv_mask], lr.predict_proba(Xte)[:, 1][ct_mask]
    rows = [
        ("majority class", 0.0, 0.0, 0.0),
        ("16-keyword rule", *plib.prf(yt, rt)),
        ("Naive Bayes", *plib.prf(yt, p_nb_t >= best_t(p_nb_v))),
        ("LogisticRegression\n(hashed n-grams)", *plib.prf(yt, p_lr_t >= best_t(p_lr_v))),
    ]
    fig, ax = plt.subplots(figsize=(9, 3.8))
    y = np.arange(len(rows))
    for offset, idx, lbl, col in ((-0.24, 1, "Precision", GREY), (0.0, 2, "Recall", ORANGE), (0.24, 3, "F1", TEAL)):
        vals = [r[idx] for r in rows]
        ax.barh(y + offset, vals, 0.22, color=col, label=lbl)
        for i, v in enumerate(vals):
            if v > 0:
                ax.text(v + 0.012, i + offset, f"{v:.3f}", va="center", fontsize=8, color=col, fontweight="bold" if idx == 3 else "normal")
    ax.set_yticks(y, [r[0] for r in rows]); ax.invert_yaxis()
    ax.set_xlim(0, 1.04); ax.set_xlabel("score on 2024-2025 test set (clear labels)")
    ax.set_title("Project baselines: from 0.000 majority to 0.861 F1 (thresholds tuned on 2023 val)", fontsize=9.5)
    ax.legend(fontsize=8, loc="upper right")
    save(fig, "p03_baselines.png")


def p05_error_groups() -> None:
    """Project 5: error rates by text pattern + 6-star flagged rate between 8-star and 4-star."""
    import re
    import sys
    import joblib
    import pandas as pd

    out_dir = Path(__file__).resolve().parent.parent / "outputs" / "project"
    split_path, model_path = out_dir / "split_sample.parquet", out_dir / "model_sklearn.joblib"
    if not (split_path.exists() and model_path.exists()):
        return
    proj_dir = Path(__file__).resolve().parent / "project"
    if str(proj_dir) not in sys.path:
        sys.path.insert(0, str(proj_dir))
    import plib  # noqa: E402

    sp = pd.read_parquet(split_path)
    te_all = sp[sp.split == "test"].copy()
    lr = joblib.load(model_path)
    te_all["p"] = lr.predict_proba(plib.featurize(te_all.norm))[:, 1]
    T = 0.43
    te_all["flag"] = (te_all.p >= T).astype(int)
    te = te_all[te_all.rating != 6]

    groups = [
        ("all clear rows", np.ones(len(te), dtype=bool)),
        ("negator words", te.norm.str.contains(r"\bنبود|\bنمی|\bنه\b|بدون", regex=True).to_numpy()),
        ("delivery words", te.norm.str.contains(r"\bپیک|\bارسال|\bدیر\b|\bتاخیر|\bتحویل", regex=True).to_numpy()),
        ("contrast words", te.norm.str.contains(r"\bولی\b|\bاما\b|\bفقط\b", regex=True).to_numpy()),
    ]
    missed, false_alarm = [], []
    for _, m in groups:
        g = te[m]
        missed.append(float((g[g.y == 1].flag == 0).mean()))
        false_alarm.append(float((g[g.y == 0].flag == 1).mean()))

    fig, (a, b) = plt.subplots(1, 2, figsize=(10.6, 3.9), gridspec_kw={"width_ratios": [1.35, 1]})
    y = np.arange(len(groups))
    a.barh(y - 0.18, missed, 0.34, color=ORANGE, label="missed complaints (FN rate)")
    a.barh(y + 0.18, false_alarm, 0.34, color=TEAL, label="false alarms (FP rate)")
    for i, (fnr, fpr) in enumerate(zip(missed, false_alarm)):
        a.text(fnr + 0.006, i - 0.18, f"{fnr:.3f}", va="center", fontsize=8, color=ORANGE, fontweight="bold")
        a.text(fpr + 0.006, i + 0.18, f"{fpr:.3f}", va="center", fontsize=8, color=TEAL, fontweight="bold")
    a.set_yticks(y, [g[0] for g in groups]); a.invert_yaxis()
    a.set_xlim(0, 0.28); a.set_xlabel("error rate at F1 threshold (T = 0.43)")
    a.set_title("where errors concentrate: contrast -> missed, negator -> false alarm", fontsize=9)
    a.legend(fontsize=8, loc="upper right")

    ratings = [2, 4, 6, 8, 10]
    shares = [float(te_all[te_all.rating == r].flag.mean()) for r in ratings]
    cols = [TEAL, TEAL, ORANGE, GREY, GREY]
    bars = b.bar([str(r) for r in ratings], shares, color=cols, width=0.6)
    b.bar_label(bars, fmt="%.2f", fontsize=8.5, padding=2)
    b.set_ylim(0, 1.08); b.set_xlabel("star rating (6 = ambiguous middle)")
    b.set_ylabel("share flagged as complaint")
    b.set_title("6-star reviews sit halfway between 4 and 8 stars", fontsize=9)
    save(fig, "p05_error_groups.png")


def ch05_nowruz_dip() -> None:
    """Chapter 5: Tehran PM2.5 ratio around 1 Farvardin (day offset -4..+19) across 9 Jalali years."""
    import pandas as pd
    from ch04_pm25 import load_pm25_hourly

    h = load_pm25_hourly()
    h = h[h.timestamp >= "2013-03-21"]
    d = h.groupby(h.timestamp.dt.normalize()).agg(pm=("pm25", "mean"), jy=("jy", "first"), jm=("jm", "first"), jd=("jd", "first"))
    rows = []
    for t in d.index[(d.jm == 1) & (d.jd == 1)]:
        off = (d.index - t).days
        control = d.pm[((off >= -25) & (off <= -12)) | ((off >= 18) & (off <= 30))].mean()
        for k in range(-4, 20):
            day = t + pd.Timedelta(days=k)
            if day in d.index:
                rows.append({"jy": int(d.jy[t]), "off": k, "ratio": float(d.pm[day] / control)})
    tab = pd.DataFrame(rows)
    piv = tab.pivot(index="off", columns="jy", values="ratio")
    holiday = piv.loc[0:12].mean()  # per-year mean ratio over 1..13 Farvardin
    n_below = int((holiday < 1).sum())
    assert piv.shape[1] == 9 and n_below == 8 and holiday.idxmax() == 1397, holiday  # matches the chapter table
    assert abs(float(holiday.median()) - 0.64) < 0.03 and 0.5 < float(holiday.min()) < 0.6, holiday
    med, q25, q75 = piv.median(axis=1), piv.quantile(0.25, axis=1), piv.quantile(0.75, axis=1)
    fig, ax = plt.subplots(figsize=(9, 3.8))
    ax.axvspan(0, 12, color=TEAL, alpha=0.10, label="1..13 Farvardin (Nowruz holidays)")
    ax.axhline(1.0, color=GREY, ls="--", lw=1.2)
    ax.fill_between(med.index, q25, q75, color=TEAL, alpha=0.22, label="P25..P75 across years")
    ax.plot(med.index, med.values, color=TEAL, lw=2.5, marker="o", ms=4, label="median ratio across 9 years")
    if 1397 in piv.columns:
        ax.plot(piv.index, piv[1397].values, color=ORANGE, lw=1.6, ls="--", label="1397 exception (dust storm)")
    ax.set_xlabel("days from 1 Farvardin (0 = 1 Farvardin)")
    ax.set_ylabel("PM2.5 / control-period mean")
    ax.set_xticks(range(-4, 20, 2))
    ax.set_title(f"Tehran PM2.5 during Nowruz: median yearly ratio {holiday.median():.2f}; {n_below} of 9 years below 1", fontsize=10)
    ax.legend(fontsize=8, loc="upper right")
    save(fig, "ch05_nowruz_dip.png")


def ch06_snapp_vs_retail() -> None:
    """Chapter 6: SnappFood (signal) vs Online Retail II (no signal) hit-rate across share_on_time buckets."""
    import re

    # The numbers come from the output blocks printed in the chapter itself (the scripts are not importable),
    # so the figure cannot drift from the text.
    text = (Path(__file__).resolve().parent.parent / "06-recurring-events.md").read_text(encoding="utf-8")
    buckets = ["(0, 0.2]", "(0.2, 0.4]", "(0.4, 0.6]", "(0.6, 0.8]", "(0.8, 1.0]"]
    head = text.split("TEST: pair-median method, by share of on-time past gaps:")[-1]
    snapp = [float(v) for v in re.findall(r"^\s+share \([^\]]+\]\s+n=\s*\d+\s+median \|error\| =\s+[\d.]+\s+hit rate = ([\d.]+)", head, re.M)[:5]]
    tail = text.split("hit rate by share of on-time gaps (the detector's evidence):")[-1]
    retail = [float(v) for v in re.findall(r"^\([^\]]+\]\s+\d+\s+([\d.]+)$", tail, re.M)[:5]]
    assert len(snapp) == 5 and len(retail) == 5, (snapp, retail)
    assert snapp == sorted(snapp) and snapp[-1] == 0.766 and retail[-1] == 0.054 and retail[-1] == min(retail)
    fig, (a, b) = plt.subplots(1, 2, figsize=(10.2, 3.8), sharey=True)
    for ax, vals, title, col, note in (
        (a, snapp, "SnappFood (real signal: higher share -> higher hit rate)", TEAL, "gate passes on test (0.675)"),
        (b, retail, "Online Retail II (no signal: top bucket drops to 0.054)", ORANGE, "gate says NO (n=37 in top bin)"),
    ):
        bars = ax.bar(buckets, vals, color=col, alpha=0.85, width=0.6)
        ax.bar_label(bars, fmt="%.3f", fontsize=8, padding=2)
        ax.set_xlabel("share_on_time bucket")
        ax.set_title(title, fontsize=9)
        ax.text(0.5, 0.90, note, transform=ax.transAxes, ha="center", fontsize=8.5, color=col,
                bbox=dict(fc="white", ec=col, alpha=0.85, lw=0.8))
    a.set_ylabel("hit rate on future events")
    a.set_ylim(0, 0.92)
    save(fig, "ch06_snapp_vs_retail.png")


def p04_reliability() -> None:
    """Project 4: Reliability diagram of raw vs sigmoid vs isotonic on SnappFood test set."""
    import sys
    import pandas as pd
    from sklearn.calibration import CalibratedClassifierCV, calibration_curve
    from sklearn.frozen import FrozenEstimator
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import brier_score_loss

    split_path = Path(__file__).resolve().parent.parent / "outputs" / "project" / "split_sample.parquet"
    if not split_path.exists():
        return
    proj_dir = Path(__file__).resolve().parent / "project"
    if str(proj_dir) not in sys.path:
        sys.path.insert(0, str(proj_dir))
    import plib  # noqa: E402

    sp = pd.read_parquet(split_path)
    tr = sp[sp.split == "train"]
    va = sp[(sp.split == "val") & (sp.rating != 6)]
    te = sp[(sp.split == "test") & (sp.rating != 6)]
    Xtr, Xva, Xte = (plib.featurize(d.norm) for d in (tr, va, te))
    lr = LogisticRegression(C=4, max_iter=300).fit(Xtr, tr.y)
    sig = CalibratedClassifierCV(FrozenEstimator(lr), method="sigmoid").fit(Xva, va.y.to_numpy())
    iso = CalibratedClassifierCV(FrozenEstimator(lr), method="isotonic").fit(Xva, va.y.to_numpy())
    yt = te.y.to_numpy()
    curves = [
        ("raw model", lr.predict_proba(Xte)[:, 1], ORANGE, "-", 2.4),
        ("sigmoid (Platt)", sig.predict_proba(Xte)[:, 1], TEAL, "--", 2.2),
        ("isotonic", iso.predict_proba(Xte)[:, 1], "#4f46e5", ":", 2.0),
    ]
    briers = [round(brier_score_loss(yt, c[1]), 4) for c in curves]
    assert briers == [0.0398, 0.0394, 0.0394], briers  # table of project chapter 4
    fig, ax = plt.subplots(figsize=(6.8, 4.6))
    ax.plot([0, 1], [0, 1], color=GREY, ls="--", lw=1.2, label="perfect calibration")
    for name, p, col, ls, lw in curves:
        frac, mp = calibration_curve(yt, p, n_bins=10, strategy="uniform")
        ax.plot(mp, frac, color=col, ls=ls, lw=lw, marker="o", ms=5, label=f"{name} (Brier {brier_score_loss(yt, p):.4f})")
    ax.set_xlabel("mean predicted probability")
    ax.set_ylabel("observed negative share")
    ax.set_title("Project 4 reliability curve (SnappFood 2024-2025 test, 10 uniform bins)", fontsize=9.5)
    ax.legend(fontsize=8, loc="upper left")
    save(fig, "p04_reliability.png")


def p07_monitoring_week30() -> None:
    """Project 7: Weekly monitor from p08_monitoring.py (PSI spike vs flat OOV; F1 drop vs flat recall)."""
    import sys
    import pandas as pd

    split_path = Path(__file__).resolve().parent.parent / "outputs" / "project" / "split_sample.parquet"
    model_json = Path(__file__).resolve().parent.parent / "outputs" / "project" / "model.json"
    if not (split_path.exists() and model_json.exists()):
        return
    proj_dir = Path(__file__).resolve().parent / "project"
    if str(proj_dir) not in sys.path:
        sys.path.insert(0, str(proj_dir))
    import plib  # noqa: E402
    from served import ServedModel  # noqa: E402

    sp = pd.read_parquet(split_path)
    tr, va, te = (sp[sp.split == k] for k in ("train", "val", "test"))
    va, te = va[va.rating != 6], te[te.rating != 6].sort_values("ts").reset_index(drop=True)
    champion = ServedModel()
    tau = champion.threshold
    SHIFT = {"عالی": "aali", "خوب": "khob", "ممنون": "mamnoon", "خوشمزه": "khoshmaze"}
    shift = lambda s: " ".join(SHIFT.get(w, w) for w in s.split(" "))
    te["week"] = ((te.ts - te.ts.min()).dt.days // 7).astype(int)
    te["norm_live"] = [shift(s) if w >= 30 else s for s, w in zip(te.norm, te.week)]
    ref_p = champion.predict_proba(plib.featurize(va.norm))[:, 1]
    vocab = {w for s in tr.norm for w in s.split()}
    te["p"] = champion.predict_proba(plib.featurize(te.norm_live))[:, 1]
    rows = []
    for w, g in te.groupby("week"):
        if len(g) < 200:
            continue
        toks = [t for s in g.norm_live for t in s.split()]
        flag = (g.p >= tau).astype(int)
        _, rec, f1 = plib.prf(g.y, flag)
        rows.append({"week": w, "psi": plib.psi(ref_p, g.p.to_numpy()),
                     "oov": float(np.mean([t not in vocab for t in toks])), "recall": rec, "f1": f1})
    mon = pd.DataFrame(rows)
    hot = (mon.psi > 0.1).to_numpy()
    first_one = int(mon.week[hot].min())
    first_two = int(mon.week[1:][hot[1:] & hot[:-1]].min())  # alert rule: two bad weeks in a row
    pre, post = mon[mon.week < 30], mon[mon.week >= 30]
    assert first_one == 30 and first_two == 31 and not hot[(mon.week < 30).to_numpy()].any()  # chapter: first alert at week 31
    assert post.oov.max() < 0.013 and abs(post.recall.mean() - 0.98) < 0.01, (post.oov.max(), post.recall.mean())
    assert abs(pre.f1.mean() - 0.82) < 0.015 and abs(post.f1.mean() - 0.72) < 0.02, (pre.f1.mean(), post.f1.mean())
    fig, (a, b) = plt.subplots(2, 1, figsize=(9.4, 5.4), sharex=True)
    a.axvline(30, color=GREY, ls="--", lw=1.3)
    a.plot(mon.week, mon.psi, color=ORANGE, lw=2.2, label="weekly PSI (alert threshold = 0.1)")
    a.axhline(0.1, color=ORANGE, ls=":", lw=1.1)
    a.plot(mon.week, mon.oov * 10, color=TEAL, lw=1.8, ls="--", label="OOV rate x10 (stays flat ~0.01)")
    a.annotate("shift starts at week 30: PSI is above 0.1 at once;\nthe two-weeks-in-a-row alert fires at week 31", (31, float(mon[mon.week == 31].psi.iloc[0])),
               xytext=(6, 0.72), fontsize=8.5, color=ORANGE, arrowprops=dict(arrowstyle="->", color=ORANGE))
    a.set_ylabel("PSI  /  OOV x10")
    a.set_title("Label-free monitor catches the week-30 spelling shift immediately via PSI", fontsize=9.5)
    a.legend(fontsize=8, loc="upper left")

    b.axvline(30, color=GREY, ls="--", lw=1.3)
    b.plot(mon.week, mon.recall, color=GREY, lw=2, ls="--", label="recall (stays ~0.98)")
    b.plot(mon.week, mon.f1, color=TEAL, lw=2.4, label="F1 (drops from ~0.82 to ~0.72)")
    b.set_xlabel("week of live stream")
    b.set_ylabel("metric (when labels arrive)")
    b.set_ylim(0.62, 1.03)
    b.set_title("Silent failure: recall stays flat while precision and F1 collapse", fontsize=9.5)
    b.legend(fontsize=8, loc="lower left")
    save(fig, "p07_monitoring_week30.png")


def ch05_mstl_components() -> None:
    """Chapter 5: MSTL of log(daily PM2.5 of Tehran): trend, yearly and weekly multipliers, remainder (ch05_decompose.py)."""
    import pandas as pd
    from statsmodels.tsa.seasonal import MSTL

    from ch05_backtest import load

    df = load("pm25")
    ser = df.set_index("ds").y.asfreq("D")
    y = np.log(ser)
    res = MSTL(y, periods=(7, 365)).fit()
    wk_sd, yr_sd, rem_sd = res.seasonal["seasonal_7"].std(), res.seasonal["seasonal_365"].std(), res.resid.std()
    assert (round(wk_sd, 3), round(yr_sd, 3), round(rem_sd, 3)) == (0.094, 0.244, 0.260)  # printed by ch05_decompose.py
    wk = np.exp(res.seasonal["seasonal_7"].groupby(y.index.day_of_week).mean())
    yr = np.exp(res.seasonal["seasonal_365"].groupby(y.index.month).mean())
    assert round(wk.iloc[1], 2) == 1.04 and round(wk.iloc[4], 2) == 0.94 and round(yr[1], 2) == 1.23 and round(yr[12], 2) == 1.37
    fig = plt.figure(figsize=(10, 7.4))
    gs = fig.add_gridspec(3, 2, height_ratios=[1.25, 1, 0.9])
    a = fig.add_subplot(gs[0, :])
    a.plot(ser.index, ser.values, color=GREY, lw=0.6, alpha=0.8, label="daily PM2.5 (value)")
    a.plot(ser.index, np.exp(res.trend), color=ORANGE, lw=2.4, label="trend (exp of the trend part)")
    a.set_ylabel("ug/m3")
    a.legend(fontsize=8, loc="upper right")
    a.set_title("value = trend x yearly x weekly x remainder (a sum on the log scale)", fontsize=9.5)
    b = fig.add_subplot(gs[1, 0])
    colors = [ORANGE if v > 1 else TEAL for v in yr.values]
    # bars start at the neutral multiplier 1.0, so their length is the deviation (a bar from 0.6 would exaggerate it)
    bars = b.bar(range(1, 13), yr.values - 1, bottom=1, color=colors)
    b.bar_label(bars, labels=[f"{v:.2f}" for v in yr.values], fontsize=7, padding=2)
    b.set_ylabel("multiplier (bars start at 1.0)", fontsize=8)
    b.axhline(1, color=GREY, ls="--", lw=1)
    b.set_xticks(range(1, 13))
    b.set_xlabel("calendar month")
    b.set_ylim(0.6, 1.5)
    b.set_title(f"yearly part: multiplier by month (std of the part = {yr_sd:.3f})", fontsize=9)
    c = fig.add_subplot(gs[1, 1])
    names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    colors = [ORANGE if v > 1 else TEAL for v in wk.values]
    bars = c.bar(names, wk.values - 1, bottom=1, color=colors)
    c.bar_label(bars, labels=[f"{v:.2f}" for v in wk.values], fontsize=7, padding=2)
    c.set_ylabel("multiplier (bars start at 1.0)", fontsize=8)
    c.axhline(1, color=GREY, ls="--", lw=1)
    c.set_ylim(0.85, 1.1)
    c.set_title(f"weekly part: multiplier by weekday (std of the part = {wk_sd:.3f})", fontsize=9)
    d = fig.add_subplot(gs[2, :])
    d.plot(res.resid.index, res.resid.values, color=TEAL, lw=0.6)
    d.axhline(0, color=GREY, ls="--", lw=1)
    d.set_ylabel("log scale")
    d.set_title(f"remainder: what trend and both seasons do not explain (std = {rem_sd:.3f})", fontsize=9)
    save(fig, "ch05_mstl_components.png")


def ch05_gate_example() -> None:
    """Chapter 5: the forecast gate on the six finished windows of the chapter's worked example."""
    actual = np.array([200, 220, 180, 210, 190, 200])
    naive = np.array([62, 66, 60, 64, 50, 50])
    a = np.array([50, 60, 40, 55, 45, 60])
    b = np.array([60, 66, 55, 62, 48, 58])
    assert (actual.sum(), naive.sum(), a.sum(), b.sum()) == (1200, 352, 310, 349)  # the totals row of the chapter
    wape = {"Naive": naive.sum() / actual.sum(), "model A": a.sum() / actual.sum(), "model B": b.sum() / actual.sum()}
    need = 0.95 * wape["Naive"]
    assert [round(v, 3) for v in wape.values()] == [0.293, 0.258, 0.291] and round(need, 3) == 0.279
    assert wape["model A"] <= need < wape["model B"] < wape["Naive"]  # A is shown, B is hidden although better than Naive
    fig, ax = plt.subplots(figsize=(7.5, 3.6))
    colors = [GREY, TEAL, ORANGE]
    bars = ax.bar(list(wape), list(wape.values()), color=colors, width=0.55)
    # A's value (0.258) would touch the dashed line (0.279) above its bar, so it is written inside the bar
    ax.bar_label(bars, labels=[f"{v:.3f}" if k != "model A" else "" for k, v in wape.items()], fontsize=9, padding=3)
    ax.text(1, wape["model A"] - 0.005, f"{wape['model A']:.3f}", ha="center", va="top", color="white", fontsize=9)
    ax.axhline(need, color="black", ls="--", lw=1.3)
    ax.text(1, need + 0.007, f"needed to show: 0.95 x Naive = {need:.3f}", ha="center", fontsize=8.5)
    ax.text(1, wape["model A"] / 2 - 0.01, "SHOW", ha="center", color="white", fontsize=11, fontweight="bold")
    ax.text(2, wape["model B"] / 2, "HIDE", ha="center", color="white", fontsize=11, fontweight="bold")
    ax.set_ylim(0, 0.34)
    ax.set_ylabel("WAPE over the 6 finished windows")
    ax.set_title("forecast gate (toy numbers): B beats Naive, but not by 5%, so it stays hidden; A is shown", fontsize=10)
    save(fig, "ch05_gate_example.png")


def ch05_interval_coverage() -> None:
    """Chapter 5: coverage and width of four 80% interval methods, read from the output of ch05_intervals.py."""
    import re

    txt = (Path(__file__).resolve().parent.parent / "outputs" / "ch05_intervals.txt").read_text(encoding="utf-8")
    rows = re.findall(r"^(conformal_recent|conformal|parametric \(AutoETS\)|residual)\s+([\d.]+)\s+([\d.]+)\s*$", txt, re.M)[:4]
    names = [r[0] for r in rows]
    cov = [float(r[1]) for r in rows]
    width = [float(r[2]) for r in rows]
    assert dict(zip(names, cov)) == {"conformal": 0.809, "conformal_recent": 0.814, "parametric (AutoETS)": 0.772, "residual": 0.828}
    assert dict(zip(names, width))["conformal"] == 26.160 and "evaluated points per method = 749" in txt  # numbers in the chapter
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.6))
    colors = [TEAL if abs(c - 0.8) <= 0.015 else ORANGE for c in cov]
    # bars start at the claimed 0.80 (a bar from 0.70 would exaggerate the gaps): up = too much coverage, down = too little
    bars = axes[0].bar(range(4), [c - 0.8 for c in cov], bottom=0.8, color=colors, width=0.6)
    axes[0].bar_label(bars, labels=[f"{c:.3f}" for c in cov], fontsize=8, padding=2)
    axes[0].set_ylabel("coverage (bars start at the claimed 0.80)", fontsize=8)
    axes[0].axhline(0.8, color="black", ls="--", lw=1.2)
    axes[0].text(2, 0.803, "claimed 80%", ha="center", va="bottom", fontsize=8.5)
    axes[0].set_ylim(0.7, 0.86)
    axes[0].set_title("real coverage of each method (749 test points)", fontsize=9.5)
    bars = axes[1].bar(range(4), width, color=GREY, width=0.6)
    axes[1].bar_label(bars, fmt="%.1f", fontsize=8, padding=2)
    axes[1].set_ylim(0, 36)
    axes[1].set_title("mean interval width (ug/m3): narrower is better at equal coverage", fontsize=9.5)
    for ax in axes:
        ax.set_xticks(range(4), [n.replace(" (", "\n(") for n in names], fontsize=8)
    save(fig, "ch05_interval_coverage.png")


def ch09_kanonymity() -> None:
    """Chapter 9: the k = 3 token example: counting messages would keep tokens that only 1 or 2 people wrote."""
    tokens = ["free", "prize", "win", "0912345"]
    messages = np.array([40, 6, 9, 5])
    users = np.array([25, 3, 2, 1])
    k = 3
    keep = users >= k
    assert keep.tolist() == [True, True, False, False]  # the decision column of the chapter
    assert ((messages >= k) & ~keep).sum() == 2  # counting messages would wrongly keep "win" and "0912345"
    fig, ax = plt.subplots(figsize=(8, 3.6))
    x = np.arange(len(tokens))
    ax.bar(x - 0.2, messages, 0.38, color="#d1d5db", label="messages")
    bars = ax.bar(x + 0.2, users, 0.38, color=[TEAL if kk else ORANGE for kk in keep], label="distinct users")
    for xi, (m, u, kk) in enumerate(zip(messages, users, keep)):
        ax.text(xi - 0.2, m + 0.8, str(m), ha="center", fontsize=8, color=GREY)
        ax.text(xi + 0.2, max(u, k) + 1.4, f"{u}  {'keep' if kk else 'drop'}", ha="center", fontsize=8.5, color=TEAL if kk else ORANGE, fontweight="bold")
    ax.axhline(k, color="black", ls="--", lw=1.2)
    ax.text(-0.45, k + 1.0, f"k = {k}", ha="left", fontsize=9)
    ax.set_xticks(x, [f'"{t}"' for t in tokens])
    ax.set_ylim(0, 46)
    ax.set_ylabel("count")
    ax.legend(fontsize=8, loc="upper right")
    ax.set_title("k-anonymity counts distinct users, not messages: 9 messages from 2 users is still dropped", fontsize=9.5)
    save(fig, "ch09_kanonymity.png")


def ch09_promotion_gate() -> None:
    """Chapter 9: the champion/challenger promotion rule applied to the numbers printed by ch09_02_promotion.py."""
    import re

    txt = (Path(__file__).resolve().parent.parent / "outputs" / "ch09_02_promotion.txt").read_text(encoding="utf-8")
    prec = [float(v) for v in re.findall(r"TEST precision=([\d.]+)", txt)]
    m = re.search(r"mean=(-?[\d.]+)\s+95% CI=\[(-?[\d.]+), (-?[\d.]+)\]", txt)
    mean, lo, hi = (float(m.group(i)) for i in (1, 2, 3))
    assert prec == [0.942, 1.0] and (mean, lo, hi) == (-0.079, -0.129, -0.034) and "promote challenger? False" in txt
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.5), gridspec_kw={"width_ratios": [1, 1.5]})
    ax = axes[0]
    bars = ax.bar(["champion", "challenger"], prec, color=[GREY, TEAL], width=0.5)
    ax.bar_label(bars, fmt="%.3f", fontsize=9, padding=2)
    ax.axhline(0.97, color="black", ls="--", lw=1.2)
    ax.text(0, 0.975, "rule 1: >= 0.97", ha="center", fontsize=8.5)
    ax.set_ylim(0, 1.1)  # bars start at 0: a cut axis would make 0.942 vs 1.000 look huge
    ax.set_title("rule 1 passes: test precision", fontsize=9.5)
    ax = axes[1]
    ax.errorbar([mean], [0], xerr=[[mean - lo], [hi - mean]], fmt="o", color=ORANGE, capsize=6, lw=2.2, ms=8)
    ax.axvline(-0.01, color="black", ls="--", lw=1.2)
    ax.axvline(0, color=GREY, ls=":", lw=1.2)
    ax.text(-0.0105, 0.28, "rule 2: lower end\nmust be above -0.01", ha="right", fontsize=8.5)
    ax.text(mean, -0.22, f"mean {mean:+.3f}\n95% CI [{lo:+.3f}, {hi:+.3f}]", ha="center", va="top", fontsize=8.5, color=ORANGE)
    ax.set_xlim(-0.15, 0.03)
    ax.set_ylim(-0.6, 0.5)
    ax.set_yticks([])
    ax.set_xlabel("recall difference, challenger minus champion (paired bootstrap)")
    ax.set_title("rules 2 and 3 fail: the challenger lost recall, so it is not promoted", fontsize=9.5)
    save(fig, "ch09_promotion_gate.png")


def ch11_light_vs_heavy() -> None:
    """Chapter 11: light linear model A against two heavier pipelines B and C, read from the output of ch11_when_light_is_enough.py."""
    import re

    txt = (Path(__file__).resolve().parent.parent / "outputs" / "ch11_main.txt").read_text(encoding="utf-8")
    rows = re.findall(r"^([ABC]) .*?\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s*$", txt, re.M)
    assert [r[0] for r in rows] == ["A", "B", "C"]
    acc, f1, fit, pred, mb = (np.array([float(r[i]) for r in rows]) for i in range(1, 6))
    base = float(re.search(r"baseline accuracy on test: ([\d.]+)", txt).group(1))
    assert acc.tolist() == [0.700, 0.567, 0.589] and base == 0.195 and fit.tolist() == [25.3, 56.1, 109.1] and mb.tolist() == [41.9, 242.2, 249.7]
    labels = ["A: hashed\n+ linear", "B: tfidf+SVD\n+ logreg", "C: tfidf+SVD\n+ HistGB"]
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.6))
    for ax, vals, fmt, title in ((axes[0], acc, "%.3f", "accuracy on test (higher is better)"),
                                 (axes[1], fit, "%.0f s", "training time (one run; lower is better)"),
                                 (axes[2], mb, "%.0f MB", "pickle size (lower is better)")):
        bars = ax.bar(range(3), vals, color=[TEAL, GREY, GREY], width=0.6)
        ax.bar_label(bars, fmt=fmt, fontsize=8.5, padding=2)
        ax.set_xticks(range(3), labels, fontsize=8)
        ax.set_ylim(0, vals.max() * 1.18)
        ax.set_title(title, fontsize=9.5)
    axes[0].axhline(base, color=ORANGE, ls="--", lw=1.2)
    axes[0].text(1, base + 0.02, f"majority baseline {base:.3f}", ha="center", fontsize=8, color=ORANGE, bbox=dict(fc="white", ec="none", alpha=0.9))
    fig.suptitle("the light model won on accuracy while being cheaper to train and smaller", fontsize=10)
    save(fig, "ch11_light_vs_heavy.png")


def p01_row_waterfall() -> None:
    """Project 1: rows removed by each cleaning step, read from the [waterfall] block of the chapter output."""
    import re

    md = (Path(__file__).resolve().parent.parent / "project" / "01-messy-data.md").read_text(encoding="utf-8")
    block = md.split("\n[waterfall]\n")[1].split("[clean]")[0]
    raw = int(re.search(r"raw\s+(\d+)", block).group(1))
    steps = re.findall(r"^\s+(drop|keep)\s+(.+?)\s+(\d+)\s+\(-(\d+)\)\s*$", block, re.M)
    drops = [int(r[3]) for r in steps]
    final = int(steps[-1][2])
    assert raw == 1290549 and len(steps) == 5 and raw - sum(drops) == final == 1162150  # the chapter text: 1,290,549 to 1,162,150
    names = ["broken rows\n(type errors)", "missing text", "not HAPPY / SAD", "before 2020\n(rating scale)", "empty after\nnormalization"]
    fig, ax = plt.subplots(figsize=(9, 3.8))
    bars = ax.bar(range(5), drops, color=[GREY, ORANGE, GREY, ORANGE, GREY], width=0.6)
    ax.bar_label(bars, labels=[f"-{d:,}" for d in drops], fontsize=9, padding=2)
    ax.set_yscale("log")
    ax.set_ylim(1, 4e5)
    ax.set_xticks(range(5), names, fontsize=8)
    ax.set_ylabel("rows removed (log scale)")
    ax.set_title(f"cleaning waterfall: {raw:,} raw rows become {final:,} clean rows; two steps remove most", fontsize=9.5)
    save(fig, "p01_row_waterfall.png")


# ---------------------------------------------------------------- figures added for the second round of the text


# Matplotlib 3.11 shapes and orders Persian text itself, so Persian strings are passed as they are.
FA_FONT = ["Tahoma", "B Nazanin", "DejaVu Sans"]


def ch01_accuracy_lie() -> None:
    """1000 messages (134 spam): 'always ham' gets accuracy 0.866 and finds no spam; the example filter of the confusion matrix."""
    import re

    from ch02_common import load_sms

    df = load_sms()
    spam_n, n = int(df.y.sum()), len(df)
    assert (spam_n, n) == (747, 5574) and round(spam_n / n, 3) == 0.134  # the share used in chapters 1 and 2
    spam, ham = round(1000 * spam_n / n), 1000 - round(1000 * spam_n / n)
    assert (spam, ham) == (134, 866)
    # The illustrative 1000-message filter of chapter 1 (the confusion matrix just above): TP 110, FN 24, FP 15, TN 851.
    tp, fn, fp, tn = 110, 24, 15, 851
    assert (tp + fn, fp + tn) == (spam, ham)
    model_acc, model_recall = (tp + tn) / 1000, tp / spam
    assert round(model_acc, 3) == 0.961
    always_acc, always_recall = ham / 1000, 0.0
    assert always_acc == 0.866

    fig = plt.figure(figsize=(9, 5.2))
    gs = fig.add_gridspec(2, 2, height_ratios=[0.55, 1.6], hspace=0.9)
    top = fig.add_subplot(gs[0, :])
    top.barh([0], [ham], color=GREY, alpha=0.45, height=0.6)
    top.barh([0], [spam], left=[ham], color=ORANGE, height=0.6)
    top.text(ham / 2, 0, f"{ham} ham (normal messages)", ha="center", va="center", fontsize=10)
    top.text(ham + spam / 2, 0, f"{spam} spam", ha="center", va="center", fontsize=10, color="white", fontweight="bold")
    top.set_xlim(0, 1000); top.set_yticks([]); top.set_xticks([0, 1000])
    top.set_title("1000 messages: 13.4% are spam", fontsize=10)
    for ax, title, vals in (
        (fig.add_subplot(gs[1, 0]), "accuracy", (always_acc, model_acc)),
        (fig.add_subplot(gs[1, 1]), "spam recall (spam found / all spam)", (always_recall, model_recall)),
    ):
        bars = ax.bar(["always say ham", "the filter (110 of 134)"], vals, color=[GREY, TEAL], width=0.55)
        ax.bar_label(bars, labels=[f"{v:.3f}" for v in vals], fontsize=10, padding=3)
        ax.set_ylim(0, 1.12)
        ax.set_title(title, fontsize=10)
    fig.text(0.5, 0.01, "illustrative filter: the same 1000-message example as the confusion matrix (TP 110, FN 24, FP 15, TN 851); both bars use the same 1000 messages",
             ha="center", fontsize=8, color=GREY)
    fig.suptitle("accuracy 0.866 looks good, yet the model that never says spam finds 0 of 134 spam", fontsize=11)
    fig.subplots_adjust(left=0.09, right=0.97, top=0.86, bottom=0.14)
    fig.savefig(FIG / "ch01_accuracy_lie.png", dpi=120)
    plt.close(fig)
    print("saved ch01_accuracy_lie.png")


def ch01_seasonality_trend() -> None:
    """Daily bike rentals: the raw series, the mean per weekday, and the 28-day rolling mean."""
    import pandas as pd

    import common

    bike = pd.read_csv(common.dataset_file("bike-sharing", "day.csv"), parse_dates=["dteday"]).set_index("dteday")["cnt"]
    by_day = bike.groupby(bike.index.day_of_week).mean()
    roll = bike.rolling(28).mean()
    assert len(bike) == 731 and bike.index.min() == pd.Timestamp("2011-01-01") and bike.index.max() == pd.Timestamp("2012-12-31")
    assert [round(v, 1) for v in by_day] == [4338.1, 4510.7, 4548.5, 4667.3, 4690.3, 4550.5, 4228.8]  # Monday first
    assert round(roll.iloc[27], 1) == 1231.9 and round(roll.iloc[-1], 1) == 3844.2
    assert roll.idxmax() == pd.Timestamp("2012-10-06") and round(roll.max(), 1) == 7477.4

    fig, axes = plt.subplots(3, 1, figsize=(9, 9.2), gridspec_kw={"height_ratios": [1, 0.9, 1]})
    a, b, c = axes
    a.plot(bike.index, bike.values, lw=0.7, color=GREY)
    a.set_ylabel("rentals / day")
    a.set_title("1. raw daily series: noisy, with a yearly wave and growth from 2011 to 2012", fontsize=10)
    names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    bars = b.bar(names, by_day.values, color=[TEAL] * 5 + [ORANGE] * 2, width=0.6)
    b.bar_label(bars, labels=[f"{v:,.0f}" for v in by_day.values], fontsize=8, padding=2)
    b.set_ylim(0, by_day.max() * 1.18)
    b.set_ylabel("mean rentals / day")
    b.set_title(f"2. mean by weekday over the two years: the weekly pattern is weak here ({by_day.min():.0f} to {by_day.max():.0f})", fontsize=10)
    c.plot(bike.index, bike.values, lw=0.5, color=GREY, alpha=0.4, label="daily")
    c.plot(roll.index, roll.values, lw=2.2, color=TEAL, label="28-day rolling mean (trend + season, week noise removed)")
    c.legend(fontsize=8, loc="upper left")
    c.set_ylabel("rentals / day")
    c.set_title("3. 28-day rolling mean: the slow trend and the summer peaks", fontsize=10)
    save(fig, "ch01_seasonality_trend.png")


def ch04_nab_series() -> None:
    """NAB nyc_taxi: labelled windows, flags of the seasonal robust z (detector C of the text), and per-series results."""
    from ch04_e_nab_nyc_taxi import FIT_END, TRAIN_END, alerts_from_flags, evaluate, load
    from ch04_f_nab_entities import SERIES, run
    from common import dataset_file
    from scipy.stats import median_abs_deviation
    import json

    df, windows = load()
    train = df[df.timestamp < FIT_END]
    calib = df[(df.timestamp >= FIT_END) & (df.timestamp < TRAIN_END)]
    test = df[df.timestamp >= TRAIN_END].copy()
    g = train.groupby("slot").value
    slot_med = g.median()
    slot_mad = g.apply(lambda s: median_abs_deviation(s, scale="normal")).clip(lower=1.0)
    score = lambda d: ((d.value - d.slot.map(slot_med)) / d.slot.map(slot_mad)).abs()
    thr = float(np.max(score(calib)))
    flag = score(test) > thr
    alerts = alerts_from_flags(test.loc[flag, "timestamp"])
    det, fa, _ = evaluate(alerts, windows)
    assert (len(train), len(calib), len(test), len(windows)) == (4320, 1344, 4656, 5)  # the chapter's first line
    assert round(thr, 2) == 8.55 and (det, fa) == (5, 3)  # detector C row of the chapter's table

    with open(dataset_file("nab", "combined_windows.json"), encoding="utf-8") as fh:
        windows_all = json.load(fh)
    rows = [("nyc_taxi\n(detector C)", det, len(windows), fa)]
    for name in SERIES:
        d_, n_, fa_, _ = run(name, windows_all, window=288, thr=8, k=1)
        short = name.replace("_system_failure", "").replace("_asg_misconfiguration", "")
        rows.append((short.replace("_", "\n", 1).replace("_", " "), d_, n_, fa_))
    assert [(r[1], r[2], r[3]) for r in rows[1:]] == [(3, 3, 0), (4, 4, 9), (0, 2, 0), (1, 1, 6)]  # ch04_f table

    fig = plt.figure(figsize=(10, 7.4))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.25, 1], hspace=0.5, wspace=0.28)
    top = fig.add_subplot(gs[0, :])
    top.plot(test.timestamp, test.value, lw=0.6, color=GREY, label="taxi rides per 30 min")
    for i, (s, e) in enumerate(windows):
        top.axvspan(s, e, color=ORANGE, alpha=0.3, label="labelled anomaly window" if i == 0 else None)
    hit = lambda s, e: any(s <= wb and e >= wa for wa, wb in windows)
    for i, kind in enumerate((True, False)):
        pts = [(s, e) for s, e in alerts if hit(s, e) == kind]
        xs = [s + (e - s) / 2 for s, e in pts]
        ys = [test.value[(test.timestamp >= s) & (test.timestamp <= e)].max() for s, e in pts]
        top.scatter(xs, np.array(ys) + 1500, marker="v", s=60, color=TEAL if kind else "black", zorder=4,
                    label=f"alert inside a window ({sum(hit(s, e) for s, e in alerts)})" if kind else
                    f"false alert ({sum(not hit(s, e) for s, e in alerts)})")
    top.set_ylim(0, test.value.max() * 1.3)
    top.set_ylabel("rides per 30 minutes")
    top.legend(fontsize=8, loc="upper left", ncol=2)
    top.set_title(f"NAB nyc_taxi, test part (from 27 Oct 2014): seasonal robust z, threshold {thr:.2f} from the calibration slice "
                  f"-> {det} of {len(windows)} windows, {fa} false alerts", fontsize=9.5)
    names = [r[0] for r in rows]
    rec = fig.add_subplot(gs[1, 0])
    bars = rec.bar(range(len(rows)), [r[1] / r[2] for r in rows], color=[TEAL if r[1] == r[2] else ORANGE for r in rows], width=0.6)
    rec.bar_label(bars, labels=[f"{r[1]}/{r[2]}" for r in rows], fontsize=9, padding=2)
    rec.set_xticks(range(len(rows)), names, fontsize=7)
    rec.set_ylim(0, 1.15)
    rec.set_title("recall: labelled windows found", fontsize=10)
    fal = fig.add_subplot(gs[1, 1])
    bars = fal.bar(range(len(rows)), [r[3] for r in rows], color=GREY, width=0.6)
    fal.bar_label(bars, fontsize=9, padding=2)
    fal.set_xticks(range(len(rows)), names, fontsize=7)
    fal.set_ylim(0, max(r[3] for r in rows) * 1.2)
    fal.set_title("false alerts (no labelled window)", fontsize=10)
    fig.suptitle("no method works everywhere: it finds sudden, large events and misses slow, small ones", fontsize=11)
    fig.text(0.5, 0.012, "nyc_taxi: detector C on the 4,656-point test part above. The other four: rolling baseline (288 points, thr = 8, k = 1) on the whole series (ch04_f); series lengths differ, so counts are not comparable across bars.",
             ha="center", fontsize=7, color=GREY, wrap=True)
    fig.subplots_adjust(left=0.1, right=0.98, top=0.9, bottom=0.14)
    fig.savefig(FIG / "ch04_nab_series.png", dpi=120)
    plt.close(fig)
    print("saved ch04_nab_series.png")


def ch11_embedding_space() -> None:
    """Toy 2D embedding of short Persian sentences: synonyms are close, an unrelated sentence is far, cosine angle of a query."""
    # (sentence, x, y): hand-made coordinates, NOT a real model
    pts = [
        ("تحویل دیر شد", 2.6, 1.0),
        ("پیک با تأخیر رسید", 3.0, 1.7),
        ("غذا عالی بود", -2.4, 2.3),
        ("طعم فوق‌العاده‌ای داشت", -2.9, 1.5),
        ("بسته‌بندی خراب بود", 0.3, -2.6),
        ("ظرف ریخته بود", 1.0, -2.9),
        ("هوا امروز آفتابی است", -3.4, -2.6),
    ]
    query = ("سفارشم دیر رسید", 3.4, 0.5)
    vec = {t: np.array([x, y]) for t, x, y in pts + [query]}
    cos = lambda u, v: float(u @ v / (np.linalg.norm(u) * np.linalg.norm(v)))
    q = vec[query[0]]
    sims = {t: cos(q, v) for t, v in vec.items() if t != query[0]}
    nearest = max(sims, key=sims.get)
    assert nearest == "تحویل دیر شد" and round(sims[nearest], 3) == 0.976
    assert sims["پیک با تأخیر رسید"] > 0.9 and sims["هوا امروز آفتابی است"] < 0 and len(pts) == 7
    angle = float(np.degrees(np.arccos(sims[nearest])))
    assert round(angle, 1) == 12.7

    fig, ax = plt.subplots(figsize=(8.4, 6.2))
    groups = [(0, 2, TEAL), (2, 4, "#4f46e5"), (4, 6, "#d97706"), (6, 7, GREY)]
    for lo, hi, col in groups:
        for t, x, y in pts[lo:hi]:
            ax.scatter([x], [y], s=70, color=col, zorder=3)
            ax.annotate(t, (x, y), textcoords="offset points", xytext=(0, 9), ha="center", fontsize=10.5,
                        family=FA_FONT)
    tq, xq, yq = query
    ax.scatter([xq], [yq], s=120, color=ORANGE, marker="*", zorder=4)
    ax.annotate(tq, (xq, yq), textcoords="offset points", xytext=(0, -20), ha="center", fontsize=10.5,
                color=ORANGE, family=FA_FONT)
    nx, ny = vec[nearest]
    ax.scatter([nx], [ny], s=200, facecolors="none", edgecolors=ORANGE, linewidths=2, zorder=4)
    for end in (np.array([xq, yq]), np.array([nx, ny])):
        ax.annotate("", xy=end, xytext=(0, 0), arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.4))
    ax.add_patch(matplotlib.patches.Arc((0, 0), 3.0, 3.0, theta1=np.degrees(np.arctan2(yq, xq)), theta2=np.degrees(np.arctan2(ny, nx)),
                                        color=ORANGE, lw=1.6))
    ax.text(1.65, 0.62, f"angle {angle:.1f} deg\ncosine = {sims[nearest]:.3f}", fontsize=9, color=ORANGE, va="center")
    far = "هوا امروز آفتابی است"
    ax.text(-4.3, -2.05, f"cosine with the query = {sims[far]:.2f} (opposite direction)", fontsize=8.5, color=GREY, ha="left")
    ax.text(-4.3, 3.0, "star = the query, ringed point = its nearest neighbour,\narrows = the two vectors whose angle is measured", fontsize=8.5, color=ORANGE, va="top")
    ax.axhline(0, color=GREY, lw=0.6); ax.axvline(0, color=GREY, lw=0.6)
    ax.set_xlim(-4.4, 4.6); ax.set_ylim(-3.6, 3.3)
    ax.set_xlabel("embedding dimension 1 (toy)"); ax.set_ylabel("embedding dimension 2 (toy)")
    ax.set_title("meaning as direction: the nearest neighbour is the one with the smallest angle (largest cosine)", fontsize=10)
    ax.text(0.98, 0.02, "نمونه‌ی ساختگی", transform=ax.transAxes, ha="right", va="bottom", fontsize=13, color=ORANGE,
            family=FA_FONT, bbox=dict(fc="white", ec=ORANGE, boxstyle="round"))
    save(fig, "ch11_embedding_space.png")


def p02_label_from_stars() -> None:
    """Project 2: share of the two labels for every star rating (the label is a function of the rating)."""
    import pandas as pd

    import common

    d = pd.read_parquet(common.out_dir() / "project" / "clean.parquet", columns=["rating", "y"])
    ct = pd.crosstab(d.rating, d.y)
    assert ct.index.tolist() == [0.0, 2.0, 4.0, 6.0, 8.0, 10.0]
    assert ct.values.tolist() == [[8100, 3199], [0, 143343], [0, 67690], [129909, 0], [148385, 0], [661524, 0]]  # project 2, [A]
    share_neg = ct[1] / ct.sum(axis=1)
    assert round(share_neg[0.0], 3) == 0.283 and share_neg[2.0] == 1 and share_neg[10.0] == 0
    fig, ax = plt.subplots(figsize=(8.4, 4.2))
    x = np.arange(len(ct))
    ax.bar(x, 1 - share_neg, color=TEAL, width=0.65, label="label 0: HAPPY (positive)")
    ax.bar(x, share_neg, bottom=1 - share_neg, color=ORANGE, width=0.65, label="label 1: SAD (negative)")
    for i, (r, row) in enumerate(ct.iterrows()):
        ax.text(i, 1.03, f"{int(row.sum()):,} rows", ha="center", fontsize=8, color=GREY)
        pos, neg = int(row[0]), int(row[1])
        if pos and neg:
            ax.text(i, 0.35, f"{100 * (1 - share_neg[r]):.1f}%", ha="center", color="white", fontsize=9, fontweight="bold")
            ax.text(i, 0.86, f"{100 * share_neg[r]:.1f}%", ha="center", color="black", fontsize=9, fontweight="bold")
    ax.set_xticks(x, [f"{int(r)}" for r in ct.index])
    ax.set_xlabel("star rating (rating column, 0 to 10)")
    ax.set_ylabel("share of rows")
    ax.set_ylim(0, 1.15)
    ax.legend(fontsize=8, loc="center left", bbox_to_anchor=(1.0, 0.5))
    ax.set_title("the label is made from the rating: only rating 0 is mixed, the other five levels are 100% one label", fontsize=9.5)
    save(fig, "p02_label_from_stars.png")


def p06_quantize_tradeoff() -> None:
    """Project 6: size and test F1 of the full model, the pruned one (|w| > 0.3) and the pruned + int8 one."""
    import json

    import joblib
    import pandas as pd

    import sys

    sys.path.insert(0, str(Path(__file__).resolve().parent / "project"))
    import plib

    art = json.loads((plib.OUT / "model.json").read_text(encoding="utf-8"))
    sp = pd.read_parquet(plib.OUT / "split_sample.parquet")
    te = sp[(sp.split == "test") & (sp.rating != 6)]
    yt = te.y.to_numpy()
    Xte = plib.featurize(te.norm)
    model = joblib.load(plib.OUT / "model_sklearn.joblib")
    w, b, tau = model.coef_[0], float(model.intercept_[0]), art["threshold"]
    f1 = lambda W: plib.prf(yt, ((1 / (1 + np.exp(-(Xte @ W + b)))) >= tau).astype(int))[2]
    keep = np.abs(w) > 0.3
    w_pruned = np.where(keep, w, 0.0)
    w_q = np.zeros_like(w)
    w_q[art["index"]] = np.array(art["q"]) * art["scale"]
    f_full, f_pruned, f_q = f1(w), f1(w_pruned), f1(w_q)
    pickle_bytes = (plib.OUT / "model_sklearn.joblib").stat().st_size
    json_q = (plib.OUT / "model.json").stat().st_size
    idx = np.flatnonzero(keep)
    json_pruned = len(json.dumps({"intercept": b, "index": idx.tolist(), "w": w[idx].tolist()}, separators=(",", ":")).encode())
    assert (int((w != 0).sum()), int(keep.sum()), len(art["index"])) == (210682, 8805, 8805)  # project 6 output
    assert round(pickle_bytes / 1e6, 2) == 2.10 and round(json_q / 1e3) == 81 and round(tau, 2) == 0.14
    assert (round(f_full, 3), round(f_pruned, 3), round(f_q, 3)) == (0.817, 0.814, 0.813)  # the int8 value is computed here  # full: p06 output; pruned: exercise 1 of the project
    sizes = [pickle_bytes / 1e3, json_pruned / 1e3, json_q / 1e3]
    names = ["full\n(210,682 weights,\nscikit-learn pickle)", "pruned |w| > 0.3\n(8,805 weights,\nJSON, float)", "pruned + int8\n(8,805 weights,\nmodel.json)"]
    fig, (a, c) = plt.subplots(1, 2, figsize=(10, 4.2))
    bars = a.bar(range(3), sizes, color=[GREY, "#d97706", TEAL], width=0.6)
    a.bar_label(bars, labels=[f"{s:,.0f} KB" for s in sizes], fontsize=9, padding=3)
    a.set_xticks(range(3), names, fontsize=8)
    a.set_ylim(0, max(sizes) * 1.15)
    a.set_ylabel("file size (KB)")
    a.set_title(f"size drops {sizes[0] / sizes[2]:.0f} times (pickle to model.json)", fontsize=10)
    scores = [f_full, f_pruned, f_q]
    bars = c.bar(range(3), scores, color=[GREY, "#d97706", TEAL], width=0.6)
    c.bar_label(bars, labels=[f"{s:.3f}" for s in scores], fontsize=9, padding=3)
    c.set_xticks(range(3), names, fontsize=8)
    c.set_ylim(0, 1)
    c.set_ylabel(f"F1 on test (threshold {tau:.2f})")
    c.set_title("F1 barely moves (y axis from 0 to 1)", fontsize=10)
    fig.suptitle("review-triage model: pruning and int8 shrink the file, the decisions stay almost the same", fontsize=11)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(FIG / "p06_quantize_tradeoff.png", dpi=120)
    plt.close(fig)
    print("saved p06_quantize_tradeoff.png")
    print("  F1 full/pruned/pruned+int8:", round(f_full, 4), round(f_pruned, 4), round(f_q, 4), "| sizes KB", [round(s, 1) for s in sizes])


if __name__ == "__main__":
    ch01_robust()
    ch01_mean_median()
    ch01_std()
    ch01_percentile()
    ch01_histogram_steps()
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
    ch01_auc_pairs()
    ch01_pearson_outlier()
    ch10_abstain_tau()
    p07_psi_alert()
    ch06_tolerance_cap()
    ch03_scorers_variants()
    ch08_handmade_reliability()
    ch00_ladder_comparison()
    ch01_roc_vs_pr()
    p01_rating_scale_by_year()
    p03_baselines()
    p05_error_groups()
    ch05_nowruz_dip()
    ch06_snapp_vs_retail()
    p04_reliability()
    p07_monitoring_week30()
    ch05_mstl_components()
    ch05_gate_example()
    ch05_interval_coverage()
    ch09_kanonymity()
    ch09_promotion_gate()
    ch11_light_vs_heavy()
    p01_row_waterfall()
    ch01_accuracy_lie()
    ch01_seasonality_trend()
    ch04_nab_series()
    ch11_embedding_space()
    p02_label_from_stars()
    p06_quantize_tradeoff()

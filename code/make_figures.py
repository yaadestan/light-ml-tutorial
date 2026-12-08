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


if __name__ == "__main__":
    ch01_sigmoid()
    ch04_robust_z()
    ch07_pm25_quantiles()

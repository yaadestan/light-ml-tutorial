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

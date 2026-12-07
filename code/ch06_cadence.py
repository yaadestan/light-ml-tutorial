"""Chapter 06 - detect a recurring cadence from a list of event dates.

The detector is plain statistics (median gap + MAD tolerance), no training needed.

Run the toy demo from the project root:  uv run python code/ch06_cadence.py
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

import numpy as np
from scipy import stats

MIN_EVENTS = 5          # fewer dates than this: we refuse to guess
MIN_PERIOD_DAYS = 5     # "every 1-4 days" is not a cadence we want to announce
MIN_TOLERANCE_DAYS = 2  # real life jitters by a couple of days (weekends, holidays)
CADENCES = {"weekly": 7.0, "biweekly": 14.0, "monthly": 30.4, "quarterly": 91.3}


@dataclass(frozen=True)
class Cadence:
    period_days: float      # median gap
    tolerance_days: float   # how far a gap may stray and still count as "on time"
    share_on_time: float    # fraction of past gaps inside the tolerance
    confidence: float       # share_on_time shrunk for small samples, in [0, 1]
    label: str              # weekly / biweekly / monthly / quarterly / every N days
    n_events: int

    def next_date(self, last: date) -> date:
        return last + timedelta(days=round(self.period_days))


def label_period(period: float) -> str:
    """Snap to a human cadence if within 15%, else say 'every N days'."""
    for name, days in CADENCES.items():
        if abs(period - days) <= 0.15 * days:
            return name
    return f"every {round(period)} days"


def cadence_stats(dates: list[date]) -> Cadence | None:
    """Gap statistics for any series with enough events (no acceptance decision yet)."""
    d = sorted(set(dates))  # one event per day
    if len(d) < MIN_EVENTS:
        return None
    gaps = np.diff([x.toordinal() for x in d]).astype(float)
    period = float(np.median(gaps))
    if period < MIN_PERIOD_DAYS:
        return None
    sigma = float(stats.median_abs_deviation(gaps, scale="normal"))  # robust std of the gaps
    tol = min(max(MIN_TOLERANCE_DAYS, 2 * sigma), max(MIN_TOLERANCE_DAYS, 0.25 * period))
    share = float(np.mean(np.abs(gaps - period) <= tol))
    n = len(gaps)
    confidence = share * n / (n + 2)  # 4 gaps -> x0.67, 10 gaps -> x0.83, 30 gaps -> x0.94
    return Cadence(period, tol, share, confidence, label_period(period), len(d))


def detect_cadence(dates: list[date], min_share: float = 0.6) -> Cadence | None:
    """Return a Cadence if the dates look regular, else None."""
    c = cadence_stats(dates)
    return c if c is not None and c.share_on_time >= min_share else None


if __name__ == "__main__":
    start = date(2025, 1, 6)
    rng = np.random.default_rng(42)

    # 1) weekly with +-1 day jitter
    weekly = [start + timedelta(days=7 * i + int(rng.integers(-1, 2))) for i in range(12)]
    # 2) monthly "on the 1st": the gaps are 28, 30, 31... not constant!
    monthly = [date(2025, m, 1) for m in range(1, 11)]
    # 3) quarterly
    quarterly = [date(2023, 1, 15), date(2023, 4, 14), date(2023, 7, 17), date(2023, 10, 16), date(2024, 1, 15), date(2024, 4, 15)]
    # 4) random purchases: should be rejected
    noise = [start + timedelta(days=int(x)) for x in np.sort(rng.choice(365, 10, replace=False))]

    for name, ds in [("weekly", weekly), ("monthly", monthly), ("quarterly", quarterly), ("noise", noise)]:
        gaps = np.diff([x.toordinal() for x in sorted(ds)]).tolist()
        c = detect_cadence(ds)
        print(f"{name:<10} gaps={[int(g) for g in gaps]}")
        if c is None:
            print("           -> no cadence (refused)")
        else:
            print(
                f"           -> {c.label}: period={c.period_days:.0f}d tol=+-{c.tolerance_days:.1f}d "
                f"on_time={c.share_on_time:.2f} confidence={c.confidence:.2f} next={c.next_date(sorted(ds)[-1])}"
            )

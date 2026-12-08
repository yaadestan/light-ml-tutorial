"""Chapter 07 - human-friendly rounding, shared by the chapter scripts."""
import numpy as np


def nice_ceiling(x: float) -> float:
    """Smallest multiple of a friendly step (1, 2 or 5 times a power of ten) that is >= x.

    The step is the largest 1/2/5 * 10^k that is <= x/10, so we overshoot by at most ~10%.
    """
    if not np.isfinite(x):  # NaN would otherwise crash deep inside (empty max()); fail early and clearly
        raise ValueError(f"nice_ceiling needs a finite number, got {x!r}")
    if x <= 0:
        return 0.0
    raw = x / 10
    exp = np.floor(np.log10(raw))
    base = raw / 10**exp  # in [1, 10)
    step = max(m for m in (1, 2, 5) if m <= base + 1e-12) * 10**exp
    return float(np.ceil(x / step - 1e-9) * step)


def checked_quantile(values, q: float) -> float:
    """np.quantile that refuses an empty slice (numpy raises a cryptic IndexError there).

    An empty window happens at the start of a walk-forward run or when a filter removes every row.
    """
    arr = np.asarray(values, dtype=float)
    arr = arr[~np.isnan(arr)]
    if arr.size == 0:
        raise ValueError("no history to take a quantile of (empty window)")
    return float(np.quantile(arr, q))

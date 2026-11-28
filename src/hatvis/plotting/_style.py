"""Shared colors and small helpers of the plotting functions."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from matplotlib import colors as mcolors

# Okabe–Ito palette (color-blind safe), the palette of the book and the logo
PALETTE = ["#0072B2", "#D55E00", "#009E73", "#CC79A7", "#E69F00", "#56B4E9", "#7F7F7F", "#F0E442"]
BRAND = "#285780"   # Pannon blue: headings, neutral marks
INK = "#1F2A36"
GRAY = "#6B7785"
LINESTYLES = ["-", "--", ":", "-."]
MARKERS = ["o", "s", "^", "D", "v", "P", "X", "h", "<", ">", "p", "*"]


def color_cycle(n: int) -> list:
    """``n`` distinct colors: the Okabe–Ito palette first, then tab20 hues."""
    if n <= len(PALETTE):
        return PALETTE[:n]
    extra = [mcolors.to_hex(plt.get_cmap("tab20")(k % 20)) for k in range(n - len(PALETTE))]
    return PALETTE + extra


def get_ax(ax=None, figsize=(6, 5)):
    if ax is None:
        _, ax = plt.subplots(figsize=figsize)
    return ax


def scale_values(values, lo: float, hi: float) -> np.ndarray:
    """Affine rescaling of values to ``[lo, hi]`` (constant input -> midpoint)."""
    v = np.asarray(values, dtype=float)
    if v.size == 0:
        return v
    mn, mx = np.nanmin(v), np.nanmax(v)
    if mx - mn < 1e-12:
        return np.full_like(v, (lo + hi) / 2)
    return lo + (hi - lo) * (v - mn) / (mx - mn)


def lighten(color, amount: float = 0.5):
    """Mix a color with white."""
    c = np.array(mcolors.to_rgb(color))
    return tuple(c + (1 - c) * amount)

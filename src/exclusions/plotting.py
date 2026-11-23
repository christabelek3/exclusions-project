"""Shared figure style: poster-ready fonts and a colorblind-safe palette.

Colors are slots 1-2 of a validated categorical palette (blue, orange), a
blue sequential ramp for heatmaps, and a blue-gray-red diverging ramp for
correlations. Convention for this project: color encodes age group
(younger = blue, older = orange); CRS status is shown with panels.
"""

import matplotlib
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap
import matplotlib.pyplot as plt

BLUE, ORANGE, RED = "#2a78d6", "#eb6834", "#e34948"
GRAY, INK, INK2, GRID, NEUTRAL = "#8a8985", "#0b0b0b", "#52514e", "#e4e3df", "#f0efec"

AGE_COLORS = {"younger": BLUE, "older": ORANGE}
AGE_LABELS = {"younger": "Younger (18-64)", "older": "Older (65-91)"}
STATUS_LABELS = {0: "CRS passers", 1: "CRS failers"}

SEQUENTIAL = LinearSegmentedColormap.from_list(
    "blue_seq", ["#fcfcfb", "#cde2fb", "#86b6ef", "#2a78d6", "#184f95", "#0d366b"])
DIVERGING = LinearSegmentedColormap.from_list("blue_red", [RED, NEUTRAL, BLUE])


def set_style(base=14):
    """Large, readable defaults with recessive axes and grid."""
    plt.rcParams.update({
        "font.size": base, "axes.titlesize": base + 2, "axes.labelsize": base + 1,
        "xtick.labelsize": base - 1, "ytick.labelsize": base - 1,
        "legend.fontsize": base - 1, "legend.frameon": False,
        "axes.edgecolor": INK2, "axes.labelcolor": INK, "text.color": INK,
        "xtick.color": INK2, "ytick.color": INK2,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": False, "grid.color": GRID, "grid.linewidth": 0.8,
        "axes.titlelocation": "left", "figure.dpi": 110, "savefig.dpi": 200,
        "savefig.bbox": "tight",
    })


def density_map(ax, xy, groups=None, colors=None, labels=None, gridsize=14, min_count=3):
    """Privacy-safe 2-D embedding plot: hexagon counts (cells with fewer than
    `min_count` respondents hidden) plus, per group, the centroid and a 1-SD
    covariance ellipse. No individual points are drawn."""
    from matplotlib.patches import Ellipse
    xy = np.asarray(xy, float)
    hb = ax.hexbin(xy[:, 0], xy[:, 1], gridsize=gridsize, cmap=SEQUENTIAL, mincnt=min_count,
                   linewidths=0.2, edgecolors="white")
    if groups is not None:
        groups = np.asarray(groups)
        for g in pd.unique(groups):
            pts = xy[groups == g]
            if len(pts) < 3:
                continue
            c = colors[g] if colors else INK
            m, cov = pts.mean(axis=0), np.cov(pts, rowvar=False)
            vals, vecs = np.linalg.eigh(cov)
            angle = np.degrees(np.arctan2(vecs[1, -1], vecs[0, -1]))
            ax.add_patch(Ellipse(m, 2 * np.sqrt(vals[-1]), 2 * np.sqrt(vals[0]), angle=angle,
                                 fill=False, edgecolor=c, lw=2.5))
            ax.plot(*m, marker="X", ms=13, color=c, mec="white", mew=1.5,
                    label=(labels or {}).get(g, g) + f" (n = {len(pts)})", ls="none")
    lo, hi = np.percentile(xy, [1, 99], axis=0)
    pad = 0.15 * (hi - lo)
    ax.set_xlim(lo[0] - pad[0], hi[0] + pad[0])
    ax.set_ylim(lo[1] - pad[1], hi[1] + pad[1])
    return hb


def ygrid(ax):
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_axisbelow(True)

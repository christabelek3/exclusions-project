"""Figures for the non-technical report (report/report.qmd).

Reads only the saved aggregate results of the APS analysis, so no
participant-level data are used or shown:
  technical-details/aps-analysis/output/results.json      (run_analysis.py)
  technical-details/aps-analysis/output/sensitivity.json  (run_sensitivity.py)

Run from the repository root:  python report/make_figures.py
Writes report/figures/fig_failure_rates.png and report/figures/fig_age_gap.png.
"""

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from exclusions import plotting as pl
from exclusions.careless import wilson_ci

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "technical-details" / "aps-analysis" / "output"
FIG = ROOT / "report" / "figures"
FIG.mkdir(exist_ok=True)

results = json.loads((OUT / "results.json").read_text())
sens = json.loads((OUT / "sensitivity.json").read_text())
pl.set_style(base=15)


# Figure 1: attention-check failure rate by age group (exploratory)
rq1 = results["rq1"]["n378"]
groups = [("Younger adults\n(18-64)", rq1["younger_fail"], rq1["younger_n"], pl.BLUE),
          ("Older adults\n(65-91)", rq1["older_fail"], rq1["older_n"], pl.ORANGE)]

fig, ax = plt.subplots(figsize=(7, 5))
for i, (label, k, n, color) in enumerate(groups):
    lo, hi = wilson_ci(k, n)
    rate = k / n
    ax.bar(i, rate * 100, width=0.55, color=color)
    ax.errorbar(i, rate * 100, yerr=[[(rate - lo) * 100], [(hi - rate) * 100]],
                color=pl.INK2, capsize=6, lw=1.6)
    ax.text(i + 0.32, rate * 100, f"{rate:.0%}\n({k} of {n})", va="center", ha="left",
            fontsize=14, color=pl.INK)
ax.set_xticks([0, 1], [g[0] for g in groups])
ax.set_xlim(-0.5, 1.9)
ax.set_ylim(0, 25)
ax.set_ylabel("Failed the attention check (%)")
ax.yaxis.grid(True); ax.set_axisbelow(True)
ax.set_title("Older adults failed the attention check more often\n"
             "(exploratory; respondents who answered all five check items)", fontsize=15)
fig.savefig(FIG / "fig_failure_rates.png")
plt.close(fig)


# Figure 2: change in the younger-older gap when failers are kept,
# compared with keeping the same number of simulated random responders
bench = sens["s1_rq3_random_benchmark"]
scales = list(bench)
y = np.arange(len(scales))[::-1]

fig, ax = plt.subplots(figsize=(9, 6))
for yi, s in zip(y, scales):
    g = bench[s]["g"]
    lo, hi = g["random_change_95"]
    ax.plot([lo, hi], [yi, yi], color=pl.GRAY, lw=6, solid_capstyle="round", alpha=0.55)
    ax.plot(g["random_change_median"], yi, "o", ms=10, color=pl.GRAY,
            markeredgecolor="white", markeredgewidth=2)
    ax.plot(g["observed_change"], yi, "o", ms=11, color=pl.ORANGE,
            markeredgecolor="white", markeredgewidth=2)
ax.axvline(0, color=pl.INK2, lw=1)
ax.set_yticks(y, scales)
ax.set_xlabel("How much the younger-older gap shrinks (standard deviations)")
ax.xaxis.grid(True); ax.set_axisbelow(True)
ax.set_xlim(-0.1, 0.5)
top = y[0]
ax.annotate("Keeping the real failers", xy=(bench[scales[0]]["g"]["observed_change"], top),
            xytext=(0.02, top + 0.65), fontsize=13, color=pl.INK,
            arrowprops=dict(arrowstyle="-", color=pl.INK2, lw=1))
ax.annotate("Keeping 39 random responders instead", xy=(bench[scales[0]]["g"]["random_change_median"], top),
            xytext=(0.2, top - 0.75), fontsize=13, color=pl.INK,
            arrowprops=dict(arrowstyle="-", color=pl.INK2, lw=1))
ax.set_ylim(-0.6, len(scales) - 0.1)
ax.set_title("Keeping the failers barely changes the age differences", fontsize=16)
fig.text(0.01, -0.04, "Grey bars: middle 95% of 2,000 simulated replacements (seed 20261122). "
         "Added analysis, run after the main results.", fontsize=11, color=pl.INK2)
fig.savefig(FIG / "fig_age_gap.png")
plt.close(fig)

print("Saved:", *sorted(p.name for p in FIG.glob("*.png")))

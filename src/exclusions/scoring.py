"""Scoring for the LPFS-BF 2.0, PID-5-BF+M and CRS.

Instruments:
- LPFS-BF 2.0 [@weekers2019lpfsbf]: 12 items; Self (1-6), Interpersonal
  (7-12) and Total scores.
- PID-5-BF+M [@bach2020pid5bfm]: 36 items, 6 domains x 3 facets x 2 items,
  scored by averaging on the 0-3 scale.
- Conscientious Responders Scale [@marjanovic2014crs]: 5 instructed-response
  items, 1 point per correct answer; in this dataset adapted to the 4-point
  LPFS/PID response scale, with fewer than 3 of 5 correct as the exclusion
  rule [@facon2025ageneutral; @facon2026thresholds].

All functions take a DataFrame with the cleaned item names used in
technical-details/data-cleaning/main.ipynb (LPFS_01-12, PID5_01-36 on the
0-3 scale, CRS_1-5) and return new columns; nothing is read from or written
to disk here.

Missing items: `rule="complete"` gives a scale score only when every item is
answered; `rule="available"` averages (or sums) whatever items are answered,
which is how the authors' precomputed scores in the benchmark file
[@facon2026thresholds] were made.
Which rule the analysis uses is a decision for the analysis plan.

"""

import numpy as np
import pandas as pd

# --- Item keys ------------------------------------------------------------

LPFS_SELF = [f"LPFS_{i:02d}" for i in range(1, 7)]
LPFS_INTERP = [f"LPFS_{i:02d}" for i in range(7, 13)]
LPFS_ITEMS = LPFS_SELF + LPFS_INTERP

# PID-5-BF+M facet -> items [@bach2020pid5bfm]. Assigned from item wording,
# then confirmed against the facet scores in the benchmark file
# [@facon2026thresholds]: each pair is the only one of the 630 possible item
# pairs that reproduces its facet. TODO: confirm the pairs against
# the published scoring key in Bach et al. (2020) or supplement.
PID_FACETS = {
    "emolab": [1, 19],
    "anx": [7, 25],
    "sepinsc": [13, 31],
    "withd": [4, 22],
    "anhed": [10, 28],
    "intavoid": [16, 34],
    "manipul": [2, 20],
    "deceit": [8, 26],
    "grand": [14, 32],
    "irresp": [3, 21],
    "impuls": [9, 27],
    "distract": [15, 33],
    "perfect": [6, 18],
    "rigid": [12, 24],
    "orderl": [30, 36],
    "unbel_exp": [5, 23],
    "ecc": [11, 29],
    "perceptdys": [17, 35],
}

PID_DOMAINS = {
    "NA": ["emolab", "anx", "sepinsc"],
    "DETACH": ["withd", "anhed", "intavoid"],
    "ANTAG": ["manipul", "deceit", "grand"],
    "DISINH": ["irresp", "impuls", "distract"],
    "ANANK": ["perfect", "rigid", "orderl"],
    "PSYCHO": ["unbel_exp", "ecc", "perceptdys"],
}

CRS_ITEMS = ["CRS_1", "CRS_2", "CRS_3", "CRS_4", "CRS_5"]
# Instructed response for each CRS item, read from the item wording in the
# .sav labels (4-point adaptation; the original used 7 points
# [@marjanovic2014crs]).
CRS_KEY = [4, 1, 4, 2, 3]


def _pid_cols(numbers):
    return [f"PID5_{n:02d}" for n in numbers]


def _aggregate(items, how, rule):
    """Row-wise sum or mean of `items` under the missing-item rule."""
    items = items.astype("float64")
    if rule == "complete":
        out = items.sum(axis=1) if how == "sum" else items.mean(axis=1)
        return out.where(items.notna().all(axis=1))
    if rule == "available":
        if how == "sum":
            return items.sum(axis=1, min_count=1)
        return items.mean(axis=1)
    raise ValueError("rule must be 'complete' or 'available'")


# --- Scale scores ---------------------------------------------------------

def score_lpfs(df, rule="complete"):
    """LPFS-BF 2.0 Self, Interpersonal and Total sums and item means."""
    out = pd.DataFrame(index=df.index)
    for name, items in [("Self", LPFS_SELF), ("Interp", LPFS_INTERP),
                        ("Total", LPFS_ITEMS)]:
        out[f"LPFS_{name}_Sum"] = _aggregate(df[items], "sum", rule)
        out[f"LPFS_{name}_Mean"] = _aggregate(df[items], "mean", rule)
    return out


def score_pid(df, rule="complete"):
    """PID-5-BF+M facet means (2 items) and domain means (6 items), 0-3 scale."""
    out = pd.DataFrame(index=df.index)
    for facet, numbers in PID_FACETS.items():
        out[f"PID5_{facet}"] = _aggregate(df[_pid_cols(numbers)], "mean", rule)
    for domain, facets in PID_DOMAINS.items():
        numbers = [n for f in facets for n in PID_FACETS[f]]
        out[f"PID5_{domain}"] = _aggregate(df[_pid_cols(numbers)], "mean", rule)
    return out


def score_crs(df):
    """Number of CRS items answered correctly (unanswered = incorrect) and
    crs_fail (1 = fewer than 3 of 5 correct)."""
    correct = (df[CRS_ITEMS] == CRS_KEY).astype(int)
    out = pd.DataFrame(index=df.index)
    out["CRS_n_correct"] = correct.sum(axis=1)
    out["crs_fail"] = (out["CRS_n_correct"] < 3).astype(int)
    out["CRS_n_answered"] = df[CRS_ITEMS].notna().sum(axis=1)
    return out


# --- Check against the benchmark's precomputed scores ---------------------

def compare_to_benchmark(benchmark, rule="available", tol=1e-8):
    """Score the benchmark file and compare with the authors' columns.

    Returns one row per scale with the number of respondents compared,
    mismatches and the largest absolute difference. Aggregates only; no
    participant-level values are returned.
    """
    ours = pd.concat([score_lpfs(benchmark, rule), score_pid(benchmark, rule),
                      score_crs(benchmark)[["CRS_n_correct"]]
                      .rename(columns={"CRS_n_correct": "CRS_Total"})], axis=1)
    rows = []
    for col in ours.columns:
        theirs = benchmark[col].astype("float64")
        mine = ours[col].astype("float64")
        both = theirs.notna() & mine.notna()
        diff = (mine[both] - theirs[both]).abs()
        rows.append({
            "scale": col,
            "n_compared": int(both.sum()),
            "n_missing_ours_only": int((mine.isna() & theirs.notna()).sum()),
            "n_mismatch": int((diff > tol).sum()),
            "max_abs_diff": float(diff.max()) if both.any() else np.nan,
        })
    return pd.DataFrame(rows)

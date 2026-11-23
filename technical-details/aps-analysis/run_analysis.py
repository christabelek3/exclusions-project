"""APS 2027 analysis: runs every analysis in analysis-plan.md (frozen
2026-11-20) and writes aggregate results only to ./output/.

Run from anywhere:  python technical-details/aps-analysis/run_analysis.py

Data: Facon et al. (2025) [@facon2025ageneutral]. Methods and their sources
are documented in src/exclusions/careless.py and scoring.py. RQ 4 uses the
binomial chance model behind the CRS cut-off [@marjanovic2014crs].

"""

import json
import platform
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import scipy
from scipy.stats.contingency import odds_ratio

from exclusions.io import load_processeddata
from exclusions.scoring import (CRS_ITEMS, CRS_KEY, LPFS_ITEMS, PID_DOMAINS,
                                PID_FACETS, score_crs)
from exclusions import careless as cl

SIM_SEED = 20261120
BOOT_SEED = 20261121
N_RANDOM = 10_000
B = 10_000
OUT = Path(__file__).resolve().parent / "output"
OUT.mkdir(exist_ok=True)

results = {"seeds": {"simulation": SIM_SEED, "bootstrap": BOOT_SEED},
           "n_random": N_RANDOM, "n_bootstrap": B,
           "versions": {"python": platform.python_version(), "numpy": np.__version__,
                        "pandas": pd.__version__, "scipy": scipy.__version__}} # all results build up in dict, exported to json after
rng = np.random.default_rng(BOOT_SEED)


def ci(x):
    return cl.percentile_ci(x)


# --- Load in data and sample --------------------------------------------------------
raw = load_processeddata("primary_data")
crs = score_crs(raw)
df = pd.concat([raw, crs], axis=1)
pid_items = cl.PID_ITEMS
complete_scales = df[LPFS_ITEMS + pid_items].notna().all(axis=1)
crs_complete = df["CRS_n_answered"] == 5
assert (complete_scales == crs_complete).all(), "sample definitions differ"
assert (df["CRS_n_correct"] == df["CRS_Total"]).all()

s = df[crs_complete].copy()
s["group"] = np.where(s["crs_fail"] == 1, "failer", "passer")
fail, pas = s[s.group == "failer"], s[s.group == "passer"]
results["sample"] = {
    "n_file": len(df), "n_analysis": len(s),
    "failers": len(fail), "passers": len(pas),
    "by_group_age": s.groupby(["group", "age_group"]).size().to_dict(),
    "excluded_incomplete_crs": int((~crs_complete).sum()),
    "excluded_by_answered": df[~crs_complete].groupby(
        ["CRS_n_answered", "crs_fail"]).size().rename(lambda x: str(x)).to_dict(),
}
results["sample"]["by_group_age"] = {f"{g}|{a}": int(n) for (g, a), n in
                                     results["sample"]["by_group_age"].items()}
results["sample"]["excluded_by_answered"] = {
    f"answered={k[0]}|fail={k[1]}": int(v) for k, v in
    df[~crs_complete].groupby(["CRS_n_answered", "crs_fail"]).size().items()}

# --- RQ1: failure rate by age (exploratory) -------------------------------
def rq1(data):
    t = pd.crosstab(data["age_group"], data["crs_fail"])
    table = [[int(t.loc["older", 1]), int(t.loc["older", 0])],
             [int(t.loc["younger", 1]), int(t.loc["younger", 0])]] # ordered
    o = odds_ratio(table, kind="conditional")
    lo, hi = o.confidence_interval(0.95)
    return {"older_fail": table[0][0], "older_n": sum(table[0]),
            "younger_fail": table[1][0], "younger_n": sum(table[1]),
            "older_rate": table[0][0] / sum(table[0]),
            "younger_rate": table[1][0] / sum(table[1]),
            "or": float(o.statistic), "or_ci": [float(lo), float(hi)]} 

results["rq1"] = {"n378": rq1(s), "n398_published_rule": rq1(df)} 

# --- RQ2: are failers' responses closer to passers or to random? -----------------------------------------------------------
rand = cl.simulate_random(N_RANDOM, SIM_SEED)
rand.index = [f"r{i}" for i in range(N_RANDOM)]

s["even_odd"] = cl.even_odd(s)
s["mahalanobis"] = cl.mahalanobis(s, pas, loo_mask=(s.group == "passer").to_numpy())
s["longstring"] = cl.longstring(s)
rand["even_odd"] = cl.even_odd(rand)
rand["mahalanobis"] = cl.mahalanobis(rand, pas)
rand["longstring"] = cl.longstring(rand)

pairs = cl.synonym_pairs(pas, 0.60)
results["synonym_pairs"] = [{"a": a, "b": b, "r": float(r)} for a, b, r in pairs]
indices = ["even_odd", "mahalanobis"]
if len(pairs) >= 5:
    s["synonyms"] = cl.psychometric_synonyms(s, pairs)
    rand["synonyms"] = cl.psychometric_synonyms(rand, pairs)
    indices.append("synonyms")

cut = {"even_odd": float(np.nanpercentile(rand.even_odd, 95)),
       "mahalanobis": float(np.nanpercentile(rand.mahalanobis, 5)),
       "longstring_passer_p95": float(np.percentile(s.loc[s.group == "passer", "longstring"], 95))}
if "synonyms" in indices:
    cut["synonyms"] = float(np.nanpercentile(rand.synonyms, 95))
results["cutoffs"] = cut
results["random_undefined_even_odd"] = int(rand.even_odd.isna().sum())


def random_like(values, index):
    if index == "mahalanobis":
        return values >= cut[index]
    return values <= cut[index]


s["unusual_longstring"] = s["longstring"] > cut["longstring_passer_p95"]
for ix in indices:
    s[f"rl_{ix}"] = random_like(s[ix], ix)

# proportions random-like, failers vs passers, with bootstrap
def boot_prop(x):
    x = np.asarray(x, float)
    idx = rng.integers(0, len(x), size=(B, len(x)))
    return x[idx].mean(axis=1)


def boot_median(x):
    x = np.asarray(x, float)
    idx = rng.integers(0, len(x), size=(B, len(x)))
    return np.median(x[idx], axis=1)


rq2 = {}
for ix in indices + ["unusual_longstring"]:
    entry = {}
    flag = f"rl_{ix}" if ix != "unusual_longstring" else ix
    boots = {}
    for g in ["failer", "passer"]:
        sub = s[s.group == g]
        if ix in ("even_odd", "synonyms"):
            entry[f"{g}_undefined"] = int(sub[ix].isna().sum())
            sub = sub[sub[ix].notna()]
        k, n = int(sub[flag].sum()), len(sub)
        boots[g] = boot_prop(sub[flag])
        entry[g] = {"k": k, "n": n, "prop": k / n, "ci": ci(boots[g])}
    diff = boots["failer"] - boots["passer"]
    entry["diff"] = {"est": entry["failer"]["prop"] - entry["passer"]["prop"], "ci": ci(diff)}
    rq2[ix] = entry

# medians and relative position
for ix in indices + ["longstring"]:
    f = s.loc[(s.group == "failer"), ix].dropna()
    p = s.loc[(s.group == "passer"), ix].dropna()
    r_med = float(np.nanmedian(rand[ix]))
    bf, bp = boot_median(f), boot_median(p)
    rel = (bf - r_med) / (bp - r_med)
    rq2.setdefault(ix, {})["medians"] = {
        "failer": float(np.median(f)), "failer_ci": ci(bf),
        "passer": float(np.median(p)), "passer_ci": ci(bp),
        "random": r_med,
        "random_iqr": [float(np.nanpercentile(rand[ix], 25)), float(np.nanpercentile(rand[ix], 75))],
        "relative_position": float((np.median(f) - r_med) / (np.median(p) - r_med)),
        "relative_position_ci": ci(rel)}

# by age (descriptive)
age_rows = []
for g in ["failer", "passer"]:
    for a in ["younger", "older"]:
        sub = s[(s.group == g) & (s.age_group == a)]
        row = {"group": g, "age": a, "n": len(sub)}
        for ix in indices:
            d = sub[sub[ix].notna()]
            k, n = int(d[f"rl_{ix}"].sum()), len(d)
            row[f"{ix}_random_like"] = f"{k}/{n}"
            row[f"{ix}_prop"] = k / n if n else np.nan
            row[f"{ix}_ci"] = ci(boot_prop(d[f"rl_{ix}"])) if n else (np.nan, np.nan)
            row[f"{ix}_median"] = float(d[ix].median())
        row["longstring_median"] = float(sub.longstring.median())
        row["unusual_longstring"] = f"{int(sub.unusual_longstring.sum())}/{len(sub)}"
        age_rows.append(row)
results["rq2"] = rq2
results["rq2_by_age"] = age_rows

# --- RQ3: consequences of retaining failers -------------------------------
scales = {"LPFS total": LPFS_ITEMS}
domain_names = {"NA": "Negative Affectivity", "DETACH": "Detachment",
                "ANTAG": "Antagonism", "DISINH": "Disinhibition",
                "ANANK": "Anankastia", "PSYCHO": "Psychoticism"}
for d, facets in PID_DOMAINS.items():
    scales[domain_names[d]] = [f"PID5_{n:02d}" for f in facets for n in PID_FACETS[f]]


def scale_score(data, items, name):
    return data[items].sum(axis=1) if name == "LPFS total" else data[items].mean(axis=1)


def rq3_stats(data_p, data_all):
    out = {}
    for name, items in scales.items():
        row = {}
        for label, d in [("without", data_p), ("with", data_all)]:
            x = d[items].to_numpy(float)
            score = scale_score(d, items, name).to_numpy()
            old = d["age_group"].to_numpy() == "older"
            row[f"alpha_{label}"] = cl.cronbach_alpha(x)
            row[f"omega_{label}"] = cl.omega_total(x)
            row[f"g_{label}"] = cl.hedges_g(score[old], score[~old])
        out[name] = row
    return out


point = rq3_stats(pas, s)
strata = {k: v.index.to_numpy() for k, v in s.groupby(["group", "age_group"])}
boot = {name: {k: [] for k in point[name]} for name in scales}
for _ in range(B):
    take = np.concatenate([rng.choice(ix, size=len(ix), replace=True) for ix in strata.values()])
    d = s.loc[take]
    st = rq3_stats(d[d.group == "passer"], d)
    for name in scales:
        for k, v in st[name].items():
            boot[name][k].append(v)

rq3 = {}
for name in scales:
    row = {}
    for stat in ["alpha", "omega", "g"]:
        w, wo = np.array(boot[name][f"{stat}_with"]), np.array(boot[name][f"{stat}_without"])
        row[stat] = {"without": point[name][f"{stat}_without"], "without_ci": ci(wo),
                     "with": point[name][f"{stat}_with"], "with_ci": ci(w),
                     "change": point[name][f"{stat}_with"] - point[name][f"{stat}_without"],
                     "change_ci": ci(w - wo)}
    rq3[name] = row
results["rq3"] = rq3

# --- RQ4: CRS vs chance ---------------------------------------------------
from scipy.stats import binom
p_correct = 0.25
# Binomial model of random answering, as used for the CRS cut-off
# [@marjanovic2014crs], with 4 options per item [@facon2025ageneutral].
pass_prob = float(sum(binom.pmf(k, 5, p_correct) for k in (3, 4, 5)))
fail_probs = np.array([binom.pmf(k, 5, p_correct) for k in (0, 1, 2)])
cond = fail_probs / fail_probs.sum()

counts = fail["CRS_n_correct"].value_counts().reindex([0, 1, 2], fill_value=0)
n_f = int(counts.sum())
rq4 = {"random_pass_prob": pass_prob,
       "chance_unconditional": fail_probs.tolist(), "chance_conditional": cond.tolist(),
       "observed": {int(k): int(v) for k, v in counts.items()},
       "observed_prop": {int(k): v / n_f for k, v in counts.items()},
       "wilson": {int(k): cl.wilson_ci(int(v), n_f) for k, v in counts.items()},
       "expected_counts": (cond * n_f).tolist(),
       "exact_multinomial_p": cl.exact_multinomial_p(counts.to_numpy(), cond)}
rq4["by_age"] = {a: {int(k): int(v) for k, v in
                     fail[fail.age_group == a]["CRS_n_correct"].value_counts()
                     .reindex([0, 1, 2], fill_value=0).items()}
                 for a in ["younger", "older"]}

answers = s[CRS_ITEMS].to_numpy(int)
key = np.array(CRS_KEY)
same_all = (answers == answers[:, [0]]).all(axis=1)
s["crs_same_option"] = same_all
rq4["straightline"] = {
    g: {"k": int(s.loc[s.group == g, "crs_same_option"].sum()),
        "n": int((s.group == g).sum()),
        "options": {int(o): int(n) for o, n in
                    pd.Series(answers[(s.group == g).to_numpy() & same_all, 0])
                    .value_counts().items()}}
    for g in ["failer", "passer"]}

adj_expected_by_key = {1: 1 / 3, 4: 1 / 3, 2: 2 / 3, 3: 2 / 3}
for g in ["failer", "passer"]:
    a = answers[(s.group == g).to_numpy()]
    wrong = a != key
    adjacent = (np.abs(a - key) == 1) & wrong
    exp = np.array([[adj_expected_by_key[k] for k in key]] * len(a))
    per_person_wrong = wrong.sum(axis=1)
    # bootstrap over respondents
    idx = rng.integers(0, len(a), size=(B, len(a)))
    bw = wrong.sum(axis=1)[idx].sum(axis=1)
    ba = adjacent.sum(axis=1)[idx].sum(axis=1)
    rq4[f"adjacent_{g}"] = {
        "wrong_answers": int(wrong.sum()), "adjacent": int(adjacent.sum()),
        "share": float(adjacent.sum() / wrong.sum()) if wrong.sum() else None,
        "share_ci": ci(ba / np.where(bw == 0, np.nan, bw)),
        "expected_if_random": float((exp * wrong).sum() / wrong.sum()) if wrong.sum() else None,
        "respondents_with_wrong": int((per_person_wrong > 0).sum())}
results["rq4"] = rq4

# --- Passers' index distributions by age (index behaviour check) ---------
check = (s[s.group == "passer"].groupby("age_group")[indices + ["longstring"]]
         .describe(percentiles=[.05, .5, .95]))
check.to_csv(OUT / "passer_index_by_age.csv")

# --- Save -------------------------------------------------------------------
with open(OUT / "results.json", "w") as fh:
    json.dump(results, fh, indent=2, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o))

# --- Figure -------------------------------------------------------------------
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BLUE, ORANGE, GRAY, INK, INK2 = "#2a78d6", "#eb6834", "#8a8985", "#0b0b0b", "#52514e"
plt.rcParams.update({"font.size": 16, "axes.titlesize": 18, "axes.labelsize": 17,
                     "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
                     "ytick.color": INK2, "font.family": "sans-serif"})
# Summary-only figure (no individual respondents): boxes = 25th-75th
# percentiles, centre line = median, whiskers = 5th-95th percentiles.
groups = [("Random\nresponders", rand, GRAY),
          ("CRS passers", s[s.group == "passer"], BLUE),
          ("CRS failers", s[s.group == "failer"], ORANGE)]
panels = [("mahalanobis", "A. Distance from passers' response pattern",
           "Mahalanobis distance (D²)", cut["mahalanobis"], "5th percentile of\nrandom responders"),
          ("even_odd", "B. Consistency across paired items",
           "Even-odd consistency", cut["even_odd"], "95th percentile of\nrandom responders")]
fig, axes = plt.subplots(1, 2, figsize=(15, 5.6), dpi=200, sharey=True)
for ax, (ix, title, xlabel, cutoff, cut_label) in zip(axes, panels):
    for pos, (label, data, colour) in enumerate(groups):
        v = data[ix].dropna().to_numpy()
        p5, p25, p50, p75, p95 = np.percentile(v, [5, 25, 50, 75, 95])
        y = len(groups) - 1 - pos
        ax.plot([p5, p25], [y, y], color=colour, lw=2.5, solid_capstyle="round")
        ax.plot([p75, p95], [y, y], color=colour, lw=2.5, solid_capstyle="round")
        ax.add_patch(plt.Rectangle((p25, y - 0.28), p75 - p25, 0.56, facecolor=colour,
                                   alpha=0.35, edgecolor=colour, lw=2))
        ax.plot([p50, p50], [y - 0.28, y + 0.28], color=INK, lw=3)
        ax.text(p95, y + 0.36, f"n = {len(v):,}", color=INK2, fontsize=13, ha="right")
    ax.axvline(cutoff, color=INK2, lw=1.8, ls="--")
    ax.text(cutoff, len(groups) - 0.35, cut_label, color=INK2, fontsize=12,
            ha="left" if ix == "mahalanobis" else "right", va="bottom")
    ax.set_yticks(range(len(groups)))
    ax.set_yticklabels([g[0] for g in groups][::-1])
    ax.set_ylim(-0.6, len(groups) + 0.1)
    ax.set_title(title, loc="left", color=INK, pad=12)
    ax.set_xlabel(xlabel)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="x", color="#e4e3df", lw=0.8)
    ax.set_axisbelow(True)
fig.tight_layout()
fig.savefig(OUT / "figure_indices.png")
print("done; outputs in", OUT)

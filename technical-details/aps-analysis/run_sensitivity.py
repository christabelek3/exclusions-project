"""Sensitivity analyses (added 2026-11-21, after the primary
results were seen; report as added analyses, not as part of the frozen plan).

S1. RQ3 benchmark: replace the 39 failers with 39 simulated uniform random
    responders (same age split: 27 older, 12 younger) and recompute the change
    in alpha, omega and Hedges' g. Gives the change that retaining 39 truly
    random responders would produce, as a yardstick for the observed change.
S2. Partial random responding: take each passer's real answers, replace a
    random 25%, 50%, 75% or 100% of the 48 items with uniform random answers,
    and record how often the frozen cut-offs flag the result. The reference
    for Mahalanobis excludes the passer being contaminated (leave-one-out).
S3. Mahalanobis reference check: passers' distances scored in-sample (without
    leave-one-out), to show how large the reference-inclusion advantage is.

Writes output/sensitivity.json. Runtime about 1-2 min.
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from exclusions.io import load_processeddata
from exclusions.scoring import LPFS_ITEMS, PID_DOMAINS, PID_FACETS, score_crs
from exclusions import careless as cl

SIM_SEED = 20261120      # same random-responder pool as run_analysis.py
SENS_SEED = 20261122     # new seed for these analyses
N_RANDOM = 10_000
N_DRAWS = 2_000          # S1: random replacement sets
N_REPS = 20              # S2: contamination draws per passer per level
LEVELS = [0.0, 0.25, 0.50, 0.75, 1.0]
OUT = Path(__file__).resolve().parent / "output"
frozen = json.loads((OUT / "results.json").read_text())
cut = frozen["cutoffs"]
rng = np.random.default_rng(SENS_SEED)
res = {"seeds": {"simulation_pool": SIM_SEED, "sensitivity": SENS_SEED},
       "n_draws_s1": N_DRAWS, "n_reps_s2": N_REPS, "cutoffs_used": cut}

# --- Sample (same definition as run_analysis.py) -------------------------
raw = load_processeddata("primary_data")
df = pd.concat([raw, score_crs(raw)], axis=1)
s = df[df["CRS_n_answered"] == 5].copy()
s["group"] = np.where(s["crs_fail"] == 1, "failer", "passer")
pas, fail = s[s.group == "passer"], s[s.group == "failer"]
items = cl.ALL_ITEMS

# --- S1: RQ3 with failers replaced by random responders -------------------
scales = {"LPFS total": LPFS_ITEMS}
names = {"NA": "Negative Affectivity", "DETACH": "Detachment", "ANTAG": "Antagonism",
         "DISINH": "Disinhibition", "ANANK": "Anankastia", "PSYCHO": "Psychoticism"}
for d, facets in PID_DOMAINS.items():
    scales[names[d]] = [f"PID5_{n:02d}" for f in facets for n in PID_FACETS[f]]


def stats(d):
    old = d["age_group"].to_numpy() == "older"
    out = {}
    for name, its in scales.items():
        x = d[its].to_numpy(float)
        score = x.sum(axis=1) if name == "LPFS total" else x.mean(axis=1)
        out[name] = {"alpha": cl.cronbach_alpha(x), "omega": cl.omega_total(x),
                     "g": cl.hedges_g(score[old], score[~old])}
    return out


rand = cl.simulate_random(N_RANDOM, SIM_SEED)
base = stats(pas)
ages = fail["age_group"].to_numpy()
draws = {name: {k: [] for k in ("alpha", "omega", "g")} for name in scales}
for _ in range(N_DRAWS):
    r = rand.iloc[rng.choice(N_RANDOM, size=len(fail), replace=False)].copy()
    r["age_group"] = ages
    st = stats(pd.concat([pas[items + ["age_group"]], r], ignore_index=True))
    for name in scales:
        for k in draws[name]:
            draws[name][k].append(st[name][k] - base[name][k])

s1 = {}
for name in scales:
    s1[name] = {}
    for k, v in draws[name].items():
        v = np.array(v)
        obs = frozen["rq3"][name][k]["change"]
        s1[name][k] = {"observed_change": obs, "random_change_median": float(np.median(v)),
                       "random_change_95": [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))],
                       "observed_over_random": float(obs / np.median(v)) if np.median(v) else None}
res["s1_rq3_random_benchmark"] = s1

# --- S2: partly random responders -------------------------------------------
P = pas[items].to_numpy(float)
n_p, n_items = P.shape
lpfs_cols = np.array([c in LPFS_ITEMS for c in items])
mu_all, n = P.mean(axis=0), n_p
loo = []  # leave-one-out mean and inverse covariance for each passer
for i in range(n_p):
    rest = np.delete(P, i, axis=0)
    loo.append((rest.mean(axis=0), np.linalg.inv(np.cov(rest, rowvar=False))))

# Passers' 95th percentile on each index (a looser, data-based cut-off)
p95_mahal = float(np.percentile(s.loc[s.group == "passer"].pipe(
    lambda d: cl.mahalanobis(d, pas, loo_mask=np.ones(len(d), bool))), 95))
res["passer_p95_mahalanobis"] = p95_mahal

s2 = {}
for lvl in LEVELS:
    rows, d2 = [], []
    for i in range(n_p):
        m, inv = loo[i]
        for _ in range(N_REPS):
            x = P[i].copy()
            k = int(round(lvl * n_items))
            if k:
                pos = rng.choice(n_items, size=k, replace=False)
                draw = np.where(lpfs_cols[pos], rng.integers(1, 5, k), rng.integers(0, 4, k))
                x[pos] = draw
            diff = x - m
            d2.append(diff @ inv @ diff)
            rows.append(x)
    X = pd.DataFrame(rows, columns=items)
    eo = cl.even_odd(X).to_numpy()
    d2 = np.array(d2)
    eo_ok = ~np.isnan(eo)
    s2[f"{int(lvl * 100)}%"] = {
        "n": len(d2),
        "mahalanobis_flag_frozen": float((d2 >= cut["mahalanobis"]).mean()),
        "mahalanobis_flag_passer_p95": float((d2 >= p95_mahal).mean()),
        "mahalanobis_median": float(np.median(d2)),
        "even_odd_flag_frozen": float((eo[eo_ok] <= cut["even_odd"]).mean()),
        "even_odd_median": float(np.nanmedian(eo)),
        "even_odd_undefined": int((~eo_ok).sum())}
res["s2_partial_random"] = s2

# Observed failers at the looser cut-off, for comparison with S2
f_d2 = cl.mahalanobis(fail, pas)
res["failers_flag_passer_p95"] = {"k": int((f_d2 >= p95_mahal).sum()), "n": len(f_d2),
                                  "ci": cl.wilson_ci(int((f_d2 >= p95_mahal).sum()), len(f_d2))}

# --- S3: in-sample vs leave-one-out passer distances ------------------------
ins = cl.mahalanobis(pas, pas)
loo_d = cl.mahalanobis(pas, pas, loo_mask=np.ones(n_p, bool))
res["s3_reference"] = {"passer_median_in_sample": float(ins.median()),
                       "passer_median_loo": float(loo_d.median()),
                       "failer_median": float(f_d2.median())}

with open(OUT / "sensitivity.json", "w") as fh:
    json.dump(res, fh, indent=2)
print(json.dumps(res, indent=2))

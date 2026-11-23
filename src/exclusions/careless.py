"""Careless-responding indices, random-responder simulation, reliability and
bootstrap helpers for the APS 2027 analysis.

Specification: technical-details/aps-analysis/analysis-plan.md (frozen
2026-11-20). Careless-responding indices (even-odd consistency, Mahalanobis
distance, longstring, psychometric synonyms) follow Meade & Craig (2012) and
Curran (2016) [@meade2012careless; @curran2016careless]. Reliability:
Cronbach's alpha [@cronbach1951alpha] and McDonald's omega
[@mcdonald1999testtheory]. Effect size: Hedges' g [@hedges1981g]. Intervals:
Wilson score [@wilson1927interval] and percentile bootstrap
[@efron1993bootstrap].

"""

import itertools

import numpy as np
import pandas as pd

from exclusions.scoring import LPFS_ITEMS, PID_FACETS

PID_ITEMS = [f"PID5_{i:02d}" for i in range(1, 37)]
ALL_ITEMS = LPFS_ITEMS + PID_ITEMS  # 48 items; LPFS coded 1-4, PID 0-3

# Facet item pairs for even-odd consistency (first item, second item)
_EO_FIRST = [f"PID5_{v[0]:02d}" for v in PID_FACETS.values()]
_EO_SECOND = [f"PID5_{v[1]:02d}" for v in PID_FACETS.values()]


# --- simulate random responders ----------------------------------------------------

def simulate_random(n, seed):
    """n uniform random responders on the 48 items (4 options each).

    Uniform random answering is the model behind the CRS cut-off
    [@marjanovic2014crs]. TODO: no source cited yet for setting index
    cut-offs from simulated random responders; find one before the poster."""
    rng = np.random.default_rng(seed)
    lpfs = rng.integers(1, 5, size=(n, len(LPFS_ITEMS)))  # 1-4
    pid = rng.integers(0, 4, size=(n, len(PID_ITEMS)))    # 0-3
    return pd.DataFrame(np.hstack([lpfs, pid]), columns=ALL_ITEMS)


# --- Indices --------------------------------------------------------------

def _rowwise_corr(a, b):
    """Pearson r between matching rows of two 2-D arrays (NaN if a row has
    zero variance)."""
    a = a - a.mean(axis=1, keepdims=True)
    b = b - b.mean(axis=1, keepdims=True)
    num = (a * b).sum(axis=1)
    den = np.sqrt((a ** 2).sum(axis=1) * (b ** 2).sum(axis=1))
    with np.errstate(invalid="ignore", divide="ignore"):
        r = num / den
    r[den == 0] = np.nan
    return r


def even_odd(df):
    """Even-odd consistency over the 18 PID-5-BF+M facets: correlation between
    each facet's first and second item, Spearman-Brown corrected, floored at -1.

    Index: [@meade2012careless; @curran2016careless]. Spearman-Brown
    correction: [@spearman1910faulty; @brown1910correlation]."""
    r = _rowwise_corr(df[_EO_FIRST].to_numpy(float), df[_EO_SECOND].to_numpy(float))
    with np.errstate(invalid="ignore", divide="ignore"):
        sb = 2 * r / (1 + r)
    sb = np.where(np.isnan(r), np.nan, np.maximum(sb, -1.0))
    return pd.Series(sb, index=df.index, name="even_odd")


def mahalanobis(df, reference, loo_mask=None):
    """Squared Mahalanobis distance on the 48 items `df` relative to `reference`
    (mean and covariance). Rows flagged in `loo_mask` must be rows of the
    reference and are scored leave-one-out.

    As a careless-responding index: [@meade2012careless; @curran2016careless]."""
    x = df[ALL_ITEMS].to_numpy(float)
    ref = reference[ALL_ITEMS].to_numpy(float)
    mu, cov = ref.mean(axis=0), np.cov(ref, rowvar=False)
    inv = np.linalg.inv(cov)
    diff = x - mu
    d2 = np.einsum("ij,jk,ik->i", diff, inv, diff)
    if loo_mask is not None:
        ref_index = list(reference.index)
        for pos in np.flatnonzero(np.asarray(loo_mask)):
            j = ref_index.index(df.index[pos])
            rest = np.delete(ref, j, axis=0)
            m, c = rest.mean(axis=0), np.cov(rest, rowvar=False)
            d = x[pos] - m
            d2[pos] = d @ np.linalg.solve(c, d)
    return pd.Series(d2, index=df.index, name="mahalanobis")


def _max_run(row):
    best = run = 1
    for prev, cur in zip(row[:-1], row[1:]):
        run = run + 1 if cur == prev else 1
        best = max(best, run)
    return best


def longstring(df):
    """Longest run of identical consecutive answers within the LPFS and within
    the PID (item-number order); the larger of the two.

    Index: [@meade2012careless; @curran2016careless]. Presentation order of
    the items is unknown, so item-number order is an assumption."""
    lp = df[LPFS_ITEMS].to_numpy()
    pid = df[PID_ITEMS].to_numpy()
    out = [max(_max_run(a), _max_run(b)) for a, b in zip(lp, pid)]
    return pd.Series(out, index=df.index, name="longstring")


def synonym_pairs(reference, threshold=0.60):
    """Item pairs whose correlation in `reference` exceeds `threshold`
    (r > .60, as in Meade & Craig, 2012 [@meade2012careless])."""
    corr = reference[ALL_ITEMS].astype(float).corr()
    return [(a, b, corr.loc[a, b]) for a, b in itertools.combinations(ALL_ITEMS, 2)
            if corr.loc[a, b] > threshold]


def psychometric_synonyms(df, pairs):
    """Within-person correlation across synonym pairs
    [@meade2012careless; @curran2016careless]."""
    a = df[[p[0] for p in pairs]].to_numpy(float)
    b = df[[p[1] for p in pairs]].to_numpy(float)
    return pd.Series(_rowwise_corr(a, b), index=df.index, name="synonyms")


# --- Reliability and effect sizes ---------------------------------------

def cronbach_alpha(x):
    """Cronbach's alpha for a 2-D array (rows = respondents)
    [@cronbach1951alpha]."""
    x = np.asarray(x, float)
    k = x.shape[1]
    item_var = x.var(axis=0, ddof=1).sum()
    total_var = x.sum(axis=1).var(ddof=1)
    return k / (k - 1) * (1 - item_var / total_var)


def omega_total(x, max_iter=200, tol=1e-6):
    """McDonald's omega total from a one-factor principal-axis solution on the
    item correlation matrix (standardized items) [@mcdonald1999testtheory].
    Reported for comparability with Facon et al. (2025, 2026), who used omega
    [@facon2025ageneutral; @facon2026thresholds]."""
    r = np.corrcoef(np.asarray(x, float), rowvar=False)
    h = 1 - 1 / np.diag(np.linalg.inv(r))  # squared multiple correlations
    for _ in range(max_iter):
        rh = r.copy()
        np.fill_diagonal(rh, h)
        vals, vecs = np.linalg.eigh(rh)
        lam = vecs[:, -1] * np.sqrt(max(vals[-1], 0))
        new_h = np.clip(lam ** 2, 0, 0.995)
        if np.max(np.abs(new_h - h)) < tol:
            h = new_h
            break
        h = new_h
    lam = np.abs(lam)
    return lam.sum() ** 2 / (lam.sum() ** 2 + (1 - lam ** 2).sum())


def hedges_g(a, b):
    """Hedges' g for mean(a) - mean(b) with pooled SD and small-sample
    correction J = 1 - 3 / (4(n1 + n2) - 9) [@hedges1981g]."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    n1, n2 = len(a), len(b)
    sp = np.sqrt(((n1 - 1) * a.var(ddof=1) + (n2 - 1) * b.var(ddof=1)) / (n1 + n2 - 2))
    j = 1 - 3 / (4 * (n1 + n2) - 9)
    return j * (a.mean() - b.mean()) / sp


# --- Small-sample helper functions ----------------------------------------

def wilson_ci(k, n, z=1.959963984540054):
    """Wilson score 95% interval for a proportion [@wilson1927interval]."""
    if n == 0:
        return (np.nan, np.nan)
    p = k / n
    centre = (p + z ** 2 / (2 * n)) / (1 + z ** 2 / n)
    half = z * np.sqrt(p * (1 - p) / n + z ** 2 / (4 * n ** 2)) / (1 + z ** 2 / n)
    return (centre - half, centre + half)


def exact_multinomial_p(observed, probs):
    """Exact multinomial goodness-of-fit p-value: total probability of all
    outcomes no more likely than the observed one (3 categories)."""
    from scipy.stats import multinomial
    n = int(sum(observed))
    p_obs = multinomial.pmf(observed, n, probs)
    total = 0.0
    for a in range(n + 1):
        for b in range(n - a + 1):
            p = multinomial.pmf([a, b, n - a - b], n, probs)
            if p <= p_obs * (1 + 1e-7):
                total += p
    return min(total, 1.0)


def percentile_ci(samples, level=0.95):
    """Percentile bootstrap interval [@efron1993bootstrap]."""
    lo, hi = np.nanpercentile(samples, [(1 - level) / 2 * 100, (1 + level) / 2 * 100])
    return (float(lo), float(hi))

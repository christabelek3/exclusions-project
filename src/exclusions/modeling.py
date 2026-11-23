"""Helpers for the supervised and unsupervised learning pages: model data,
LPFS-BF 2.0 threshold categories, and a leakage-safe transformer for
careless-responding indices.
"""

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin

from exclusions.io import load_processeddata
from exclusions.scoring import score_crs, score_lpfs, score_pid, PID_FACETS, LPFS_ITEMS
from exclusions.careless import ALL_ITEMS, PID_ITEMS, even_odd, longstring

FACETS = [f"PID5_{f}" for f in PID_FACETS]
DOMAINS = ["PID5_NA", "PID5_DETACH", "PID5_ANTAG", "PID5_DISINH", "PID5_ANANK", "PID5_PSYCHO"]
DEMOGRAPHICS = ["older", "woman", "nonbinary"]

# Raw LPFS-BF 2.0 total scores (items coded 1-4, totals 12-48) at T >= 60
# (mild) and T >= 65 (clinical), by gender and age group: Facon et al. (2026),
# Table 1 [@facon2026thresholds]. Checked against the normative file: each
# value is the subgroup mean + 1.0 / 1.5 SD, rounded up. No thresholds exist
# for non-binary respondents.
LPFS_THRESHOLDS = {
    ("woman", "younger"): (29, 32), ("woman", "older"): (24, 27),
    ("man", "younger"): (28, 31), ("man", "older"): (23, 25),
}
CATEGORIES = ["normal", "mild", "clinical"]


def load_model_data():
    """Analysis sample (all 5 CRS items answered, N = 378) with scale scores,
    CRS status and 0/1 demographic indicators."""
    raw = load_processeddata("primary_data")
    df = pd.concat([raw, score_crs(raw), score_lpfs(raw, "complete"),
                    score_pid(raw, "complete")], axis=1).copy()
    df = df[df["CRS_n_answered"] == 5].copy()
    df["older"] = (df["age_group"] == "older").astype(int)
    df["woman"] = (df["gender"] == "woman").astype(int)
    df["nonbinary"] = (df["gender"] == "non-binary").astype(int)
    df[ALL_ITEMS] = df[ALL_ITEMS].astype(float)
    return df


def lpfs_category(df):
    """normal / mild / clinical from the LPFS-BF 2.0 total and the
    age- and gender-specific thresholds; NaN for non-binary respondents."""
    def one(row):
        key = (row["gender"], row["age_group"])
        if key not in LPFS_THRESHOLDS:
            return np.nan
        mild, clinical = LPFS_THRESHOLDS[key]
        score = row["LPFS_Total_Sum"]
        return "clinical" if score >= clinical else "mild" if score >= mild else "normal"
    return df.apply(one, axis=1)


class CarelessIndexFeatures(BaseEstimator, TransformerMixin):
    """Even-odd consistency, Mahalanobis distance and longstring as model
    features [@meade2012careless; @curran2016careless].

    The Mahalanobis mean and covariance are learned from the training rows
    only (no labels used), so the transformer is safe inside cross-validation.
    Input: DataFrame with the 48 LPFS/PID items. Undefined even-odd values
    (no variation) are replaced by the training median.
    """

    def fit(self, X, y=None):
        x = X[ALL_ITEMS].to_numpy(float)
        self.mean_ = x.mean(axis=0)
        self.inv_cov_ = np.linalg.pinv(np.cov(x, rowvar=False))
        self.eo_median_ = float(np.nanmedian(even_odd(X)))
        return self

    def transform(self, X):
        diff = X[ALL_ITEMS].to_numpy(float) - self.mean_
        d2 = np.einsum("ij,jk,ik->i", diff, self.inv_cov_, diff)
        eo = even_odd(X).fillna(self.eo_median_).to_numpy()
        ls = longstring(X).to_numpy(float)
        return np.column_stack([eo, d2, ls])

    def get_feature_names_out(self, input_features=None):
        return np.array(["even_odd", "mahalanobis", "longstring"])

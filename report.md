# APS 2027 results report

*Who Gets Screened Out? Attention-Check Failure, Age, and the Validity of
Personality Pathology Norms*

Prepared 2026-11-20 for Christabel Ekeocha and the faculty coauthor. Every
number below comes from `run_analysis.py` (output in `output/results.json`);
nothing is estimated by hand. The plan was frozen in `analysis-plan.md`
before the analysis ran. Aggregate results only; no participant-level data.

Seeds: simulation 20261120, bootstrap 20261121. 10,000 simulated random
responders; 10,000 bootstrap resamples (percentile 95% CIs, resampled within
failure status, and within status x age for age effects).

## 1. Headline findings

1. **Failers' answers to the instructed CRS items look like chance, but their
   answers to the personality items look like passers', not like random
   responding.**
   - CRS scores of the 39 failers (0/1/2 correct: 36% / 36% / 28%) did not
     differ from what random answering predicts (26% / 44% / 29%; exact
     p = .37).
   - On the personality items, failers sat close to passers and far from
     simulated random responders: relative position 0.96 [0.91, 1.04] on
     Mahalanobis distance and 0.91 [0.67, 1.06] on even-odd consistency
     (0 = like random responders, 1 = like passers).
   - Only 1 of 39 failers (2.6%) had a random-like Mahalanobis distance,
     against 3 of 339 passers (0.9%).
2. **The pre-specified primary index (even-odd consistency) could not
   separate attentive from random responding in this sample.** 41% of
   passers fell inside the random-responder range, so the failers' 51% is
   not evidence that half of them responded randomly (difference +10
   percentage points, 95% CI -6 to +27).
3. **Retaining the failers barely changed reliability or age differences.**
   Every change in alpha was 0.012 or smaller, and every change in the
   age-group effect size was 0.07 or smaller (all CIs include or sit next to
   zero).
4. **Exploratory:** among respondents who answered all five CRS items,
   older adults failed more often (16.0% vs 5.7%; OR = 3.11, 95% CI 1.47 to
   6.99). This difference was observed before the study was designed.

## 2. Sample

| | Older (65-91) | Younger (18-64) | Total |
|---|---|---|---|
| File (Facon et al., 2025) | 175 | 223 | 398 |
| Analysis sample (all 5 CRS items answered) | 169 | 209 | 378 |
| - CRS failers (< 3 correct) | 27 | 12 | 39 |
| - CRS passers | 142 | 197 | 339 |

- Excluded (incomplete CRS, counts only): 20 respondents. 16 failers
  stopped the survey after one CRS item (and have no LPFS data); 2 failers
  and 2 passers answered 3 CRS items.
- The 378 who answered all CRS items are exactly the 378 with complete
  LPFS-BF 2.0 and PID-5-BF+M data (checked in code).
- Scoring reproduces all 31 precomputed scale scores in the benchmark file
  exactly (0 mismatches in 754 respondents).

Checks against the papers (`references/`):
- CRS response format: adapted to the 4-point LPFS/PID scale (Facon et al.,
  2025, 2026), so the 4-option chance model is correct.
- Age ranges: younger 18-64, older 65-91 (Facon et al., 2025).
- Facon et al. (2025) excluded 60 respondents for missing data or CRS
  failure, leaving 197 younger and 141 older. Our complete-data passers are
  197 younger and 142 older; the one-person difference among older adults is
  not explained in the paper.
- "N = 395" does not appear in either paper; drop it.

## 3. RQ 1 (motivation, exploratory): failure rate by age

| Denominator | Older failed | Younger failed | Odds ratio [95% CI] |
|---|---|---|---|
| Answered all 5 CRS items (N = 378) | 27/169 = 16.0% | 12/209 = 5.7% | 3.11 [1.47, 6.99] |
| Published rule, full file (N = 398) | 33/175 = 18.9% | 24/223 = 10.8% | 1.92 [1.05, 3.56] |

Exact conditional odds ratios. The N = 398 figure mixes dropout with failure:
11 of the 24 younger failers were dropouts, against 5 of the 33 older
failers. Label this result exploratory wherever it appears.

## 4. RQ 2 (primary): are failers closer to passers or to random responders?

### Cut-offs from 10,000 simulated random responders

| Index | Random-like if | Cut-off |
|---|---|---|
| Even-odd consistency (primary) | at or below random 95th percentile | 0.56 |
| Mahalanobis D² (passers as reference) | at or above random 5th percentile | 147.3 |
| Longstring | unusual if above passers' 95th percentile | 12 |
| Psychometric synonyms | not computed: only 3 item pairs reached r > .60 among passers (rule required 5) | — |

### Proportion classified random-like

| Index | Failers | Passers | Difference (F - P) |
|---|---|---|---|
| Even-odd (primary) | 20/39 = 51.3% [35.9, 66.7] | 139/337 = 41.2% [35.9, 46.6] | +10.0 [-6.3, +26.6] |
| Mahalanobis D² | 1/39 = 2.6% [0.0, 7.7] | 3/339 = 0.9% [0.0, 2.1] | +1.7 [-1.8, +7.4] |
| Unusually long strings | 0/39 = 0% | 13/339 = 3.8% [2.1, 5.9] | -3.8 [-5.9, -2.1] |

Percentages with bootstrap 95% CIs; differences in percentage points. Two
passers had undefined even-odd consistency (no variation across items) and
are excluded from that row. With 0 of 39 failers, the bootstrap interval for
the failers' longstring proportion is degenerate (0 to 0); a Wilson interval
would be 0 to 9.0%.

### Medians and relative position

| Index | Failers | Passers | Random responders (IQR) | Relative position* |
|---|---|---|---|---|
| Even-odd | 0.56 [0.41, 0.64] | 0.61 [0.57, 0.65] | 0.00 (-0.40 to 0.28) | 0.91 [0.67, 1.06] |
| Mahalanobis D² | 58.0 [48.3, 66.0] | 52.4 [49.9, 56.2] | 202.9 (178.7 to 228.7) | 0.96 [0.91, 1.04] |
| Longstring | 5 [4, 6] | 5 [5, 5] | 3 (3 to 4) | 1.0 [0.5, 1.5] |

\* (median failers - median random) / (median passers - median random):
0 = like random responders, 1 = like passers.

### Why the primary index failed to discriminate

Even-odd consistency here is a correlation over only 18 pairs of items, so
random responders produce a wide spread (their 95th percentile is 0.56).
Community respondents with few symptoms also vary little across facets,
which lowers their consistency. As a result, 41% of passers fall within the
random range. The index is a weak test in this sample, not evidence about
failers. Mahalanobis distance separates the groups well: 0.9% of passers
fall in the random range, and the random-responder median is about four
times the passers'.

Reporting rule: even-odd stays the pre-specified primary index and must be
reported as such, with this limitation. Mahalanobis distance is a
pre-specified secondary index; leading with it is fine as long as the
abstract does not present it as the primary analysis.

### By age (descriptive only, no tests)

| Group | n | Even-odd random-like | Mahalanobis random-like | Even-odd median | Unusual longstring |
|---|---|---|---|---|---|
| Failers, older | 27 | 17/27 = 63% [44, 81] | 0/27 | 0.46 | 0/27 |
| Failers, younger | 12 | 3/12 = 25% [0, 50] | 1/12 | 0.64 | 0/12 |
| Passers, older | 142 | 73/141 = 52% [43, 60] | 1/142 | 0.54 | 10/142 |
| Passers, younger | 197 | 66/196 = 34% [28, 40] | 2/197 | 0.65 | 3/197 |

The indices behave differently by age even among passers. Older passers have
lower even-odd consistency and longer strings than younger passers, so the
older failers' higher even-odd flag rate largely mirrors the passers' age
pattern. This confirms the caveat in the plan: these indices are not
age-neutral in this sample. Full distributions: `output/passer_index_by_age.csv`.

## 5. RQ 3 (consequence): what changes when failers are retained?

Passers only (n = 339) vs passers + failers (n = 378). Hedges' g is older
minus younger (negative = younger adults score higher).

| Scale | Alpha without | Alpha with | Change [95% CI] | g without | g with | Change [95% CI] |
|---|---|---|---|---|---|---|
| LPFS-BF 2.0 total | .851 | .850 | -.001 [-.01, .01] | -0.87 | -0.88 | -0.01 [-0.08, 0.06] |
| Negative Affectivity | .772 | .773 | +.001 [-.01, .02] | -0.70 | -0.69 | +0.01 [-0.07, 0.09] |
| Detachment | .669 | .661 | -.009 [-.03, .01] | -0.20 | -0.17 | +0.03 [-0.04, 0.11] |
| Antagonism | .619 | .610 | -.009 [-.04, .02] | -0.62 | -0.64 | -0.02 [-0.08, 0.03] |
| Disinhibition | .711 | .706 | -.005 [-.01, .01] | -0.66 | -0.67 | -0.01 [-0.07, 0.05] |
| Anankastia | .746 | .747 | +.001 [-.01, .01] | -0.26 | -0.20 | +0.07 [-0.01, 0.15] |
| Psychoticism | .739 | .727 | -.012 [-.02, -.00] | -0.44 | -0.43 | +0.01 [-0.05, 0.07] |

Omega total (one-factor principal-axis solution, for comparability with
Facon et al.) gave the same picture: changes from -.014 to +.002. Full CIs
for every value are in `output/results.json` (`rq3`).

Notes:
- The largest reliability change, Psychoticism, is about one hundredth of
  alpha; its CI only just excludes zero.
- The age difference in Anankastia shrinks most (g -0.26 to -0.20), and its
  CI includes zero.
- Antagonism has the lowest reliability (alpha .62). Facon et al. (2026)
  also dropped Antagonism from some analyses for poor reliability.

## 6. RQ 4 (supporting): the CRS itself

- **Chance of passing:** a purely random responder passes the 3-of-5 rule
  with probability 10.4% (4 options per item).
- **Failers' CRS scores vs chance (n = 39):**

| Correct | Observed | % [Wilson 95% CI] | Chance if failing | Expected count |
|---|---|---|---|---|
| 0 | 14 | 35.9 [22.7, 51.6] | 26.5% | 10.3 |
| 1 | 14 | 35.9 [22.7, 51.6] | 44.1% | 17.2 |
| 2 | 11 | 28.2 [16.5, 43.8] | 29.4% | 11.5 |

  Exact multinomial goodness-of-fit p = .37: the distribution is consistent
  with chance. Failers do not cluster at 2 correct, so they do not look like
  near-misses. By age (descriptive): younger 6 / 3 / 3, older 8 / 11 / 8.
- **Straightlining on the CRS:** 6 of 39 failers gave the same answer to all
  five CRS items (4 chose option 1, "not at all true"; 1 chose option 2;
  1 chose option 3); no passer did. None chose option 4 throughout, so the
  "all 4s scores exactly 2" concern does not arise.
- **Near-misses:** 69 of the failers' 159 wrong CRS answers (43.4%
  [34.6, 52.2]) were one step from the instructed option, against 44.7%
  expected if wrong answers were random. Passers' wrong answers: 19/42 =
  45.2% [28.9, 61.1] vs 42.1% expected.

Wording limit (from the plan): this shows failers' CRS answers are
indistinguishable from chance. Combined with RQ 2, it does not show the
failers were inattentive to the personality items.

## 7. What the results can and cannot support

Supported:
- The failers' personality-item responses resemble passers' far more than
  random responding (Mahalanobis distance; relative positions near 1).
- Their CRS answers are consistent with chance.
- Excluding them makes little difference to reliability or age differences
  in this sample.

Not supported:
- That failers responded carefully: the indices detect random responding,
  not every kind of low-quality responding.
- That the CRS is unfair to older adults: the age difference in failure
  rates is exploratory, and the failers' indices are not reliably different
  by age (12 younger failers).
- Any claim from even-odd consistency alone (low specificity here).

Possible explanations to discuss with the coauthor (not tested): failers may
treat the instructed items as content statements (the 4 respondents who
answered "not at all true" to every CRS item fit this), or the adapted
4-point wording may confuse some respondents. These are hypotheses only.

## 8. Limitations to state on the poster

- Small failer groups (39; 12 younger), so age-specific estimates are wide.
- The primary index (even-odd) had low specificity in this sample.
- Indices behave differently by age among passers.
- Mahalanobis distance uses passers as the reference, so it measures
  similarity to passers by construction.
- Item presentation order is unknown, so longstring uses item-number order.
- Not an independent replication: most passers are probably also in the
  Facon et al. (2026) normative sample.
- The 16 dropouts who failed could not be analysed.

## 9. Numbers for the abstract (word limits: title 20, abstract 50, sections 100)

Key figures, ready to use:
- N = 378 (39 failers: 27 older, 12 younger; 339 passers).
- Exploratory failure rate: older 16.0% vs younger 5.7%, OR = 3.11 [1.47, 6.99].
- Random-like on Mahalanobis: failers 2.6%, passers 0.9%.
- Relative position (0 = random, 1 = passers): 0.96 [0.91, 1.04] (Mahalanobis); 0.91 [0.67, 1.06] (even-odd).
- Even-odd random-like: failers 51%, passers 41% (index not discriminating).
- Failers' CRS scores vs chance: exact p = .37.
- Reliability change when retaining failers: at most .012 in alpha.
- Random responder pass probability: 10.4%.

## 10. Deviations from the frozen plan

- Psychometric synonyms were not computed: only 3 item pairs reached
  r > .60 (the plan required 5). This follows the plan's own rule.
- No other deviations. The figure shows summary statistics only (box =
  25th-75th percentile, whiskers 5th-95th), to keep participant-level data
  out of figures.

## Files

- `analysis-plan.md`: frozen plan.
- `run_analysis.py`: runs everything (about 8 minutes, mostly the RQ 3 bootstrap).
- `../../src/exclusions/careless.py`, `../../src/exclusions/scoring.py`: functions.
- `output/results.json`: every estimate and CI.
- `output/passer_index_by_age.csv`: index distributions by age among passers.
- `output/figure_indices.png`: poster figure.

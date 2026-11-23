# APS 2027 results report

*Who Gets Screened Out? Attention-Check Failers Answer Personality Pathology
Items Like Passers, Not Random Responders*

Prepared 2026-11-20 for Christabel Ekeocha and the faculty coauthor; added
analyses 2026-11-21. Every number below comes from `run_analysis.py`
(output in `output/results.json`) or, for the sections marked "added
analysis", from `run_sensitivity.py` (`output/sensitivity.json`); nothing is
estimated by hand. The plan was frozen in `analysis-plan.md`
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
3. **Retaining the failers barely changed age differences, far less than
   retaining 39 random responders would have** (added analysis, section 5).
   Every change in the age-group effect size was 0.07 or smaller; swapping
   the failers for 39 simulated random responders (same age split) would
   have shifted g by +0.09 to +0.37. Alpha changes (0.012 or smaller) are
   not informative on their own: random replacement moved alpha by similarly
   small amounts on several scales.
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

### Added analysis: can the cut-offs catch partly random responding?

The cut-offs above are set from fully random responders, so on their own
they show only that failers are "not fully random". To test sensitivity to
partial inattention, each passer's real answers were taken and a random 25%,
50%, 75% or 100% of the 48 items were replaced with uniform random answers
(20 draws per passer per level, n = 6,780 per level; seed 20261122). Each
contaminated record was scored against the passers excluding that person.

| Items answered randomly | Mahalanobis, frozen cut-off (147.3) | Mahalanobis, passers' 95th percentile (110.2) | Even-odd, frozen cut-off (0.56) |
|---|---|---|---|
| 0% (real passers) | 0.9% | 5.0% | 41.2% |
| 25% | 17.4% | 53.7% | 78.5% |
| 50% | 60.7% | 92.4% | 90.2% |
| 75% | 87.4% | 99.1% | 93.4% |
| 100% | 95.4% | 99.9% | 94.1% |

- The frozen Mahalanobis cut-off is insensitive to light contamination: it
  catches 17% of 25%-random records and 61% of 50%-random records. On its
  own, "1 of 39 failers random-like" therefore rules out mainly fully or
  mostly random responding.
- The passers' 95th percentile (5% false-positive rate among passers by
  construction) is far more sensitive: 54% at 25% contamination, 92% at
  50%. At this cut-off, 3 of 39 failers were flagged (7.7%, Wilson 95% CI
  2.7 to 20.3), close to the 5% expected if failers resembled passers.
- Rough mixture bound (assumes failers' non-random answers look like
  passers'): if a share p of failers answered 25% of items randomly and the
  rest like passers, the expected flag rate is 5.0% + p x 48.7 points; the
  upper CI of 20.3% gives p of about 31% at most. For 50% contamination the
  bound is about 18%. So most failers did not answer even a quarter of the
  items randomly, within the limits of a uniform-random model.
- The passers' 95th-percentile cut-off was not in the frozen plan. Report it
  as an added sensitivity analysis.
- Limits: contamination was placed at random item positions. Real
  inattention may cluster (for example late in the survey), and item order
  is unknown. Non-random careless patterns (such as always choosing the
  middle option) are not modelled.

### Added analysis: what passers-as-reference does to the distances

Passers define the Mahalanobis reference. Had passers been scored against a
reference that includes themselves, their distances would be shrunk:
passers' median 45.2 in-sample against 52.4 leave-one-out. The frozen
analysis already scored every passer leave-one-out, so both groups are
measured against a reference that excludes them. The failers' median (58.0)
vs passers' (52.4) is therefore a like-for-like comparison, not a
conservative one. Do not describe it as biased against failers.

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

### Added analysis: compared with what? Replacing failers with random responders

Failers are 10% of the analysis sample, so any change from retaining them is
bounded. To give the observed changes a yardstick, the 39 failers were
replaced by 39 simulated uniform random responders, drawn from the same pool
of 10,000 used for the cut-offs and given the failers' age split (27 older,
12 younger). This was repeated 2,000 times (seed 20261122). The table shows
the median change and the 2.5th-97.5th percentile across draws.

| Scale | Alpha change: observed | Alpha change: random [95% range] | g change: observed | g change: random [95% range] |
|---|---|---|---|---|
| LPFS-BF 2.0 total | -.001 | -.004 [-.012, +.004] | -0.01 | +0.34 [+0.28, +0.39] |
| Negative Affectivity | +.001 | -.041 [-.055, -.027] | +0.01 | +0.17 [+0.11, +0.23] |
| Detachment | -.009 | +.023 [-.004, +.049] | +0.03 | +0.20 [+0.14, +0.25] |
| Antagonism | -.009 | +.061 [+.026, +.093] | -0.02 | +0.37 [+0.31, +0.43] |
| Disinhibition | -.005 | -.012 [-.034, +.011] | -0.01 | +0.26 [+0.19, +0.32] |
| Anankastia | +.001 | -.050 [-.067, -.032] | +0.07 | +0.09 [+0.03, +0.14] |
| Psychoticism | -.012 | -.011 [-.033, +.011] | +0.01 | +0.23 [+0.17, +0.28] |

- **Age differences (g):** retaining 39 random responders would shrink the
  younger-higher age gap on every scale, by 0.09 to 0.37. Random answers sit
  near the scale midpoint, above most respondents' low scores, and 27 of the
  39 are older. The observed changes fall outside the random range on six of
  seven scales. The exception is Anankastia (+0.07 observed, inside
  [+0.03, +0.14]), where the random benchmark is itself small.
- **Reliability (alpha):** random replacement does not move alpha in one
  direction. It lowers alpha for Negative Affectivity and Anankastia, raises
  it for Antagonism and Detachment, and barely moves it for the LPFS total,
  Disinhibition and Psychoticism. On those last three, the observed change
  sits inside the random range: Psychoticism's -.012 equals the random
  median. So **alpha is not a sensitive test of contamination here**, and
  "alpha barely changed" should not be presented as evidence that failers
  are attentive. Where alpha is sensitive (Negative Affectivity, Anankastia,
  Antagonism), the observed change is near zero and outside the random range.
- This benchmark was added after the primary results were seen. Report it as
  an added analysis.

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
- Excluding them makes little difference to age differences in this
  sample, far less than excluding the same number of random responders
  would (added analysis).
- Most failers did not answer even a quarter of the items randomly, under a
  uniform-random model (added analysis; rough bound about 31%).

Not supported:
- That failers responded carefully: the indices detect random responding,
  not every kind of low-quality responding.
- That the CRS is unfair to older adults: the age difference in failure
  rates is exploratory, and the failers' indices are not reliably different
  by age (12 younger failers).
- Any claim from even-odd consistency alone (low specificity here).
- Any claim from alpha stability alone (alpha is insensitive to random
  contamination on several scales here).

Possible explanations to discuss with the coauthor (not tested): failers may
treat the instructed items as content statements (the 4 respondents who
answered "not at all true" to every CRS item fit this), or the adapted
4-point wording may confuse some respondents. These are hypotheses only.

## 8. Limitations to state on the poster

- Small failer groups (39; 12 younger), so age-specific estimates are wide.
- The primary index (even-odd) had low specificity in this sample.
- Indices behave differently by age among passers.
- Mahalanobis distance measures similarity to passers. Passers were scored
  leave-one-out, so neither group is part of its own reference (without
  this, passers' median would be 45 instead of 52).
- The frozen random-responder cut-offs detect mainly fully random
  responding (17% detection at 25% random items). The added passer-based
  cut-off is more sensitive but was not pre-specified.
- Only uniform random responding was simulated; other careless patterns
  were not.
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
- Reliability change when retaining failers: at most .012 in alpha (use
  only with the random benchmark; see section 5).
- Age-gap change (g) when retaining failers: at most 0.07, against +0.09 to
  +0.37 if they were random responders (added analysis).
- Failers flagged at passers' 95th percentile: 3/39 = 7.7% [2.7, 20.3];
  that cut-off catches 54% of 25%-random and 92% of 50%-random records
  (added analysis).
- Random responder pass probability: 10.4%.

## 10. Deviations from the frozen plan

- Psychometric synonyms were not computed: only 3 item pairs reached
  r > .60 (the plan required 5). This follows the plan's own rule.
- No other deviations in the primary run. The figure shows summary
  statistics only (box = 25th-75th percentile, whiskers 5th-95th), to keep
  participant-level data out of figures.
- Added after the primary results were seen (2026-11-21, `run_sensitivity.py`,
  seed 20261122): the random-replacement benchmark for RQ 3, the
  partial-random detection simulation, the passers' 95th-percentile
  Mahalanobis cut-off, and the in-sample vs leave-one-out reference check.
  None change the frozen estimates; all must be labelled as added analyses
  on the poster.

## References

Bach, B., Kerber, A., Aluja, A., Bastiaens, T., Keeley, J. W., Claes, L., ... Zimmermann, J. (2020). International assessment of DSM-5 and ICD-11 personality disorder traits: Toward a common nosology in DSM-5.1. *Psychopathology, 53*(3-4), 179-188. https://doi.org/10.1159/000507589

Brown, W. (1910). Some experimental results in the correlation of mental abilities. *British Journal of Psychology, 3*(3), 296-322. https://doi.org/10.1111/j.2044-8295.1910.tb00207.x

Cronbach, L. J. (1951). Coefficient alpha and the internal structure of tests. *Psychometrika, 16*(3), 297-334. https://doi.org/10.1007/BF02310555

Curran, P. G. (2016). Methods for the detection of carelessly invalid responses in survey data. *Journal of Experimental Social Psychology, 66*, 4-19. https://doi.org/10.1016/j.jesp.2015.07.006

Efron, B., & Tibshirani, R. J. (1993). *An introduction to the bootstrap*. Chapman & Hall. https://doi.org/10.1201/9780429246593

Facon, M. F., van Alphen, S. P. J., Dierckx, E., & Rossi, G. (2025). Age-neutral measurement of personality functioning and maladaptive personality traits. *Assessment, 32*(1), 3-13. https://doi.org/10.1177/10731911241240626

Facon, M., Dierckx, E., van Alphen, S. P. J., Surer, S., & Rossi, G. (2026). Facilitating clinical application of a dimensional model for personality disorders across the entire adult lifespan: Thresholds for dysfunction and a multi-method approach. *Frontiers in Psychology, 17*, 1734213. https://doi.org/10.3389/fpsyg.2026.1734213

Hedges, L. V. (1981). Distribution theory for Glass's estimator of effect size and related estimators. *Journal of Educational Statistics, 6*(2), 107-128. https://doi.org/10.3102/10769986006002107

Marjanovic, Z., Struthers, C. W., Cribbie, R., & Greenglass, E. R. (2014). The Conscientious Responders Scale: A new tool for discriminating between conscientious and random responders. *SAGE Open, 4*(3). https://doi.org/10.1177/2158244014545964

McDonald, R. P. (1999). *Test theory: A unified treatment*. Lawrence Erlbaum Associates. https://doi.org/10.4324/9781410601087

Meade, A. W., & Craig, S. B. (2012). Identifying careless responses in survey data. *Psychological Methods, 17*(3), 437-455. https://doi.org/10.1037/a0028085

Spearman, C. (1910). Correlation calculated from faulty data. *British Journal of Psychology, 3*(3), 271-295. https://doi.org/10.1111/j.2044-8295.1910.tb00206.x

Weekers, L. C., Hutsebaut, J., & Kamphuis, J. H. (2019). The Level of Personality Functioning Scale-Brief Form 2.0: Update of a brief instrument for assessing level of personality functioning. *Personality and Mental Health, 13*(1), 3-14. https://doi.org/10.1002/pmh.1434

Wilson, E. B. (1927). Probable inference, the law of succession, and statistical inference. *Journal of the American Statistical Association, 22*(158), 209-212. https://doi.org/10.1080/01621459.1927.10502953

Still needed: a source for setting index cut-offs from simulated random
responders (marked TODO in `careless.py`).

## Files

- `analysis-plan.md`: frozen plan.
- `run_analysis.py`: runs everything (about 8 minutes, mostly the RQ 3 bootstrap).
- `../../src/exclusions/careless.py`, `../../src/exclusions/scoring.py`: functions.
- `run_sensitivity.py`: added analyses (about 1 minute; reads `output/results.json` for the frozen cut-offs).
- `output/results.json`: every estimate and CI.
- `output/sensitivity.json`: added-analysis results.
- `output/passer_index_by_age.csv`: index distributions by age among passers.
- `output/figure_indices.png`: poster figure.

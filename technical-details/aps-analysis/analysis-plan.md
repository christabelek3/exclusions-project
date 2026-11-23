# APS 2027 analysis plan (frozen)

Frozen: 2026-11-20, before any failer substantive scores or failer CRS-total
distributions were examined. Decisions made by Christabel Ekeocha (faculty
coauthor delegated the decisions). Changes after this date are listed under
"Deviations" at the end, with reasons.

Already observed before freezing (disclosed, exploratory): the age difference
in CRS failure rates (older 33/175 = 18.9% vs younger 24/223 = 10.8% by the
published rule, N = 398). Cleaning checks (missingness counts by failure
status and age) were also seen.

## Data and sample

- File: OSF 5mnuq, PhD_MF_Age-neutrality_Archived.sav (Facon et al., 2025),
  N = 398; younger 18-64, older 65-91 (Facon et al., 2025, Method).
- CRS: 5 instructed-response items on the 4-point LPFS/PID response scale
  (Facon et al., 2025, 2026); key 4, 1, 4, 2, 3; unanswered = incorrect;
  fail = fewer than 3 correct.
- Analysis sample: the 378 respondents who answered all 5 CRS items. These
  are exactly the 378 with complete LPFS-BF 2.0 and PID-5-BF+M data
  (verified by code): 39 failers (27 older, 12 younger) and 339 passers
  (142 older, 197 younger). Denominator for all analysis percentages: 378.
- Not analysed: 20 respondents with incomplete CRS (16 failers who stopped
  after one CRS item, 4 who answered 3). Reported as counts only.
- Scoring: rule = "complete" (src/exclusions/scoring.py), validated against
  the benchmark file's precomputed scores (0 mismatches).

## Seeds and resampling

- Simulation seed 20261120; bootstrap seed 20261121 (numpy default_rng).
- Random responders: 10,000 simulated respondents, each of the 48 LPFS and
  PID items drawn uniformly from the 4 response options.
- Bootstrap: 10,000 resamples, percentile 95% intervals, resampling within
  failure status (and within status x age group for age-difference
  estimates). Random-responder cutoffs are treated as fixed.

## RQ 1 (motivation, exploratory)

Failure rate by age group on N = 378 (and on N = 398 by the published rule),
with an odds ratio and exact (conditional) 95% CI. Labelled exploratory.

## RQ 2 (primary): are failers' responses closer to passers or to random?

Indices per respondent (Curran, 2016; Meade & Craig, 2012):

1. Even-odd consistency (PRIMARY). Across the 18 PID-5-BF+M facets, Pearson
   correlation between each facet's first and second item, Spearman-Brown
   corrected (2r / (1 + r)), values below -1 set to -1. Undefined when either
   item vector has zero variance; such respondents are counted and reported
   separately, and excluded from even-odd estimates.
2. Mahalanobis distance (D squared) on all 48 items, with passers' mean and
   covariance as the reference; passers scored leave-one-out.
3. Longstring (secondary): longest run of identical consecutive answers
   within the LPFS (12 items) and within the PID (36 items) in item-number
   order; the larger of the two. Caveat: presentation order is not known.
4. Psychometric synonyms (secondary): item pairs with r > .60 among passers;
   computed only if at least 5 pairs qualify (within-person correlation
   across the pairs); otherwise only the number of qualifying pairs is
   reported.

Classification against simulated random responders:

- Random-like on even-odd: value at or below the 95th percentile of the
  random responders' even-odd distribution.
- Random-like on Mahalanobis: D squared at or above the 5th percentile of
  the random responders' D squared.
- Random-like on synonyms (if computed): at or below the random 95th
  percentile.
- Unusually long strings: longstring above the passers' 95th percentile.

Primary estimate: proportion of failers random-like on even-odd consistency,
with bootstrap CI, next to the same proportion among passers (how often the
rule flags attentive respondents) and the difference (failers - passers).

Secondary estimates:
- Same proportions for Mahalanobis (and synonyms if computed).
- Medians of each index for failers, passers and random responders.
- Relative position for each index: (median failers - median random) /
  (median passers - median random); 0 = like random responders, 1 = like
  passers. Bootstrap CI.

Age: all failer estimates are also shown by age group, descriptively only
(no tests). Index distributions by age among passers are reported to check
whether the indices behave differently by age.

## RQ 3 (consequence): what changes when failers are retained?

Passers only (n = 339) vs passers + failers (n = 378):
- Cronbach's alpha (primary) and McDonald's omega total from a one-factor
  principal-axis solution (secondary, for comparability with Facon et al.)
  for the LPFS-BF 2.0 total and the 6 PID-5-BF+M domains.
- Age-group difference (Hedges' g, older minus younger) for the LPFS total
  and the 6 domains.
- For each: both values and the change (with - without failers), with
  bootstrap CIs.

## RQ 4 (supporting)

- Probability that a uniform random responder passes the 3-of-5 rule with
  4 options (analytic).
- Failers' CRS totals (0/1/2 correct, n = 39) vs chance conditional on
  failing (26.5 / 44.1 / 29.4%): observed proportions with Wilson 95% CIs,
  exact multinomial goodness-of-fit test. Age split descriptive only.
- Straightlining check: number of failers giving the same option to all 5
  CRS items; share of failers' wrong CRS answers adjacent (one step) to the
  instructed option, against the share expected if wrong answers were
  random (1/3 for keys 1 and 4, 2/3 for keys 2 and 3). Passers' wrong
  answers shown for reference.
- Wording limit: departing from chance shows failers are not all uniform
  random responders; it does not show they are attentive.

## Out of scope for APS

Item-position analysis; failure-prediction model; threshold
reclassification against Facon et al. (2026) norms.

## Deviations

None so far.

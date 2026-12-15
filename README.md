# Who Gets Screened Out? Attention-Check Failers and Personality Pathology Norms

This repository holds the code, analysis, and Quarto portfolio website for a DSAN 5000 project that is also an APS 2027 poster. It uses public OSF data from Facon et al. (2025) to ask whether respondents excluded by the Conscientious Responders Scale (CRS) answer the LPFS-BF 2.0 and PID-5-BF+M like passers or like simulated random responders.

## Requirements

- Python 3.13 or newer (developed and tested on 3.15)
- [Quarto](https://quarto.org/) 1.5 or newer, to build the website
- Python packages: see `requirements.txt`
- The local package `exclusions` (in `src/`), installed in editable mode (see Setup)

On Python 3.15, use `ipykernel` 7 or newer. Version 6.x fails to start a kernel on 3.15.

## Setup

From the repository root:

```bash
# 1. Create and activate an environment (conda shown; a venv works too)
conda create -n exclusions python=3.15
conda activate exclusions

# 2. Install dependencies and the project package
python -m pip install -r requirements.txt
python -m pip install -e .

# 3. Register the environment as a Jupyter kernel
python -m ipykernel install --user --name exclusions --display-name "Python (exclusions)"

# 4. Point Quarto at this Python (add to your shell profile to keep it)
export QUARTO_PYTHON="$(which python)"
```

Check that the package imports from this folder:

```bash
python -c "import exclusions.io as m; print(m.__file__)"
```

## Data

Data files are not in this repository. `data/` is git-ignored because the files hold participant-level responses. Both files are public on the Open Science Framework (OSF):

| OSF node | File | Role |
|---|---|---|
| [5mnuq](https://osf.io/5mnuq) | `PhD_MF_Age-neutrality_Archived.sav` (N = 398) | Primary dataset; keeps respondents who failed the CRS |
| [hc9ur](https://osf.io/hc9ur) | `OSF_LPFSBF20_PID5BF+M_Community.sav` (N = 754) | Benchmark (already CRS-filtered); used to validate scoring |

The data-collection notebook downloads both files through the OSF API and checks each against the SHA-256 hash that OSF stores. If a local file doesn't match, the notebook stops instead of overwriting it.

## How to run

Run the notebooks in order, using the kernel from Setup. Each notebook expects to run from its own folder, which is Jupyter's default.

| Step | File | Reads | Writes |
|---|---|---|---|
| 1. Data collection | `technical-details/data-collection/main.ipynb` | OSF API | `data/raw-data/*.sav` |
| 2. Data cleaning | `technical-details/data-cleaning/main.ipynb` | `data/raw-data/` | `data/processed-data/primary_data`, `benchmark_data` |
| 3. EDA | `technical-details/eda/main.ipynb` | processed data | figures in the notebook |
| 4. Unsupervised learning | `technical-details/unsupervised-learning/main.ipynb` | processed data | figures in the notebook |
| 5. Supervised learning | `technical-details/supervised-learning/main.ipynb` | processed data | figures in the notebook |

### Association of Psychological Science (APS) Research Analysis

Analysis was performed specifically for the submission to the Association of Psychological Science for a poster presentation. The APS analysis is run by 2 scripts rather than notebooks. Both need step 2 to have been run first.

```bash
python technical-details/aps-analysis/run_analysis.py      # primary analysis, about 8 min
python technical-details/aps-analysis/run_sensitivity.py   # added sensitivity analyses, about 1-2 min
```

Both scripts write only aggregate results to `technical-details/aps-analysis/output/`:

- `results.json`
- `sensitivity.json`
- `passer_index_by_age.csv`
- `figure_indices.png`

The frozen analysis plan is `technical-details/aps-analysis/analysis-plan.md`, and the results write-up is `technical-details/aps-analysis/report.md`.

Random seeds are fixed in the scripts and recorded in the JSON outputs:

| Seed | Used for |
|---|---|
| 20261120 | Random-responder simulation |
| 20261121 | Bootstrap |
| 20261122 | Sensitivity analyses |

The two charts in the non-technical report are drawn from those JSON outputs (no participant-level data) by:

```bash
python report/make_figures.py   # writes report/figures/*.png, a few seconds
```

## Build the website

```bash
quarto render
```

The site is written to `_site/`. Notebooks render from the saved outputs. `./build.sh` renders the site from scratch, sets file permissions, and then asks whether to deploy it to GU Domains with `rsync` over SSH. Deploying needs an SSH key authorized in that cPanel account.

## Repository structure

```
├── index.qmd                  landing page
├── about.qmd                  about me
├── report/report.qmd          non-technical report
├── technical-details/
│   ├── data-collection/       OSF API download and hash check
│   ├── data-cleaning/         renaming, recoding, range checks, CRS scoring
│   ├── eda/
│   ├── unsupervised-learning/
│   ├── supervised-learning/
│   ├── aps-analysis/          APS poster scripts, plan, results
│   ├── progress-log.qmd       not rendered on the site
│   └── llm-usage-log.qmd
├── src/exclusions/            project package
│   ├── io.py                  load raw/processed data, save CSVs
│   ├── scoring.py             LPFS, PID-5-BF+M and CRS scoring; benchmark check
│   ├── careless.py            careless-responding indices, random-responder simulation, reliability
│   ├── modeling.py            model data and pipeline helpers
│   └── plotting.py            figure style
├── assets/                    references.bib, APA CSL, images
├── data/                      git-ignored (raw-data/, processed-data/)
├── requirements.txt
└── pyproject.toml
```

## Data privacy

Outputs, figures, and the website show aggregate results only. Do not commit anything from `data/`, and do not add participant-level tables to notebook outputs.

## References

Facon, M., van Alphen, S. P. J., Dierckx, E., & Rossi, G. (2025). Age-neutral measurement of personality functioning and maladaptive personality traits. *Assessment, 32*, 3-13. https://doi.org/10.1177/10731911241240626

Facon, M., Dierckx, E., van Alphen, S. P. J., Surer, S., & Rossi, G. (2026). Facilitating clinical application of a dimensional model for personality disorders across the entire adult lifespan: Thresholds for dysfunction and a multi-method approach. *Frontiers in Psychology, 17*, 1734213. https://doi.org/10.3389/fpsyg.2026.1734213

Full citations are in `assets/references.bib`.

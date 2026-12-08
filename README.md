# How LLM Labels Change Comparisons of Trust Discourse Across Reddit Communities

**Hong Zhan**  
Under review at *PACM HCI* (CSCW)  
License: CC BY 4.0

- Paper: [`paper.pdf`](./paper.pdf)
- Replication archive: https://doi.org/10.5281/zenodo.24649333
- Interactive audit demo: https://ivyhongzhan.github.io/research/llm-labels-trust-reddit/demo/

This repository contains the analysis scripts, verification checks, figure source data, and Supplementary Tables S1 to S16 for *How LLM Labels Change Comparisons of Trust Discourse Across Reddit Communities*.

## Summary of findings

We audit a public archive of 230,567 Reddit posts across 39 subreddits annotated in two stages under seven OpenAI configurations (evaluated under both `FULL` and `STRICT` parsing rules):

- Within communities, *Competence* ranks first in the same 28 of 29 eligible subreddits across all seven configurations.
- Across communities, 42.8% of 3,766 pairwise comparisons (1,613 of 3,766 in `FULL`; 1,563 of 3,766 or 41.5% in `STRICT`) flip direction when the output field changes. Omitting the two nano fields leaves 28.6% reversals in `FULL` (28.3% in `STRICT`).
- Matching 2,633 human validation records by ID shows Stage 1 disagreement in both directions: the filter drops 8.7% (167 of 1,921; 146 of 1,817 under a three vote threshold) of posts humans coded as trust or distrust, and passes 41.6% (160 of 385) of posts humans coded as neither.
- The gap between Trust and Distrust is +4.7 percentage points (4.67 pp) when posts are weighted equally and +16.4 percentage points (16.38 pp) when communities are weighted equally.
- Table 4 outlines a six step audit procedure for studies reusing LLM text annotations.

The companion study on pooled and community distributions across five technical subreddits (8,519 posts) is at https://github.com/ivyhongzhan/genai-trust-reddit-analysis.

## Source data

Download Version 2 of *Dataset of Trust and Distrust in Generative AI* from Zenodo (https://doi.org/10.5281/zenodo.20331918) and place `Trust_Classification_json.zip`, `Dimensions_of_Trust_json.zip`, and `AnnotatedData_Trust_2026.csv` in one folder. File sizes and MD5 checksums are recorded in `input-checksums.txt` and `supplementary/S1_source_checksums.csv`.

## Reproduction and verification

Requires Python 3.9+ with `numpy` and `matplotlib`.

Full run from the source archive:

```bash
python3 -m pip install -r requirements.txt
python3 run_all.py /absolute/path/to/source_files
python3 build_supplement.py
```

`run_all.py` checks input MD5 checksums, computes all metrics, links human validation records, verifies tables, and plots Figures 1 to 4. `build_supplement.py` generates Supplementary Tables S1 to S16.

To run standalone verification against the precomputed tables in this repository:

```bash
python3 verify_existing_tables.py
python3 verify_reported_results.py
```

## Files

- `paper.pdf`: Manuscript PDF.
- `run_all.py`, `step1_compute_metrics.py`, `step2_plot_figures.py`: Metric calculation and figure generation scripts.
- `human_gate.py`, `complete_missing_details.py`, `finish_verification.py`, `section43.py`: Human validation linkage, exact rational arithmetic (S11 to S14), and cell checks.
- `verify_existing_tables.py`, `verify_reported_results.py`, `verify_revision_additions.py`: Verification scripts.
- `build_supplement.py`, `supplementary_README.md`: Builds Supplementary Tables S1 to S16.
- `metrics/`, `supplementary/`, `figures/`, `inputs/`, `reused_tables/`, `supplement_details/`: Output tables and figures.

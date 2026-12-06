# How LLM Labels Change Comparisons of Trust Discourse Across Reddit Communities

Hong Zhan  
Under review at *PACM HCI* (CSCW)  
License: CC BY 4.0

- Paper: [`paper.pdf`](./paper.pdf)
- Replication archive: https://doi.org/10.5281/zenodo.24649333
- Interactive audit demo: https://ivyhongzhan.github.io/Ivyhongzhan/research/llm-labels-trust-reddit/demo/

This repository holds the code, verification scripts, figure source data, and Supplementary Tables S1–S16 for *How LLM Labels Change Comparisons of Trust Discourse Across Reddit Communities*.

## Summary of audited findings

The study audits a public archive of 230,567 valid Reddit posts from 39 subreddits annotated in two stages under seven OpenAI configurations (evaluated under both `FULL` and `STRICT` parsing rules):

- Within communities, Competence ranks first in the same 28 of 29 eligible subreddits across all seven configurations.
- Between communities, 42.8% of 3,766 pairwise comparisons (1,613/3,766 in `FULL`; 1,563/3,766 or 41.5% in `STRICT`) change sign across output fields. Dropping the two smaller nano fields leaves 28.6% reversals in `FULL` (28.3% in `STRICT`).
- Linking 2,633 human validation records shows two-sided disagreement at Stage 1: the filter excludes 8.7% (167/1,921; 146/1,817 at a three-vote threshold) of records humans labeled trust or distrust, and admits 41.6% (160/385) of records humans labeled neither.
- The trust-minus-distrust gap is +4.7 percentage points (4.67 pp) under record weighting and +16.4 percentage points (16.38 pp) under equal community weighting.
- The paper also outlines a six-step audit procedure for LLM-assisted content analysis.

The companion paper on pooled-versus-stratified community aggregation and covariance decomposition (including the five-subreddit technical re-analysis, 8,519 records) is archived separately at https://github.com/ivyhongzhan/genai-trust-reddit-analysis (Zenodo: https://doi.org/10.5281/zenodo.23653961).

## Source data

Download version 2 of *Dataset of Trust and Distrust in Generative AI* from Zenodo (https://doi.org/10.5281/zenodo.20331918). Put `Trust_Classification_json.zip`, `Dimensions_of_Trust_json.zip`, and `AnnotatedData_Trust_2026.csv` in one folder. The source archive is not redistributed here; file sizes and MD5 checksums are listed in `input-checksums.txt` and `supplementary/S1_source_checksums.csv`.

## Reproduction and verification

Requires Python 3.9+ with `numpy` and `matplotlib`.

Full reproduction from the source archive:

```bash
python3 -m pip install -r requirements.txt
python3 run_all.py /absolute/path/to/source_files
python3 build_supplement.py
```

`run_all.py` checks source MD5 sums, writes `release-run.log`, and stops on any assertion failure. It computes metrics, matches human validation records, checks existing tables, and regenerates Figures 1–4. `build_supplement.py` builds Supplementary Tables S1–S16 from the verified outputs.

To verify the precomputed tables and reported manuscript checks without downloading the raw source archive:

```bash
python3 verify_existing_tables.py
python3 verify_reported_results.py
```

## Files

- `paper.pdf`: current manuscript PDF.
- `run_all.py`, `step1_compute_metrics.py`, `step2_plot_figures.py`: main metric computation and plotting scripts.
- `human_gate.py`, `complete_missing_details.py`, `finish_verification.py`, `section43.py`: human-validation matching, exact-fraction calculations (S11–S14), and cell-by-cell checks.
- `verify_existing_tables.py`, `verify_reported_results.py`, `verify_revision_additions.py`: standalone verification scripts.
- `build_supplement.py`, `supplementary_README.md`: builds Supplementary Tables S1–S16.
- `metrics/`, `supplementary/`, `figures/`, `inputs/`, `reused_tables/`, `supplement_details/`: verified outputs, tables, and figures.

Note: the source paper's published Unreliability count (56,257) remains unreconciled with the released v2 fields under these parsing rules. This discrepancy is noted in the paper and no source count has been altered.

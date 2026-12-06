# How LLM Labels Change Comparisons of Trust Discourse Across Reddit Communities

**Author:** Hong (Ivy) Zhan  
**Status:** Under review at *PACM HCI* (CSCW)  
**License:** CC BY 4.0  
**Paper:** [`paper.pdf`](./paper.pdf)  
**Replication Archive (Zenodo):** [https://doi.org/10.5281/zenodo.24649333](https://doi.org/10.5281/zenodo.24649333)  
**Interactive Audit Demo:** [https://ivyhongzhan.github.io/Ivyhongzhan/research/llm-labels-trust-reddit/demo/](https://ivyhongzhan.github.io/Ivyhongzhan/research/llm-labels-trust-reddit/demo/)  

This repository contains the replication code, deterministic verification scripts, figure source data, and Supplementary Tables S1–S16 for:

> Zhan, H. (2026). *How LLM Labels Change Comparisons of Trust Discourse Across Reddit Communities*. Under review at *PACM HCI* (CSCW).

---

## Key Findings Audited in This Package

Using a public archive of **230,567 valid Reddit posts** across **39 subreddits** labeled under **seven OpenAI configurations** (`FULL` and `STRICT` parsing rules), this audit tests which community-level conclusions about AI trust hold when the LLM labeling configuration changes:

- **Within-community stability vs. between-community reversals:** Competence ranked first in **28 of 29** eligible subreddits under all seven configurations, yet **42.8%** (1,613 / 3,766 under `FULL`; 1,563 / 3,766 under `STRICT`) of pairwise community comparisons changed sign when the output field/configuration changed.
- **Two-sided human validation disagreement:** Linking **2,633 human validation records** revealed errors in both directions. The first-stage filter excluded **8.7%** (167 / 1,921; 146 / 1,817 at a three-vote threshold) of human-labeled trust or distrust records and admitted **41.6%** of those labeled neither.
- **Weighting effects:** The trust-minus-distrust gap rises from **+4.7 pp** (4.67 pp, record-weighted) to **+16.4 pp** (16.38 pp, equally weighted across communities).
- **Six-step audit procedure:** Provides a reusable six-step audit procedure for LLM-assisted content analysis and a unit-tested, DOI-archived replication pipeline.

*(Note: For the companion paper on community-level aggregation and covariance decomposition—including the prespecified re-analysis of five technical subreddits (8,519 records)—see [genai-trust-reddit-analysis](https://github.com/ivyhongzhan/genai-trust-reddit-analysis) and Zenodo DOI [10.5281/zenodo.23653961](https://doi.org/10.5281/zenodo.23653961).)*

---

## Source Data

Download version 2 of *Dataset of Trust and Distrust in Generative AI* from Zenodo: [https://doi.org/10.5281/zenodo.20331918](https://doi.org/10.5281/zenodo.20331918).  
Place `Trust_Classification_json.zip`, `Dimensions_of_Trust_json.zip`, and `AnnotatedData_Trust_2026.csv` in one directory. Source bytes are not redistributed here. Sizes and MD5 checksums are recorded in `input-checksums.txt` and `supplementary/S1_source_checksums.csv`.

---

## Reproduce & Verify

Use Python 3.9 or later with `numpy` and `matplotlib`.

### 1. Full Reproduction from Source Archive
```bash
python3 -m pip install -r requirements.txt
python3 run_all.py /absolute/path/to/source_files
python3 build_supplement.py
```
`run_all.py` verifies source checksums, writes `release-run.log`, and stops on any failed assertion. It computes metrics, matches human records, completes missing detail, checks existing tables, and regenerates all four figures (`Figure1`–`Figure4`). `build_supplement.py` assembles Supplementary Tables S1–S16 from the verified outputs without changing their values.

### 2. Standalone Verification (No Source Archive Required)
To verify the pre-computed tables and reported manuscript results directly:
```bash
python3 verify_existing_tables.py
python3 verify_reported_results.py
```

---

## Repository Structure

- `paper.pdf` — Manuscript PDF (*PACM HCI* / CSCW submission).
- `run_all.py`, `step1_compute_metrics.py`, `step2_plot_figures.py` — End-to-end metric computation and figure generation.
- `human_gate.py`, `complete_missing_details.py`, `finish_verification.py`, `section43.py` — Human-validation matching, exact-fraction calculations (S11–S14), and cell-by-cell verification.
- `verify_existing_tables.py`, `verify_reported_results.py`, `verify_revision_additions.py` — Deterministic verification scripts.
- `build_supplement.py`, `supplementary_README.md` — Assembles Supplementary Tables S1–S16.
- `metrics/` — Figure inputs, density, and nominal screens.
- `supplementary/` — Numbered supplementary table collection (S1–S16).
- `figures/` — PDF and 600-DPI PNG outputs (`Figure1`–`Figure4`).
- `inputs/` — Prior community-level counts (`FULL.csv`, `STRICT.csv`).
- `reused_tables/`, `supplement_details/` — Preserved reference tables, correlation, and human-matching details.

The source paper's published Unreliability count (`56257`) remains unreconciled with released fields under these rules; this discrepancy is documented in the manuscript, and no source count has been overwritten.

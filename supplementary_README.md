# Supplementary Tables S1 to S16

All tables correspond to the 39 subreddit annotation audit on Zenodo Version 2 (DOI `10.5281/zenodo.20331918`). Table S2 lists all 42 subreddits present in the raw JSON and flags the 39 subreddits in the primary scope.

- **S1**: Source file sizes and MD5 checksums.
- **S2**: Stage 1 classification counts and community weighting.
- **S3**: Stage 2 parsing categories and polarity hits.
- **S4**: Pooled dimension numerators and conditional denominators.
- **S5**: Community dimension rates and integer counts across all subreddits.
- **S6**: Dimension ranking stability inside eligible communities.
- **S7**: Pairwise community direction categories across all seven fields and the five non-nano fields.
- **S8**: Reversal rates grouped by reference gap size.
- **S9**: Pairwise Spearman rank correlations across fields.
- **S10**: Matched human validation cross-tabulation and Stage 1 exclusions.
- **S11 to S14**: Vote splits across fields, pairwise field disagreement, opposing swing magnitudes, and five field subsets.
- **S15**: Average label density per record across fields.
- **S16**: Proportion z screens on the reference field.

## Definitions

`FULL` retains all 135,057 dimension records in the 39 subreddits. `STRICT` retains the 113,114 records where all seven fields output recognized dimension labels only. Communities require a conditional denominator of at least 100 posts to enter community comparisons (29 trust communities in both `FULL` and `STRICT`; 24 distrust communities in `FULL` and 20 in `STRICT`).

Field abbreviations `4o`, `4.1`, `4.1nano`, `5mini`, `5mini_few`, `4.1_few`, and `4.1nano_few` map to the seven `Output_*` JSON keys. In direction tables, `A` denotes consistent direction, `B` denotes sign reversal, `C` denotes zero ties without sign reversal, and `D` denotes zero across all fields. Proportions in S5, S7, and S9 are on a `0` to `1` scale; columns ending in `pct` or `pp` are on a `0` to `100` scale.

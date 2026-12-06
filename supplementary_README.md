# Supplementary tables S1 to S16

All tables describe the 39-community annotation audit unless explicitly marked otherwise. The source archive is Zenodo version 2, DOI 10.5281/zenodo.20331918. S2 includes all 42 released communities and marks the core scope. Table numbers correspond to the manuscript. A table may comprise several CSV files.

S1 documents source file sizes and MD5. S2 reports classification counts and weighting. S3 reports parsing categories and cross-polarity hits. S4 reports pooled dimension numerators and conditional denominators. S5 provides community summaries and full integer inputs, including communities below the threshold. S6 reports within-community ranking criteria. S7 reports pair direction categories for own eligible, common eligible and non-nano field comparisons. S8 reports reference-gap bins on common eligible communities. S9 provides Spearman correlations. S10 provides human-label matching and exclusions. S11–S14 report field splits, field-pair disagreement, bidirectional magnitudes and field subsets. S15 provides label density. S16 provides nominal reference-field screens.

## Conventions

FULL includes all 135057 in-scope dimension records. STRICT is the fixed 113114-record subset passing all seven parsing rules. The community threshold is a conditional denominator of at least 100. Own eligible sets contain 29/29 trust and 24/20 distrust communities. Common eligible sets contain 29 trust and 20 distrust communities in both samples.

Older table schemas retain field abbreviations 4o, 4.1, 4.1nano, 5mini, 5mini_few, 4.1_few and 4.1nano_few, corresponding to the named GPT configurations in manuscript order. The full raw field names occur in the integer inputs and code. A means strictly same direction, B reversal, C ties without reversal and D all tied. Exact zero differences are retained in direction classification. cond_mean_eq is equal community weighting over that sample's own eligible set. Fractions in S5, S7 and S9 are on a 0–1 scale. Columns explicitly named pct or pp are on a 0–100 scale.

S6 set membership permits internal ties and requires strict separation from dimensions outside the target set. Strict ordering additionally requires the stated internal order. S7_non_nano uses five fields while holding the common eligible community set fixed. S14 also holds STRICT membership fixed under field omission. Ranks in S14 use competition ranking with 1 denoting the lowest reversal rate.

S10 human Any denominators include all definite positive matched IDs. The exclusion numerator additionally requires a single human non-Neither aggregate classification and released classification Neither. The raw ID ledger allows deduplication to be checked. It contains no post text or usernames. The minimum_votes field distinguishes all aggregate labels from the sensitivity analysis retaining rows with at least three agreeing annotators before deduplication.

S15 includes zero-hit records and uses sample standard deviation. S16 uses an unadjusted two-sided pooled two-proportion z screen. Its percentages use passing comparisons as the denominator and do not establish significance in both opposing directions.

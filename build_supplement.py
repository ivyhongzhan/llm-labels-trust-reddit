"""Assemble the numbered supplementary tables from verified outputs."""
import csv
import shutil
from pathlib import Path

root=Path(__file__).resolve().parent
out=root/'supplementary'
out.mkdir(exist_ok=True)
mapping={
'S2_community_counts.csv':'supplement_details/S2_community_classification.csv',
'S2_weighting.csv':'metrics/fig1_data.csv',
'S3_parsing.csv':'reused_tables/T8.csv',
'S3_cross_polarity_hits.csv':'supplement_details/S3_cross_polarity_hits.csv',
'S4_dimension_counts.csv':'metrics/fig2_data.csv',
'S5_community_ranges.csv':'reused_tables/T3.csv',
'S5_FULL_community_counts.csv':'inputs/FULL.csv',
'S5_STRICT_community_counts.csv':'inputs/STRICT.csv',
'S6_community_rankings.csv':'reused_tables/T7.csv',
'S7_own_eligible_pairs.csv':'reused_tables/T9.csv',
'S7_common_eligible_pairs.csv':'reused_tables/T10.csv',
'S7_non_nano_pairs.csv':'reused_tables/T12.csv',
'S8_reference_gap_bins.csv':'reused_tables/T11.csv',
'S9_correlations.csv':'supplement_details/S9_field_pair_correlations.csv',
'S9_summary.csv':'supplement_details/S9_correlation_summary.csv',
'S9_field_pair_medians.csv':'reused_tables/T13.csv',
'S10_classification_crosstab.csv':'reused_tables/T14a.csv',
'S10_any_exclusions.csv':'reused_tables/T14b.csv',
'S10_matching_ledger.csv':'supplement_details/S10_matching_ledger.csv',
'S10_matching_summary.csv':'supplement_details/S10_matching_summary.csv',
'S11_field_splits.csv':'reused_tables/S11.csv',
'S12_field_disagreement.csv':'reused_tables/S12.csv',
'S13_bidirectional_magnitude.csv':'reused_tables/S13.csv',
'S14_field_subsets.csv':'reused_tables/S14.csv',
'S15_label_density.csv':'metrics/cardinality.csv',
'S16_nominal_screen.csv':'metrics/significance.csv'}
for target,source in mapping.items():shutil.copyfile(root/source,out/target)
with (out/'S1_source_checksums.csv').open('w',newline='') as s:
 w=csv.writer(s);w.writerow(['file','bytes','md5'])
 for line in (root/'input-checksums.txt').read_text().splitlines():w.writerow(line.split())
if not (out/'README.md').exists() and (root/'supplementary_README.md').exists():
 shutil.copyfile(root/'supplementary_README.md',out/'README.md')
print('Supplementary table files assembled:',len(mapping)+1)

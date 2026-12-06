import csv
from pathlib import Path
from statistics import median
p=Path(__file__).resolve().parent
read=lambda f:list(csv.DictReader(open(f)))
cor=read(p/'supplement_details/S9_field_pair_correlations.csv')
names={'4o':'Output_gpt-4o-2024-11-20','4.1':'Output_gpt-4.1-2025-04-14','4.1nano':'Output_gpt-4.1-nano-2025-04-14','5mini':'Output_gpt-5-mini-2025-08-07','5mini_few':'Output_gpt-5-mini-2025-08-07_few','4.1_few':'Output_gpt-4.1-2025-04-14_few','4.1nano_few':'Output_gpt-4.1-nano-2025-04-14_few'}
for row in read(p/'reused_tables/T13.csv'):
 pair={names[row['field_i']],names[row['field_j']]}
 vals=[float(r['rho']) for r in cor if r['sample']==row['sample'] and {r['field1'],r['field2']}==pair]
 assert len(vals)==13 and abs(median(vals)-float(row['median_dimension_spearman']))<=.000050001
print('T13: 42 field-pair medians verified')
expected={('FULL','0.05'):(2515,663,254),('FULL','0.01'):(2195,495,201),('STRICT','0.05'):(2384,549,193),('STRICT','0.01'):(2044,391,150)}
for r in read(p/'metrics/significance.csv'):
 assert tuple(int(r[k]) for k in ['n','rev','b5'])==expected[r['sample'],r['alpha']]
print('S16: all four reported screens match existing reproduced results')

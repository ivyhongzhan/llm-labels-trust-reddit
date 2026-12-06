import csv
from pathlib import Path
from fractions import Fraction as F
from itertools import combinations
p=Path(__file__).resolve().parent;samples={}
for s in ['FULL','STRICT']:
 samples[s]={(r['dimension'],r['community'],r['field']):(int(r['x']),int(r['m'])) for r in csv.DictReader(open(p/'inputs'/(s+'.csv')))}
fields={'4o':'Output_gpt-4o-2024-11-20','4.1':'Output_gpt-4.1-2025-04-14','4.1nano':'Output_gpt-4.1-nano-2025-04-14','5mini':'Output_gpt-5-mini-2025-08-07','5mini_few':'Output_gpt-5-mini-2025-08-07_few','4.1_few':'Output_gpt-4.1-2025-04-14_few','4.1nano_few':'Output_gpt-4.1-nano-2025-04-14_few'}
checks=0
for r in csv.DictReader(open(p/'reused_tables/T3.csv')):
 data=samples[r['sample'].upper()];d=r['dimension'];f=fields[r['field']];cs=sorted(c for dim,c,field in data if dim==d and field==f and data[dim,c,field][1]>=100);v=[F(*data[d,c,f]) for c in cs]
 assert len(cs)==int(r['k'])
 for key,x in [('cond_min',min(v)),('cond_max',max(v)),('cond_mean_eq',sum(v)/len(v))]:
  assert abs(float(r[key])-float(x))<=.000050001,(r,key,x)
  checks+=1
for r in csv.DictReader(open(p/'reused_tables/T9.csv')):
 data=samples[r['sample']];d=r['dimension'];fs=sorted(fields.values());cs=sorted(c for dim,c,f in data if dim==d and f==fs[0] and data[dim,c,f][1]>=100);counts=[0]*4
 for a,b in combinations(cs,2):
  dif=[F(*data[d,a,f])-F(*data[d,b,f]) for f in fs]
  idx=1 if min(dif)<0<max(dif) else (3 if min(dif)==max(dif)==0 else (2 if 0 in dif else 0))
  counts[idx]+=1
 assert counts==[int(r[k]) for k in ['A','B','C','D']],(r,counts)
 checks+=4
print('Existing T3 and T9 checks passed:',checks)

"""Complete remaining checks against existing supplementary outputs.
Usage: python3 finish_verification.py SOURCE_DIR
Run from the project workspace containing revised43.
"""
import csv
import json
import math
import sys
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
from zipfile import ZipFile

HERE=Path(__file__).resolve().parent
OUT=HERE/'supplement_details'
SOURCE=Path(sys.argv[1])
T='Competence Reliability Familiarity Transparency Integrity Benevolence'.split()
D='Incompetence Unreliability Unfamiliarity Opaqueness Dishonesty Malevolence Deception'.split()
short=['4o','4.1','4.1nano','5mini','5mini_few','4.1_few','4.1nano_few']
fields=['GPT-4o','GPT-4.1','GPT-4.1 nano','GPT-5 mini','GPT-5 mini few','GPT-4.1 few','GPT-4.1 nano few']
raw=['Output_gpt-'+s for s in ['4o-2024-11-20','4.1-2025-04-14','4.1-nano-2025-04-14','5-mini-2025-08-07','5-mini-2025-08-07_few','4.1-2025-04-14_few','4.1-nano-2025-04-14_few']]
checks=Counter()
def read(path):
 return list(csv.DictReader(open(path,encoding='utf-8-sig')))
def save(name,rows):
 with (OUT/name).open('w',newline='') as s:
  w=csv.DictWriter(s,fieldnames=list(dict.fromkeys(k for r in rows for k in r)));w.writeheader();w.writerows(rows)
def check(ok,section,detail):
 if not ok: raise AssertionError((section,detail))
 checks[section]+=1
with ZipFile(SOURCE/'Dimensions_of_Trust_json.zip') as z:
 name,=[n for n in z.namelist() if n.endswith('.json') and not n.startswith('__MACOSX')]
 rows=json.load(z.open(name))
canon={d.lower():d for d in T+D};excluded={'googleai','aistartups','aiethics'}
status=defaultdict(Counter);cross=Counter();cross_ids=defaultdict(set);density=defaultdict(Counter);class_counts=defaultdict(Counter);hits=Counter();den=Counter();cross_rows=[]
for r in rows:
 c=r['subreddit'].casefold()
 if c in excluded:continue
 parsed=[];states=[]
 for f in raw:
  tokens={x.strip().lower() for x in (r[f] or '').split(',') if x.strip()}
  match=tokens&canon.keys()
  state='canonical_only' if tokens and tokens<=canon.keys() else ('mixed' if match else ('noncanonical_only' if tokens else 'empty'))
  status[f][state]+=1;states.append(state);parsed.append({canon[x] for x in match})
 strict=all(s=='canonical_only' for s in states);label=r['LLM_Predictions']
 for sample in (['FULL','STRICT'] if strict else ['FULL']):
  class_counts[sample][label]+=1
  for f,ds in zip(raw,parsed):
   density[sample,f,'All'][len(ds)]+=1
   for side,dims in [('Trust',T),('Distrust',D)]:
    if label in (side,'Both'):
     den[sample,c,side]=den.get((sample,c,side),0) # denominators are incremented once below
     density[sample,f,side][len(ds&set(dims))]+=1
     for d in ds&set(dims):hits[sample,c,f,d]+=1
  for side in ['Trust','Distrust']:
   if label in (side,'Both'):den[sample,c,side]+=1
 for f,ds in zip(raw,parsed):
  wrong=(ds&set(D)) if label=='Trust' else ((ds&set(T)) if label=='Distrust' else set())
  for d in wrong:
   cross[f]+=1;cross_ids[f].add(r['id']);cross_rows.append(dict(record_id=r['id'],field=f,label=label,dimension=d))
for r in read(HERE/'reused_tables/T8.csv'):
 f=raw[short.index(r['field'])]
 for k in ['canonical_only','mixed','noncanonical_only','empty']:
  check(status[f][k]==int(r[k]),'S3',r)
 check(cross[f]==int(r['cross_hits']) and len(cross_ids[f])==int(r['cross_unique_ids']),'S3',r)
save('S3_cross_polarity_hits.csv',cross_rows)
for r in read(HERE/'metrics/cardinality.csv'):
 f=raw[fields.index(r['field'])];freq=density[r['sample'],f,r['scope']];n=sum(freq.values());k=sum(a*b for a,b in freq.items());ss=sum(a*a*b for a,b in freq.items())
 check((n,k,ss)==tuple(int(r[x]) for x in ['n','sum','sum_squares']),'S15',r)
 check(abs(float(r['mean'])-k/n)<1e-12 and abs(float(r['sample_sd'])-math.sqrt(F(ss*n-k*k,n*(n-1))))<1e-12,'S15',r)
for s,expected in [('FULL',(71429,60667,2961)),('STRICT',(59311,51636,2167))]:
 check(tuple(class_counts[s][k] for k in ['Trust','Distrust','Both'])==expected,'Table1',s)
# Validate the old integer inputs against raw counts, once for both samples.
for s in ['FULL','STRICT']:
 for r in read((HERE/'inputs')/(s+'.csv')):
  d,c,f=r['dimension'],r['community'],r['field'];side='Trust' if d in T else 'Distrust'
  check((int(r['x']),int(r['m']))==(hits[s,c,f,d],den[s,c,side]),'raw_count_inputs',(s,d,c,f))
# Preserve prior S11-S14 outputs; compare their deterministic exact computation.
import importlib.util,tempfile
spec=importlib.util.spec_from_file_location('section43',(HERE/'section43.py'));module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
with tempfile.TemporaryDirectory() as temp:
 module.run(module.read_counts((HERE/'inputs/FULL.csv')),module.read_counts((HERE/'inputs/STRICT.csv')),Path(temp))
 for i in range(11,15):
  a=read(Path(temp)/('S'+str(i)+'.csv'));b=read((HERE/'reused_tables')/('S'+str(i)+'.csv'))
  # S11 rows originate from a set; compare independent of row order.
  check(sorted(map(lambda r:tuple(sorted(r.items())),a))==sorted(map(lambda r:tuple(sorted(r.items())),b)),'S11-S14',i)
# S8 existing bins, computed on the common community set.
for r in read(HERE/'reused_tables/T11.csv'):
 s,d=r['sample'],r['dimension'];side='Trust' if d in T else 'Distrust'
 cs=sorted({c for sample,c,polarity in den if sample==s and polarity==side and min(den[x,c,side] for x in ['FULL','STRICT'])>=100})
 bins=['0to1','1to5','5to10','10plus'];counts=[0]*4
 for a,b in combinations(cs,2):
  dif=[F(hits[s,a,f,d],den[s,a,side])-F(hits[s,b,f,d],den[s,b,side]) for f in raw]
  bucket=sum(abs(dif[5])*100>=v for v in [1,5,10])
  if bins[bucket]!=r['bin_pp']:continue
  idx=1 if min(dif)<0<max(dif) else (3 if min(dif)==max(dif)==0 else (2 if 0 in dif else 0));counts[idx]+=1
 check(counts==[int(r[k]) for k in ['A','B','C','D']],'S8',r)
# Source human Any matching is independent of the author's earlier 120-title exercise.
human=read(SOURCE/'AnnotatedData_Trust_2026.csv');grouped=defaultdict(list)
for r in human:grouped[r['id']].append(r)
with ZipFile(SOURCE/'Trust_Classification_json.zip') as z:
 name,=[n for n in z.namelist() if n.endswith('.json') and not n.startswith('__MACOSX')];released={r['id']:r['LLM_Predictions'] for r in json.load(z.open(name))}
for r in read(HERE/'reused_tables/T14b.csv'):
 d=r['dimension'];positive=excluded_count=conflict=0
 for key,group in grouped.items():
  if key not in released:continue
  vals={row[d+'_any'].strip() for row in group}
  if len(vals)>1:conflict+=1;continue
  if vals=={'1'}:
   positive+=1
   human_labels={row['majority_Label'].strip() for row in group}
   excluded_count+=released[key]=='Neither' and len(human_labels)==1 and next(iter(human_labels)) in {'Trust','Distrust','Both'}
 check((positive,excluded_count,conflict)==tuple(int(r[k]) for k in ['matched_Any','gated_Any','duplicate_disagreement_ids']),'S10_Any',r)
# S4 table2 already checked previously; check raw fractions against plotted counts.
for r in read(HERE/'metrics/fig2_data.csv'):
 s,d,f=r['sample'],r['dimension'],raw[fields.index(r['field'])];side=r['side'];x=sum(v for (a,c,b,e),v in hits.items() if a==s and b==f and e==d);m=sum(v for (a,c,b),v in den.items() if a==s and b==side)
 check((x,m)==(int(r['x']),int(r['m'])),'S4',r)
save('remaining_check_counts.csv',[dict(section=k,passed=v) for k,v in checks.items()])
print(dict(checks));print('ALL REMAINING CHECKS PASSED')

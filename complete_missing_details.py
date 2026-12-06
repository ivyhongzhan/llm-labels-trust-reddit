"""Generate only missing audit details, reusing existing community counts.
Run: python3 complete_missing_details.py SOURCE_DIR COUNTS_DIR
SOURCE_DIR contains the released classification ZIP and human CSV.
COUNTS_DIR contains the previously generated FULL.csv and STRICT.csv.
"""
import csv
import json
import math
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
from pathlib import Path
from statistics import median
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
OUT = HERE / 'supplement_details'
OUT.mkdir(exist_ok=True)
source, inputs = map(Path, sys.argv[1:])

def save(name, rows):
    with (OUT / name).open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(dict.fromkeys(k for row in rows for k in row)))
        writer.writeheader()
        writer.writerows(rows)

with ZipFile(source / 'Trust_Classification_json.zip') as archive:
    name, = [n for n in archive.namelist() if n.endswith('.json') and not n.startswith('__MACOSX')]
    records = json.load(archive.open(name))
released = {r['id']:r['LLM_Predictions'] for r in records}
classes = ['Trust','Distrust','Both','Neither']
excluded = {'googleai','aistartups','aiethics'}
community_counts = defaultdict(Counter)
for r in records:
    community_counts[r['subreddit'].casefold()][r['LLM_Predictions'] or 'Missing'] += 1
core = {c:v for c,v in community_counts.items() if c not in excluded}
total = sum((Counter({k:v[k] for k in classes}) for v in core.values()), Counter())
n = sum(total.values())
gap = Fraction(100*(total['Trust']-total['Distrust']),n)
eq = sum(Fraction(100*(v['Trust']-v['Distrust']),sum(v[k] for k in classes)) for v in core.values()) / len(core)
rows = []
for c,v in sorted(community_counts.items()):
    valid = sum(v[k] for k in classes)
    row = dict(community=c,in_core=c in core,valid=valid,missing=v['Missing'],**{k:v[k] for k in classes})
    row['gap_pp'] = float(Fraction(100*(v['Trust']-v['Distrust']),valid))
    if c in core:
        row['leave_out_gap_pp'] = float(Fraction(100*((total['Trust']-v['Trust'])-(total['Distrust']-v['Distrust'])),n-valid))
        row['centred_contribution_pp'] = float((Fraction(valid,n)-Fraction(1,len(core)))*(Fraction(100*(v['Trust']-v['Distrust']),valid)-eq))
    rows.append(row)
save('S2_community_classification.csv',rows)

# Average ranks, then Pearson correlation of ranks implements Spearman with ties.
def ranks(values):
    order = sorted(range(len(values)),key=values.__getitem__)
    result = [0.0]*len(values)
    start = 0
    while start < len(order):
        end = start+1
        while end < len(order) and values[order[end]] == values[order[start]]:
            end += 1
        for i in order[start:end]:
            result[i] = (start+1+end)/2
        start = end
    return result

def spearman(a,b):
    a,b = ranks(a),ranks(b)
    am,bm = sum(a)/len(a),sum(b)/len(b)
    numerator = sum((x-am)*(y-bm) for x,y in zip(a,b))
    denominator = math.sqrt(sum((x-am)**2 for x in a)*sum((y-bm)**2 for y in b))
    return numerator/denominator if denominator else None

samples = {}
for sample in ['FULL','STRICT']:
    with (inputs/(sample+'.csv')).open() as stream:
        samples[sample] = {(r['dimension'],r['community'],r['field']):(int(r['x']),int(r['m'])) for r in csv.DictReader(stream)}
fields = sorted({f for d,c,f in samples['FULL']})
dims = sorted({d for d,c,f in samples['FULL']})
correlations = []
summaries = []
for sample,data in samples.items():
    for d in dims:
        communities = sorted({c for dim,c,f in data if dim==d and all(samples[s][d,c,fields[0]][1]>=100 for s in samples)})
        rates = {f:[Fraction(*data[d,c,f]) for c in communities] for f in fields}
        for a,b in combinations(fields,2):
            correlations.append(dict(sample=sample,dimension=d,field1=a,field2=b,communities=len(communities),rho=spearman(rates[a],rates[b])))
        for selection in ['seven','five_non_nano']:
            vals = [r['rho'] for r in correlations if r['sample']==sample and r['dimension']==d and (selection=='seven' or ('nano' not in r['field1'] and 'nano' not in r['field2']))]
            summaries.append(dict(sample=sample,dimension=d,selection=selection,minimum=min(vals),median=median(vals),maximum=max(vals)))
save('S9_field_pair_correlations.csv',correlations)
save('S9_correlation_summary.csv',summaries)
# Existing T10 and T12 report rounded values. Verify rather than regenerate them.
verified = 0
for filename,selection in [('T10.csv','seven'),('T12.csv','five_non_nano')]:
    with (HERE/'reused_tables'/filename).open() as stream:
        for row in csv.DictReader(stream):
            match = next(r for r in summaries if r['sample']==row['sample'] and r['dimension']==row['dimension'] and r['selection']==selection)
            for old,new in [('spearman_min','minimum'),('spearman_median','median')]:
                assert abs(float(row[old])-match[new])<=0.000050001,(filename,row,match)
                verified += 1

with (source/'AnnotatedData_Trust_2026.csv').open(encoding='utf-8-sig',newline='') as stream:
    human = list(csv.DictReader(stream))
ledger = []
summary = []
for minimum in [0,3]:
    grouped = defaultdict(list)
    for r in human:
        if int(r['agreement_level'].split('/')[0])>=minimum:
            grouped[r['id']].append(r)
    counts = Counter()
    cross = Counter()
    for record_id,group in grouped.items():
        labels = {r['majority_Label'].strip() for r in group}
        label = next(iter(labels)) if len(labels)==1 else ''
        status = 'conflict' if len(labels)>1 else ('single' if label in classes else 'tied')
        matched = record_id in released
        counts['unique_ids']+=1
        if matched:
            counts['matched']+=1
            counts[status]+=1
            if status=='single':
                cross[label,released[record_id]]+=1
                counts['agree']+=label==released[record_id]
                if label!='Neither':
                    counts['non_neither']+=1
                    counts['excluded']+=released[record_id]=='Neither'
        ledger.append(dict(minimum_votes=minimum,record_id=record_id,rows=len(group),matched=matched,status=status,human_labels='|'.join(sorted(labels)),released_label=released.get(record_id,'')))
    expected = (2633,2306,326,1,1921,167) if minimum==0 else (2178,2177,0,1,1817,146)
    assert tuple(counts[k] for k in ['matched','single','tied','conflict','non_neither','excluded'])==expected
    summary.append(dict(minimum_votes=minimum,**counts))
    for (a,b),count in cross.items():
        summary.append(dict(minimum_votes=minimum,human=a,released=b,count=count))
save('S10_matching_ledger.csv',ledger)
save('S10_matching_summary.csv',summary)
print('Existing correlation summary cells verified:',verified)
print('Source classification ledger:',len(rows),'communities')
print('Spearman detail:',len(correlations),'rows')
print('Human matching assertions passed for both vote thresholds')

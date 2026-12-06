"""python step1_compute_metrics.py [archive_directory]. Outputs go to ./metrics."""
import csv
import json
import math
import sys
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
from statistics import mean
from zipfile import ZipFile

ROOT = Path(sys.argv[1]) if len(sys.argv)>1 else Path.cwd()
OUT = Path('metrics')
OUT.mkdir(exist_ok=True)
T = 'Competence Reliability Familiarity Transparency Integrity Benevolence'.split()
D = 'Incompetence Unreliability Unfamiliarity Opaqueness Dishonesty Malevolence Deception'.split()
fields = ['GPT-4o','GPT-4.1','GPT-4.1 nano','GPT-5 mini','GPT-5 mini few','GPT-4.1 few','GPT-4.1 nano few']
raw = ['Output_gpt-'+x for x in ['4o-2024-11-20','4.1-2025-04-14','4.1-nano-2025-04-14','5-mini-2025-08-07','5-mini-2025-08-07_few','4.1-2025-04-14_few','4.1-nano-2025-04-14_few']]
excluded = {'googleai','aistartups','aiethics'}
labels = ['Trust','Distrust','Both','Neither']

def load(name, required):
    with ZipFile(ROOT/(name+'_json.zip')) as z:
        files=[n for n in z.namelist() if n.endswith('.json') and not n.startswith('__MACOSX')]
        assert len(files)==1, files
        rows=json.load(z.open(files[0]))
    assert isinstance(rows,list) and all(required<=r.keys() for r in rows), name
    assert len({r['id'] for r in rows})==len(rows)
    print(name,files[0],len(rows))
    return rows

def save(name,rows):
    with (OUT/(name+'.csv')).open('w',newline='') as stream:
        w=csv.DictWriter(stream,fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
        w.writeheader()
        w.writerows(rows)

keys={'id','subreddit','LLM_Predictions'}
cls=load('Trust_Classification',keys)
names={r['subreddit'].casefold():r['subreddit'] for r in cls}
assert len(names)==42 and len(cls)==230575
core=[r for r in cls if r['subreddit'].casefold() not in excluded]
assert len(core)==230568
valid_cls_39=[r for r in core if r['LLM_Predictions'] in labels]
assert len(valid_cls_39)==230567
assert [r['subreddit'].lower() for r in core if r['LLM_Predictions'] not in labels]==['chatgptcoding']
counts=defaultdict(Counter)
gate={}
for r in valid_cls_39:
    c=r['subreddit'].casefold()
    label=r['LLM_Predictions']
    counts[c][label]+=1
    if label!='Neither':
        gate[r['id']]=(c,label)
total=sum(counts.values(),Counter())
assert [total[l] for l in labels]==[71429,60667,2961,95510] and len(counts)==39
def shares(cnt):
    n=sum(cnt.values())
    return [F(cnt[l],n)*100 for l in labels[:2]]+[F(cnt['Trust']-cnt['Distrust'],n)*100]
community={c:shares(cnt) for c,cnt in counts.items()}
def average(cs):
    return list(map(mean,zip(*(community[c] for c in cs))))
large=[c for c in counts if sum(counts[c].values())>=100]
assert len(large)==35
rw=shares(total)
eq=average(counts)
loo=[shares(total-cnt) for cnt in counts.values()]
rows=[]
for name,values in [('Record',rw),('Equal',eq),('Equal 100+',average(large))]:
    for metric,v in zip(['Trust','Distrust','Gap'],values):
        rows.append(dict(group=name,metric=metric,value=float(v),exact=str(v)))
for i,m in enumerate(['Trust','Distrust','Gap']):
    vals=[v[i] for v in loo]
    rows.append(dict(group='Leave one out',metric=m,low=float(min(vals)),high=float(max(vals)),low_exact=str(min(vals)),high_exact=str(max(vals))))
contrib={c:(F(sum(cnt.values()),230567)-F(1,39))*(community[c][2]-eq[2]) for c,cnt in counts.items()}
assert sum(contrib.values())==rw[2]-eq[2]
for c,v in sorted(contrib.items(),key=lambda item:-abs(item[1])):
    rows.append(dict(group='Contribution',metric=names[c],value=float(v),exact=str(v)))
save('fig1_data',rows)

dim_full_39=[r for r in load('Dimensions_of_Trust',keys|set(raw)) if r['subreddit'].casefold() not in excluded]
assert len(dim_full_39)==135057
assert gate=={r['id']:(r['subreddit'].casefold(),r['LLM_Predictions']) for r in dim_full_39}
den=Counter()
hits=Counter()
moments=defaultdict(Counter)
dim_strict_39=[]
canon={d.lower():d for d in T+D}
for r in dim_full_39:
    parsed=[]
    clean=True
    for f in raw:
        tokens={x.strip().lower() for x in (r[f] or '').split(',') if x.strip()}
        clean=clean and bool(tokens) and tokens<=canon.keys()
        parsed.append({canon[x] for x in tokens if x in canon})
    if clean:
        dim_strict_39.append(r['id'])
    c,label=gate[r['id']]
    for s in (['FULL','STRICT'] if clean else ['FULL']):
        for side,dims in [('Trust',T),('Distrust',D)]:
            if label not in (side,'Both'):
                continue
            den[s,c,side]+=1
            for f,ds in enumerate(parsed):
                matched=ds.intersection(dims)
                moments[s,f,side][len(matched)]+=1
                for d in matched:
                    hits[s,c,f,d]+=1
        for f,ds in enumerate(parsed):
            moments[s,f,'All'][len(ds)]+=1
assert len(dim_strict_39)==113114
card=[]
for (s,f,scope),freq in sorted(moments.items()):
    n=sum(freq.values())
    k=sum(x*y for x,y in freq.items())
    ss=sum(x*x*y for x,y in freq.items())
    var=F(ss*n-k*k,n*(n-1))
    card.append(dict(sample=s,field=fields[f],scope=scope,n=n,sum=k,sum_squares=ss,mean=k/n,sample_sd=math.sqrt(var)))
save('cardinality',card)
fig2=[]
fig3=[]
fig4=[]
sig=[]
for s in ['FULL','STRICT']:
    pooled=Counter()
    subset_counts=Counter()
    bins=defaultdict(Counter)
    tests=defaultdict(Counter)
    for side,dims in [('Trust',T),('Distrust',D)]:
        eligible=[c for c in counts if den[s,c,side]>=100]
        common=sorted(c for c in eligible if min(den[a,c,side] for a in ['FULL','STRICT'])>=100)
        assert len(common)==(29 if side=='Trust' else 20)
        assert len(eligible)==(29 if side=='Trust' else (24 if s=='FULL' else 20))
        for f,field in enumerate(fields):
            rank=Counter()
            for c in eligible:
                h={d:hits[s,c,f,d] for d in dims}
                target=T[:3] if side=='Trust' else ['Unreliability','Incompetence']
                top=min(h[d] for d in target)>max(h[d] for d in dims if d not in target)
                rank['Top set']+=top
                rank['Strict order']+=top and all(h[a]>h[b] for a,b in zip(target,target[1:]))
                if side=='Trust':
                    first=h[T[0]]>max(h[d] for d in T[1:])
                    assert first==(c!='replika')
                    rank['Competence first']+=first
            for rule,n in rank.items():
                fig3.append(dict(sample=s,side=side,field=field,rule=rule,n=n,total=len(eligible)))
        for d in dims:
            for f,field in enumerate(fields):
                x=sum(hits[s,c,f,d] for c in counts)
                m=sum(den[s,c,side] for c in counts)
                fig2.append(dict(sample=s,side=side,dimension=d,field=field,x=x,m=m,pct=100*x/m))
            rev7=rev5=0
            for a,b in combinations(common,2):
                ma,mb=den[s,a,side],den[s,b,side]
                dif=[F(hits[s,a,f,d],ma)-F(hits[s,b,f,d],mb) for f in range(7)]
                rev=min(dif)<0<max(dif)
                amp=100*min(max(dif),-min(dif)) if rev else 0
                rev7+=rev
                for sub in combinations(range(7),5):
                    vals=[dif[i] for i in sub]
                    flip=min(vals)<0<max(vals)
                    subset_counts[sub]+=flip
                    if sub==(0,1,3,4,5):
                        rev5+=flip
                bucket=sum(abs(dif[5])*100>=v for v in [1,5,10])
                bins[bucket].update(n=1,rev=rev)
                pool=F(hits[s,a,5,d]+hits[s,b,5,d],ma+mb)
                variance=pool*(1-pool)*(F(1,ma)+F(1,mb))
                p=math.erfc(abs(dif[5])/math.sqrt(2*variance)) if variance else 1.
                for alpha in [.05,.01]:
                    if p<alpha:
                        tests[alpha].update(n=1,rev=rev,b5=amp>=5)
            n=math.comb(len(common),2)
            pooled.update(n=n,rev=rev7)
            fig4.append(dict(sample=s,panel='A',item=d,n=n,rev7=rev7,rev5=rev5))
    assert (pooled['rev'],pooled['n'])==((1613 if s=='FULL' else 1563),3766)
    for bucket,result in sorted(bins.items()):
        fig4.append(dict(sample=s,panel='B',item=bucket,**result))
    for sub,n in subset_counts.items():
        fig4.append(dict(sample=s,panel='C',item='|'.join(map(str,sub)),rev=n,n=3766))
    for alpha,v in tests.items():
        sig.append(dict(sample=s,alpha=alpha,**v,reversal_pct=100*v['rev']/v['n'],b5_pct=100*v['b5']/v['n']))
for name,data in [('fig2_data',fig2),('fig3_data',fig3),('fig4_data',fig4),('significance',sig)]:
    save(name,data)
print('Cardinality (sample SD), then unadjusted reference-field z screens:')
for row in card+sig:
    print(*row.values(),sep=' | ')

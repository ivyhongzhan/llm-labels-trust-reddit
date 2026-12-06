"""Usage: python3 section43.py FULL.csv STRICT.csv output_dir
Long CSV columns: community,dimension,field,x,m (extra columns allowed).
Quartiles use linear interpolation at (n-1)p. Rank 1 = lowest reversal rate.
Tied subsets share competition rank. Percentages use unrounded fractions.
"""
import argparse
import csv
from fractions import Fraction
from itertools import combinations
from pathlib import Path
from statistics import median, quantiles

TRUST = set("Competence Reliability Familiarity Transparency Integrity Benevolence".split())
DISTRUST = set("Incompetence Unreliability Unfamiliarity Opaqueness Dishonesty Malevolence Deception".split())
DIMS = sorted(TRUST | DISTRUST)


def read_counts(path):
    counts = {}
    with open(path, encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            key = tuple(row[k].strip() for k in ("dimension", "community", "field"))
            x, m = int(row["x"]), int(row["m"])
            if key in counts or not 0 <= x <= m:
                raise ValueError(f"Duplicate key or invalid counts: {key}")
            counts[key] = x, m
    return counts


def eligible(counts, d, fields):
    communities = {c for dim, c, f in counts if dim == d}
    selected = set()
    for c in communities:
        denominators = {counts[d, c, f][1] for f in fields}
        if len(denominators) != 1:
            raise ValueError(f"Inconsistent denominators: {d}, {c}")
        if denominators.pop() >= 100:
            selected.add(c)
    return selected


def category(values):
    if min(values) < 0 < max(values):
        return "reversal"
    if min(values) == max(values) == 0:
        return "all_tied"
    return "weak_same" if 0 in values else "strict_same"


def pct(n, d):
    return Fraction(100*n, d)


def summary(values):
    return dict(minimum=min(values), median=median(values), maximum=max(values))


def run(full, strict, output):
    samples = {"FULL": full, "STRICT": strict}
    fields = sorted({f for d, c, f in full})
    assert len(fields) == 7 and set(fields) == {f for d, c, f in strict}
    assert all({d for d, c, f in data} == set(DIMS) for data in samples.values())
    groups = {d: sorted(eligible(full,d,fields) & eligible(strict,d,fields)) for d in DIMS}
    assert all(len(cs) == (29 if d in TRUST else 20) for d,cs in groups.items())
    tables = {i: [] for i in range(11,15)}
    subsets = [s for k in (7,5,6) for s in combinations(range(7),k)]
    for sample, data in samples.items():
        def emit(table, **row):
            tables[table].append(dict(sample=sample, **row))

        patterns = {}
        amplitudes = []
        results = {s: {} for s in subsets}
        for d, communities in groups.items():
            rates = {c: [Fraction(*data[d,c,f]) for f in fields] for c in communities}
            differences = [tuple(x-y for x,y in zip(rates[a],rates[b]))
                           for a,b in combinations(communities,2)]
            for v in differences:
                pos, neg, zero = sum(x>0 for x in v), sum(x<0 for x in v), v.count(0)
                assert pos + neg + zero == 7
                if pos and neg:
                    key = max(pos,neg), min(pos,neg), zero
                    patterns[key] = patterns.get(key,0) + 1
                    amplitudes.append(100 * min(max(v), -min(v)))
            rates_q = []
            for i,j in combinations(range(7),2):
                opposite = sum(v[i]*v[j]<0 for v in differences)
                zero = sum(v[i]==0 or v[j]==0 for v in differences)
                q = Fraction(opposite,len(differences))
                rates_q.append(q)
                emit(12,dimension=d,field1=fields[i],field2=fields[j],opposite=opposite,
                     with_zero=zero,pairs=len(differences),Q=q)
            emit(12,dimension=d,**summary(rates_q))
            for s in subsets:
                classes = [category([v[i] for i in s]) for v in differences]
                rev = {i for i,c in enumerate(classes) if c=="reversal"}
                if len(s)==7:
                    baseline = rev
                assert rev <= baseline
                counts = {c: classes.count(c) for c in ("reversal","all_tied","weak_same","strict_same")}
                assert sum(counts.values()) == len(differences)
                results[s][d] = counts
        total = sum(len(cs)*(len(cs)-1)//2 for cs in groups.values())
        assert total == 3766
        nr = len(amplitudes)
        for key in {(6,1,0),(5,2,0),(4,3,0)} | patterns.keys():
            count = patterns.get(key,0)
            emit(11,major=key[0],minor=key[1],ties=key[2],n=count,reversals=nr,pct=pct(count,nr))
        tied = sum(n for k,n in patterns.items() if k[2])
        emit(11,group="any_tie",n=tied,reversals=nr,pct=pct(tied,nr))
        q1,_,q3 = quantiles(amplitudes,method="inclusive")
        emit(13,median=median(amplitudes),q1=q1,q3=q3,iqr=q3-q1,maximum=max(amplitudes))
        hits = [sum(b>=t for b in amplitudes) for t in (1,5,10)]
        assert hits[0]>=hits[1]>=hits[2]
        for threshold,n in zip((1,5,10),hits):
            emit(13,threshold_pp=threshold,n=n,all_pairs=total,reversals=nr,
                 pct_all=pct(n,total),pct_reversals=pct(n,nr))
        for s, dims in results.items():
            dims["overall"] = {c: sum(dims[d][c] for d in DIMS) for c in dims[DIMS[0]]}
        for d in DIMS+["overall"]:
            rates = {s:pct(dims[d]["reversal"],sum(dims[d].values())) for s,dims in results.items()}
            five = [v for s,v in rates.items() if len(s)==5]
            for s,v in rates.items():
                dropped = [f for i,f in enumerate(fields) if i not in s]
                emit(14,dimension=d,k=len(s),dropped="|".join(dropped),pct=v,
                     change_pp=v-rates[subsets[0]],rank_low=(1+sum(x<v for x in five) if len(s)==5 else ""),
                     no_nano=(len(s)==5 and all("nano" in f.lower() for f in dropped)),
                     **results[s][d])
            emit(14,dimension=d,k=5,**summary(five))
    output.mkdir(parents=True,exist_ok=True)
    for i,rows in tables.items():
        with (output/f"S{i}.csv").open("w",newline="",encoding="utf-8") as stream:
            writer = csv.DictWriter(stream,fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
            writer.writeheader()
            for row in rows:
                writer.writerow({k:format(float(v),".10f") if isinstance(v,Fraction) else v for k,v in row.items()})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("full","strict","output"):
        parser.add_argument(arg,type=Path)
    args = parser.parse_args()
    run(read_counts(args.full),read_counts(args.strict),args.output)

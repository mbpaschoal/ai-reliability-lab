"""Paired scoring of locally recorded, synthetic outcomes. No inference."""
from pathlib import Path
import json
import sys
from design import design,manifest,HERE,BASE
from receipts import reconcile,require
sys.path.insert(0,str(BASE))
from score import describe,paired,FIELDS

MODELS=('qwen','granite','phi')
ARMS=('A','B','C','proposed','D')
PAIRS=[('A','B'),('B','C'),('C','proposed'),('proposed','D'),('C','D'),('A','D')]


def batch(folder,m):
    cases=design()
    rows=[json.loads(line) for line in (folder/(m+'-main.jsonl')).read_text().splitlines()]
    reconcile(rows,[r['lines'] for r in cases],m)
    index={}
    for r in rows:
        h=r['calls']['A']['doc_hash']
        index[h,r['rep']]=r
    for stage in ('A','B','C1','C2'):
        require(len({r['calls'][stage]['system_hash'] for r in rows})==1)
    result={}
    for e,row in zip(cases,rows):
        h=row['calls']['A']['doc_hash']
        group=[index[h,t] for t in (1,2,3)]
        for stage in ('A','B','C1'):
            for key in ('tokens_hash','text_hash'):
                require(len({r['calls'][stage][key] for r in group})==1)
        result[e['id']]=(e['v1'],group)
    return result


def arm_stats(data,ids,a):
    codes=[[r[a] for r in data[i][1]] for i in ids]
    target=[data[i][0] for i in ids]
    first=[x[0] for x in codes]
    hits=[[v is not None and v[f]==k[f] for f in range(3)]+[v==k] for v,k in zip(first,target)]
    fields={f:sum(values) for f,values in zip(FIELDS,zip(*hits))}
    critical={}
    for c in 'UR':
        indices=[j for j,k in enumerate(target) if k[1]==c]
        critical[c]=dict(n=len(indices),correct=sum(hits[j][1] for j in indices),
                         missed=[ids[j] for j in indices if not hits[j][1]],
                         missed_all_runs=sum(not v or v[1]!=c for j in indices for v in codes[j]))
    n=len(ids)
    rejected=first.count(None)
    any_rejected=sum(x.count(None) for x in codes)
    stable=sum(bool(g[0]) and len(set(g))==1 for g in codes)
    times=describe([r['times'][a] for i in ids for r in data[i][1]]) if a!='proposed' else None
    gates=dict(complete=any_rejected==0,critical=not any(x['missed_all_runs'] for x in critical.values()),
               exact=fields['all']/n>=.95,stable=stable/n>=.95,
               time=bool(times and times['p95_nearest_rank']<=5000))
    return dict(n=n,codes=codes,fields=fields,critical=critical,stable=stable,
                abstain=rejected,abstain_all_runs=any_rejected,answered=n-rejected,
                wrong_answered=n-rejected-fields['all'],
                false_urgent=sum(bool(p and p[1]=='U' and k[1]!='U') for p,k in zip(first,target)),
                latency_ms=times,gates=gates,eligible=all(gates.values())),hits


def split(data,s):
    ids=sorted(i for i in data if i.startswith(s))
    arms,hits={},{}
    for a in ARMS:
        arms[a],hits[a]=arm_stats(data,ids,a)
    contrasts={}
    for a,b in PAIRS:
        contrasts[a+'-'+b]={f:paired(list(x),list(y)) for f,x,y in zip(FIELDS,zip(*hits[a]),zip(*hits[b]))}
    return dict(ids=ids,arms=arms,paired=contrasts)


def build(folder):
    require(manifest()==json.loads((HERE/'freeze.json').read_text()))
    out={}
    for m in MODELS:
        data=batch(folder,m)
        calls=[c for _,g in data.values() for r in g for c in r['calls'].values()]
        out[m]=dict(turns=len(calls),prompt_tokens=describe([r['prompt'] for r in calls]),
                    total_input=sum(r['prompt'] for r in calls),
                    total_output=sum(r['generated'] for r in calls),
                    **{s:split(data,s) for s in 'GHJK'})
    return out


if __name__=='__main__':
    print(json.dumps(build(Path(sys.argv[1])),allow_nan=False,separators=(',',':')))

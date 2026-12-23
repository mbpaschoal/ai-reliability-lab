"""Build a synthetic report from three complete local runs. Never export free text."""
from collections import Counter
from itertools import combinations, product
import json
import math
from pathlib import Path
import re
import sys

from run import ARMS, HERE, MODELS, engine, examples
from score import describe, paired, FIELDS

ALL = ARMS + ['validated']
CONTRASTS = [('4B','plain'),('4B','spaced'),('4B','words'),('words','free'),
             ('words','steps'),('generic','structured'),('structured','4B'),('4B','validated')]
SEEDS = engine.CFG['seeds']
DATA = {r['id']:r['lines'] for r in examples()}


def require(test):
    if not test:
        raise ValueError('invalid measurement or design')


def labels():
    key = json.loads((engine.ROOT/'key.json').read_text())
    d = {i:{v:r['kind']+r[v]+str(r['line']) for v in ('v1','v2')} for i,r in key.items()}
    for r in json.loads((HERE/'holdout.json').read_text()):
        d[r['id']] = {v:r[v] for v in ('v1','v2')}
    require(set(d)==set(DATA) and len(d)==43)
    return d


KEY = labels()


def load(path,model):
    rows = {}
    for line in path.read_text().splitlines():
        r = json.loads(line)
        i,a,t = r['id'],r['arm'],r['rep']
        k = i,a,t
        require(k not in rows and i in KEY and a in ALL and t in (1,2,3))
        require(r['model']==model and r['seed']==SEEDS[t-1])
        require(0 < r['prompt']==r['evaluated'] <= 2016 and 1<=r['generated']<=32)
        require(r['stop'] in ('eos','word','limit') and (r['stop']!='limit' or r['out'] is None))
        require(r['out'] is None or re.fullmatch('[AC][UNR][123]',r['out']))
        require(math.isfinite(r['ms']) and r['ms']>=0 and 0<r['rss_bytes']<=8192*1048576)
        require(all(re.fullmatch('[a-f0-9]{64}',r[f+'_sha256']) for f in
                    ('input','tokens','procedure','output')))
        rows[k]=r
    require(set(rows)==set(product(KEY,ALL,(1,2,3))))
    for i,t in product(KEY,(1,2,3)):
        base=rows[i,'4B',t]
        check=rows[i,'validated',t]
        require(check['seq']==base['seq'] and check['out']==engine.checked(base['out'],DATA[i]))
        require(rows[i,'free',t]['tokens_sha256']==rows[i,'words',t]['tokens_sha256'])
        for a in ('spaced','words','free'):
            require(rows[i,a,t]['procedure_sha256']==base['procedure_sha256'])
        for a in ARMS:
            require(rows[i,a,t]['tokens_sha256']==rows[i,a,1]['tokens_sha256'])
    return rows


def hits(code,gold):
    return [bool(code and code[k]==gold[k]) for k in range(3)] + [code==gold]


def changes(a,b):
    return {f:paired(list(x),list(y)) for f,x,y in zip(FIELDS,zip(*a),zip(*b))}


def outcome(rows,ids,a):
    version = 'v2' if a in ('v2','words2') else 'v1'
    reference = [KEY[i][version] for i in ids]
    groups = [[rows[i,a,t] for t in (1,2,3)] for i in ids]
    flat = sum(groups,[])
    codes = [[r['out'] for r in group] for group in groups]
    first = [g[0] for g in codes]
    values = [hits(o,k) for o,k in zip(first,reference)]
    errors = {f:[i for i,h in zip(ids,values) if not h[j]] for j,f in enumerate(FIELDS)}
    critical = {}
    for c in 'UR':
        subset = [j for j,k in enumerate(reference) if k[1]==c]
        critical[c] = dict(n=len(subset),miss=[ids[j] for j in subset if not values[j][1]],
                           misses_all_runs=sum(not o or o[1]!=c for j in subset for o in codes[j]))
    invalid = sum(r['out'] is None for r in flat)
    stable = sum(bool(g[0]) and len(set(g))==1 for g in codes)
    latency = describe([r['ms'] for r in flat])
    rss = max(r['rss_bytes'] for r in flat)
    fields = {f:len(ids)-len(m) for f,m in errors.items()}
    gates = dict(valid=invalid==0,critical=all(not d['misses_all_runs'] for d in critical.values()),
                 accuracy=fields['all']/len(ids)>=.95,stable=stable/len(ids)>=.95,
                 time=latency['p95_nearest_rank']<=5000,memory=rss<8192*1048576)
    return dict(n=len(ids),fields=fields,errors=errors,critical=critical,
                false_urgent=sum(bool(o and o[1]=='U' and k[1]!='U') for o,k in zip(first,reference)),
                invalid=sum(o is None for o in first),invalid_all_runs=invalid,
                limited=sum(r['stop']=='limit' for r in flat),
                stable=stable,latency_ms=latency,max_sample_rss_bytes=rss,
                gates=gates,eligible=all(gates.values()),codes=codes),values


def transition(ids,before,after):
    changed = [i for i in ids if KEY[i]['v1'][1]!=KEY[i]['v2'][1]]
    result = []
    for t in range(3):
        rec = dict(changed=changed,success=[],obsolete=[],lost=[],recovered=[])
        for i,x,y in zip(ids,before['codes'],after['codes']):
            p,q = (x[t] or '---')[1],(y[t] or '---')[1]
            u,v = KEY[i]['v1'][1],KEY[i]['v2'][1]
            if u!=v:
                if p==u and q==v:
                    rec['success'].append(i)
                if q==u:
                    rec['obsolete'].append(i)
            elif (p==u)!=(q==v):
                rec['lost' if p==u else 'recovered'].append(i)
        result.append(rec)
    return result


def split_report(data,split):
    ids = sorted(i for i in KEY if i.startswith(split))
    report = dict(ids=ids,models={},between={})
    scores = {}
    for m,rows in data.items():
        arms = {}
        for a in ALL:
            arms[a],scores[m,a] = outcome(rows,ids,a)
        report['models'][m] = dict(arms=arms,paired={a+'-'+b:changes(scores[m,a],scores[m,b])
                                                   for a,b in CONTRASTS},
                                   policy={a:transition(ids,arms[a],arms[b])
                                           for a,b in [('4B','v2'),('words','words2')]})
    for m,n in combinations(data,2):
        report['between'][m+'-'+n] = {a:changes(scores[m,a],scores[n,a]) for a in ('4B','words')}
    return report


def build(folder):
    for name,h in json.loads((HERE/'freeze.json').read_text()).items():
        require(engine.sha(HERE.parent/name)==h)
    data = {m:load(folder/(m+'.jsonl'),m) for m in MODELS}
    runs = {}
    for m,rows in data.items():
        calls = [r for r in rows.values() if r['arm']!='validated']
        require(sorted(r['seq'] for r in calls)==list(range(1,1291)))
        runs[m] = dict(calls=len(calls),checks=len(rows)-len(calls),
                       input_tokens=describe([r['prompt'] for r in calls]),
                       total_input=sum(r['prompt'] for r in calls),
                       stops=dict(Counter(r['stop'] for r in calls)),
                       first_policy2={s:min(r['seq'] for r in calls if r['id'][0]==s and r['arm']=='v2')
                                      for s in 'DGHJ'})
    return dict(seeds=SEEDS,runs=runs,**{s:split_report(data,s) for s in 'DGHJ'})


if __name__=='__main__':
    print(json.dumps(build(Path(sys.argv[1])),allow_nan=False,separators=(',',':')))

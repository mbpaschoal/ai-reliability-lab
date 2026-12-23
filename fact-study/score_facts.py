"""Analyze paired decisions and the intermediate facts separately."""
import json
from pathlib import Path
import sys
from design import HERE,BASE,design,manifest
from policy import apply,anchor,KEYS
from receipts import reconcile,require
sys.path.insert(0,str(BASE))
from score import FIELDS,describe,paired

MODELS=('qwen','granite','phi')
ARMS=('B','raw','E')


def normalized(d):
    return d.casefold() if d else None


def truth(case):
    return {k:case[k] for k in KEYS}


def fact_stats(cases,rows):
    errors={k:[] for k in ('kind','request','event','date','event_and_date','record')}
    dates=dict(present=0,absent=0,correct_present=0,omitted=0,spurious=0,wrong_value=0)
    grounded=[]
    for c,r in zip(cases,rows):
        f,g=r['facts'],truth(c)
        ok=True
        if r['issues']:
            grounded.append(c['id'])
        for k in ['kind','request']:
            if f[k]!=g[k]:
                errors[k].append(c['id'])
                ok=False
        for j in range(3):
            ref=normalized(g['dates'][j])
            got=normalized(f['dates'][j])
            if ref is None:
                dates['absent']+=1
                dates['spurious']+=int(got is not None)
            else:
                dates['present']+=1
                dates['correct_present']+=int(ref==got)
                dates['omitted']+=int(got is None)
                dates['wrong_value']+=int(got is not None and got!=ref)
            equal=f['events'][j]==g['events'][j]
            loc=[c['id'],j+1]
            if not equal:
                errors['event'].append(loc)
            if ref!=got:
                errors['date'].append(loc)
            if ref!=got or not equal:
                errors['event_and_date'].append(loc)
                ok=False
        if not ok:
            errors['record'].append(c['id'])
    result={}
    for k,v in errors.items():
        n=len(cases)*(3 if k in ('event','date','event_and_date') else 1)
        result[k]=dict(correct=n-len(v),n=n,errors=v)
    return dict(fields=result,dates=dates,anchor_flags=grounded)


def outcome(cases,groups,arm):
    n=len(cases)
    targets=[c['gold'] for c in cases]
    codes=[[r[arm] for r in g] for g in groups]
    first=[g[0] for g in codes]
    hits=[[p is not None and p[i]==t[i] for i in range(3)]+[p==t] for p,t in zip(first,targets)]
    fields={k:sum(v) for k,v in zip(FIELDS,zip(*hits))}
    stability=sum(g[0] is not None and len(set(g))==1 for g in codes)
    critical={}
    for c in 'UR':
        ids=[i for i,t in enumerate(targets) if t[1]==c]
        losses=[cases[i]['id'] for i in ids if not hits[i][1]]
        critical[c]=dict(n=len(ids),missed=losses,detected=len(ids)-len(losses),
                         missed_all_runs=sum(not p or p[1]!=c for i in ids for p in codes[i]))
    invalid=sum(g.count(None) for g in codes)
    latency=describe([r['times'][arm] for g in groups for r in g])
    gates=dict(no_abstention=not invalid,safe=not any(v['missed_all_runs'] for v in critical.values()),
               exact=fields['all']/n>=.95,stable=stability/n>=.95,p95=latency['p95_nearest_rank']<=5000)
    return dict(n=n,fields=fields,critical=critical,stable=stability,abstain=first.count(None),
                abstain_all_runs=invalid,wrong_answered=n-first.count(None)-fields['all'],
                false_urgent=sum(bool(p and p[1]=='U' and t[1]!='U') for p,t in zip(first,targets)),
                latency_ms=latency,gates=gates,codes=codes),hits


def evaluate(cases,rows,model):
    reconcile(rows,[c['lines'] for c in cases],model)
    n=len(cases)
    groups=[[rows[i],rows[2*n-1-i],rows[2*n+i]] for i in range(n)]
    arms,hits={},{}
    for arm in ARMS:
        arms[arm],hits[arm]=outcome(cases,groups,arm)
    pairs={}
    for a,b in [('B','E'),('B','raw'),('raw','E')]:
        pairs[a+'-'+b]={k:paired(list(x),list(y)) for k,x,y in zip(FIELDS,zip(*hits[a]),zip(*hits[b]))}
    facts=fact_stats(cases,rows[:n])
    bad=set(facts['fields']['record']['errors'])
    details=[]
    for i,c in enumerate(cases):
        r=rows[i]
        details.append(dict(id=c['id'],group=c['group'],facts=r['facts'],rule=r['rule'],issues=r['issues'],
                            complete=c['id'] not in bad,**{k:r[k] for k in ARMS}))
    calls=[c for row in rows for c in row['calls'].values()]
    return dict(arms=arms,paired=pairs,facts=facts,first_pass=details,calls=len(calls),
                input_tokens=describe([c['prompt'] for c in calls]),
                total_input=sum(c['prompt'] for c in calls),total_output=sum(c['generated'] for c in calls),
                imperfect_facts_correct_E=[c['id'] for c,case in zip(details,cases) if not c['complete'] and
                                          c['E']==case['gold']])


def build(folder):
    require(manifest()==json.loads((HERE/'freeze.json').read_text()))
    cases=design()
    reference=[]
    for c in cases:
        f=truth(c)
        r=apply(f)
        reference.append(dict(id=c['id'],**r,match=r['code']==c['gold'],issues=anchor(c['lines'],f)))
    results={}
    for m in MODELS:
        records=[json.loads(line) for line in (folder/(m+'-main.jsonl')).read_text().splitlines()]
        results[m]=evaluate(cases,records,m)
    return dict(ids=[r['id'] for r in cases],seeds=[71,137,239],reference=reference,models=results)


if __name__=='__main__':
    print(json.dumps(build(Path(sys.argv[1])),separators=(',',':'),allow_nan=False))

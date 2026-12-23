"""Validate private receipts and compute a public case-level summary."""
from layout import HERE,ROOT,SEEDS,CELLS,MODELS,STAGES,check,cases,sha,schedule,unpack,mismatches
import json
import math
from pathlib import Path
import sys
sys.path.insert(0,str(ROOT/'fact-study'))
from score_facts import apply,anchor,truth,fact_stats,paired,describe,outcome
from policy import extract

CONTRASTS=('00-10','00-01','10-11','01-11','00-11')
POINTS=('raw','common','final')


def verify(rows,docs,model,probe=False):
    order=list(schedule(len(docs),probe))
    check(len(order)==len(rows))
    prompts,systems={},{}
    for r,(seed,i,arm) in zip(rows,order):
        check((r['model'],r['seed'],r['index'],r['arm'])==(model,seed,i,arm))
        lines=docs[i]
        text='\n'.join(f'{j}. {x}' for j,x in enumerate(lines,1))
        calls=r['calls']
        quoted=arm[1]=='1'
        check(set(calls)==set(STAGES) and math.isfinite(r['ms']) and r['ms']>0)
        for k,c in calls.items():
            check(c['doc_hash']==sha(text) and c['stage']==k+('q' if quoted else ''))
            check(1<=c['generated']<=128 and 1<=c['prompt']<=2016 and 0<c['ms']<math.inf)
            check(systems.setdefault((arm,k),c['system_hash'])==c['system_hash'])
            hashes=(c['text_hash'],c['tokens_hash'])
            check(prompts.setdefault((i,arm,k),hashes)==hashes)
        answers,quotes=unpack({k:c['out'] for k,c in calls.items()},quoted)
        f=extract(answers)
        d=apply(f)
        issues=anchor(lines,f)
        bad=mismatches(f,lines,quotes) if quoted else []
        common=None if issues else d['code']
        check((f,quotes,issues,bad,d['rule'])==(r['facts'],r['quotes'],r['issues'],r['bad'],r['rule']))
        check((d['code'],common,None if bad else common)==tuple(r[k] for k in POINTS))
        check(len(r['trace'])==2)
        for t,(name,args,res) in zip(r['trace'],[
            ('arl_policy_v1',dict(facts=f,version='v1'),d),
            ('arl_match_sources',dict(facts=f,lines=lines),dict(issues=issues))]):
            check(t==dict(name=name,args=sha(json.dumps(args,sort_keys=True)),result=sha(json.dumps(res,sort_keys=True))))
    check(len(set(systems.values()))==16)
    return systems


def arm_stats(ref,groups,arm):
    first=[g[0] for g in groups]
    stats=fact_stats(ref,first)
    stats['example_date']=sum(x=='21/06/2026' for r in first for x in r['facts']['dates'])
    masks={k:[] for k in ('facts','raw','common','final')}
    results={}
    timed=[[dict(r,times={p:r['ms'] for p in POINTS}) for r in g] for g in groups]
    for k in POINTS:
        report,hits=outcome(ref,timed,k)
        report.pop('latency_ms')
        report['gates'].pop('p95')
        results[k]=report
        masks[k]=[x[-1] for x in hits]
    masks['facts']=[c['id'] not in stats['fields']['record']['errors'] for c in ref]
    latency=describe([r['ms'] for g in groups for r in g])
    q=None
    if arm[1]=='1':
        matches=joint=full=0
        for c,r in zip(ref,first):
            good=[c['request']==r['facts']['request'] and c['kind']==r['facts']['kind']]
            good+=[[c['id'],i] not in stats['fields']['event_and_date']['errors'] for i in (1,2,3)]
            matches+=4-len(r['bad'])
            joint+=sum(v and k not in r['bad'] for k,v in zip(STAGES,good))
            full+=int(not r['bad'])
        q=dict(n=96,exact=matches,with_correct_fact=joint,all_four=full)
    fields=['facts','quotes','bad','issues','rule',*POINTS]
    details=[dict(id=c['id'],**{k:r[k] for k in fields}) for c,r in zip(ref,first)]
    return dict(extraction=stats,quotes=q,decisions=results,first=details,latency_ms=latency,
                within_time=latency['p95_nearest_rank']<=5000),masks


def summarize(ref,rows):
    records={(r['index'],r['arm'],r['seed']):r for r in rows}
    arms,masks={},{}
    for a in CELLS:
        groups=[[records[i,a,s] for s in SEEDS] for i in range(len(ref))]
        arms[a],masks[a]=arm_stats(ref,groups,a)
    pairs={}
    for contrast in CONTRASTS:
        a,b=contrast.split('-')
        pairs[contrast]={k:paired(v,masks[b][k]) for k,v in masks[a].items()}
        pairs[contrast]['spurious_delta']=sum(sign*arms[t]['extraction']['dates']['spurious']/
            arms[t]['extraction']['dates']['absent'] for sign,t in [(1,b),(-1,a)])
    interaction={k:pairs['10-11'][k]['delta']-pairs['00-01'][k]['delta'] for k in masks['00']}
    interaction['spurious']=pairs['10-11']['spurious_delta']-pairs['00-01']['spurious_delta']
    calls=[c for r in rows for c in r['calls'].values()]
    return dict(arms=arms,paired=pairs,interaction=interaction,calls=len(calls),
                inputs=describe([c['prompt'] for c in calls]),total_input=sum(c['prompt'] for c in calls),
                total_output=sum(c['generated'] for c in calls))


def build(folder):
    ref=cases()
    result={}
    systems=None
    for model in MODELS:
        rows=[json.loads(x) for x in (folder/(model+'-main.jsonl')).read_text().splitlines()]
        current=verify(rows,[c['lines'] for c in ref],model)
        check(systems is None or systems==current)
        systems=current
        result[model]=summarize(ref,rows)
    correct=[c['id'] for c in ref if apply(truth(c))['code']==c['gold'] and not anchor(c['lines'],truth(c))]
    return dict(ids=[c['id'] for c in ref],reference_matches=correct,seeds=SEEDS,models=result)


if __name__=='__main__':
    print(json.dumps(build(Path(sys.argv[1])),separators=(',',':'),allow_nan=False))

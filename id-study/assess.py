"""Validate run receipts, then open the two evaluation splits separately."""
import json,sys,math
from pathlib import Path
from scheme import ROOT,MODELS,SEEDS,schedule,cases
sys.path.insert(0,str(ROOT/'fact-study'))
from score_facts import truth,apply,anchor,outcome,fact_stats,paired,describe
from receipts import digest
from policy import extract
from resolve import catalog,link,guard,require,FINGERPRINT,recover


def verify(rows,docs,mode,model):
    order=list(schedule(mode))
    require(len(rows)==len(order))
    contexts,systems={},{}
    for r,(seed,i,arm) in zip(rows,order):
        require((r['model'],r['seed'],r['index'],r['arm'])==(model,seed,i,arm))
        lines=docs[i]
        doc='\n'.join(f'{j}. {line}' for j,line in enumerate(lines,1))
        calls=r['calls']
        require(set(calls)=={'request','line1','line2','line3'} and 0<r['ms']<math.inf)
        for k,c in calls.items():
            require(c['stage']==('role' if arm=='I' and k!='request' else k))
            require(c['doc_hash']==digest(doc) and 1<=c['prompt']<=2016 and 1<=c['generated']<=128)
            require(systems.setdefault((arm,k),c['system_hash'])==c['system_hash'])
            h=(c['text_hash'],c['tokens_hash'])
            require(contexts.setdefault((arm,k,i),h)==h)
        values={k:c['out'] for k,c in calls.items()}
        if arm=='B':
            f=extract(values)
            issues=anchor(lines,f)
            tool='arl_match_sources'
            params=dict(lines=lines,facts=f)
        else:
            idx=catalog(lines)
            kind,n=values['request'].split()
            sel=dict(version=idx['version'],kind=kind,request=int(n),
                     roles=[dict(id=j,event=values['line'+str(j)]) for j in (1,2,3)])
            require(sel==r['selection'])
            f=link(lines,idx,sel)
            issues=guard(lines,f)
            tool='arl_check_ids'
            params=dict(lines=lines,selection=sel,policy=FINGERPRINT)
        d=apply(f)
        require((r['facts'],r['issues'],r['rule'],r['raw'])==(f,issues,d['rule'],d['code']))
        require(r['final']==(None if issues else d['code']))
        require(len(r['trace'])==2)
        for t,(name,args,res) in zip(r['trace'],[('arl_policy_v1',dict(facts=f,version='v1'),d),
                                               (tool,params,dict(issues=issues))]):
            require(t==dict(name=name,args=digest(json.dumps(args,sort_keys=True)),
                            result=digest(json.dumps(res,sort_keys=True))))
    require(len(set(systems.values()))==8)
    return systems


def reference(ref):
    results=[]
    for c in ref:
        lines=c['lines']
        idx=catalog(lines)
        for n in (1,2,3):
            require(recover(lines,idx,idx['version'],n)==lines[n-1])
        g=truth(c)
        projected=link(lines,idx,dict(kind=g['kind'],request=g['request'],version=idx['version'],
                        roles=[dict(id=j,event=e) for j,e in enumerate(g['events'],1)]))
        d=apply(g)
        results.append(dict(id=c['id'],mapped=projected==g,raw=d['code'],rule=d['rule'],
                            B=anchor(lines,g),I=guard(lines,projected),correct=d['code']==c['gold']))
    return results


def summarize(ref,rows,seeds):
    index={(r['index'],r['seed'],r['arm']):r for r in rows}
    arms,hits={},{}
    for arm in 'BI':
        groups=[[dict(index[i,s,arm],times=dict(final=index[i,s,arm]['ms'])) for s in seeds]
                for i in range(len(ref))]
        first=[g[0] for g in groups]
        out,mask=outcome(ref,groups,'final')
        if len(seeds)==1:
            out['stable']=None
            out['gates'].pop('stable')
        hits[arm]=[v[-1] for v in mask]
        out['facts']=fact_stats(ref,first)
        out['raw_exact']=sum(c['gold']==r['raw'] for c,r in zip(ref,first))
        out['first']=[dict(id=c['id'],**{k:r[k] for k in ('facts','raw','final','issues','rule')})
                      for c,r in zip(ref,first)]
        for priority in 'UR':
            out['critical'][priority]['withheld']=sum(c['gold'][1]==priority and not r['final']
                                                      for c,r in zip(ref,first))
        arms[arm]=out
    return dict(arms=arms,paired=paired(hits['B'],hits['I']))


def build(folder):
    docs=cases()
    systems=None
    result={split:dict(ids=[c['id'] for c in part],reference=reference(part),models={})
            for split,part in [('N',docs[:24]),('M',docs[24:])]}
    runtime={}
    for m in MODELS:
        rows=[json.loads(x) for x in (folder/(m+'-main.jsonl')).read_text().splitlines()]
        current=verify(rows,[c['lines'] for c in docs],'main',m)
        require(systems is None or current==systems)
        systems=current
        calls=[c for r in rows for c in r['calls'].values()]
        runtime[m]=dict(calls=len(calls),inputs=describe([c['prompt'] for c in calls]),
                        total_input=sum(c['prompt'] for c in calls),total_output=sum(c['generated'] for c in calls))
        for split,off,seeds in [('N',0,SEEDS),('M',24,SEEDS[:1])]:
            subset=[dict(r,index=r['index']-off) for r in rows if off<=r['index']<off+24]
            result[split]['models'][m]=summarize(docs[off:off+24],subset,seeds)
    return dict(runtime=runtime,**result)


if __name__=='__main__':
    print(json.dumps(build(Path(sys.argv[1])),separators=(',',':'),allow_nan=False))

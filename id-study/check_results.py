"""Reconcile published decisions, dates, critical outcomes and paired replacements."""
from itertools import permutations
import json
from pathlib import Path
from assess import cases,reference,paired,apply,guard,anchor,link,catalog,digest,require,fact_stats,MODELS
from review import queue

HERE=Path(__file__).resolve().parent


def check(data):
    require(digest(json.dumps(data,sort_keys=True))==(HERE/'summary.sha256').read_text().strip())
    documents=cases()
    comparisons={}
    for split,docs,reps in [('N',documents[:24],3),('M',documents[24:],1)]:
        s=data[split]
        require(s['ids']==[c['id'] for c in docs] and s['reference']==reference(docs))
        require(set(s['models'])==set(MODELS))
        comparisons[split]={}
        for m in MODELS:
            detail=s['models'][m]
            masks={}
            for arm in 'BI':
                batch=detail['arms'][arm]
                require(len(queue(docs,s,m,arm))==24)
                first=batch['first']
                require(batch['facts']==fact_stats(docs,first))
                for c,r in zip(docs,first):
                    f=r['facts']
                    d=apply(f)
                    lines=c['lines']
                    if arm=='I':
                        idx=catalog(lines)
                        sel=dict(version=idx['version'],request=f['request'],kind=f['kind'],
                                 roles=[dict(id=n,event=k) for n,k in enumerate(f['events'],1)])
                        require(link(lines,idx,sel)==f)
                    issues=(anchor if arm=='B' else guard)(lines,f)
                    require(r['issues']==issues and d==dict(rule=r['rule'],code=r['raw']))
                    require(r['final']==(None if issues else d['code']))
                codes=batch['codes']
                require(all(len(x)==reps for x in codes))
                masks[arm]=[x[0]==c['gold'] for x,c in zip(codes,docs)]
                require(sum(masks[arm])==batch['fields']['all'])
                require(batch['abstain']==sum(not x[0] for x in codes))
                require(sum(masks[arm])+batch['wrong_answered']+batch['abstain']==24)
                require(batch['raw_exact']==sum(c['gold']==r['raw'] for r,c in zip(first,docs)))
                stable=sum(bool(g[0]) and len(set(g))==1 for g in codes)
                require(batch['stable']==(stable if reps>1 else None))
                for i,k in enumerate(('kind','priority','line')):
                    require(batch['fields'][k]==sum(x[0][i]==c['gold'][i] for x,c in zip(codes,docs) if x[0]))
                for label in 'UR':
                    crit=batch['critical'][label]
                    selected=[(c,x) for c,x in zip(docs,codes) if c['gold'][1]==label]
                    lost=[c['id'] for c,x in selected if not x[0] or x[0][1]!=label]
                    require(len(selected)==crit['n']==8 and crit['missed']==lost and crit['detected']==8-len(lost))
                    require(crit['withheld']==sum(not x[0] for _,x in selected))
                    require(crit['missed_all_runs']==sum(not y or y[1]!=label for _,x in selected for y in x))
            require(detail['paired']==paired(masks['B'],masks['I']))
        for arm in 'BI':
            pairs={}
            for a,b in permutations(MODELS,2):
                x,y=([r[0] for r in s['models'][m]['arms'][arm]['codes']] for m in (a,b))
                exact=lambda z:[r==c['gold'] for r,c in zip(z,docs)]
                lost=[c['id'] for c,p,q in zip(docs,x,y) if c['gold'][1]=='U' and p and p[1]=='U'
                      and (not q or q[1]!='U')]
                pairs[a+'-'+b]=dict(**paired(exact(x),exact(y)),lost_urgency=lost)
            comparisons[split][arm]=pairs
    return comparisons


if __name__=='__main__':
    output=check(json.loads((HERE/'results.json').read_text()))
    print(json.dumps(output,separators=(',',':')))

import hashlib
import json
import math
import re
from policy import apply,anchor,extract


def digest(s):
    return hashlib.sha256(s.encode()).hexdigest()


def require(ok):
    if not ok:
        raise ValueError('invalid batch receipt')


def reconcile(rows,lines,model,probe=False):
    seeds=[71] if probe else [71,137,239]
    require(len(lines)==(3 if probe else 24) and len(rows)==len(lines)*len(seeds))
    seen=set()
    systems={}
    prompts={}
    for rep,seed in enumerate(seeds,1):
        for i,case in enumerate(lines if rep!=2 else reversed(lines)):
            r=rows[(rep-1)*len(lines)+i]
            doc='\n'.join(f'{n}. {v}' for n,v in enumerate(case,1))
            require((doc,seed) not in seen)
            seen.add((doc,seed))
            require((r['model'],r['seed'],r['rep'])==(model,seed,rep))
            require(r['order']==('BE' if (i+rep)%2 else 'EB'))
            calls=r['calls']
            require(set(calls)=={'request','line1','line2','line3','B'})
            for k,c in calls.items():
                require(c['stage']==k and c['doc_hash']==digest(doc))
                require(1<=c['prompt']<=2016 and 1<=c['generated']<=32 and 0<c['ms']<math.inf)
                for field in ('tokens_hash','text_hash','system_hash'):
                    require(re.fullmatch('[a-f0-9]{64}',c[field]))
                require(systems.setdefault(k,c['system_hash'])==c['system_hash'])
                pair=(c['text_hash'],c['tokens_hash'])
                require(prompts.setdefault((doc,k),pair)==pair)
            require(r['B']==calls['B']['out'] and re.fullmatch('[AC][UNR][123]',r['B']))
            facts=extract({k:v['out'] for k,v in calls.items()})
            require(facts==r['facts'])
            decision=apply(facts)
            issues=anchor(case,facts)
            require(decision==dict(code=r['raw'],rule=r['rule']) and issues==r['issues'])
            require(r['E']==(None if issues else r['raw']))
            require(len(r['trace'])==2)
            for entry,(name,args,answer) in zip(r['trace'],[
                ('arl_policy_v1',dict(facts=facts,version='v1'),decision),
                ('arl_match_sources',dict(lines=case,facts=facts),dict(issues=issues))]):
                require(entry==dict(name=name,args=digest(json.dumps(args,sort_keys=True)),
                                    result=digest(json.dumps(answer,sort_keys=True))))
            times=r['times']
            require(set(times)=={'B','E','raw'} and all(0<t<math.inf for t in times.values()))
            require(times['E']>=times['raw'])
    require(len(set(systems.values()))==5)
    return True

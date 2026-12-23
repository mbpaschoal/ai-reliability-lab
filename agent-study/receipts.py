"""Strictly reconcile a run with the label-free input projection."""
from hashlib import sha256
import json
import math
import re
from design import document
from validator import check
from workflow import due


def require(ok):
    if not ok:
        raise ValueError('receipt mismatch')


def reconcile(rows,lines,model,probe=False):
    seeds = [71] if probe else [71,137,239]
    require(len(lines)==(3 if probe else 52) and len(rows)==len(seeds)*len(lines))
    seen=set()
    for rep,seed in enumerate(seeds,1):
        for i,case in enumerate(lines if rep!=2 else reversed(lines)):
            r=rows[(rep-1)*len(lines)+i]
            offset=(i+rep-1)%3
            require(r['order']=='ABC'[offset:]+'ABC'[:offset])
            require((r['rep'],r['seed'],r['model'])==(rep,seed,model))
            doc=document(case)
            require((seed,doc) not in seen)
            seen.add((seed,doc))
            calls=r['calls']
            require(set(calls)=={'A','B','C1','C2'})
            for name,v in calls.items():
                sent=doc if name!='C2' else doc+'\nSeleção da etapa 1: '+calls['C1']['out']
                require(name==v['stage'] and v['doc_hash']==sha256(sent.encode()).hexdigest())
                require(all(re.fullmatch('[a-f0-9]{64}',v[k]) for k in ('system_hash','text_hash','tokens_hash')))
                require(0<v['prompt']<=2016 and 1<=v['generated']<=32 and math.isfinite(v['ms']) and v['ms']>0)
            require(set(r['times'])==set('ABCD') and all(math.isfinite(t) and t>0 for t in r['times'].values()))
            require(r['times']['D']>=r['times']['C'])
            for a in 'AB':
                require(r[a]==calls[a]['out'] and re.fullmatch('[AC][UNR][123]',r[a]))
            x,y=calls['C1']['out'],calls['C2']['out']
            require(re.fullmatch('(acesso|cópia) [123]',x) and y in ('urgente','normal','revisão'))
            require(r['C']==x[0].upper()+y[0].upper()+x[-1])
            p=due(case,r['C'])
            require(r['proposed']==p and r['D']==(p if check(case,p) else None))
    return True

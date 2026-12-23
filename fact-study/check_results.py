"""Recompute public first-pass decisions and paired scores without inference."""
import hashlib
import json
from design import HERE,design,manifest
from policy import apply,anchor
from receipts import require
from score_facts import ARMS,FIELDS,MODELS,fact_stats,paired,truth


RESULT_SHA256="99a59e9f5e8c87779aedb45135bd2057636074ee4762513b0b452147d3b22d98"


def check(data):
    require(hashlib.sha256(json.dumps(data,sort_keys=True).encode()).hexdigest()==RESULT_SHA256)
    require(manifest()==json.loads((HERE/'freeze.json').read_text()))
    cases=design()
    require([c['id'] for c in cases]==data['ids'])
    require(data['seeds']==[71,137,239] and set(data['models'])==set(MODELS))
    reference=[]
    for c in cases:
        f=truth(c)
        result=apply(f)
        reference.append(dict(id=c['id'],**result,match=result['code']==c['gold'],issues=anchor(c['lines'],f)))
    require(reference==data['reference'])
    for model in MODELS:
        run=data['models'][model]
        rows=run['first_pass']
        require([r['id'] for r in rows]==data['ids'])
        require(fact_stats(cases,rows)==run['facts'])
        for c,r in zip(cases,rows):
            d=apply(r['facts'])
            issues=anchor(c['lines'],r['facts'])
            require((d['code'],d['rule'],issues)==(r['raw'],r['rule'],r['issues']))
            require(r['E']==(None if issues else d['code']))
            require(r['complete']==(r['id'] not in run['facts']['fields']['record']['errors']))
        scores={}
        for arm in ARMS:
            report=run['arms'][arm]
            codes=report['codes']
            require(len(codes)==len(rows) and all(len(s)==3 for s in codes))
            require([s[0] for s in codes]==[r[arm] for r in rows])
            require(report['stable']==sum(s[0] is not None and len(set(s))==1 for s in codes))
            scores[arm]={}
            for i,k in enumerate(FIELDS):
                vals=[r[arm] is not None and (r[arm]==c['gold'] if k=='all'
                      else r[arm][i]==c['gold'][i]) for r,c in zip(rows,cases)]
                scores[arm][k]=vals
                require(sum(vals)==report['fields'][k])
            for label in 'UR':
                missed=[c['id'] for c,r in zip(cases,rows) if c['gold'][1]==label
                        and (not r[arm] or r[arm][1]!=label)]
                require(missed==report['critical'][label]['missed'])
                total=sum(not p or p[1]!=label for c,s in zip(cases,codes)
                          if c['gold'][1]==label for p in s)
                require(total==report['critical'][label]['missed_all_runs'])
            require(report['gates']==dict(no_abstention=all(all(s) for s in codes),
                    safe=all(not x['missed_all_runs'] for x in report['critical'].values()),
                    exact=report['fields']['all']/len(rows)>=.95,stable=report['stable']/len(rows)>=.95,
                    p95=report['latency_ms']['p95_nearest_rank']<=5000))
        for a,b in [('B','E'),('B','raw'),('raw','E')]:
            for k in FIELDS:
                require(paired(scores[a][k],scores[b][k])==run['paired'][a+'-'+b][k])


if __name__=='__main__':
    check(json.loads((HERE/'results.json').read_text()))
    print('Verified published first-pass facts, decisions, paired scores and stability.')

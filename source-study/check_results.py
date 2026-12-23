"""Offline consistency check. No model or Hermes installation required."""
import json
from analyze import HERE,MODELS,CELLS,SEEDS,POINTS,apply,anchor,truth,cases,check,sha,mismatches,summarize


def verify(data):
    expected=(HERE/'summary.sha256').read_text().strip()
    check(sha(json.dumps(data,sort_keys=True))==expected)
    ref=cases()
    check([c['id'] for c in ref]==data['ids'])
    check([c['id'] for c in ref if apply(truth(c))['code']==c['gold'] and
           not anchor(c['lines'],truth(c))]==data['reference_matches'])
    check(set(data['models'])==set(MODELS) and tuple(data['seeds'])==SEEDS)
    for m in MODELS:
        run=data['models'][m]
        rows=[]
        for arm in CELLS:
            summary=run['arms'][arm]
            first=summary['first']
            check([r['id'] for r in first]==data['ids'])
            for i,(c,r) in enumerate(zip(ref,first)):
                f=r['facts']
                d=apply(f)
                issues=anchor(c['lines'],f)
                check((d['rule'],d['code'],issues)==(r['rule'],r['raw'],r['issues']))
                if arm[1]=='1':
                    check(mismatches(f,c['lines'],r['quotes'])==r['bad'])
                else:
                    check(not r['quotes'] and not r['bad'])
                check(r['common']==(None if issues else d['code']))
                check(r['final']==(None if r['bad'] else r['common']))
                for j,seed in enumerate(SEEDS):
                    codes={k:summary['decisions'][k]['codes'][i][j] for k in POINTS}
                    if j==0:
                        check(all(r[k]==v for k,v in codes.items()))
                    rows.append(dict(r,**codes,seed=seed,arm=arm,index=i,ms=1,calls={}))
        # The publication contains aggregated times. Only recompute quality here.
        rebuilt=summarize(ref,rows)
        for key in ('paired','interaction'):
            check(rebuilt[key]==run[key])
        for arm in CELLS:
            for key in ('extraction','quotes','decisions'):
                check(rebuilt['arms'][arm][key]==run['arms'][arm][key])
            s=run['arms'][arm]
            check(s['within_time']==(s['latency_ms']['p95_nearest_rank']<=5000))


if __name__=='__main__':
    verify(json.loads((HERE/'results.json').read_text()))
    print('Verified summary, first-pass evidence, decisions, critical misses and contrasts.')

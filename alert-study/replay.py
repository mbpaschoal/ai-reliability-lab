"""Replay both checks on frozen selections without calling a model."""
import json,math,statistics
from pathlib import Path
from alerts import evaluate,catalog,require
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
MODELS=('qwen','granite','phi')
def load(path):
    return json.loads(path.read_text())
def selection(lines,f):
    return dict(version=catalog(lines)['version'],request=f['request'],kind=f['kind'],
                roles=[dict(id=i,event=e) for i,e in enumerate(f['events'],1)])
def build():
    history=load(ROOT/'id-study/results.json')
    saved=load(HERE/'observations.json')
    data={}
    for group,base in [('P',HERE),('M',ROOT/'source-study'),('N',ROOT/'id-study')]:
        cases=load(base/'cases.json')
        require(len(cases)==len({x['id'] for x in cases})==24)
        data[group]={}
        for model in MODELS:
            records=data[group][model]=[]
            if group=='P':
                observations=saved[model]
            else:
                observations={x['id']:[x] for x in history[group]['models'][model]['arms']['I']['first']}
            for c in cases:
                lines=c['lines']
                rows=observations[c['id']]
                require(len(rows)==(3 if group=='P' else 1))
                answers=[]
                for r in rows:
                    check=evaluate(lines,selection(lines,r['facts']))
                    require(check['before']==r['final'] and check['raw']==r['raw'] and check['issues']==r['issues'])
                    require(check['review'] and not check['automatic'])
                    answers.append(check)
                first=answers[0]
                records.append(dict(id=c['id'],lines=lines,gold=c['gold'],request=rows[0]['facts']['request'],
                    ms=rows[0].get('ms'),stableBefore=len({a['before'] for a in answers})==1 if group=='P' else None,
                    stable=len({(a['after'],a['alert']) for a in answers})==1 if group=='P' else None,
                    **{k:first[k] for k in ('raw','before','after','alert','why','issues')}))
    return data
def interval(x,n):
    z=1.96
    p=x/n
    return [round(100*(p+z*z/(2*n)+s*z*math.sqrt((p*(1-p)+z*z/(4*n))/n))/(1+z*z/n),1) for s in (-1,1)]
def metrics(rows):
    out={}
    for side in ('before','after'):
        def alert(r):
            return (r['before'] or '')[1:] if side=='before' else r['alert'] or ''
        a=out[side]=dict(exact=sum(r[side]==r['gold'] for r in rows),held=sum(not r[side] for r in rows),
             stable=sum(bool(r['stableBefore' if side=='before' else 'stable']) for r in rows) if rows[0]['stable']!=None else None)
        for label in 'UR':
            sub=[r for r in rows if r['gold'][1]==label]
            hits=sum(alert(r)==r['gold'][1:] for r in sub)
            a[label]=dict(n=len(sub),hits=hits,miss=len(sub)-hits,interval=interval(hits,len(sub)),
              false=sum(alert(r).startswith(label) and r['gold'][1]!=label for r in rows),
              wrong_line=sum(alert(r).startswith(label) and alert(r)!=r['gold'][1:] for r in sub))
        a['wrong_issued']=len(rows)-a['exact']-a['held']
    for label in ('U','R','exact'):
        table={k:[] for k in ('both','gain','loss','neither')}
        for r in rows:
            if label=='exact':
                x,y=[r[k]==r['gold'] for k in ('before','after')]
            else:
                if r['gold'][1]!=label: continue
                x,y=(r['before'] or '')[1:]==r['gold'][1:],r['alert']==r['gold'][1:]
            table[('neither','gain','loss','both')[2*int(x)+int(y)]].append(r['id'])
        out[label]=table
    return out
if __name__=='__main__':
    data=build()
    stats={g:{m:metrics(rows) for m,rows in models.items()} for g,models in data.items()}
    for m,cases in load(HERE/'observations.json').items():
        ms=sorted(r['ms'] for reps in cases.values() for r in reps)
        stats['P'][m]['shared_ms']=dict(n=len(ms),median=round(statistics.median(ms)),p95=round(ms[math.ceil(.95*len(ms))-1]))
    (HERE/'results.json').write_text(json.dumps(stats,indent=2)+'\n')
    (ROOT/'docs/v3-1/data.js').write_text('const study='+json.dumps(data,ensure_ascii=False,separators=(',',':'))+';\n')

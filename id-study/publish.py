"""Build a static, synthetic-only case explorer from the frozen local studies."""
import json
from pathlib import Path
from scheme import ROOT,MODELS

OUT=ROOT/'docs/v3'


def read(name):
    return json.loads((ROOT/name).read_text())


def save(name,data):
    text=json.dumps(data,separators=(',',':'),ensure_ascii=False,allow_nan=False)
    (OUT/(name+'.js')).write_text('const '+name+' = '+text.replace('<','\\u003c')+';\n')


def pack(codes,latency,first=None):
    data=dict(codes=codes,median=round(latency['median']),p95=round(latency['p95_nearest_rank']),n=latency['n'])
    if first:
        data['detail']=[{k:r[k] for k in ['facts','issues','bad','raw','rule'] if k in r} for r in first]
    return data


def documents(path,ids):
    rows={x['id']:x for x in read(path)}
    return [dict(id=i,lines=rows[i]['lines'],v1=rows[i].get('gold') or rows[i]['v1'],
                 v2=rows[i].get('v2')) for i in ids]


def archive():
    data={}
    h=json.loads((ROOT/'docs/v2/results.js').read_text().split(' = ',1)[1].strip().rstrip(';'))
    rows=h['cases']
    docs=[dict(id=c['id'],lines=c['lines'],**{v:c['kind']+c[v]+str(c['line']) for v in ('v1','v2')}) for c in rows]
    variants={k:pack([c['pred'][k] for c in rows],v['latency_ms_all']) for k,v in h['report']['arms'].items()}
    data['H']=dict(docs=docs,models=dict(qwen=variants))
    for split,p in [('J','diagnostic'),('K','agent-study'),('L','fact-study'),('M','source-study')]:
        result=read(p+'/results.json')
        ids={'J':lambda:result['J']['ids'],'K':lambda:result['qwen']['K']['ids']}.get(split,lambda:result['ids'])()
        data[split]=dict(docs=documents(p+('/cases.json' if split=='M' else '/holdout.json'),ids),models={})
        for m in MODELS:
            model=result['J']['models'][m] if split=='J' else result[m]['K'] if split=='K' else result['models'][m]
            variants={}
            for k,v in model['arms'].items():
                if k=='proposed':
                    continue
                codes=v['decisions']['final']['codes'] if split=='M' else v['codes']
                first=v['first'] if split=='M' else model['first_pass'] if split=='L' and k!='B' else None
                variants[k]=pack(codes,v['latency_ms'],first)
                gold='v2' if k in ('v2','words2') else 'v1'
                hits=sum(c[0]==d[gold] for c,d in zip(codes,data[split]['docs']))
                expected=(v['decisions']['final'] if split=='M' else v)['fields']['all']
                if hits!=expected:
                    raise ValueError((split,m,k,hits,expected))
            data[split]['models'][m]=variants
    save('archive',data)


def latest():
    result=read('id-study/results.json')
    data={}
    for key,path in [('N','id-study'),('M','source-study')]:
        r=result[key]
        docs=documents(path+'/cases.json',r['ids'])
        for doc,x in zip(docs,r["reference"]):
            if doc["id"]!=x["id"]:
                raise ValueError("misaligned reference")
            doc["replay"]=x
        models={}
        for m,v in r['models'].items():
            models[m]={a:pack(x['codes'],x['latency_ms'],x['first']) for a,x in v['arms'].items()}
        data['N' if key=='N' else 'R']=dict(docs=docs,models=models)
    save('latest',data)


if __name__=='__main__':
    archive()
    latest()

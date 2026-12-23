"""Resolve document-local evidence pointers and check contradictory signals."""
from datetime import date
import hashlib
import json
from pathlib import Path
import re
from policy import TODAY,DATE,EVENTS,validate,day

HERE=Path(__file__).resolve().parent
POLICY=HERE/'business-rules-v1.1.md'
FINGERPRINT='b391600baf2aeadcf1a5677b9b7bf99fa966eea7d7b381cfc3323f8422d45f68'
CANCELED=re.compile(r'\b(?:cancelad|invalidad|revogad|descartad|anulad|sem efeito|não vale|não vigora|perdeu (?:a )?validade)')
ACTIVE=re.compile(r'\b(?:segue em vigor|continua (?:valendo|em vigor)|permanece vigente|prazo vigente)')
CHANGED=re.compile(r'\b(?:prorrog|adiad|retific|substitui|nova data|novo prazo|corrigid|estendid)')
INCIDENTAL=re.compile(r'\b(?:emissão|emitid|diagramad|impressão|impresso|abertura|postagem|publicação|protocolad)')
DUE=re.compile(r'\b(?:praz|limite|entreg|venc|até|atend|cumpr|expir)')


def require(x):
    if not x:
        raise ValueError('invalid evidence or policy')


def rules():
    raw=POLICY.read_bytes()
    require(hashlib.sha256(raw).hexdigest()==FINGERPRINT)
    spec=json.loads(raw.decode().split('```json\n')[1].split('```')[0])
    require(spec['version']=='1.1' and date.fromisoformat(spec['reference'])==TODAY
            and spec['due_inclusive'] and spec['human_review']=='all')
    return spec


def catalog(lines):
    require(type(lines) is list and len(lines)==3 and all(type(x) is str and
            0<len(x)<=500 and '\n' not in x and '\r' not in x for x in lines))
    doc='\n'.join(lines)
    key=hashlib.sha256(doc.encode()).hexdigest()
    spans=[]
    start=0
    for i,line in enumerate(lines,1):
        dates=[dict(value=m.group(),start=start+m.start(),end=start+m.end())
               for m in re.finditer(r'\b'+DATE+r'\b',line,re.I)]
        spans.append(dict(id=i,start=start,end=start+len(line),dates=dates))
        start+=len(line)+1
    return dict(version=key,spans=spans)


def recover(lines,index,version,number):
    require(type(number) is int and number in (1,2,3))
    require(index==catalog(lines) and version==index['version'])
    s=index['spans'][number-1]
    return '\n'.join(lines)[s['start']:s['end']]


def link(lines,index,selection):
    require(set(selection)=={'version','kind','request','roles'})
    req=selection['request']
    version=selection['version']
    recover(lines,index,version,req)
    roles=selection['roles']
    require(len(roles)==3 and [r['id'] for r in roles]==[1,2,3])
    dates=[]
    for r in roles:
        require(set(r)=={'id','event'} and r['event'] in EVENTS)
        recover(lines,index,version,r['id'])
        found=index['spans'][r['id']-1]['dates']
        dates.append(found[0]['value'].casefold() if len(found)==1 and
                     r['event'] in ('prazo','correção','descartado','incerto') else None)
    facts=dict(kind=selection['kind'],request=req,events=[r['event'] for r in roles],dates=dates)
    validate(facts)
    return facts


def guard(lines,facts):
    spec=rules()
    validate(facts)
    index=catalog(lines)
    problems=[]
    if not re.search(r'\b'+facts['kind']+r'\b',lines[facts['request']-1],re.I):
        problems.append('request')
    for n,(s,role) in enumerate(zip(index['spans'],facts['events']),1):
        text=lines[n-1].casefold()
        found=s['dates']
        def flag(reason):
            problems.append(reason+str(n))
        if len(found)>spec['max_dates_per_line']:
            flag('multiple')
        if found:
            try:
                day(found[0]['value'].casefold())
            except ValueError:
                flag('calendar')
            if CANCELED.search(text) and role!='descartado':
                flag('cancelled')
            if ACTIVE.search(text) and role not in ('prazo','correção'):
                flag('active')
            if CHANGED.search(text) and role!='correção' and not CANCELED.search(text):
                flag('amended')
            if INCIDENTAL.search(text) and not DUE.search(text) and role!='outro':
                flag('incidental')
            if role=='rotina' or (role=='outro' and DUE.search(text)):
                flag('ignored')
        elif role in ('prazo','correção'):
            flag('missing')
        if role=='rotina' and 'rotin' not in text:
            flag('routine')
    return problems

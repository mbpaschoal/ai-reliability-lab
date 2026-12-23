"""Fixed v1 rules over structured, untrusted model output. No network or storage."""
from datetime import date,timedelta
import re

TODAY=date(2026,6,10)
DATE=r'(?:hoje|amanhã|ontem|[0-9]{2}/[0-9]{2}/[0-9]{4})'
EVENTS=('outro','prazo','correção','descartado','rotina','incerto')
KEYS={'kind','request','events','dates'}


def day(text):
    if text in ('hoje','amanhã','ontem'):
        return TODAY+timedelta(days={'hoje':0,'amanhã':1,'ontem':-1}[text])
    if type(text) is not str or not re.fullmatch(DATE,text):
        raise ValueError('date')
    d,m,y=map(int,text.split('/'))
    return date(y,m,d)


def validate(f):
    if (type(f) is not dict or set(f)!=KEYS or f['kind'] not in ('acesso','cópia')
            or type(f['request']) is not int or f['request'] not in (1,2,3)
            or any(type(f[k]) is not list or len(f[k])!=3 for k in ('events','dates'))
            or not all(v in EVENTS for v in f['events'])
            or not all(v is None or (type(v) is str and re.fullmatch(DATE,v,re.I)) for v in f['dates'])):
        raise ValueError('facts')


def anchor(lines,facts):
    """Literal support only. A true result does not certify semantic accuracy."""
    validate(facts)
    if (type(lines) is not list or len(lines)!=3 or
            not all(type(line) is str and 0<len(line)<=500 for line in lines)):
        raise ValueError('document')
    issues=[]
    if not re.search(r'\b'+facts['kind']+r'\b',lines[facts['request']-1],re.I):
        issues.append('request')
    for i,(text,label,value) in enumerate(zip(lines,facts['events'],facts['dates']),1):
        found=re.findall(r'\b'+DATE+r'\b',text.casefold())
        if found!=([value.casefold()] if value else []):
            issues.append('date'+str(i))
        if label in ('prazo','correção') and not value:
            issues.append('missing'+str(i))
        if label in ('rotina','outro') and value:
            issues.append('unused'+str(i))
    return issues


def apply(facts,version='v1'):
    if version!='v1':
        raise ValueError('unsupported policy')
    validate(facts)
    active,ambiguous,routine,retired=[],[],[],[]
    for i,(label,raw) in enumerate(zip(facts['events'],facts['dates']),1):
        if label=='correção':
            active.clear()
            ambiguous.clear()
            routine.clear()
        if label in ('prazo','correção'):
            try:
                active.append((i,day(raw.casefold() if raw else None)))
            except (ValueError,OverflowError):
                ambiguous.append(i)
        elif label=='incerto':
            ambiguous.append(i)
        elif label=='rotina':
            routine.append(i)
        elif label=='descartado':
            retired.append(i)
    def result(priority,line,rule):
        return {'code':facts['kind'][0].upper()+priority+str(line),'rule':rule}
    for i,d in active[1:]:
        if d!=active[0][1]:
            return result('R',i,'conflict')
    if ambiguous:
        return result('R',ambiguous[-1],'uncertain')
    if active:
        i,d=active[-1]
        return result('U' if d<=TODAY else 'N',i,'due' if d<=TODAY else 'later')
    if routine:
        return result('N',routine[-1],'routine')
    if retired:
        return result('R',retired[-1],'only_discarded')
    return {'code':None,'rule':'no_source'}


def extract(outputs):
    kind,number=outputs['request'].split()
    events,dates=[],[]
    for i in (1,2,3):
        label,d=outputs['line'+str(i)].split(' | ')
        events.append(label)
        dates.append(None if d=='sem data' else d)
    f=dict(kind=kind,request=int(number),events=events,dates=dates)
    validate(f)
    return f

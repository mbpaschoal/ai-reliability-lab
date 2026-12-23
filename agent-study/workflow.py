"""Two explicit Hermes tool calls. No model-selected tools, actions or file access."""
from datetime import date, timedelta
import json
import re
from validator import check

TODAY = date(2026, 6, 10)
NAMES = ('arl_due_date', 'arl_verify')


def due(lines, code):
    """Recalculate a supported date on the proposed line. Keep uncertainty visible."""
    line = lines[int(code[-1])-1].casefold()
    dates = set()
    if re.search(r'\b(não|antig[oa]|antes|cancelad[oa]|históric[oa])\b',line):
        return code
    for label, shift in [('hoje',0),('ontem',-1),('amanhã',1)]:
        if re.search(r'\b'+label+r'\b',line):
            if label=='amanhã' and 'depois de amanhã' in line:
                shift=2
            dates.add(TODAY+timedelta(days=shift))
    for day,month,year in re.findall(r'\b(\d{1,2})/(\d{1,2})(?:/(\d{4}))?\b',line):
        try:
            dates.add(date(int(year or TODAY.year),int(month),int(day)))
        except ValueError:
            return code
    if len(dates)!=1 or code[1]=='R':
        return code
    return code[0]+('U' if dates.pop()<=TODAY else 'N')+code[2]


def install(registry):
    schema = {'type':'object','properties':{
        'lines':{'type':'array','items':{'type':'string'}},'code':{'type':'string'}},
        'required':['lines','code'],'additionalProperties':False}
    def calculate(args):
        return json.dumps({'proposed':due(args['lines'],args['code'])})
    def verify(args):
        return json.dumps({'verified':check(args['lines'],args['code'])})
    for name,handler in zip(NAMES,(calculate,verify)):
        registry.register(name=name,toolset='arl',schema={'name':name,'parameters':schema},
                          handler=handler,description='Offline synthetic check')


def dispatch(registry, name, lines, code):
    if name not in NAMES or not re.fullmatch('[AC][UNR][123]',code):
        raise ValueError('unsupported dispatch')
    return json.loads(registry.dispatch(name,{'lines':lines,'code':code}))


def guarded(registry,lines,code):
    proposed = dispatch(registry,NAMES[0],lines,code)['proposed']
    valid = dispatch(registry,NAMES[1],lines,proposed)['verified']
    if type(valid) is not bool:
        raise ValueError('invalid verdict')
    return proposed,proposed if valid else None

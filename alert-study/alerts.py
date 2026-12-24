"""Independent source-backed warnings. No automatic action or label fallback."""
from pathlib import Path
import sys,re
sys.path[:0]=[str(Path(__file__).resolve().parents[1]/x) for x in ('id-study','fact-study')]
from resolve import catalog,link,guard,require,day,TODAY,CANCELED,CHANGED,INCIDENTAL,DUE
from policy import apply

VOID=re.compile(r'\b(?:não (?:é|será|se aplica|está em vigor|prevalece|vale|há mais)|nega-se|desconsider|sem validade|deixou de valer|não considerar|não corresponde|superad|excluíd)')
GAP=re.compile(r'\b(?:sem (?:uma? |novo )?(?:prazo|data|definição|previsão)|nada indica|não (?:há|consta|foi|tem|inform|preench|defin|indic|fix|estabelec|recebeu)|em branco|ausente|indefin|omitid|incert|ambígu|ilegível|pendente|a definir|indetermin|desconhecid|falta|aguarda|a confirmar|não se sabe|dúvida|talvez|possível|provável)')
LIMIT=re.compile(r'\b(?:data final|encerra|termina|conclu|data vigente|validade|devolu|respost|finaliz|expedi|providenci|envio|respond|remess|data devida|fixad)')
AMEND=re.compile(r'\b(?:corrig|adiant|antecip|concili|novo limite|substitutiv|resolve a divergência|valendo somente|revoga os prazos|redefin|reagend|passa a (?:ser|valer)|fica fixad)')
BACKGROUND=re.compile(r'\b(?:recebeu capa|conferid|apresentad|montad|fotografad|arquivad|criad|produzid|impresso|catalogad|cadastrad|digitalizad|assinad|redigid|registrad em)')
NEG_CHANGE=re.compile(r'\b(?:não (?:foi |houve )?(?:prorrog|alter|adiad|cancel|retific)|sem prorroga)')
def evaluate(lines,selection):
    idx=catalog(lines)
    facts=link(lines,idx,selection)
    issues=guard(lines,facts)
    raw=apply(facts)['code']
    prior=None if issues else raw
    active=[]
    unknown=[]
    retired=[]
    for n,(text,span,role) in enumerate(zip(lines,idx['spans'],facts['events']),1):
        s=text.casefold()
        dates=span['dates']
        due=DUE.search(s) or LIMIT.search(s)
        changed=CHANGED.search(s) or AMEND.search(s)
        if len(dates)>1 or NEG_CHANGE.search(s):
            unknown.append(n)
            continue
        if not dates:
            if GAP.search(s) or (due and re.search('indisponível|vazi|extravi|perdid',s)) or (due and '?' in s):
                unknown.append(n)
            elif CANCELED.search(s) and due:
                active.clear()
                retired.append(n)
            elif changed and due:
                unknown.append(n)
            continue
        if CANCELED.search(s) or VOID.search(s):
            retired.append(n)
            continue
        if 'arquivad' in s or ((INCIDENTAL.search(s) or BACKGROUND.search(s)) and not due and not changed):
            continue
        if GAP.search(s) or '?' in s:
            unknown.append(n)
            continue
        if not (due or changed):
            if role in ('prazo','correção','incerto') and not INCIDENTAL.search(s):
                unknown.append(n)
            continue
        try:
            value=day(dates[0]['value'].casefold())
        except ValueError:
            unknown.append(n)
            continue
        if changed:
            active.clear()
            unknown.clear()
        active.append((n,value))
    conflict=next((n for n,d in active[1:] if d!=active[0][1]),None)
    if conflict:
        note,why='R'+str(conflict),'conflict'
    elif unknown:
        note,why='R'+str(unknown[-1]),'uncertain'
    elif active:
        n,v=active[-1]
        note,why=('U'+str(n),'due') if v<=TODAY else (None,'later')
    elif retired and not any('rotin' in s.casefold() for s in lines):
        note,why='R'+str(retired[-1]),'only_discarded'
    else:
        note,why=None,'no_supported_alert'
    # A warning is never promoted to a complete decision.
    proposal=prior if prior and (prior[1:]==note or (not note and prior[1]=='N' and why=='later')) else None
    if prior and prior[1]=='N' and not note and 'rotin' in lines[int(prior[2])-1].casefold() and 'não' not in lines[int(prior[2])-1].casefold():
        proposal=prior
    return dict(version=idx['version'],before=prior,after=proposal,alert=note,why=why,
                issues=issues,raw=raw,review=True,automatic=False,status='pending_analyst')

def deliver(lines,selection):
    try:
        return evaluate(lines,selection)
    except (KeyError,ValueError,TypeError,IndexError,AttributeError,OverflowError):
        return dict(before=None,after=None,alert=None,why='invalid_input',issues=['invalid_input'],
                    review=True,automatic=False,status='pending_analyst')

"""Offline Hermes controller for four independent fact-extraction conditions."""
import json
import os
from pathlib import Path
import sys
import time

ROOT=Path(__file__).resolve().parent
if os.environ.get('HERMES_HOME')!=str(ROOT/'home/hermes') or Path.cwd()!=ROOT/'work':
    raise RuntimeError('requires disposable study workspace')
sys.path.insert(0,str(ROOT))
import worker as w
from layout import check,unpack,mismatches,schedule,MODELS,STAGES
from policy import extract
a=w.agent


def prepare():
    block=w.prepare()
    original=(ROOT/'extraction.md').read_text().strip()
    undated=(ROOT/'undated.md').read_text().strip()
    citation=(ROOT/'citation.md').read_text().strip()
    check(original.count('21/06/2026')==2 and original.replace('21/06/2026','DD/MM/AAAA')==undated)
    for k in STAGES:
        head,*rest=a.GRAMMARS[k].splitlines()
        head+=r' " | " "\"" [^"\x00-\x1f]{1,78} "\""'
        a.GRAMMARS[k+'q']='\n'.join([head]+rest)
        a.PATTERNS[k+'q']=a.PATTERNS[k]+r' \| "[^"\x00-\x1f]{1,78}"'
    return block,block.replace(original,undated),citation


def trial(agent,blocks,lines,seed,arm):
    start=time.perf_counter()
    doc='\n'.join(f'{i}. {x}' for i,x in enumerate(lines,1))
    quoted=arm[1]=='1'
    skill=blocks[int(arm[0])]+('\n'+blocks[2] if quoted else '')
    calls={}
    for k in STAGES:
        task=w.REQUEST if k=='request' else w.LINE.format(n=k[-1])
        calls[k]=agent.ask(k+('q' if quoted else ''),task+'\n'+skill,doc,seed)
    answers,quotes=unpack({k:v['out'] for k,v in calls.items()},quoted)
    facts=extract(answers)
    trace=[]
    d=w.tool(w.TOOLS[0],dict(facts=facts,version='v1'),trace)
    issues=w.tool(w.TOOLS[1],dict(lines=lines,facts=facts),trace)['issues']
    bad=mismatches(facts,lines,quotes) if quoted else []
    common=None if issues else d['code']
    return dict(calls=calls,facts=facts,quotes=quotes,trace=trace,issues=issues,bad=bad,rule=d['rule'],
                raw=d['code'],common=common,final=None if bad else common,ms=(time.perf_counter()-start)*1000)


def main():
    model,mode=sys.argv[1:]
    check(model in MODELS and mode in ('probe','main'))
    rows=json.loads((ROOT/(mode+'.json')).read_text())
    check(len(rows)==(3 if mode=='probe' else 24))
    blocks=prepare()
    agent=a.make_agent(model)
    w.register()
    try:
        w.tool('unlisted',{},[])
    except ValueError:
        pass
    else:
        raise RuntimeError('unexpected dispatch')
    print('model tools',len(agent.valid_tool_names),flush=True)
    with (ROOT/'work'/(model+'-'+mode+'.jsonl')).open('x') as f:
        for seed,i,arm in schedule(len(rows),mode=='probe'):
            record=trial(agent,blocks,rows[i],seed,arm)
            f.write(json.dumps(dict(model=model,seed=seed,index=i,arm=arm,**record))+'\n')
            f.flush()
    print('complete',model,mode,flush=True)


if __name__=='__main__':
    main()

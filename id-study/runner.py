"""Fixed, offline Hermes turns. No labels or policy answers in the prompts."""
from pathlib import Path
import sys,os,time,json,re
ROOT=Path(__file__).resolve().parent
if Path.cwd()!=ROOT/'work' or os.environ.get('HERMES_HOME')!=str(ROOT/'home/hermes'):
    raise RuntimeError('disposable workspace required')
sys.path.insert(0,str(ROOT))
import run_source as old
from resolve import catalog,link,guard,rules,FINGERPRINT,EVENTS,require
from scheme import schedule,MODELS
w=old.w
a=w.agent
VERIFY='arl_check_ids'


def setup():
    rules()
    blocks=old.prepare()
    skill=(ROOT/'roles.md').read_text().strip()
    base=(ROOT/'extraction.md').read_text().strip()
    require(blocks[0].count(base)==1)
    prompt=blocks[0].replace(base,skill)
    a.GRAMMARS['role']='root ::= '+' | '.join(json.dumps(x,ensure_ascii=False) for x in EVENTS)
    a.PATTERNS['role']='('+'|'.join(EVENTS)+')'
    w.register()
    def verify(args):
        require(set(args)=={'lines','selection','policy'} and args['policy']==FINGERPRINT)
        lines=args['lines']
        f=link(lines,catalog(lines),args['selection'])
        return json.dumps(dict(issues=guard(lines,f)))
    a.registry.register(name=VERIFY,toolset='arl_ids',
        schema=dict(name=VERIFY,parameters=dict(type='object',properties=dict(
        lines=dict(type='array',items=dict(type='string')),selection=dict(type='object'),
        policy=dict(type='string')),additionalProperties=False,required=['lines','selection','policy'])),
        handler=verify,description='Verify local evidence identifiers')
    return blocks,prompt


def trial(agent,prompt,lines,seed):
    start=time.perf_counter()
    index=catalog(lines)
    doc='\n'.join(f'{i}. {x}' for i,x in enumerate(lines,1))
    calls={'request':agent.ask('request',w.REQUEST+'\n'+prompt,doc,seed)}
    kind,number=calls['request']['out'].split()
    roles=[]
    for n in (1,2,3):
        task=f'Classifique somente a linha {n}. Responda apenas com a função dessa linha.'
        c=agent.ask('role',task+'\n'+prompt,doc,seed)
        calls['line'+str(n)]=c
        roles.append(dict(id=n,event=c['out']))
    selection=dict(version=index['version'],kind=kind,request=int(number),roles=roles)
    f=link(lines,index,selection)
    trace=[]
    d=w.tool(w.TOOLS[0],dict(facts=f,version='v1'),trace)
    args=dict(lines=lines,selection=selection,policy=FINGERPRINT)
    answer=json.loads(a.registry.dispatch(VERIFY,args))
    require(answer==dict(issues=guard(lines,f)))
    trace.append(dict(name=VERIFY,args=w.digest(json.dumps(args,sort_keys=True)),
                      result=w.digest(json.dumps(answer,sort_keys=True))))
    issues=answer['issues']
    return dict(calls=calls,facts=f,selection=selection,rule=d['rule'],issues=issues,
                raw=d['code'],final=None if issues else d['code'],trace=trace,ms=1000*(time.perf_counter()-start))


if __name__=='__main__':
    model,mode=sys.argv[1:]
    require(model in MODELS and mode in ('main','probe'))
    rows=json.loads((ROOT/(mode+'.json')).read_text())
    require(len(rows)==(3 if mode=='probe' else 48))
    blocks,prompt=setup()
    agent=a.make_agent(model)
    require(not agent.valid_tool_names)
    print('tools exposed',len(agent.valid_tool_names),flush=True)
    with (ROOT/'work'/(model+'-'+mode+'.jsonl')).open('x') as f:
        for seed,i,arm in schedule(mode):
            r=(old.trial(agent,blocks,rows[i],seed,'10') if arm=='B' else
               trial(agent,prompt,rows[i],seed))
            f.write(json.dumps(dict(model=model,seed=seed,index=i,arm=arm,**r))+'\n')
            f.flush()
    print('complete',model,mode,flush=True)

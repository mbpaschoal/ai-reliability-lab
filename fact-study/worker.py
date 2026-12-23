"""Worker for the isolated Hermes study. Imports the unchanged v2.2 transport."""
import json
import os
from pathlib import Path
import sys
import time

ROOT=Path(__file__).resolve().parent
if os.environ.get('HERMES_HOME')!=str(ROOT/'home/hermes') or Path.cwd()!=ROOT/'work':
    raise RuntimeError('requires disposable study workspace')
sys.path.insert(0,str(ROOT))
import experiment as agent
from policy import EVENTS,DATE,apply,anchor,extract
from run_local import digest,CFG

TOOLS=('arl_policy_v1','arl_match_sources')
GRAMMAR='''root ::= event " | " value
event ::= "outro" | "prazo" | "correção" | "descartado" | "rotina" | "incerto"
value ::= "hoje" | "amanhã" | "ontem" | "sem data" | [0-9]{2} "/" [0-9]{2} "/" [0-9]{4}'''
REQUEST='Informe o tipo do pedido atual e o número da linha que contém o pedido. Responda somente acesso ou cópia, espaço, 1 ou 2 ou 3.'
LINE='Descreva exclusivamente a linha {n} do documento. Responda evento | data. Não use datas das outras linhas.'


def prepare():
    name='fact-v1'
    skill=json.loads(agent.skill_view(name,preprocess=False))
    source=(ROOT/'extraction.md').read_text().strip()
    agent.require(skill['success'] and skill['name']==name and not skill.get('linked_files'))
    agent.require(skill['content'].split('---\n',2)[-1].strip()==source)
    block,loaded,missing=agent.build_preloaded_skills_prompt([name])
    agent.require(loaded==[name] and not missing and block.count(source)==1)
    agent.GRAMMARS['request']=agent.GRAMMARS['C1']
    agent.PATTERNS['request']=agent.PATTERNS['C1']
    for n in '123':
        agent.GRAMMARS['line'+n]=GRAMMAR
        agent.PATTERNS['line'+n]='('+'|'.join(EVENTS)+r') \| (sem data|'+DATE+')'
    return block


def register():
    def decide(args):
        return json.dumps(apply(args['facts'],args['version']))
    def verify(args):
        return json.dumps({'issues':anchor(args['lines'],args['facts'])})
    for name,handler,extra in [(TOOLS[0],decide,{'version':{'type':'string'}}),
                               (TOOLS[1],verify,{'lines':{'type':'array','items':{'type':'string'}}})]:
        props={'facts':{'type':'object'},**extra}
        schema={'name':name,'parameters':{'type':'object','properties':props,
                                         'required':list(props),'additionalProperties':False}}
        agent.registry.register(name=name,toolset='arl_facts',schema=schema,
                                handler=handler,description='Local fixed study function')


def tool(name,args,trace):
    if name not in TOOLS:
        raise ValueError('tool denied')
    response=json.loads(agent.registry.dispatch(name,args))
    agent.require('error' not in response)
    trace.append(dict(name=name,args=digest(json.dumps(args,sort_keys=True)),
                      result=digest(json.dumps(response,sort_keys=True))))
    return response


def trial(a,control,skill,lines,seed,order):
    agent.prompt(lines,'4B')
    doc='\n'.join(f'{i}. {s}' for i,s in enumerate(lines,1))
    calls,elapsed,trace={},{},[]
    for arm in order:
        t=time.perf_counter()
        if arm=='B':
            calls['B']=a.ask('B',agent.TASK+'\n'+control,doc,seed)
        else:
            calls['request']=a.ask('request',REQUEST+'\n'+skill,doc,seed)
            for i in '123':
                k='line'+i
                calls[k]=a.ask(k,LINE.format(n=i)+'\n'+skill,doc,seed)
            facts=extract({k:r['out'] for k,r in calls.items()})
            decision=tool(TOOLS[0],{'facts':facts,'version':'v1'},trace)
            elapsed['raw']=round(1000*(time.perf_counter()-t),3)
            issues=tool(TOOLS[1],{'lines':lines,'facts':facts},trace)['issues']
        elapsed[arm]=round(1000*(time.perf_counter()-t),3)
    return dict(calls=calls,facts=facts,rule=decision['rule'],issues=issues,trace=trace,times=elapsed,
                B=calls['B']['out'],raw=decision['code'],E=None if issues else decision['code'])


def main():
    model,mode=sys.argv[1:]
    agent.require(model in ('qwen','granite','phi') and mode in ('probe','main'))
    rows=json.loads((ROOT/(mode+'.json')).read_text())
    agent.require(len(rows)==(3 if mode=='probe' else 24) and all(type(x) is list for x in rows))
    control=agent.preload()
    skill=prepare()
    a=agent.make_agent(model)
    register()
    try:
        tool('outside_list',{},[])
    except ValueError:
        pass
    else:
        raise RuntimeError('unexpected tool')
    print('skills',digest(control),digest(skill),'model tools',len(a.valid_tool_names),flush=True)
    with (ROOT/'work'/(model+'-'+mode+'.jsonl')).open('x') as f:
        for rep,seed in enumerate(CFG['seeds'][:1 if mode=='probe' else 3],1):
            for i,lines in enumerate(rows if rep!=2 else reversed(rows)):
                order='BE' if (i+rep)%2 else 'EB'
                result=trial(a,control,skill,lines,seed,order)
                f.write(json.dumps(dict(model=model,rep=rep,seed=seed,order=order,**result))+'\n')
                f.flush()
            print('completed',model,mode,rep,len(rows),flush=True)


if __name__=='__main__':
    main()

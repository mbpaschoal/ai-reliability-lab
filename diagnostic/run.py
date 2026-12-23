"""Pinned sibling experiment. Use the isolated v2 engine, never a remote endpoint."""
import argparse
import json
from pathlib import Path
import random
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'benchmark'))
import run_local as engine
from context import TASK, policy, prompt

MODELS = {
    'qwen': engine.CFG['gguf']['4B'],
    'granite': 'ac71e9e32c0bea919b409c5918f69ca74339854b0319c5065e4e9fb6d95c4852',
    'phi': '88c00229914083cd112853aab84ed51b87bdf6b9ce42f532d8c85c7c63b1730a',
}
ARMS = ['generic','structured','4B','plain','spaced','words','free','steps','v2','words2']
WORDS = 'Responda apenas com três campos separados por um espaço, sem pontuação:\n1. acesso ou cópia.\n2. urgente, normal ou revisão.\n3. Número da linha decisiva da prioridade (1, 2 ou 3).'
FORMAT = 'root ::= ("acesso" | "cópia") " " ("urgente" | "normal" | "revisão") " " [123]'
STEPS = """# Aplicação de v1
1. Identifique o pedido atual. A significa acesso e C significa cópia.
2. Descarte prazos antigos e negados. Se houve correção explícita, use a última correção.
3. Antes de decidir a urgência, verifique se falta o prazo ou se ele é ambíguo. Nesse caso use R (revisão humana) e a linha da lacuna. Se houver prazos vigentes incompatíveis sem solução, use R e a segunda linha do conflito.
4. Caso contrário, use U (urgente) para vencimento até hoje, inclusive. Para amanhã, datas posteriores ou rotina expressa, use N (normal).
5. Cite a linha que justifica a prioridade.
"""


def contract(arm):
    if arm not in ARMS:
        raise ValueError('unknown arm')
    rules = policy(arm if arm in ('generic','structured','v2') else 'v2' if arm == 'words2' else '4B')
    if arm == 'plain':
        rules = re.sub('^#+ ', '', rules, flags=re.M)
    if arm == 'steps':
        rules = STEPS
    task, grammar = TASK, engine.CFG['grammar']
    if arm == 'spaced':
        task = TASK.replace('três caracteres, sem espaços','três caracteres separados por um espaço')
        grammar = 'root ::= [AC] " " [UNR] " " [123]'
    if arm in ('words','free','steps','words2'):
        task = TASK.split('Responda')[0] + WORDS
        grammar = '' if arm == 'free' else FORMAT
    return task, rules, grammar


def decode(s, arm):
    if not isinstance(s, str):
        return None
    if arm in ('words','free','steps','words2'):
        if not re.fullmatch('(acesso|cópia) (urgente|normal|revisão) [123]',s):
            return None
        return ''.join(t[0].upper() for t in s.split())
    if arm == 'spaced':
        return s[::2] if re.fullmatch('[AC] [UNR] [123]',s) else None
    return s if re.fullmatch('[AC][UNR][123]',s) else None


def render(sock, model, lines, arm):
    prompt(lines,'4B')  # Reject malformed examples before rendering.
    task, rules, grammar = contract(arm)
    system = task+'\n'+rules
    doc = '\n'.join(f'{i}. {s}' for i,s in enumerate(lines,1))
    if model == 'qwen':
        text = prompt(lines,'4B').replace(TASK+'\n'+policy('4B'),system,1)
    else:
        messages = [dict(role='system',content=system),dict(role='user',content=doc)]
        text = engine.request(sock,'apply-template',dict(messages=messages,add_generation_prompt=True))['prompt']
    if system.strip() not in text or doc not in text or len(text)>6000:
        raise ValueError('incomplete template')
    return text, rules, grammar


def measure(model,sock,e,arm,rep):
    text,rules,grammar = render(sock,model,e['lines'],arm)
    tokens = engine.request(sock,'tokenize',dict(content=text,add_special=False,parse_special=True))['tokens']
    cfg = engine.CFG
    if not tokens or len(tokens)+32 > cfg['n_ctx']:
        raise ValueError('context')
    args = {k:cfg[k] for k in ('temperature','top_p','top_k')}
    args.update(prompt=tokens,cache_prompt=False,seed=cfg['seeds'][rep-1],stream=False,n_predict=32)
    if grammar:
        args['grammar'] = grammar
    t = engine.CLOCK()
    reply = engine.request(sock,'completion',args)
    elapsed = (engine.CLOCK()-t)*1000
    if reply['truncated'] is not False or reply['tokens_evaluated']!=len(tokens):
        raise ValueError('truncated')
    raw = reply['content']
    end = reply['stop_type']
    if end not in ('limit','eos','word') or not 1 <= reply['tokens_predicted'] <= 32:
        raise ValueError('incomplete generation')
    return dict(id=e['id'],arm=arm,rep=rep,seed=args['seed'],ms=round(elapsed,3),
                out=decode(raw,arm) if end!='limit' else None,stop=end,
                prompt=len(tokens),evaluated=reply['tokens_evaluated'],generated=reply['tokens_predicted'],
                input_sha256=engine.digest(text),tokens_sha256=engine.digest(json.dumps(tokens)),
                procedure_sha256=engine.digest(rules),output_sha256=engine.digest(raw),
                **({'template':text} if e['id']=='D01' and rep==1 and arm=='4B' else {}))


def examples():
    data = json.loads((engine.ROOT/'cases.json').read_text())
    j = json.loads((HERE/'holdout.json').read_text())
    random.Random(612).shuffle(j)
    return data + [dict(id=e['id'],lines=e['lines']) for e in j]


def main():
    p = argparse.ArgumentParser()
    p.add_argument('server',type=Path)
    p.add_argument('weights',type=Path)
    p.add_argument('model',choices=list(MODELS))
    p.add_argument('output',type=Path)
    p.add_argument('--probe',action='store_true')
    opts = p.parse_args()
    opts.splits = 'D' if opts.probe else 'DGHJ'
    opts.server = opts.server.resolve(strict=True)
    opts.weights = opts.weights.resolve(strict=True)
    if not opts.output.resolve().is_relative_to(Path('/private/tmp')):
        raise ValueError('use private temporary storage')
    if engine.sha(opts.server)!='efc5ce8b125ba4aecb4e18381a916fd4ccbac944ec45319403a0c5f7d77605e2':
        raise ValueError('server')
    if not opts.probe:
        for path,expected in json.loads((HERE/'freeze.json').read_text()).items():
            if engine.sha(HERE.parent/path)!=expected:
                raise ValueError('freeze mismatch')
    engine.CFG['gguf'] = MODELS
    engine.CFG['arms'] = {opts.model:ARMS}
    engine.measure = lambda *a: measure(opts.model,*a)
    with opts.output.open('x') as log:
        engine.run(opts,opts.model,examples(),log)


if __name__=='__main__':
    main()

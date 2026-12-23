"""Fixed factorial design. The worker receives only numbered source text."""
from pathlib import Path
import hashlib
import json
import random
import re

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
CELLS=('00','10','11','01')
SEEDS=(71,137,239)
MODELS=('qwen','granite','phi')
STAGES=('request','line1','line2','line3')
FILES={'source-study':['layout.py','run_source.py','undated.md','citation.md','PLAN.md','cases.json','analyze.py','transport.py'],
       'fact-study':['worker.py','policy.py','extraction.md','score_facts.py','design.py','receipts.py'],
       'agent-study':['experiment.py','workflow.py','validator.py'],
       'benchmark':['business-rules-v1.md','protocol.json','run_local.py','context.py','score.py'],
       'diagnostic':['run.py']}


def check(ok):
    if not ok:
        raise ValueError('invalid study record')


def sha(s):
    return hashlib.sha256(s.encode()).hexdigest()


def freeze():
    return {p+'/'+n:hashlib.sha256((ROOT/p/n).read_bytes()).hexdigest() for p,names in FILES.items() for n in names}


def cases():
    check(freeze()==json.loads((HERE/'freeze.json').read_text()))
    rows=json.loads((HERE/'cases.json').read_text())
    check(len(rows)==len(set(r['id'] for r in rows))==24)
    check(len({x for r in rows for x in r['lines']})==72)
    for r in rows:
        check(len(r['lines'])==3 and all(1<=len(x)<=78 and '21/06/2026' not in x for x in r['lines']))
    random.Random(2401).shuffle(rows)
    return rows


def schedule(n,probe):
    for rep,seed in enumerate(SEEDS[:1] if probe else SEEDS):
        for pos in range(n):
            i=n-1-pos if rep==1 else pos
            off=(pos+rep)%4
            for arm in (CELLS[off:]+CELLS[:off]):
                yield seed,i,arm


def unpack(outputs,quoted):
    answers,quotes={},{}
    for k in STAGES:
        s=outputs[k]
        if quoted:
            m=re.fullmatch(r'(.+) \| "([^"\x00-\x1f]{1,78})"',s)
            check(m)
            s,quotes[k]=m.groups()
        answers[k]=s
    return answers,quotes


def mismatches(facts,lines,quotes):
    expected=[lines[facts['request']-1],*lines]
    return [k for k,x in zip(STAGES,expected) if quotes.get(k)!=x]


if __name__=='__main__':
    print(json.dumps([r['lines'] for r in cases()]))

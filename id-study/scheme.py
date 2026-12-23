from pathlib import Path
import hashlib,json,random

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
MODELS=('qwen','granite','phi')
SEEDS=(71,137,239)
FILES={'id-study':'scheme.py runner.py resolve.py roles.md business-rules-v1.1.md cases.json PLAN.md assess.py',
       'source-study':'layout.py run_source.py transport.py undated.md citation.md cases.json',
       'fact-study':'policy.py extraction.md worker.py score_facts.py design.py receipts.py',
       'agent-study':'experiment.py workflow.py validator.py',
       'benchmark':'context.py business-rules-v1.md protocol.json run_local.py score.py',
       'diagnostic':'run.py'}


def manifest():
    return {p+'/'+n:hashlib.sha256((ROOT/p/n).read_bytes()).hexdigest()
            for p,names in FILES.items() for n in names.split()}


def cases():
    if manifest()!=json.loads((HERE/'freeze.json').read_text()):
        raise ValueError('input drift')
    docs=[]
    for folder in ('id-study','source-study'):
        rows=json.loads((ROOT/folder/'cases.json').read_text())
        random.Random(301).shuffle(rows)
        docs+=rows
    if len(docs)!=48 or len({r['id'] for r in docs})!=48:
        raise ValueError('split')
    return docs


def schedule(mode):
    for j,seed in enumerate(SEEDS if mode=='main' else SEEDS[:1]):
        n=(48 if j==0 else 24) if mode=='main' else 3
        for pos in range(n):
            i=n-1-pos if j==1 else pos
            for arm in ('BI' if (pos+j)%2==0 else 'IB'):
                yield seed,i,arm


if __name__=='__main__':
    print(json.dumps([r['lines'] for r in cases()]))

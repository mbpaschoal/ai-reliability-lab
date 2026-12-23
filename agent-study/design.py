"""The scoring side owns labels. Only document lines go to the isolated worker."""
import hashlib
import json
from pathlib import Path
import random

HERE = Path(__file__).resolve().parent
BASE = HERE.parent/'benchmark'
FILES = [HERE/n for n in ('experiment.py','validator.py','workflow.py','holdout.json','PLAN.md','design.py')]
FILES += [BASE/n for n in ('context.py','run_local.py','protocol.json','business-rules-v1.md','key.json','cases.json','score.py')]
FILES += [HERE.parent/'diagnostic'/n for n in ('holdout.json','run.py')]


def manifest():
    return {str(p.relative_to(HERE.parent)):hashlib.sha256(p.read_bytes()).hexdigest() for p in FILES}


def design():
    items = json.loads((BASE/'cases.json').read_text())
    labels = json.loads((BASE/'key.json').read_text())
    known = [dict(r,v1=labels[r['id']]['kind']+labels[r['id']]['v1']+str(labels[r['id']]['line']))
             for r in items if not r['id'].startswith('D')]
    known.extend(json.loads((HERE.parent/'diagnostic/holdout.json').read_text()))
    known.extend(json.loads((HERE/'holdout.json').read_text()))
    if len({r['id'] for r in known})!=52 or len({tuple(r['lines']) for r in known})!=52:
        raise ValueError('invalid cases')
    random.Random(2206).shuffle(known)
    return known


def document(lines):
    return '\n'.join(f'{i}. {line}' for i,line in enumerate(lines,1))


if __name__=='__main__':
    if manifest()!=json.loads((HERE/'freeze.json').read_text()):
        raise ValueError('frozen inputs changed')
    print(json.dumps([r['lines'] for r in design()]))

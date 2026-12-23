"""Project only source lines before inference. Keep labels on the scoring side."""
import hashlib
import json
from pathlib import Path
import random

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
BASE=ROOT/'benchmark'
FILES={'fact-study':['PLAN.md','holdout.json','worker.py','policy.py','extraction.md','design.py','receipts.py','score_facts.py'],
       'benchmark':['business-rules-v1.md','context.py','protocol.json','run_local.py','score.py'],
       'agent-study':['experiment.py','workflow.py','validator.py'],'diagnostic':['run.py']}


def manifest():
    return {folder+'/'+name:hashlib.sha256((ROOT/folder/name).read_bytes()).hexdigest()
            for folder,files in FILES.items() for name in files}


def design():
    rows=json.loads((HERE/'holdout.json').read_text())
    if len(rows)!=24 or len({r['id'] for r in rows})!=24 or len({tuple(r['lines']) for r in rows})!=24:
        raise ValueError('invalid reservation')
    random.Random(2301).shuffle(rows)
    return rows


if __name__=='__main__':
    if manifest()!=json.loads((HERE/'freeze.json').read_text()):
        raise ValueError('frozen inputs changed')
    print(json.dumps([r['lines'] for r in design()]))

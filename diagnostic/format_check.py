"""Exploratory H-only replay. Never recover partial fields or accept unmatched output."""
import argparse
import json
from pathlib import Path

from run import engine, MODELS, decode, measure, examples, HERE
from analyze import KEY


def relaxed(raw):
    normalized = ' '.join(raw.lower().split()).removesuffix('.')
    return decode(normalized,'free')


def inspect(sock,example,arm,rep,model,prior):
    request = engine.request
    raw = []

    def capture(*args):
        response = request(*args)
        if args[1]=='completion':
            raw.append(response['content'])
        return response

    engine.request = capture
    try:
        r = measure(model,sock,example,arm,rep)
    finally:
        engine.request = request
    old = prior[example['id']]
    match = all(old[k]==r[k] for k in ('input_sha256','output_sha256','tokens_sha256','seed','stop','out'))
    code = relaxed(raw[0]) if match and r['stop']!='limit' else None
    return dict(id=example['id'],match=match,strict=r['out'],relaxed=code,
                exact=code is not None and code==KEY[example['id']]['v1'],limited=r['stop']=='limit')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('server',type=Path)
    parser.add_argument('weights',type=Path)
    parser.add_argument('output',type=Path)
    opts = parser.parse_args()
    opts.server = opts.server.resolve(strict=True)
    opts.weights = opts.weights.resolve(strict=True)
    if not opts.output.resolve().is_relative_to(Path('/private/tmp')):
        raise ValueError('private output')
    if engine.sha(opts.server)!='efc5ce8b125ba4aecb4e18381a916fd4ccbac944ec45319403a0c5f7d77605e2':
        raise ValueError('server')
    for path,h in json.loads((HERE/'freeze.json').read_text()).items():
        if engine.sha(HERE.parent/path)!=h:
            raise ValueError('freeze')
    opts.probe,opts.splits = True,'H'
    engine.CFG['arms'] = {m:['free'] for m in MODELS}
    engine.CFG['gguf'] = MODELS
    with opts.output.open('x') as out:
        for model in MODELS:
            records = (json.loads(x) for x in (opts.weights/(model+'.jsonl')).read_text().splitlines())
            prior = {x['id']:x for x in records if x['arm']=='free' and x['rep']==1 and x['id'].startswith('H')}
            if len(prior)!=24:
                raise ValueError('missing original')
            engine.measure = lambda *args: inspect(*args,model,prior)
            engine.run(opts,model,examples(),out)


if __name__=='__main__':
    main()

"""Reproduce the paired comparison and prepare the browser's immutable inputs."""
import hashlib
import json
import platform
import statistics
import time
from pathlib import Path

from rules import extract

ROOT = Path(__file__).resolve().parent
FIELDS = ('urgent', 'action', 'quote')
CENTS = dict(A=10, B=4, C=8)
DIGESTS = {
    'cases': '41f6696cb86e628a47cb951ae500fcb30cd2b4961352013dfd80f583c41d9440',
    'gold': '0b23e86ce8313384aff8dcf28173deb99b6c8b35fff1f7df3131afe15ccebc2e',
}


def read(name):
    raw = (ROOT / (name + '.json')).read_bytes()
    if hashlib.sha256(raw).hexdigest() != DIGESTS[name]:
        raise ValueError('fixture mismatch')
    return json.loads(raw)


def examples(split='T'):
    gold = read('gold')
    if split not in ('D', 'R', 'T'):
        raise ValueError('split')
    return [dict(**r, gold=gold[r['id']],
                 **{v: extract(r['text'], v) for v in CENTS})
            for r in read('cases') if r['id'].startswith(split)]


def errors(row, version):
    ref, out = row['gold'], row.get(version) or {}
    return [k for k in FIELDS if type(out.get(k)) is not type(ref[k])
            or out[k] != ref[k] or (k == 'quote' and
            (not out[k] or out[k] not in row['text']))]


def metrics(rows, v):
    ids = [r['id'] for r in rows]
    if len(set(ids)) != len(ids) or not ids:
        raise ValueError('empty or duplicate')
    misses = {r['id']: errors(r, v) for r in rows}
    positives = sum(r['gold']['urgent'] for r in rows)
    alerts = sum((r.get(v) or {}).get('urgent') is True for r in rows)
    tp = sum(r['gold']['urgent'] and 'urgent' not in misses[r['id']] for r in rows)
    return dict(n=len(rows), correct=sum(3-len(e) for e in misses.values()),
                by_field={k: [i for i in ids if k in misses[i]] for k in FIELDS},
                recall=[tp, positives], precision=[tp, alerts],
                missed=positives-tp, false_alerts=alerts-tp,
                abstentions=sum((r.get(v) or {}).get('urgent') is None for r in rows),
                eligible=bool(positives and not any(misses.values())),
                simulated_brl_cents=len(rows)*CENTS[v])


def compare(rows, v):
    pairs = {'gain': [], 'loss': []}
    for r in rows:
        a, b = (bool(errors(r, key)) for key in ('A', v))
        if a != b:
            pairs['gain' if a else 'loss'].append(r['id'])
    return dict(**metrics(rows, v), **pairs)


def benchmark(rows):
    samples = {v: [] for v in CENTS}
    for rep in range(100):
        for v in ('ABC' if rep % 2 else 'CBA'):
            start = time.perf_counter_ns()
            result = [extract(r['text'], v) for r in rows]
            samples[v].append(time.perf_counter_ns()-start)
            if result != [r[v] for r in rows]:
                raise RuntimeError('unstable')
    return {v: dict(median_ns=statistics.median(s), p95_ns=sorted(s)[94],
                    runs=len(s), cases_per_run=len(rows)) for v, s in samples.items()}


if __name__ == '__main__':
    rows = examples()
    data = json.dumps(dict(rows=rows, cents=CENTS), ensure_ascii=False)
    (ROOT/'docs/v1/data.js').write_text('const fixture = ' + data + ';\n')
    print(json.dumps(dict(version='1.0', python=platform.python_version(),
                          machine=platform.machine(), system=platform.system(),
                          extraction=benchmark(rows),
                          splits={s: {v: compare(examples(s), v) for v in CENTS}
                                  for s in 'DRT'}), indent=2))

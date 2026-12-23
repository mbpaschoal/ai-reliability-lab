"""Verify a completed local run and export only synthetic, bounded public evidence."""

import argparse
from collections import Counter
from hashlib import sha256
import json
from math import isclose, isfinite
from pathlib import Path
import re
from tempfile import NamedTemporaryFile

from context import ROOT, checked, policy, prompt
from score import ARMS, decode, describe, report

SPLITS = ('D', 'G', 'H')
PORTABILITY_ARMS = ('2B', '4B', '9B')
BENCHMARK = '2.0.0'
REQUIRED = {
    'id', 'arm', 'rep', 'out', 'ms', 'prompt', 'generated', 'input_sha256',
    'tokens_sha256', 'procedure_sha256', 'seed', 'evaluated', 'truncated',
    'model', 'startup_ms', 'seq', 'rss_bytes',
}


def digest(text):
    return sha256(text.encode('utf-8')).hexdigest()


def is_digest(value):
    return isinstance(value, str) and re.fullmatch(r'[a-f0-9]{64}', value) is not None


def is_count(value, minimum=0):
    return type(value) is int and value >= minimum


def is_duration(value):
    return type(value) in (float, int) and isfinite(value) and value >= 0


def verified_cases(cases, key, expected_counts):
    if not isinstance(cases, list) or not isinstance(key, dict):
        raise ValueError('malformed fixtures')
    corpus = {}
    for case in cases:
        case_id, lines = case['id'], case['lines']
        if (not isinstance(case_id, str) or not re.fullmatch('[DGH][0-9]{2}', case_id)
                or case_id in corpus or not isinstance(lines, list)):
            raise ValueError('invalid or duplicate fixture ID')
        prompt(lines, '4B')
        corpus[case_id] = lines
    if set(corpus) != set(key):
        raise ValueError('case and label IDs do not match')
    if Counter(case_id[0] for case_id in corpus) != expected_counts:
        raise ValueError('partition counts differ from frozen design')
    for label in key.values():
        if (set(label) != {'kind', 'v1', 'v2', 'line', 'rule'}
                or label['kind'] not in ('A', 'C')
                or label['v1'] not in ('U', 'N', 'R')
                or label['v2'] not in ('U', 'N', 'R')
                or type(label['line']) is not int or not 1 <= label['line'] <= 3
                or not isinstance(label['rule'], str)
                or not re.fullmatch(r'[a-z][a-z0-9 -]{0,39}', label['rule'])):
            raise ValueError('malformed reference label')
    return corpus


def expected_order(corpus, cfg):
    for model in cfg['model_order']:
        seq = 0
        arms = cfg['arms'][model]
        for split in SPLITS:
            ids = [case_id for case_id in corpus if case_id[0] == split]
            for rep in (1, 2, 3):
                for i, case_id in enumerate(reversed(ids) if rep == 2 else ids):
                    offset = (i + rep - 1) % len(arms)
                    for arm in arms[offset:] + arms[:offset]:
                        seq += 1
                        yield model, case_id, arm, rep, seq
                        if arm == '4B':
                            yield model, case_id, 'validated', rep, seq


def verify_row(row, expected, lines, cfg, original):
    model, case_id, arm, rep, seq = expected
    if not isinstance(row, dict) or not REQUIRED <= row.keys():
        raise ValueError(f'incomplete record {expected}')
    if tuple(row[k] for k in ('model', 'id', 'arm', 'rep', 'seq')) != expected:
        raise ValueError(f'out-of-order or missing inference {expected}')
    if (not is_count(row['rep'], 1) or not is_count(row['seq'], 1)
            or not is_count(row['seed']) or row['seed'] != cfg['seeds'][rep - 1]):
        raise ValueError(f'incorrect seed or index {expected}')
    real_arm = '4B' if arm == 'validated' else arm
    if (row['input_sha256'] != digest(prompt(lines, real_arm))
            or row['procedure_sha256'] != digest(policy(real_arm))
            or not is_digest(row['tokens_sha256'])):
        raise ValueError(f'context fingerprint mismatch {expected}')
    if (row['truncated'] is not False or not is_count(row['prompt'], 1)
            or not is_count(row['evaluated'], 1) or row['evaluated'] != row['prompt']
            or row['prompt'] + cfg['n_predict'] > cfg['n_ctx']
            or not is_count(row['generated']) or row['generated'] > cfg['n_predict']):
        raise ValueError(f'context or generation limit mismatch {expected}')
    if (not is_duration(row['startup_ms']) or not is_duration(row['ms'])
            or not is_count(row['rss_bytes'], 1)
            or row['rss_bytes'] > cfg['max_rss_mib'] * 1048576):
        raise ValueError(f'invalid local measurements {expected}')
    if row['out'] is not None and decode(row['out'])[0] is None:
        raise ValueError(f'invalid normalized output {expected}')
    if arm == 'validated':
        inherited = REQUIRED - {'arm', 'out', 'ms'}
        if (original is None or any(row[k] != original[k] for k in inherited)
                or row['out'] != checked(original['out'], lines)
                or not is_duration(row.get('check_ms'))
                or not isclose(row['ms'], original['ms'] + row['check_ms'], abs_tol=1e-6)):
            raise ValueError(f'validator record does not match the original prediction {expected}')
    elif 'check_ms' in row:
        raise ValueError(f'unexpected validator metadata on inference {expected}')


def audit(rows, corpus, cfg):
    if cfg['version'] != BENCHMARK or tuple(cfg['model_order']) != PORTABILITY_ARMS:
        raise ValueError('invalid experiment version or models')
    if cfg['arms'] != {'2B': ['2B'], '4B': ['generic', 'structured', '4B', 'v2'], '9B': ['9B']}:
        raise ValueError('invalid experiment arms')
    schedule = list(expected_order(corpus, cfg))
    if len(rows) != len(schedule):
        raise ValueError(f'expected {len(schedule)} records, received {len(rows)}')
    recs, timings, context_hashes = {}, {}, {}
    for row, expected in zip(rows, schedule):
        model, case_id, arm, rep, _ = expected
        verify_row(row, expected, corpus[case_id], cfg, recs.get((case_id, '4B', rep)))
        recs[case_id, arm, rep] = row
        startup = timings.setdefault(model, row['startup_ms'])
        if startup != row['startup_ms']:
            raise ValueError(f'startup changed during the run {model}')
        token_context = (row['tokens_sha256'], row['prompt'])
        if token_context != context_hashes.setdefault((case_id, arm), token_context):
            raise ValueError(f'tokenization changed between repetitions {case_id} {arm}')
    return recs


def context_summary(rows, recs, corpus, cfg):
    real = [row for row in rows if row['arm'] != 'validated']
    pair_counts = {}
    for split in SPLITS:
        ids = [case_id for case_id in corpus if case_id[0] == split]
        groups = [[recs[case_id, arm, 1] for arm in PORTABILITY_ARMS] for case_id in ids]
        count = lambda field: sum(len({row[field] for row in group}) == 1 for group in groups)
        pair_counts[split] = dict(n=len(ids), input_sha256_equal=count('input_sha256'),
                                  token_digest_equal=count('tokens_sha256'),
                                  token_count_equal=count('prompt'))
        if pair_counts[split]['input_sha256_equal'] != len(ids):
            raise ValueError(f'input text mismatch across portability arms in {split}')
    return {
        'n_ctx': cfg['n_ctx'], 'n_predict': cfg['n_predict'],
        'prompt_min': min(row['prompt'] for row in real),
        'prompt_max': max(row['prompt'] for row in real),
        'evaluated_total': sum(row['evaluated'] for row in real),
        'truncated': 0, 'paired_portability': pair_counts,
    }


def first_policy_use(rows, key):
    def summary(row):
        if row is None:
            return None
        return {'id': row['id'], 'seq': row['seq'], 'rep': row['rep'],
                'priority_matches': decode(row['out'])[1] == key[row['id']][row['arm'] if row['arm'] == 'v2' else 'v1']}
    revised = [row for row in rows if row['arm'] == 'v2']
    changed = [row for row in revised if row['id'].startswith('H')
               and key[row['id']]['v1'] != key[row['id']]['v2']]
    return {
        'first_v1_4B': summary(next((row for row in rows if row['arm'] == '4B'), None)),
        'first_v2_4B': summary(next(iter(revised), None)),
        'first_v2_H': summary(next((row for row in revised if row['id'].startswith('H')), None)),
        'first_v2_changed_H': summary(next(iter(changed), None)),
        'first_v2_changed_H_correct': summary(next(
            (row for row in changed if decode(row['out'])[1] == key[row['id']]['v2']), None)),
    }


def release_checks(metrics, cfg):
    n = metrics['n']
    return {
        'critical_output_gate': metrics['critical_gate_pass'],
        'joint_minimum': metrics['fields']['all']['correct'] / n >= cfg['min_joint'],
        'stability_minimum': metrics['stable']['correct'] / n >= cfg['min_stable'],
        'latency_maximum': metrics['latency_ms']['p95_nearest_rank'] <= cfg['max_p95_ms'],
        'sampled_rss_maximum': metrics['rss_bytes']['max'] < cfg['max_rss_mib'] * 1048576,
    }


def build_evidence(rows, cases, key, cfg, expected_counts=None):
    """Return two allowlisted payloads. The caller controls when files are written."""
    if expected_counts is None:
        expected_counts = {'D': 3, 'G': 4, 'H': 24}
    corpus = verified_cases(cases, key, expected_counts)
    recs = audit(rows, corpus, cfg)
    reports = {split: report(rows, key, split) for split in SPLITS}
    runs = {
        'version': cfg['version'], 'seeds': cfg['seeds'],
        'sampling': {field: cfg[field] for field in ('temperature', 'top_p', 'top_k', 'grammar')},
        'rows': len(rows), 'inferences': sum(row['arm'] != 'validated' for row in rows),
        'validator_evaluations': sum(row['arm'] == 'validated' for row in rows),
        'context': context_summary(rows, recs, corpus, cfg),
        'policy_first_use': first_policy_use(rows, key),
        'rules_file_sha256': {version: digest(policy(arm))
                              for version, arm in [('v1', '4B'), ('v2', 'v2')]},
        'models': {},
        'holdout_release_checks': {arm: release_checks(metrics, cfg)
                                   for arm, metrics in reports['H']['arms'].items()},
        'thresholds': {field: cfg[field] for field in ('min_joint', 'min_stable', 'max_p95_ms', 'max_rss_mib')},
        'cost': {'billed_api_brl': 0, 'electricity_measured': False,
                 'local_hardware_cost_measured': False, 'measured': 'Direct API charges only'},
    }
    for model in cfg['model_order']:
        batch = [row for row in rows if row['model'] == model and row['arm'] != 'validated']
        if not is_digest(cfg['gguf'][model]):
            raise ValueError('invalid configured model fingerprint')
        runs['models'][model] = {
            'weights_sha256': cfg['gguf'][model],
            'inferences': len(batch),
            'startup_ms': batch[0]['startup_ms'],
            'first_request_ms': batch[0]['ms'],
            'sampled_rss_bytes': describe(row['rss_bytes'] for row in batch),
        }
    browser_cases = [
        {'id': case_id, 'lines': lines, **{field: key[case_id][field]
                                           for field in ('kind', 'v1', 'v2', 'line', 'rule')},
         'pred': {arm: [recs[case_id, arm, rep]['out'] for rep in (1, 2, 3)] for arm in ARMS}}
        for case_id, lines in corpus.items() if case_id.startswith('H')
    ]
    return dict(reports, runs=runs), dict(report=reports['H'], cases=browser_cases, runs=runs)


def read_jsonl(path):
    def invalid_constant(value):
        raise ValueError(f'invalid JSON number {value}')
    with path.open(encoding='utf-8') as handle:
        return [json.loads(line, parse_constant=invalid_constant) for line in handle]


def verify_freeze(root):
    frozen = json.loads((root / 'freeze.json').read_text(encoding='utf-8'))
    for name, expected in frozen.items():
        if Path(name).name != name or sha256((root / name).read_bytes()).hexdigest() != expected:
            raise ValueError('frozen experiment mismatch')


def write_atomic(path, data):
    with NamedTemporaryFile(dir=path.parent, encoding='utf-8', mode='w', delete=False) as temp:
        temporary = Path(temp.name)
        try:
            temp.write(data)
            temp.flush()
            temporary.replace(path)
        finally:
            if temporary.exists():
                temporary.unlink()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('runner_log', type=Path)
    args = parser.parse_args()
    verify_freeze(ROOT)
    cfg, cases, key = [json.loads((ROOT / file).read_text(encoding='utf-8'))
                       for file in ('protocol.json', 'cases.json', 'key.json')]
    evidence, browser = build_evidence(read_jsonl(args.runner_log), cases, key, cfg)
    evidence_text = json.dumps(evidence, ensure_ascii=False, allow_nan=False, indent=2) + '\n'
    browser_text = ('const labData = ' + json.dumps(browser, ensure_ascii=True, allow_nan=False)
                    .replace('<', '\\u003c') + ';\n')
    browser_path = ROOT.parent / 'docs' / 'v2' / 'results.js'
    if not browser_path.parent.is_dir():
        parser.error('docs/v2 must be available before exporting')
    write_atomic(ROOT / 'results.json', evidence_text)
    write_atomic(browser_path, browser_text)
    print(f"Published evidence artifacts for {evidence['runs']['inferences']} local calls")


if __name__ == '__main__':
    main()

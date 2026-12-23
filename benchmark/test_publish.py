from copy import deepcopy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from context import checked, policy, prompt
from publish import build_evidence, digest, expected_order, read_jsonl, write_atomic

CASES = [
    dict(id=prefix + '01', lines=['Solicito acesso.', 'A cópia anterior expirou.', 'Prazo hoje.'])
    for prefix in 'DGH'
]
KEY = {case['id']: dict(kind='A', v1='N', v2='U', line=3, rule='tomorrow') for case in CASES}
CONFIG = dict(version='2.0.0', model_order=['2B', '4B', '9B'], seeds=[71, 137, 239],
              arms={'2B': ['2B'], '4B': ['generic', 'structured', '4B', 'v2'], '9B': ['9B']},
              gguf={arm: digest(arm) for arm in ('2B', '4B', '9B')},
              temperature=.2, top_p=.9, top_k=20, grammar='root ::= [AC] [UNR] [123]',
              n_ctx=2048, n_predict=8, min_joint=.95, min_stable=.95,
              max_p95_ms=5000, max_rss_mib=8192)
COUNTS = {'D': 1, 'G': 1, 'H': 1}


def log():
    corpus = {case['id']: case['lines'] for case in CASES}
    rows = []
    for model, case_id, arm, rep, seq in expected_order(corpus, CONFIG):
        lines = corpus[case_id]
        if arm == 'validated':
            row = dict(rows[-1], arm='validated', out=checked(rows[-1]['out'], lines),
                       check_ms=0.01, ms=rows[-1]['ms'] + 0.01)
        else:
            row = dict(id=case_id, arm=arm, rep=rep, seq=seq, model=model,
                       out='AU3' if arm == 'v2' else 'AN3',
                       ms=12, startup_ms=150, rss_bytes=51000000,
                       prompt=150, evaluated=150, generated=3, truncated=False,
                       input_sha256=digest(prompt(lines, arm)), procedure_sha256=digest(policy(arm)),
                       tokens_sha256=digest(f'{case_id}:{arm}'), seed=CONFIG['seeds'][rep - 1],
                       trace='ignorable raw /private/tmp/path')
        rows.append(row)
    return rows


def evidence(rows):
    return build_evidence(rows, CASES, KEY, CONFIG, COUNTS)


class PublishTests(unittest.TestCase):
    def test_complete_experiment_allowlists_and_reports_context(self):
        result, browser = evidence(log())
        self.assertEqual(set(result), {'D', 'G', 'H', 'runs'})
        self.assertEqual(result['runs']['rows'], 63)
        self.assertEqual(result['runs']['inferences'], 54)
        self.assertEqual(result['runs']['validator_evaluations'], 9)
        self.assertEqual(result['runs']['models']['2B']['startup_ms'], 150)
        self.assertEqual(result['runs']['context']['paired_portability']['H'],
                         {'n': 1, 'input_sha256_equal': 1, 'token_digest_equal': 0,
                          'token_count_equal': 1})
        self.assertEqual([x['id'] for x in browser['cases']], ['H01'])
        self.assertEqual(browser['cases'][0]['pred']['v2'], ['AU3'] * 3)
        self.assertFalse(result['runs']['holdout_release_checks']['validated']['critical_output_gate'])
        self.assertTrue(result['runs']['holdout_release_checks']['v2']['critical_output_gate'])
        self.assertNotIn('trace', json.dumps(browser))
        self.assertNotIn('/private/tmp', json.dumps(result))
        self.assertEqual(result['runs']['policy_first_use']['first_v2_changed_H']['id'], 'H01')
        self.assertTrue(result['runs']['policy_first_use']['first_v2_changed_H_correct']['priority_matches'])

    def test_complete_but_reordered_or_duplicate_records_fail(self):
        rows = log()
        with self.assertRaisesRegex(ValueError, 'expected 63 records'):
            evidence(rows[:-1])
        rows[1], rows[0] = rows[0], rows[1]
        with self.assertRaisesRegex(ValueError, 'out-of-order'):
            evidence(rows)
        rows[1] = rows[0]
        with self.assertRaisesRegex(ValueError, 'out-of-order'):
            evidence(rows)

    def test_bad_prompt_context_and_other_invalid_measurements(self):
        for key, value in [('input_sha256', '0' * 64), ('tokens_sha256', 'missing'),
                           ('procedure_sha256', '0' * 64), ('seed', 0),
                           ('truncated', True), ('evaluated', 0), ('generated', 9),
                           ('rss_bytes', 9200000000), ('ms', -1), ('out', 'raw AN3')]:
            rows = log()
            rows[0][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                evidence(rows)

    def test_inconsistent_tokenization_and_startup_fail(self):
        rows = log()
        rows[0]['tokens_sha256'] = digest('different tokens')
        with self.assertRaisesRegex(ValueError, 'tokenization changed'):
            evidence(rows)
        rows = log()
        rows[1]['startup_ms'] += 1
        with self.assertRaisesRegex(ValueError, 'startup changed'):
            evidence(rows)

    def test_tampered_validator_fails_even_with_same_response_shape(self):
        rows = log()
        next(r for r in rows if r['arm'] == 'validated')['out'] = 'AN3'
        with self.assertRaisesRegex(ValueError, 'validator record'):
            evidence(rows)
        rows = log()
        next(r for r in rows if r['arm'] == 'validated')['ms'] += 15
        with self.assertRaisesRegex(ValueError, 'validator record'):
            evidence(rows)

    def test_malformed_reference_fails(self):
        bad = deepcopy(KEY)
        bad['H01']['line'] = True
        with self.assertRaisesRegex(ValueError, 'malformed reference'):
            build_evidence(log(), CASES, bad, CONFIG, COUNTS)

    def test_atomic_output_and_nonfinite_json_rejection(self):
        with TemporaryDirectory() as path:
            dest = Path(path) / 'check.json'
            write_atomic(dest, '{"score":1}\n')
            self.assertEqual(read_jsonl(dest), [{'score': 1}])
            write_atomic(dest, '{"score":NaN}\n')
            with self.assertRaisesRegex(ValueError, 'invalid JSON number'):
                read_jsonl(dest)
            self.assertEqual([file.name for file in Path(path).iterdir()], ['check.json'])


if __name__ == '__main__':
    unittest.main()

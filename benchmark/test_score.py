import json
import unittest

from score import ARMS, decode, exact_interval, paired, report


KEY = {
    'H01': dict(kind='A', v1='U', v2='U', line=1, rule='today'),
    'H02': dict(kind='C', v1='N', v2='U', line=2, rule='tomorrow'),
    'H03': dict(kind='C', v1='R', v2='R', line=3, rule='conflict'),
    'G01': dict(kind='A', v1='N', v2='N', line=1, rule='routine'),
}


def sample():
    rows = []
    for arm in ARMS:
        for case_id, label in KEY.items():
            for rep in (1, 2, 3):
                policy = 'v2' if arm == 'v2' else 'v1'
                rows.append(dict(id=case_id, arm=arm, rep=rep,
                                 out=label['kind'] + label[policy] + str(label['line']),
                                 ms=rep * 10.0, prompt=50, generated=3))
    return rows


def alter(rows, case_id, arm, rep, output):
    row = next(r for r in rows if (r['id'], r['arm'], r['rep']) == (case_id, arm, rep))
    row['out'] = output


class Intervals(unittest.TestCase):
    def test_boundary_and_symmetry(self):
        _, upper = exact_interval(0, 24)
        self.assertAlmostEqual(upper, 1 - .025**(1 / 24), 12)
        lower, _ = exact_interval(24, 24)
        self.assertAlmostEqual(lower, 1 - upper, 12)
        left = exact_interval(3, 24)
        reverse = exact_interval(21, 24)
        self.assertAlmostEqual(left[0], 1 - reverse[1], 12)
        self.assertAlmostEqual(left[1], 1 - reverse[0], 12)

    def test_identical_perfect_small_sample_does_not_prove_equivalence(self):
        summary = paired([True] * 24, [True] * 24)
        self.assertEqual(summary['delta'], 0)
        self.assertGreater(summary['illustrative_ci90'][1], .05)
        self.assertFalse(summary['interval_inside_margin'])

    def test_pairs_keep_direction_and_common_failures(self):
        summary = paired([True, False, False, True], [False, True, False, True])
        self.assertEqual([summary[k] for k in ('both_correct', 'gain', 'loss', 'both_wrong')],
                         [1, 1, 1, 1])


class Experiment(unittest.TestCase):
    def test_primary_versus_repetition(self):
        rows = sample()
        alter(rows, 'H01', '9B', 2, 'AN1')
        alter(rows, 'H03', '9B', 1, 'CN3')
        alter(rows, 'H02', '9B', 1, 'CU1')
        result = report(rows, KEY)
        model = result['arms']['9B']
        self.assertEqual(model['fields']['priority'], {'correct': 1, 'n': 3})
        self.assertEqual(model['critical_misses'], ['H03'])
        self.assertEqual(model['critical_repetition_losses'], [['H01', 2], ['H03', 1]])
        self.assertEqual(model['wrong_line_ids'], ['H02'])
        self.assertEqual(model['false_urgencies'], ['H02'])
        self.assertEqual(model['stable']['correct'], 0)
        self.assertFalse(model['critical_gate_pass'])
        self.assertEqual(model['latency_ms']['n'], 3)
        self.assertEqual(model['latency_ms_all']['n'], 9)
        self.assertEqual(model['by_rule']['conflict']['priority']['correct'], 0)
        self.assertEqual(result['pairs']['4B->9B']['priority']['loss_ids'], ['H02', 'H03'])
        json.dumps(result, allow_nan=False)

    def test_absent_and_invalid_do_not_reduce_denominator(self):
        rows = sample()
        rows = [r for r in rows if (r['id'], r['arm'], r['rep']) != ('H01', '2B', 1)]
        alter(rows, 'H02', '2B', 2, 'text mentioning AU1')
        model = report(rows, KEY)['arms']['2B']
        self.assertEqual(model['missing'], [['H01', 1]])
        self.assertEqual(model['invalid_repetitions'], [['H01', 1], ['H02', 2]])
        self.assertEqual(model['fields']['all'], {'correct': 2, 'n': 3})
        self.assertEqual(model['abstentions'], ['H01'])
        self.assertEqual(model['stable']['valid_in_all_repetitions'], 1)
        self.assertFalse(model['critical_gate_pass'])
        self.assertEqual(decode(' AU1'), (None, None, None))

    def test_validator_only_allows_abstention(self):
        rows = sample()
        alter(rows, 'H02', 'validated', 1, None)
        result = report(rows, KEY)
        self.assertEqual(result['pairs']['4B->validated']['all']['loss'], 1)
        self.assertFalse(result['arms']['validated']['critical_gate_pass'])
        alter(rows, 'H02', 'validated', 1, 'CU2')
        with self.assertRaisesRegex(ValueError, 'validator changed'):
            report(rows, KEY)

    def test_policy_transition_and_regression(self):
        rows = sample()
        original = report(rows, KEY)['policy']
        self.assertEqual(original['transition_observed'], ['H02'])
        self.assertEqual(original['first_update_observed_rep'], 1)
        alter(rows, 'H02', 'v2', 1, 'CN2')
        alter(rows, 'H03', 'v2', 1, 'CN3')
        alter(rows, 'H01', 'v2', 1, 'AU2')
        policy = report(rows, KEY)['policy']
        self.assertEqual(policy['obsolete'], ['H02'])
        self.assertEqual(policy['unchanged_regressions'], ['H03'])
        self.assertEqual(policy['unchanged_any_field_regressions'], ['H01', 'H03'])
        self.assertEqual(policy['first_update_observed_rep'], 2)

    def test_split_and_duplicate_validation(self):
        rows = sample()
        self.assertEqual(report(rows, KEY, 'G')['n'], 1)
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            report([*rows, rows[0]], KEY)
        with self.assertRaisesRegex(ValueError, 'no labels'):
            report(rows, KEY, 'D')


if __name__ == '__main__':
    unittest.main()

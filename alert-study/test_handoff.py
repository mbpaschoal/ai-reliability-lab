"""Synthetic tests of queue transitions and integrity."""
from copy import deepcopy
import json
import unittest
from unittest.mock import patch

from alerts import evaluate
from handoff import Handoff
from resolve import catalog


def case(key, line, event):
    lines = ['Solicito acesso ao inventário fictício.', line, 'Documento de teste.']
    return {
        'id': key,
        'lines': lines,
        'selection': {
            'version': catalog(lines)['version'],
            'kind': 'acesso',
            'request': 1,
            'roles': [
                {'id': 1, 'event': 'outro'},
                {'id': 2, 'event': event},
                {'id': 3, 'event': 'outro'},
            ],
        },
    }


class TestHandoff(unittest.TestCase):
    def setUp(self):
        self.cases = [
            case('S1', 'Prazo vigente até hoje.', 'prazo'),
            case('S2', 'Sem prazo definido.', 'incerto'),
            case('S3', 'Prazo vigente até amanhã.', 'prazo'),
        ]
        self.gates = dict(quality=True, critical_errors=True, stability=True)

    def handoff(self, **options):
        return Handoff('synthetic', self.cases, self.gates, **options)

    def test_alert_and_proposal_remain_separate(self):
        self.cases[0]['selection']['roles'][1]['event'] = 'outro'
        results = self.handoff().run()['results']
        self.assertIsNone(results['S1']['proposal'])
        self.assertEqual(results['S1']['alert'], {'priority': 'U', 'evidence_id': 2})
        self.assertEqual(results['S2']['alert'], {'priority': 'R', 'evidence_id': 2})
        self.assertIsNone(results['S3']['alert'])
        for receipt in results.values():
            self.assertTrue(receipt['review'])
            self.assertFalse(receipt['automatic'])
            self.assertEqual(receipt['status'], 'pending_analyst')
        self.assertNotIn(self.cases[0]['lines'][0], json.dumps(results))

    def test_initialization_failure_blocks_expansion(self):
        queue = self.handoff()
        state = queue.run(startup_ok=False)
        self.assertEqual(state['startup'], 'startup_failed')
        self.assertEqual(state['execution'], 'idle')
        self.assertEqual(state['results'], {})
        self.assertFalse(state['expand_allowed'])
        with self.assertRaises(ValueError):
            queue.decide('approver', 'expand')
        self.assertEqual(queue.run()['execution'], 'complete')

    def test_timeout_before_first_and_after_second_callback(self):
        queue = self.handoff()
        called = []
        def evaluator(lines, selection):
            called.append(lines)
            return evaluate(lines, selection)
        self.assertEqual(queue.run(evaluator, timeout_seconds=0)['execution'], 'timed_out')
        self.assertEqual(called, [])
        with patch('handoff.time.monotonic', side_effect=[0, 0, 1, 1, 5]):
            state = queue.run(evaluator, timeout_seconds=5)
        self.assertEqual(state['execution'], 'timed_out')
        self.assertEqual(list(state['results']), ['S1'])
        self.assertEqual(len(called), 2)
        self.assertFalse(state['expand_allowed'])

    def test_invalid_result_is_excluded_and_pending_case_retried(self):
        queue = self.handoff()
        queue.run(stop_after=1)
        def bad_output(lines, selection):
            result = evaluate(lines, selection)
            result.update(alert='R3', after=None)
            return result
        state = queue.run(bad_output)
        self.assertEqual(state['execution'], 'invalid_output')
        self.assertEqual(list(state['results']), ['S1'])
        self.assertFalse(state['expand_allowed'])
        self.assertEqual(queue.run(), self.handoff().run())

    def test_checkpoint_restore_deduplicates_and_verifies_batch(self):
        queue = self.handoff()
        self.assertEqual(queue.run(stop_after=1)['execution'], 'interrupted')
        snapshot = json.loads(json.dumps(queue.checkpoint()))
        restored = self.handoff(checkpoint=snapshot)
        self.assertEqual(list(restored.status()['results']), ['S1'])
        self.assertEqual(restored.run(), self.handoff().run())
        self.assertEqual(restored.run(), self.handoff().run())
        with self.assertRaises(ValueError):
            Handoff('other', self.cases, self.gates, checkpoint=snapshot)
        changed = deepcopy(self.cases)
        changed[0]['selection']['roles'][2]['event'] = 'rotina'
        with self.assertRaises(ValueError):
            Handoff('synthetic', changed, self.gates, checkpoint=snapshot)
        snapshot['prefix'][0]['receipt']['automatic'] = True
        with self.assertRaises(ValueError):
            self.handoff(checkpoint=snapshot)

    def test_missing_and_non_boolean_gates_never_authorize_expansion(self):
        for name in self.gates:
            for invalid in (False, None, 'False', 'Unknown', 1):
                with self.subTest(name=name, invalid=invalid):
                    queue = Handoff('synthetic', self.cases, {**self.gates, name: invalid})
                    self.assertFalse(queue.run()['expand_allowed'])
            missing = {key: value for key, value in self.gates.items() if key != name}
            self.assertFalse(Handoff('synthetic', self.cases, missing).run()['expand_allowed'])

    def test_only_approver_records_expansion_and_returns_to_manual(self):
        queue = self.handoff()
        self.assertTrue(queue.run()['expand_allowed'])
        with self.assertRaises(ValueError):
            queue.decide('evaluator', 'expand')
        self.assertIsNone(queue.status()['decision'])
        state = queue.decide('approver', 'expand')
        self.assertEqual(state['decision'], 'expand')
        self.assertFalse(state['automatic'])
        self.assertTrue(all(receipt['review'] for receipt in state['results'].values()))
        self.assertEqual(queue.decide('approver', 'manual')['decision'], 'manual')

    def test_output_belongs_to_the_requested_document(self):
        wrong = evaluate(self.cases[1]['lines'], self.cases[1]['selection'])
        state = self.handoff().run(lambda lines, selection: wrong)
        self.assertEqual(state['execution'], 'invalid_output')
        self.assertEqual(state['results'], {})

    def test_duplicate_ids_and_invalid_selection_rejected(self):
        with self.assertRaises(ValueError):
            Handoff('synthetic', self.cases + [self.cases[0]], self.gates)
        self.cases[0]['selection']['version'] = '0' * 64
        with self.assertRaises(ValueError):
            self.handoff()


if __name__ == '__main__':
    unittest.main()

import unittest
from evaluate import examples, compare, metrics, errors, extract


class Paired(unittest.TestCase):
    def test_reference(self):
        rows = examples()
        a, b, c = [compare(rows, v) for v in 'ABC']
        self.assertEqual([a['correct'], b['correct'], c['correct']], [28, 29, 30])
        self.assertEqual([a['recall'], b['recall']], [[2, 2], [1, 2]])
        self.assertEqual([b['gain'], b['loss']], [['T02', 'T06'], ['T07']])
        self.assertFalse(b['eligible'])
        self.assertTrue(c['eligible'])
        self.assertEqual(compare(rows[::-1], 'C')['correct'], 30)

    def test_missing(self):
        rows = examples()
        rows[0]['C'] = {}
        self.assertEqual(len(errors(rows[0], 'C')), 3)
        self.assertFalse(metrics(rows, 'C')['eligible'])
        self.assertEqual(metrics(rows, 'C')['correct'], 27)
        rows[0]['C'] = dict(rows[0]['gold'], quote=rows[1]['text'])
        self.assertEqual(errors(rows[0], 'C'), ['quote'])
        self.assertIsNone(extract('Anexo ausente', 'B')['urgent'])

    def test_denominator(self):
        rows = examples()
        with self.assertRaises(ValueError):
            metrics(rows + rows[:1], 'A')
        routine = [r for r in rows if not r['gold']['urgent']]
        self.assertEqual(metrics(routine, 'B')['recall'], [0, 0])
        self.assertFalse(metrics(routine, 'B')['eligible'])

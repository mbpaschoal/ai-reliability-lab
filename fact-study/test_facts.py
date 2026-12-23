"""Synthetic counterexamples independent of the scored documents."""
import unittest
from policy import apply,anchor,extract
from score_facts import fact_stats


class TestPolicy(unittest.TestCase):
    def setUp(self):
        self.lines=['Peço acesso ao extrato.', 'Atender hoje.', 'Prazo de 18/06/2026.']
        self.f=extract(dict(request='acesso 1',line1='outro | sem data',
                            line2='prazo | hoje',line3='prazo | 18/06/2026'))

    def test_conflict_and_correction(self):
        self.assertEqual(apply(self.f)['code'],'AR3')
        self.f['events'][2]='correção'
        self.assertEqual(apply(self.f)['code'],'AN3')

    def test_literal_check_cannot_establish_semantics(self):
        self.f['events'][1]='descartado'
        self.assertFalse(anchor(self.lines,self.f))
        self.assertEqual(apply(self.f)['code'],'AN3')

    def test_unusable_and_missing_dates(self):
        for d in ('31/02/2026',None):
            self.f['dates'][2]=d
            self.assertEqual(apply(self.f)['rule'],'uncertain')
            self.assertIn('date3',anchor(self.lines,self.f))

    def test_threshold(self):
        for d,p in [('ontem','U'),('10/06/2026','U'),('amanhã','N')]:
            self.f['dates'][2]=d
            self.f['events'][2]='correção'
            self.assertEqual(apply(self.f)['code'],'A'+p+'3')

    def test_negation_and_routine(self):
        self.f['events']=['outro','descartado','outro']
        self.f['dates'][2]=None
        self.assertEqual(apply(self.f)['code'],'AR2')
        self.f['events'][2]='rotina'
        self.assertEqual(apply(self.f)['code'],'AN3')

    def test_wrong_source(self):
        self.assertIn('request',anchor(self.lines,dict(self.f,request=2)))
        self.assertIn('date1',anchor(['Acesso liberado ontem.']+self.lines[1:],self.f))

    def test_strict_inputs(self):
        for extra in [dict(request=True),dict(events=[]),dict(priority='U')]:
            with self.assertRaises(ValueError):
                apply(dict(self.f,**extra))
        with self.assertRaises(ValueError):
            apply(self.f,'v2')

    def test_error_denominators(self):
        row=dict(facts=dict(self.f,dates=['hoje',None,'amanhã']),issues=['date1'])
        s=fact_stats([dict(self.f,id='sample')],[row])
        self.assertEqual(s['fields']['date']['n'],3)
        self.assertEqual(s['fields']['record']['correct'],0)
        for k in ('omitted','spurious','wrong_value'):
            self.assertEqual(s['dates'][k],1)


if __name__=='__main__':
    unittest.main()

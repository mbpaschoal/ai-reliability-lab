import unittest
from assess import apply,anchor,truth,cases,reference,verify
from resolve import catalog,link,guard,recover,rules
from review import queue


class EvidenceTest(unittest.TestCase):
    def setUp(self):
        self.lines=['Peço acesso ao caderno.','Prazo vigente até hoje.','Data antiga já invalidada: 14/06/2026.']
        self.index=catalog(self.lines)
        self.sel=dict(kind='acesso',request=1,version=self.index['version'],
                      roles=[dict(id=i,event=e) for i,e in enumerate(('outro','prazo','descartado'),1)])

    def test_exact_offsets(self):
        self.assertEqual(rules()['version'],'1.1')
        for n,s in enumerate(self.index['spans'],1):
            self.assertEqual(recover(self.lines,self.index,self.sel['version'],n),self.lines[n-1])
            for d in s['dates']:
                self.assertEqual('\n'.join(self.lines)[d['start']:d['end']],d['value'])

    def test_reject_drift(self):
        with self.assertRaises(ValueError):
            link(list(reversed(self.lines)),self.index,self.sel)
        for wrong in [dict(version='old'),dict(request=True),dict(request=4),dict(roles=self.sel['roles'][:1]*3)]:
            with self.assertRaises(ValueError):
                link(self.lines,self.index,dict(self.sel,**wrong))

    def test_stale_date(self):
        facts=link(self.lines,self.index,self.sel)
        self.assertEqual(apply(facts)['code'],'AU2')
        self.assertFalse(guard(self.lines,facts))
        facts['events']=['outro','descartado','correção']
        self.assertEqual(apply(facts)['code'],'AN3')
        self.assertEqual(guard(self.lines,facts),['active2','cancelled3'])

    def test_known_regression(self):
        subset=[c for c in cases()[24:] if c['id'] in ('M04','M07','M22')]
        self.assertEqual(len(subset),3)
        r=reference(subset)
        self.assertTrue(all(x['mapped'] and x['correct'] and not x['I'] for x in r))
        self.assertEqual(sum(bool(x['B']) for x in r),2)

    def test_calendar(self):
        f=link(self.lines,self.index,self.sel)
        self.assertIn('calendar2',guard([self.lines[0],'Prazo 31/02/2026.',self.lines[2]],f))
        self.assertIn('multiple2',guard([self.lines[0],'Entre ontem e hoje.',self.lines[2]],f))

    def test_semantic_limit_and_handoff(self):
        lines=['Peço uma cópia.','Prazo em 09/06/2026.','Recebimento em 15/06/2026.']
        facts=dict(kind='cópia',request=1,events=['outro','descartado','prazo'],
                   dates=[None,'09/06/2026','15/06/2026'])
        self.assertFalse(guard(lines,facts))
        self.assertEqual(apply(facts)['code'],'CN3')
        docs=[dict(id=str(i),lines=lines) for i in range(24)]
        entries=[dict(id=c['id'],facts=facts,raw='CN3',final='CN3',rule='later',issues=[]) for c in docs]
        report=dict(models=dict(qwen=dict(arms=dict(I=dict(first=entries,codes=[['CN3']]*24)))))
        result=queue(docs,report,'qwen','I')
        self.assertTrue(all(r['status']=='pending_analyst' and not r['automatic'] for r in result.values()))
        with self.assertRaises(ValueError):
            queue(docs[:1]*24,report,'qwen','I')

    def test_incomplete(self):
        with self.assertRaises(ValueError):
            verify([],[],'main','phi')


if __name__=='__main__':
    unittest.main()

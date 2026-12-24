import unittest
from replay import selection,load,ROOT
from alerts import deliver
class AlertTests(unittest.TestCase):
    def setUp(self):
        self.lines=['Solicito acesso ao mapa.','O prazo vigente vence hoje.','O mapa foi emitido ontem.']
        self.sel=selection(self.lines,dict(request=1,kind='acesso',events=['rotina','prazo','outro']))
    def test_secondary(self):
        a=deliver(self.lines,self.sel)
        self.assertEqual((a['alert'],a['before'],a['after'],a['automatic'],a['review']),('U2',None,None,False,True))
    def test_invalid(self):
        for s in [None,{},dict(self.sel,version='old'),dict(self.sel,request=True),dict(self.sel,roles=[])]:
            self.assertEqual(deliver(self.lines,s)['why'],'invalid_input')
    def test_changed(self):
        for text,note in [('O prazo foi prorrogado para amanhã.',None),('Outro prazo vigente é amanhã.','R3'),
                          ('O prazo vigente é 31/02/2026.','R3'),('Novo prazo em 11/06/2026 ou 12/06/2026.','R3')]:
            lines=self.lines[:2]+[text]
            s=selection(lines,dict(request=1,kind='acesso',events=['outro','prazo','outro']))
            self.assertEqual(deliver(lines,s)['alert'],note)
    def test_known(self):
        ids={'M04','M07','M22','N04','N09','N15','N23'}
        seen=set()
        data=load(ROOT/'id-study/results.json')
        for group,folder in [('M','source-study'),('N','id-study')]:
            cases={r['id']:r for r in load(ROOT/folder/'cases.json')}
            for model in data[group]['models'].values():
                for row in model['arms']['I']['first']:
                    if row['id'] in ids:
                        c=cases[row['id']]
                        a=deliver(c['lines'],selection(c['lines'],row['facts']))
                        self.assertEqual(a['alert'],c['gold'][1:])
                        self.assertFalse(a['automatic'])
                        seen.add(row['id'])
        self.assertEqual(seen,ids)

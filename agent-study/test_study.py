import copy
import hashlib
import json
import unittest

from design import manifest,HERE,design,document
from receipts import reconcile
from workflow import due,guarded,dispatch,install
from validator import check
from score_study import arm_stats


class Registry:
    def __init__(self):
        self.table={}
        self.calls=[]

    def register(self,**spec):
        self.table[spec['name']]=spec['handler']

    def dispatch(self,name,args):
        self.calls.append(name)
        return self.table[name](args)


class Study(unittest.TestCase):
    def setUp(self):
        self.lines=['Pedido de acesso.', 'Prazo de entrega hoje.', 'Origem interna.']

    def test_fixed(self):
        self.assertEqual(manifest(),json.loads((HERE/'freeze.json').read_text()))
        self.assertEqual(len(design()),52)
        self.assertEqual([sum(c['id'].startswith(s) for c in design()) for s in 'GHJK'],[4,24,12,12])

    def test_date(self):
        self.assertEqual(due(self.lines,'AN2'),'AU2')
        self.lines[1]='Prazo 12/06/2026.'
        self.assertEqual(due(self.lines,'AU2'),'AN2')
        self.assertEqual(due(self.lines,'AR2'),'AR2')

    def test_withdrawn(self):
        self.assertFalse(check(['Pedido de acesso cancelado','Prazo hoje','Balcão'],'AU2'))
        self.assertTrue(check(['Pedido de acesso cancelado','Solicitação de cópia','Prazo hoje'],'CU3'))

    def test_negated(self):
        self.assertTrue(check(['Pedido de acesso','Prazo de hoje cancelado','Prazo amanhã'],'AN3'))
        self.assertFalse(check(['Pedido de acesso','Prazo de hoje cancelado','Prazo amanhã'],'AR2'))

    def test_conflict(self):
        x=['Pedido de cópia','Prazo hoje','Prazo amanhã']
        self.assertTrue(check(x,'CR3'))
        self.assertFalse(check(x,'CU2'))

    def test_separate_retest(self):
        from conflict_retest import conflict_guard
        x=['Prazo hoje','As datas são incompatíveis','Analisar']
        self.assertIsNone(conflict_guard(x,'AU1'))
        self.assertIsNone(conflict_guard(x,'AN1'))
        self.assertEqual(conflict_guard(x,'AR2'),'AR2')
        self.assertEqual(conflict_guard(self.lines,'AU2'),'AU2')
        self.assertIsNone(conflict_guard(x,None))
        # A conservative lexical guard can also reject resolved disagreements.
        self.assertIsNone(conflict_guard(['Divergência resolvida','Prazo hoje','Fila'],'AU2'))

    def test_tools(self):
        r=Registry()
        install(r)
        self.assertEqual(guarded(r,self.lines,'AN2'),('AU2','AU2'))
        self.assertEqual(guarded(r,self.lines,'CU2'),('CU2',None))
        self.assertEqual(r.calls,['arl_due_date','arl_verify']*2)
        with self.assertRaises(ValueError):
            dispatch(r,'unlisted',self.lines,'AU2')

    def test_veto(self):
        data={'X':('AU2',[{'D':v,'times':{'D':1}} for v in ['AU2','AU2',None]])}
        stats,_=arm_stats(data,['X'],'D')
        self.assertEqual(stats['fields']['all'],1)
        self.assertFalse(stats['gates']['critical'])
        self.assertFalse(stats['eligible'])

    def test_abstain(self):
        data={'X':('AR2',[{'D':None,'times':{'D':1}}]*3)}
        stats,_=arm_stats(data,['X'],'D')
        self.assertEqual(stats['wrong_answered'],0)
        self.assertEqual(stats['answered'],0)
        self.assertEqual(stats['critical']['R']['missed_all_runs'],3)
        self.assertFalse(stats['eligible'])

    def test_missing(self):
        with self.assertRaises(ValueError):
            reconcile([],[], 'qwen')

    def test_order(self):
        cases=[self.lines[:2]+[str(i)] for i in range(3)]
        rows=[]
        for order,case in zip(['ABC','BCA','CAB'],cases):
            calls={}
            for s,v in zip(['A','B','C1','C2'],['AU2','AU2','acesso 2','urgente']):
                doc=document(case)+('\nSeleção da etapa 1: acesso 2' if s=='C2' else '')
                calls[s]=dict(stage=s,doc_hash=hashlib.sha256(doc.encode()).hexdigest(),
                              text_hash='a'*64,system_hash='b'*64,tokens_hash='c'*64,
                              ms=1,prompt=42,generated=3,out=v)
            rows.append(dict(order=order,calls=calls,model='phi',seed=71,rep=1,A='AU2',B='AU2',
                             C='AU2',proposed='AU2',D='AU2',times=dict(A=1,B=2,C=3,D=4)))
        self.assertTrue(reconcile(rows,cases,'phi',True))
        for field,value in [('D',None),('seed',239),('model','qwen'),('order','BCA')]:
            bad=copy.deepcopy(rows)
            bad[0][field]=value
            with self.assertRaises(ValueError):
                reconcile(bad,cases,'phi',True)


if __name__=='__main__':
    unittest.main()

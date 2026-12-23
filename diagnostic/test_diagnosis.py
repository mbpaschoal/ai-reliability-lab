import json
from pathlib import Path
import tempfile
import unittest

import analyze as a
from run import contract,decode,examples,render,engine


class Diagnosis(unittest.TestCase):
    def test_prompt_identity(self):
        for r in examples():
            self.assertEqual(set(r),{'id','lines'})
            for arm in ['generic','structured','4B','v2']:
                text,rules,_=render(None,'qwen',r['lines'],arm)
                self.assertEqual(text,engine.prompt(r['lines'],arm))
                self.assertEqual(rules,engine.policy(arm))

    def test_contrasts(self):
        full=contract('4B')
        self.assertEqual(full[1].replace('# ','').replace('#',''),contract('plain')[1])
        self.assertEqual(contract('words')[:2],contract('free')[:2])
        self.assertNotEqual(contract('words')[2],contract('free')[2])
        for arm in ['spaced','words','free']:
            self.assertEqual(full[1],contract(arm)[1])

    def test_validity(self):
        self.assertEqual(decode('cópia revisão 3','words'),'CR3')
        self.assertEqual(decode('A U 2','spaced'),'AU2')
        for bad in ['A U 3','AU3','acesso normal 4','acesso normal 2.',None,'cópia\nnormal 3']:
            self.assertIsNone(decode(bad,'free'))
        self.assertEqual(a.hits(None,'AR3'),[False]*4)

    def test_partial_duplicate(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'sample'
            row=dict(id='D01',arm='4B',rep=1,model='qwen',seed=71,prompt=1,evaluated=1,
                     generated=4,stop='eos',out='AU2',ms=1,rss_bytes=100)
            for name in ('input','output','tokens','procedure'):
                row[name+'_sha256']='a'*64
            for n in (0,1,2):
                p.write_text((json.dumps(row)+'\n')*n)
                with self.assertRaises(ValueError):
                    a.load(p,'qwen')

    def test_fresh(self):
        j=[v for i,v in a.KEY.items() if i.startswith('J')]
        self.assertEqual(len(j),12)
        self.assertEqual(a.Counter(r['v1'][1]+r['v2'][1] for r in j),dict(UU=3,NN=3,NU=3,RR=3))

    def test_gate_all_seeds(self):
        rows={('D01','4B',t):dict(out='AU2' if t!=3 else 'AN2',ms=10,rss_bytes=1,stop='eos')
              for t in [1,2,3]}
        x,_=a.outcome(rows,['D01'],'4B')
        self.assertEqual(x['fields']['all'],1)
        self.assertFalse(x['gates']['critical'])
        self.assertEqual(x['stable'],0)
        self.assertFalse(x['eligible'])

    def test_change(self):
        for code,success,old in [('CU3',[],[]),('CN3',['D02'],[])]:
            before={'codes':[[code]*3]}
            after={'codes':[['CU3']*3]}
            x=a.transition(['D02'],before,after)[0]
            self.assertEqual(x['success'],success)
            self.assertEqual(x['obsolete'],old)

    def test_invalid_and_partial_credit(self):
        self.assertEqual(a.hits('CU1','CN1'),[True,False,True,False])
        self.assertEqual(a.hits(None,'CN1'),[False]*4)
        self.assertFalse(a.paired([True]*12,[True]*12)['interval_inside_margin'])


if __name__=='__main__':
    unittest.main()

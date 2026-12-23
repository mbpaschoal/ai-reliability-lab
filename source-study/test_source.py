"""Offline checks with invented fixtures, no model installation required."""
import unittest
from layout import STAGES,check,unpack,mismatches,schedule
from analyze import apply,anchor,extract


class SourceTest(unittest.TestCase):
    def setUp(self):
        self.lines=['Acesso ao índice.', 'O prazo de hoje foi cancelado.', 'Aguardar.']
        self.values=['acesso 1','outro | sem data','descartado | hoje','outro | sem data']

    def fixture(self,first):
        return {k:v+' | "'+q+'"' for k,v,q in zip(STAGES,self.values,[first,*self.lines])}

    def test_balanced(self):
        order=list(schedule(24,False))
        self.assertEqual(len(set(order)),288)
        for pos in range(4):
            arms=[a for s,i,a in order[pos:96:4]]
            self.assertEqual([arms.count(a) for a in ('00','01','10','11')],[6]*4)

    def test_exact(self):
        ans,q=unpack(self.fixture(self.lines[0]),True)
        f=extract(ans)
        self.assertFalse(mismatches(f,self.lines,q))
        self.assertEqual(apply(f)['code'],'AR2')

    def test_not_semantic_support(self):
        self.values[2]='prazo | hoje'
        ans,q=unpack(self.fixture(self.lines[0]),True)
        f=extract(ans)
        self.assertFalse(anchor(self.lines,f) or mismatches(f,self.lines,q))
        self.assertEqual(apply(f)['code'],'AU2')

    def test_wrong_line_or_partial(self):
        for other in (self.lines[2],self.lines[0][:-1],self.lines[0].lower()):
            ans,q=unpack(self.fixture(other),True)
            self.assertEqual(mismatches(extract(ans),self.lines,q),['request'])

    def test_limit(self):
        for n in [77,78]:
            self.assertEqual(len(unpack(self.fixture('á'*n),True)[1]['request']),n)
        for q in ['','á'*79,'a\nb','a"b']:
            with self.assertRaises(ValueError):
                unpack(self.fixture(q),True)

    def test_missing_source(self):
        answers=dict(zip(STAGES,self.values))
        self.assertEqual(unpack(answers,False),(answers,{}))
        with self.assertRaises(ValueError):
            unpack(answers,True)


if __name__=='__main__':
    unittest.main()

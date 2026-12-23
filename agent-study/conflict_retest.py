"""Post-study veto for explicit unresolved disagreement. Previously opened H only."""
import json
from pathlib import Path
import re
import unicodedata

HERE=Path(__file__).resolve().parent


def conflict_guard(lines,code):
    """A disagreement signal can withhold an output. It never invents a label."""
    s=unicodedata.normalize('NFKD',' '.join(lines).casefold())
    s=''.join(c for c in s if not unicodedata.combining(c))
    if code and code[1]!='R' and re.search(
        r'\b(?:incompativel|incompativeis|conflitantes?|contraditori[ao]s?|'
        r'divergencia|em conflito|prazos? concorrentes?|sem consenso)\b',s):
        return None
    return code


def replay(data,docs):
    report={}
    for m,r in data.items():
        h=r['H']
        assert len(h['ids'])==24 and len(h['arms']['D']['codes'])==24
        changed=[]
        for i,codes in zip(h['ids'],h['arms']['D']['codes']):
            assert i.startswith('H') and len(codes)==3
            for n,code in enumerate(codes,1):
                new=conflict_guard(docs[i],code)
                if code!=new:
                    changed.append([i,n,code,new])
        report[m]=changed
    return report


if __name__=='__main__':
    docs={r['id']:r['lines'] for r in json.loads((HERE.parent/'benchmark/cases.json').read_text())
          if r['id'].startswith('H')}
    runs=json.loads((HERE/'results.json').read_text())
    print(json.dumps(replay({m:{'H':r['H']} for m,r in runs.items()},docs),indent=2))

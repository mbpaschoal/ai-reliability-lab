"""Stage only the new documents and the unchanged v3.0 ID extraction path."""
import sys,json,hashlib
from pathlib import Path
here=Path(__file__).resolve().parent
def prepare(root):
    rows=json.loads((here/'cases.json').read_text())
    assert len(rows)==24 and len({r['id'] for r in rows})==24
    payload=json.dumps([r['lines'] for r in rows]).encode()
    (root/'main.json').write_bytes(payload)
    for name in ('runner.py','scheme.py'):
        text=(here.parent/'id-study'/name).read_text()
        if name=='runner.py':
            text=text.replace("mode=='probe' else 48","mode=='probe' else 24")
        else:
            text=text.replace('(48 if j==0 else 24)','24').replace("('BI' if (pos+j)%2==0 else 'IB')","'I'")
        (root/name).write_text(text)
        print(name,hashlib.sha256(text.encode()).hexdigest())
    print('payload',hashlib.sha256(payload).hexdigest())
if __name__=='__main__':
    root=Path(sys.argv[1]).resolve()
    if root.parent!=Path('/private/tmp') or root.name!='arl31' or (root/'main.json').exists():
        raise SystemExit('requires a fresh disposable stage')
    prepare(root)

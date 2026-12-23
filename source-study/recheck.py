"""Post hoc source diagnostics on fixed first-pass outputs. No new inference."""
import json
from analyze import HERE,cases,truth,apply,anchor


def diagnose(data):
    ref=cases()
    raw=[c['id'] for c in ref if apply(truth(c))['code']!=c['gold']]
    flags={c['id']:anchor(c['lines'],truth(c)) for c in ref if anchor(c['lines'],truth(c))}
    output={}
    for m,model in data['models'].items():
        output[m]={}
        for arm in ('01','11'):
            numbered=wrong_line=exact=answers=ok=0
            for c,r in zip(ref,model['arms'][arm]['first']):
                matched=True
                for k,q in r['quotes'].items():
                    n=r['facts']['request'] if k=='request' else int(k[-1])
                    target=c['lines'][n-1]
                    if q==target:
                        exact+=1
                    elif q==f'{n}. {target}':
                        numbered+=1
                    else:
                        matched=False
                        wrong_line+=int(q in c['lines'])
                if matched and r['common']:
                    answers+=1
                    ok+=int(r['common']==c['gold'])
            output[m][arm]=dict(exact=exact,correct_number_prefix=numbered,other_line=wrong_line,
                                answers_with_prefix_allowed=answers,correct_with_prefix_allowed=ok)
    return dict(reference_rule_errors=raw,reference_source_veto=flags,first_pass=output)


if __name__=='__main__':
    print(json.dumps(diagnose(json.loads((HERE/'results.json').read_text())),indent=2))

"""Simulated handoff after receipt verification. Never send a document or release a decision."""
from scheme import MODELS
from resolve import catalog,recover,require


def queue(cases,study,model,arm):
    require(model in MODELS and arm in ('B','I'))
    batch=study['models'][model]['arms'][arm]
    require(len(cases)==len(batch['first'])==len(batch['codes'])==24)
    records={}
    for c,r,codes in zip(cases,batch['first'],batch['codes']):
        key=c['id']
        require(r['id']==key and key not in records and codes and codes[0]==r['final'])
        lines=c['lines']
        index=catalog(lines)
        request=r['facts']['request']
        selected=recover(lines,index,index['version'],request)
        code=r['final']
        reasons=list(r['issues'])
        if code is None and not reasons:
            reasons.append('no_source')
        if len(set(codes))>1:
            reasons.append('unstable')
        if code and code[1] in 'UR':
            reasons.append('sensitive')
        # This queue cannot use a reference answer to decide routing.
        records[key]=dict(document=index['version'],request_id=request,request=selected,
                          proposal=code,originals=lines,rule=r['rule'],reasons=reasons,
                          evidence_id=int(code[2]) if code else None,
                          status='pending_analyst',automatic=False)
    return records

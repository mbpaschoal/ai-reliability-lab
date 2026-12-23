"""Frozen synthetic rules v1. No access to IDs, labels or other documents."""
import re


def extract(text, version):
    if version not in ('A', 'B', 'C'):
        raise ValueError('version')
    if not isinstance(text, str) or not 0 < len(text) <= 500:
        raise ValueError('source')
    request, _, quote = text.partition('. ')
    match = re.match(r'Solicito (bloqueio|entrega|revisão)\b', request)
    if not match or not quote.strip():
        return dict(action=None, quote=None, urgent=None)
    phrase = quote.lower()
    keyword = bool(re.search(r'\b(urgente|imediat[oa])\b', phrase))
    deadline = 'hoje' in phrase
    if version == 'A':
        urgent = keyword or deadline
    else:
        urgent = ('não' not in phrase and 'sem ' not in phrase and keyword)
        if version == 'C':
            urgent = urgent or deadline
    return dict(action=match[1], quote=quote, urgent=urgent)

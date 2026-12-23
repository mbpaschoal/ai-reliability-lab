"""Prepare only the disposable adapter. Use the same token limit in all cells."""
def adapt(source):
    for old,new in [('n_predict=32','n_predict=128'),('<=32 and re.fullmatch','<=128 and re.fullmatch'),
                    ('max_tokens=32','max_tokens=128')]:
        if source.count(old)!=1:
            raise ValueError('adapter drift')
        source=source.replace(old,new)
    return source

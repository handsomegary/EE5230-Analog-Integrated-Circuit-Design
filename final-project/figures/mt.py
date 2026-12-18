import re
def read(fn):
    L = open(fn).read().split('\n')
    i = [k for k,l in enumerate(L) if l.startswith('.TITLE')][0] + 1
    toks = ' '.join(L[i:]).split()
    # names until first numeric token
    def isnum(s):
        try: float(s); return True
        except: return s == 'failed'
    n = next(k for k,t in enumerate(toks) if isnum(t))
    names = toks[:n]; vals = toks[n:]
    rows = []
    for r in range(0, len(vals) - len(names) + 1, len(names)):
        rows.append({a: (float('nan') if b == 'failed' else float(b)) for a,b in zip(names, vals[r:r+len(names)])})
    return rows

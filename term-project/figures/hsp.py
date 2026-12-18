import re, numpy as np
def read_post2(path):
    """Parse HSPICE ascii (post=2) .tr#/.ac#/.sw# file -> (names, [dict per sweep table]).
    AC: plain node voltages (type 1) are complex; vdb/vp/vm outputs are real."""
    raw = open(path, errors='replace').read()
    end = raw.find('$&%#')
    lines = raw[:end].split('\n')
    flat = ''.join(l.rstrip('\r').ljust(80) for l in lines[3:])
    toks = flat.split()
    i = 0; types = []
    while i < len(toks) and re.fullmatch(r'\d+', toks[i]):
        types.append(int(toks[i])); i += 1
    names = toks[i:]
    assert len(names) == len(types), (path, types, names)
    body = raw[end+4:]
    vals = np.array([float(x) for x in re.findall(r'[-0-9]\.\d{7}E[+-]\d\d', body)])
    isac = path.lower().rsplit('.', 1)[-1].startswith('ac')
    width = [1] + [(2 if (isac and t == 1) else 1) for t in types[1:]]
    ncol = sum(width)
    names = [re.sub(r'^v\((.*)$', r'\1', n.lower()) for n in names]
    tables = []
    k = 0
    stops = np.where(vals >= 1e30)[0]
    start = 0
    for s in stops:
        seg = vals[start:s]; start = s + 1
        assert len(seg) % ncol == 0, (path, len(seg), ncol)
        t = seg.reshape(-1, ncol)
        d = {}; c = 0
        for n, w in zip(names, width):
            d[n] = t[:, c] if w == 1 else t[:, c] + 1j*t[:, c+1]
            c += w
        tables.append(d)
    return names, tables

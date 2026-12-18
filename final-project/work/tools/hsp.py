"""Minimal reader for HSPICE ASCII (post=2) .tr0/.ac0/.sw0 files (no inner sweep)."""
import re, numpy as np
def read(fn):
    txt = open(fn).read().split('\n')
    i = 0; head = []
    while '$&%#' not in txt[i]:
        head.append(txt[i]); i += 1
    head.append(txt[i]); i += 1
    l0 = head[0]
    nauto, nprobe, nsweep = int(l0[0:4]), int(l0[4:8]), int(l0[8:12])
    hs = ''.join(l.ljust(80) for l in head[3:])
    hs = hs[:hs.index('$&%#')]
    toks = hs.split()
    nvar = nauto + nprobe
    assert nsweep == 0
    names = toks[nvar:2 * nvar]
    body = ''.join(txt[i:])
    m = re.match(r'[-0-9]\.?\d+E[+-]\d\d', body)
    w = len(m.group(0))
    vals = np.array([float(body[j:j + w]) for j in range(0, len(body) - w + 1, w)])
    end = np.where(vals > 0.9e30)[0][0]
    arr = vals[:end].reshape(-1, nvar)
    def nm(n):
        n = n.lower()
        if n.startswith('v('): return n[2:]
        if n.startswith('i('): return 'i_' + n[2:]
        return n
    return {nm(n): arr[:, k] for k, n in enumerate(names)}

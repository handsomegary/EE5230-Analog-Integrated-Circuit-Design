import sys, os, re, json, glob
def read_meas(path):
    t = open(path).read().split('\n')[2:]
    toks = ' '.join(t).split()
    k = toks.index('alter#'); hdr = toks[:k+1]; data = toks[k+1:]
    rows = [dict(zip(hdr, data[i:i+len(hdr)])) for i in range(0, len(data), len(hdr))]
    return rows
if __name__ == '__main__':
    d = sys.argv[1]
    allm = {}
    for p in sorted(glob.glob(os.path.join(d, '*.m[ats][0-9]'))):
        name = os.path.basename(p)
        rows = read_meas(p)
        allm[name] = rows
        for r in rows:
            print(name, ' '.join(f'{k}={v}' for k,v in r.items() if k not in ('temper','alter#')))
    json.dump(allm, open(os.path.join(d,'meas.json'),'w'), indent=1)

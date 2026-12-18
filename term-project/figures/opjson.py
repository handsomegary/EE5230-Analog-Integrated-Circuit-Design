# extract operating point (node voltages, MOS table, resistor currents, supply current) from a .lis
import sys, re, json
def val(s):
    mult = {'': 1, 'm': 1e-3, 'u': 1e-6, 'n': 1e-9, 'p': 1e-12, 'f': 1e-15, 'k': 1e3, 'x': 1e6, 'a': 1e-18}
    m = re.match(r'(-?[\d\.]+(?:[eE][-+]?\d+)?)([a-z]?)', s)
    return float(m.group(1))*mult.get(m.group(2), 1)
txt = open(sys.argv[1], errors='replace').read()
i = txt.find('operating point information'); j = txt.find('**** voltage sources', i)
nodes = {n: float(v) for n, v in re.findall(r'\d:(\w+)\s*=\s*(-?[\d\.]+e[-+]\d+)', txt[i:j])}
def table(start, stop):
    a = txt.find(start, i); b = txt.find(stop, a+10)
    rows = {}; cur = None
    for line in txt[a:b].splitlines():
        t = line.split()
        if not t: continue
        if t[0] == 'element':
            cur = [x.split(':', 1)[1] for x in t[1:]]
            for c in cur: rows.setdefault(c, {})
        elif cur and len(t) >= len(cur)+1 and t[0] not in ('subckt', 'model'):
            key = ' '.join(t[:len(t)-len(cur)])
            for c, v in zip(cur, t[-len(cur):]):
                try: rows[c][key] = val(v)
                except Exception: rows[c][key] = v
    return rows
out = {'nodes': nodes, 'vsrc': table('**** voltage sources', 'total voltage source'), 'res': table('**** resistors', '**** mosfets'),
       'mos': table('**** mosfets', '******')}
json.dump(out, open(sys.argv[2], 'w'), indent=1)
print(len(nodes), 'nodes', len(out['mos']), 'mos', len(out['res']), 'res'); print(out['vsrc']); print(out['mos']['m1'])

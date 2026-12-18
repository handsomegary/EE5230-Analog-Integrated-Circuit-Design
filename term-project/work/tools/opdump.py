import sys, re
# parse hspice .lis operating point: node voltages and mosfet tables
p = sys.argv[1]
txt = open(p, errors='replace').read()
# first operating point block only
i = txt.find('operating point information')
j = txt.find('**** mosfets', i)
k = txt.find('*****', j+20) if j>0 else -1
blk = txt[i:j]
nodes = re.findall(r'\+?0:([\w\.]+)\s*=\s*([-\d\.eE+]+[a-z]?)', blk)
def val(s):
    m = re.match(r'([-\d\.eE+]+)([a-z]?)', s)
    mult = {'':1,'m':1e-3,'u':1e-6,'n':1e-9,'p':1e-12,'f':1e-15,'k':1e3,'x':1e6,'a':1e-18}
    return float(m.group(1))*mult.get(m.group(2),1)
print('NODES: ' + '  '.join(f'{n}={val(v):.4f}' for n,v in nodes))
m2 = re.search(r'total voltage source power dissipation=\s*(\S+)', txt)
if m2: print('power', m2.group(1))
for mm in re.finditer(r'^\s*(\d+:\w+|\w+)\s+0:vdd\s+0:(\S+)\s+(-?\S+)\s+(-?\S+)', txt, re.M): pass
mos = txt[j:]
end = mos.find('******', 10)
rows = {}
order = []
want = ['element','region','id','ibs','ibd','vgs','vds','vbs','vth','vdsat','vod','gm','gds','gmb','cgtot','cgs','cgd']
cur = None
for line in mos.splitlines():
    t = line.split()
    if not t: continue
    key = t[0]
    if key == 'element':
        cur = [x.split(':',1)[1] if ':' in x else x for x in t[1:]]
        cur = [c for c in cur]
        for c in cur:
            if c not in rows: rows[c] = {}; order.append(c)
    elif cur and key in want and len(t)-1 == len(cur):
        for c, v in zip(cur, t[1:]):
            rows[c][key] = v
    elif key.startswith('***') and order: break
def f(v):
    try: return val(v)
    except: return float('nan')
print(f"{'dev':10s}{'reg':>8s}{'id(uA)':>10s}{'vgs':>8s}{'vds':>8s}{'vbs':>7s}{'vth':>7s}{'vdsat':>7s}{'gm(uS)':>9s}{'gds(uS)':>9s}{'gm/id':>7s}{'gm/gds':>7s}{'cgg(fF)':>8s}")
for c in order:
    r = rows[c]
    if 'id' not in r: continue
    idv=f(r['id']); gm=f(r.get('gm','0')); gds=f(r.get('gds','0'))
    print(f"{c:10s}{r.get('region','')[:7]:>8s}{idv*1e6:10.3f}{f(r['vgs']):8.3f}{f(r['vds']):8.3f}{f(r['vbs']):7.2f}{f(r['vth']):7.3f}{f(r['vdsat']):7.3f}{gm*1e6:9.2f}{gds*1e6:9.3f}{(gm/abs(idv) if idv else 0):7.1f}{(gm/gds if gds else 0):7.0f}{f(r.get('cgtot','0'))*1e15:8.0f}")

import sys, subprocess, os, itertools, re, json
# usage: sweep.py tb.sp "name=v1,v2;name2=v1,v2" [extra fixed "a=1;b=2"]
# builds tb_sw.sp from tb.sp adding .data sweep on .ac/.tran/.dc line (appends "sweep data=d")
tb = sys.argv[1]; spec = sys.argv[2]
names=[]; vals=[]
for part in spec.split(';'):
    n, v = part.split('='); names.append(n.strip()); vals.append(v.split(','))
combos = list(itertools.product(*vals))
src = open(tb).read().splitlines()
out=[]
for ln in src:
    l = ln.strip().lower()
    if (l.startswith('.ac ') or l.startswith('.tran ') or l.startswith('.dc ')) and 'sweep' not in l:
        ln = ln + ' sweep data=dsw'
    if l == '.end':
        out.append('.data dsw ' + ' '.join(names))
        for c in combos: out.append('+ ' + ' '.join(c))
        out.append('.enddata')
    out.append(ln)
base = os.path.splitext(os.path.basename(tb))[0] + '_sw'
open(base + '.sp','w').write('\n'.join(out)+'\n')
env = dict(os.environ); env['installdir'] = r'C:\synopsys\Hspice_S-2021.09'
os.makedirs('out', exist_ok=True)
for _e in ('ma0','mt0','ms0','lis'):
    if os.path.exists(f'out/{base}.{_e}'): os.remove(f'out/{base}.{_e}')
with open(f'out/{base}.console.txt','w') as f:
    subprocess.run([r'C:/synopsys/Hspice_S-2021.09/WIN64/hspice.exe','-i',base+'.sp','-o',f'out/{base}'], stdout=f, stderr=subprocess.STDOUT, env=env)
lis = open(f'out/{base}.lis', errors='replace').read()
errs = re.findall(r'\*\*error\*\*.*', lis)
if errs: print('ERRORS:', errs[:3])
for ext in ('ma0','mt0','ms0'):
    p = f'out/{base}.{ext}'
    if not os.path.exists(p): continue
    t = open(p).read().split('\n')
    # header lines until 'alter#'
    toks = ' '.join(t[2:]).split()
    k = toks.index('alter#')
    hdr = toks[:k+1]; data = toks[k+1:]
    rows = [data[i:i+len(hdr)] for i in range(0, len(data), len(hdr))]
    keep = [h for h in hdr if h not in ('temper','alter#')]
    print(' '.join(f'{h[:11]:>11s}' for h in keep))
    for r in rows:
        d = dict(zip(hdr, r))
        def fm(x):
            try: return f'{float(x):11.4g}'
            except: return f'{x[:11]:>11s}'
        print(' '.join(fm(d[h]) for h in keep))

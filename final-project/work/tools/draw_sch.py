import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sch import Sch
out = sys.argv[1]; ext = sys.argv[2] if len(sys.argv) > 2 else 'svg'

# ================= Fig: top-level sampler =================
s = Sch(10.5, 5.6, (0, 21), (0, 11.2))
ysig = 3.2
# Vin terminal
s.term(1.0, ysig, r'$V_{in}$', 'l')
# S1 transmission gate: NMOS (gate up) + PMOS (gate down) in parallel
x1 = 3.4
s.wire((1.09, ysig), (x1 - 1.1, ysig))
s.wire((x1 - 1.1, ysig + 0.0), (x1 - 1.1, ysig + 0.55), (x1 - 0.75, ysig + 0.55))
s.wire((x1 - 1.1, ysig), (x1 - 1.1, ysig - 0.55), (x1 - 0.75, ysig - 0.55))
s.dot(x1 - 1.1, ysig)
s.mosh(x1, ysig + 0.55, 'n', up=True, gate='ckd', label='MS1N', size='10/0.35')
s.mosh(x1, ysig - 0.55, 'p', up=False, gate='ckdb', label='MS1P', size='30/0.35')
s.wire((x1 + 0.75, ysig + 0.55), (x1 + 1.1, ysig + 0.55), (x1 + 1.1, ysig - 0.55), (x1 + 0.75, ysig - 0.55))
s.dot(x1 + 1.1, ysig)
s.text(x1, ysig - 2.55, r'$S_1$ (TG)', fs=11)
# node Y
xy = 6.2
s.wire((x1 + 1.1, ysig), (7.4, ysig))
s.dot(xy, ysig); s.text(xy + 0.3, ysig - 0.4, 'Y', fs=11, weight='bold')
# CH
c = s.cap(8.0, ysig, True, label=r'$C_H$', val='1 pF')
# node X
xx = 10.2
s.wire(c['b'], (12.0, ysig))
s.dot(xx, ysig); s.text(xx - 0.3, ysig + 0.38, 'X', fs=11, weight='bold')
# dummy MS2D on X: source = drain = X, hanging below X
xd = xx
s.wire((xd, ysig), (xd, ysig - 0.7))
d = s.mosh(xd, ysig - 1.45, 'n', up=False, gate='ckb', label='MS2D', size='1/0.35')
s.wire((xd - 0.75, ysig - 1.45), (xd - 0.75, ysig - 0.7), (xd + 0.75, ysig - 0.7), (xd + 0.75, ysig - 1.45))
s.dot(xd, ysig - 0.7)
# op amp
o = s.opamp(14.2, ysig - 0.6, s=1.2, label='OP')
s.wire((12.0, ysig), o['inn'])
s.wire(o['inp'], (12.5, o['inp'][1]))
s.term(12.4, o['inp'][1], r'$V_{CM}$', 'l', fs=10)
xo = 17.0
s.wire(o['out'], (xo + 1.4, o['out'][1]))
s.term(xo + 1.5, o['out'][1], r'$V_{out}$', 'r')
s.dot(xo, o['out'][1])
# CL
s.dot(xo + 0.8, o['out'][1])
cl = s.cap(xo + 0.8, o['out'][1] - 0.9, False, label=r'$C_L$', val='1 pF')
s.wire((xo + 0.8, o['out'][1]), cl['a']); s.gnd(*cl['b'])
# S2: NMOS between X and Vout
y2 = 5.6
m2 = s.mosh(14.0, y2, 'n', up=True, gate='ck', label='MS2', size='2/0.35')
s.wire((xx, ysig), (xx, y2), m2['a']); s.wire(m2['b'], (xo, y2), (xo, o['out'][1]))
s.dot(xo, y2)
s.text(14.0, y2 - 0.45, r'$S_2$', fs=11)
# S3: TG between Y and Vout
y3 = 8.6; x3 = 11.6
s.wire((xy, ysig), (xy, y3), (x3 - 1.1, y3))
s.wire((x3 - 1.1, y3), (x3 - 1.1, y3 + 0.55), (x3 - 0.75, y3 + 0.55))
s.wire((x3 - 1.1, y3), (x3 - 1.1, y3 - 0.55), (x3 - 0.75, y3 - 0.55))
s.dot(x3 - 1.1, y3)
s.mosh(x3, y3 + 0.55, 'n', up=True, gate='ckdb', label='MS3N', size='4/0.35')
s.mosh(x3, y3 - 0.55, 'p', up=False, gate='ckd', label='MS3P', size='12/0.35')
s.wire((x3 + 0.75, y3 + 0.55), (x3 + 1.1, y3 + 0.55), (x3 + 1.1, y3 - 0.55), (x3 + 0.75, y3 - 0.55))
s.dot(x3 + 1.1, y3)
s.wire((x3 + 1.1, y3), (xo, y3), (xo, y2))
s.text(x3 + 2.5, y3 + 0.4, r'$S_3$ (TG)', fs=11)
s.text(0.4, 10.75, 'W/L in µm.  NMOS bulk = 0 V, PMOS bulk = VDD = 3.3 V.', ha='left', fs=8.5)
s.text(0.4, 10.25, '$V_{CM}$ = 1.65 V.  Clocks ck / ckb / ckd / ckdb: see Fig. 2.', ha='left', fs=8.5)
s.save(os.path.join(out, 'sch_top.' + ext))

# ================= Fig: clock generator =================
s = Sch(10.5, 2.9, (0, 21), (0, 5.8))
y = 3.6
s.term(1.0, y, 'CK$_{in}$\n1 MHz', 'l', fs=9)
xs = [2.6, 5.0, 9.0, 11.6, 15.4]
names = ['I1', 'I2', 'I3', 'I4', 'I5']
sizes = ['N 1/0.35\nP 3/0.35', 'N 2/0.35\nP 6/0.35', 'N 1/2\nP 3/2 (slow)', 'N 2/0.35\nP 6/0.35', 'N 2/0.35\nP 6/0.35']
prev = (1.09, y)
outs = []
for x, n, z in zip(xs, names, sizes):
    i = s.inv(x, y, label=n, size=z)
    s.wire(prev, i['i']); prev = i['o']; outs.append(i['o'])
s.wire(prev, (18.6, y))
# taps
def tap(x, name, to):
    s.dot(x, y); s.wire((x, y), (x, y + 1.0)); s.circ(x, y + 1.0, 0.09)
    s.text(x, y + 1.35, name, fs=10, color='#0033aa', style='italic')
    s.text(x, y + 1.85, to, fs=8.5)
tap(6.9, 'ck', r'gate of MS2 ($S_2$)')
tap(13.3, 'ckd', r'MS1N, MS3P')
s.circ(18.6, y, 0.09); s.text(18.85, y, 'ckdb', ha='left', fs=10, color='#0033aa', style='italic')
s.text(18.6, y + 0.55, 'MS1P, MS3N', fs=8.5)
s.text(3.8, y + 0.3, 'c1', fs=8, color='#0033aa', style='italic'); s.text(10.3, y + 0.3, 'd1', fs=8, color='#0033aa', style='italic')
# I6 branch for ckb
yb = 1.2
s.wire((7.6, y), (7.6, yb), (9.0 - 0.45, yb)); s.dot(7.6, y)
i6 = s.inv(9.0, yb, label='I6', size=None)
s.text(9.0, yb - 0.8, 'N 1/0.35, P 3/0.35', fs=9.5)
s.wire(i6['o'], (11.0, yb)); s.circ(11.0, yb, 0.09)
s.text(11.25, yb, 'ckb', ha='left', fs=10, color='#0033aa', style='italic'); s.text(12.3, yb, '→ gate of dummy MS2D', ha='left', fs=8.5)
s.save(os.path.join(out, 'sch_clk.' + ext))

# ================= Fig: op amp =================
s = Sch(9.5, 5.6, (0, 19), (0, 11.2))
yv = 10.0; yg = 0.9
s.wire((1.5, yv), (16.6, yv)); s.text(16.8, yv, 'VDD = 3.3 V', ha='left', fs=9)
s.wire((1.5, yg), (16.6, yg)); s.text(16.8, yg, 'VSS = 0 V', ha='left', fs=9)
# bias branch
mb = s.mos(3.0, 8.6, 'p', mirror=True, label='MB1', size='10/1, m=1', lab_side='l')
s.wire(mb['s'], (3.0, yv))
s.wire(mb['d'], (3.0, 6.0))
rb = s.res(3.0, 5.0, False, label='RB', val='112 kΩ', L=2.0)
s.wire(rb['b'], (3.0, yg))
# diode connection: gate (at right since mirror) to drain
s.wire(mb['g'], (4.0, 7.3), (3.0, 7.3)); s.dot(3.0, 7.3); s.dot(4.0, 8.6)
s.text(2.75, 6.9, 'nb', ha='right', fs=8.5, color='#0033aa', style='italic')
s.text(3.2, 6.45, '20.04 µA ↓', ha='left', fs=8)
# tail M5
m5 = s.mos(8.0, 8.6, 'p', mirror=False, label='M5', size='10/1, m=5')
s.wire(m5['s'], (8.0, yv))
s.wire((4.0, 8.6), m5['g'])
# input pair
m1 = s.mos(6.4, 5.8, 'p', mirror=False, label='M1', size='20/0.5', lab_side='r')
m2 = s.mos(9.6, 5.8, 'p', mirror=True, label='M2', size='20/0.5', lab_side='l')
ytail = 7.2
s.wire(m5['d'], (8.0, ytail)); s.wire((6.4, ytail), (9.6, ytail)); s.dot(8.0, ytail)
s.wire(m1['s'], (6.4, ytail)); s.wire(m2['s'], (9.6, ytail))
s.text(8.25, ytail + 0.28, 'tail', ha='left', fs=8.5, color='#0033aa', style='italic')
s.term(m1['g'][0] - 0.3, 5.8, r'inn', 'l', fs=10); s.wire((m1['g'][0] - 0.21, 5.8), m1['g'])
s.term(m2['g'][0] + 0.3, 5.8, r'inp', 'r', fs=10); s.wire((m2['g'][0] + 0.21, 5.8), m2['g'])
# mirror
m3 = s.mos(6.4, 2.6, 'n', mirror=True, label='M3', size='10/1', lab_side='l')
m4 = s.mos(9.6, 2.6, 'n', mirror=False, label='M4', size='10/1', lab_side='r')
s.wire(m1['d'], m3['d']); s.wire(m2['d'], m4['d'])
s.wire(m3['s'], (6.4, yg)); s.wire(m4['s'], (9.6, yg))
s.wire(m3['g'], m4['g'])
s.wire((7.4, 2.6), (7.4, 3.9), (6.4, 3.9)); s.dot(6.4, 3.9); s.dot(7.4, 2.6)
s.text(6.15, 4.2, 'n1', ha='right', fs=8.5, color='#0033aa', style='italic')
s.text(9.85, 4.2, 'n2', ha='left', fs=8.5, color='#0033aa', style='italic')
# second stage
X2 = 15.0
m6 = s.mos(X2, 2.6, 'n', mirror=False, label='M6', size='10/1, m=6')
m7 = s.mos(X2, 8.6, 'p', mirror=False, label='M7', size='10/1, m=15')
s.wire(m7['s'], (X2, yv)); s.wire(m6['s'], (X2, yg))
s.wire(m7['d'], m6['d'])
s.wire((7.0, 8.6), (7.0, 9.4), (X2 - 1.0, 9.4), (X2 - 1.0, 8.6)); s.dot(7.0, 8.6)
yn2 = 3.9; xj = 11.2; yc = 4.9
s.dot(9.6, yn2); s.wire((9.6, yn2), (xj, yn2)); s.dot(xj, yn2)
s.wire((X2 - 1.0, 2.6), (X2 - 2.0, 2.6), (X2 - 2.0, yn2), (xj, yn2))
rz = s.res(12.3, yc, True, label='RZ', val='1 kΩ', L=1.2)
cc = s.cap(13.8, yc, True, label='CC', val='1.5 pF', lab_dy=0.6)
s.wire((xj, yn2), (xj, yc), rz['a']); s.wire(rz['b'], cc['a']); s.wire(cc['b'], (X2, yc)); s.dot(X2, yc)
s.text(13.05, yc - 0.3, 'nz', fs=8, color='#0033aa', style='italic')
s.wire((X2, 6.2), (X2 + 1.4, 6.2)); s.dot(X2, 6.2); s.term(X2 + 1.5, 6.2, 'out', 'r', fs=10)
s.text(8.3, 8.0, '99.48 µA', ha='left', fs=8); s.text(X2 + 0.25, 7.3, '302.72 µA', ha='left', fs=8)
s.text(1.5, 10.75, 'W/L in µm (P_33 / N_33).  Bulk: NMOS = VSS, PMOS = VDD, except M1/M2 (bulk = tail, separate n-well).', ha='left', fs=8.5)
s.save(os.path.join(out, 'sch_opamp.' + ext))

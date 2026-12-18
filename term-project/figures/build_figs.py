# report figures from HSPICE ascii waveforms (white background, data line width 3)
import os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.getcwd())
import sys, json, re, math
import hsp, numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import EngFormatter

OUT = 'data/'
M = json.load(open(OUT + 'meas.json'))
def m(f, k): return float(M[f][0][k])
C1, C2, C3, C4 = '#257de0', '#f47230', '#00b894', '#6a4ce2'
INK, MUTED, GRID = '#1a1a1a', '#555555', '#d9d9d9'
LW = 3
plt.rcParams.update({'font.family': 'Arial', 'font.size': 13, 'axes.labelsize': 14, 'axes.titlesize': 14,
    'axes.edgecolor': INK, 'axes.labelcolor': INK, 'xtick.color': INK, 'ytick.color': INK,
    'axes.linewidth': 1.0, 'figure.facecolor': 'white', 'axes.facecolor': 'white', 'savefig.facecolor': 'white',
    'axes.grid': True, 'grid.color': GRID, 'grid.linewidth': 0.8, 'legend.frameon': True, 'legend.framealpha': 1.0,
    'legend.edgecolor': '#bbbbbb', 'legend.fontsize': 12, 'axes.spines.top': False, 'axes.spines.right': False})
def rd(f): return hsp.read_post2(OUT + f)[1]
def save(fig, name):
    fig.savefig('fig/' + name + '.png', dpi=200); plt.close(fig); print('wrote', name)
def fx(ax): ax.set_xscale('log'); ax.xaxis.set_major_formatter(EngFormatter(unit='Hz', sep=''))
def note(ax, x, y, s, **kw):
    ax.annotate(s, (x, y), color=INK, fontsize=12, bbox=dict(boxstyle='round,pad=0.3', fc='white', ec='#bbbbbb'), **kw)
def db(z): return 20*np.log10(np.abs(z))

# ---------- 1_ac ----------
d = rd('1_ac.ac0')[0]; f = d['hertz']; g = d['vdb(vop,von']; ph = np.degrees(np.unwrap(np.radians(d['vp(vop,von'])))
fu = m('1_ac.ma0', 'unity_frequency'); pm = m('1_ac.ma0', 'phase_margin'); a0 = m('1_ac.ma0', 'dcgain_in_db')
fig, (a, b) = plt.subplots(2, 1, figsize=(9.6, 6.6), sharex=True, constrained_layout=True)
a.plot(f, g, color=C1, lw=LW); fx(a); a.set_ylabel('Differential gain  (dB)'); a.set_ylim(-80, 110)
a.axhline(0, color=MUTED, lw=1.2, ls='--'); a.axvline(fu, color=MUTED, lw=1.2, ls='--')
a.plot([fu], [0], 'o', ms=9, color=C1, mec='white', mew=2)
note(a, 2, 60, f'DC gain = {a0:.2f} dB'); note(a, 3, 25, f'Unity-gain frequency = {fu/1e6:.2f} MHz')
b.plot(f, ph, color=C2, lw=LW); b.set_ylabel('Phase  (degree)'); b.set_xlabel('Frequency'); b.set_ylim(-380, 20); b.set_yticks(range(-360, 1, 60))
b.axvline(fu, color=MUTED, lw=1.2, ls='--'); b.axhline(-180, color=MUTED, lw=1.2, ls='--')
b.plot([fu], [pm-180], 'o', ms=9, color=C2, mec='white', mew=2)
note(b, 3, -250, f'Phase at the unity-gain frequency = {pm-180:.2f}$\\degree$  ->  PM = {pm:.2f}$\\degree$')
a.set_title('1_ac.sp : open-loop frequency response  v(vop,von) / v(vinp,vinn)', loc='left'); a.set_xlim(1, 1e9)
save(fig, 'f1_ac')

# ---------- 2_dc ----------
w = rd('2_dc.sw0')[0]; z = rd('2_dc.sw1')[0]
fig, (a, b) = plt.subplots(1, 2, figsize=(12.4, 4.6), constrained_layout=True)
x = (w['vinp']-w['vinn'])*1e3
a.plot(x, w['vop'], color=C1, lw=LW, label='v(vop)'); a.plot(x, w['von'], color=C2, lw=LW, label='v(von)')
a.set_xlabel('Differential input  v(vinp) - v(vinn)  (mV)'); a.set_ylabel('Output voltage  (V)'); a.legend(loc='center right')
a.set_title('Wide sweep (-200 mV to +200 mV)', loc='left'); a.set_ylim(-0.02, 0.52)
x = (z['vinp']-z['vinn'])*1e6
b.plot(x, z['vop'], color=C1, lw=LW, label='v(vop)'); b.plot(x, z['von'], color=C2, lw=LW, label='v(von)')
b.set_xlabel('Differential input  v(vinp) - v(vinn)  ($\\mu$V)'); b.set_ylabel('Output voltage  (V)'); b.legend(loc='center right')
b.set_title('Zoom around the crossing point (-80 $\\mu$V to +80 $\\mu$V)', loc='left'); b.set_ylim(-0.02, 0.52)
save(fig, 'f2_dc')

# ---------- 3_cmr / 4_psrp / 5_psrn ----------
c = rd('3_cmr.ac0')[0]; p = rd('4_psrp.ac0')[0]; n = rd('5_psrn.ac0')[0]
f = c['hertz']; adm = db(c['dop']-c['don']); acm = db(c['vop']); ap = db(p['vop']); an = db(n['vop'])
def at1k(y): return float(np.interp(3.0, np.log10(f), y))
fig, (a, b) = plt.subplots(1, 2, figsize=(12.4, 4.8), constrained_layout=True)
a.plot(f, adm, color=C1, lw=LW, label='Adm = v(dop,don)/vid'); a.plot(f, acm, color=C2, lw=LW, label='Acm = v(vop)/vic')
fx(a); a.set_xlim(1, 1e8); a.set_ylim(-60, 110); a.set_xlabel('Frequency'); a.set_ylabel('Gain  (dB)'); a.legend(loc='upper right')
a.axvline(1e3, color=MUTED, lw=1.2, ls='--'); a.set_title('3_cmr.sp : differential and common-mode gain', loc='left')
note(a, 3, -40, f'Acm(1 kHz) = {at1k(acm):.2f} dB')
cm = adm-acm
b.plot(f, cm, color=C1, lw=LW); fx(b); b.set_xlim(1, 1e8); b.set_ylim(0, 120); b.set_xlabel('Frequency'); b.set_ylabel('CMRR = Adm - Acm  (dB)')
b.axhline(80, color=MUTED, lw=1.2, ls='--'); b.axvline(1e3, color=MUTED, lw=1.2, ls='--'); b.plot([1e3], [at1k(cm)], 'o', ms=9, color=C1, mec='white', mew=2)
note(b, 2e3, at1k(cm)+8, f'CMRR(1 kHz) = {at1k(cm):.2f} dB'); b.text(1.5, 81.5, 'spec: 80 dB', color=MUTED, fontsize=11)
b.set_title('CMRR versus frequency', loc='left')
save(fig, 'f3_cmr')
fig, (a, b) = plt.subplots(1, 2, figsize=(12.4, 4.8), constrained_layout=True)
a.plot(f, adm, color=C1, lw=LW, label='Adm'); a.plot(f, ap, color=C2, lw=LW, label='Avdd = v(vop)/vdd  (4_psrp)'); a.plot(f, an, color=C3, lw=LW, label='Avss = v(vop)/vss  (5_psrn)')
fx(a); a.set_xlim(1, 1e8); a.set_ylim(-60, 110); a.set_xlabel('Frequency'); a.set_ylabel('Gain  (dB)'); a.legend(loc='upper right')
a.axvline(1e3, color=MUTED, lw=1.2, ls='--'); a.set_title('4_psrp.sp / 5_psrn.sp : supply gains', loc='left')
b.plot(f, adm-ap, color=C2, lw=LW, label='PSRR+ = Adm - Avdd'); b.plot(f, adm-an, color=C3, lw=LW, label='PSRR- = Adm - Avss')
fx(b); b.set_xlim(1, 1e8); b.set_ylim(0, 140); b.set_xlabel('Frequency'); b.set_ylabel('PSRR  (dB)'); b.legend(loc='upper right')
b.axhline(80, color=MUTED, lw=1.2, ls='--'); b.axvline(1e3, color=MUTED, lw=1.2, ls='--'); b.text(1.5, 82, 'spec: 80 dB', color=MUTED, fontsize=11)
b.plot([1e3], [at1k(adm-ap)], 'o', ms=9, color=C2, mec='white', mew=2); b.plot([1e3], [at1k(adm-an)], 'o', ms=9, color=C3, mec='white', mew=2)
note(b, 3, 22, f'at 1 kHz:  PSRR+ = {at1k(adm-ap):.2f} dB,  PSRR- = {at1k(adm-an):.2f} dB'); b.set_title('PSRR versus frequency', loc='left')
save(fig, 'f45_psr')
print('check 1k: acm', at1k(acm), 'cmrr', at1k(cm), 'psrr+', at1k(adm-ap), 'psrr-', at1k(adm-an))

# ---------- 6_closed-ac ----------
d = rd('6_closed-ac.ac0')[0]; f = d['hertz']; g = d['vdb(vop,von']; ph = np.degrees(np.unwrap(np.radians(d['vp(vop,von']))); bw = m('6_closed-ac.ma0', 'bw_3db')
fig, (a, b) = plt.subplots(2, 1, figsize=(9.6, 6.2), sharex=True, constrained_layout=True)
a.plot(f, g, color=C1, lw=LW); fx(a); a.set_xlim(1, 1e9); a.set_ylim(-60, 10); a.set_ylabel('Closed-loop gain  (dB)')
a.axhline(-3, color=MUTED, lw=1.2, ls='--'); a.axvline(bw, color=MUTED, lw=1.2, ls='--'); a.plot([bw], [m('6_closed-ac.ma0','dcgain_in_db')-3], 'o', ms=9, color=C1, mec='white', mew=2)
note(a, 3, -30, f"Low-frequency gain = {m('6_closed-ac.ma0','dcgain'):.4f} V/V   |   -3 dB bandwidth = {bw/1e6:.2f} MHz   |   no peaking")
b.plot(f, ph, color=C2, lw=LW); b.set_ylabel('Phase  (degree)'); b.set_xlabel('Frequency'); b.set_ylim(-380, 20); b.set_yticks(range(-360, 1, 60))
a.set_title('6_closed-ac.sp : closed-loop frequency response  v(vop,von) / v(test1,test2)', loc='left')
save(fig, 'f6_clac')

# ---------- 7_closed-swing ----------
d = rd('7_closed-swing.sw0')[0]; x = d['test1,test2']
fig, (a, b) = plt.subplots(1, 2, figsize=(12.4, 4.8), constrained_layout=True)
a.plot(x, d['vop'], color=C1, lw=LW, label='v(vop)'); a.plot(x, d['von'], color=C2, lw=LW, label='v(von)')
a.axhspan(0.1, 0.4, color='#257de0', alpha=0.08, lw=0); a.text(0, 0.372, '60 % of VDD\n(0.10 V to 0.40 V)', color=MUTED, fontsize=11, ha='center', va='center')
a.set_xlabel('Differential input  v(test1) - v(test2)  (V)'); a.set_ylabel('Output voltage  (V)'); a.legend(loc='center right'); a.set_ylim(-0.02, 0.52)
a.set_title('7_closed-swing.sp : single-ended outputs', loc='left')
b.plot(x, d['vop,von'], color=C1, lw=LW, label='v(vop,von)'); b.plot(x, x, color=MUTED, lw=1.2, ls='--', label='ideal gain = 1')
b.set_xlabel('Differential input  v(test1) - v(test2)  (V)'); b.set_ylabel('Differential output  (V)'); b.legend(loc='upper left')
b.set_title('Differential output', loc='left')
save(fig, 'f7_swing')

# ---------- 8_closed-thd ----------
d = rd('8_closed-thd.tr0')[0]; t = d['time']; k = t >= 300e-6
lis = open(OUT + '8_closed-thd.lis', errors='replace').read()
blocks = re.findall(r'fourier components of transient response (\S+)(.*?)total harmonic distortion =\s*(\S+)\s*percent', lis, re.S)
harm = {}
for nm, body, thd in blocks:
    rows = re.findall(r'^\s*(\d)\s+(\S+)\s+(\S+)\s+(\S+)', body, re.M)
    harm[nm] = ([float(r[3]) for r in rows], float(thd))
fig, (a, b) = plt.subplots(1, 2, figsize=(12.4, 4.6), constrained_layout=True)
tt = (t[k]-300e-6)*1e6
a.plot(tt, d['vop'][k], color=C1, lw=LW, label='v(vop)'); a.plot(tt, d['von'][k], color=C2, lw=LW, label='v(von)'); a.plot(tt, d['vop,von'][k], color=C3, lw=LW, label='v(vop,von)')
a.set_xlabel('Time  ($\\mu$s, from t = 300 $\\mu$s)'); a.set_ylabel('Voltage  (V)'); a.legend(loc='upper right', ncol=3); a.set_ylim(-0.38, 0.62)
a.set_title('8_closed-thd.sp : 10 kHz output, 0.30 Vpp single-ended', loc='left')
hn = np.arange(2, 10); w = 0.38
hd = 20*np.log10(np.maximum(np.array(harm['v(vop,von)'][0][1:]), 1e-12)); hs = 20*np.log10(np.array(harm['v(vop)'][0][1:]))
b.bar(hn-w/2-0.02, np.maximum(hs, -180)+180, w, bottom=-180, color=C1, label=f"v(vop):  THD = {20*math.log10(harm['v(vop)'][1]/100):.2f} dB")
b.bar(hn+w/2+0.02, np.maximum(hd, -180)+180, w, bottom=-180, color=C3, label=f"v(vop,von):  THD = {20*math.log10(harm['v(vop,von)'][1]/100):.2f} dB")
b.set_ylim(-180, 0); b.set_xticks(hn); b.set_xlabel('Harmonic number  (fundamental = 10 kHz)'); b.set_ylabel('Harmonic level  (dBc)')
b.axhline(-60, color=MUTED, lw=1.2, ls='--'); b.text(1.6, -66, 'spec: -60 dB', color=MUTED, fontsize=11); b.legend(loc='upper right'); b.grid(axis='x', visible=False)
b.set_title('Harmonics from .four  (dBc)', loc='left')
save(fig, 'f8_thd')
# THD versus swing
sl = open('data/thd_sweep.lis', errors='replace').read()
th = [float(x) for x in re.findall(r'total harmonic distortion =\s*([\d\.eE+-]+)\s*percent', sl)]
amps = [0.30,0.34,0.38,0.40,0.42,0.44,0.45,0.46,0.48]
mt = [l.split() for l in open('data/thd_sweep.mt0').read().splitlines()]
vals = [float(x) for row in mt[4:] for x in row]  # rows after title/header lines
thd_d = [20*math.log10(th[2*i]/100) for i in range(len(amps))]; thd_s = [20*math.log10(th[2*i+1]/100) for i in range(len(amps))]
# measured peak-to-peak differential swing: 7 numbers per sweep point (amp, vopmax, vopmin, vop_pp, vod_pp, temper, alter)
vv = np.array(vals).reshape(-1, 7); vodpp = vv[:, 4]; voppp = vv[:, 3]
assert np.allclose(vv[:, 0], amps)
fig, a = plt.subplots(figsize=(8.6, 4.6), constrained_layout=True)
a.plot(vodpp, thd_d, '-o', color=C3, lw=LW, ms=8, mec='white', mew=1.5, label='differential output v(vop,von)')
a.plot(vodpp, thd_s, '-o', color=C1, lw=LW, ms=8, mec='white', mew=1.5, label='single-ended output v(vop)')
a.axhline(-60, color=MUTED, lw=1.2, ls='--'); a.text(0.602, -58, 'spec: -60 dB', color=MUTED, fontsize=11)
a.set_xlabel('Differential output swing  (V peak-to-peak)'); a.set_ylabel('THD at 10 kHz  (dB)'); a.legend(loc='upper left'); a.set_ylim(-110, -35)
a.set_title('THD versus output swing (VDD = 0.5 V)', loc='left')
save(fig, 'f8b_thd_swing')
json.dump({'vod_pp': list(map(float, vodpp)), 'vop_pp': list(map(float, voppp)), 'thd_diff_db': thd_d, 'thd_se_db': thd_s}, open('fig/thd_sweep.json', 'w'), indent=1)
for r in zip(vodpp, voppp, thd_d, thd_s): print('  swing diff %.4f se %.4f : THDd %.2f THDs %.2f' % r)

# ---------- 9 / 10 step ----------
for fn, key, sgn, ttl in [('9_closed-stepp', 'pos', +1, '9_closed-stepp.sp : positive step'), ('10_closed-stepn', 'neg', -1, '10_closed-stepn.sp : negative step')]:
    d = rd(fn + '.tr0')[0]; t = d['time']*1e6; mm = M[fn + '.mt0'][0]; td = 2.0
    fin = float(mm['final']); ini = float(mm['init']); hl = float(mm['hlimit']); ll = float(mm['llimit'])
    ts = float(mm[key + '_settling'])*1e6; sr = float(mm['srp' if sgn > 0 else 'srn'])/1e6
    fig, (a, b) = plt.subplots(1, 2, figsize=(12.4, 4.8), constrained_layout=True)
    k = (t >= 1.5) & (t <= 5.0)
    a.plot(t[k], d['vop'][k], color=C1, lw=LW, label='v(vop)'); a.plot(t[k], d['von'][k], color=C2, lw=LW, label='v(von)')
    a.plot(t[k], d['test1'][k], color=MUTED, lw=1.5, ls='--', label='v(test1)  (input)')
    v10 = float(mm['v10']); v90 = float(mm['v90'])
    t10 = np.interp(v10*sgn, d['vop'][(t>=2)&(t<=2.6)]*sgn, t[(t>=2)&(t<=2.6)]); t90 = np.interp(v90*sgn, d['vop'][(t>=2)&(t<=2.6)]*sgn, t[(t>=2)&(t<=2.6)])
    a.plot([t10, t90], [v10, v90], 'o', ms=9, color=C1, mec='white', mew=2)
    a.set_xlabel('Time  ($\\mu$s)'); a.set_ylabel('Voltage  (V)'); a.legend(loc='center right'); a.set_ylim(0.05, 0.56)
    note(a, 2.55, 0.455 if sgn > 0 else 0.5, f"10 % -> 90 % in {(t90-t10)*1e3:.1f} ns  ->  SR{'+' if sgn>0 else '-'} = {sr:.2f} V/$\\mu$s")
    a.set_title(ttl + ' (0.30 V single-ended)', loc='left')
    k = (t >= 1.8) & (t <= 5.0)
    b.plot(t[k], (d['vop'][k]-fin)*1e3, color=C1, lw=LW, label='v(vop) - final')
    b.axhline((hl-fin)*1e3, color=C2, lw=1.8, ls='--', label='$\\pm$0.1 % band ($\\pm$0.30 mV)'); b.axhline((ll-fin)*1e3, color=C2, lw=1.8, ls='--')
    b.axvline(td, color=MUTED, lw=1.2, ls=':'); b.axvline(td+ts, color=MUTED, lw=1.2, ls='--')
    b.set_ylim(-3, 8) if sgn > 0 else b.set_ylim(-8, 3); b.set_xlabel('Time  ($\\mu$s)'); b.set_ylabel('v(vop) - final value  (mV)'); b.legend(loc='upper right' if sgn > 0 else 'lower right')
    note(b, td+ts+0.12, 4.2 if sgn > 0 else -4.6, f'0.1 % settling time = {ts*1e3:.2f} ns\n(step applied at t = 2 $\\mu$s)')
    b.set_title('Zoom on the final value', loc='left')
    save(fig, 'f9_stepp' if sgn > 0 else 'f10_stepn')

# ---------- 11 cm step ----------
d = rd('11_closed-cmstep.tr0')[0]; t = d['time']*1e6
fig, (a, b) = plt.subplots(1, 2, figsize=(12.4, 4.6), constrained_layout=True)
a.plot(t, d['vocm'], color=MUTED, lw=1.8, ls='--', label='v(vocm)  (reference)'); a.plot(t, d['cmout'], color=C1, lw=LW, label='(v(vop)+v(von))/2')
a.set_xlabel('Time  ($\\mu$s)'); a.set_ylabel('Common-mode voltage  (V)'); a.legend(loc='lower center'); a.set_ylim(0.245, 0.275)
a.set_title('11_closed-cmstep.sp : output common mode', loc='left')
b.plot(t, d['vop'], color=C1, lw=LW, label='v(vop)'); b.plot(t, d['von'], color=C2, lw=LW, label='v(von)')
b.set_xlabel('Time  ($\\mu$s)'); b.set_ylabel('Output voltage  (V)'); b.legend(loc='center right'); b.set_ylim(0.1, 0.4)
b.set_title('Single-ended outputs (0.2 V differential held)', loc='left')
save(fig, 'f11_cmstep')

# ---------- 12 start-up ----------
d = rd('12_closed-startup.tr0')[0]; t = d['time']*1e6
fig, (a, b) = plt.subplots(1, 2, figsize=(12.4, 4.6), constrained_layout=True)
a.plot(t, d['vdd'], color=MUTED, lw=1.8, ls='--', label='v(vdd)'); a.plot(t, d['vinp'], color=C3, lw=LW, label='v(vinp)  (virtual ground)')
a.plot(t, d['vop'], color=C1, lw=LW, label='v(vop)'); a.plot(t, d['von'], color=C2, lw=LW, ls=(0, (4, 2)), label='v(von)')
a.set_xlabel('Time  ($\\mu$s)'); a.set_ylabel('Voltage  (V)'); a.legend(loc='center right'); a.set_title('12_closed-startup.sp : supply ramp 0 -> 0.5 V in 100 $\\mu$s', loc='left')
b.plot(t, -d['i(vdd']*1e6, color=C1, lw=LW); b.set_xlabel('Time  ($\\mu$s)'); b.set_ylabel('Supply current  ($\\mu$A)'); b.set_title('Current drawn from VDD', loc='left')
save(fig, 'f12_startup')

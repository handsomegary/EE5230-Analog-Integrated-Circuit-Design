# EE5230 Final Project (Project 1: unity-gain sampler/buffer) - all waveform figures of the report.
# Reads the HSPICE ascii outputs (.option post=2) and .meas files in data/ and writes
#   fig/f_*.png (220 dpi) and fig/f_*.pdf (vector, used by the LaTeX report), plus data/numbers.json
#   (every number quoted in the report).  White background, data line width 3.
# Usage:  python build_figs.py
import sys, os, json
os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.getcwd())
import numpy as np
import hsp, mt
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

SIM, OUT = 'data', 'fig'
os.makedirs(OUT, exist_ok=True)
plt.rcParams.update({
    'font.family': 'DejaVu Sans', 'font.size': 11, 'axes.labelsize': 12, 'axes.titlesize': 12,
    'lines.linewidth': 3, 'axes.linewidth': 1.2, 'axes.grid': True, 'grid.color': '#c8c8c8', 'grid.linewidth': 0.7,
    'figure.facecolor': 'w', 'axes.facecolor': 'w', 'savefig.facecolor': 'w', 'legend.framealpha': 0.95,
    'legend.fontsize': 10, 'xtick.labelsize': 10.5, 'ytick.labelsize': 10.5, 'pdf.fonttype': 42,
})
C = dict(vin='#1f4fd8', y='#e07b00', x='#8a2be2', vout='#d11a1a', ck='#222222', ckd='#1a8f3c', ckdb='#b0379b', ckb='#777777', ckin='#999999')
N = {}
def P(f): return os.path.join(SIM, f)
def save(fig, name):
    fig.savefig(os.path.join(OUT, name + '.png'), dpi=220); fig.savefig(os.path.join(OUT, name + '.pdf')); plt.close(fig); print('wrote', name)
def cross(t, v, level, rising=None, t0=-1e9):
    """times at which v crosses level (linear interpolation)"""
    s = v - level; idx = np.where((s[:-1] * s[1:] <= 0) & (s[:-1] != s[1:]))[0]
    out = []
    for i in idx:
        tc = t[i] + (t[i + 1] - t[i]) * (-s[i]) / (s[i + 1] - s[i])
        r = s[i + 1] > s[i]
        if (rising is None or r == rising) and tc >= t0: out.append(tc)
    return np.array(out)

# ============ TB1: op amp AC ============
ac = hsp.read(P('tb1_opamp_ac.ac0')); m1 = mt.read(P('tb1_opamp_ac.ma0'))[0]
N['op'] = dict(a0=m1['a0_db'], gbw=m1['gbw'] / 1e6, pm=m1['pm'], f3db=m1['f3db'] / 1e3)
fig, ax = plt.subplots(2, 1, figsize=(7.6, 6.0), sharex=True)
ph = ac['vp(out'].copy(); ph[ph > 0] -= 360
ax[0].semilogx(ac['hertz'], ac['vdb(out'], color=C['vin'])
ax[0].axhline(0, color='k', lw=1); ax[0].axvline(m1['gbw'], color='k', lw=1, ls='--')
ax[0].set_ylabel('Gain (dB)'); ax[0].set_ylim(-45, 100)
ax[0].annotate('DC gain = %.2f dB' % m1['a0_db'], (3, 78), fontsize=10.5)
ax[0].annotate('GBW = %.2f MHz' % (m1['gbw'] / 1e6), (m1['gbw'], 0), xytext=(2e5, 30), fontsize=10.5, arrowprops=dict(arrowstyle='->'))
ax[1].semilogx(ac['hertz'], ph, color=C['vout'])
ax[1].axhline(-180, color='k', lw=1); ax[1].axvline(m1['gbw'], color='k', lw=1, ls='--')
ax[1].annotate('PM = %.2f°' % m1['pm'], (m1['gbw'], m1['ph_gbw']), xytext=(2e5, -150), fontsize=10.5, arrowprops=dict(arrowstyle='->'))
ax[1].set_ylabel('Phase (deg)'); ax[1].set_xlabel('Frequency (Hz)'); ax[1].set_ylim(-270, 10); ax[1].set_yticks(range(-270, 1, 45))
ax[0].set_xlim(1, 1e9); ax[0].set_title('Op amp open-loop response, $C_L$ = 2 pF (TT, 27 °C)')
fig.tight_layout(); save(fig, 'f_op_ac')

# ============ TB2: op amp DC transfer ============
dc = hsp.read(P('tb2_opamp_dc.sw0')); m2 = mt.read(P('tb2_opamp_dc.ms0'))[0]
vid = dc['volts']; vo = dc['out']
g = np.abs(np.gradient(vo, vid))
N['opdc'] = dict(voh=m2['voh'], vol=m2['vol'], vos_uV=m2['vos'] * 1e6, g065=20 * np.log10(abs(m2['g_065'])), g165=20 * np.log10(abs(m2['g_165'])), g265=20 * np.log10(abs(m2['g_265'])), idd_uA=-m2['idd'] * 1e6)
# output range where gain > 80 dB / 60 dB
for th in (80, 60):
    ok = vo[20 * np.log10(np.maximum(g, 1e-9)) > th]
    N['opdc']['lo%d' % th] = float(ok.min()); N['opdc']['hi%d' % th] = float(ok.max())
fig, ax = plt.subplots(1, 2, figsize=(7.6, 3.6))
ax[0].plot(vid * 1e3, vo, color=C['vin']); ax[0].set_xlabel('$V_{inn} - V_{inp}$ (mV)'); ax[0].set_ylabel('$V_{out}$ (V)')
ax[0].set_title('DC transfer curve'); ax[0].set_xlim(-1, 1)
ax[1].plot(vo, 20 * np.log10(np.maximum(g, 1e-3)), color=C['vout'])
ax[1].axvspan(0.65, 2.65, color='#ffe9a8', alpha=0.6, lw=0)
ax[1].set_xlabel('$V_{out}$ (V)'); ax[1].set_ylabel('Small-signal gain (dB)'); ax[1].set_ylim(0, 100); ax[1].set_xlim(0, 3.3)
ax[1].set_title('Gain versus output level'); ax[1].text(1.65, 12, 'required range\n0.65 V – 2.65 V', ha='center', fontsize=9.5)
fig.tight_layout(); save(fig, 'f_op_dc')
# vid(vout) interpolator for the finite-gain theory (monotonic part)
order = np.argsort(vo); vo_s = vo[order]; vid_s = vid[order]
def vid_of(v): return np.interp(v, vo_s, vid_s)

# ============ TB3: loop gain ============
lp = hsp.read(P('tb3_loop.ac0')); m3 = mt.read(P('tb3_loop.ma0'))[0]
beta = 10 ** ((m3['t0h_db'] - m3['t0s_db']) / 20)
N['loop'] = dict(t0s=m3['t0s_db'], fus=m3['fu_s'] / 1e6, pms=m3['pm_s'], t0h=m3['t0h_db'], fuh=m3['fu_h'] / 1e6, pmh=m3['pm_h'], beta=beta, cp_fF=(1 / beta - 1) * 1000)
fig, ax = plt.subplots(2, 1, figsize=(7.6, 6.0), sharex=True)
for key, lab, col in (('xa', 'sampling phase ($S_1$, $S_2$ on)', C['vin']), ('xb', 'hold phase ($S_3$ on)', C['vout'])):
    p = lp['vp(' + key].copy(); p = np.unwrap(np.radians(p)) * 180 / np.pi; p = p - p[0] + 0  # start at 0 (inverting loop removed)
    ax[0].semilogx(lp['hertz'], lp['vdb(' + key], color=col, label=lab)
    ax[1].semilogx(lp['hertz'], p - 0, color=col, label=lab)
ax[0].axhline(0, color='k', lw=1); ax[0].set_ylabel('Loop gain |T| (dB)'); ax[0].legend(loc='upper right'); ax[0].set_ylim(-60, 100)
ax[1].axhline(-180, color='k', lw=1); ax[1].set_ylabel('Phase of T (deg)'); ax[1].set_xlabel('Frequency (Hz)'); ax[1].set_ylim(-270, 10); ax[1].set_yticks(range(-270, 1, 45))
ax[1].text(150, -120, 'PM (sampling) = %.2f°  at %.2f MHz\nPM (hold) = %.2f°  at %.2f MHz' % (m3['pm_s'], m3['fu_s'] / 1e6, m3['pm_h'], m3['fu_h'] / 1e6), fontsize=10.5, bbox=dict(fc='w', ec='#888'))
ax[0].set_xlim(100, 3e9); ax[0].set_title('Loop gain of the sampler in the two clock phases (TT, 27 °C)')
fig.tight_layout(); save(fig, 'f_loop')

# ============ TB9: switch on-resistance ============
sw = hsp.read(P('tb9_switch_ron.sw0')); m9 = mt.read(P('tb9_switch_ron.ms0'))[0]
N['ron'] = dict(s1max=m9['ron_s1_max'], s3max=m9['ron_s3_max'], s2=m9['ron_s2_vcm'], s1vcm=m9['ron_s1_vcm'], s3vcm=m9['ron_s3_vcm'])
fig, ax = plt.subplots(figsize=(7.6, 3.9))
v = sw['volts']
ax.semilogy(v, sw['ron_n'], color='#7aa5ff', ls='--', label='NMOS only (10/0.35)')
ax.semilogy(v, sw['ron_p'], color='#ff9a9a', ls='--', label='PMOS only (30/0.35)')
ax.semilogy(v, sw['ron_s1'], color=C['vin'], label='$S_1$ TG (10/0.35 ∥ 30/0.35)')
ax.semilogy(v, sw['ron_s3'], color=C['vout'], label='$S_3$ TG (4/0.35 ∥ 12/0.35)')
ax.semilogy(v, sw['ron_s2'], color=C['x'], label='$S_2$ NMOS (2/0.35)')
ax.axvspan(0.65, 2.65, color='#ffe9a8', alpha=0.5, lw=0)
ax.plot([1.65], [m9['ron_s2_vcm']], 'o', color=C['x'], ms=9)
ax.annotate('$S_2$ works at $V_{CM}$: %.2f kΩ' % (m9['ron_s2_vcm'] / 1e3), (1.65, m9['ron_s2_vcm']), xytext=(0.12, 1.5e4), fontsize=10, arrowprops=dict(arrowstyle='->'))
ax.set_ylim(80, 3e7); ax.set_xlim(0, 3.3); ax.set_xlabel('Switch terminal voltage (V)'); ax.set_ylabel('On-resistance (Ω)')
ax.legend(loc='upper center', ncol=2, fontsize=9); ax.set_title('Switch on-resistance versus signal level (TT, 27 °C)')
fig.tight_layout(); save(fig, 'f_ron')

# ============ TB4: main transient ============
tr = hsp.read(P('tb4_sampler_tran.tr0')); m4 = mt.read(P('tb4_sampler_tran.mt0'))[0]
t = tr['time'] * 1e6
def win(a, b): return (t >= a) & (t <= b)
# ---- overall, stacked on a common time axis
def stacked(a, b, name, title, marks=True):
    m = win(a, b)
    fig, ax = plt.subplots(5, 1, figsize=(7.6, 9.6), sharex=True, gridspec_kw=dict(height_ratios=[0.7, 1, 1, 1, 1]))
    ax[0].plot(t[m], tr['ck'][m], color=C['ck'], lw=1.5 if (b - a) > 12 else 3); ax[0].set_ylabel('ck (V)'); ax[0].set_ylim(-0.3, 3.6); ax[0].set_yticks([0, 3.3])
    for a_, key, lab in ((ax[1], 'vin', '$V_{in}$ (V)'), (ax[2], 'y', '$V_Y$ (V)\n(left plate of $C_H$)'), (ax[3], 'x', '$V_X$ (V)'), (ax[4], 'vout', '$V_{out}$ (V)')):
        a_.plot(t[m], tr[key][m], color=C[key]); a_.set_ylabel(lab); a_.set_ylim(0.3, 3.0)
    ax[3].set_ylim(0.3, 3.0)
    ax[4].set_xlabel('Time (µs)'); ax[0].set_title(title); ax[4].set_xlim(a, b)
    fig.align_ylabels(ax); fig.tight_layout(h_pad=0.4); save(fig, name)
stacked(0, 30, 'f_tran_all', 'Overall transient response: $f_s$ = 1 MHz, $f_{in}$ = 100 kHz, 1 V peak (TT, 27 °C)')
# ---- one input period, all four voltages in one plot + sampled points
ts = np.array([m4['ts%d' % k] for k in range(10)]) * 1e6
vin_s = np.array([m4['vin_s%d' % k] for k in range(10)]); vo_h = np.array([m4['vo_h%d' % k] for k in range(10)])
err = (vo_h - vin_s) * 1e3
m = win(20, 30)
fig, ax = plt.subplots(2, 1, figsize=(7.6, 7.2), sharex=True, gridspec_kw=dict(height_ratios=[0.45, 2]))
ax[0].plot(t[m], tr['ck'][m], color=C['ck'], lw=2); ax[0].set_ylabel('ck (V)'); ax[0].set_yticks([0, 3.3]); ax[0].set_ylim(-0.3, 3.6)
ax[0].set_title('One input period (third period): all node voltages on a common time axis')
ax[1].plot(t[m], tr['x'][m], color=C['x'], label='$V_X$', lw=2.2)
ax[1].plot(t[m], tr['y'][m], color=C['y'], label='$V_Y$ (left plate of $C_H$)')
ax[1].plot(t[m], tr['vout'][m], color=C['vout'], label='$V_{out}$')
ax[1].plot(t[m], tr['vin'][m], color=C['vin'], label='$V_{in}$', lw=3)
ax[1].plot(ts, vin_s, 'o', mfc='w', mec='k', mew=2, ms=9, zorder=6, label='$V_{in}(t_s)$ sampled at ck↓')
ax[1].axhline(1.65, color='k', lw=1, ls=':')
ax[1].set_xlabel('Time (µs)'); ax[1].set_ylabel('Voltage (V)'); ax[1].set_ylim(0.3, 3.3); ax[1].set_xlim(20, 30)
ax[1].legend(loc='upper right', ncol=2, fontsize=9.5)
fig.tight_layout(h_pad=0.4); save(fig, 'f_tran_period')

# ---- settling time (largest steps)
def settle(k, band=1e-4):
    t0 = ts[k]; tend = np.floor(t0) + 0.99
    mm = (t >= t0) & (t <= tend)
    tt = t[mm]; v = tr['vout'][mm]; vf = v[-1]
    bad = np.where(np.abs(v - vf) > band)[0]
    return (tt[bad[-1] + 1] - t0) * 1e3 if len(bad) else 0.0   # ns
N['settle'] = dict(rise_ns=settle(2), fall_ns=settle(7), rise_ns_1mV=settle(2, 1e-3), fall_ns_1mV=settle(7, 1e-3),
                   sr_rise=m4['sr_rise'] / 1e6, sr_fall=m4['sr_fall'] / 1e6, dset2_uV=m4['dset2'] * 1e6, dset7_uV=m4['dset7'] * 1e6)
tset = max(N['settle']['rise_ns'], N['settle']['fall_ns'])

# ---- enlarged: two clock cycles with interval shading
def zoom_cycles(a, b, name, title):
    m = win(a, b)
    fig, ax = plt.subplots(3, 1, figsize=(7.6, 8.4), sharex=True, gridspec_kw=dict(height_ratios=[0.9, 1.6, 1.1]))
    for key, off, lab in (('ck', 0, 'ck ($S_2$)'), ('ckd', 0, 'ckd ($S_1$)'), ('ckdb', 0, 'ckdb ($S_3$)')):
        ax[0].plot(t[m], tr[key][m], color=C[key], label=lab, lw=3 if key == 'ck' else 2.2, ls='-' if key != 'ckdb' else '--')
    ax[0].set_ylabel('Clocks (V)'); ax[0].set_ylim(-0.4, 4.9); ax[0].set_yticks([0, 3.3]); ax[0].legend(loc='upper right', ncol=3, fontsize=9.5)
    ax[1].plot(t[m], tr['vout'][m], color=C['vout'], label='$V_{out}$')
    ax[1].plot(t[m], tr['vin'][m], color=C['vin'], label='$V_{in}$')
    ax[1].plot(t[m], tr['y'][m], color=C['y'], label='$V_Y$ (dashed)', ls=(0, (2.2, 2.2)))
    sel = (ts >= a) & (ts <= b); ax[1].plot(ts[sel], vin_s[sel], 'o', mfc='w', mec='k', mew=2, ms=9, zorder=6, label='$V_{in}(t_s)$')
    ax[1].set_ylabel('Voltage (V)'); ax[1].legend(loc='lower right', ncol=4, fontsize=9.5)
    ax[2].plot(t[m], tr['x'][m], color=C['x'], label='$V_X$'); ax[2].axhline(1.65, color='k', lw=1, ls=':'); ax[2].set_ylabel('$V_X$ (V)')
    ax[2].set_xlabel('Time (µs)'); ax[2].set_xlim(a, b)
    for n in range(int(np.floor(a)), int(np.ceil(b))):
        for a_ in ax:
            a_.axvspan(n, n + 0.5, color='#d9ecff', lw=0, zorder=0)
            a_.axvspan(n + 0.5, n + 0.5 + tset / 1e3, color='#ffd9a8', lw=0, zorder=0)
            a_.axvspan(n + 0.5 + tset / 1e3, n + 1, color='#e3f5dc', lw=0, zorder=0)
    ax[0].legend(handles=ax[0].get_legend_handles_labels()[0] + [Patch(color='#d9ecff', label='sampling (track)'), Patch(color='#ffd9a8', label='charge transfer / settling'), Patch(color='#e3f5dc', label='hold (output valid)')],
                 loc='upper center', ncol=3, fontsize=8.8)
    ax[0].set_title(title)
    fig.align_ylabels(ax); fig.tight_layout(h_pad=0.4); save(fig, name)
zoom_cycles(21.9, 24.1, 'f_zoom_cycles', 'Enlarged view: two clock cycles around the input peak')
zoom_cycles(26.9, 29.1, 'f_zoom_cycles_neg', 'Enlarged view: two clock cycles around the input valley')

# ---- enlarged: clock edges and the transitions
def zoom_edge(t0, a_ns, b_ns, name, title, ylv=(0.5, 2.9), ylx=(0.5, 2.3)):
    a, b = t0 + a_ns / 1e3, t0 + b_ns / 1e3
    tg = np.union1d(np.linspace(a, b, 4001), t[win(a, b)])      # uniform grid + simulator time points
    trz = {k: np.interp(tg, t, tr[k]) for k in ('ckin', 'ck', 'ckb', 'ckd', 'ckdb', 'vin', 'y', 'vout', 'x')}
    m = slice(None); tn = (tg - t0) * 1e3
    fig, ax = plt.subplots(3, 1, figsize=(7.6, 8.0), sharex=True, gridspec_kw=dict(height_ratios=[1.1, 1.4, 1.0]))
    for key, lab, ls in (('ckin', 'CK$_{in}$', ':'), ('ck', 'ck ($S_2$)', '-'), ('ckb', 'ckb (dummy)', '-.'), ('ckd', 'ckd ($S_1$)', '-'), ('ckdb', 'ckdb ($S_3$)', '--')):
        ax[0].plot(tn, trz[key][m], color=C[key], label=lab, ls=ls, lw=3 if key in ('ck', 'ckd', 'ckdb') else 2)
    ax[0].set_ylabel('Clocks (V)'); ax[0].set_ylim(-0.4, 5.2); ax[0].set_yticks([0, 1.65, 3.3]); ax[0].legend(loc='upper center', ncol=5, fontsize=8.8)
    ax[1].plot(tn, trz['vin'][m], color=C['vin'], label='$V_{in}$'); ax[1].plot(tn, trz['y'][m], color=C['y'], label='$V_Y$'); ax[1].plot(tn, trz['vout'][m], color=C['vout'], label='$V_{out}$', ls='--')
    ax[1].set_ylabel('Voltage (V)'); ax[1].legend(loc='center right', fontsize=9.5); ax[1].set_ylim(*ylv)
    ax[2].plot(tn, trz['x'][m], color=C['x']); ax[2].axhline(1.65, color='k', lw=1, ls=':'); ax[2].set_ylabel('$V_X$ (V)'); ax[2].set_ylim(*ylx)
    ax[2].set_xlabel('Time relative to t = %.1f µs (ns)' % t0); ax[2].set_xlim(a_ns, b_ns); ax[0].set_title(title)
    fig.align_ylabels(ax); fig.tight_layout(h_pad=0.4); save(fig, name)
zoom_edge(22.5, -0.5, 4, 'f_edge_fall', 'Sampling instant (ck falling): $S_2$ off → $S_1$ off → $S_3$ on', ylv=(1.5, 2.8), ylx=(0.5, 1.9))
zoom_edge(22.5, -5, 60, 'f_edge_fall_wide', 'Charge-transfer / settling interval after the sampling instant', ylv=(1.5, 2.8), ylx=(0.5, 1.9))
zoom_edge(23.0, -5, 60, 'f_edge_rise', 'Start of the next sampling phase (ck rising): $S_2$ on → $S_1$ on → $S_3$ off', ylv=(1.4, 3.0), ylx=(1.4, 2.4))

# clock timing numbers
ck_f = cross(tr['time'], tr['ck'], 1.65, rising=False, t0=22.4e-6)[0]
N['clk'] = dict(td_s2_s1_ns=m4['td_s2_s1'] * 1e9, td_s1_s3_ns=m4['td_s1_s3'] * 1e9,
                td_in_ck_ns=(ck_f - cross(tr['time'], tr['ckin'], 1.65, rising=False, t0=22.4e-6)[0]) * 1e9,
                td_ck_ckb_ns=(cross(tr['time'], tr['ckb'], 1.65, rising=True, t0=22.4e-6)[0] - ck_f) * 1e9)
# ck fall time 90%-10%
N['clk']['tf_ck_ns'] = (cross(tr['time'], tr['ck'], 0.33, rising=False, t0=22.4e-6)[0] - cross(tr['time'], tr['ck'], 2.97, rising=False, t0=22.4e-6)[0]) * 1e9
N['pwr'] = dict(idd_uA=-m4['idd_avg'] * 1e6, p_mW=m4['p_avg'] * 1e3)

# ---- settling plot (log)
fig, ax = plt.subplots(figsize=(7.6, 3.9))
for k, col, lab in ((2, C['vout'], 'sample 2: step +1.00 V ($V_{in}$ = 2.65 V)'), (7, C['vin'], 'sample 7: step −1.00 V ($V_{in}$ = 0.65 V)')):
    mm = (t >= ts[k]) & (t <= np.floor(ts[k]) + 0.99)
    ax.semilogy((t[mm] - ts[k]) * 1e3, np.maximum(np.abs(tr['vout'][mm] - vo_h[k]), 1e-7), color=col, label=lab)
ax.axhline(1e-4, color='k', lw=1.2, ls='--'); ax.text(250, 1.3e-4, '0.1 mV band', fontsize=10)
ax.set_xlim(0, 300); ax.set_ylim(1e-6, 2); ax.set_xlabel('Time after the sampling instant (ns)'); ax.set_ylabel('$|V_{out} - V_{out,final}|$ (V)')
ax.legend(loc='upper right'); ax.set_title('Hold-phase settling of the output')
fig.tight_layout(); save(fig, 'f_settle')

# ---- per-sample comparison and error decomposition
w = 2 * np.pi * 100e3
slope = np.cos(w * ts * 1e-6) * w * 1.0          # dVin/dt at ts (V/s)
A = np.column_stack([np.ones(10), vin_s - 1.65, -slope * 1e-9])   # offset (V), gain error, tau (ns)
coef, *_ = np.linalg.lstsq(A, vo_h - vin_s, rcond=None)
res = (vo_h - vin_s) - A @ coef
N['fit'] = dict(off_mV=coef[0] * 1e3, gain_ppm=coef[1] * 1e6, tau_ns=coef[2], res_uV=float(np.sqrt(np.mean(res ** 2)) * 1e6))
N['samples'] = [dict(k=k, ts=ts[k], vin=vin_s[k], vout=vo_h[k], err_mV=err[k], th=1.65 + np.sin(w * ts[k] * 1e-6)) for k in range(10)]
N['err'] = dict(min=err.min(), max=err.max(), mean=err.mean(), absmax=np.abs(err).max())
# DFT of the ten held samples
def dft(v):
    k = np.arange(10); return np.array([np.sum(v * np.exp(-2j * np.pi * h * k / 10)) / 10 for h in range(6)])
Fo, Fi = dft(vo_h), dft(vin_s)
a1o, a1i = 2 * abs(Fo[1]), 2 * abs(Fi[1])
hd = {h: 20 * np.log10(max((2 if h < 5 else 1) * abs(Fo[h]), 1e-12) / a1o) for h in (2, 3, 4, 5)}
N['dft'] = dict(a1_out=a1o, a1_in=a1i, gain=a1o / a1i, dc_out=Fo[0].real, dc_in=Fi[0].real, dphi_deg=np.degrees(np.angle(Fo[1] / Fi[1])),
                delay_ns=-np.degrees(np.angle(Fo[1] / Fi[1])) / 360 / 100e3 * 1e9, hd2=hd[2], hd3=hd[3], hd4=hd[4], hd5=hd[5],
                thd=10 * np.log10(sum(10 ** (hd[h] / 10) for h in hd)))
fig, ax = plt.subplots(2, 1, figsize=(7.6, 6.4), gridspec_kw=dict(height_ratios=[1.25, 1]))
kk = np.arange(10)
ax[0].plot(kk, vin_s, 's-', color=C['vin'], ms=11, mfc='w', mew=2.5, label='theory: $V_{in}(t_s)$')
ax[0].plot(kk, vo_h, 'x', color=C['vout'], ms=10, mew=3, label='simulation: held $V_{out}$')
ax[0].set_ylabel('Voltage (V)'); ax[0].set_xticks(kk); ax[0].legend(loc='upper right'); ax[0].set_xlabel('Sample index k (third input period)')
ax[0].set_title('Held output versus sampled input')
ax[1].bar(kk - 0.2, err, 0.4, color=C['vout'], label='simulated error $V_{out} - V_{in}(t_s)$')
ax[1].bar(kk + 0.2, (A @ coef) * 1e3, 0.4, color='#9aa0a6', label='fit: offset + gain error + aperture delay')
ax[1].axhline(0, color='k', lw=1); ax[1].set_xticks(kk); ax[1].set_xlabel('Sample index k'); ax[1].set_ylabel('Error (mV)'); ax[1].legend(loc='upper left', fontsize=9.2); ax[1].set_ylim(-0.45, 0.45)
fig.tight_layout(); save(fig, 'f_samples')

# ============ TB5: static accuracy ============
r5 = mt.read(P('tb5_sampler_dc.mt0'))
vdc = np.array([r['vdc'] for r in r5]); e5 = np.array([r['err'] for r in r5]) * 1e3
dvx = np.array([r['vx_hold'] - r['vx_samp'] for r in r5]) * 1e3
i0 = int(np.argmin(np.abs(vdc - 1.65))); ped = e5[i0]
th = ped + (vid_of(vdc) - vid_of(1.65)) * 1e3 / beta          # finite-gain theory (uses TB2 curve + beta from TB3)
inr = (vdc >= 0.649) & (vdc <= 2.651)
p = np.polyfit(vdc[inr] - 1.65, e5[inr], 1)
N['static'] = dict(ped_mV=ped, slope_ppm=p[0] * 1e3, off_mV=p[1], emin=e5[inr].min(), emax=e5[inr].max(),
                   e065=float(e5[np.argmin(np.abs(vdc - 0.65))]), e265=float(e5[np.argmin(np.abs(vdc - 2.65))]),
                   th065=float(th[np.argmin(np.abs(vdc - 0.65))]), th265=float(th[np.argmin(np.abs(vdc - 2.65))]),
                   thslope_ppm=float(np.polyfit(vdc[inr] - 1.65, th[inr], 1)[0] * 1e3),
                   e005=float(e5[0]), e325=float(e5[-1]), maxdiff_uV=float(np.max(np.abs(e5[inr] - th[inr])) * 1e3),
                   table=[dict(v=float(a), e=float(b), th=float(c)) for a, b, c in zip(vdc, e5, th)])
# usable range where |err - ped| < 0.1 mV
ok = vdc[np.abs(e5 - ped) < 0.1]; N['static']['lo01'] = float(ok.min()); N['static']['hi01'] = float(ok.max())
fig, ax = plt.subplots(1, 2, figsize=(7.6, 3.9))
ax[0].plot(vdc, e5, 'o-', color=C['vout'], ms=6, label='simulation'); ax[0].plot(vdc, th, '--', color='k', lw=2, label='finite-gain theory')
ax[0].axvspan(0.65, 2.65, color='#ffe9a8', alpha=0.5, lw=0); ax[0].set_xlabel('DC input $V_{in}$ (V)'); ax[0].set_ylabel('$V_{out,hold} - V_{in}$ (mV)')
ax[0].set_title('Full range 0.05 V – 3.25 V'); ax[0].legend(loc='upper center', fontsize=9.5); ax[0].set_xlim(0, 3.3)
ax[1].plot(vdc[inr], e5[inr], 'o-', color=C['vout'], ms=7, label='simulation'); ax[1].plot(vdc[inr], th[inr], '--', color='k', lw=2, label='pedestal + finite-gain theory')
ax[1].set_xlabel('DC input $V_{in}$ (V)'); ax[1].set_ylabel('$V_{out,hold} - V_{in}$ (mV)'); ax[1].set_title('Required range 0.65 V – 2.65 V'); ax[1].legend(loc='upper right', fontsize=9.5)
ax[1].set_ylim(-0.2, 0.0)
fig.tight_layout(); save(fig, 'f_static')

# ============ TB6: charge injection ============
r6 = mt.read(P('tb6_sampler_inj.mt0'))[0]
W = [1, 2, 4, 8]
p0 = [r6['ped_w%dd0' % w] * 1e3 for w in W]; p1 = [r6['ped_w%dd1' % w] * 1e3 for w in W]
N['inj'] = dict(W=W, d0=p0, d1=p1, per_um=float(np.polyfit(W, p0, 1)[0]))
fig, ax = plt.subplots(figsize=(7.6, 3.9))
ax.plot(W, p0, 'o-', color=C['vout'], ms=10, label='$S_2$ only (no dummy)'); ax.plot(W, p1, 's-', color=C['vin'], ms=10, label='$S_2$ + half-size dummy (ckb)')
for w_, a_, b_ in zip(W, p0, p1):
    ax.annotate('%.2f' % a_, (w_, a_), xytext=(0, 9), textcoords='offset points', ha='center', fontsize=10)
    ax.annotate('%.2f' % b_, (w_, b_), xytext=(0, -17), textcoords='offset points', ha='center', fontsize=10)
ax.axhline(0, color='k', lw=1); ax.set_xticks(W); ax.set_xlabel('Width of $S_2$ (µm), L = 0.35 µm'); ax.set_ylabel('Pedestal $V_{out,hold} - V_{in}$ (mV)')
ax.set_ylim(-3, 17); ax.legend(loc='upper left'); ax.set_title('Charge injection and clock feedthrough of $S_2$ ($V_{in}$ = $V_{CM}$, $C_H$ = 1 pF)')
fig.tight_layout(); save(fig, 'f_inj')

# ============ TB7 / TB8: corners ============
N['corner'] = []
for i, c in enumerate(['TT', 'SS', 'FF', 'SF', 'FS']):
    r = mt.read(P('tb7_sampler_corner.mt%d' % i))[0]; a = mt.read(P('tb8_opamp_corner.ma%d' % i))[0]
    e = np.array([r['err%d' % k] for k in range(10)]) * 1e3
    N['corner'].append(dict(c=c, a0=a['a0_db'], gbw=a['gbw'] / 1e6, pm=a['pm'], emin=e.min(), emax=e.max(), emean=e.mean(), eabs=np.abs(e).max(),
                            dset_uV=max(abs(r['dset2']), abs(r['dset7'])) * 1e6, idd_uA=-r['idd_avg'] * 1e6, p_mW=-r['idd_avg'] * 3.3e3))
r10 = mt.read(P('tb10_sampler_offset.mt0'))[0]
N['off'] = dict(em=r10['err_m'] * 1e3, e0=r10['err_0'] * 1e3, ep=r10['err_p'] * 1e3, vsm=r10['vo_samp_m'], vs0=r10['vo_samp_0'], vsp=r10['vo_samp_p'])
json.dump(N, open(os.path.join(SIM, 'numbers.json'), 'w'), indent=1, default=float)
print('wrote data/numbers.json')

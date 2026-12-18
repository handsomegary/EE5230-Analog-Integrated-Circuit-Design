# collect every number used in the report / summary.xlsx into results.json
import sys, json, re, math, glob, os
sys.path.insert(0, '../tools')
import hsp, numpy as np
OUT = '../sim/final/out_plot/'
M = json.load(open(OUT + 'meas.json'))
def m(f, k): return float(M[f][0][k])
R = {}
op = json.load(open('op_open.json')); opc = json.load(open('op_closed.json'))
R['vdd'] = 0.5; R['idd'] = abs(op['vsrc']['vdd']['current']); R['power'] = R['vdd']*R['idd']
R['idd_closed'] = abs(opc['vsrc']['vdd']['current'])
for k in ['dcgain_in_db', 'dcgain', 'unity_frequency', 'phase', 'phase_margin', 'gain_1k_in_db', 'gain_at_m175deg']: R[k] = m('1_ac.ma0', k)
d = hsp.read_post2(OUT + '1_ac.ac0')[1][0]; f = d['hertz']; ph = np.degrees(np.unwrap(np.radians(d['vp(vop,von']))); g = d['vdb(vop,von']
i = np.where(ph < -180)[0][0]; lf = np.interp(-180, [ph[i], ph[i-1]], [np.log10(f[i]), np.log10(f[i-1])])
R['f180'] = 10**lf; R['gain_margin'] = -float(np.interp(lf, np.log10(f), g))
i3 = np.where(g < g[0]-3)[0][0]; R['f3db_open'] = float(10**np.interp(g[0]-3, [g[i3], g[i3-1]], [np.log10(f[i3]), np.log10(f[i3-1])]))
# 2_dc
w = hsp.read_post2(OUT + '2_dc.sw0')[1][0]; z = hsp.read_post2(OUT + '2_dc.sw1')[1][0]
R['dc_wide'] = dict(vomax=float(w['vop'].max()), vomin=float(w['vop'].min()), vodmax=float(w['vop,von'].max()), vodmin=float(w['vop,von'].min()))
R['dc_zoom'] = {k: m('2_dc.ms1', k) for k in ['vomax', 'vomin', 'vodmax', 'vodmin']}
vid = z['vinp']-z['vinn']; vod = z['vop,von']; k0 = np.argmin(np.abs(vid)); R['dc_slope'] = float((vod[k0+1]-vod[k0-1])/(vid[k0+1]-vid[k0-1]))
R['dc_slope_db'] = 20*math.log10(R['dc_slope']); R['dc_vop_at0'] = float(z['vop'][k0]); R['dc_von_at0'] = float(z['von'][k0])
for fn, keys in [('3_cmr.ma0', ['acm_in_db', 'adm_1k_in_db', 'adm_dc_in_db', 'cmrr_1k', 'cmrr_dcgain']), ('4_psrp.ma0', ['psp_in_db', 'psrrp_1k', 'psrrp_dcgain']),
                 ('5_psrn.ma0', ['psn_in_db', 'psrrn_1k', 'psrrn_dcgain'])]:
    for k in keys: R[k] = m(fn, k)
R['cl'] = {k: m('6_closed-ac.ma0', k) for k in ['dcgain_in_db', 'dcgain', 'peak_in_db', 'bw_3db']}
R['swing'] = {k: m('7_closed-swing.ms0', k) for k in ['vomax', 'vomin', 'vodmax', 'vodmin', 'vop_hi', 'vop_lo', 'vod_hi', 'vod_lo']}
lis = open(OUT + '8_closed-thd.lis', errors='replace').read()
th = re.findall(r'fourier components of transient response (\S+)(.*?)total harmonic distortion =\s*(\S+)\s*percent', lis, re.S)
R['thd'] = {}
for nm, body, pct in th:
    rows = re.findall(r'^\s*(\d)\s+(\S+)\s+(\S+)\s+(\S+)', body, re.M)
    R['thd'][nm] = dict(pct=float(pct), db=20*math.log10(float(pct)/100), fund=float(rows[0][2]), harm=[float(r[3]) for r in rows])
R['thd_meas'] = {k: m('8_closed-thd.mt0', k) for k in ['vopmax', 'vopmin', 'vop_pp', 'vod_pp']}
R['thd_sweep'] = json.load(open('fig/thd_sweep.json'))
sw = R['thd_sweep']; ok = [v for v, t in zip(sw['vod_pp'], sw['thd_diff_db']) if t < -60]; R['vswing_diff_thd60'] = max(ok)
ok = [v for v, t in zip(sw['vop_pp'], sw['thd_se_db']) if t < -60]; R['vswing_se_thd60'] = max(ok)
R['stepp'] = {k: float(v) for k, v in M['9_closed-stepp.mt0'][0].items()}; R['stepn'] = {k: float(v) for k, v in M['10_closed-stepn.mt0'][0].items()}
R['cmstep'] = {k: float(v) for k, v in M['11_closed-cmstep.mt0'][0].items()}; R['startup'] = {k: float(v) for k, v in M['12_closed-startup.mt0'][0].items()}
R['srp'] = R['stepp']['srp']/1e6; R['srn'] = R['stepn']['srn']/1e6
R['tsp_ns'] = R['stepp']['pos_settling']*1e9; R['tsn_ns'] = R['stepn']['neg_settling']*1e9
R['fom_s'] = R['unity_frequency']/1e6*10/(R['power']*1e3); R['fom_l'] = min(R['srp'], R['srn'])*10/(R['power']*1e3)
R['fom_l_avg'] = (R['srp']+R['srn'])/2*10/(R['power']*1e3)
# corners
def rd_meas(path):
    L = [l for l in open(path).read().splitlines()[2:] if l.strip()]
    toks = ' '.join(L).split(); n = len(toks)//2
    return dict(zip(toks[:n], toks[n:]))
C = {}
cd = '../sim/final/corners/'
for c in ['TT', 'SS', 'FF', 'SF', 'FS']:
    try:
        a = rd_meas(cd + f'1_ac_{c}.ma0'); sp = rd_meas(cd + f'9_closed-stepp_{c}.mt0'); sn = rd_meas(cd + f'10_closed-stepn_{c}.mt0')
        cm = rd_meas(cd + f'3_cmr_{c}.ma0'); pp = rd_meas(cd + f'4_psrp_{c}.ma0'); pn = rd_meas(cd + f'5_psrn_{c}.ma0')
        t = open(cd + f'8_closed-thd_{c}.lis', errors='replace').read(); thd = [float(x) for x in re.findall(r'total harmonic distortion =\s*([\d\.eE+-]+)\s*percent', t)]
        l = open(cd + f'1_ac_{c}.lis', errors='replace').read(); idd = abs(float(re.search(r'current\s+(-?\d\.\d+e[-+]\d+)', l).group(1)))
        C[c] = dict(cmrr_dc=float(cm['cmrr_dcgain']), gain=float(a['dcgain_in_db']), ugf=float(a['unity_frequency'])/1e6, pm=float(a['phase_margin']), cmrr=float(cm['cmrr_1k']), psrrp=float(pp['psrrp_1k']), psrrn=float(pn['psrrn_1k']),
                    thd=20*math.log10(thd[0]/100), srp=float(sp['srp'])/1e6, srn=float(sn['srn'])/1e6, tsp=float(sp['pos_settling'])*1e9, tsn=float(sn['neg_settling'])*1e9, idd=idd*1e6,
                    vop_lo=float(sp['init']), vop_hi=float(sp['final']))
    except Exception as e: print('corner', c, 'not ready:', repr(e)[:100])
R['corners'] = C
json.dump(R, open('results.json', 'w'), indent=1)
for k in ['idd', 'power', 'dcgain_in_db', 'unity_frequency', 'phase_margin', 'gain_margin', 'f180', 'f3db_open', 'dc_slope_db', 'cmrr_1k', 'psrrp_1k', 'psrrn_1k', 'srp', 'srn', 'tsp_ns', 'tsn_ns', 'fom_s', 'fom_l', 'fom_l_avg', 'vswing_diff_thd60', 'vswing_se_thd60', 'idd_closed']:
    print(k, R[k])
print(R['dc_wide'], R['dc_zoom'], R['dc_vop_at0']); print(R['corners'])

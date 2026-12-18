# -*- coding: utf-8 -*-
# builds report.html (A4 landscape) from results.json, op_open.json and the figures
import json, math, html, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import schem
R = json.load(open('results.json')); OP = json.load(open('op_open.json'))
SID = sys.argv[1] if len(sys.argv) > 1 else '（學號）'; NAME = sys.argv[2] if len(sys.argv) > 2 else '（姓名）'
def f2(x): return f'{x:.2f}'
def tbl(head, rows, cls=''):
    h = ''.join(f'<th>{c}</th>' for c in head)
    b = ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rows)
    return f'<table class="{cls}"><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table>'
def fig(name, cap, w='100%'):
    c = f'<figcaption>{cap}</figcaption>' if cap else ''
    return f'<figure><img src="fig/{name}" style="width:{w}">{c}</figure>'
P = []
def page(title, body):
    P.append(f'<section class="page"><h2>{title}</h2>{body}</section>')

pw = R['power']*1e6; idd = R['idd']*1e6
sp, sn, th, sw = R['stepp'], R['stepn'], R['thd'], R['swing']
thd_d = th['v(vop,von)']['db']; thd_s = th['v(vop)']['db']
swing_pct = (sw['vomax']-sw['vomin'])/R['vdd']*100
ugf = R['unity_frequency']/1e6

# ------------------------------------------------------------------ title
summary_rows = [
 ['Supply voltage', '&lt; 0.8 V (as low as possible)', '0.50 V'],
 ['Supply current', '&lt; 5 mA', f'{idd/1e3:.2f} mA（{f2(idd)} µA）'],
 ['DC gain', '&gt; 80 dB', f"{f2(R['dcgain_in_db'])} dB"],
 ['Unity-gain frequency (GBW)', '&gt; 1 MHz', f"{f2(ugf)} MHz"],
 ['Phase margin', '&gt; 45°', f"{f2(R['phase_margin'])}°"],
 ['CMRR / PSRR+ / PSRR− @ 1 kHz', '&gt; 80 dB', f"{f2(R['cmrr_1k'])} / {f2(R['psrrp_1k'])} / {f2(R['psrrn_1k'])} dB"],
 ['SR+ / SR− (single-ended)', '&gt; 1 V/µs', f"{f2(R['srp'])} / {f2(R['srn'])} V/µs"],
 ['THD @ 10 kHz, 60 % swing', '&lt; −60 dB', f'{f2(thd_d)} dB'],
 ['0.1 % settling time + / −', '&lt; 0.5 ms', f"{R['tsp_ns']:.2f} / {R['tsn_ns']:.2f} ns"],
]
P.append(f'''<section class="page title">
<div class="course">EE5230 Analog Circuit Design &nbsp;·&nbsp; Term Project</div>
<h1>A CMOS Low-Voltage Multi-Stage<br>Fully-Differential Op-Amp</h1>
<div class="tag">0.5-V three-stage fully-differential op-amp with nested-Miller compensation and feed-forward (CIC 0.18 µm)</div>
<div class="who">學號：{SID}　　姓名：{NAME}</div>
<div class="cols">
<div><h3>Index</h3>
<ol class="index">
<li><b>Schematic</b>：Sheet 1 元件與節點名稱、Sheet 2 元件尺寸與被動元件值、Sheet 3 節點電壓與支路電流、Sheet 4 測試電路</li>
<li><b>Simulation result of each specification</b>：1_ac、2_dc、3_cmr、4_psrp、5_psrn、6_closed-ac、7_closed-swing、8_closed-thd、9_closed-stepp、10_closed-stepn，以及額外檢查 11_closed-cmstep、12_closed-startup</li>
<li><b>Performance summary table</b></li>
<li><b>Design procedure and consideration</b>：A. 電路架構　B. 元件尺寸、電壓與電流準位　C. CMFB　D. 頻率補償</li>
<li><b>Discussion and conclusion</b></li>
</ol>
<p class="note">模擬條件：HSPICE、CIC 0.18 µm 虛擬製程（cic018.l，只使用 N_18／P_18）、TT、25 °C；每個輸出端負載為 10 kΩ ∥ 10 pF。本報告的數值四捨五入到小數兩位。</p></div>
<div><h3>主要結果</h3>{tbl(['Item', 'Specification', 'This work'], summary_rows, 'compact')}</div>
</div></section>''')

# ------------------------------------------------------------------ Part 1
page('Part 1. Schematic — Sheet 1：device names and node numbers',
     fig('sheet1.svg', '元件名稱（黑）與節點名稱（藍）和 op.sp 完全一致。p 側（右半）與 n 側（左半）對稱；下方為偏壓、n-well 偏壓與 CMFB。', '88%'))
page('Part 1. Schematic — Sheet 2：device dimensions and passive values',
     fig('sheet2.svg', '尺寸標示為 W/L（µm）×並聯數 m。單一元件的 W 都小於 100 µm（模型的寬度上限），較寬的元件以 m 並聯。', '88%'))
page('Part 1. Schematic — Sheet 3：node voltages and branch currents',
     fig('sheet3.svg', f'取自 1_ac.sp 的 .op 結果（開迴路測試電路，輸入共模 0.36 V，輸出共模由 CMFB 定在 0.25 V）。VDD 總電流 {f2(idd)} µA，其中 2 × 25.00 µA 流經兩個 10 kΩ 負載。', '88%'))
t4 = tbl(['測試檔', '電路', '輸入訊號', '分析', '量測項目'], [
 ['1_ac.sp', '(a)', 'vinp：ac 0.5∠0°；vinn：ac 0.5∠180°', '.op、.ac', 'DC gain、unity-gain frequency、phase margin'],
 ['2_dc.sp', '(a)', 'vinp／vinn = comon ± sweepv', '.dc（兩段）', '開迴路轉換曲線'],
 ['3_cmr.sp', '(a)', 'vinp = vinn：ac 1∠0°', '.ac', 'Acm、CMRR @ 1 kHz'],
 ['4_psrp.sp／5_psrn.sp', '(a)', 'vdd（或 vss）加 ac 1 V', '.ac', 'PSRR+、PSRR− @ 1 kHz'],
 ['6_closed-ac.sp', '(b)', 'vt1：ac 0.5∠0°；vt2：ac 0.5∠180°', '.op、.ac', '閉迴路增益、頻寬、peaking'],
 ['7_closed-swing.sp', '(b)', 'vt1／vt2 = incm ± sweepv', '.dc', '輸出擺幅'],
 ['8_closed-thd.sp', '(b)', '10 kHz 差動弦波', '.tran、.four', 'THD @ 10 kHz'],
 ['9_closed-stepp.sp／10_closed-stepn.sp', '(b)', '差動步階（單端 0.10 ↔ 0.40 V）', '.tran', 'SR±、0.1 % settling time'],
 ['11_closed-cmstep.sp／12_closed-startup.sp', '(b)', 'vocm 步階／電源由 0 V 上升', '.tran', 'CMFB 穩定度、開機收斂（額外檢查）'],
], 'compact small')
page('Part 1. Schematic — Sheet 4：test circuits',
     fig('sheet4.svg', '', '72%') + f'''<div class="cols" style="grid-template-columns:40% 1fr"><div class="text">
<p><b>(a) 開迴路：</b>兩個輸入直接接電壓源，直流準位為運放的輸入共模 comon = 0.36 V；負載 rload = 10 kΩ、cload = 10 pF 接在 vop、von 與地之間。3_cmr／4_psrp／5_psrn 另外放一顆相同的運放（xdm，差動驅動），用來在同一個檔案內算出 1 kHz 的 Adm。</p>
<p><b>(b) 閉迴路（inverting type）：</b>rtest1–rtest4 = 20 kΩ（題目的 R1 = R2），閉迴路增益為 1。0.5 V 下輸出共模（0.25 V）低於運放需要的輸入共模（0.36 V），所以在兩個虛接地點各加 ra／rb = 23.3 kΩ 接到 VDD，把虛接地共模拉到 0.36 V；訊號源共模 incm = 0.35 V。回授因子 β 因此由 0.50 降為 0.35。</p></div><div>{t4}</div></div>''')

# ------------------------------------------------------------------ Part 2
def two(left, right, wl='37%'):
    return f'<div class="split" style="grid-template-columns:{wl} 1fr"><div>{left}</div><div>{right}</div></div>'
def setup(rows): return '<h3>Test circuit 設定</h3>' + tbl(['項目', '設定', '說明'], rows, 'compact small')
def meas(rows): return '<h3>.meas 量得之數據</h3>' + tbl(['名稱', '數值', '說明'], rows, 'compact small')

page('Part 2. Simulation results — 1_ac.sp：DC gain、unity-gain frequency、phase margin', two(
 setup([['vinp', 'dc comon ac 0.5 0', '正輸入，差動訊號的一半'], ['vinn', 'dc comon ac 0.5 180', '負輸入，反相；差動輸入共 1 V'],
        ['comon', '0.36 V', '運放輸入共模'], ['負載', '10 kΩ ∥ 10 pF', '每個輸出各一組，接地'], ['分析', '.op、.ac dec 100 1 1g', '']]) +
 meas([['dcgain_in_db', f"{f2(R['dcgain_in_db'])} dB", '1 Hz 的差動增益'], ['dcgain', f"{f2(R['dcgain'])} V/V", ''],
       ['unity_frequency', f"{f2(ugf)} MHz", '增益 = 0 dB 的頻率'], ['phase', f"{f2(R['phase'])}°", 'unity-gain frequency 的相位'],
       ['phase_margin', f"{f2(R['phase_margin'])}°", '180° + phase'], ['gain_1k_in_db', f"{f2(R['gain_1k_in_db'])} dB", '1 kHz 的增益'],
       ['gain margin', f"{f2(R['gain_margin'])} dB", f"相位 −180° 在 {f2(R['f180']/1e6)} MHz（由波形讀出）"],
       ['I(vdd)', f'{f2(idd)} µA', f'.op；功耗 = 0.5 V × I(vdd) = {f2(pw)} µW']]) +
 f'''<p>DC gain {f2(R['dcgain_in_db'])} dB（&gt; 80 dB）、unity-gain frequency {f2(ugf)} MHz（&gt; 1 MHz）、phase margin {f2(R['phase_margin'])}°（&gt; 45°），三項都符合規格。主極點在 {f2(R['f3db_open'])} Hz，之後以 −20 dB/dec 下降到 0 dB；10 MHz 以上的轉折來自第二、三級的非主極點。</p>''',
 fig('f1_ac.png', '開迴路頻率響應（上：增益，下：相位）', '96%')))

dw, dz = R['dc_wide'], R['dc_zoom']
page('Part 2. Simulation results — 2_dc.sp：open-loop DC transfer curve', fig('f2_dc.png', '', '84%') + f'''<div class="cols"><div>
{setup([['vinp／vinn', 'comon ± sweepv', '差動輸入 = 2 × sweepv'], ['第一段', '.dc sweepv -0.1 0.1 0.5m', '差動輸入 −200 mV 到 +200 mV'], ['第二段', '.dc sweepv -40u 40u 0.2u', '放大交越點附近（±80 µV）']])}</div><div>
{meas([['vomax／vomin（第一段）', f"{f2(dw['vomax'])} V／{f2(dw['vomin'])} V", '單端輸出的最大、最小值'], ['vodmax／vodmin（第一段）', f"{f2(dw['vodmax'])} V／{f2(dw['vodmin'])} V", '差動輸出'],
       ['交越點輸出', f"vop = von = {f2(R['dc_vop_at0'])} V", '輸入差為 0 時，等於 vocm'], ['交越點斜率', f"{f2(R['dc_slope'])} V/V（{f2(R['dc_slope_db'])} dB）", '與 1_ac 的 DC gain 相符']])}</div></div>
<p>增益約 3.2 萬倍，所以第一段掃描看起來像理想比較器；第二段把範圍縮到 ±80 µV 才看得到線性區。輸入差為 0 時兩個輸出都在 {f2(R['dc_vop_at0'])} V，沒有系統性的輸入偏移，CMFB 也把輸出共模定在 vocm。交越點斜率換算成 {f2(R['dc_slope_db'])} dB，和 .ac 的 DC gain 一致。開迴路下輸出可到 {f2(dw['vomin'])} V 與 {f2(dw['vomax'])} V，幾乎是 rail-to-rail。</p>''')

page('Part 2. Simulation results — 3_cmr.sp：CMRR', fig('f3_cmr.png', '', '82%') + f'''<div class="cols"><div>
{setup([['vinp、vinn', 'dc comon ac 1 0', '兩輸入同相，共模輸入 1 V'], ['xdm', '第二顆 my_op，差動驅動', '提供同頻率的 Adm'], ['分析', '.ac dec 100 1 1g', '']])}</div><div>
{meas([['acm_in_db', f"{f2(R['acm_in_db'])} dB", '1 kHz 的共模增益 v(vop)/vic'], ['adm_1k_in_db', f"{f2(R['adm_1k_in_db'])} dB", '1 kHz 的差動增益'],
       ['cmrr_1k', f"{f2(R['cmrr_1k'])} dB", 'Adm(1 kHz) − Acm(1 kHz)'], ['cmrr_dcgain', f"{f2(R['cmrr_dcgain'])} dB", 'DC gain − Acm(1 kHz)，參考報告的算法']])}</div></div>
<p>以同一頻率的增益相除，CMRR @ 1 kHz = {f2(R['cmrr_1k'])} dB（&gt; 80 dB）。若照參考報告用 DC gain 減去 Acm，則為 {f2(R['cmrr_dcgain'])} dB；兩者相差的 {f2(R['dcgain_in_db']-R['gain_1k_in_db'])} dB 是因為 1 kHz 已經高於主極點（{f2(R['f3db_open'])} Hz），本報告以較嚴格的前者為準。單端的共模增益不低（{f2(R['acm_in_db'])} dB），因為尾電流源只有 0.08 V 的 Vds、輸出阻抗小，共模訊號主要靠 CMFB 迴路壓下來。這裡量的是單端輸出 v(vop)；電路完全對稱時，共模輸入不會產生差動輸出。</p>''')

page('Part 2. Simulation results — 4_psrp.sp & 5_psrn.sp：PSRR+、PSRR−', fig('f45_psr.png', '', '82%') + f'''<div class="cols"><div>
{setup([['4_psrp：vdd', 'dc supplyp ac 1 0', '正電源加 1 V 交流'], ['5_psrn：vss', 'dc supplyn ac 1 0', '負電源（地）加 1 V 交流'], ['vinp、vinn', 'dc comon', '輸入固定'], ['xdm', '第二顆 my_op，電源不加交流', '提供 Adm']])}</div><div>
{meas([['psp_in_db', f"{f2(R['psp_in_db'])} dB", '1 kHz 的 v(vop)/vdd'], ['psrrp_1k', f"{f2(R['psrrp_1k'])} dB", f"Adm(1 kHz) − psp；以 DC gain 計為 {f2(R['psrrp_dcgain'])} dB"],
       ['psn_in_db', f"{f2(R['psn_in_db'])} dB", '1 kHz 的 v(vop)/vss'], ['psrrn_1k', f"{f2(R['psrrn_1k'])} dB", f"Adm(1 kHz) − psn；以 DC gain 計為 {f2(R['psrrn_dcgain'])} dB"]])}</div></div>
<p>PSRR+ = {f2(R['psrrp_1k'])} dB、PSRR− = {f2(R['psrrn_1k'])} dB（@ 1 kHz，皆 &gt; 80 dB）。和 CMRR 一樣，這裡量的是單端輸出對電源的增益。PSRR+ 比 PSRR− 差，因為偏壓電阻 RB、n-well 分壓 RW1／RW2 與 PMOS 輸出管都以 VDD 為參考。1 MHz 以上兩條電源增益曲線出現峰值，是 CMFB 迴路增益下降後，電源經輸出級直接耦合到輸出造成的。</p>''')

cl = R['cl']
page('Part 2. Simulation results — 6_closed-ac.sp：closed-loop frequency response', two(
 setup([['vt1', 'dc incm ac 0.5 0', '經 rtest2 接到 vinp'], ['vt2', 'dc incm ac 0.5 180', '經 rtest1 接到 vinn'], ['rtest1–4', '20 kΩ', 'R1 = R2，增益 1'],
        ['ra、rb', '23.3 kΩ 接 VDD', '把虛接地共模拉到 0.36 V'], ['incm', '0.35 V', '訊號源共模'], ['.nodeset', 'v(vop) = v(von) = vocm', '給 .op 正確的起始點']]) +
 meas([['dcgain', f"{cl['dcgain']:.4f} V/V（{f2(cl['dcgain_in_db'])} dB）", '低頻閉迴路增益'], ['peak_in_db', f"{f2(cl['peak_in_db'])} dB", '最大值等於低頻值，沒有 peaking'],
       ['bw_3db', f"{f2(cl['bw_3db']/1e6)} MHz", '−3 dB 頻寬'], ['I(vdd)', f"{f2(R['idd_closed']*1e6)} µA", '.op，含 ra、rb 的電流']]) +
 f'''<p>閉迴路增益 {cl['dcgain']:.4f}（誤差約 0.01 %，來自有限的迴路增益），頻率響應沒有 peaking，−3 dB 頻寬 {f2(cl['bw_3db']/1e6)} MHz。低頻增益留到小數四位，是為了看出這個誤差。</p>''',
 fig('f6_clac.png', '閉迴路頻率響應 v(vop,von)/v(test1,test2)', '96%')))

page('Part 2. Simulation results — 7_closed-swing.sp：output swing', fig('f7_swing.png', '', '82%') + f'''<div class="cols"><div>
{setup([['vt1／vt2', 'incm ± sweepv', '差動輸入 = 2 × sweepv'], ['分析', '.dc sweepv -0.25 0.25 1m', '差動輸入 −0.5 V 到 +0.5 V']])}
<p>閉迴路下單端輸出可由 {f2(sw['vomin'])} V 擺到 {f2(sw['vomax'])} V，共 {f2(sw['vomax']-sw['vomin'])} V，為電源電壓的 {f2(swing_pct)} %（規格 &gt; 60 %）。在規格要求的 60 % 範圍（0.10–0.40 V）內轉換曲線是直線。</p></div><div>
{meas([['vomax／vomin', f"{f2(sw['vomax'])} V／{f2(sw['vomin'])} V", '單端輸出範圍'], ['vodmax／vodmin', f"{f2(sw['vodmax'])} V／{f2(sw['vodmin'])} V", '差動輸出範圍'],
       ['vop_hi／vop_lo', f"{f2(sw['vop_hi'])} V／{f2(sw['vop_lo'])} V", '差動輸入 ±0.30 V 時的 vop'], ['vod_hi／vod_lo', f"{f2(sw['vod_hi'])} V／{f2(sw['vod_lo'])} V", '同上，差動輸出']])}
<p>輸出失真低於 −60 dB 的範圍才算有效擺幅，這部分在 8_closed-thd.sp 以 THD 對擺幅的掃描確認。</p></div></div>''')

hrows = [[str(i+1), f'{(i+1)*10} kHz', f"{20*math.log10(max(th['v(vop)']['harm'][i], 1e-12)):.2f}", f"{20*math.log10(max(th['v(vop,von)']['harm'][i], 1e-12)):.2f}"] for i in range(1, 9)]
tm = R['thd_meas']
page('Part 2. Simulation results — 8_closed-thd.sp：THD @ 10 kHz', fig('f8_thd.png', '', '78%') + f'''<div class="cols c3"><div>
{setup([['vt1', "sin(incm 'amp/2' 10k)", '振幅 0.15 V'], ['vt2', '同上，相位 180°', ''], ['amp', "0.6 × supplyp = 0.30 V", '單端輸出峰對峰值'],
        ['分析', '.tran 10n 500u、.four 10k', '取最後一個週期'], ['.option', 'runlvl=6 accurate delmax=10n reltol=1e-5', '降低數值雜訊']])}</div><div>
{meas([['vop_pp', f"{f2(tm['vop_pp'])} V", f"單端輸出（{f2(tm['vopmin'])}–{f2(tm['vopmax'])} V）"], ['vod_pp', f"{f2(tm['vod_pp'])} V", '差動輸出峰對峰'],
       ['THD of v(vop,von)', f"{th['v(vop,von)']['pct']:.5f} % = {f2(thd_d)} dB", '差動輸出'], ['THD of v(vop)', f"{th['v(vop)']['pct']:.5f} % = {f2(thd_s)} dB", '單端輸出']])}
<p>單端輸出擺幅 0.30 Vpp（60 % VDD）時，差動輸出 THD = {f2(thd_d)} dB，單端輸出 THD = {f2(thd_s)} dB，都低於 −60 dB。單端輸出以二次諧波為主；差動輸出的偶次諧波互相抵消，只剩奇次。百分比保留五位小數，以免顯示成 0.00。</p></div><div>
{tbl(['諧波', '頻率', 'v(vop) (dBc)', 'v(vop,von) (dBc)'], hrows, 'compact small num')}</div></div>''')

srow = [[f2(a), f2(b), f2(c), f2(d)] for a, b, c, d in zip(R['thd_sweep']['vop_pp'], R['thd_sweep']['vod_pp'], R['thd_sweep']['thd_se_db'], R['thd_sweep']['thd_diff_db'])]
vsd = R['vswing_diff_thd60']; vss_ = R['vswing_se_thd60']
page('Part 2. Simulation results — 8_closed-thd.sp（續）：THD 對輸出擺幅', two(
 tbl(['單端擺幅 (Vpp)', '差動擺幅 (Vpp)', '單端 THD (dB)', '差動 THD (dB)'], srow, 'compact small num') +
 f'''<p>把 8_closed-thd.sp 的 amp 由 0.30 V 掃到 0.48 V。差動輸出在擺幅 {f2(vsd)} Vpp（單端 {f2(vsd/2)} Vpp，{f2(vsd/2/R['vdd']*100)} % VDD）以內 THD 都低於 −60 dB；單端輸出則到 {f2(vss_)} Vpp（{f2(vss_/R['vdd']*100)} % VDD）為止。</p>
<p>差動擺幅超過 0.88 Vpp 後 THD 急速變差：輸出接近電源軌時 M31、M32 的 Vds 只剩幾十 mV，離開飽和區，迴路增益下降。summary.xlsx 的「Vswing.diff for THD&lt;−60dB」填 {f2(vsd)} V。</p>''',
 fig('f8b_thd_swing.png', 'THD 對差動輸出擺幅（10 kHz，VDD = 0.5 V）', '92%'), '42%'))

def steppage(key, d, nm, sgn):
    s = '+' if sgn > 0 else '−'; pre = 'pos' if sgn > 0 else 'neg'; srk = 'srp' if sgn > 0 else 'srn'
    over = abs(d['overshoot']-d['final'])/abs(d['final']-d['init'])*100
    lo, hi = ('0.10', '0.40') if sgn > 0 else ('0.40', '0.10')
    pw_txt = 'pwl：incm ∓ amp/2 → incm ± amp/2' if sgn > 0 else 'pwl：incm ± amp/2 → incm ∓ amp/2'
    page(f'Part 2. Simulation results — {nm}：SR{s}、settling time{s}', fig(key, '', '80%') + f'''<div class="cols"><div>
{setup([['vt1／vt2', pw_txt, f'單端輸出由 {lo} V 到 {hi} V（60 % VDD）'], ['td', '2 µs，轉換時間 1 ns', '步階時間點'],
        ['分析', '.tran 0.5n 20u 0.1u 100u', 'final 取 100 µs 的值'], ['.option', 'runlvl=6 accurate delmax=1n', '最大時間步長 1 ns']])}
<p>SR{s} = {f2(d[srk]/1e6)} V/µs（&gt; 1 V/µs）；0.1 % settling time = {d[pre+'_settling']*1e9:.2f} ns = {d[pre+'_settling']*1e3:.5f} ms（規格 &lt; 0.5 ms）。安定時間取輸出最後一次進入終值 ±0.30 mV 範圍的時間（上、下限兩者中較晚的一個）。最大時間步長改為 0.5 ns 或 2 ns 時，SR 與安定時間的變化都小於 0.1 %。</p></div><div>
{meas([['init／final', f"{f2(d['init'])} V／{f2(d['final'])} V", 'vop 的初值與終值'], ['hlimit／llimit', f"{d['hlimit']*1e3:.2f} mV／{d['llimit']*1e3:.2f} mV", '終值 ± 0.1 % × 步階（±0.30 mV）'],
       [f'{srk}_time', f"{d[srk+'_time']*1e9:.2f} ns", '10 % 到 90 % 的時間'], [srk, f"{f2(d[srk]/1e6)} V/µs", f"0.8 × 0.30 V ÷ {srk}_time（單端）"],
       [f'{srk}_diff', f"{f2(d[srk+'_diff']/1e6)} V/µs", '差動輸出的 slew rate'], [f'{pre}_settling', f"{d[pre+'_settling']*1e9:.2f} ns", '最後一次離開 ±0.1 % 範圍的時間 − td'],
       ['overshoot', f"{f2(over)} %", f"峰值 {d['overshoot']:.4f} V"]])}</div></div>''')
steppage('f9_stepp.png', sp, '9_closed-stepp.sp', +1)
steppage('f10_stepn.png', sn, '10_closed-stepn.sp', -1)

cm, su = R['cmstep'], R['startup']
page('Part 2. Simulation results — 11_closed-cmstep.sp（額外檢查）：CMFB 迴路的步階響應', fig('f11_cmstep.png', '', '82%') + f'''<div class="cols"><div>
{setup([['vocm', 'pwl：0.25 → 0.27 → 0.25 V', '共模參考電壓 20 mV 步階'], ['vt1／vt2', 'incm ± 0.10 V', '同時維持 0.20 V 的差動輸出'], ['分析', '.tran 1n 22u，delmax=2n', '']])}</div><div>
{meas([['cm_init／cm_final', f"{cm['cm_init']*1e3:.2f} mV／{cm['cm_final']*1e3:.2f} mV", '輸出共模 (vop+von)/2'], ['cm_overshoot_pct', f"{f2(cm['cm_overshoot_pct'])} %", '共模過衝'],
       ['vod_dev', f"{cm['vod_dev']*1e3:.2f} mV", '差動輸出在整段時間內的變動（峰對峰）']])}</div></div>
<p>AC 分析與差動步階看不到共模迴路的穩定度，所以另外對 vocm 打一個步階。輸出共模由 {cm['cm_init']*1e3:.2f} mV 到 {cm['cm_final']*1e3:.2f} mV，過衝 {f2(cm['cm_overshoot_pct'])} %，約 1 µs 內安定，沒有振盪；差動輸出只被擾動 {cm['vod_dev']*1e3:.2f} mV。20 mV 的參考步階換到 {(cm['cm_final']-cm['cm_init'])*1e3:.2f} mV 的共模變化，差的部分是共模迴路增益有限造成的靜態誤差。</p>''')
page('Part 2. Simulation results — 12_closed-startup.sp（額外檢查）：開機收斂', fig('f12_startup.png', '', '82%') + f'''<div class="cols"><div>
{setup([['vdd、vocm、vt1、vt2', 'pwl：0 → 設定值，100 µs', '電源與訊號源一起由 0 V 上升'], ['.ic', 'v(vop) = v(von) = 0', '節點由 0 V 開始'], ['分析', '.tran 20n 300u uic，delmax=20n', '']])}</div><div>
{meas([['vop_end／von_end', f"{su['vop_end']*1e3:.2f} mV／{su['von_end']*1e3:.2f} mV", '299 µs 的輸出'], ['vx_end', f"{su['vx_end']*1e3:.2f} mV", '虛接地（運放輸入）共模'], ['idd_end', f"{abs(su['idd_end'])*1e6:.2f} µA", 'VDD 電流']])}</div></div>
<p>閉迴路的 .op 在沒有起始條件時，曾收斂到輸出貼近 0 V 的另一組直流解，所以用電源斜坡確認它不是真正會卡住的狀態：電源在 100 µs 內由 0 V 上升後，兩個輸出都回到 {su['vop_end']*1e3:.2f} mV，虛接地在 {su['vx_end']*1e3:.2f} mV，電流 {abs(su['idd_end'])*1e6:.2f} µA，和 .op 的正常工作點相同。</p>''')

# ------------------------------------------------------------------ Part 3
ok = '<span class="ok">符合</span>'
prow = [
 ['Technology', '0.18 µm', 'CIC 0.18 µm（cic018.l，N_18／P_18）', ''],
 ['Load (each output)', '10 kΩ ∥ 10 pF', '10 kΩ ∥ 10 pF', ''],
 ['Supply voltage', '&lt; 0.8 V，越低越好', '0.50 V', ok],
 ['Supply current', '&lt; 5 mA', f'{idd/1e3:.2f} mA（{f2(idd)} µA，含負載電流 50.00 µA）', ok],
 ['Power', '—', f'{f2(pw)} µW', ''],
 ['DC gain', '&gt; 80 dB', f"{f2(R['dcgain_in_db'])} dB", ok],
 ['Unity-gain frequency (GBW)', '&gt; 1 MHz', f"{f2(ugf)} MHz", ok],
 ['Phase margin', '&gt; 45°', f"{f2(R['phase_margin'])}°（gain margin {f2(R['gain_margin'])} dB）", ok],
 ['CMRR @ 1 kHz', '&gt; 80 dB', f"{f2(R['cmrr_1k'])} dB（以 DC gain 計：{f2(R['cmrr_dcgain'])} dB）", ok],
 ['PSRR+ @ 1 kHz', '&gt; 80 dB', f"{f2(R['psrrp_1k'])} dB（以 DC gain 計：{f2(R['psrrp_dcgain'])} dB）", ok],
 ['PSRR− @ 1 kHz', '&gt; 80 dB', f"{f2(R['psrrn_1k'])} dB（以 DC gain 計：{f2(R['psrrn_dcgain'])} dB）", ok],
 ['Single-ended output swing', '&gt; 60 % of supply', f"{f2(sw['vomax']-sw['vomin'])} Vpp = {f2(swing_pct)} %（THD &lt; −60 dB 的範圍：{f2(vsd/2)} Vpp = {f2(vsd/2/R['vdd']*100)} %）", ok],
 ['SR+ (10–90 %, single-ended)', '&gt; 1 V/µs', f"{f2(R['srp'])} V/µs（差動 {f2(sp['srp_diff']/1e6)} V/µs）", ok],
 ['SR− (10–90 %, single-ended)', '&gt; 1 V/µs', f"{f2(R['srn'])} V/µs（差動 {f2(sn['srn_diff']/1e6)} V/µs）", ok],
 ['THD @ 10 kHz（60 % swing）', '&lt; −60 dB', f'{f2(thd_d)} dB（差動）；{f2(thd_s)} dB（單端）', ok],
 ['0.1 % settling time +', '&lt; 0.5 ms', f"{R['tsp_ns']:.2f} ns", ok],
 ['0.1 % settling time −', '&lt; 0.5 ms', f"{R['tsn_ns']:.2f} ns", ok],
 ['FoM<sub>S</sub> = GBW·C<sub>L</sub>/Power', '—', f"{f2(R['fom_s'])} MHz·pF/mW", ''],
 ['FoM<sub>L</sub> = SR·C<sub>L</sub>/Power', '—', f"{f2(R['fom_l'])} (V/µs)·pF/mW（SR 取較小的 SR−）", ''],
]
page('Part 3. Performance summary table', tbl(['Design items', 'Specification', 'My work', ''], prow, 'compact perf') +
 f'''<p class="note">FoM 的計算：C<sub>L</sub> = 10 pF（單一輸出的負載電容）；Power = VDD × I(vdd) = 0.5 V × {f2(idd)} µA = {pw/1e3:.5f} mW，取自開迴路測試電路的 .op，包含流過兩個 10 kΩ 負載的 50.00 µA。FoM<sub>S</sub> = {f2(ugf)} × 10 ÷ {pw/1e3:.5f} = {f2(R['fom_s'])}；FoM<sub>L</sub> = {R['srn']:.4f} × 10 ÷ {pw/1e3:.5f} = {f2(R['fom_l'])}（若取 SR+ 與 SR− 的平均則為 {f2(R['fom_l_avg'])}）。功耗以 mW 表示時小數兩位只剩 0.06，所以算式中保留五位。</p>''')

# ------------------------------------------------------------------ Part 4
mos = OP['mos']
def g(n, k): return mos[n][k]
gm1 = g('m1', 'gm'); RDv = 8e3; deg = 1 + gm1*RDv/2; Gm1 = gm1/deg
gmx = g('mx1', 'gm')
go1_nox = g('m1', 'gds')/deg + g('m3', 'gds') + g('mx1', 'gds'); go1 = go1_nox - gmx; A1 = Gm1/go1
go2 = g('m24p', 'gds') + g('m23p', 'gds'); A2 = g('m21p', 'gm')*(g('m24p', 'gm')/g('m22p', 'gm'))/go2
go3 = g('m31p', 'gds') + g('m32p', 'gds') + 1/10e3 + 1/300e3; A3 = g('m31p', 'gm')/go3
Atot = 20*math.log10(A1*A2*A3)
gbw_est = Gm1/(2*math.pi*2e-12)/1e6; sr_est = abs(g('mt1', 'id'))/2e-12/1e6
sr_nodeg = 2*math.pi*R['unity_frequency']*abs(g('m1', 'id'))/gm1/1e6
p2 = g('m21p', 'gm')/(2*math.pi*0.65e-12)/1e6; p3 = g('m31p', 'gm')/(2*math.pi*10e-12)/1e6
gmea = g('me1', 'gm'); Gmea = gmea/(1+gmea*90e3)
N = OP['nodes']; nw = N['nw']; ibody = (OP['res']['rw2']['current']-OP['res']['rw1']['current'])*1e6
over_p = abs(sp['overshoot']-sp['final'])/abs(sp['final']-sp['init'])*100
page('Part 4. Design procedure and consideration — A. Circuit structure', f'''<div class="cols text"><div>
<h3>A-1　先決定電源電壓</h3>
<p>題目要求電源電壓越低越好。先用 cic018.l 掃 N_18、P_18 的臨界電壓：P_18 在零基底偏壓下 |Vth| 約 0.50 V；N_18 隨通道長度增加而下降，L = 0.5 µm 約 0.45 V，L = 2 µm 約 0.35 V，L = 4 µm 約 0.33 V（reverse short-channel effect）。0.5 V 的電源只比一個 Vth 高一點，電晶體只能操作在弱反轉區（|Vgs| ≈ 0.28–0.36 V、Vdsat ≈ 0.04–0.06 V），每條支路最多疊兩到三顆元件。我把目標定在 VDD = 0.5 V，並用兩個方法降低臨界電壓：</p>
<ul><li><b>PMOS forward body bias：</b>所有 PMOS 的 n-well 接到 RW1／RW2 分壓得到的節點 nw（{f2(nw)} V），source–body 順偏 {f2(0.5-nw)} V，|Vth| 由 0.50 V 降到 {f2(abs(g('m3','vth')))} V。電源只有 0.5 V，不足以讓寄生 PNPN 導通，沒有 latch-up 的疑慮；代價是接面順偏電流，25 °C 下全部 PMOS 合計 {f2(ibody)} µA，由分壓電阻吸收。</li>
<li><b>NMOS 用長通道：</b>輸入對、電流源與偏壓用 L = 2 µm，第二級電流源用 L = 4 µm，同時得到較低的 Vth 與較高的輸出阻抗。</li></ul>
<h3>A-2　為什麼要三級</h3>
<p>弱反轉區的 gm/ID 固定在 21–30 V<sup>−1</sup>，又不能疊接（cascode），單級增益只有 35–40 dB；輸出級還要推 10 kΩ，增益更低。要超過 80 dB 至少需要三級。各級增益由 .op 的小訊號參數估算如下：</p>
{tbl(['級', '算式', '估算'], [
 ['第一級', f'Gm1 / go1，Gm1 = gm1/(1 + gm1·RD/2) = {Gm1*1e6:.2f} µS', f'{f2(A1)} V/V（{f2(20*math.log10(A1))} dB）'],
 ['第二級', 'gm21·(gm24/gm22) / (gds24 + gds23)', f'{f2(A2)} V/V（{f2(20*math.log10(A2))} dB）'],
 ['第三級', 'gm31 / (gds31 + gds32 + 1/RL + 1/RS)', f'{f2(A3)} V/V（{f2(20*math.log10(A3))} dB）'],
 ['合計', '', f"{f2(Atot)} dB（模擬 {f2(R['dcgain_in_db'])} dB）"]], 'compact small')}
<p>估算 GBW = Gm1/(2π·CM1) = {f2(gbw_est)} MHz、SR = I<sub>tail</sub>/CM1 = {f2(sr_est)} V/µs；模擬值為 {f2(ugf)} MHz 與 {f2(R['srp'])}／{f2(R['srn'])} V/µs，差距來自 o1 節點的寄生電容，以及內層補償電容 CM2 也要充放電。</p>
</div><div>
<h3>A-3　各級的選擇</h3>
<ul>
<li><b>第一級：</b>NMOS 輸入對 M1／M2，PMOS 負載 M3／M4 的閘極由 CMFB 控制。尾電流源分成 MT1、MT2 兩顆，中間接 RD = 8 kΩ 做 source degeneration。弱反轉區的 gm 只由電流決定，GBW = Gm1/(2π·CM1) 與 SR = I<sub>tail</sub>/CM1 被綁在一起：不加 RD 的話，GBW {f2(ugf)} MHz 對應的 SR 只有 2π·GBW·(ID/gm) = {f2(sr_nodeg)} V/µs，幾乎沒有餘裕。加 RD 把 Gm1 由 {gm1*1e6:.2f} µS 降到 {Gm1*1e6:.2f} µS 而不減少尾電流，SR 的上限就提高為 {f2(deg)} 倍。</li>
<li><b>Cross-coupled pair MX1／MX2：</b>接在第一級輸出的小 NMOS（0.5/4），提供 −gmx = −{gmx*1e6:.2f} µS 的負電導，抵消第一級輸出電導（{go1_nox*1e6:.2f} µS）的 {gmx/go1_nox*100:.2f} %，讓第一級增益多 {f2(20*math.log10(go1_nox/go1))} dB。只抵消一部分是刻意的：W 加到 1 µm 時幾乎完全抵消（增益衝到 118 dB，對製程變異太敏感），1.5 µm 就過度抵消變成正回授，所以留在 0.5 µm。</li>
<li><b>第二級：</b>NMOS 共源極 M21 加 PMOS 電流鏡 M22／M24，由 NMOS 電流源 M23 當負載。訊號經過電流鏡後不反相，三級合起來只在輸出級反相一次，兩個 Miller 電容才都形成負回授。</li>
<li><b>第三級：</b>PMOS 共源極 M31（80/0.2 ×6）推動負載，下方 NMOS M32 的閘極直接接第一級輸出 o1。M32 一方面是輸出級的電流源，一方面形成跨過第二、三級的 feed-forward 路徑（gmf = {g('m32p','gm')*1e3:.2f} mS），使輸出級成為 push-pull，下拉電流不受固定偏壓限制。</li>
<li><b>偏壓：</b>RB = 200 kΩ 與二極體接法的 MB1 產生約 1 µA 的參考電流（節點 nb），MB2／MB3 再產生 PMOS 電流源的偏壓 pb。尾電流源、M23 與誤差放大器的電流源都是 MB1 的鏡像。</li>
</ul>
</div></div>''')

order = ['m1', 'm3', 'mt1', 'mx1', 'm21p', 'm22p', 'm24p', 'm23p', 'm31p', 'm32p', 'mb1', 'mb2', 'mb3', 'ml1', 'me0a', 'me1', 'me3']
alias = {'m1': 'M1, M2', 'm3': 'M3, M4', 'mt1': 'MT1, MT2', 'mx1': 'MX1, MX2', 'm21p': 'M21P/N', 'm22p': 'M22P/N', 'm24p': 'M24P/N', 'm23p': 'M23P/N', 'm31p': 'M31P/N', 'm32p': 'M32P/N',
         'mb1': 'MB1', 'mb2': 'MB2', 'mb3': 'MB3', 'ml1': 'ML1, ML2', 'me0a': 'ME0A, ME0B', 'me1': 'ME1, ME2', 'me3': 'ME3, ME4'}
def wl(n):
    d = schem.DEV[n.upper()]; return f"{d['w'].rstrip('u')}/{d['l'].rstrip('u')}" + (f" ×{d['m']}" if d['m'] != '1' else '')
orow = [[alias[n], 'P_18' if g(n, 'id') < 0 else 'N_18', wl(n), f2(abs(g(n, 'id'))*1e6), f2(abs(g(n, 'vgs'))), f2(abs(g(n, 'vds'))), f2(abs(g(n, 'vth'))), f2(abs(g(n, 'vdsat'))),
         f2(g(n, 'gm')*1e6), f2(g(n, 'gds')*1e6), f2(g(n, 'gm')/abs(g(n, 'id')))] for n in order]
page('Part 4. Design procedure and consideration — B. Device values, voltage and current levels', f'''<div class="cols text" style="grid-template-columns:minmax(0,58%) minmax(0,1fr)"><div>
{tbl(['元件', '模型', 'W/L (µm)', '|ID| (µA)', '|Vgs| (V)', '|Vds| (V)', '|Vth| (V)', 'Vdsat (V)', 'gm (µS)', 'gds (µS)', 'gm/ID (1/V)'], orow, 'compact small num tight')}
<p class="note">取自 1_ac.sp 的 .op（TT、25 °C）。除了 MX1／MX2 以外，所有元件 |Vgs| &lt; |Vth|，在弱反轉區；除了尾電流源 MT1／MT2（Vds = 0.08 V）以外，Vds 都有 0.10 V（約 4·U<sub>T</sub>）以上，處於飽和區。</p>
<h3>B-3　電流分配（合計 {f2(idd)} µA）</h3>
{tbl(['區塊', '電流 (µA)', '說明'], [
 ['偏壓 RB／MB1、MB2／MB3', f"{f2(OP['res']['rb']['current']*1e6)} + {f2(abs(g('mb3','id'))*1e6)}", 'RB = 200 kΩ 產生約 1 µA 的參考電流'],
 ['n-well 分壓 RW1', f"{f2(OP['res']['rw1']['current']*1e6)}", f'另有 {f2(ibody)} µA 的 PMOS 接面順偏電流流入 nw'],
 ['第一級 M3、M4', f"2 × {f2(abs(g('m3','id'))*1e6)}", f"尾電流 2 × {f2(g('mt1','id')*1e6)}，決定 SR"],
 ['第二級 M22、M24（兩側）', f"2 × ({f2(abs(g('m22p','id'))*1e6)} + {f2(abs(g('m24p','id'))*1e6)})", 'gm21 決定內層迴路的極點'],
 ['第三級 M31（兩側）', f"2 × {f2(abs(g('m31p','id'))*1e6)}", f"每側 25.00 µA 流入 10 kΩ 負載，{f2(g('m32p','id')*1e6)} µA 流入 M32"],
 ['CMFB：ML1、ML2、ME3、ME4', f"2 × {f2(abs(g('ml1','id'))*1e6)} + 2 × {f2(abs(g('me3','id'))*1e6)}", '位準平移與誤差放大器']], 'compact small')}
</div><div>
<h3>B-1　電壓準位</h3>
<ul>
<li><b>輸出共模 vocm = 0.25 V = VDD/2：</b>輸出級上下各只有一顆電晶體，放在正中間擺幅最大。</li>
<li><b>輸入共模 0.36 V：</b>等於 Vgs1（{f2(g('m1','vgs'))} V）加上尾電流源的 Vds（{f2(N['ta'])} V）。再低，尾電流源會進入線性區；再高，M1 的 Vds 不夠。輸入共模與輸出共模不同，所以閉迴路測試電路要用 ra／rb 平移（Sheet 4）。</li>
<li><b>o1 = {f2(N['o1p'])} V：</b>就是 M21 與 M32 的 Vgs，由 CMFB 迴路調整 M3／M4 的電流間接決定。</li>
<li><b>d2 = {f2(N['d2p'])} V、o2 = {f2(N['o2p'])} V：</b>分別是 VDD − Vsg22 與 VDD − Vsg31。M31 做得很寬（480 µm），Vsg 才夠小，讓 M23 有 {f2(N['o2p'])} V 的 Vds；這在 SS corner 最吃緊。</li>
</ul>
<h3>B-2　尺寸的決定方式</h3>
<ul>
<li>弱反轉區的 gm 只由電流決定，所以先依規格分配電流，再選 W/L 讓 Vgs 落在需要的值。</li>
<li><b>輸出級：</b>10 kΩ 負載在 0.25 V 輸出共模下每側就要 25 µA，輸出拉到 0.40 V 時要 40 µA，所以 M31 偏在 {f2(abs(g('m31p','id'))*1e6)} µA；gm31 = {g('m31p','gm')*1e3:.2f} mS，把輸出極點 gm31/(2π·CL) 推到 {f2(p3)} MHz。</li>
<li><b>第一級：</b>尾電流每側 {f2(g('mt1','id')*1e6)} µA 是由 SR ≈ I<sub>tail</sub>/CM1 決定的。M1 用 200/2，gm/ID = {f2(gm1/g('m1','id'))} V<sup>−1</sup>。</li>
<li><b>第二級：</b>每條支路 {f2(g('m21p','id')*1e6)} µA，gm21 = {f2(g('m21p','gm')*1e6)} µS；M23 用 86/4，取得低 Vth 與高輸出阻抗。</li>
<li><b>W 的上限：</b>cic018.l 的模型寬度不能到 100 µm，較寬的元件一律拆成 m 顆並聯（例如 M31 = 80 µm × 6）。</li>
</ul>
</div></div>''')

iml = abs(g('ml1', 'id'))
page('Part 4. Design procedure and consideration — C. CMFB issue', f'''<div class="cols text"><div>
<h3>C-1　偵測與位準平移</h3>
<p>輸出要推 10 kΩ 且擺幅接近 rail-to-rail，用電阻 RS1／RS2（各 300 kΩ，遠大於負載）偵測共模最線性，差動擺幅再大也不影響偵測到的共模值。</p>
<p>問題是偵測到的共模只有 0.25 V，低於 NMOS 的 Vth，直接接到 NMOS 誤差放大器的話，尾電流源沒有電壓空間；改用 PMOS 輸入則需要 Vsg 加尾電流源的 Vsd，同樣不夠。解法是用電流把偵測點往上平移：PMOS 電流源 ML1 把 {f2(iml*1e6)} µA 灌進偵測節點 s，這個電流經 RS1 ∥ RS2 = 150 kΩ 流向兩個輸出，使 s 比輸出共模高 {f2(iml*150e3)} V，成為 {f2(N['s'])} V。參考端用相同的電流源 ML2 與 RR = 150 kΩ（接 vocm），得到 r = {f2(N['r'])} V。兩邊的電阻與電流都相同，平移量互相抵消，輸出共模誤差只有 {abs(N['vop']-0.25)*1e6:.2f} µV。</p>
<h3>C-2　誤差放大器與控制方式</h3>
<p>誤差放大器是 NMOS 差動對 ME1／ME2 加 PMOS 二極體負載 ME3／ME4；ME3 與第一級負載 M3／M4 構成電流鏡（節點 cmfb），所以 M3／M4 的<b>全部</b>電流都由 CMFB 決定。輸出共模偏高 → s 上升 → ME1 電流增加 → M3／M4 電流增加 → o1 上升 → 經第二、三級後輸出下降，形成負回授。共模迴路經過第二、三級，和差動訊號共用 CM1、CM2 的補償。</p>
<p>代價：位準平移與誤差放大器共用掉 {f2((iml*2+abs(g('me3','id'))*2)*1e6)} µA；RS1、RS2、RR、REA 合計 0.93 MΩ，電阻面積不小。</p>
</div><div>
<h3>C-3　共模迴路的穩定度</h3>
<p>共模迴路比差動迴路多一個節點 cmfb：它掛著 M3、M4 的大閘極電容，卻只由 0.93 µA 的二極體 ME3 驅動，極點只有約 1 MHz，落在共模迴路的頻寬內。早期版本在大訊號步階後出現約 1.2 MHz 的共模振盪。</p>
<p>處理方式是在 ME1／ME2 的源極之間加 REA = 180 kΩ（誤差放大器同樣把尾電流源拆成 ME0A、ME0B），把誤差放大器的等效轉導由 {f2(gmea*1e6)} µS 降到 {f2(Gmea*1e6)} µS，降低共模迴路的增益與頻寬。以 11_closed-cmstep.sp 的 vocm 步階檢查：</p>
{tbl(['REA', '共模步階過衝'], [['約 0 Ω', '141 %（接近振盪）'], ['60 kΩ', '45 %'], ['180 kΩ（採用）', f"{f2(cm['cm_overshoot_pct'])} %"]], 'compact small')}
<h3>C-4　試過但放棄的做法</h3>
<p>原本只讓 CMFB 控制三分之一的負載電流（其餘固定偏壓），用來降低共模迴路增益。這個做法在暫態下穩定，但固定的那部分電流必須和尾電流精確相等，而且閉迴路的 .op 會收斂到輸出貼近 0 V 的另一組直流解。改成全部由 CMFB 控制後不需要修整電流，直流工作點由迴路自己決定；12_closed-startup.sp 的電源斜坡確認輸出會回到 0.25 V。</p>
</div></div>''')

page('Part 4. Design procedure and consideration — D. Compensation', f'''<div class="cols text"><div>
<h3>D-1　Nested Miller compensation 加 feed-forward</h3>
<p>三級放大器有三個高阻抗節點，採用 nested Miller compensation（NMC）：外層 CM1 = 2 pF 由輸出接回第一級輸出 o1，內層 CM2 = 0.65 pF 串 RZ = 30 kΩ 由輸出接回第二級輸出 o2。第二級不反相、第三級反相，所以兩個電容都跨在反相增益上。</p>
<p>NMC 的設計條件（三階 Butterworth 型的閉迴路響應）是 GBW = Gm1/CM1，且 gm2/CM2 ≥ 2·GBW、gm3/CL ≥ 4·GBW [3]。本設計：</p>
{tbl(['項目', '算式', '數值', '與模擬 GBW 的比'], [
 ['GBW', 'Gm1 / (2π·CM1)', f'{f2(gbw_est)} MHz（模擬 {f2(ugf)} MHz）', '1.00'],
 ['內層', 'gm21 / (2π·CM2)', f'{f2(p2)} MHz', f'{f2(p2/ugf)}'],
 ['輸出級', 'gm31 / (2π·CL)', f'{f2(p3)} MHz', f'{f2(p3/ugf)}']], 'compact small')}
<p>輸出級的比值 {f2(p3/ugf)} 略低於 4，由 feed-forward 補回來：M32 由 o1 直接驅動輸出（gmf = {g('m32p','gm')*1e3:.2f} mS，約為 gm31 的一半），在高頻繞過第二、三級，提供左半平面零點，並減輕 Miller 電容造成的右半平面零點 [2]、[4]。</p>
<h3>D-4　閉迴路的實際條件</h3>
<p>測試電路的回授因子 β 只有 0.35，穩定度比 β = 1 寬鬆；本報告的 phase margin 與 gain margin 是以開迴路增益（等效 β = 1）量的，是較保守的數字。</p>
</div><div>
<h3>D-2　RZ 的作用與 gain margin</h3>
<p>只有 CM1、CM2 時，phase margin 已有 55–62°，但增益曲線在 6–10 MHz 之間有一段貼著 0 dB 的平台，gain margin 只有約 5 dB：內層迴路（第二、三級加 CM2）阻尼不足，o1 節點的寄生電容又大。這種情況 phase margin 看起來沒問題，閉迴路步階卻會有長時間的振鈴。</p>
<p>調整了三件事：縮小掛在 o1 的元件（M21、MX）以降低寄生電容；在 CM2 上串 RZ = 30 kΩ（約 2/gm21）增加內層迴路的阻尼；把 CM2 定在 0.65 pF、CM1 定在 2 pF。結果 gain margin 提高到 {f2(R['gain_margin'])} dB（相位 −180° 在 {f2(R['f180']/1e6)} MHz），phase margin {f2(R['phase_margin'])}°，閉迴路頻率響應沒有 peaking，步階過衝 {f2(over_p)} %。</p>
<h3>D-3　CM1 與 RD 的取捨</h3>
<p>GBW 可以用較大的 CM1 或較大的 RD 來壓低。縮小 o1 的元件並加大 RD 之後，增益一度掉到 81 dB，所以最後選「較大的 CM1（2 pF）搭配較小的 RD（8 kΩ）」：RD 小，第一級的有效轉導與增益比較高；CM1 大，o1 的寄生電容影響相對較小。SR 則由 I<sub>tail</sub>/CM1 決定，尾電流因此定在每側 {f2(g('mt1','id')*1e6)} µA。</p>
</div></div>''')

# ------------------------------------------------------------------ Part 5
C = R['corners']
crow = [[c, f2(v['gain']), f2(v['ugf']), f2(v['pm']), f2(v['cmrr']), f2(v['psrrp']), f2(v['psrrn']), f2(v['thd']), f2(v['srp']), f2(v['srn']), f"{v['tsp']:.2f}", f"{v['tsn']:.2f}", f2(v['idd'])] for c, v in C.items()]
ctab = tbl(['Corner', 'DC gain (dB)', 'GBW (MHz)', 'PM (°)', 'CMRR (dB)', 'PSRR+ (dB)', 'PSRR− (dB)', 'THD (dB)', 'SR+ (V/µs)', 'SR− (V/µs)', 'Settling+ (ns)', 'Settling− (ns)', 'I(vdd) (µA)'], crow, 'compact small num')
bad = []
lim = [('gain', 80, 'DC gain', 'dB', 1), ('ugf', 1, 'GBW', 'MHz', 1), ('pm', 45, 'PM', '°', 1), ('cmrr', 80, 'CMRR', 'dB', 1), ('psrrp', 80, 'PSRR+', 'dB', 1), ('psrrn', 80, 'PSRR−', 'dB', 1),
       ('thd', -60, 'THD', 'dB', -1), ('srp', 1, 'SR+', 'V/µs', 1), ('srn', 1, 'SR−', 'V/µs', 1)]
for c, v in C.items():
    for k, lv, nm, un, sg in lim:
        if (v[k] - lv)*sg < 0: bad.append(f"{c} 的 {nm}（{f2(v[k])} {un}）")
assert len(C) == 5
cnote = ('五個 corner 的各項都符合規格。' if not bad else '用 TT 的規格去看其他 corner，未達標的有：' + '、'.join(bad) + '；其餘項目在五個 corner 都符合。')
cm_dc = '、'.join(f"{c} {f2(C[c]['cmrr_dc'])} dB" for c in ('SS', 'SF'))
page('Part 5. Discussion and conclusion — Discussion', f'''<h3>製程變異（25 °C；同一組測試檔，只換 .lib 的 corner）</h3>
{ctab}
<div class="cols text"><div>
<p>題目只要求 TT，這張表是用來確認設計不是剛好卡在 TT 才成立。{cnote}NMOS 變慢的 SS 與 SF 最吃緊：GBW 下降使 1 kHz 的差動增益變小，同頻率定義的 CMRR 跟著掉到 80 dB 以下（照參考報告以 DC gain 計算則為 {cm_dc}）；M32 的下拉電流變小，SR− 剛好落在 1 V/µs 邊緣。要讓這兩個 corner 也有餘裕，需要再加大尾電流與 M32，或改用隨製程追蹤的偏壓電流，這是本設計還沒做到的部分。</p>
<h3>設計過程遇到的問題</h3>
<ul>
<li><b>收斂到錯誤的直流解：</b>閉迴路 .op 曾得到輸出 7.7 mV、增益 0.52 的結果，而且沒有任何錯誤訊息。之後每個閉迴路測試檔都加上 .nodeset，並用電源斜坡的暫態（12_closed-startup.sp）確認電路會回到正確的工作點。</li>
<li><b>THD 的數值雜訊：</b>預設的暫態精度下 THD 只有 −64 dB，而且九次諧波和三次一樣大，不合理。收緊 reltol 並限制 delmax = 10 ns 之後才得到 {f2(thd_d)} dB。低失真的電路要先確認模擬器本身的雜訊底。</li>
<li><b>安定時間對時間步長敏感：</b>步階模擬若讓 HSPICE 自己決定步長，整段只有約 150 個時間點，0.1 % settling time 會差到 0.2 µs。固定 delmax = 1 ns，並以 0.5 ns、2 ns 交叉確認後才採用。</li>
<li><b>phase margin 夠不代表穩定：</b>gain margin 只有 5 dB 的那一版，phase margin 有 60°；共模迴路的振盪在差動的 AC 分析裡也完全看不到。所以除了 AC 以外，另外用閉迴路頻率響應、差動步階、共模步階三種方式檢查。</li>
</ul>
</div><div>
<h3>這個設計的限制</h3>
<ul>
<li><b>Forward body bias 與溫度：</b>PMOS 接面順偏 {f2(0.5-nw)} V，25 °C 下的接面電流只有 {f2(ibody)} µA，但它隨溫度指數上升；高溫時應降低順偏量。本報告只模擬了 25 °C。</li>
<li><b>輸入共模範圍很窄：</b>NMOS 輸入對加尾電流源只容許 0.36 V 附近的輸入共模，所以閉迴路要靠 ra／rb 平移虛接地。ra／rb 接在 VDD，閉迴路電路的共模準位會隨電源變動，回授因子也降到 0.35。</li>
<li><b>尾電流源的 Vds 只有 0.08 V：</b>輸出阻抗低，單端的共模增益有 {f2(R['acm_in_db'])} dB，CMRR 主要靠 CMFB 與對稱性。實際晶片有不匹配時會出現共模轉差動的成分；cic018.l 沒有不匹配模型，這部分沒有評估。</li>
<li><b>電阻面積與雜訊：</b>運放內部共用了 1.70 MΩ 的電阻；雜訊不在規格內，沒有模擬。</li>
</ul>
</div></div>''')

page('Part 5. Discussion and conclusion — Conclusion', f'''<div class="cols text" style="grid-template-columns:58% 1fr"><div>
<h3>Conclusion</h3>
<p>在 CIC 0.18 µm 製程、只用標準 N_18／P_18 元件的條件下，完成 VDD = 0.5 V 的三級全差動運算放大器。全部電晶體操作在弱反轉區，以 PMOS forward body bias、長通道 NMOS、分離尾電流加 source degeneration、部分抵消的 cross-coupled 負電導、nested Miller 加 feed-forward 補償，以及帶位準平移的電阻式 CMFB 達成 TT 下的全部規格：DC gain {f2(R['dcgain_in_db'])} dB、GBW {f2(ugf)} MHz、phase margin {f2(R['phase_margin'])}°、CMRR {f2(R['cmrr_1k'])} dB、PSRR+ {f2(R['psrrp_1k'])} dB、PSRR− {f2(R['psrrn_1k'])} dB、SR {f2(R['srp'])}／{f2(R['srn'])} V/µs、THD {f2(thd_d)} dB、0.1 % settling time {R['tsp_ns']:.2f}／{R['tsn_ns']:.2f} ns，總電流 {f2(idd)} µA、功耗 {f2(pw)} µW，FoM<sub>S</sub> = {f2(R['fom_s'])}、FoM<sub>L</sub> = {f2(R['fom_l'])}。</p>
<p>這次設計最大的體會是：0.5 V 下每個節點的電壓空間都只有幾十 mV，架構幾乎是被直流準位決定的（輸入共模、CMFB 的位準平移、輸出級的 push-pull）；小訊號的增益與補償反而是後面才處理的問題。</p>
</div><div>
<h3>References</h3>
<ol class="refs">
<li>S. Chatterjee, Y. Tsividis, and P. Kinget, “0.5-V analog circuit techniques and their application in OTA and filter design,” <i>IEEE J. Solid-State Circuits</i>, Dec. 2005.</li>
<li>R. G. H. Eschauzier, L. P. T. Kerklaan, and J. H. Huijsing, “A 100-MHz 100-dB operational amplifier with multipath nested Miller compensation structure,” <i>IEEE J. Solid-State Circuits</i>, Dec. 1992.</li>
<li>K. N. Leung and P. K. T. Mok, “Analysis of multistage amplifier–frequency compensation,” <i>IEEE Trans. Circuits Syst. I</i>, Sep. 2001.</li>
<li>F. You, S. H. K. Embabi, and E. Sánchez-Sinencio, “Multistage amplifier topologies with nested Gm-C compensation,” <i>IEEE J. Solid-State Circuits</i>, Dec. 1997.</li>
</ol>
</div></div>''')

CSS = '''
@page { size: A4 landscape; margin: 9mm 11mm 9mm 11mm; }
* { box-sizing: border-box; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { margin: 0; background: #fff; color: #111; font-family: "Arial", "Microsoft JhengHei", sans-serif; font-size: 9.6pt; line-height: 1.5; }
section.page { break-before: page; page-break-before: always; }
section.page:first-child { break-before: auto; page-break-before: auto; }
h1 { font-size: 30pt; line-height: 1.18; margin: 6mm 0 4mm; font-weight: 700; }
h2 { font-size: 13.5pt; margin: 0 0 2.5mm; padding-bottom: 1.6mm; border-bottom: 1.4pt solid #111; font-weight: 700; }
h3 { font-size: 10.4pt; margin: 2.4mm 0 1.2mm; font-weight: 700; color: #0f4a96; }
p { margin: 1.2mm 0 1.6mm; text-align: justify; }
ul, ol { margin: 1mm 0 1.6mm; padding-left: 5mm; } li { margin-bottom: 0.9mm; text-align: justify; }
figure { margin: 0 auto 1.5mm; text-align: center; break-inside: avoid; }
figure img { display: block; margin: 0 auto; max-width: 100%; }
figcaption { font-size: 8.8pt; color: #444; margin-top: 1mm; }
table { border-collapse: collapse; width: 100%; margin: 1mm 0 2mm; break-inside: avoid; }
th, td { border: 0.6pt solid #888; padding: 1.1mm 1.8mm; text-align: left; vertical-align: middle; }
th { background: #eef2f7; font-weight: 700; }
table.small { font-size: 8.5pt; } table.small th, table.small td { padding: 0.7mm 1.5mm; }
table.num td:nth-child(n+2), table.num th:nth-child(n+2) { text-align: right; font-variant-numeric: tabular-nums; } table.num td, table.num th { white-space: nowrap; } table.tight { font-size: 7.9pt; } table.tight th, table.tight td { padding: 0.55mm 1.1mm; }
table.perf { font-size: 9.5pt; } table.perf td, table.perf th { padding: 0.9mm 2mm; } table.perf td:nth-child(4) { width: 16mm; text-align: center; }
.ok { color: #006c10; font-weight: 700; }
.cols { display: grid; grid-template-columns: 1fr 1fr; gap: 7mm; align-items: start; }
.cols.c3 { grid-template-columns: 1fr 1.15fr 0.8fr; gap: 5mm; }
.split { display: grid; gap: 6mm; align-items: start; }
.note { font-size: 8.7pt; color: #444; }
.title .course { font-size: 13pt; color: #0f4a96; font-weight: 700; margin-top: 8mm; }
.title .tag { font-size: 12.5pt; color: #333; } .title .who { font-size: 13pt; margin: 7mm 0 6mm; }
.title .cols { grid-template-columns: 1.1fr 1fr; gap: 10mm; }
ol.index li { margin-bottom: 1.6mm; } ol.refs { font-size: 8.4pt; } ol.refs li { margin-bottom: 0.5mm; text-align: left; }
.text p, .text li { font-size: 9.3pt; }
'''
open('report.html', 'w', encoding='utf-8').write(f'<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="utf-8"><title>EE5230 Term Project</title><style>{CSS}</style></head><body>{"".join(P)}</body></html>')
print('sections:', len(P), '| est dB A1 A2 A3 total:', round(20*math.log10(A1), 2), round(20*math.log10(A2), 2), round(20*math.log10(A3), 2), round(Atot, 2),
      '| gbw_est', round(gbw_est, 2), 'sr_est', round(sr_est, 2), 'sr_nodeg', round(sr_nodeg, 2), 'p2', round(p2, 2), 'p3', round(p3, 2), 'Gmea', round(Gmea*1e6, 2), 'ibody', round(ibody, 2),
      'go1_nox', round(go1_nox*1e6, 3), 'cancel %', round(gmx/go1_nox*100, 1))
print('corner notes:', cnote)

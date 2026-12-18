# Builds the LaTeX source of the report from data/numbers.json (written by figures/build_figs.py).
# Usage:  python build_tex.py <final_project dir>
# Output: <dir>/EE5230_Final_Project1_Unity_Gain_Sampler.tex   (compile twice with xelatex)
import sys, os, json, html, math, re
ROOT = sys.argv[1]
N = json.load(open(os.path.join(ROOT, 'figures', 'data', 'numbers.json'), encoding='utf-8'))
f2 = lambda x: ('%.2f' % x).replace('-', '−')
f4 = lambda x: ('%.4f' % x).replace('-', '−')

class Raw(str):
    """a fragment that is already LaTeX"""

SYM = {'&': r'\&', '%': r'\%', '_': r'\_', '#': r'\#', '$': r'\$',
       '−': '$-$', '≥': r'$\geq$', '≤': r'$\leq$', '≈': r'$\approx$', '→': r'$\rightarrow$', '↔': r'$\leftrightarrow$',
       '↓': r'$\downarrow$', '↑': r'$\uparrow$', '√': r'$\surd$', '∥': r'$\parallel$', '×': r'$\times$', '±': r'$\pm$',
       '·': r'$\cdot$', '°': r'$^\circ$', 'µ': r'\textmu{}', 'Ω': r'$\Omega$', 'β': r'$\beta$', 'τ': r'$\tau$',
       'Δ': r'$\Delta$', 'π': r'$\pi$', '–': '--', '—': '---', '\u00a0': '~'}
TAG = {'<p>': '', '</p>': '\n\n', '<b>': r'\textbf{', '</b>': '}', '<sub>': r'\textsubscript{', '</sub>': '}',
       '<sup>': r'\textsuperscript{', '</sup>': '}', '<ul>': '\\begin{itemize}', '</ul>': '\\end{itemize}\n\n',
       '<ol>': '\\begin{enumerate}', '</ol>': '\\end{enumerate}\n\n', '<li>': r'\item ', '</li>': '',
       '<span class="mono">': r'\texttt{', '</span>': '}', '<br>': r'\\'}
def txt(s):
    return ''.join(SYM.get(c, c) for c in html.unescape(s))
def head(m):
    lvl, cls, t = m.group(1), m.group(2) or '', m.group(3)
    t = h2t(re.sub(r'^\d+(\.\d+)?\.?\s+', '', t)).strip()
    if 'pb' in cls: return '\n\\clearpage\n\\section*{%s}\n\n' % t
    return '\n\\FloatBarrier\n\\%s{%s}\n\n' % ('section' if lvl == '2' else 'subsection', t)
def h2t(s):
    if isinstance(s, Raw): return s
    out = []
    for part in re.split(r'(<h[23][^>]*>.*?</h[23]>|<[^>]+>)', s):
        if not part: continue
        m = re.fullmatch(r'<h([23])(?: class="(\w+)")?>(.*?)</h[23]>', part)
        if m: out.append(head(m))
        elif part.startswith('<'): out.append(TAG[part])
        else: out.append(txt(part))
    return ''.join(out)

def eq(tex, fs=13):
    return Raw('\\begin{equation}\n' + tex + '\n\\end{equation}\n')
def fig(file, cap, width='100%'):
    w = float(width.rstrip('%')) / 100
    return Raw('\\begin{figure}[H]\n\\centering\n\\includegraphics[width=%.2f\\linewidth,height=0.84\\textheight,keepaspectratio]{%s}\n\\caption{%s}\n\\label{fig:%s}\n\\end{figure}\n'
               % (w, file, h2t(cap), file.replace('_', '')))
TN = [0]
COLS = {1: 'l L L', 2: 'L l l l', 3: 'l l l l L', 4: 'l l l l L', 5: 'l l L', 6: 'l *{7}{Y}', 7: 'l c c c c L l', 8: 'l l L', 9: 'L l l',
        10: 'l r', 11: 'c r r r r', 12: 'l l L', 13: 'l *{7}{Y}', 14: 'L L L l'}
def table(cap, head, rows, cls=''):
    TN[0] += 1
    spec = COLS[TN[0]]
    flex = ('L' in spec) or ('Y' in spec)
    width = '0.76\\linewidth' if 'narrow' in cls else '\\linewidth'
    b = '\\begin{tabularx}{%s}{@{}%s@{}}' % (width, spec) if flex else '\\begin{tabular}{@{}%s@{}}' % spec
    e = '\\end{tabularx}' if flex else '\\end{tabular}'
    L = ['\\begin{table}[H]', '\\centering\\small', '\\caption{%s}' % h2t(cap), '\\label{tab:%d}' % TN[0], b, '\\toprule',
         ' & '.join('\\textbf{%s}' % h2t(c) for c in head) + ' \\\\', '\\midrule']
    L += [' & '.join(h2t(c) for c in r) + ' \\\\' for r in rows]
    L += ['\\bottomrule', e, '\\end{table}', '']
    return Raw('\n'.join(L))
def code(fn):
    return Raw('\\lstinputlisting[title={\\normalsize\\ttfamily\\bfseries %s}]{sp/%s}\n' % (fn.replace('_', '\\_'), fn))
M = lambda s: '<span class="mono">%s</span>' % s

op, od, lp, ron, st, ck, pw, ft, er, df, inj, sa, of = (N[k] for k in ('op', 'opdc', 'loop', 'ron', 'settle', 'clk', 'pwr', 'fit', 'err', 'dft', 'inj', 'static', 'off'))
cor = N['corner']; smp = N['samples']
A0 = 10 ** (op['a0'] / 20)
gerr_th = 1e6 / (A0 * lp['beta'])            # ppm
wc_abs = max(c['eabs'] for c in cor)
tau_cl = 1e3 / (2 * math.pi * lp['fuh'])     # ns
tset = max(st['rise_ns'], st['fall_ns']); tset1 = max(st['rise_ns_1mV'], st['fall_ns_1mV'])
# hand numbers from the .op printout (tb1), uS / uA
gm1, gds2, gds4, gm6, gds6, gds7, I5 = 357.79, 2.5077, 0.9635, 2067.6, 3.4781, 2.8644, 99.48
A1 = gm1 / (gds2 + gds4); A2 = gm6 / (gds6 + gds7)
A0h = 20 * math.log10(A1 * A2); GBWh = gm1 * 1e-6 / (2 * math.pi * 1.5e-12) / 1e6; SRh = I5 / 1.5
# charge-injection hand estimate for W = 2 um (no dummy), fC -> mV on 1 pF
Cox = 3.45e-11 / 7e-9 * 1e3                   # fF/um^2  (eps_ox / tox)
Qch = 2 * 0.35 * Cox * (3.3 - 1.65 - 0.84)
Qov = 2 * 0.41 * 3.3
ped_h = Qch / 2 + Qov
slope_mV = 0.6283 * ft['tau_ns']
# hand phase margin: second pole and LHP zero (C1 = 0.28 pF at n2, C2 = 2.24 pF at out)
_p2 = 2.0676e-3 * 1.5e-12 / (0.28e-12 * 2.24e-12 + 1.5e-12 * (0.28e-12 + 2.24e-12)) / (2 * math.pi) / 1e6
_z = 1 / (2 * math.pi * 1.5e-12 * (1000 - 1 / 2.0676e-3)) / 1e6
PMh = 90 - math.degrees(math.atan(op['gbw'] / _p2)) + math.degrees(math.atan(op['gbw'] / _z))              # max slope 0.6283 V/us times delay

# figure numbers used in the text (must match the order below)
F_RON, F_EDGE, F_RISE, F_STATIC = 'ZZREFfronZZ', 'ZZREFfedgefallZZ', 'ZZREFfedgeriseZZ', 'ZZREFfstaticZZ'

H = []
A = H.append
A('''<div class="title"><div class="course">NTHU EE5230 Analog Circuit Design — Final Project</div>
<h1>Project 1: Unity-Gain Sampler/Buffer<br><span class="sub">Design and Simulation of a Switched-Capacitor Circuit (V<sub>DD</sub> = 3.3 V, CIC 0.18 µm 3.3 V devices)</span></h1>
<div class="who">學號：<span class="blank"></span>　　姓名：<span class="blank"></span></div></div>''')

# ================= 1 =================
A('<h2>1. Overview and Result Summary</h2>')
A(f'''<p>本報告選做題目的 <b>Project 1：Unity-Gain Sampler/Buffer（題目 Fig. 1）</b>。電路由一顆保持電容 C<sub>H</sub>、三個 MOS 開關 S<sub>1</sub>–S<sub>3</sub>、一顆兩級運算放大器與一組反相器鏈時脈產生器組成，全部使用 CIC 0.18 µm 製程的 3.3 V 元件（{M("N_33")}、{M("P_33")}），單一電源 V<sub>DD</sub> = 3.3 V，訊號參考電位 V<sub>CM</sub> = 1.65 V。所有結果皆為 HSPICE 電晶體層級模擬（TT、27 °C，另加四個製程角落）。</p>
<p>題目只給定測試條件（取樣率、輸入波形），沒有給精度規格。Table 2 的「Design target」是本設計自訂的目標，用來決定運算放大器與開關的尺寸。</p>''')
A(table('Test conditions given by the assignment and how they are met', ['Item', 'Requirement', 'This design'], [
    ['Supply', 'single V<sub>DD</sub> = 3.3 V', '3.3 V（偏壓由電阻 RB 自 V<sub>DD</sub> 產生）'],
    ['Op amp input pair', 'PMOS or NMOS differential pair', 'PMOS 輸入對，兩級 Miller 補償'],
    ['Signal reference', 'V<sub>CM</sub> = 1.65 V at the noninverting input', '1.65 V，接運算放大器正輸入端'],
    ['Switches', 'MOS transistors', 'S<sub>1</sub>、S<sub>3</sub>：CMOS 傳輸閘；S<sub>2</sub>：NMOS 加半尺寸 dummy'],
    ['Sampling rate', '1 MHz', '1 MHz（外部時脈經晶片內反相器鏈）'],
    ['Input', 'sine, 100 kHz, 1 V peak, 1.65 V offset', M('sin(1.65 1 100k)')],
]))
A(table('Self-defined design targets and simulated results (TT, 27 °C unless noted)', ['Parameter', 'Design target', 'Simulated', 'Testbench'], [
    ['Op amp DC gain', '≥ 80 dB', f"{f2(op['a0'])} dB", 'tb1'],
    ['Op amp unity-gain bandwidth (C<sub>L</sub> = 2 pF)', '≥ 20 MHz', f"{f2(op['gbw'])} MHz", 'tb1'],
    ['Loop phase margin, sampling / hold phase', '≥ 60°', f"{f2(lp['pms'])}° / {f2(lp['pmh'])}°", 'tb3'],
    ['Output range with gain ≥ 80 dB', 'covers 0.65 V – 2.65 V', f"{f2(od['lo80'])} V – {f2(od['hi80'])} V", 'tb2'],
    ['Hold-phase settling to 0.1 mV (1 V step)', '&lt; 250 ns', f"{f2(tset)} ns", 'tb4'],
    ['Held output error |V<sub>out</sub> − V<sub>in</sub>(t<sub>s</sub>)|, 100 kHz sine', '≤ 1 mV', f"{f2(er['absmax'])} mV (max of 10 samples)", 'tb4'],
    ['Same, worst of 5 process corners', '≤ 1 mV', f"{f2(wc_abs)} mV", 'tb7'],
    ['Static error, DC input 0.65 V – 2.65 V', '≤ 1 mV', f"{f2(sa['emax'])} mV to {f2(sa['emin'])} mV", 'tb5'],
    ['Power consumption (average, 3.3 V)', '—', f"{f2(pw['p_mW'])} mW ({f2(pw['idd_uA'])} µA)", 'tb4'],
], cls='num'))

# ================= 2 =================
A('<h2>2. Circuit Design</h2><h3>2.1 Complete Schematic</h3>')
A(f'<p>Fig. 1 是取樣電路本體，Fig. 2 是時脈產生電路，Fig. 3 是運算放大器。三張圖合起來就是完整電路，與附錄的 {M("sampler.sp")}、{M("opamp.sp")} 一一對應；圖上標示的尺寸單位為 µm。</p>')
A(fig('sheet1', 'Unity-gain sampler/buffer: switches S<sub>1</sub>–S<sub>3</sub> implemented with MOS transistors, hold capacitor C<sub>H</sub>, op amp and load C<sub>L</sub>.'))
A(fig('sheet2', 'Clock generator (inverter chain of the assignment figure). ck drives S<sub>2</sub>, the delayed ckd drives S<sub>1</sub>, ckdb drives S<sub>3</sub>; ckb drives the dummy of S<sub>2</sub>.'))
A(fig('sheet3', 'Two-stage Miller-compensated op amp with PMOS input pair (bias currents from the .op result).', '92%'))

A('<h3>2.2 Device Dimensions and Capacitor Values</h3>')
A(table('Op amp devices', ['Device', 'Model', 'W / L (µm)', 'm', 'Function'], [
    ['MB1', 'P_33', '10 / 1', '1', '偏壓二極體接法，與 RB 決定參考電流'],
    ['M5', 'P_33', '10 / 1', '5', '第一級尾電流源'],
    ['M1, M2', 'P_33', '20 / 0.5', '1', '輸入差動對（bulk 接 tail）'],
    ['M3, M4', 'N_33', '10 / 1', '1', '電流鏡負載'],
    ['M6', 'N_33', '10 / 1', '6', '第二級共源放大'],
    ['M7', 'P_33', '10 / 1', '15', '第二級電流源負載'],
]))
A(table('Switches and clock-generator inverters', ['Device', 'Model', 'W / L (µm)', 'Gate signal', 'Function'], [
    ['MS1N / MS1P', 'N_33 / P_33', '10 / 0.35, 30 / 0.35', 'ckd / ckdb', 'S<sub>1</sub>：V<sub>in</sub> → Y（取樣開關）'],
    ['MS2', 'N_33', '2 / 0.35', 'ck', 'S<sub>2</sub>：X ↔ V<sub>out</sub>（最先關閉，決定取樣瞬間）'],
    ['MS2D', 'N_33', '1 / 0.35', 'ckb', 'S<sub>2</sub> 的 dummy（源極與汲極都接 X）'],
    ['MS3N / MS3P', 'N_33 / P_33', '4 / 0.35, 12 / 0.35', 'ckdb / ckd', 'S<sub>3</sub>：Y ↔ V<sub>out</sub>（保持開關）'],
    ['I1, I6', 'N_33 / P_33', '1 / 0.35, 3 / 0.35', '—', '輸入緩衝；產生 ckb'],
    ['I2, I4, I5', 'N_33 / P_33', '2 / 0.35, 6 / 0.35', '—', '驅動 ck、ckd、ckdb'],
    ['I3', 'N_33 / P_33', '1 / 2, 3 / 2', '—', '長通道延遲級（讓 S<sub>1</sub> 晚於 S<sub>2</sub> 關閉）'],
]))
A(table('Capacitors and resistors (ideal elements)', ['Element', 'Value', 'Function'], [
    ['C<sub>H</sub>', '1 pF', '保持電容'],
    ['C<sub>L</sub>', '1 pF', '輸出負載（代表下一級的輸入電容）'],
    ['CC', '1.5 pF', 'Miller 補償電容'],
    ['RZ', '1 kΩ', '消零電阻（把右半平面零點移到左半平面）'],
    ['RB', '112 kΩ', '偏壓電阻，I<sub>ref</sub> = (V<sub>DD</sub> − V<sub>SG,MB1</sub>) / RB'],
], cls='narrow'))

A('<h3>2.3 Bias Conditions</h3>')
A(f'<p>下表取自 {M("tb1_opamp_ac.sp")} 的 {M(".op")} 結果（輸入共模 1.65 V、輸出 1.65 V）。所有電晶體都在飽和區。節點電壓：nb = 2.24 V、tail = 2.59 V、n1 = n2 = 0.91 V、out = 1.65 V；運算放大器總電流 {f2(od["idd_uA"])} µA。</p>')
A(table('Op amp operating point (TT, 27 °C)', ['Device', 'I<sub>D</sub> (µA)', '|V<sub>GS</sub>| (V)', '|V<sub>DS</sub>| (V)', '|V<sub>TH</sub>| (V)', '|V<sub>DS,sat</sub>| (V)', 'g<sub>m</sub> (µS)', 'g<sub>ds</sub> (µS)'], [
    ['MB1', '20.04', '1.06', '1.06', '0.72', '0.28', '108.56', '0.31'],
    ['M5', '99.48', '1.06', '0.71', '0.72', '0.28', '538.35', '2.68'],
    ['M1 / M2', '49.74', '0.94', '1.69', '0.71', '0.21', '357.79', '2.51'],
    ['M3 / M4', '49.74', '0.91', '0.91', '0.65', '0.22', '341.01', '0.96'],
    ['M6', '302.72', '0.91', '1.65', '0.65', '0.22', '2067.60', '3.48'],
    ['M7', '302.72', '1.06', '1.65', '0.72', '0.28', '1640.00', '2.86'],
], cls='num'))

A('<h3>2.4 Design Flow</h3>')
A(f'''<ol>
<li><b>保持電容。</b>C<sub>H</sub> = 1 pF：kT/C 雜訊為 √(kT/C<sub>H</sub>) = 0.06 mV（rms，手算），遠小於 1 mV 的目標；S<sub>2</sub> 的注入電荷約數 fC，換算成電壓落在 mV 等級，可以再用 dummy 抵銷。</li>
<li><b>運算放大器需求。</b>保持相位的增益誤差約為 1/(A<sub>0</sub>β)，要小於 0.01%（1 V 訊號對應 0.10 mV）需要 A<sub>0</sub> ≥ 80 dB。保持相位只有 0.5 µs，1 V 的大訊號步階要先迴轉再線性安定；取 GBW ≥ 20 MHz、迴轉率數十 V/µs，安定時間可壓在半週期的一半以內。</li>
<li><b>架構。</b>輸出要擺到 0.65 V – 2.65 V，單級疊接架構的擺幅不夠，所以用兩級 Miller 架構。運算放大器的兩個輸入端在兩個相位都停在 V<sub>CM</sub> = 1.65 V 附近，輸入共模範圍沒有壓力；選 PMOS 輸入對，第二級用 NMOS 共源（g<sub>m</sub> 較大，容易把非主極點推遠）。</li>
<li><b>手算尺寸。</b>取 I<sub>5</sub> ≈ 100 µA、CC = 1.5 pF：迴轉率 I<sub>5</sub>/CC = {f2(SRh)} V/µs；輸入對過驅動電壓約 0.23 V，g<sub>m1</sub> = {f2(gm1)} µS，GBW = g<sub>m1</sub>/(2π·CC) = {f2(GBWh)} MHz。第二級電流取 300 µA，g<sub>m6</sub> = 2.07 mS，在 2 pF 負載下非主極點約 {f2(_p2)} MHz。M6 與 M3/M4 用相同的 L 與電流密度（6 倍寬、6 倍電流），讓系統性偏移趨近零。增益手算：A<sub>1</sub> = g<sub>m1</sub>/(g<sub>ds2</sub>+g<sub>ds4</sub>) = {f2(A1)}，A<sub>2</sub> = g<sub>m6</sub>/(g<sub>ds6</sub>+g<sub>ds7</sub>) = {f2(A2)}，合計 {f2(A0h)} dB（模擬 {f2(op["a0"])} dB）。</li>
<li><b>開關。</b>S<sub>1</sub>、S<sub>3</sub> 要通過 0.65 V – 2.65 V 的訊號，單一 NMOS 在 2.2 V 以上幾乎關閉（Fig. {F_RON}），所以用 CMOS 傳輸閘。S<sub>2</sub> 兩端永遠在 V<sub>CM</sub> 附近，用一顆小 NMOS 即可；它關閉時注入 X 的電荷與輸入訊號無關，再加上半尺寸 dummy 抵銷。</li>
<li><b>時脈。</b>沿用題目圖的反相器鏈：ck 直接控制 S<sub>2</sub>，經兩級反相器延遲的 ckd 控制 S<sub>1</sub>，再反相的 ckdb 控制 S<sub>3</sub>。其中一級用長通道反相器（I3）把延遲拉到 {f2(ck["td_s2_s1_ns"])} ns，確保 S<sub>2</sub> 完全關閉後 S<sub>1</sub> 才關。</li>
<li><b>模擬後的三次修正。</b>（a）取樣相位的迴路多了 S<sub>2</sub> 的導通電阻與 C<sub>H</sub> 形成的極點，相位裕度只有 57.35°；把 RZ 由 0.6 kΩ 加大到 1 kΩ 後為 {f2(lp["pms"])}°。（b）S<sub>1</sub> 原本是 4/12 µm，取樣值落後輸入約 0.65 ns；加大到 10/30 µm 後為 {f2(ft["tau_ns"])} ns。（c）S<sub>2</sub> 不加 dummy 時輸出有 {f2(inj["d0"][1])} mV 的固定偏移；加 dummy 後為 {f2(inj["d1"][1])} mV。</li>
</ol>''')

# ================= 3 =================
A('<h2>3. Operating Principle</h2><h3>3.1 Switching Sequence and Function of Each Switch</h3>')
A(table('Switch states in the two clock phases', ['Phase', 'ck', 'S<sub>1</sub>', 'S<sub>2</sub>', 'S<sub>3</sub>', 'Op amp configuration', 'V<sub>out</sub>'], [
    ['Sampling (track), 0 – 0.5 µs', 'high', 'on', 'on', 'off', '單位增益回授（X 與 V<sub>out</sub> 短路）', '≈ V<sub>CM</sub>'],
    ['Hold, 0.5 – 1 µs', 'low', 'off', 'off', 'on', 'C<sub>H</sub> 跨接在 X 與 V<sub>out</sub> 之間', 'V<sub>in</sub>(t<sub>s</sub>)（有效輸出）'],
]))
A(f'''<ul>
<li><b>S<sub>2</sub></b>：取樣相位時把運算放大器接成單位增益，X 成為虛接地（V<sub>X</sub> ≈ V<sub>CM</sub>）。它在 ck 下降緣最先關閉，X 從這一刻起浮接，C<sub>H</sub> 右極板上的電荷被凍結，所以<b>取樣瞬間 t<sub>s</sub> 由 S<sub>2</sub> 決定</b>。S<sub>2</sub> 兩端電壓固定在 V<sub>CM</sub>，它注入的電荷與 V<sub>in</sub> 無關，只造成固定偏移，不造成失真（bottom-plate sampling）。</li>
<li><b>S<sub>1</sub></b>：取樣相位時把 V<sub>in</sub> 接到 C<sub>H</sub> 左極板 Y，讓 C<sub>H</sub> 追蹤輸入。它比 S<sub>2</sub> 晚 {f2(ck["td_s2_s1_ns"])} ns 關閉；此時 X 已浮接，S<sub>1</sub> 的注入電荷無法改變 X 上的總電荷，因此不影響結果。</li>
<li><b>S<sub>3</sub></b>：S<sub>1</sub> 關閉後 {f2(ck["td_s1_s3_ns"])} ns 導通，把 Y 接到 V<sub>out</sub>，C<sub>H</sub> 成為回授電容。運算放大器把 X 拉回虛接地，V<sub>out</sub> 就等於取樣到的輸入電壓。</li>
<li><b>順序</b>：ck↓ 時為 S<sub>2</sub> 關 → S<sub>1</sub> 關 → S<sub>3</sub> 開；ck↑ 時為 S<sub>2</sub> 開 → S<sub>1</sub> 開 → S<sub>3</sub> 關。S<sub>1</sub> 與 S<sub>3</sub> 之間只隔一級反相器，即使短暫重疊，因為 X 已浮接（ck↓）或 C<sub>H</sub> 即將重新取樣（ck↑），都不影響保持值。</li>
</ul>''')
A('<h3>3.2 Charge Conservation and Ideal Input–Output Relationship</h3>')
A('<p>令 C<sub>P</sub> 為 X 節點對地的寄生電容（運算放大器輸入電容與開關接面電容），Q<sub>X</sub> 為 X 節點上的總電荷。取樣相位結束（t = t<sub>s</sub>，S<sub>2</sub> 關閉瞬間）時，X 經 S<sub>2</sub> 與輸出短路，V<sub>X</sub> = V<sub>X0</sub>：</p>')
A(eq(r'Q_X(t_s) = C_H\,[\,V_{X0} - V_{in}(t_s)\,] + C_P\,V_{X0}'))
A('<p>S<sub>2</sub> 關閉後 X 沒有直流路徑，Q<sub>X</sub> 守恆。保持相位時 Y 接到 V<sub>out</sub>：</p>')
A(eq(r'Q_X(\mathrm{hold}) = C_H\,[\,V_X - V_{out}\,] + C_P\,V_X = Q_X(t_s)'))
A('<p>理想運算放大器使 X 在兩個相位都等於 V<sub>CM</sub>（V<sub>X</sub> = V<sub>X0</sub>），代入後 C<sub>P</sub> 項消去，得到理想關係：</p>')
A(eq(r'V_{out}(\mathrm{hold}) = V_{in}(t_s)'))
A('<p>也就是保持相位的輸出等於 ck 下降緣當下的輸入電壓，增益為 1，而且與 C<sub>H</sub>、C<sub>P</sub> 的數值無關。取樣相位時輸出停在 V<sub>CM</sub>，不是有效輸出。</p>')
A('<h3>3.3 Non-Ideal Terms</h3>')
A('<p>把有限增益 A、輸入偏移 V<sub>os</sub> 與 S<sub>2</sub> 注入 X 的電荷 Δq 放進同一組式子。運算放大器滿足 V<sub>out</sub> = A (V<sub>CM</sub> + V<sub>os</sub> − V<sub>X</sub>)；取樣相位時 V<sub>X0</sub> = V<sub>out</sub>，所以 V<sub>X0</sub> = (V<sub>CM</sub> + V<sub>os</sub>)·A/(1+A)。保持相位的電荷守恆變成：</p>')
A(eq(r'V_{out} = V_{in}(t_s) + \left(1+\dfrac{C_P}{C_H}\right)(V_X - V_{X0}) - \dfrac{\Delta q}{C_H},\qquad V_X - V_{X0} = -\,\dfrac{V_{out}-V_{X0}}{A}'))
A('<p>令回授因子 β = C<sub>H</sub>/(C<sub>H</sub>+C<sub>P</sub>)，整理得：</p>')
A(eq(r'V_{out} - V_{X0} = \dfrac{V_{in}(t_s) - V_{X0} - \Delta q/C_H}{1 + 1/(A\beta)} \;\approx\; \left[V_{in}(t_s) - V_{CM}\right]\left(1 - \dfrac{1}{A\beta}\right) - \dfrac{\Delta q}{C_H}'))
A(f'''<ul>
<li><b>有限增益</b>造成增益誤差 −1/(Aβ)。以 A<sub>0</sub> = {f2(op["a0"])} dB、β = {f2(lp["beta"])} 計算為 −{f2(gerr_th)} ppm，1 V 的訊號對應 −0.03 mV。</li>
<li><b>電荷注入與時脈饋通</b>（Δq）只在 S<sub>2</sub> 關閉時進入 X，造成與訊號無關的偏移 −Δq/C<sub>H</sub>。NMOS 注入的是電子（Δq &lt; 0），所以偏移為正。</li>
<li><b>輸入偏移</b> V<sub>os</sub> 在兩個相位都包含在 V<sub>X0</sub> 裡，最後只剩 V<sub>os</sub>/(Aβ) 的殘餘，等於被自動歸零。</li>
<li><b>S<sub>1</sub> 的追蹤落後</b>：C<sub>H</sub> 經 S<sub>1</sub> 的導通電阻充電，Y 落後 V<sub>in</sub> 約 τ = R<sub>on,S1</sub>·C<sub>H</sub>，等效於取樣時間提早 τ：V<sub>out</sub> ≈ V<sub>in</sub>(t<sub>s</sub> − τ)。這是固定的時間延遲，不是振幅誤差。</li>
<li><b>安定不完全</b>：保持相位開始時輸出要從 V<sub>CM</sub> 走到 V<sub>in</sub>(t<sub>s</sub>)，先迴轉再以時間常數 1/(2π·f<sub>u</sub>) 指數安定；半週期結束時的殘餘就是安定誤差。</li>
</ul>''')

# ================= 4 =================
A('<h2>4. Simulation Setup</h2>')
A(f'''<p>模擬器為 HSPICE S-2021.09，模型為 CIC 0.18 µm 1.8 V/3.3 V 虛擬製程 {M("cic018.l")}（BSIM3，只用 3.3 V 元件 {M("N_33")}、{M("P_33")}）。除角落模擬外皆為 TT、27 °C。暫態模擬使用 {M(".option runlvl=6 accurate")}，列印步距 0.1 ns；靜態精度測試（tb5、tb10）另加 {M("delmax=20p")}，把數值雜訊壓到約 0.01 mV 以下。輸入訊號源與 V<sub>CM</sub> 為理想電壓源；外部時脈為 0 – 3.3 V、上升下降各 1 ns 的理想脈波，再經 Fig. 2 的反相器鏈產生實際的開關控制訊號。輸出負載 C<sub>L</sub> = 1 pF。</p>''')
A(table('Circuit and testbench files (all listed in the appendix)', ['File', 'Analysis', 'Purpose'], [
    ['opamp.sp', '—', '運算放大器子電路'],
    ['sampler.sp', '—', '反相器、時脈產生器、開關與 C<sub>H</sub>、完整取樣電路子電路'],
    ['tb1_opamp_ac.sp', '.op, .ac', '開迴路增益、GBW、相位裕度、偏壓點'],
    ['tb2_opamp_dc.sp', '.dc', '開迴路直流轉移曲線：輸出擺幅、各輸出準位的增益'],
    ['tb3_loop.sp', '.ac', '取樣相位與保持相位的迴路增益與相位裕度'],
    ['tb4_sampler_tran.sp', '.tran 30 µs', '題目指定的暫態測試（100 kHz、1 V peak、1 MHz 取樣）'],
    ['tb5_sampler_dc.sp', '.tran × 33', '直流輸入 0.05 V – 3.25 V 的靜態誤差'],
    ['tb6_sampler_inj.sp', '.tran', 'S<sub>2</sub> 寬度 1/2/4/8 µm、有無 dummy 的電荷注入'],
    ['tb7_sampler_corner.sp', '.tran × 5', 'TT/SS/FF/SF/FS 五個角落的暫態測試'],
    ['tb8_opamp_corner.sp', '.ac × 5', '五個角落的運算放大器頻率響應'],
    ['tb9_switch_ron.sp', '.dc', '各開關導通電阻對訊號電壓'],
    ['tb10_sampler_offset.sp', '.tran', '運算放大器偏移 ±10 mV 的自動歸零驗證'],
]))
A(f'<p>每個測試檔跑完都檢查 {M(".lis")}：全部沒有 error，{M(".meas")} 沒有 failed。唯一的 warning 來自 tb1、tb3、tb8 中刻意使用的 1 GH 電感與 1 GF 電容（用來在直流閉迴路、交流開迴路的條件下量測增益），屬於預期訊息。</p>')

# ================= 5 =================
A('<h2>5. Simulation Results</h2><h3>5.1 Operational Amplifier</h3>')
A(fig('f_op_ac', f"Open-loop gain and phase of the op amp with a 2 pF load (tb1): DC gain {f2(op['a0'])} dB, GBW {f2(op['gbw'])} MHz, phase margin {f2(op['pm'])}°.", '86%'))
A(fig('f_op_dc', f"Open-loop DC transfer curve and small-signal gain versus output level (tb2). Output swing {f2(od['vol'])} V – {f2(od['voh'])} V; gain ≥ 80 dB from {f2(od['lo80'])} V to {f2(od['hi80'])} V.", '88%'))
A(table('Op amp performance (TT, 27 °C)', ['Parameter', 'Hand calculation', 'Simulation'], [
    ['DC gain', f'{f2(A0h)} dB', f"{f2(op['a0'])} dB"],
    ['Unity-gain bandwidth (C<sub>L</sub> = 2 pF)', f'{f2(GBWh)} MHz', f"{f2(op['gbw'])} MHz"],
    ['Phase margin (C<sub>L</sub> = 2 pF)', f'{f2(PMh)}°', f"{f2(op['pm'])}°"],
    ['−3 dB frequency', '—', f"{f2(op['f3db'])} kHz"],
    ['Slew rate (in the sampler, rising / falling)', f'{f2(SRh)} V/µs', f"{f2(st['sr_rise'])} / {f2(st['sr_fall'])} V/µs"],
    ['Output range with M6, M7 in saturation', '0.22 V – 3.02 V (from V<sub>DS,sat</sub>)', f"{f2(od['lo60'])} V – {f2(od['hi60'])} V (gain ≥ 60 dB)"],
    ['Saturated output levels V<sub>OL</sub> / V<sub>OH</sub>', '—', f"{f2(od['vol'])} V / {f2(od['voh'])} V"],
    ['Gain at V<sub>out</sub> = 0.65 / 1.65 / 2.65 V', '—', f"{f2(od['g065'])} / {f2(od['g165'])} / {f2(od['g265'])} dB"],
    ['Systematic input offset', '0', f"{f2(od['vos_uV']/1e3)} mV"],
    ['Supply current', '—', f"{f2(od['idd_uA'])} µA"],
], cls='num'))
A(f'<p>手算 GBW 比模擬高 {f2((GBWh/op["gbw"]-1)*100)}%，因為手算忽略了第二級極點與鏡極點在單位增益頻率附近多出來的衰減。相位裕度的手算值只計入非主極點（{f2(_p2)} MHz）與消零電阻產生的左半平面零點（{f2(_z)} MHz）。迴轉率的手算值是尾電流對 CC 充放電的上限 I<sub>5</sub>/CC，下降方向的模擬值與它相符。上升方向較低，原因是輸出上升時經 M7 的閘汲電容把偏壓節點 nb 由 2.24 V 推高到 2.27 V，尾電流在迴轉期間降到約 85 µA（另以探針觀察運算放大器內部電流確認）。手算的輸出範圍以 M6、M7 仍在飽和區為界，與模擬中增益高於 60 dB 的範圍相符。</p>')

A('<h3>5.2 Loop Stability in Both Clock Phases</h3>')
A(fig('f_loop', 'Loop gain of the complete sampler with the switches forced to their sampling-phase and hold-phase states (tb3).', '86%'))
A(f'<p>取樣相位的回授路徑經過 S<sub>2</sub>（導通電阻 {f2(ron["s2"]/1e3)} kΩ），而 X 經 C<sub>H</sub> 與 S<sub>1</sub> 接到低阻抗的訊號源，等於在迴路中多了一個約 110 MHz 的極點，所以相位裕度（{f2(lp["pms"])}°）低於保持相位（{f2(lp["pmh"])}°）。保持相位的低頻迴路增益 {f2(lp["t0h"])} dB 比取樣相位低 {f2(lp["t0s"]-lp["t0h"])} dB，對應回授因子 β = {f2(lp["beta"])}，即 C<sub>P</sub> ≈ {f2(lp["cp_fF"])} fF。</p>')

A('<h3>5.3 Switch On-Resistance</h3>')
A(fig('f_ron', 'On-resistance of the switches versus terminal voltage (tb9). The shaded band is the signal range 0.65 V – 2.65 V.', '86%'))
A(f'<p>單一 NMOS 在訊號高於約 2.2 V 後電阻急遽上升，單一 PMOS 在低於約 1.2 V 時相同，所以 S<sub>1</sub>、S<sub>3</sub> 必須用傳輸閘。在 0.65 V – 2.65 V 內 S<sub>1</sub> 最大 {f2(ron["s1max"])} Ω、S<sub>3</sub> 最大 {f2(ron["s3max"])} Ω。S<sub>2</sub> 只在 V<sub>CM</sub> 工作，電阻 {f2(ron["s2"]/1e3)} kΩ。</p>')

A('<h3>5.4 Clock Signals and Switching Sequence</h3>')
A(fig('f_edge_fall', 'Clock waveforms and node voltages at the sampling instant (ck falling, sample at the input peak). The order S<sub>2</sub> off → S<sub>1</sub> off → S<sub>3</sub> on is visible.', '86%'))
A(table('Measured clock timing (tb4)', ['Interval', 'Value'], [
    ['External clock edge → ck (50%)', f"{f2(ck['td_in_ck_ns'])} ns"],
    ['Fall time of ck (90% → 10%)', f"{f2(ck['tf_ck_ns'])} ns"],
    ['ck falling → ckb rising (dummy turns on)', f"{f2(ck['td_ck_ckb_ns'])} ns"],
    ['ck falling → ckd falling (S<sub>2</sub> off → S<sub>1</sub> off)', f"{f2(ck['td_s2_s1_ns'])} ns"],
    ['ckd falling → ckdb rising (S<sub>1</sub> off → S<sub>3</sub> on)', f"{f2(ck['td_s1_s3_ns'])} ns"],
], cls='num narrow'))
A(f'<p>Fig. {F_EDGE} 中 ck 下降時 V<sub>X</sub> 只有很小的擾動（S<sub>2</sub> 與 dummy 的注入互相抵銷）。ckd 下降、ckdb 上升後，Y 由 V<sub>in</sub> 被拉到當時的 V<sub>out</sub>（≈ V<sub>CM</sub>），X 經 C<sub>H</sub> 被帶到 0.76 V，運算放大器看到很大的差動輸入，開始迴轉把輸出往上推。</p>')

A('<h3>5.5 Overall Transient Response</h3>')
A(fig('f_tran_all', 'Overall transient response over three input periods (tb4): clock, V<sub>in</sub>, V<sub>Y</sub> (left terminal of C<sub>H</sub>), V<sub>X</sub> and V<sub>out</sub> on a common time axis.', '90%'))
A(fig('f_tran_period', 'The third input period with the four voltages overlaid. Circles mark V<sub>in</sub> at each falling edge of ck; the following hold level of V<sub>out</sub> coincides with each circle.', '86%'))
A('<p>V<sub>Y</sub> 在取樣相位跟著 V<sub>in</sub>，在保持相位跟著 V<sub>out</sub>。V<sub>X</sub> 除了切換瞬間的突波外都停在 1.65 V。V<sub>out</sub> 在取樣相位回到 V<sub>CM</sub>，在保持相位停在取樣值，所以輸出是每週期回到 V<sub>CM</sub> 一次的階梯波，只有後半週期有效。</p>')

A('<h3>5.6 Enlarged Waveforms within Individual Clock Cycles</h3>')
A(fig('f_zoom_cycles', 'Two clock cycles around the input peak. Blue: sampling (track) interval; orange: charge-transfer / settling interval; green: hold interval with valid output.', '88%'))
A(fig('f_zoom_cycles_neg', 'Two clock cycles around the input valley (the output steps downward from V<sub>CM</sub>).', '88%'))
A(fig('f_edge_fall_wide', 'Charge-transfer / settling interval after the sampling instant: slewing followed by linear settling; V<sub>X</sub> returns to V<sub>CM</sub>.', '86%'))
A(fig('f_edge_rise', 'Start of the next sampling phase: S<sub>2</sub> closes first, the op amp returns to unity-gain feedback and V<sub>out</sub> goes back to V<sub>CM</sub> while V<sub>Y</sub> tracks V<sub>in</sub> again.', '86%'))
A(fig('f_settle', 'Distance of V<sub>out</sub> from its final hold value for the two largest steps (+1 V and −1 V).', '86%'))
A(f'''<p>三個區間的界定如下。</p>
<ul>
<li><b>Sampling（追蹤）</b>：ck 為高的 0.5 µs。S<sub>1</sub>、S<sub>2</sub> 導通，V<sub>Y</sub> = V<sub>in</sub>，V<sub>X</sub> = V<sub>out</sub> = V<sub>CM</sub>。區間開頭約 40 ns 內，運算放大器把上一個保持值放掉、回到 V<sub>CM</sub>（Fig. {F_RISE}）。<b>取樣瞬間是這個區間結束的 ck 下降緣。</b></li>
<li><b>Charge transfer / settling</b>：ck 下降後的前 {f2(tset)} ns。S<sub>3</sub> 導通後，Y 的電位改變，X 被 C<sub>H</sub> 帶離 V<sub>CM</sub>，部分電荷暫時移到 C<sub>P</sub>；運算放大器驅動輸出，直到 X 回到 V<sub>CM</sub>、這些電荷回到 C<sub>H</sub> 為止。輸出先以 {f2(st["sr_rise"])} V/µs（上升）或 {f2(st["sr_fall"])} V/µs（下降）迴轉，再指數安定。1 V 步階進入 1 mV 誤差帶需 {f2(tset1)} ns，進入 0.1 mV 誤差帶需 {f2(tset)} ns。</li>
<li><b>Hold（輸出有效）</b>：之後到下一個 ck 上升緣，約 {f2(499 - tset)} ns。V<sub>out</sub> = V<sub>in</sub>(t<sub>s</sub>)，下一級應在這段時間取用輸出。</li>
</ul>''')

A('<h3>5.7 Quantitative Comparison between Theory and Simulation</h3>')
A('<p><b>(a) 100 kHz 弦波的逐點比較。</b>理論值是 ck 下降緣（ck 通過 1.65 V 的時間 t<sub>s</sub>）當下的輸入電壓；模擬值是保持相位結束前 10 ns 的 V<sub>out</sub>。表中為第三個輸入週期的 10 個取樣點。</p>')
A(table('Held output versus sampled input (tb4, third input period)', ['k', 't<sub>s</sub> (µs)', 'Theory V<sub>in</sub>(t<sub>s</sub>) (V)', 'Simulated V<sub>out,hold</sub> (V)', 'Error (mV)'],
        [[str(s['k']), f2(s['ts']), f4(s['vin']), f4(s['vout']), f2(s['err_mV'])] for s in smp], cls='num narrow'))
A(f'<p>電壓欄保留四位小數，否則看不出不到 1 mV 的差異；誤差欄為兩位小數。10 個點的誤差在 {f2(er["min"])} mV 到 {f2(er["max"])} mV 之間，絕對值最大 {f2(er["absmax"])} mV，是 2 V 峰對峰訊號的 {f2(er["absmax"]/2000*100)}%。</p>')
A(fig('f_samples', 'Top: sampled input (theory) and held output (simulation). Bottom: error of each sample and its three-term fit.', '86%'))
A('<p><b>(b) 誤差分解。</b>把 10 個誤差用最小平方法配到三項：固定偏移、正比於 (V<sub>in</sub> − V<sub>CM</sub>) 的增益誤差、正比於輸入斜率的時間延遲。</p>')
A(table('Error decomposition of the ten samples and comparison with theory', ['Term', 'Fitted from simulation', 'Theory / independent check'], [
    ['Offset (pedestal)', f"{f2(ft['off_mV'])} mV", f"{f2(sa['ped_mV'])} mV（tb5，直流輸入 = V<sub>CM</sub>）"],
    ['Gain error', f"{f2(ft['gain_ppm'])} ppm", f"−1/(A<sub>0</sub>β) = −{f2(gerr_th)} ppm"],
    ['Aperture delay τ', f"{f2(ft['tau_ns'])} ns", f"R<sub>on,S1</sub>·C<sub>H</sub> = {f2(ron['s1max']/1e3)} ns，另加 S<sub>2</sub> 在 ck 降到 1.65 V 之前就已關閉的時間差"],
    ['Residual after the fit (rms)', f"{f2(ft['res_uV']/1e3)} mV", '數值雜訊等級'],
], cls='num'))
A(f'<p>誤差中隨取樣點變化的部分幾乎全是時間延遲造成：輸入最大斜率為 0.63 V/µs，{f2(ft["tau_ns"])} ns 的延遲對應 ±{f2(slope_mV)} mV。這不是振幅或線性度的誤差。把 10 個保持值做離散傅立葉轉換可以確認：基頻振幅 {f4(df["a1_out"])} V（輸入取樣值為 {f4(df["a1_in"])} V），相位落後 {f2(abs(df["dphi_deg"]))}°（即 {f2(df["delay_ns"])} ns），二到五次諧波分別為 {f2(df["hd2"])}、{f2(df["hd3"])}、{f2(df["hd4"])}、{f2(df["hd5"])} dBc，都低於 −100 dBc。</p>')
A('<p><b>(c) 靜態精度。</b>用直流輸入重複同樣的取樣與保持動作，輸入斜率為零，誤差只剩偏移與有限增益。</p>')
A(fig('f_static', 'Static error of the held output versus DC input (tb5). Dashed line: pedestal plus the finite-gain term computed from the op amp DC transfer curve of tb2 and β of tb3.', '90%'))
A(f'<p>在 0.65 V – 2.65 V 內，誤差由 {f2(sa["e065"])} mV 單調變到 {f2(sa["e265"])} mV，擬合斜率 {f2(sa["slope_ppm"])} ppm；虛線的理論值是 {f2(sa["th065"])} mV 到 {f2(sa["th265"])} mV（斜率 {f2(sa["thslope_ppm"])} ppm）。兩者在整個範圍內相差不超過 {f2(sa["maxdiff_uV"]/1e3)} mV。理論線的算法是：由 tb2 的直流轉移曲線查出輸出在各準位所需的差動輸入 ΔV<sub>X</sub>，乘上 1/β，再加上 V<sub>CM</sub> 處的偏移。</p>')
A('<h3>5.8 Process Corners</h3>')
A(table('Corner results at 27 °C (tb7, tb8)', ['Corner', 'DC gain (dB)', 'GBW (MHz)', 'PM (°)', 'Error min (mV)', 'Error max (mV)', 'Settling residue (mV)', 'Power (mW)'],
        [[c['c'], f2(c['a0']), f2(c['gbw']), f2(c['pm']), f2(c['emin']), f2(c['emax']), f2(c['dset_uV']/1e3), f2(c['p_mW'])] for c in cor], cls='num'))
A(f'<p>誤差欄是 100 kHz 測試中 10 個取樣點的最小與最大誤差；五個角落的絕對值最大為 {f2(wc_abs)} mV。「Settling residue」是保持相位中點與終點的輸出差，五個角落都小於 0.01 mV，表示安定有充分餘裕。表中的 PM 是運算放大器本身在 2 pF 負載下的值；取樣電路兩個相位的迴路相位裕度（5.2 節）只在 TT 模擬。</p>')

# ================= 6 =================
A('<h2>6. Discussion of Observed Errors</h2>')
A(f'''<h3>6.1 Finite Op Amp Gain</h3>
<p>有限增益使 X 在保持相位不能完全回到取樣時的電位，造成 −1/(A<sub>0</sub>β) 的增益誤差。理論 −{f2(gerr_th)} ppm，弦波測試擬合 {f2(ft["gain_ppm"])} ppm，直流測試 {f2(sa["slope_ppm"])} ppm，三者一致。對 ±1 V 的訊號只有 0.03 mV，是所有誤差中最小的。增益在輸出靠近兩端時下降（0.65 V 處 {f2(od["g065"])} dB、2.65 V 處 {f2(od["g265"])} dB），所以 Fig. {F_STATIC} 的誤差曲線在兩端略為彎曲。</p>
<h3>6.2 Incomplete Settling</h3>
<p>保持相位長 499 ns，1 V 步階在 {f2(tset)} ns 內進入 0.1 mV 誤差帶，餘裕約 {f2(499/tset)} 倍。以迴路單位增益頻率 {f2(lp["fuh"])} MHz 估計，線性安定的時間常數為 {f2(tau_cl)} ns；迴轉約佔前 20 ns，其餘是指數安定。保持相位中點到終點的輸出變化在 TT 小於 0.01 mV，安定誤差可以忽略。如果提高取樣率，最先出問題的會是這一項：保持相位短於 {f2(tset)} ns 時，1 V 步階就無法安定到 0.1 mV。</p>
<h3>6.3 Charge Injection and Clock Feedthrough</h3>''')
A(fig('f_inj', 'Output pedestal versus the width of S<sub>2</sub>, without and with the half-size dummy (tb6).', '86%'))
A(f'''<p>S<sub>2</sub> 關閉時，通道電荷約一半流向 X，閘極對 X 的重疊電容也把時脈下降緣耦合進來；兩者都使 X 上多了負電荷，保持值因此偏高。不加 dummy 時偏移與 S<sub>2</sub> 寬度成正比（{f2(inj["per_um"])} mV/µm）。W = 2 µm 的手算估計：通道電荷 W·L·C<sub>ox</sub>·(V<sub>GS</sub> − V<sub>TH</sub>) = {f2(Qch)} fC 的一半，加上重疊電容的饋通 W·C<sub>ov</sub>·V<sub>DD</sub> = {f2(Qov)} fC（C<sub>ov</sub> 取 .op 關閉狀態的 0.41 fF/µm），除以 C<sub>H</sub> 得 {f2(ped_h)} mV；模擬為 {f2(inj["d0"][1])} mV，手算高估 {f2(abs(ped_h-inj["d0"][1])/inj["d0"][1]*100)}%。</p>
<p>dummy 的寬度是 S<sub>2</sub> 的一半、源極與汲極都接 X，在 S<sub>2</sub> 關閉後 {f2(ck["td_ck_ckb_ns"])} ns 導通，吸走大約等量的電荷。加上之後偏移降到 {f2(inj["d1"][1])} mV（W = 2 µm），大小為原來的 {f2(abs(inj["d1"][1])/inj["d0"][1]*100)}%。抵銷不完全的原因是通道電荷並非恰好各半分流；S<sub>2</sub> 越寬，殘餘越大（8 µm 時 {f2(inj["d1"][3])} mV）。</p>
<p>S<sub>1</sub>、S<sub>3</sub> 的注入電荷沒有造成誤差：它們動作時 X 已經浮接，X 上的電荷不會變。靜態測試可以佐證：輸入從 0.65 V 變到 2.65 V 時 S<sub>1</sub> 的通道電荷變化很大，但誤差只變了 {f2(abs(sa["e265"]-sa["e065"]))} mV，而且這個變化已由有限增益解釋。</p>
<h3>6.4 Aperture Delay of the Sampling Switch</h3>
<p>弦波測試中隨取樣點變化的誤差（±{f2(slope_mV)} mV）來自 {f2(ft["tau_ns"])} ns 的等效取樣延遲，主要是 S<sub>1</sub> 導通電阻與 C<sub>H</sub> 的時間常數（{f2(ron["s1max"]/1e3)} ns）。S<sub>1</sub> 由 4/12 µm 加大到 10/30 µm 時延遲由 0.65 ns 降到 {f2(ft["tau_ns"])} ns。S<sub>1</sub> 的電阻隨訊號變化不大（Fig. {F_RON}，在訊號範圍內不超過 {f2(ron["s1max"])} Ω），所以延遲近似固定，諧波失真仍低於 −100 dBc。</p>
<h3>6.5 Output-Swing Limitation</h3>
<p>題目的輸入範圍 0.65 V – 2.65 V 完全落在運算放大器增益高於 80 dB 的輸出範圍（{f2(od["lo80"])} V – {f2(od["hi80"])} V）內，所以沒有截波。把直流輸入延伸到接近電源軌（Fig. {F_STATIC} 左圖）可以看到限制：輸入在 {f2(sa["lo01"])} V – {f2(sa["hi01"])} V 內，誤差與中點相差不到 0.1 mV；到 3.25 V 時誤差為 {f2(sa["e325"])} mV（M7 進入線性區），到 0.05 V 時為 {f2(sa["e005"])} mV（M6 進入線性區）。另外，保持相位開始時 X 會被 C<sub>H</sub> 帶到約 V<sub>CM</sub> − β(V<sub>in</sub> − V<sub>CM</sub>)，在 1 V 峰值下最低到 0.76 V（Fig. {F_EDGE}），仍在 0 – V<sub>DD</sub> 之內，開關的接面不會順偏，X 的電荷不會漏失。</p>
<h3>6.6 Op Amp Offset</h3>
<p>tb10 把運算放大器正輸入端分別偏移 −10 mV、0、+10 mV。取樣相位的輸出跟著變成 {f2(of["vsm"])} V、{f2(of["vs0"])} V、{f2(of["vsp"])} V，但保持值的誤差分別為 {f2(of["em"])}、{f2(of["e0"])}、{f2(of["ep"])} mV，三者相差不到 0.01 mV。偏移在取樣相位被 C<sub>H</sub> 記住、在保持相位被扣掉，與 3.3 節的推導一致。</p>
<h3>6.7 Items Not Verified</h3>
<ul>
<li>雜訊沒有模擬。kT/C 取樣雜訊的手算值為 0.06 mV（rms），與確定性誤差同一量級，實際電路的精度會受它限制。</li>
<li>溫度與電源電壓變化沒有模擬（只做了 27 °C 的五個製程角落）。偏壓電流由電阻決定，會隨 V<sub>DD</sub> 變化。</li>
<li>兩個相位的迴路相位裕度（tb3）只在 TT 模擬。</li>
<li>元件不匹配（Monte Carlo）沒有模擬。運算放大器的隨機偏移會被自動歸零（6.6 節），但 S<sub>2</sub> 與 dummy 的不匹配會改變殘餘偏移。</li>
<li>C<sub>H</sub>、CC、RZ、RB 用理想元件，沒有用製程的 MIM 電容與 poly 電阻模型，也沒有佈局寄生。</li>
<li>訊號源、V<sub>CM</sub> 與外部時脈都是理想源，沒有考慮訊號源阻抗與時脈抖動。</li>
</ul>''')

# ================= 7 =================
A('<h2>7. Specification Summary</h2>')
A(table('Summary of all checked items', ['Item', 'Target / theory', 'Result', 'Status'], [
    ['V<sub>DD</sub>, V<sub>CM</sub>', '3.3 V, 1.65 V', '3.3 V, 1.65 V', 'met'],
    ['Sampling rate / input', '1 MHz / 100 kHz, 1 V peak, 1.65 V offset', 'as specified', 'met'],
    ['V<sub>out,hold</sub> = V<sub>in</sub>(t<sub>s</sub>)', 'error ≤ 1 mV', f"|error| ≤ {f2(er['absmax'])} mV (TT), ≤ {f2(wc_abs)} mV (5 corners)", 'met'],
    ['Op amp DC gain', '≥ 80 dB', f"{f2(op['a0'])} dB (corners {f2(min(c['a0'] for c in cor))} – {f2(max(c['a0'] for c in cor))} dB)", 'met'],
    ['Op amp GBW (2 pF)', '≥ 20 MHz', f"{f2(op['gbw'])} MHz (corners {f2(min(c['gbw'] for c in cor))} – {f2(max(c['gbw'] for c in cor))} MHz)", 'met'],
    ['Phase margin, sampling / hold loop', '≥ 60°', f"{f2(lp['pms'])}° / {f2(lp['pmh'])}° (TT only)", 'met'],
    ['Output range with gain ≥ 80 dB', '0.65 V – 2.65 V', f"{f2(od['lo80'])} V – {f2(od['hi80'])} V", 'met'],
    ['Settling to 0.1 mV', '&lt; 250 ns', f"{f2(tset)} ns", 'met'],
    ['Gain error', f'−{f2(gerr_th)} ppm (theory)', f"{f2(ft['gain_ppm'])} ppm (sine), {f2(sa['slope_ppm'])} ppm (DC)", 'agrees'],
    ['Pedestal (charge injection)', '≤ 1 mV', f"{f2(sa['ped_mV'])} mV with dummy ({f2(inj['d0'][1])} mV without)", 'met'],
    ['Aperture delay', f"≈ {f2(ron['s1max']/1e3)} ns (R<sub>on</sub>C<sub>H</sub>)", f"{f2(ft['tau_ns'])} ns", 'same order'],
    ['Harmonics of the held samples', '—', f"≤ {f2(max(df['hd2'], df['hd3'], df['hd4'], df['hd5']))} dBc", '—'],
    ['Power', '—', f"{f2(pw['p_mW'])} mW", '—'],
    ['Noise, temperature, supply variation, mismatch, layout parasitics', '—', 'not simulated', 'not verified'],
], cls='num'))

# ================= appendix =================
A('<h2 class="pb">Appendix: SPICE Netlists and Testbenches</h2>')
A(f'<p>以下檔案與隨報告繳交的 {M(".sp")} 檔相同。執行時把模型檔 {M("cic018.l")} 放在同一資料夾，例如 {M("hspice -i tb4_sampler_tran.sp -o tb4")}。</p>')
for fn in ['opamp.sp', 'sampler.sp', 'tb1_opamp_ac.sp', 'tb2_opamp_dc.sp', 'tb3_loop.sp', 'tb4_sampler_tran.sp', 'tb5_sampler_dc.sp', 'tb6_sampler_inj.sp', 'tb7_sampler_corner.sp', 'tb8_opamp_corner.sp', 'tb9_switch_ron.sp', 'tb10_sampler_offset.sp']:
    A(code(fn))


PRE = r"""% !TeX program = xelatex
% EE5230 Analog Circuit Design - Final Project, Project 1: Unity-Gain Sampler/Buffer
% Compile twice:  xelatex EE5230_Final_Project1_Unity_Gain_Sampler.tex
% Needs: figures/fig/*.pdf (from figures/build_figs.py and figures/schem_tikz.py) and sp/*.sp
% Fonts: Times New Roman, DFKai-SB (標楷體), Consolas
\documentclass[11pt,a4paper]{article}
\usepackage[a4paper,left=17mm,right=17mm,top=17mm,bottom=20mm]{geometry}
\usepackage{amsmath}
\usepackage[no-math]{fontspec}
\setmainfont{Times New Roman}
\setmonofont[Scale=0.88]{Consolas}
\usepackage{newtxmath}
\usepackage{xeCJK}
\setCJKmainfont[AutoFakeBold=2.5]{DFKai-SB}
\setCJKmonofont{DFKai-SB}
\usepackage{graphicx}
\graphicspath{{figures/fig/}}
\usepackage{booktabs,tabularx,array}
\usepackage{float,placeins}
\usepackage[font=small,labelfont=bf,labelsep=quad,skip=4pt]{caption}
\usepackage{enumitem}
\usepackage{titlesec}
\usepackage{xcolor}
\usepackage{listings}
\usepackage[hidelinks]{hyperref}

% ---- student data: fill in here ----
\newcommand{\StudentID}{}
\newcommand{\StudentName}{}

\linespread{1.25}
\setlength{\parindent}{0pt}
\setlength{\parskip}{5pt}
\renewcommand{\figurename}{Fig.}
\renewcommand{\topfraction}{0.92}
\renewcommand{\bottomfraction}{0.85}
\renewcommand{\textfraction}{0.06}
\renewcommand{\floatpagefraction}{0.75}
\setcounter{topnumber}{3}
\setcounter{totalnumber}{4}
\newcolumntype{L}{>{\raggedright\arraybackslash}X}
\newcolumntype{Y}{>{\raggedleft\arraybackslash}X}
\renewcommand{\arraystretch}{1.25}
\setlist{itemsep=2pt,topsep=3pt,parsep=0pt,leftmargin=1.7em}
\titleformat{\section}{\Large\bfseries}{\thesection.}{0.5em}{}[\vspace{-4pt}\titlerule]
\titleformat{\subsection}{\large\bfseries}{\thesubsection}{0.6em}{}
\titlespacing*{\section}{0pt}{14pt}{6pt}
\titlespacing*{\subsection}{0pt}{10pt}{3pt}
\lstset{basicstyle=\ttfamily\fontsize{7.8}{9.4}\selectfont, breaklines=true, columns=fullflexible, keepspaces=true,
        frame=single, framesep=4pt, xleftmargin=5pt, xrightmargin=5pt, rulecolor=\color{black!55}, showstringspaces=false,
        aboveskip=8pt, belowskip=8pt, captionpos=t, abovecaptionskip=3pt, belowcaptionskip=3pt}

\begin{document}

\begin{center}
{\large NTHU EE5230 Analog Circuit Design --- Final Project}\\[8pt]
{\LARGE\bfseries Project 1: Unity-Gain Sampler/Buffer}\\[6pt]
{\large Design and Simulation of a Switched-Capacitor Circuit (V\textsubscript{DD} = 3.3 V, CIC 0.18 \textmu{}m 3.3 V devices)}\\[12pt]
{\large 學號：\underline{\makebox[42mm]{\StudentID}}\qquad 姓名：\underline{\makebox[42mm]{\StudentName}}}
\end{center}
\vspace{-4pt}\noindent\rule{\linewidth}{1.2pt}
"""
out = [PRE]
for h in H:
    if 'class="title"' in h: continue
    out.append(h2t(h))
doc = '\n'.join(out) + '\n\\end{document}\n'
REF = {'ZZREFfronZZ': 'fig:fron', 'ZZREFfedgefallZZ': 'fig:fedgefall', 'ZZREFfedgeriseZZ': 'fig:fedgerise', 'ZZREFfstaticZZ': 'fig:fstatic'}
for k, v in REF.items():
    assert k in doc, k
    doc = doc.replace('Fig. ' + k, 'Fig.~\\ref{%s}' % v)
for a, b in [('Fig. 1 是取樣電路本體，Fig. 2 是時脈產生電路，Fig. 3 是運算放大器', 'Fig.~\\ref{fig:sheet1} 是取樣電路本體，Fig.~\\ref{fig:sheet2} 是時脈產生電路，Fig.~\\ref{fig:sheet3} 是運算放大器'),
             ('Table 2 的「Design target」', 'Table~\\ref{tab:2} 的「Design target」'), ('再經 Fig. 2 的反相器鏈', '再經 Fig.~\\ref{fig:sheet2} 的反相器鏈')]:
    assert a in doc, a
    doc = doc.replace(a, b)
assert 'ZZREF' not in doc and not re.search(r'</?(sub|sup|b|p|li|ul|ol|span|h\d|div|br)\b', doc)
doc = re.sub(r'\n{3,}', '\n\n', doc)
fn = os.path.join(ROOT, 'EE5230_Final_Project1_Unity_Gain_Sampler.tex')
open(fn, 'w', encoding='utf-8', newline='\n').write(doc)
print('tex ok:', fn, 'tables', TN[0], 'figures', doc.count('\\begin{figure}'), 'equations', doc.count('\\begin{equation}'))

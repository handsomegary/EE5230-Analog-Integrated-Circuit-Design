# Schematic sheets 1-4 as circuitikz sources (Razavi-style MOS symbols: arrow on the source, no gate bubble, no bulk pin).
# Writes fig/sheet1.tex ... fig/sheet4.tex; with --build it also runs pdflatex and makes .pdf / .png / .svg.
# Annotations follow op.sp (device sizes) and the HSPICE operating point (op_open.json).
import os, sys, re, json, subprocess
os.chdir(os.path.dirname(os.path.abspath(__file__)))
DATA = 'data/' if os.path.isdir('data') else ''
OPSP = DATA + 'op.sp' if DATA else '../sim/final/op.sp'

INK = 'ink'; NODE = 'nodec'; VAL = 'valc'; DIM = 'dimc'; MUT = 'mutc'
U_MM = 1.3            # one layout unit in mm (sheet is 200 units wide -> 260 mm)
FS_K = 0.94           # layout font size (pt) -> LaTeX font size (pt)

# ---------------- netlist data ----------------
def parse_op(path):
    dev = {}
    for line in open(path):
        t = line.split()
        if not t or t[0][0] in '*.': continue
        n = t[0]
        if n[0] in 'Mm':
            kv = dict(x.split('=') for x in t[6:])
            dev[n.upper()] = dict(kind='mos', d=t[1], g=t[2], s=t[3], b=t[4], model=t[5], w=kv['w'], l=kv['l'], m=kv.get('m', '1'))
        elif n[0] in 'RrCc':
            dev[n.upper()] = dict(kind=n[0].upper(), a=t[1], b=t[2], val=t[3])
    return dev
DEV = parse_op(OPSP)
OP = json.load(open(DATA + 'op_open.json'))
def wl(n):
    d = DEV[n]; w = d['w'].rstrip('u'); l = d['l'].rstrip('u')
    return f"{w}/{l}" + (f" ×{d['m']}" if d['m'] != '1' else '')
def amps(a): return f"{abs(a)*1e6:.2f} µA"
def idtxt(n): return amps(OP['mos'][n.lower()]['id'])
def vtxt(node): return f"{OP['nodes'][node]:.3f} V"

def tex(s):
    """plain text -> LaTeX"""
    out = []
    for ch in s:
        out.append({'_': r'\_', '%': r'\%', '&': r'\&', '#': r'\#', '|': r'\textbar{}', '×': r'$\times$', 'µ': r'\textmu{}',
                    'Ω': r'$\Omega$', '−': r'$-$', '°': r'$^\circ$', '\n': r'\\'}.get(ch, ch))
    return ''.join(out)

def dname(n):
    """Razavi-style device label: M21P -> bold italic M with subscript 21P"""
    return r'\textbf{\textit{' + tex(n[0]) + (r'\textsubscript{' + tex(n[1:]) + '}' if len(n) > 1 else '') + '}}'

class Sheet:
    def __init__(self, mode, fs=6.6):
        self.mode = mode; self.fs = fs
        self.ox = 0; self.oy = 0; self.mir = False
        self.L = {'comp': [], 'dot': [], 'pin': [], 'text': []}
    # coordinate transform (mirror about x = 100 for the n-side half)
    def X(self, x): return round(self.ox + ((200 - x) if self.mir else x), 3)
    def Y(self, y): return round(self.oy + y, 3)
    def P(self, p): return f"({self.X(p[0]):g},{self.Y(p[1]):g})"
    def wire(self, *pts, lw=1.1, color=INK, ls='-'):
        opt = [f"line width={0.82*lw:.2f}pt"]
        if color != INK: opt.append(color)
        if ls != '-': opt.append('dash pattern=on 3pt off 2pt')
        self.L['comp'].append(f"\\draw[{', '.join(opt)}] " + ' -- '.join(self.P(p) for p in pts) + ';')
    def sep(self, a, b): self.L['comp'].append(f"\\draw[sepc, line width=0.5pt, dash pattern=on 3pt off 2pt] {self.P(a)} -- {self.P(b)};")
    def dot(self, x, y): self.L['dot'].append(f"\\fill[ink] {self.P((x, y))} circle[radius=0.5];")
    def text(self, x, y, s, ha='left', va='center', color=INK, fs=None, weight='normal', style='normal', bg=True, dev=False):
        if self.mir: ha = {'left': 'right', 'right': 'left'}.get(ha, ha)
        anchor = {('left', 'center'): 'west', ('right', 'center'): 'east', ('center', 'center'): 'center',
                  ('left', 'bottom'): 'south west', ('right', 'bottom'): 'south east', ('center', 'bottom'): 'south',
                  ('left', 'top'): 'north west', ('right', 'top'): 'north east', ('center', 'top'): 'north'}[(ha, va)]
        t = tex(s)
        if dev: t = dname(s)
        elif weight == 'bold': t = r'\textbf{' + t + '}' if '\\\\' not in t else r'\bfseries ' + t
        if style == 'italic' and not dev: t = r'\textit{' + t + '}'
        pt = (fs or self.fs)*FS_K
        opt = [f"anchor={anchor}", 'lbl' if bg else 'lblnb', f"text={color}", f"font=\\fontsize{{{pt:.2f}}}{{{pt*1.12:.2f}}}\\selectfont"]
        if '\\\\' in t: opt.append('align=' + {'left': 'left', 'right': 'right', 'center': 'center'}[ha])
        self.L['text'].append(f"\\node[{', '.join(opt)}] at {self.P((x, y))} {{{t}}};")
    def mos(self, name, x, y, g='L', kind=None):
        """vertical MOSFET centred at (x,y), 8 units tall, gate pin 5 units to the side. NMOS: drain top; PMOS: source top."""
        d = DEV[name]; p = d['model'].upper().startswith('P')
        gs = -1 if g == 'L' else 1
        right = (g == 'R') != self.mir                       # gate drawn on the right-hand side of the page
        self.L['comp'].append(f"\\node[{'pmos' if p else 'nmos'}{', xscale=-1' if right else ''}] ({name}) at {self.P((x, y))} {{}};")
        lines = [(name, INK, 'bold')]
        if self.mode == 2: lines.append((wl(name), DIM, 'normal'))
        if self.mode == 3: lines.append((idtxt(name), VAL, 'normal'))
        ha = 'left' if g == 'L' else 'right'; xl = x - gs*1.0
        if len(lines) == 1: self.text(xl, y, name, ha=ha, dev=True)
        else:
            self.text(xl, y+1.15, lines[0][0], ha=ha, dev=True); self.text(xl, y-1.25, lines[1][0], ha=ha, color=lines[1][1])
        top, bot = (x, y+4), (x, y-4)
        return dict(g=(x+gs*5, y), top=top, bot=bot, s=top if p else bot, d=bot if p else top)
    def res(self, name, a, b, label_side=1, show=True, extra=None, second=None):
        horiz = abs(a[1]-b[1]) < 1e-9
        self.L['comp'].append(f"\\draw {self.P(a)} to[R] {self.P(b)};")
        if not show: return
        if second is None: second = (self.val(name), DIM) if self.mode == 2 else ((extra, VAL) if (self.mode == 3 and extra) else None)
        self._lab2(name, second, a, b, horiz, label_side, 1.6)
    def _lab2(self, name, second, a, b, horiz, label_side, off):
        if horiz:
            xm = (a[0]+b[0])/2; y0 = a[1] + label_side*off; va = 'bottom' if label_side > 0 else 'top'
            if not second: self.text(xm, y0, name, ha='center', va=va, dev=True)
            elif label_side > 0: self.text(xm, y0, second[0], ha='center', va=va, color=second[1]); self.text(xm, y0+2.4, name, ha='center', va=va, dev=True)
            else: self.text(xm, y0, name, ha='center', va=va, dev=True); self.text(xm, y0-2.4, second[0], ha='center', va=va, color=second[1])
        else:
            x0 = a[0] + label_side*off; ym = (a[1]+b[1])/2; ha = 'left' if label_side > 0 else 'right'
            if not second: self.text(x0, ym, name, ha=ha, dev=True)
            else: self.text(x0, ym+1.2, name, ha=ha, dev=True); self.text(x0, ym-1.2, second[0], ha=ha, color=second[1])
    def val(self, name):
        v = DEV[name]['val']
        return v.replace('k', ' kΩ').replace('p', ' pF')
    def cap(self, name, a, b, label_side=1, second=None):
        horiz = abs(a[1]-b[1]) < 1e-9
        self.L['comp'].append(f"\\draw {self.P(a)} to[C] {self.P(b)};")
        self._lab2(name, second or ((self.val(name), DIM) if self.mode == 2 else None), a, b, horiz, label_side, 2.5)
    def vdd(self, x, y, label=True):
        self.wire((x, y), (x, y+1.6)); self.wire((x-2.6, y+1.6), (x+2.6, y+1.6), lw=2.6)
        if label: self.text(x, y+1.9, 'VDD', ha='center', va='bottom', color=MUT, fs=self.fs-0.4, bg=False, dev=True)
    def gnd(self, x, y): self.L['comp'].append(f"\\node[ground] at {self.P((x, y))} {{}};")
    def node(self, x, y, name, ha='left', va='center', net=None):
        s = name
        if self.mode == 3: s = f"{name} = {vtxt(net or name)}"
        self.text(x, y, s, ha=ha, va=va, color=NODE, style='italic')
    def pin(self, x, y, name, side='R', net=None):
        self.L['pin'].append(f"\\draw[ink, fill=white, line width=0.9pt] {self.P((x, y))} circle[radius=0.8];")
        s = name
        if self.mode == 3 and net: s = f"{name} = {vtxt(net)}"
        if side == 'A' and self.mode == 3 and net in ('vop', 'von'): self.text(x + 1.0, y - 1.6, s, ha='right', va='top', weight='bold', color=INK)
        elif side == 'A': self.text(x + 1.0, y + 1.6, s, ha='right', va='bottom', weight='bold', color=INK)
        elif side == 'R' and self.mode == 3 and net == 'vinp':      # input pins: two lines above the pin, clear of the MX drain wire
            self.text(x - 0.8, y + 3.9, name + ' =', ha='left', va='bottom', weight='bold', color=INK); self.text(x - 0.8, y + 1.4, vtxt(net), ha='left', va='bottom', weight='bold', color=INK)
        else: self.text(x + (1.6 if side == 'R' else -1.6), y, s, ha='left' if side == 'R' else 'right', weight='bold', color=INK)
    def vsource(self, x, ytop, yc, yb):
        """grounded voltage source, + terminal on top"""
        self.L['comp'].append(f"\\draw {self.P((x, ytop))} -- {self.P((x, yc+3.3))} to[V, invert] {self.P((x, yc-3.3))} -- {self.P((x, yb))};")
        self.gnd(x, yb)
    def write(self, path, ylo, yhi, title):
        body = []
        for k in ('comp', 'dot', 'pin', 'text'): body += self.L[k]
        src = PREAMBLE % dict(title=title, u=U_MM, rlen=8/1.1*U_MM, ylo=ylo, yhi=yhi) + '\n'.join('  ' + l for l in body) + '\n\\end{circuitikz}\n\\end{document}\n'
        open(path, 'w', encoding='utf-8', newline='\n').write(src)
        print('wrote', path)

PREAMBLE = r'''%% %(title)s
%% EE5230 Term Project - 0.5-V three-stage fully-differential op-amp (CIC 0.18 um)
%% generated by schem_tikz.py; compile with:  pdflatex <this file>
\documentclass[border=2pt]{standalone}
\usepackage[T1]{fontenc}
\usepackage{textcomp}
\usepackage[scaled=0.95]{helvet}
\renewcommand{\familydefault}{\sfdefault}
\usepackage[american, RPvoltages]{circuitikz}
\definecolor{ink}{HTML}{111111}
\definecolor{nodec}{HTML}{1757AC}
\definecolor{valc}{HTML}{B3261E}
\definecolor{dimc}{HTML}{0A6B4F}
\definecolor{mutc}{HTML}{555555}
\definecolor{sepc}{HTML}{BBBBBB}
%% Razavi-style MOS (circuitikz issue #934): arrow at the end of the source terminal, no bubble on the
%% PMOS gate, thicker gate bar (needs circuitikz >= 1.8.x for "gate thickness"), bulk not drawn
\ctikzset{tripoles/mos style=arrows, transistors/arrow pos=end, tripoles/pmos style/nocircle,
          transistors/gate thickness=1.7}
%% one layout unit = %(u)g mm; a MOS is 8 units tall and its gate pin is 5 units from the drain/source line
\ctikzset{bipoles/length=%(rlen).4fmm, tripoles/nmos/width=0.6875, tripoles/pmos/width=0.6875,
          bipoles/thickness=1, transistors/thickness=1.1, sources/scale=1.15, grounds/scale=1.35}
\tikzset{lbl/.style={inner sep=0.5pt, fill=white, fill opacity=0.9, text opacity=1},
         lblnb/.style={inner sep=0.5pt}}
\begin{document}
\begin{circuitikz}[x=%(u)gmm, y=%(u)gmm, line width=0.9pt, color=ink, line cap=round, line join=round]
  \useasboundingbox (0,%(ylo)g) rectangle (200,%(yhi)g);
'''

def half(S, side):
    """signal path of one half; side='p' drawn on the right, side='n' is its mirror image"""
    S.mir = (side == 'n')
    P = lambda s: s if side == 'p' else {'M2': 'M1', 'M4': 'M3', 'MT2': 'MT1', 'MX2': 'MX1'}.get(s, s[:-1] + 'N' if s.endswith('P') else s)
    o1, o1x, d2, o2, c2, vo, vi = (('o1p', 'o1n', 'd2p', 'o2p', 'c2p', 'vop', 'vip') if side == 'p' else ('o1n', 'o1p', 'd2n', 'o2n', 'c2n', 'von', 'vin'))
    tail = 'tb' if side == 'p' else 'ta'
    # first stage (one side)
    S.mos(P('M2'), 108, 31, 'R'); S.mos(P('M4'), 108, 56, 'L'); S.mos(P('MT2'), 108, 14, 'L')
    S.vdd(108, 60); S.gnd(108, 10)
    S.wire((108, 18), (108, 27)); S.dot(108, 22); S.wire((108, 35), (108, 52)); S.dot(108, 44)
    S.pin(113.8, 31, vi, 'R', net='vinp')
    S.node(109.2, 24.3, tail, ha='left')
    # o1 net
    S.wire((108, 44), (139, 44), (139, 2), (175, 2), (175, 14)); S.dot(124, 44); S.dot(130, 44); S.dot(139, 14)
    S.node(112, 45.6, o1, ha='left', va='bottom')
    S.mos(P('MX2'), 124, 14, 'R'); S.gnd(124, 10); S.wire((124, 18), (124, 44))
    S.text(129.6, 14, o1x, ha='left', color=NODE, style='italic')
    # second stage
    S.mos(P('M21P'), 144, 14, 'L'); S.gnd(144, 10); S.wire((144, 18), (144, 52))
    S.mos(P('M22P'), 144, 56, 'R'); S.vdd(144, 60)
    S.mos(P('M24P'), 162, 56, 'L'); S.vdd(162, 60)
    S.wire((149, 56), (157, 56)); S.dot(153, 56); S.wire((153, 56), (153, 49), (144, 49)); S.dot(144, 49)
    S.node(145.2, 30, d2, ha='left')
    S.mos(P('M23P'), 162, 14, 'L'); S.gnd(162, 10); S.wire((162, 18), (162, 52))
    S.text(156.6, 16.2, 'nb', ha='right', va='bottom', color=NODE, style='italic')
    S.node(163.2, 27, o2, ha='left')
    S.dot(162, 46); S.wire((162, 46), (174, 46), (174, 56), (177, 56))
    # third stage
    S.mos(P('M31P'), 182, 56, 'L'); S.vdd(182, 60)
    S.mos(P('M32P'), 182, 14, 'L'); S.gnd(182, 10); S.wire((182, 52), (182, 18))
    S.wire((175, 14), (177, 14))
    S.dot(182, 30); S.wire((182, 30), (196.4, 30)); S.pin(197.2, 30, vo, 'A', net=vo)
    # compensation: RZ + CM2 between o2 and output, CM1 between output and o1
    S.dot(162, 38); S.res(P('RZP'), (162, 38), (171, 38), label_side=1); S.cap(P('CM2P'), (171, 38), (182, 38), label_side=1); S.dot(182, 38)
    S.node(171, 35.2, c2, ha='center', va='top')
    S.dot(193, 30); S.wire((193, 30), (193, 72), (166, 72)); S.cap(P('CM1P'), (166, 72), (150, 72), label_side=-1); S.wire((150, 72), (130, 72), (130, 44))
    S.mir = False

def core(S):
    S.ox, S.oy = 0, 55.5
    half(S, 'p'); half(S, 'n')
    S.mir = False
    # shared items of the first stage
    S.wire((97, 56), (103, 56)); S.dot(100, 56); S.wire((100, 56), (100, 59)); S.node(100, 59.4, 'cmfb', ha='center', va='bottom')
    S.wire((97, 14), (103, 14)); S.dot(100, 14); S.wire((100, 14), (100, 11.5)); S.text(100, 11.0, 'nb', ha='center', va='top', color=NODE, style='italic')
    S.res('RD', (92, 22), (108, 22), label_side=1)
    S.text(100, 75.8, 'Amplifier core  (1st stage: M1-M4, MT1/MT2, RD, MX1/MX2   |   2nd stage: M21-M24   |   3rd stage: M31, M32   |   compensation: CM1, CM2 + RZ)',
           ha='center', va='center', fs=7.4, weight='bold', bg=False)

def bias(S):
    S.ox, S.oy = 0, 2; S.mir = False
    # reference current and bias voltages
    S.vdd(14, 44); S.res('RB', (14, 44), (14, 30), label_side=-1, extra=amps(OP['res']['rb']['current']))
    S.wire((14, 30), (14, 18)); S.mos('MB1', 14, 14, 'R'); S.gnd(14, 10)
    S.mos('MB2', 32, 14, 'L'); S.gnd(32, 10); S.wire((19, 14), (27, 14)); S.dot(23, 14); S.wire((23, 14), (23, 24), (14, 24)); S.dot(14, 24)
    S.node(12.6, 21.6, 'nb', ha='right', va='center')
    S.mos('MB3', 32, 38, 'R'); S.vdd(32, 42, label=True); S.wire((32, 18), (32, 34))
    S.wire((37, 38), (40, 38), (40, 27), (32, 27)); S.dot(32, 27); S.node(41, 27, 'pb', ha='left')
    # n-well bias
    S.vdd(58, 44); S.res('RW1', (58, 44), (58, 27), label_side=-1, extra=amps(OP['res']['rw1']['current']))
    S.res('RW2', (58, 27), (58, 10), label_side=-1, extra=amps(OP['res']['rw2']['current'])); S.gnd(58, 10); S.dot(58, 27)
    S.wire((58, 27), (62, 27)); S.node(62.6, 27, 'nw', ha='left')
    S.text(62.6, 22.6, 'n-well (body)\nof every PMOS', ha='left', va='center', fs=S.fs-0.6, color=MUT)
    # CMFB: sense resistors, level shift, error amplifier
    S.pin(84, 32, 'vop', 'L', net='vop'); S.pin(84, 20, 'von', 'L', net='von')
    S.res('RS1', (84.8, 32), (98, 32), label_side=1, extra=amps(OP['res']['rs1']['current']))
    S.res('RS2', (84.8, 20), (98, 20), label_side=-1, extra=amps(OP['res']['rs2']['current']))
    S.wire((98, 32), (98, 20)); S.dot(98, 26); S.wire((98, 26), (123, 26)); S.dot(106, 26)
    S.mos('ML1', 106, 38, 'L'); S.vdd(106, 42); S.wire((106, 34), (106, 26)); S.text(100.6, 40.2, 'pb', ha='right', va='bottom', color=NODE, style='italic')
    S.node(108, 24.6, 's', ha='left', va='top')
    S.mos('ME1', 128, 26, 'L'); S.mos('ME3', 128, 40, 'L'); S.vdd(128, 44); S.mos('ME0A', 128, 10, 'R'); S.gnd(128, 6)
    S.wire((128, 30), (128, 36)); S.wire((128, 22), (128, 14)); S.dot(128, 18)
    S.wire((123, 40), (120.5, 40), (120.5, 33), (128, 33)); S.dot(128, 33)
    S.node(119.8, 33, 'cmfb', ha='right')
    S.mos('ME2', 152, 26, 'R'); S.mos('ME4', 152, 40, 'R'); S.vdd(152, 44); S.mos('ME0B', 152, 10, 'L'); S.gnd(152, 6)
    S.wire((152, 30), (152, 36)); S.wire((152, 22), (152, 14)); S.dot(152, 18)
    S.wire((157, 40), (159.5, 40), (159.5, 33), (152, 33)); S.dot(152, 33); S.node(160.2, 33, 'e2', ha='left')
    S.res('REA', (128, 18), (152, 18), label_side=1)
    S.node(126.8, 19.6, 'ea', ha='right', va='bottom'); S.node(153.2, 19.6, 'eb', ha='left', va='bottom')
    S.wire((133, 10), (147, 10)); S.dot(140, 10); S.wire((140, 10), (140, 7.5)); S.text(140, 7.0, 'nb', ha='center', va='top', color=NODE, style='italic')
    S.wire((157, 26), (184, 26)); S.dot(174, 26)
    S.mos('ML2', 174, 38, 'R'); S.vdd(174, 42); S.wire((174, 34), (174, 26)); S.text(179.4, 40.2, 'pb', ha='left', va='bottom', color=NODE, style='italic')
    S.node(160, 24.6, 'r', ha='left', va='top')
    S.res('RR', (184, 26), (193.5, 26), label_side=-1, extra=amps(OP['res']['rr']['current'])); S.pin(194.3, 26, 'vocm', 'A', net='vocm')
    S.text(36, 49.6, 'Bias and n-well bias', ha='center', fs=7.4, weight='bold', bg=False)
    S.text(140, 49.6, 'CMFB: resistive sense (RS1, RS2) + level shift (ML1, ML2, RR) + error amplifier (ME0-ME4, REA)', ha='center', fs=7.4, weight='bold', bg=False)
    S.sep((4, 53.0), (196, 53.0)); S.sep((74, 1), (74, 51.5))

LEG = {1: 'Sheet 1 - device names (black) and node names (blue).',
       2: 'Sheet 2 - device dimensions W/L in µm with multiplier (green) and passive values.',
       3: 'Sheet 3 - DC node voltages (blue) and branch currents (red); TT, 25 °C, VDD = 0.5 V, vip = vin = 0.36 V, vocm = 0.25 V, 10 kΩ loads to VSS; I(VDD) = %.2f µA.' % (abs(OP['vsrc']['vdd']['current'])*1e6)}
def build(mode, out):
    S = Sheet(mode); core(S); bias(S)
    S.ox = S.oy = 0; S.mir = False
    S.text(4, 0.8, LEG[mode] + '   Bulk (not drawn): every NMOS to VSS, every PMOS to node nw.   Ground symbol = VSS.', ha='left', va='bottom', color=MUT, bg=False)
    S.write(out + '.tex', 0, 133, LEG[mode].split(' - ')[0] + ' : ' + LEG[mode].split(' - ')[1].split(';')[0])

def vsrc(S, x, ytop, name, desc, side=1, yc=None, ybot=None):
    yc = yc if yc is not None else ytop - 8
    yb = ybot if ybot is not None else yc - 2.7 - 1.2
    S.vsource(x, ytop, yc, yb)
    S.text(x + side*3.5, yc+1.2, name, ha='left' if side > 0 else 'right', dev=True); S.text(x + side*3.5, yc-1.2, desc, ha='left' if side > 0 else 'right', color=DIM)
def opbox(S, x0):
    S.wire((x0, 44), (x0+24, 44), (x0+24, 68), (x0, 68), (x0, 44), lw=1.6)
    S.text(x0+12, 57.5, 'XOP', ha='center', weight='bold', fs=8, bg=False); S.text(x0+12, 54.0, 'my_op (op.sp)', ha='center', fs=7, color=MUT, bg=False)
    for (px, py, nm, ha, va) in [(x0+1, 62, 'vin (−)', 'left', 'center'), (x0+1, 50, 'vip (+)', 'left', 'center'), (x0+23, 62, 'vop', 'right', 'center'), (x0+23, 50, 'von', 'right', 'center'),
                                 (x0+8, 66.6, 'vdd', 'center', 'top'), (x0+8, 45.4, 'vss', 'center', 'bottom'), (x0+18, 45.4, 'vocm', 'center', 'bottom')]:
        S.text(px, py, nm, ha=ha, va=va, fs=7, bg=False)
    S.vdd(x0+8, 68); S.gnd(x0+8, 44)
    vsrc(S, x0+18, 44, 'vocm', '0.25 V', yc=38.2, side=-1)
def loads(S, x0):
    """outputs leave the box at (x0,62) and (x0,50); each has rload // cload to ground"""
    S.wire((x0, 62), (x0+30, 62)); S.pin(x0+30.8, 62, 'vop', 'A')
    S.wire((x0, 50), (x0+4, 50), (x0+4, 38), (x0+30, 38)); S.pin(x0+30.8, 38, 'von', 'A')
    for y, k in ((62, '1'), (38, '2')):
        S.dot(x0+14, y); S.res('rload'+k, (x0+14, y), (x0+14, y-13), label_side=-1, second=('10 kΩ', DIM)); S.gnd(x0+14, y-13)
        S.dot(x0+23, y); S.cap('cload'+k, (x0+23, y), (x0+23, y-13), label_side=1, second=('10 pF', DIM)); S.gnd(x0+23, y-13)
def sheet4(out):
    S = Sheet(1, fs=7.8)
    # ---------- open-loop bench ----------
    opbox(S, 36); loads(S, 60)
    S.wire((36, 62), (12, 62)); vsrc(S, 12, 62, 'vinn', 'comon (0.36 V) + ac', yc=30, side=1)
    S.wire((36, 50), (26, 50)); vsrc(S, 26, 50, 'vinp', 'comon + ac', yc=40, side=1)
    S.node(20, 63.4, 'vinn', ha='center', va='bottom'); S.node(31, 51.4, 'vinp', ha='center', va='bottom')
    S.text(48, 96.5, '(a) Open-loop test circuit   -   1_ac, 2_dc, 3_cmr, 4_psrp, 5_psrn', ha='center', fs=8, weight='bold', bg=False)
    S.text(44, 73.2, 'vdd = supplyp (0.5 V)', ha='left', va='center', fs=6.4, color=DIM)
    # ---------- closed-loop bench ----------
    opbox(S, 142); loads(S, 166)
    S.res('rtest1', (106, 62), (128, 62), label_side=1, second=('20 kΩ', DIM)); S.wire((128, 62), (142, 62))
    S.res('rtest2', (116, 50), (128, 50), label_side=1, second=('20 kΩ', DIM)); S.wire((128, 50), (142, 50))
    vsrc(S, 106, 62, 'vt2', 'incm − vsig', yc=32, side=1); vsrc(S, 116, 50, 'vt1', 'incm + vsig', yc=40, side=1)
    S.node(107, 63.4, 'test2', ha='left', va='bottom'); S.node(115.4, 51.4, 'test1', ha='right', va='bottom')
    S.dot(131, 62); S.res('ra', (131, 62), (131, 73), label_side=-1, second=('23.3 kΩ', DIM)); S.pin(131, 73.8, 'vdd', 'L')
    S.dot(131, 50); S.res('rb', (131, 50), (131, 39), label_side=-1, second=('23.3 kΩ', DIM)); S.pin(131, 38.2, 'vdd', 'R')
    S.dot(139, 62); S.wire((139, 62), (139, 84)); S.res('rtest3', (139, 84), (172, 84), label_side=1, second=('20 kΩ', DIM)); S.wire((172, 84), (172, 62)); S.dot(172, 62)
    S.dot(139, 50); S.wire((139, 50), (139, 28)); S.res('rtest4', (139, 28), (170, 28), label_side=-1, second=('20 kΩ', DIM)); S.wire((170, 28), (170, 38)); S.dot(170, 38)
    S.node(132.6, 60.6, 'vinn', ha='left', va='top'); S.node(132.6, 51.4, 'vinp', ha='left', va='bottom')
    S.text(150, 96.5, '(b) Closed-loop (inverting-type, R1 = R2 = 20 kΩ) test circuit   -   6 to 12', ha='center', fs=8, weight='bold', bg=False)
    S.text(150, 73.2, 'vdd = supplyp (0.5 V)', ha='left', va='center', fs=6.4, color=DIM)
    S.sep((98, 16), (98, 99))
    S.write(out + '.tex', 19, 99.5, 'Sheet 4 : test circuits (open-loop and closed-loop benches)')

def compile_all():
    for k in (1, 2, 3, 4):
        r = subprocess.run(['pdflatex', '-interaction=nonstopmode', '-halt-on-error', f'sheet{k}.tex'], cwd='fig', capture_output=True, text=True, errors='replace')
        if r.returncode != 0: print(r.stdout[-1500:]); raise SystemExit(f'pdflatex failed on sheet{k}.tex')
        subprocess.run(['pdftocairo', '-png', '-r', '260', '-singlefile', f'sheet{k}.pdf', f'sheet{k}'], cwd='fig', check=True)
        subprocess.run(['pdftocairo', '-svg', f'sheet{k}.pdf', f'sheet{k}.svg'], cwd='fig', check=True)
        for ext in ('aux', 'log'):
            p = f'fig/sheet{k}.{ext}'
            if os.path.exists(p): os.remove(p)
        print('built', f'fig/sheet{k}.pdf / .png / .svg')

if __name__ == '__main__':
    os.makedirs('fig', exist_ok=True)
    for mdx in (1, 2, 3): build(mdx, f'fig/sheet{mdx}')
    sheet4('fig/sheet4')
    if '--build' in sys.argv: compile_all()

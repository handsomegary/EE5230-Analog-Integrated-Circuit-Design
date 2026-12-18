"""Tiny schematic drawing helpers on top of matplotlib (lines only, white background)."""
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Polygon

LW = 1.7
FS = 11.5

class Sch:
    def __init__(self, w, h, xlim, ylim):
        self.fig = plt.figure(figsize=(w, h))
        self.ax = self.fig.add_axes([0, 0, 1, 1])
        self.ax.set_xlim(*xlim); self.ax.set_ylim(*ylim)
        self.ax.set_aspect('equal'); self.ax.axis('off')

    # ---- primitives
    def line(self, pts, lw=LW, color='k', ls='-'):
        pts = np.array(pts, float)
        self.ax.plot(pts[:, 0], pts[:, 1], color=color, lw=lw, ls=ls, solid_capstyle='round', solid_joinstyle='round')

    def wire(self, *pts):
        self.line(pts)

    def dot(self, x, y, r=0.07):
        self.ax.add_patch(Circle((x, y), r, fc='k', ec='k', zorder=5))

    def circ(self, x, y, r=0.1, fc='w'):
        self.ax.add_patch(Circle((x, y), r, fc=fc, ec='k', lw=LW, zorder=5))

    def text(self, x, y, s, ha='center', va='center', fs=FS, color='k', **kw):
        self.ax.text(x, y, s, ha=ha, va=va, fontsize=fs, color=color, **kw)

    def gnd(self, x, y):
        self.line([(x, y), (x, y - 0.2)])
        for i, w in enumerate((0.3, 0.2, 0.1)):
            self.line([(x - w, y - 0.2 - 0.1 * i), (x + w, y - 0.2 - 0.1 * i)])

    def vdd(self, x, y, name='VDD'):
        self.line([(x, y), (x, y + 0.2)])
        self.line([(x - 0.3, y + 0.2), (x + 0.3, y + 0.2)])
        self.text(x, y + 0.42, name, fs=FS - 1)

    def term(self, x, y, name, side='l', fs=FS + 1):
        self.circ(x, y, 0.09)
        if side == 'l': self.text(x - 0.2, y, name, ha='right', fs=fs)
        elif side == 'r': self.text(x + 0.2, y, name, ha='left', fs=fs)
        elif side == 't': self.text(x, y + 0.28, name, fs=fs)
        else: self.text(x, y - 0.3, name, fs=fs)

    def netlabel(self, x, y, name, side='l', fs=FS, color='#0033aa'):
        """small flag for a named net"""
        ha = {'l': 'right', 'r': 'left', 't': 'center', 'b': 'center'}[side]
        dx = {'l': -0.1, 'r': 0.1}.get(side, 0); dy = {'t': 0.2, 'b': -0.22}.get(side, 0)
        self.text(x + dx, y + dy, name, ha=ha, fs=fs, color=color, style='italic')

    # ---- MOS: vertical device, gate on the left (mirror=True -> gate on right)
    # returns dict of terminal coordinates g, d, s  (for PMOS: s on top)
    def mos(self, x, y, kind='n', mirror=False, label=None, size=None, lab_side=None, bulk=False):
        sg = -1 if mirror else 1
        gx = x - sg * 0.45      # gate plate
        cx = x - sg * 0.3       # channel
        self.line([(gx, y - 0.4), (gx, y + 0.4)])
        self.line([(cx, y - 0.45), (cx, y + 0.45)], lw=LW + 0.6)
        self.line([(cx, y + 0.3), (x, y + 0.3), (x, y + 0.75)])
        self.line([(cx, y - 0.3), (x, y - 0.3), (x, y - 0.75)])
        gend = x - sg * 1.0
        if kind == 'p':
            self.circ(gx - sg * 0.1, y, 0.09)
            self.line([(gx - sg * 0.19, y), (gend, y)])
            # arrow on source (top) pointing into the channel
            self.ax.annotate('', xy=(cx + sg * 0.02, y + 0.3), xytext=(x, y + 0.3),
                             arrowprops=dict(arrowstyle='-|>', color='k', lw=LW, mutation_scale=9, shrinkA=0, shrinkB=0))
            t = dict(g=(gend, y), s=(x, y + 0.75), d=(x, y - 0.75))
        else:
            self.line([(gx, y), (gend, y)])
            self.ax.annotate('', xy=(x, y - 0.3), xytext=(cx, y - 0.3),
                             arrowprops=dict(arrowstyle='-|>', color='k', lw=LW, mutation_scale=9, shrinkA=0, shrinkB=0))
            t = dict(g=(gend, y), d=(x, y + 0.75), s=(x, y - 0.75))
        side = lab_side or ('l' if mirror else 'r')
        tx = x + (0.15 if side == 'r' else -0.15) + (0 if (side == 'r') != mirror else (-sg * 0.5 if False else 0))
        if side == 'r' and mirror: tx = x + 0.6
        if side == 'l' and not mirror: tx = x - 0.6
        ha = 'left' if side == 'r' else 'right'
        if label: self.text(tx, y + (0.14 if size else 0), label, ha=ha, fs=FS, weight='bold')
        if size: self.text(tx, y - 0.16, size, ha=ha, fs=FS - 2)
        return t

    # ---- MOS used as a horizontal pass switch: channel horizontal, gate above (up=True) or below
    def mosh(self, x, y, kind='n', up=True, label=None, size=None, gate=None, glen=0.55):
        sg = 1 if up else -1
        gy = y + sg * 0.45; cy = y + sg * 0.3
        self.line([(x - 0.4, gy), (x + 0.4, gy)])
        self.line([(x - 0.45, cy), (x + 0.45, cy)], lw=LW + 0.6)
        self.line([(x - 0.3, cy), (x - 0.3, y), (x - 0.75, y)])
        self.line([(x + 0.3, cy), (x + 0.3, y), (x + 0.75, y)])
        gend = gy + sg * glen
        if kind == 'p':
            self.circ(x, gy + sg * 0.1, 0.09)
            self.line([(x, gy + sg * 0.19), (x, gend)])
        else:
            self.line([(x, gy), (x, gend)])
        if gate: self.netlabel(x, gend, gate, side='t' if up else 'b')
        if label:
            self.text(x + 0.12, gy + sg * 0.3, label, ha='left', fs=FS, weight='bold')
        if size:
            self.text(x - 0.12, gy + sg * 0.3, size, ha='right', fs=FS - 2)
        return dict(a=(x - 0.75, y), b=(x + 0.75, y), g=(x, gend))

    def cap(self, x, y, horizontal=True, label=None, val=None, gap=0.09, plate=0.32, lab_dy=0.55):
        if horizontal:
            self.line([(x - gap, y - plate), (x - gap, y + plate)]); self.line([(x + gap, y - plate), (x + gap, y + plate)])
            self.line([(x - 0.6, y), (x - gap, y)]); self.line([(x + gap, y), (x + 0.6, y)])
            if label: self.text(x, y + lab_dy, label, fs=FS, weight='bold')
            if val: self.text(x, y - lab_dy, val, fs=FS - 1)
            return dict(a=(x - 0.6, y), b=(x + 0.6, y))
        self.line([(x - plate, y + gap), (x + plate, y + gap)]); self.line([(x - plate, y - gap), (x + plate, y - gap)])
        self.line([(x, y + 0.6), (x, y + gap)]); self.line([(x, y - gap), (x, y - 0.6)])
        if label: self.text(x + 0.42, y + 0.14, label, ha='left', fs=FS, weight='bold')
        if val: self.text(x + 0.42, y - 0.16, val, ha='left', fs=FS - 1)
        return dict(a=(x, y + 0.6), b=(x, y - 0.6))

    def res(self, x, y, horizontal=False, label=None, val=None, L=1.2):
        n = 6; a = 0.13
        if horizontal:
            xs = np.linspace(x - L / 2 + 0.2, x + L / 2 - 0.2, 2 * n + 1)
            ys = y + a * np.array([0] + [(-1) ** i for i in range(2 * n - 1)] + [0])
            self.line([(x - L / 2, y)] + list(zip(xs, ys)) + [(x + L / 2, y)])
            if label: self.text(x, y + 0.42, label, fs=FS, weight='bold')
            if val: self.text(x, y - 0.42, val, fs=FS - 1)
            return dict(a=(x - L / 2, y), b=(x + L / 2, y))
        ys = np.linspace(y + L / 2 - 0.2, y - L / 2 + 0.2, 2 * n + 1)
        xs = x + a * np.array([0] + [(-1) ** i for i in range(2 * n - 1)] + [0])
        self.line([(x, y + L / 2)] + list(zip(xs, ys)) + [(x, y - L / 2)])
        if label: self.text(x + 0.3, y + 0.14, label, ha='left', fs=FS, weight='bold')
        if val: self.text(x + 0.3, y - 0.16, val, ha='left', fs=FS - 1)
        return dict(a=(x, y + L / 2), b=(x, y - L / 2))

    def inv(self, x, y, label=None, size=None, s=0.45):
        """inverter triangle pointing right, input at (x-s, y), output at (x+s+0.2, y)"""
        self.ax.add_patch(Polygon([(x - s, y + s), (x - s, y - s), (x + s, y)], closed=True, fc='w', ec='k', lw=LW))
        self.circ(x + s + 0.09, y, 0.09)
        if label: self.text(x - 0.12, y, label, fs=FS - 2)
        if size: self.text(x, y - s - 0.3, size, fs=FS - 3)
        return dict(i=(x - s, y), o=(x + s + 0.18, y))

    def opamp(self, x, y, s=1.1, label='OP'):
        """triangle pointing right; inputs at left: inn (top), inp (bottom); out at right tip"""
        self.ax.add_patch(Polygon([(x - s, y + s), (x - s, y - s), (x + s, y)], closed=True, fc='w', ec='k', lw=LW))
        self.text(x - s + 0.22, y + s * 0.5, '−', fs=FS + 2); self.text(x - s + 0.22, y - s * 0.5, '+', fs=FS + 2)
        if label: self.text(x - 0.15, y, label, fs=FS - 1)
        return dict(inn=(x - s, y + s * 0.5), inp=(x - s, y - s * 0.5), out=(x + s, y))

    def save(self, fn):
        self.fig.savefig(fn, facecolor='w')
        plt.close(self.fig)

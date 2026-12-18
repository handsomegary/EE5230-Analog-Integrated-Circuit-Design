import sys
sys.path.insert(0, __file__.rsplit('\\',1)[0].rsplit('/',1)[0])
import hsp, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
# qplot.py file.tr0 out.png t0 t1 "a,b;c,d"   (panels separated by ;)
names, tabs, _ = hsp.read_post2(sys.argv[1])
d = tabs[int(sys.argv[6]) if len(sys.argv)>6 else 0]
t0, t1 = float(sys.argv[3]), float(sys.argv[4])
panels = sys.argv[5].split(';')
x = d[names[0]]; m = (x>=t0)&(x<=t1)
fig, axs = plt.subplots(len(panels), 1, figsize=(9, 2.6*len(panels)), sharex=True)
if len(panels)==1: axs=[axs]
for ax, p in zip(axs, panels):
    for n in p.split(','):
        ax.plot(x[m]*1e6, d[n][m], label=n)
    ax.legend(fontsize=7, loc='right'); ax.grid(True)
plt.tight_layout(); plt.savefig(sys.argv[2], dpi=80)
print(names)

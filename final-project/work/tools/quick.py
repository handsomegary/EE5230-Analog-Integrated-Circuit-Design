import sys; sys.path.insert(0, sys.argv[1])
import hsp, numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
d = hsp.read(sys.argv[2]); print(list(d.keys()), len(d['time']))
t = d['time']*1e6
t0, t1 = float(sys.argv[3]), float(sys.argv[4])
m = (t>=t0)&(t<=t1)
fig, ax = plt.subplots(3,1, figsize=(11,9), sharex=True)
for n in ['ck','ckd','ckdb']: ax[0].plot(t[m], d[n][m], label=n)
for n in ['vin','y','vout']: ax[1].plot(t[m], d[n][m], label=n)
ax[2].plot(t[m], d['x'][m], label='x')
for a in ax: a.legend(); a.grid()
fig.savefig(sys.argv[5], dpi=80)

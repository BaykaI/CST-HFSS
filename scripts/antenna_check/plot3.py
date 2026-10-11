# -*- coding: utf-8 -*-
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path
def load(p):
    xs=[]
    for line in Path(p).read_text(errors="replace").splitlines():
        t=line.replace(',','.').split()
        if len(t)>=2:
            try: xs.append((float(t[0]),float(t[1])))
            except ValueError: pass
    return list(zip(*xs))
def vswr(s): return [(1+10**(x/20.0))/(1-10**(x/20.0)) for x in s]
R = r"C:\WORK\antenna_check"
curves = [
 (R+r"\data\archive_arm_121900\A34_W125_S11_dB.txt", u"исходный A34_W125 (ваш лучший)", "#d1495b", "--", 1.4),
 (R+r"\cst_run\sweep6\big_lr72_S11.txt",             u"увеличенная плата, L_return 72", "#8a8a8a", "-", 1.4),
 (R+r"\cst_run\sweep9\w4.3_S11.txt",              u"+ ширина руки 4,3 мм  (лучший)", "#1f5fbf", "-", 2.4),
]
fig, ax = plt.subplots(figsize=(11,6))
ax.axvspan(824,960,color="#ffd9d9",alpha=.8,lw=0); ax.axvspan(1710,1990,color="#cfe3ff",alpha=.8,lw=0)
for p,lab,c,ls,lw in curves:
    if not Path(p).exists(): continue
    f,s = load(p); ax.plot([x*1000 for x in f], vswr(s), color=c, ls=ls, lw=lw, label=lab)
ax.axhline(2,color="#111",ls=":",lw=1.2); ax.text(2600,2.15,u"цель КСВН = 2",fontsize=9)
ax.set_xlim(600,3000); ax.set_ylim(1,12)
ax.set_xlabel(u"Частота, МГц"); ax.set_ylabel(u"КСВН")
ax.set_title(u"Прогресс согласования: 3,71 / 5,24  →  2,56 / 2,76")
ax.grid(alpha=.3); ax.legend(loc="upper center", fontsize=9)
fig.tight_layout()
out = R + r"\cst_run\export\progress.png"; fig.savefig(out, dpi=140); print("saved", out)

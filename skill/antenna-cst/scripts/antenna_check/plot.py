# -*- coding: utf-8 -*-
import matplotlib
matplotlib.use("Agg")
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
fv, vv = load(r"C:\WORK\antenna_check\cst_run\export\VSWR1.txt")
fs, ss = load(r"C:\WORK\antenna_check\data\archive_arm_121900\A34_W125_S11_dB.txt")
vref = [(1+10**(s/20.0))/(1-10**(s/20.0)) for s in ss]
fig, ax = plt.subplots(figsize=(10,5.5))
ax.axvspan(824,960,color="#cfe3ff",alpha=.6,lw=0)
ax.axvspan(1710,1990,color="#cfe3ff",alpha=.6,lw=0)
ax.plot([f*1000 for f in fv], vv, lw=2, color="#1f5fbf", label=u"Моя пересборка (CST 2026, FD/tet)")
ax.plot([f*1000 for f in fs], vref, lw=1.4, ls="--", color="#d1495b", label=u"Опорная выгрузка A34_W125")
ax.axhline(2, color="#333", lw=1, ls=":")
ax.text(2450, 2.12, "VSWR = 2", fontsize=9)
for x,y,t in [(892,3.694,u"3,69"),(1850,5.254,u"5,25")]:
    ax.annotate(t,(x,y),textcoords="offset points",xytext=(0,6),ha="center",fontsize=10,color="#1f5fbf")
ax.set_xlim(600,3000); ax.set_ylim(1,12)
ax.set_xlabel(u"Частота, МГц"); ax.set_ylabel(u"КСВН")
ax.set_title(u"A34_W125: КСВН, пересборка по макросу против опорного расчёта")
ax.grid(alpha=.3); ax.legend(loc="upper right")
fig.tight_layout()
out = r"C:\WORK\antenna_check\cst_run\export\VSWR_A34_W125.png"
fig.savefig(out, dpi=140)
print("saved", out)

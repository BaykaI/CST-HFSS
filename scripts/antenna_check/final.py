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
best = R + r"\cst_run\sweep22\Q_none_S11.txt"
orig = R + r"\data\archive_arm_121900\A34_W125_S11_dB.txt"
fig, ax = plt.subplots(figsize=(11,6))
ax.axvspan(824,960,color="#ffd9d9",alpha=.8,lw=0); ax.axvspan(1710,1990,color="#cfe3ff",alpha=.8,lw=0)
f,s = load(orig); ax.plot([x*1000 for x in f], vswr(s), color="#d1495b", ls="--", lw=1.5,
                          label=u"исходный A34_W125:  3,71 / 5,24")
f,s = load(best); ax.plot([x*1000 for x in f], vswr(s), color="#1f5fbf", lw=2.6,
                          label=u"итог сессии:  2,54 / 2,61")
ax.axhline(2, color="#111", ls=":", lw=1.3); ax.text(2620,2.15,u"цель КСВН = 2",fontsize=9)
ax.set_xlim(600,3000); ax.set_ylim(1,12)
ax.set_xlabel(u"Частота, МГц"); ax.set_ylabel(u"КСВН")
ax.set_title(u"Итог: 155 расчётов, улучшение вдвое, цель < 2 не достигнута")
ax.grid(alpha=.3); ax.legend(loc="upper center", fontsize=10)
fig.tight_layout(); out = R + r"\cst_run\export\final.png"
fig.savefig(out, dpi=140); print("saved", out)
# итоговые параметры
P = dict(W_sub=120, W_top=95, H_total=95, bow=13, t_sub=1.6, t_ref=1.6, eps_r=4.3,
         L_feed=55.9, feed_gap=0.5, L_cross=8, L_arm=34, alpha_arm=35, w_arm=4.4,
         L_return=71, alpha_return=42, L_ground_h=7, gap_cpw=0.9, w_feed=1.6, w_gnd=2.0,
         D_ref=140, Z_port=50)
txt = "\n".join('StoreParameter "%s", "%s"' % (k, v) for k, v in P.items())
Path(R + r"\cst_run\export\final_parameters.txt").write_text(
    u"Итоговая конфигурация (КСВН 2,54 / 2,61)\n"
    u"Запускать поверх Build_Antenna_A34_W125.mcs, затем RebuildOnParametricChange\n\n" + txt,
    encoding="utf-8")
print("saved parameters")

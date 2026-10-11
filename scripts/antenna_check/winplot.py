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
def vs(s): return [(1+10**(x/20.0))/(1-10**(x/20.0)) for x in s]
R=r"C:\WORK\antenna_check"
fig, ax = plt.subplots(figsize=(11,6))
ax.axvspan(824,960,color="#ffd9d9",alpha=.85,lw=0); ax.axvspan(1710,1990,color="#cfe3ff",alpha=.85,lw=0)
for p,lab,c,ls,lw in (
  (R+r"\data\archive_arm_121900\A34_W125_S11_dB.txt", u"исходная топология:  3,71 / 5,24", "#d1495b","--",1.4),
  (R+r"\cst_run\sweep22\Q_none_S11.txt",             u"она же после 185 расчётов:  2,56 / 2,60", "#8a8a8a","-",1.4),
  (R+r"\cst_run\plate_sweep\S_H200_S11.txt",         u"пластина 200×212 мм:  1,84 / 1,68", "#1f5fbf","-",2.6)):
    if not Path(p).exists(): continue
    f,s=load(p); ax.plot([x*1000 for x in f], vs(s), color=c, ls=ls, lw=lw, label=lab)
ax.axhline(2,color="#111",ls=":",lw=1.4); ax.text(2650,2.13,u"цель КСВН = 2",fontsize=9)
ax.set_xlim(600,3000); ax.set_ylim(1,12); ax.grid(alpha=.3)
ax.set_xlabel(u"Частота, МГц"); ax.set_ylabel(u"КСВН")
ax.set_title(u"Цель достигнута: КСВН < 2 в обеих полосах, с провалом между ними")
ax.legend(loc="upper center", fontsize=9.5)
fig.tight_layout(); out=R+r"\cst_run\export\plate_winner.png"; fig.savefig(out,dpi=140)
print("saved", out)
src=Path(R+r"\cst_run\plate_sweep\S_H200_S11.txt")
d=[]
for line in src.read_text(errors="replace").splitlines():
    t=line.replace(',','.').split()
    if len(t)>=2:
        try: d.append((float(t[0]),float(t[1])))
        except ValueError: pass
Path(R+r"\cst_run\export\plate_VSWR.txt").write_text(
  "Frequency_MHz\tVSWR\n"+"\n".join("%.1f\t%.4f"%(x*1000,(1+10**(s/20.0))/(1-10**(s/20.0))) for x,s in d),
  encoding="utf-8")
Path(R+r"\cst_run\export\plate_geometry.txt").write_text(u"""ПЛАСТИНЧАТЫЙ МОНОПОЛЬ  —  КСВН 1,84 / 1,68

Излучатель — трапеция из листа, режется по контуру:
    высота                 H_pl   = 200 мм
    ширина вверху          W_top  = 212 мм
    ширина внизу (питание) W_bot  = 19 мм
    толщина листа          t_pl   = 0,4 мм  (латунь/медь)

Земля — диск:
    диаметр                D_gnd  = 140 мм
    толщина                t_gnd  = 0,5 мм

Зазор между нижней кромкой трапеции и землёй:
    h_gap  = 1,5 мм   (выставляется при пайке)

Питание: SMA снизу по центру, центральная жила к нижней кромке
трапеции, оплётка к земляному диску.

РЕЗУЛЬТАТ (расчёт CST, тетра-сетка, частотный солвер):
    824-960 МГц    худший КСВН 1,84   (на 826 МГц)
    1710-1990 МГц  худший КСВН 1,68   (на 1853 МГц)
    между полосами максимум 2,39 на 1282 МГц
    КСВН<2 сплошняком: 792-1152 и 1418-3000 МГц
""", encoding="utf-8")
print("saved geometry + vswr")

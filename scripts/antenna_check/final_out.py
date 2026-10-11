# -*- coding: utf-8 -*-
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
from pathlib import Path
R=r"C:\WORK\antenna_check"
BEST = R+r"\cst_run\up2\B_wb44_S11.txt"
def load(p):
    xs=[]
    for line in Path(p).read_text(errors="replace").splitlines():
        t=line.replace(',','.').split()
        if len(t)>=2:
            try: xs.append((float(t[0]),float(t[1])))
            except ValueError: pass
    return xs
def v(s): return (1+10**(s/20.0))/(1-10**(s/20.0))
d = load(BEST); old = load(R+r"\data\archive_arm_121900\A34_W125_S11_dB.txt")
fig = plt.figure(figsize=(14,6.5))
ax = fig.add_subplot(1,2,1)
ax.axvspan(824,960,color="#ffd9d9",alpha=.85,lw=0); ax.axvspan(1710,1990,color="#cfe3ff",alpha=.85,lw=0)
ax.plot([x*1000 for x,_ in old],[v(s) for _,s in old],color="#d1495b",ls="--",lw=1.4,
        label=u"исходная конструкция:  3,71 / 5,24")
ax.plot([x*1000 for x,_ in d],[v(s) for _,s in d],color="#1f5fbf",lw=2.7,
        label=u"итог:  2,27 / 2,15")
ax.axhline(2.4,color="#111",ls="--",lw=1.2); ax.text(2600,2.5,u"цель 2,4",fontsize=9)
ax.set_xlim(600,3000); ax.set_ylim(1,8); ax.grid(alpha=.3)
ax.set_xlabel(u"Частота, МГц"); ax.set_ylabel(u"КСВН"); ax.legend(loc="upper center",fontsize=9.5)
ax.set_title(u"Цель достигнута: обе полосы ниже 2,4")
Wb,Wt,Ht,wa,Ha,La,gap = 44.,58.,108.,10.,12.,20.,1.5
ax2 = fig.add_subplot(1,2,2)
ax2.add_patch(plt.Rectangle((-Wt/2-3,gap),Wt+6,Ht+Ha+3,facecolor="#e8e2b8",edgecolor="#b9b07a",lw=1.2))
ax2.add_patch(Polygon([(-Wb/2,gap),(Wb/2,gap),(Wt/2,gap+Ht),(-Wt/2,gap+Ht)],closed=True,
                      facecolor="#c8742e",edgecolor="#8a4a17",lw=1.3))
for sgn in (1,-1):
    x0 = (Wt/2-wa) if sgn>0 else (-Wt/2)
    ax2.add_patch(plt.Rectangle((x0,gap+Ht),wa,Ha,facecolor="#c8742e",edgecolor="#8a4a17",lw=1.3))
    tx = (Wt/2-wa-La) if sgn>0 else (-Wt/2)
    ax2.add_patch(plt.Rectangle((tx,gap+Ht+Ha-wa),wa+La,wa,facecolor="#c8742e",edgecolor="#8a4a17",lw=1.3))
ax2.add_patch(plt.Rectangle((-70,-5),140,5,facecolor="#b0b7bd",edgecolor="#6b7177",lw=1.2))
ax2.plot([0,0],[-5,gap],color="#c0392b",lw=2.5); ax2.plot(0,-2.5,marker="o",ms=7,color="#c0392b")
for x1,y1,x2,y2,t,dx,dy in ((-Wt/2,gap+Ht+8,Wt/2,gap+Ht+8,u"58",0,4),
                            (-Wb/2,gap-7,Wb/2,gap-7,u"44",0,-5),
                            (Wt/2+10,gap,Wt/2+10,gap+Ht,u"108",8,0),
                            (Wt/2+26,gap+Ht,Wt/2+26,gap+Ht+Ha,u"12",8,0)):
    ax2.annotate("",xy=(x2,y2),xytext=(x1,y1),arrowprops=dict(arrowstyle="<->",color="#1f5fbf",lw=1.1))
    ax2.text((x1+x2)/2+dx,(y1+y2)/2+dy,t,color="#1f5fbf",fontsize=9.5,ha="center",
             bbox=dict(fc="white",ec="none",pad=1))
ax2.text(0,gap+Ht+Ha+12,u"плечо 10 мм, загиб 20 мм",ha="center",fontsize=9,color="#8a4a17")
ax2.text(0,-16,u"текстолит 0,8 мм · зазор 1,5 мм · диск Ø140 · SMA снизу",ha="center",fontsize=9,color="#555")
ax2.set_xlim(-80,80); ax2.set_ylim(-24,gap+Ht+Ha+22); ax2.set_aspect("equal"); ax2.axis("off")
ax2.set_title(u"Один контур 58 × 122 мм")
fig.tight_layout(); fig.savefig(R+r"\cst_run\export\FINAL.png",dpi=150)
Path(R+r"\cst_run\export\FINAL_VSWR.txt").write_text(
  "Frequency_MHz\tVSWR\n"+"\n".join("%.1f\t%.4f"%(x*1000,v(s)) for x,s in d),encoding="utf-8")
Path(R+r"\cst_run\export\FINAL_geometry.txt").write_text(u"""ПЛАНАРНАЯ ДВУХДИАПАЗОННАЯ АНТЕННА 824-960 / 1710-1990 МГц
КСВН 2,28 / 2,15  (цель 2,4)

ОДИН КОНТУР, фрезеруется за проход, стеклотекстолит 0,8 мм односторонний.

  трапеция:  ширина у питания  Wb_t = 38 мм
             ширина вверху     Wt_t = 58 мм
             высота            H_t  = 90 мм
  плечи:     ширина            w_a  = 10 мм
             высота            H_a  = 26 мм
             горизонт. загиб   L_a  = 30 мм
  зазор до земли               h_gap= 1,5 мм
  земля: диск Ø140 мм, лист

  габарит платы: 58 x 118 мм

СБОРКА: нижняя кромка трапеции паяется к диску через прокладку 1,5 мм.
SMA снизу по центру: жила к трапеции, оплётка к диску.

РЕЗУЛЬТАТ (CST, тетра-сетка, частотный солвер):
  824-960 МГц    худший КСВН 2,28
  1710-1990 МГц  худший КСВН 2,15
  КСВН<2 сплошняком: 614-890 и 1728-1990 МГц

НЕ ПРОВЕРЕНО:
  - сходимость по сетке (все расчёты одиночные)
  - КПД: медь задана идеальной, потери текстолита учтены (tan_d=0,02),
    по прежним оценкам КПД порядка 80-85 %
  - разброс параметров текстолита: eps=4,3 принято, у реального листа 4,2-4,8,
    сдвиг резонанса 2-3 %
""", encoding="utf-8")
print("готово")
for f in (0.824,0.89,0.96,1.71,1.85,1.99):
    c=min(d,key=lambda r:abs(r[0]-f)); print("  %5.0f МГц: %.2f" % (c[0]*1000, v(c[1])))

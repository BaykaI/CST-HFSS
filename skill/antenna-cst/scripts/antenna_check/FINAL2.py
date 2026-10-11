# -*- coding: utf-8 -*-
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
from pathlib import Path
R=r"C:\WORK\antenna_check"
def load(p):
    xs=[]
    for line in Path(p).read_text(errors="replace").splitlines():
        t=line.replace(',','.').split()
        if len(t)>=2:
            try: xs.append((float(t[0]),float(t[1])))
            except ValueError: pass
    return xs
def v(s): return (1+10**(s/20.0))/(1-10**(s/20.0))
d = load(R+r"\cst_run\lc4\G_ref_S11.txt"); old = load(R+r"\data\archive_arm_121900\A34_W125_S11_dB.txt")
res = [(round(d[i][0]*1000), round(d[i][1],1)) for i in range(1,len(d)-1)
       if d[i][1]<d[i-1][1] and d[i][1]<=d[i+1][1] and d[i][1]<-6]
fig = plt.figure(figsize=(14,7))
ax = fig.add_subplot(1,2,1)
ax.axvspan(824,960,color="#ffd9d9",alpha=.85,lw=0); ax.axvspan(1710,1990,color="#cfe3ff",alpha=.85,lw=0)
ax.plot([x*1000 for x,_ in old],[v(s) for _,s in old],color="#d1495b",ls="--",lw=1.3,
        label=u"исходная:  3,71 / 5,24")
ax.plot([x*1000 for x,_ in d],[v(s) for _,s in d],color="#1f5fbf",lw=2.8,
        label=u"итог:  2,04 / 2,09")
ax.axhline(2.4,color="#111",ls="--",lw=1.1); ax.text(2620,2.5,u"цель 2,4",fontsize=9)
ax.set_xlim(600,3000); ax.set_ylim(1,8); ax.grid(alpha=.3)
ax.set_xlabel(u"Частота, МГц"); ax.set_ylabel(u"КСВН"); ax.legend(loc="upper center",fontsize=10)
ax.set_title(u"Обе полосы ниже 2,1, минимумы внутри диапазонов")
Wb,Wt,Ht,wa,Ha,La,gap = 32.,58.,80.,10.,26.,30.,1.5
fl, nf, fw, fs = 5.0, 8, 0.5, 0.3
zm = gap+Ht; za = zm+fl+1.5
ax2 = fig.add_subplot(1,2,2)
ax2.add_patch(plt.Rectangle((-Wt/2-3,gap),Wt+6,Ht+fl+1.5+Ha+3,facecolor="#e8e2b8",edgecolor="#b9b07a",lw=1.1))
ax2.add_patch(Polygon([(-Wb/2,gap),(Wb/2,gap),(Wt/2,zm),(-Wt/2,zm)],closed=True,
                      facecolor="#c8742e",edgecolor="#8a4a17",lw=1.2))
x0=-(nf*(fw+fs))/2
for i in range(nf):
    xi=x0+i*(fw+fs)
    if i%2==0: ax2.add_patch(plt.Rectangle((xi,zm),fw,fl,facecolor="#c8742e",edgecolor="#8a4a17",lw=.6))
    else:      ax2.add_patch(plt.Rectangle((xi,za-fl),fw,fl,facecolor="#c8742e",edgecolor="#8a4a17",lw=.6))
for i in range(4):
    z=zm+i*1.4
    ax2.add_patch(plt.Rectangle((12,z),4,0.5,facecolor="#c8742e",edgecolor="#8a4a17",lw=.5))
ax2.add_patch(plt.Rectangle((-Wt/2,za),Wt,wa,facecolor="#c8742e",edgecolor="#8a4a17",lw=1.2))
for sgn in (1,-1):
    x=(Wt/2-wa) if sgn>0 else (-Wt/2)
    ax2.add_patch(plt.Rectangle((x,za),wa,Ha,facecolor="#c8742e",edgecolor="#8a4a17",lw=1.2))
    tx=(Wt/2-wa-La) if sgn>0 else (-Wt/2)
    ax2.add_patch(plt.Rectangle((tx,za+Ha-wa),wa+La,wa,facecolor="#c8742e",edgecolor="#8a4a17",lw=1.2))
ax2.add_patch(plt.Rectangle((-70,-5),140,5,facecolor="#b0b7bd",edgecolor="#6b7177",lw=1.2))
ax2.plot([0,0],[-5,gap],color="#c0392b",lw=2.5); ax2.plot(0,-2.5,marker="o",ms=7,color="#c0392b")
ax2.annotate(u"LC-контур:\n8 пальцев 0,5×5 мм, зазор 0,3\n+ меандр 4 витка",
             xy=(4,zm+3), xytext=(26,zm-14), fontsize=8.5, color="#8a4a17",
             arrowprops=dict(arrowstyle="->",color="#8a4a17",lw=1))
for x1,y1,x2,y2,t,dx,dy in ((-Wt/2,za+Ha+7,Wt/2,za+Ha+7,u"58",0,4),
                            (-Wb/2,gap-7,Wb/2,gap-7,u"32",0,-5),
                            (Wt/2+10,gap,Wt/2+10,zm,u"80",8,0),
                            (Wt/2+26,za,Wt/2+26,za+Ha,u"26",8,0)):
    ax2.annotate("",xy=(x2,y2),xytext=(x1,y1),arrowprops=dict(arrowstyle="<->",color="#1f5fbf",lw=1.1))
    ax2.text((x1+x2)/2+dx,(y1+y2)/2+dy,t,color="#1f5fbf",fontsize=9.5,ha="center",
             bbox=dict(fc="white",ec="none",pad=1))
ax2.text(0,-16,u"текстолит 0,8 мм · зазор 1,5 · диск Ø140 · SMA снизу",ha="center",fontsize=9,color="#555")
ax2.set_xlim(-82,82); ax2.set_ylim(-24,za+Ha+22); ax2.set_aspect("equal"); ax2.axis("off")
ax2.set_title(u"Один контур 58 × 118 мм")
fig.tight_layout(); fig.savefig(R+r"\cst_run\export\FINAL2.png",dpi=150)
Path(R+r"\cst_run\export\FINAL2_VSWR.txt").write_text(
  "Frequency_MHz\tVSWR\n"+"\n".join("%.1f\t%.4f"%(x*1000,v(s)) for x,s in d),encoding="utf-8")
print("резонансы:", res)
for f in (0.824,0.892,0.96,1.71,1.85,1.99):
    c=min(d,key=lambda r:abs(r[0]-f)); print("  %5.0f МГц: %.2f" % (c[0]*1000, v(c[1])))

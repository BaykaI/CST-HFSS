# -*- coding: utf-8 -*-
import json, sys
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
sys.path.insert(0, r"C:\Users\koste\HFSS\reshetca2_review")
from metrics import W, TH, PH
ru = lambda s: s.replace(".", ",")
C = FuncFormatter(lambda x, p: ru("%g" % round(x, 6)))
def cut(name, f, phc):
    S = json.load(open("%s/%s_out/summary.json" % (W, name), encoding="utf-8"))
    a = np.loadtxt(S["ff"][f]["file"])
    Et = (a[:, 0]*np.exp(1j*np.radians(a[:, 1]))).reshape(len(TH), len(PH)); Ep = (a[:, 2]*np.exp(1j*np.radians(a[:, 3]))).reshape(len(TH), len(PH))
    th, ph = np.meshgrid(np.radians(TH), np.radians(PH), indexing="ij")
    Eco = Et*np.sin(ph)+Ep*np.cos(ph); U = abs(Et)**2+abs(Ep)**2
    D = 10*np.log10(4*np.pi*abs(Eco)**2/((U*np.sin(th)).sum()*np.radians(1)*np.radians(3))+1e-30)
    ip = int(round(phc/3)) % len(PH); io = int(round((phc+180)/3)) % len(PH)
    return np.r_[-TH[::-1][:-1], TH], np.r_[D[::-1, io][:-1], D[:, ip]]
V = [("p20_d8_tubes_closed_m12", "«плюс» 20, d 8 (исходный, исправлен)", "#555"),
     ("g32_d8_E1", "6×6 без углов, d 8", "#c0392b"),
     ("g32_d6p5_S", "6×6 без углов, d 6,5, тонкий элемент", "#1f5fbf"),
     ("g32_d6p5_SL16", "то же, стержень 16 мм", "#2e9e5b")]
fig, axs = plt.subplots(1, 2, figsize=(15, 5.2))
for a, (case, phc, ttl) in zip(axs, (("_E20", 90, "луч 20° в E-плоскости (φ = 90°)"), ("_H20", 0, "луч 20° в H-плоскости (φ = 0°)"))):
    for n, lab, col in V:
        try:
            x, y = cut(n + case, "34", phc)
        except Exception:
            continue
        a.plot(x, y - y.max(), color=col, lw=1.5, label=lab)
    a.axvline(20, color="#888", ls=":", lw=1)
    a.set_xlim(-90, 90); a.set_ylim(-35, 1); a.grid(alpha=0.3); a.xaxis.set_major_formatter(C); a.yaxis.set_major_formatter(C)
    a.set_xlabel("θ, град"); a.set_ylabel("нормированная ДН (ко-пол.), дБ"); a.set_title(ttl + ", 34 ГГц", fontsize=10)
    a.legend(fontsize=8, frameon=False, loc="lower right")
fig.suptitle("Сканирование на 20° (CST, сетка 12 на λ): лепесток с обратной стороны — остаток дифракционного (θ ≈ −45…−70°)", fontsize=10)
fig.tight_layout(); fig.savefig(r"C:\Users\koste\HFSS\reshetca2_review\итог\Сканирование_20град_34ГГц.png", dpi=120)

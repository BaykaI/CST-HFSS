# -*- coding: utf-8 -*-
import json, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.size": 10})
r = json.load(open("res2.json")); d = json.load(open("ff.json"))
f = np.array(r["f"]); s = np.array([complex(*z) for z in r["s"]]); a = abs(s); vswr = (1 + a) / (1 - a)
pr = {("Theta" if "(Theta)" in k else "Phi" if "(Phi)" in k else "Abs"): v for k, v in r.items() if k.startswith("1D")}
fp = np.array(pr["Theta"][0]); Et = np.array([complex(*z) for z in pr["Theta"][1]]); Ep = np.array([complex(*z) for z in pr["Phi"][1]])
ER, EL = abs(Et + 1j * Ep), abs(Et - 1j * Ep)
AR = 20 * np.log10((ER + EL) / np.maximum(abs(ER - EL), 1e-30))
# контроль по мониторам
Fm = np.array([float(k) for k in d]); Lm = np.array([d[k]["L"][0] for k in d]); Rm = np.array([d[k]["R"][0] for k in d])
ARm = 20 * np.log10((np.sqrt(np.maximum(Lm, Rm)) + np.sqrt(np.minimum(Lm, Rm))) / (np.sqrt(np.maximum(Lm, Rm)) - np.sqrt(np.minimum(Lm, Rm))))

def band(x, y, lev, lo, hi):
    m = (x >= lo) & (x <= hi) & (y <= lev)
    return (x[m].min(), x[m].max()) if m.any() else None

# 1. КСВН
fig, ax = plt.subplots(1, 3, figsize=(14, 4))
ax[0].plot(f, vswr, "k"); ax[0].set_ylim(1, 10); ax[0].set(xlabel="Частота, ГГц", ylabel="КСВН", title="КСВН, 2–8 ГГц")
for i, (lo, hi) in enumerate([(2.5, 2.85), (4.7, 5.5)]):
    m = (f >= lo) & (f <= hi)
    ax[i + 1].plot(f[m], vswr[m], "k"); ax[i + 1].set_ylim(1, 5)
    b = band(f, vswr, 2, lo, hi)
    t = "КСВН ≤ 2: %.3f–%.3f ГГц" % b if b else "КСВН ≤ 2 не достигается"
    ax[i + 1].set(xlabel="Частота, ГГц", ylabel="КСВН", title=t)
for x in ax: x.axhline(2, ls="--", c="gray"); x.grid(alpha=.3)
plt.tight_layout(); plt.savefig("КСВН.png", dpi=130); plt.close()

# 2. Эллиптичность на оси
fig, ax = plt.subplots(1, 2, figsize=(11, 4))
for i, (lo, hi) in enumerate([(2.5, 2.85), (4.8, 5.3)]):
    m = (fp >= lo) & (fp <= hi); mm = (Fm >= lo) & (Fm <= hi)
    ax[i].plot(fp[m], AR[m], "k", label="пробник на оси")
    ax[i].plot(Fm[mm], ARm[mm], "ko", mfc="w", label="по мониторам ДН")
    ax[i].axhline(3, ls="--", c="gray"); ax[i].set_ylim(0, 20)
    b = band(fp, AR, 3, lo, hi)
    t = "Эллиптичность ≤ 3 дБ: %.3f–%.3f ГГц" % b if b else ""
    ax[i].set(xlabel="Частота, ГГц", ylabel="Коэффициент эллиптичности, дБ", title=t); ax[i].grid(alpha=.3); ax[i].legend()
plt.tight_layout(); plt.savefig("Эллиптичность.png", dpi=130); plt.close()

# 3. ДН: левая (осн.) и правая (кросс) круговые, реализованный КУ, сечения phi=0 и phi=90
def cut(v, p0, comp):
    pts = v["pts"]; g = np.array(v[comp])
    pos = [(t, g[i]) for i, (t, p) in enumerate(pts) if p == p0 or (t == 0)]
    neg = [(-t, g[i]) for i, (t, p) in enumerate(pts) if p == p0 + 180 and t > 0]
    arr = np.array(sorted(pos + neg)); return np.radians(arr[:, 0]), 10 * np.log10(np.maximum(arr[:, 1], 1e-4))
FR = ["2.62", "2.67", "5.0", "5.1"]
fig, ax = plt.subplots(2, 4, figsize=(17, 9), subplot_kw=dict(projection="polar"))
for j, k in enumerate(FR):
    v = d[k]
    for i, p0 in enumerate((0, 90)):
        x = ax[i, j]
        for comp, st, lab in (("L", "k-", "LHCP (основная)"), ("R", "k--", "RHCP (кросс)")):
            th, g = cut(v, p0, comp); x.plot(th, np.maximum(g, -30), st, label=lab)
        x.set_theta_zero_location("N"); x.set_theta_direction(-1); x.set_rlim(-30, 10); x.set_rticks([-30, -20, -10, 0, 10])
        x.set_title("%s ГГц, φ = %d°" % (k.replace(".", ","), p0), pad=14)
        if i == 0 and j == 0: x.legend(loc="lower left", bbox_to_anchor=(-0.25, -0.15), fontsize=8)
fig.suptitle("ДН по реализованному КУ, дБи (круговые составляющие)", y=0.99)
plt.tight_layout(); plt.savefig("ДН.png", dpi=120); plt.close()
print(band(f, vswr, 2, 2.5, 2.85), band(f, vswr, 2, 4.7, 5.5), band(fp, AR, 3, 2.5, 2.85), band(fp, AR, 3, 4.8, 5.3))
i = np.argmin(vswr[(f>2.5)&(f<2.85)]); print("vswr min low", f[(f>2.5)&(f<2.85)][i], vswr[(f>2.5)&(f<2.85)][i])

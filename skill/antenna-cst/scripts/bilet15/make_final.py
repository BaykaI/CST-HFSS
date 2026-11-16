# -*- coding: utf-8 -*-
"""Сводка итоговых результатов для записки (все числа считаются из файлов расчёта).
  make_final.py cand.json fd_tag td_tag mesh_tag tol.json -> final.json"""
import json
import sys

import numpy as np

sys.path.insert(0, r"C:\WORK\bilet15")
import netopt as no

ROOT = r"C:\WORK\bilet15"
cand, fd, td, tm, tolf = sys.argv[1:6]
P = json.load(open(cand, encoding="utf-8"))["P"]
M = {k: json.load(open(r"%s\runs\%s\metrics.json" % (ROOT, k), encoding="utf-8")) for k in (fd, td, tm)}
full = dict(M[fd]["params"])
full.update(P)


def vsw(tag):
    d = np.load(r"%s\runs\%s\data.npz" % (ROOT, tag))
    f, g = d["f"], np.abs(d["s11"])
    return f, (1 + g) / (1 - g), g


f, v, g = vsw(fd)
sel = (f >= 1.365) & (f <= 1.635)
mins = [float(f[i]) for i in range(1, len(f) - 1) if g[i] < g[i - 1] and g[i] <= g[i + 1] and 1.25 < f[i] < 1.78 and g[i] < 0.2]
# ДН
c = np.load(r"%s\runs\%s\ffcut.npz" % (ROOT, fd))
th = c["th"].astype(float)


def hpbw(co):
    gd = 10 * np.log10(co / co.max())
    i = int(np.argmax(co))
    l = i
    while gd[l - 1] > -3:
        l -= 1
    r = i
    while gd[r + 1] > -3:
        r += 1
    tl = np.interp(-3, [gd[l - 1], gd[l]], [th[l - 1], th[l]])
    tr = np.interp(-3, [gd[r + 1], gd[r]], [th[r + 1], th[r]])
    return tr - tl


keys = sorted(k[:6] for k in c.files if k.endswith("_E_co"))
hE = [hpbw(c[k + "_E_co"]) for k in keys]
hH = [hpbw(c[k + "_H_co"]) for k in keys]
xp = []
fbr = []
ib = int(np.argmin(abs(abs(th) - 180)))
for k in keys:
    for pl in "EH":
        co, x = c["%s_%s_co" % (k, pl)], c["%s_%s_x" % (k, pl)]
        xp.append(10 * np.log10(x.max() / co.max()))
    co = c[k + "_E_co"]
    fbr.append(10 * np.log10(co.max() / (co[ib] + c[k + "_E_x"][ib])))
# сетки
mesh = []
for tag, name in ((tm, "гексаэдры, рабочая (32 шага на λ)"), (td, "гексаэдры, мелкая (60 шагов на λ)"),
                  (fd, "тетраэдры, частотная область с адаптацией")):
    m = M[tag]
    mesh.append([name, m["zline"], m["vswr_max_band"], m["band14"], m["t_min"]])
# аналитика линии
z0, ee = no.ms(full["w"], h=full["hf"], er=full["epsf"])
lg = 299.792458 / 1.5


def zl(w):
    z, e = no.ms(w, h=full["hf"], er=full["epsf"])
    return z, lg / np.sqrt(e)


an = dict(z_w=z0, z_w1=zl(full["w1"])[0], z_w2=zl(full["w2"])[0], z_wt=zl(full["wt"])[0],
          l1_lg=full["l1"] / zl(full["w1"])[1], l2_lg=full["l2"] / zl(full["w2"])[1],
          lst_lg=full["Lst"] / zl(full["wt"])[1], lg_w=zl(full["w"])[1],
          f_slot=299.792458 / (2 * full["Ls"] * np.sqrt((1 + full["epsf"]) / 2)))
t = json.load(open(tolf, encoding="utf-8"))
mc = np.array(t["mc"])
R = dict(P=full, vswr_fd=M[fd]["vswr_max_band"], vswr_td=M[td]["vswr_max_band"],
         band14=M[fd]["band14"], band14_td=M[td]["band14"], band2=M[fd]["band2"],
         band14_pct=200 * (M[fd]["band14"][1] - M[fd]["band14"][0]) / sum(M[fd]["band14"]),
         minima=mins, vswr_at=M[fd]["vswr_at"], gain=M[fd]["gmax_dbi"], eff=M[fd]["eff"],
         hpbw_E=[min(hE), max(hE)], hpbw_H=[min(hH), max(hH)], xpol=max(xp), fb=[min(fbr), max(fbr)],
         mesh=mesh, an=an, tol_one=t["one"], tol_nom=t["nominal"], mc_max=float(mc.max()),
         mc_mean=float(mc.mean()), mc_n=len(mc), tol_fd_shift=M[fd]["vswr_max_band"] - t["nominal"])
json.dump(R, open(r"%s\final.json" % ROOT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps({k: R[k] for k in ("vswr_fd", "vswr_td", "band14", "band14_pct", "minima", "hpbw_E", "hpbw_H",
                                     "xpol", "fb", "an", "mc_max", "tol_nom")}, ensure_ascii=False, indent=0))

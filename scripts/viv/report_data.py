# -*- coding: utf-8 -*-
"""Данные для графиков отчёта (report_data.json). Все числа - из расчётов проекта."""
import json
import math
import os
import sys

import numpy as np

os.environ.setdefault("CORE_FMT", "core_s3.8_M4pi1200_Lf60_Mp1200_Lp6.38_m%+.2f")
os.environ.setdefault("ATT_FMT", "att_M4pi1200_La22_Lr14_Lt4_tf0.1_s3.8_La20_Rs100_m%g")
os.environ.setdefault("TR_TAG", "trS38_full")
os.environ["ARR_TAG"] = "arr8x"
sys.argv = [sys.argv[0], "qc", "tbits=5", "tlsb=45", "cpl4", "noatt", "ttd", "dline=1", "comp=ideal", "hyb=4"]
sys.path.insert(0, r"C:\WORK\viv")
sys.path.insert(0, r"C:\WORK\fps")
import sysmodel2 as sm
from taylor import taylor

OUT = {}
r1 = lambda a, n=2: [round(float(x), n) for x in a]

# ---- A. кросс-поляризация: диагональный разрез φ = 45°/225°, луч (30°, 45°), 14.25 ГГц, старая и новая решётки
w1 = np.array(taylor(8, 25, 4))
idx = np.arange(64)
x = (idx % 8 - 3.5) * 11.505
y = (idx // 8 - 3.5) * 11.505
tw = w1[idx % 8] * w1[idx // 8]
kk = 2 * math.pi * 14.25 / 299.792458
u0 = v0 = math.sin(math.radians(30)) * math.cos(math.radians(45))
wv = tw * np.exp(-1j * kk * (x * u0 + y * v0))
A = {}
for tag in ("arr8eA", "arr8x"):
    ff = np.load(r"C:\WORK\viv\work\%s_ff_ff.npz" % tag)
    th, ph, Et, Ep = ff["theta"], ff["phi"], ff["Et"], ff["Ep"]
    E1, E2 = wv @ Et, wv @ Ep
    c, s = np.cos(np.radians(ph)), np.sin(np.radians(ph))
    co, xp = E1 * c - E2 * s, E1 * s + E2 * c
    pk = abs(co).max()
    rows = []
    for p0, sg in ((225, -1), (45, 1)):
        sel = np.where(np.isclose(ph, p0))[0]
        for i in sel:
            rows.append((sg * th[i], 20 * np.log10(abs(co[i]) / pk + 1e-9), 20 * np.log10(abs(xp[i]) / pk + 1e-9)))
    rows = sorted(set(rows))
    A[tag] = dict(th=r1([r[0] for r in rows], 1), co=r1([r[1] for r in rows]), xp=r1([r[2] for r in rows]))
OUT["xpol_cut"] = A

# ---- B. диаграмма Σ в E-плоскости, луч 30°, итоговая конфигурация с синтезом фаз, 3 частоты
X = np.load(r"C:\WORK\viv\work\synth_ph_x_qc5.npz")
sm.EXTRA.clear()
sm.EXTRA[(30, 0)] = np.exp(1j * X["30_0"][:64])
m, ma, uu, vv, t = sm.steer(30, 0)
sel0 = np.where(np.isclose(sm.ph, 0))[0]
sel1 = np.where(np.isclose(sm.ph, 180))[0]
B = {}
for k in range(3):
    aA = sm.network(m, ma, sm.Q["sum"], k)[0]
    G = sm.gain(aA) if k == 1 else sm.af_pattern(aA, k)
    pts = [(sm.th[i], G[i]) for i in sel0] + [(-sm.th[i], G[i]) for i in sel1]
    pts = sorted(dict(pts).items())
    gmax = max(g for _, g in pts)
    B["%.2f" % sm.FR[k]] = dict(th=r1([p[0] for p in pts], 1), g=r1([10 * np.log10(p[1] / gmax + 1e-12) for p in pts]),
                                peak=round(10 * math.log10(gmax), 2))
OUT["sum_cut"] = B

# ---- E. фазовращатель: набег фазы от уровня намагниченности m на трёх частотах
mg = np.linspace(1, -1, 41)
OUT["ps"] = dict(m=r1(mg, 3), **{"%.2f" % sm.FR[k]: r1([math.degrees(float(sm._advF[k](v))) for v in mg], 1)
                                  for k in range(3)})

# ---- I. распределение квадранта относительно Тейлора, 14.25 ГГц: диэлектрический quadC и воздушный rquadD
tq = np.array(taylor(8, 25, 4))[4:]
tw16 = np.array([tq[rx] * tq[ry] for rx in range(4) for ry in range(4)])
Q = {}
for tag in ("quadC", "rquadD"):
    d = json.load(open(r"C:\WORK\fps\out\%s.json" % tag))
    f = np.array(d["f"])
    i = int(np.argmin(abs(f - 14.25)))
    out = np.array([complex(*d["S%d,1" % (2 + p)][i]) for p in range(16)])
    a = 20 * np.log10(abs(out) / tw16)
    Q[tag] = r1(a - a.mean())
    s11 = np.array([complex(*z) for z in d["S1,1"]])
    band = (f >= 13.4) & (f <= 15.1)
    Q[tag + "_s11"] = dict(f=r1(f[band][::3], 3), s=r1(20 * np.log10(abs(s11[band][::3]))))
OUT["quad"] = Q

# ---- F. воздушные ответвители: деление и max(|S11|,|S41|) по частоте
sys.path.insert(0, r"C:\WORK\fps")
from channel import load
F = {}
for tag, R in (("rA4e", 5.25), ("rB4d", 1.45), ("rC4d", 3.34), ("cA4", 5.25), ("cB4", 1.45), ("cC4", 3.34)):
    fq = np.linspace(13.5, 15.0, 31)
    _, S, pm = load(tag + "_full", fq)
    o = [pm.index((p, 1)) for p in (1, 2, 3, 4)]
    s11, s21, s31, s41 = S[:, o[0], o[0]], S[:, o[1], o[0]], S[:, o[2], o[0]], S[:, o[3], o[0]]
    F[tag] = dict(f=r1(fq, 3), ratio=r1(20 * np.log10(abs(s21) / abs(s31)), 3), R=R,
                  mis=r1(20 * np.log10(np.maximum(abs(s11), abs(s41)))))
OUT["cpl"] = F

# ---- H. профиль дальности (СШП), лучи 0° и 30° E
H = {}
for b in ("0_0", "30_0"):
    d = np.load(r"C:\WORK\viv\work\uwb_%s.npz" % b)
    r = d["r"] * 100 if d["r"].max() < 5 else d["r"]
    sel = np.abs(r) <= 60
    step = max(1, int(sel.sum() / 300))
    H[b] = dict(r=r1(r[sel][::step], 2), p=r1(d["p"][sel][::step]), pc=r1(d["pc"][sel][::step]),
                ideal=r1(d["ideal_p"][sel][::step]))
OUT["uwb"] = H

json.dump(OUT, open(r"C:\WORK\viv\work\report_data.json", "w"), ensure_ascii=False)
print("готово:", {k: (list(v.keys()) if isinstance(v, dict) else len(v)) for k, v in OUT.items()})
print("uwb r range", H["0_0"]["r"][0], H["0_0"]["r"][-1], "p max", max(H["0_0"]["p"]))

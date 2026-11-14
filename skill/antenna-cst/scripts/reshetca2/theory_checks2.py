# -*- coding: utf-8 -*-
"""Проверки к обсуждению (для статьи): склон дифракционного лепестка при шаге 6,5 мм, прогноз уровня лепестка по ДН излучателя
в составе решётки при 8 мм, влияние квантования фаз, КПД. -> итог\\theory_checks2.json"""
import json
import os

import numpy as np

from synth import Array, FR, PHr, steer, SCANS, evaluate
from laws import cosn_ped

HERE = os.path.dirname(os.path.abspath(__file__))
D2 = json.load(open(os.path.join(HERE, "article", "data2.json"), encoding="utf-8"))
des = {d["key"]: d for d in D2["designs"]}
th = np.arange(-90, 91, 1.0)
x = np.array(D2["x"])


def hcut_elem(B, f):
    """H-сечение ДН центрального излучателя в составе решётки, дБ от максимума, θ = −90…90."""
    e = np.zeros(B.N, complex)
    e[int(np.argmin(np.hypot(*B.pos.T)))] = 1
    Et, Ep = B.field(e, f)
    Eco = Et * np.sin(PHr) + Ep * np.cos(PHr)
    eh = np.r_[np.abs(Eco[90:0:-1, 60]), np.abs(Eco[:91, 0])]
    return 20 * np.log10(eh / eh.max() + 1e-12)


out = {"skirt": [], "forecast": {}, "quant": {}}
# склон дифракционного лепестка: 6×6 без углов, 6,5 мм, Т, закон (1) p = 0,4, отклонение 20° в H
A = Array("pp_g32_d6p5_S")
r = np.hypot(A.pos[:, 0], A.pos[:, 1])
amp = cosn_ped(A.pos, 6.5, p=0.4, n=2)
for f in FR:
    edb = hcut_elem(A, f)
    k = 2 * np.pi * float(f) / 299.792458
    u0 = np.sin(np.radians(20))
    AF = np.array([abs(np.sum(amp * np.exp(1j * k * A.pos[:, 0] * (np.sin(np.radians(t)) - u0)))) for t in th])
    AFdb = 20 * np.log10(AF / AF.max())
    tot = AFdb + edb
    mm = (th > 5) & (th < 35)
    im = int(np.argmax(np.where(mm, tot, -99)))
    sel = (th <= -40) & (th >= -80)
    i = int(np.argmax(np.where(sel, tot, -99)))
    c = des["B4"]["cases"]["H20"]["f"][f]
    cut = np.array(c["cut"])
    j = int(np.argmax(np.where((x <= -40) & (x >= -80), cut, -99)))
    lam = 299.792458 / float(f)
    sg = u0 - lam / 6.5
    out["skirt"].append({"f": f, "sin_thg": float(sg), "thg": float(np.degrees(np.arcsin(sg))) if abs(sg) <= 1 else None,
                         "af_db": float(AFdb[i]), "el_db": float(edb[i] - edb[im]), "est": float(tot[i] - tot[im]), "th_est": float(th[i]),
                         "fw": float(cut[j] - cut.max()), "th_fw": float(x[j]), "af_70": float(AFdb[20]), "af_90": float(AFdb[0])})
# прогноз уровня дифракционного лепестка по ДН центрального излучателя в решётке, 8 мм, отклонение 20° в H
for lab, pp in (("A3", "pp_g25_d8_E1"), ("C3", "pp_g25_d8_S")):
    B = Array(pp)
    rows = []
    for f in FR:
        edb = hcut_elem(B, f)
        lam = 299.792458 / float(f)
        thg = float(np.degrees(np.arcsin(np.sin(np.radians(20)) - lam / 8)))
        th0 = des[lab]["cases"]["H20"]["f"][f]["th"]
        est = float(edb[int(round(thg)) + 90] - edb[int(round(th0)) + 90])
        rows.append({"f": f, "thg": thg, "est": est, "fw": des[lab]["cases"]["H20"]["f"][f]["sll"], "th_fw": des[lab]["cases"]["H20"]["f"][f]["sll_at"][0]})
    out["forecast"][lab] = rows
# квантование фаз: 5×5 (8 мм, Т), закон (1) p = 0,4, 4 луча × 3 частоты
A3 = Array("pp_g25_d8_S")
a = cosn_ped(A3.pos, 8.0, p=0.4, n=2)
out["quant"]["base"] = evaluate(A3, a)["worst"]
for bits in (4, 5):
    q = 360 / 2 ** bits
    w = -99
    for c, (t0, p0) in SCANS.items():
        v = steer(A3.pos, a, t0, p0)
        vq = np.abs(v) * np.exp(1j * np.radians(np.round(np.degrees(np.angle(v)) / q) * q))
        for f in FR:
            w = max(w, A3.metrics(vq, f)["sll"])
    out["quant"]["%d" % bits] = float(w)
# КПД по нормали: КНД − КУ по всем решёткам и частотам
dg = [des[k]["cases"]["bs"]["f"][f]["D"] - des[k]["cases"]["bs"]["f"][f]["RG"] for k in des for f in FR]
out["loss_db"] = [float(min(dg)), float(max(dg))]
out["eff"] = [float(10 ** (-max(dg) / 10)), float(10 ** (-min(dg) / 10))]
json.dump(out, open(os.path.join(HERE, "итог", "theory_checks2.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1)[:3000])

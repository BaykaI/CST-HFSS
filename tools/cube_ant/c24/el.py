# -*- coding: utf-8 -*-
"""ДН по углу места для серии «подъём луча» (c24).
Из runs/<тег>/ff.npz: G(θ, φ) реализованный КУ (линейно), tot полный КПД.
Средняя по азимуту ДН: КУ_ср(e) = среднее по φ G(θ = 90° − e), дБи; КНД по направлению D = G / tot.
Метрики на частоту: угол максимума средней ДН e_max, КУ_ср у горизонта (e = 0), на ±10°, на −40°, на +30°,
наибольший КУ_ср, «спад вверх» (КУ_ср на e_max+20° относительно максимума), доля мощности выше горизонта.
  el.py тег [тег ...]   -> таблица; как модуль: el(tag) -> dict"""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(r"C:\WORK\cube_ant")


def db(x):
    return 10 * np.log10(np.maximum(x, 1e-12))


def el(tag, root=ROOT / "runs"):
    d = Path(root) / tag
    z = np.load(d / "ff.npz")
    th, freqs, G, tot = z["th"], z["freqs"], z["G"], z["tot"]
    e = 90.0 - th
    out = {}
    for i, f in enumerate(freqs):
        g = G[i].mean(axis=1)                       # средний по азимуту КУ (лин)
        D = g / max(float(tot[i]), 1e-9)            # КНД (средний по азимуту)
        k = int(np.argmax(g))
        gi = lambda a: float(db(np.interp(a, e[::-1], g[::-1])))
        s = np.sin(np.radians(th))
        up = np.trapezoid((g * s)[th <= 90], np.radians(th[th <= 90]))
        dn = np.trapezoid((g * s)[th >= 90], np.radians(th[th >= 90]))
        rip = G[i][(th >= 80) & (th <= 100)]
        out["%.3f" % f] = dict(
            e_max=float(e[k]), g_max=float(db(g[k])), g0=gi(0.0), gp10=gi(10.0), gm10=gi(-10.0), gm40=gi(-40.0),
            gp30=gi(30.0), D0=float(db(np.interp(0.0, e[::-1], D[::-1]))), tot=float(tot[i]),
            up_share=float(up / max(up + dn, 1e-12)), az_rip=float(db(rip.max(axis=1) / np.maximum(rip.min(axis=1), 1e-12)).max()),
            curve=[float(x) for x in db(g)], e=[float(x) for x in e])
    return out


def row(tag):
    try:
        r = el(tag)
    except Exception as ex:
        return "%-22s нет ДН (%s)" % (tag, ex)
    s = []
    for f in ("0.920", "1.795"):
        if f in r:
            q = r[f]
            s.append("%s: e_max %+3.0f°, G0 %+5.1f, +10 %+5.1f, −10 %+5.1f, −40 %+5.1f, max %+5.1f, верх %3.0f%%" % (
                f, q["e_max"], q["g0"], q["gp10"], q["gm10"], q["gm40"], q["g_max"], 100 * q["up_share"]))
    m = {}
    try:
        m = json.load(open(ROOT / "runs" / tag / "metrics.json", encoding="utf-8"))
    except Exception:
        pass
    k = m.get("K", {})
    return "%-22s K %s/%s | %s" % (tag, ("%.2f" % k["B8"]) if "B8" in k else "-", ("%.2f" % k["B3"]) if "B3" in k else "-",
                                    " | ".join(s))


if __name__ == "__main__":
    for t in sys.argv[1:]:
        print(row(t))

# -*- coding: utf-8 -*-
"""Грубая разведка: один экземпляр CST, одна модель, серия наборов параметров.
  explore.py <метка> "k=v k=v" "k=v ..." ...     (каждый набор - отличия от P0 + общих, общие - первым аргументом с @)
Для каждого набора: КСВН в полосе, эллиптичность в зените по частотам 2,25..2,65, |Ex|,|Ey| и разность фаз,
минимум эллиптичности в конусе 45° (сетка 15°) на частотах полосы. Итог - out/<метка>_explore.json"""
import json
import sys
import time

import numpy as np

import ant

ant.FREQS = [2.25, 2.3, 2.35, 2.4, 2.425, 2.45, 2.475, 2.5, 2.55, 2.6, 2.65]
BAND = [2.4, 2.425, 2.45, 2.475, 2.5]
tag = sys.argv[1]
direct = False
mod = "probe"
slits = False
common = {}
sets = []
for a in sys.argv[2:]:
    if a.startswith("@"):
        for kv in a[1:].split():
            k, v = kv.split("=")
            if k == "direct":
                direct = bool(float(v))
            elif k == "mod":
                mod = v
            elif k == "slits":
                slits = bool(float(v))
            else:
                common[k] = float(v)
    else:
        sets.append({k: float(v) for k, v in (kv.split("=") for kv in a.split())})
if not sets:
    sets = [{}]
pts = [(0, 0)] + [(t, p) for t in (15, 30, 45) for p in range(0, 360, 15)]
th = np.array([a for a, _ in pts], float)
c = ant.Cst(ant.W / "work" / (tag + ".cst"))
if mod == "ac":
    import ant_ac
    P00 = ant_ac.P0
elif mod == "cp":
    import ant_cp
    P00 = ant_cp.P0
elif mod == "st":
    import ant_st
    P00 = ant_st.P0
else:
    P00 = ant.P0
P = dict(P00)
P.update(common)
if mod == "ac":
    ant_ac.build(c, P, patch_slot="slits" if slits else bool(P.get("sx", 0) > 0 or any(st.get("sx", 0) > 0 for st in sets)))
elif mod == "cp":
    ant_cp.build(c, P)
elif mod == "st":
    ant_st.build(c, P, upper_slot=bool(P.get("sx2", 0) > 0))
else:
    ant.build(c, P, direct=direct)
res = []
for i, s in enumerate(sets):
    t0 = time.time()
    P = dict(P00)
    P.update(common)
    P.update(s)
    try:
        st = ant.solve(c, P)
        f, s11 = ant.read_s11(c)
        ff = ant.export_ff(c, pts, tag)
    except Exception as e:
        ant.log("сбой:", s, e)
        continue
    a = np.abs(s11)
    vs = (1 + a) / (1 - a)
    band = (f >= 2.4) & (f <= 2.5)
    # полоса по КСВН 1,4 и 2
    row = dict(s=s, vswr_max=float(vs[band].max()), cells=st)
    bs = {}
    cone = {}
    for q, d in ff.items():
        Et, Ep = d["Et"], d["Ep"]
        Er = (Et + 1j * Ep) / np.sqrt(2)
        El = (Et - 1j * Ep) / np.sqrt(2)
        r = (np.abs(Er) - np.abs(El)) / (np.abs(Er) + np.abs(El))
        bs[q] = (float(r[0]), float(abs(Et[0])), float(abs(Ep[0])), float(np.degrees(np.angle(Ep[0] / Et[0]))))
        cone[q] = float(r.min()) if r[0] >= 0 else float(r.max())
    row["bs"] = bs
    row["cone"] = cone
    row["cone_band_min"] = min(cone[q] for q in BAND)
    ok14 = vs <= 1.4
    ok2 = vs <= 2.0
    fl = f[ok14]
    row["f14"] = [float(fl.min()), float(fl.max())] if len(fl) else None
    fl = f[ok2]
    row["f2"] = [float(fl.min()), float(fl.max())] if len(fl) else None
    k = np.argmin(a)
    row["fmin"] = float(f[k])
    res.append(row)
    ant.log("[%d/%d] %s  (%.0f с)" % (i + 1, len(sets), s, time.time() - t0))
    ant.log("   КСВН в полосе макс %.2f, S11 мин на %.3f; КСВН<=1,4: %s; <=2: %s; конус(полоса) мин %.2f" %
            (row["vswr_max"], row["fmin"], row["f14"], row["f2"], row["cone_band_min"]))
    ant.log("   зенит: " + "  ".join("%.3g:%+.2f(%.0f°)" % (q, bs[q][0], bs[q][3]) for q in ant.FREQS))
    ant.log("   конус: " + "  ".join("%.3g:%+.2f" % (q, cone[q]) for q in ant.FREQS))
    e0 = max(max(bs[q][1], bs[q][2]) for q in ant.FREQS)
    ant.log("   |Ex| : " + "  ".join("%.3g:%.2f" % (q, bs[q][1] / e0) for q in ant.FREQS))
    ant.log("   |Ey| : " + "  ".join("%.3g:%.2f" % (q, bs[q][2] / e0) for q in ant.FREQS))
    np.savez(ant.W / "out" / ("%s_%d_ff.npz" % (tag, i)), f=f, s11=s11, theta=th, phi=np.array([b for _, b in pts]),
             freqs=np.array(ant.FREQS), Et=np.array([ff[q]["Et"] for q in ant.FREQS]),
             Ep=np.array([ff[q]["Ep"] for q in ant.FREQS]), P=json.dumps(P))
    (ant.W / "out" / (tag + "_explore.json")).write_text(json.dumps(dict(common=common, direct=direct, res=res),
                                                                    ensure_ascii=False, indent=1), encoding="utf-8")
c.close()
ant.log("DONE")

# -*- coding: utf-8 -*-
"""Итоговый расчёт с нуля: построение выбранного варианта, расчёт на рабочей и на мелкой сетке, полная выгрузка
дальнего поля (theta 0..90 шаг 5 x phi 0..355 шаг 5 + сечения phi = 0/45/.../315 шагом 1°) на 2,400/2,425/2,450/
2,475/2,500 ГГц, метрики (КСВН, эллиптичность со знаком в конусе 45°, КУ ПКП, ширина луча, сверка с круговыми
компонентами CST), JSON + npz.
  final.py <метка> mod=probe|st|ac [nsw2=32] [k=v ...]"""
import json
import sys
import time

import numpy as np

import ant
import ant_st
import ant_ac

tag = sys.argv[1]
mod = "probe"
nsw2 = 32
over = {}
for a in sys.argv[2:]:
    k, v = a.split("=", 1)
    if k == "mod":
        mod = v
    elif k == "nsw2":
        nsw2 = int(v)
    else:
        over[k] = float(v)
P = dict({"st": ant_st.P0, "ac": ant_ac.P0}.get(mod, ant.P0))
P.update(over)
c = ant.Cst(ant.W / "work" / (tag + ".cst"))
t0 = time.time()
if mod == "st":
    ant_st.build(c, P, upper_slot=bool(P.get("sx2", 0) > 0))
elif mod == "ac":
    ant_ac.build(c, P, patch_slot="slits")
else:
    ant.build(c, P, direct=bool(P.get("direct", 0)))
pts = ant.ff_points(5, cuts=True)
res = dict(tag=tag, mod=mod, P=P, freqs=ant.FREQS)
for lvl, (nsw, near, box) in (("base", (20, 20, 10)), ("fine", (nsw2, nsw2, 20))):
    st = ant.solve(c, P, nsw=nsw, near=near, box=box, t=7200)
    f, s = ant.read_s11(c)
    ff = ant.export_ff(c, pts, tag + "_" + lvl)
    m = ant.metrics(f, s, ff, pts)
    a = np.abs(s)
    vs = (1 + a) / (1 - a)
    ok = vs <= 1.4
    m["solve"] = st
    m["f14"] = [float(f[ok].min()), float(f[ok].max())] if ok.any() else None
    # непрерывный участок КСВН <= 1,4, содержащий 2,45 ГГц
    i0 = int(np.argmin(abs(f - 2.45)))
    if ok[i0]:
        il = i0
        while il > 0 and ok[il - 1]:
            il -= 1
        ir = i0
        while ir < len(f) - 1 and ok[ir + 1]:
            ir += 1
        m["f14_cont"] = [float(f[il]), float(f[ir])]
    m["ar_db_worst"] = {q: ant.ar_db(e) for q, e in m["ell"].items()}
    res[lvl] = m
    np.savez(ant.W / "out" / ("%s_%s_ff.npz" % (tag, lvl)), f=f, s11=s, theta=np.array([p[0] for p in pts], float),
             phi=np.array([p[1] for p in pts], float), freqs=np.array(ant.FREQS),
             Et=np.array([ff[q]["Et"] for q in ant.FREQS]), Ep=np.array([ff[q]["Ep"] for q in ant.FREQS]),
             cstR=np.array([ff[q]["cst_R"] for q in ant.FREQS]), cstL=np.array([ff[q]["cst_L"] for q in ant.FREQS]),
             cstAR=np.array([ff[q]["cst_AR"] for q in ant.FREQS]), g0=np.array([ff[q]["g0"] for q in ant.FREQS]))
    ant.log("[%s] %s | %s | %.0f с" % (lvl, st, ant.summary(m), time.time() - t0))
    ant.log("   КСВН<=1,4: %s (непрерывно вокруг 2,45: %s)" % (m["f14"], m.get("f14_cont")))
    ant.log("   эллиптичность в зените (своя / CST): %s" % " ".join(
        "%.3f/%.3f" % (m["ell_bs"][q], m["ell_bs_cst"][q]) for q in ant.FREQS))
    ant.log("   худшее направление: %s" % m["worst"])
    ant.log("   ширина луча ПКП: %s" % {q: {k: round(v, 1) for k, v in b.items()} for q, b in m["bw"].items()})
    ant.log("   КПД (полный/излучения): %s" % m["eff"])
    (ant.W / "out" / (tag + "_final.json")).write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str),
                                                       encoding="utf-8")
try:
    c.V('  Plot.DrawBox False\n  Plot.ZoomToStructure\n  Plot.Update\n'
        '  Plot.ExportImage "%s", 1200, 900' % (ant.W / "out" / (tag + "_geom.png")))
except Exception as e:
    ant.log("снимок геометрии не удался:", str(e)[:200])
c.close()
ant.log("DONE %.0f с" % (time.time() - t0))

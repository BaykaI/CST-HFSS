# -*- coding: utf-8 -*-
"""Один или несколько расчётов с выводом метрик и входного импеданса.
  run1.py <метка> [mesh=coarse|fine] [circ=1] k=v ... [; k=v ...]   (варианты через ';')"""
import json
import sys
import time

import numpy as np

sys.path.insert(0, r"C:\WORK\patch24\suspended")
import cpatch as C

tag = sys.argv[1]
args = " ".join(sys.argv[2:])
opts = {}
variants = []
for chunk in args.split(";"):
    d = {}
    for a in chunk.split():
        k, v = a.split("=", 1)
        if k in ("mesh", "circ", "png"):
            opts[k] = v
        else:
            d[k] = float(v)
    variants.append(d)
mesh = opts.get("mesh", "coarse")
logf = open(C.ROOT / "logs" / (tag + ".log"), "a", encoding="utf-8")


def log(s):
    s = time.strftime("%H:%M:%S ") + s
    print(s, flush=True)
    logf.write(s + "\n")
    logf.flush()


S = C.Session(log)
res = []
for i, d in enumerate(variants):
    P = dict(C.BASE, **d)
    name = "%s_%d" % (tag, i) if i == 0 else None
    m, f, s, ffs = C.evaluate(S, P, mesh, name=name, circ=opts.get("circ") == "1",
                              save_ff=str(C.ROOT / "out" / ("%s_%d_ff.npz" % (tag, i))), log=log)
    sb = s * np.exp(2j * 2 * np.pi * f * 1e9 * np.sqrt(2.1) / 2.998e8 * P["Lcx"] * 1e-3)   # перенос на верх земли
    z = 50 * (1 + sb) / (1 - sb)
    zs = " ".join("%.3f:%.0f%+.0fj" % (f[j], z[j].real, z[j].imag)
                  for j in [int(np.argmin(abs(f - q))) for q in (2.35, 2.40, 2.45, 2.50, 2.55)])
    log("%s  %s" % (" ".join("%s=%g" % kv for kv in d.items()), C.short(m)))
    log("    Z: " + zs)
    log("    эллипт. по частотам: " + " ".join("%s:%.3f" % kv for kv in m["ellipticity_by_freq"].items()))
    log("    гарм. th45 n0/n1/n2: " + " ".join("%s:%s" % (k, "/".join("%.2f" % x for x in v)) for k, v in m["harm45_n0_n1_n2"].items()))
    if "circ_check" in m:
        log("    сверка CST: " + json.dumps(m["circ_check"], ensure_ascii=False))
    res.append(dict(params=P, metrics=m, f=f.tolist(), s11_re=s.real.tolist(), s11_im=s.imag.tolist()))
    if opts.get("png") == "1" and i == 0:
        png = C.ROOT / ("%s_geom.png" % tag)
        S.V('  SelectTreeItem("Components")\n  Plot.DrawBox False\n  Plot.WireFrame False\n'
            '  Plot.RestoreView "Perspective"\n  Plot.ZoomToStructure\n  Plot.Update\n'
            '  Plot.ExportImage "%s", 1400, 1000' % png)
(C.ROOT / "out" / (tag + ".json")).write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
log("DONE")

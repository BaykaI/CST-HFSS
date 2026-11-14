# -*- coding: utf-8 -*-
"""Печать входного импеданса по частоте из out/<метка>.json: S11 перенесён с порта на верх земли
(отрезок PTFE-коаксиала длиной Lcx, eps 2.1; нормировка 50 Ом - погрешность от 48.5 Ом мала)."""
import json, sys
import numpy as np
r = json.load(open(r"C:\WORK\patch24\suspended\out\%s.json" % sys.argv[1], encoding="utf-8"))
sel = [int(x) for x in sys.argv[2:]] or range(len(r))
for k in sel:
    v = r[k]
    f = np.array(v["f"]); s = np.array(v["s11_re"]) + 1j*np.array(v["s11_im"])
    L = v["params"]["Lcx"] * 1e-3
    beta = 2*np.pi*f*1e9*np.sqrt(2.1)/2.998e8
    sb = s*np.exp(2j*beta*L)
    z = 50*(1+sb)/(1-sb); vs = (1+abs(s))/(1-abs(s))
    m = v["metrics"]
    print(k, {kk: v["params"][kk] for kk in ("ha","ts","Lp","ct","yf","rpad","flip","dxy","Lg","Wb","hw")})
    print("   VSWRmax %.3f  ellmin %.3f  bs %s" % (m["vswr_max"], m["ellipticity_min"], m["ellipticity_broadside_by_freq"]))
    for q in np.arange(2.2, 2.701, 0.025):
        j = int(np.argmin(abs(f-q)))
        print("  %.3f  Zbase=%6.1f%+7.1fj  VSWR %.2f" % (f[j], z[j].real, z[j].imag, vs[j]))

# -*- coding: utf-8 -*-
"""Допуски исполнения с упорами колпака (вариант крепления б, медь C24V_ssb_c5): платы C24V_s5T_*, колпак C24V_s5P_*.
    RT_ENV=c35sb python -B c24/tol_ssb.py"""
import os, sys
os.environ.setdefault("RT_ENV", "c35sb")
sys.path.insert(0, r"C:\WORK\cube_ant\c24")
import retune as R
import gen_v as V
import cubelib as L
from gen_l import hatpins
Z_END = 19.3                          # торец упора (деталь колпака)
P5 = [24.492, 29.506, 4.634, 1.774, 16.699]
J = []
for suf, dev in (("et", {"etch": 0.05}), ("et20", {"etch": 0.02}), ("e43", {"eps": 4.3}), ("e47", {"eps": 4.7}),
                 ("t69", {"t_b": 0.69}), ("t84", {"t_b": 0.84}), ("ga05", {"air": 0.05}), ("s1p", {"dL1": 0.15}),
                 ("s2p", {"dL2": 0.15})):
    P = R.build_tol("C24V_s5T_" + suf, P5, dev)
    z1 = max(s["h"] + s["t"] for s in P["slabs"] if s.get("role") == "head_hat") + P["t_p"]   # верх головок винтов
    P["xb"] = V.XB_C35SB(z1=round(z1, 4), hb=round(Z_END - z1, 4))   # торец упора на месте, бампер сжат сильнее/слабее
    print(suf, "головки до %.3f, бампер %.3f" % (z1, Z_END - z1))
    L.prepare(P); J.append(["C24V_s5T_" + suf, P])
for suf, xb in (("pe24", V.XB_C35SB(m={"eps": 2.4, "tand": 0.01})), ("pe28", V.XB_C35SB(m={"eps": 2.8, "tand": 0.01})),
                ("dx15", V.XB_C35SB(dx=1.5)), ("g7", V.XB_C35SB(g=7.0)), ("g13", V.XB_C35SB(g=13.0)),
                ("zf03", V.XB_C35SB(zf=0.3)), ("hb16", V.XB_C35SB(hb=1.6)), ("hb20", V.XB_C35SB(hb=2.0)),
                ("pu5", V.XB_C35SB(mpu={"eps": 5.0, "tand": 0.05}))):
    P = R.build("C24V_s5P_" + suf, P5); P["xb"] = xb; P = hatpins(P, r=R.RPIN); L.prepare(P)
    J.append(["C24V_s5P_" + suf, P])
L.enqueue("c24/q24.json", J)
print(" ".join(t for t, _ in J))

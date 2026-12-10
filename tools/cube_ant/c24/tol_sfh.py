# -*- coding: utf-8 -*-
"""Допуски исполнения без воротника с юбкой 50 % (RT_ENV=c35sh): платы <pre>T_*, колпак и юбка <pre>P_*.
    python -B c24/tol_sfh.py <префикс> p8,rd,ri,rj,rp3"""
import os, sys
os.environ["RT_ENV"] = "c35sh"
sys.path.insert(0, r"C:\WORK\cube_ant\c24")
import retune as R
import gen_v as V
import cubelib as L
from gen_l import hatpins
pre, P5 = sys.argv[1], [float(x) for x in sys.argv[2].split(",")]
Z_END = 19.4                          # торец упора (деталь колпака)
J = []
for suf, dev in (("et", {"etch": 0.05}), ("et20", {"etch": 0.02}), ("e43", {"eps": 4.3}), ("e47", {"eps": 4.7}),
                 ("t69", {"t_b": 0.69}), ("t84", {"t_b": 0.84}), ("ga05", {"air": 0.05}), ("s1p", {"dL1": 0.15}),
                 ("s2p", {"dL2": 0.15})):
    P = R.build_tol(pre + "T_" + suf, P5, dev)
    z1 = max(s["h"] + s["t"] for s in P["slabs"] if s.get("role") == "head_hat") + P["t_p"]
    P["xb"] = V.XB_C35SH(z1=round(z1, 4), hb=round(Z_END - z1, 4))
    L.prepare(P); J.append([pre + "T_" + suf, P])
for suf, xb in (("pe24", V.XB_C35SH(m={"eps": 2.4, "tand": 0.01})), ("pe28", V.XB_C35SH(m={"eps": 2.8, "tand": 0.01})),
                ("dx15", V.XB_C35SH(dx=1.5)), ("hb16", V.XB_C35SH(hb=1.7)), ("hb20", V.XB_C35SH(hb=2.1)),
                ("pu5", V.XB_C35SH(mpu={"eps": 5.0, "tand": 0.05})),
                ("sk16", V.XB_C35SH(msk={"eps": 1.6, "tand": 0.005})), ("sk20", V.XB_C35SH(msk={"eps": 2.0, "tand": 0.007}))):
    P = R.build(pre + "P_" + suf, P5); P["xb"] = xb; P = hatpins(P, r=R.RPIN); L.prepare(P)
    J.append([pre + "P_" + suf, P])
L.enqueue("c24/q24.json", J)
print(" ".join(t for t, _ in J))

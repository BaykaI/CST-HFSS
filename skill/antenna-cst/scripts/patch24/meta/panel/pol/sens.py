# -*- coding: utf-8 -*-
import numpy as np
from polan import ke_from_rho
from cmt import H, patch_b0
P = patch_b0()
f = np.linspace(2.25, 2.65, 801)
def run(fmv, qm, kv, be, dfu, dfv):
    Hu = H(f, P["fu"] + dfu, P["gu"], 9, 0.1, 0.0, 0.0)
    Hv = H(f, P["fv"] + dfv, P["gv"], fmv, fmv / (2 * qm), kv, be)
    r = P["C"] * (P["gv"] / P["gu"]) * Hv / Hu
    return r, ke_from_rho(r)
def worst(ke, a, b):
    s = (f >= a) & (f <= b); return ke[s].min()
base = dict(fmv=2.679, qm=12.2, kv=0.15, be=-1.0, dfu=-0.15, dfv=-0.066)
r, ke = run(**base)
for q in (2.30, 2.35, 2.40, 2.45, 2.50, 2.55, 2.60):
    i = int(np.argmin(abs(f - q)))
    print("  f %.2f |Ev/Eu| %+5.1f дБ arg %+5.0f КЭ %.2f" % (q, 20*np.log10(abs(r[i])), np.degrees(np.angle(r[i])), ke[i]))
# собственные частоты канала v
M = np.array([[P["fv"] + base["dfv"] - 1j * P["gv"], base["kv"]], [base["kv"], base["fmv"] - 1j * base["fmv"] / (2 * base["qm"])]])
print("  гибридные моды v:", np.round(np.linalg.eigvals(M), 3), " мода u:", round(P["fu"] + base["dfu"], 3))
print("чувствительность (худший КЭ 2,40-2,50 / 2,35-2,55):")
for k, vals in (("fmv", (2.58, 2.63, 2.679, 2.73, 2.78)), ("kv", (0.08, 0.11, 0.15, 0.19)), ("qm", (6, 9, 12.2, 18, 30)),
                ("be", (-1.0, -0.5, 0.0, 0.5)), ("dfu", (-0.20, -0.15, -0.10, -0.05)), ("dfv", (-0.12, -0.066, 0.0))):
    out = []
    for v in vals:
        p = dict(base); p[k] = v
        r, ke = run(**p)
        out.append("%s=%g: %.2f/%.2f" % (k, v, worst(ke, 2.40, 2.50), worst(ke, 2.35, 2.55)))
    print("  " + "  ".join(out))

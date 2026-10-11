# -*- coding: utf-8 -*-
"""Добротность разных топологий - что физически способно дать 15% полосы."""
import math
from pathlib import Path
from cst.results import ProjectFile
Z0 = 50.0
def q_of(proj, f0, span=0.06):
    try:
        p = ProjectFile(proj, allow_interactive=True)
        d = p.get_3d().get_result_item(r"1D Results\S-Parameters\S1,1").get_data()
    except Exception as e:
        return None, str(e)[:60]
    def Z(f):
        c = min(d, key=lambda t: abs(t[0]-f)); S = complex(c[1])
        return c[0], Z0*(1+S)/(1-S)
    f1, Z1 = Z(f0*(1-span)); f2, Z2 = Z(f0*(1+span)); fc, Zc = Z(f0)
    dXdf = (Z2.imag - Z1.imag)/((f2-f1)*1e9)
    Q = (2*math.pi*fc*1e9/(2*Zc.real))*abs(dXdf)/(2*math.pi) if Zc.real > 0 else None
    Q = (fc*1e9/(2*Zc.real))*abs(dXdf) if Zc.real > 0 else None
    return (Zc, Q)
def bw(Q, S=2.0):
    return 100*(S-1)/(Q*math.sqrt(S)) if Q else 0
print("Требуется: нижняя 15.2 %, верхняя 15.1 %  ->  Q не выше 4.7\n")
print("%-28s %-22s %8s %10s" % ("топология", "Z на 890 МГц", "Q", "полоса %"))
for name, proj in (("пластина (1.84/1.68)", r"C:\WORK\antenna_check\cst_run\plate.cst"),
                   ("трап, узкая плата",    r"C:\WORK\antenna_check\cst_run\trap.cst"),
                   ("трап, широкая",        r"C:\WORK\antenna_check\cst_run\trapw.cst"),
                   ("ёмкостная связь",      r"C:\WORK\antenna_check\cst_run\coup.cst"),
                   ("PIFA",                 r"C:\WORK\antenna_check\cst_run\pifa.cst")):
    if not Path(proj).exists(): continue
    res = q_of(proj, 0.890)
    if res[0] is None: print("%-28s ошибка: %s" % (name, res[1])); continue
    Zc, Q = res
    print("%-28s %6.0f %+7.0fj %10.1f %9.1f" % (name, Zc.real, Zc.imag, Q or 0, bw(Q)))

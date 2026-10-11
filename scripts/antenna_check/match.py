# -*- coding: utf-8 -*-
"""Расчёт согласующего звена от измеренного входного сопротивления."""
import cmath, math
from cst.results import ProjectFile
p = ProjectFile(r"C:\WORK\antenna_check\cst_run\trap.cst", allow_interactive=True)
r = p.get_3d().get_result_item(r"1D Results\S-Parameters\S1,1")
d = r.get_data()
print("точек:", len(d))
Z0 = 50.0
def z_at(f_ghz):
    c = min(d, key=lambda t: abs(t[0]-f_ghz))
    S = complex(c[1])
    return c[0], Z0*(1+S)/(1-S)
print("\nВХОДНОЕ СОПРОТИВЛЕНИЕ АНТЕННЫ")
print("  частота      R, Ом     X, Ом")
for f in (0.824, 0.89, 0.96, 1.71, 1.85, 1.99):
    fr, Z = z_at(f)
    print("  %5.0f МГц  %8.1f  %+9.1f" % (fr*1000, Z.real, Z.imag))

def lmatch(Z, f, Z0=50.0):
    """Г-звено: возвращает (шунт, последовательный) в нГн/пФ."""
    w = 2*math.pi*f
    R, X = Z.real, Z.imag
    out = []
    if R < Z0:
        # шунт у нагрузки не нужен; последовательный + шунт у источника
        Q = math.sqrt(max(Z0/R - 1, 0))
        Xs = Q*R - X            # последовательный реактив
        Xp = -Z0/Q if Q else 0  # шунтирующий
        for name, Xv in (("послед.", Xs), ("шунт", Xp)):
            if Xv > 0: out.append("%s L = %.1f нГн" % (name, Xv/w*1e9))
            elif Xv < 0: out.append("%s C = %.2f пФ" % (name, -1/(w*Xv)*1e12))
    else:
        Q = math.sqrt(max(R/Z0 - 1, 0))
        Xp = R/Q if Q else 0
        Xs = -(Z0*Q)
        for name, Xv in (("шунт", Xp), ("послед.", Xs)):
            if Xv > 0: out.append("%s L = %.1f нГн" % (name, Xv/w*1e9))
            elif Xv < 0: out.append("%s C = %.2f пФ" % (name, -1/(w*Xv)*1e12))
    return out
print("\nЧТО НУЖНО ДЛЯ СОГЛАСОВАНИЯ (Г-звено)")
for f in (0.89, 1.85):
    fr, Z = z_at(f)
    print("  на %.0f МГц (Z = %.0f %+.0fj):" % (fr*1000, Z.real, Z.imag))
    for line in lmatch(Z, fr*1e9): print("      " + line)

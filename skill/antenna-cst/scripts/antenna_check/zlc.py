# -*- coding: utf-8 -*-
import cmath, math
from cst.results import ProjectFile
d = ProjectFile(r"C:\WORK\antenna_check\cst_run\lc.cst", allow_interactive=True)\
    .get_3d().get_result_item(r"1D Results\S-Parameters\S1,1").get_data()
Z0=50.0
def Z(f):
    c=min(d,key=lambda t:abs(t[0]-f)); S=complex(c[1]); return c[0], Z0*(1+S)/(1-S)
print("Входное сопротивление текущей конструкции:")
print("  частота      R        X")
for f in (0.824,0.892,0.960,1.710,1.850,1.990):
    fr,z=Z(f); print("  %5.0f МГц %7.1f %+8.1f" % (fr*1000, z.real, z.imag))
print("\nКакая последовательная ёмкость скомпенсирует реактивность:")
for f in (0.892, 1.850):
    fr,z=Z(f)
    if z.imag > 0:
        C = 1.0/(2*math.pi*fr*1e9*z.imag)
        print("  на %.0f МГц X=%+.0f -> нужна C = %.2f пФ" % (fr*1000, z.imag, C*1e12))
    else:
        print("  на %.0f МГц X=%+.0f (ёмкостная) -> нужна индуктивность" % (fr*1000, z.imag))

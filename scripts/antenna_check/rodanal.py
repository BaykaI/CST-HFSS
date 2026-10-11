# -*- coding: utf-8 -*-
from pathlib import Path
def load(p, cols=2):
    d=[]
    for line in Path(p).read_text(errors="replace").splitlines():
        t=line.replace(',','.').split()
        if len(t)>=cols:
            try: d.append(tuple(float(x) for x in t[:cols]))
            except ValueError: pass
    return d
def v(s): return (1+10**(s/20.0))/(1-10**(s/20.0))
s11 = load(r"C:\WORK\antenna_check\cst_run\export\rod_S11.txt")
print("S11, точек:", len(s11))
print("  частота   S11 дБ   КСВН")
for f in (0.5,0.7,0.8,0.86,0.9,1.0,1.2,1.5,2.0):
    c=min(s11,key=lambda r:abs(r[0]-f))
    print("  %5.0f МГц  %7.2f  %7.2f" % (c[0]*1000, c[1], v(c[1])))
b=min(s11,key=lambda r:r[1])
print("  минимум S11: %.2f дБ на %.0f МГц (КСВН %.2f)" % (b[1], b[0]*1000, v(b[1])))
z = Path(r"C:\WORK\antenna_check\cst_run\export\rod_Z11.txt")
if z.exists():
    print("\nZ11 (первые строки файла):")
    for line in z.read_text(errors="replace").splitlines()[:4]: print("   ", line.strip()[:90])
    zz = load(z, 2)
    print("  значение Z11 по частотам:")
    for f in (0.5,0.86,1.2,2.0):
        c=min(zz,key=lambda r:abs(r[0]-f))
        print("   %5.0f МГц  -> %.2f" % (c[0]*1000, c[1]))

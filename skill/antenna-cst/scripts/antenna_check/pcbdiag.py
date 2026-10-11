# -*- coding: utf-8 -*-
from pathlib import Path
def load(p):
    d=[]
    for line in Path(p).read_text(errors="replace").splitlines():
        t=line.replace(',','.').split()
        if len(t)>=2:
            try: d.append((float(t[0]),float(t[1])))
            except ValueError: pass
    return d
def v(s): return (1+10**(s/20.0))/(1-10**(s/20.0))
for n in ("P_base","P_wtr10","P_H3_18"):
    f = Path(r"C:\WORK\antenna_check\cst_run\pcb_sweep")/("%s_S11.txt"%n)
    if not f.exists(): continue
    d = load(f)
    print("=== %s ===  точек %d" % (n, len(d)))
    best = sorted(d, key=lambda r: r[1])[:5]
    print("   самые глубокие точки S11:")
    for x,s in best: print("      %6.0f МГц  %7.2f дБ  (КСВН %.1f)" % (x*1000, s, v(s)))
    print("   S11 по диапазону:")
    for fr in (0.6,0.9,1.2,1.5,1.85,2.2,2.6,3.0):
        c=min(d,key=lambda r:abs(r[0]-fr))
        print("      %6.0f МГц  %7.2f дБ" % (c[0]*1000, c[1]))
    print()

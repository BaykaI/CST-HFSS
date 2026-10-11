# -*- coding: utf-8 -*-
from pathlib import Path
import glob
def load(p):
    d=[]
    for line in Path(p).read_text(errors="replace").splitlines():
        t=line.replace(',','.').split()
        if len(t)>=2:
            try: d.append((float(t[0]),float(t[1])))
            except ValueError: pass
    return d
def v(s): return (1+10**(s/20.0))/(1-10**(s/20.0))
print("%-18s %-22s %-24s %s" % ("вариант","нижний резонанс","худшая точка 824-960","глубина"))
for name in ("M_h32_l24","M_h44_l24","P_h26_l16","N_Ha30","N_wa8"):
    f = None
    for d_ in ("flat3","flat2","flat_sweep"):
        p = Path(r"C:\WORK\antenna_check\cst_run")/d_/("%s_S11.txt"%name)
        if p.exists(): f = p; break
    if not f: continue
    d = load(f)
    lo = [(x,s) for x,s in d if 0.6 <= x <= 1.2]
    res = min(lo, key=lambda r: r[1])
    sel = [(x,s) for x,s in d if 0.824 <= x <= 0.960]
    w = max(sel, key=lambda r: r[1])
    print("%-18s %6.0f МГц (%6.2f дБ)   %6.0f МГц  КСВН %5.2f    %s"
          % (name, res[0]*1000, res[1], w[0]*1000, v(w[1]),
             "резонанс НИЖЕ полосы" if res[0]*1000 < 824 else "резонанс в полосе"))

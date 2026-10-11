# -*- coding: utf-8 -*-
"""Cross-cutting analysis of every run so far: coverage gaps and per-parameter effects."""
import json, glob, itertools
from pathlib import Path
rows=[]
for f in glob.glob(r"C:\WORK\antenna_check\cst_run\sweep*\sweep*_results.json"):
    for k,v in json.loads(Path(f).read_text(encoding="utf-8")).items():
        if "objective" in v: rows.append((k,v))
BASE = dict(L_feed=49.0, L_cross=8.0, L_arm=34.0, alpha_arm=35.0, L_return=55.0,
            alpha_return=32.0, L_ground_h=22.0, w_arm=1.25, W_top=66.0, W_sub=110.0,
            bow=13.0, H_total=80.0, w_gnd=2.0, gap_cpw=0.6, w_feed=1.6, feed_gap=0.5)
full=[]
for k,v in rows:
    p = dict(BASE); p.update(v.get("params",{}))
    full.append((k,p,v))
print("расчётов всего: %d" % len(full))
big = [(k,p,v) for k,p,v in full if p["W_sub"]==120]
print("из них на увеличенной плате: %d" % len(big))
print("\n=== СКОЛЬКО РАЗНЫХ ЗНАЧЕНИЙ ПРОБОВАЛОСЬ (увеличенная плата) ===")
for par in ("w_arm","L_return","alpha_return","L_arm","L_cross","gap_cpw","L_ground_h",
            "w_feed","w_gnd","alpha_arm","feed_gap","W_top","H_total","bow"):
    vals = sorted({p[par] for _,p,_ in big})
    flag = "  <-- НЕ ПЕРЕБИРАЛСЯ" if len(vals)==1 else ""
    print("  %-14s %d знач.  %s%s" % (par, len(vals), vals[:9], flag))
print("\n=== ЛУЧШИЙ РЕЗУЛЬТАТ ПРИ КАЖДОМ ЗНАЧЕНИИ ЗАЗОРА (увеличенная плата) ===")
for g in sorted({p["gap_cpw"] for _,p,_ in big}):
    sub=[(k,v) for k,p,v in big if p["gap_cpw"]==g]
    b=min(sub,key=lambda r:r[1]["objective"])
    print("  gap=%.2f  n=%2d  лучший obj=%.3f (%s)  w_arm=%s" % (g,len(sub),b[1]["objective"],b[0],
          [p for k,p,v in big if k==b[0]][0]["w_arm"]))
print("\n=== ПРОВЕРКА АДДИТИВНОСТИ: совпадают ли одиночные рычаги с их комбинацией ===")
idx={k:(p,v) for k,p,v in big}
print("  w4.0(база)        obj=%.3f" % idx["w4.0"][1]["objective"])
for nm in ("w4.0_gap0.7","w4.0_arm38"):
    if nm in idx: print("  %-17s obj=%.3f" % (nm, idx[nm][1]["objective"]))
if "B_arm38_gap07" in idx:
    print("  оба сразу (B)     obj=%.3f   <- аддитивности нет" % idx["B_arm38_gap07"][1]["objective"])

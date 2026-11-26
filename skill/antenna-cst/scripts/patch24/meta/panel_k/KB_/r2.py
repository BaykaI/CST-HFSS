import json
def ring(am, gm): return dict(Nm=1, pm=60, am=am, wm=1.5, cm=0, tm=0.8, gm=gm, Sm=60, rot=0)
def L(N, pm, am, gm, cc): return dict(Nm=N, pm=pm, am=am, wm=1.5, tm=0.8, gm=gm, Sm=60, ccut=cc)
items = [
 ["KB_N4c2g6_26g30_25g55", dict(ring(26, 30), low=L(4, 14.3, 12.0, 6.0, 2), top2=ring(25, 55))],
 ["KB_L124g3_26g28_25g55", dict(ring(26, 28), low=L(3, 14, 12.4, 3.0, 1), top2=ring(25, 55))],
]
json.dump(items, open(r"C:\WORK\patch24\meta\panel_k\KB_\r2.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)

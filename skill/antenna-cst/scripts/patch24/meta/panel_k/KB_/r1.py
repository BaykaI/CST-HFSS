import json
ring = dict(Nm=1, pm=60, am=25, wm=1.5, cm=0, tm=0.8, gm=24, Sm=60, rot=0)
def L(N, pm, am, gm, cc): return dict(Nm=N, pm=pm, am=am, wm=1.5, tm=0.8, gm=gm, Sm=60, ccut=cc)
items = [
 ["KB_c2N3a12_g3", dict(ring, low=L(3, 14, 12.0, 3.0, 2))],
 ["KB_c2N3a13_g3", dict(ring, low=L(3, 14, 13.0, 3.0, 2))],
 ["KB_c2N4a12_g6", dict(ring, low=L(4, 14.3, 12.0, 6.0, 2))],
 ["KB_c3N4a12_g4", dict(ring, low=L(4, 14.3, 12.0, 4.0, 3))],
]
json.dump(items, open(r"C:\WORK\patch24\meta\panel_k\KB_\r1.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)

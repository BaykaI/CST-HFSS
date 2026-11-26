import json
ring = dict(Nm=1, pm=60, am=25, wm=1.5, cm=0, tm=0.8, gm=24, Sm=60, rot=0)
def C2(am, wm, gm): return dict(Nm=2, pm=42.9, am=am, wm=wm, tm=0.8, gm=gm, Sm=60, ccut=1)
items = [
 ["KB_2c125g3_r25g24", dict(ring, low=C2(12.5, 1.5, 3.0))],
 ["KB_2c14w2g3_r25g24", dict(ring, low=C2(14.0, 2.0, 3.0))],
]
json.dump(items, open(r"C:\WORK\patch24\meta\panel_k\KB_\r3.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)

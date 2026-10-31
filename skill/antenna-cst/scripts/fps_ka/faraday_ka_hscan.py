# -*- coding: utf-8 -*-
"""Сканирование внутреннего поля подмагничивания H (Э) вдоль +z: угол поворота Фарадея на 32/34/36 ГГц.
   faraday_ka_hscan.py 1500,2200,2500,3000  → results_faraday_ka/hscan.json"""
import sys, os, json, numpy as np
sys.path.insert(0, r"C:\Users\koste\HFSS\scripts")
import faraday_ka_build as F
h = F.connect(new=False)
exprs = ["S(P%d:%d,P%d:%d)" % (a, i, b, j) for a in (1, 2) for i in (1, 2) for b in (1, 2) for j in (1, 2)]
fn = os.path.join(F.OUT, "hscan.json")
res = json.load(open(fn)) if os.path.exists(fn) else {}
for Hoe in [float(x) for x in sys.argv[1].split(",")]:
    if any(b.name == "MagBias" for b in h.boundaries):
        h.oboundary.DeleteBoundaries(["MagBias"])
    h.oboundary.AssignMagneticBias(["NAME:MagBias", "IsUniformBias:=", True, "Bias:=", "%g" % (Hoe * F.OE_TO_AM),
        "XAngle:=", "0deg", "YAngle:=", "0deg", "ZAngle:=", "0deg", "Objects:=", ["ferrite"]])
    h.save_project(); ok = h.analyze_setup("Setup1", cores=8)
    if not ok:
        print("H =", Hoe, "ошибка решения"); continue
    out = F.extract(h, 1.0, F.P["M4pi"], exprs)
    os.replace(os.path.join(F.OUT, "mp1.00.json"), os.path.join(F.OUT, "H%g.json" % Hoe))
    f = np.array(out["f"]); row = {}
    for fx in (32, 34, 36):
        k = int(np.argmin(abs(f - fx)))
        a = complex(*out["S(P2:1,P1:1)"][k]); b = complex(*out["S(P2:2,P1:1)"][k])
        th = np.degrees(np.arctan2((b / a).real, 1.0))   # знак по фазе b/a (±1)
        row[str(fx)] = dict(rot=float(th), il=float(-20*np.log10(abs(a)**2+abs(b)**2)/2),
                            s11=float(20*np.log10(max(abs(complex(*out["S(P1:1,P1:1)"][k])), 1e-9))))
    res[str(Hoe)] = row
    json.dump(res, open(fn, "w"), indent=1)
    print("H = %6.0f Э: поворот 32/34/36 ГГц = %6.1f / %6.1f / %6.1f°, потери %.2f дБ, S11 %.1f дБ" %
          (Hoe, row["32"]["rot"], row["34"]["rot"], row["36"]["rot"], row["34"]["il"], row["34"]["s11"]), flush=True)

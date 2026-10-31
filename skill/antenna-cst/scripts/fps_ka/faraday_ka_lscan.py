# -*- coding: utf-8 -*-
"""Развёртка по длине феррита Lf при H = 1 Э вдоль +z: |S21| xx/yx и фазы на 32/34/36 ГГц → results_faraday_ka/lscan_s<s>.json
   faraday_ka_lscan.py 5,10,15   (стержень s берётся из переменной дизайна)"""
import sys, os, json, numpy as np
sys.path.insert(0, r"C:\Users\koste\HFSS\scripts")
import faraday_ka_build as F
h = F.connect(new=False)
s = float(h["s"].replace("mm", ""))
exprs = ["S(P%d:%d,P%d:%d)" % (a, i, b, j) for a in (1, 2) for i in (1, 2) for b in (1, 2) for j in (1, 2)]
fn = os.path.join(F.OUT, "lscan_s%g.json" % s)
res = json.load(open(fn)) if os.path.exists(fn) else {}
F.set_bias(h, 1.0)
for Lf in [float(x) for x in sys.argv[1].split(",")]:
    h["Lf"] = "%gmm" % Lf
    h.save_project(); ok = h.analyze_setup("Setup1", cores=8)
    if not ok:
        print("Lf =", Lf, "ошибка решения"); continue
    out = F.extract(h, 1.0, F.P["M4pi"], exprs)
    os.replace(os.path.join(F.OUT, "mp1.00.json"), os.path.join(F.OUT, "L%g_s%g.json" % (Lf, s)))
    f = np.array(out["f"]); row = {}
    for fx in (32, 34, 36):
        k = int(np.argmin(abs(f - fx)))
        a = complex(*out["S(P2:1,P1:1)"][k]); b = complex(*out["S(P2:2,P1:1)"][k])
        eR = np.array([1, -1j]) / np.sqrt(2); eL = np.array([1, 1j]) / np.sqrt(2)
        S21 = np.array([[a, complex(*out["S(P2:1,P1:2)"][k])], [b, complex(*out["S(P2:2,P1:2)"][k])]])
        TR = eR.conj() @ S21 @ eR; TL = eL.conj() @ S21 @ eL
        row[str(fx)] = dict(axx=abs(a), ayx=abs(b), fold=float(np.degrees(np.arctan2(abs(b), abs(a)))),
                            phR=float(np.degrees(np.angle(TR))), phL=float(np.degrees(np.angle(TL))),
                            TR=abs(TR), TL=abs(TL))
    res[str(Lf)] = row
    json.dump(res, open(fn, "w"), indent=1)
    r = row["34"]
    print("s = %g Lf = %5.1f: |xx| %.3f |yx| %.3f  fold %5.1f°  arg T_R %7.1f° arg T_L %7.1f° |T_R| %.3f |T_L| %.3f" %
          (s, Lf, r["axx"], r["ayx"], r["fold"], r["phR"], r["phL"], r["TR"], r["TL"]), flush=True)

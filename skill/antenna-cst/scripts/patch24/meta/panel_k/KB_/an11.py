# -*- coding: utf-8 -*-
import json, sys
import numpy as np
sys.path.insert(0, r"C:\WORK\patch24\meta\panel_k\KB_")
from an6 import sig
T = json.load(open(r"C:\WORK\patch24\meta\panel_k\KB_\table2.json", encoding="utf-8"))
def reg(name, rows, feats, targets):
    X = np.array([[f(r) for _, f in feats] for r in rows], float)
    mu, sd = X.mean(0), X.std(0) + 1e-9
    A = np.c_[np.ones(len(rows)), (X - mu) / sd]
    print("\n== %s: N = %d; диапазоны: %s" % (name, len(rows), ", ".join("%s %.1f-%.1f" % (n, X[:, i].min(), X[:, i].max()) for i, (n, _) in enumerate(feats))))
    for tn, tf in targets:
        y = np.array([tf(r) for r in rows], float)
        c, *_ = np.linalg.lstsq(A, y, rcond=None)
        res = y - A @ c
        print("  %-12s ср. %7.1f СКО остатка %5.1f | на 1 ед. признака: %s" % (tn, c[0], res.std(), ", ".join("%s %+.2f" % (n, c[i + 1] / sd[i]) for i, (n, _) in enumerate(feats))))
ok = lambda r: "ff" not in r["extra"] and r.get("f1") and r["w20"] > 200 and not r["tag"].startswith("TOL")
law = lambda r: r["ph1"] - 2 * np.degrees(np.arctan(336 / r["w20"]))
tg = [("ph1", lambda r: r["ph1"]), ("остаток", law), ("f1,МГц", lambda r: r["f1"] * 1e3), ("w20", lambda r: r["w20"]), ("w14", lambda r: r["w14"]), ("КЭ245", lambda r: 100 * r["e245"]), ("накл.отн.", lambda r: 100 * r["sl"])]
A = [r for r in T if ok(r) and sig(r) == "реш3x3cc1н + кольцо"]
reg("решётка 3x3 cc1 + кольцо", A, [("реш.am", lambda r: r["boards"][0]["am"]), ("реш.gm", lambda r: r["boards"][0]["gm"]), ("кольцо am", lambda r: r["boards"][1]["am"]), ("кольцо gm", lambda r: r["boards"][1]["gm"]), ("cm", lambda r: r["boards"][1]["cm"])], tg)
A2 = [r for r in A if r["boards"][1]["gm"] <= 30]
reg("то же, кольцо не выше 30 мм", A2, [("реш.am", lambda r: r["boards"][0]["am"]), ("реш.gm", lambda r: r["boards"][0]["gm"]), ("кольцо am", lambda r: r["boards"][1]["am"]), ("кольцо gm", lambda r: r["boards"][1]["gm"])], tg)
B = [r for r in T if ok(r) and sig(r) == "реш3x3cc1н + кольцо + кольцо"]
reg("решётка 3x3 cc1 + 2 кольца", B, [("реш.am", lambda r: r["boards"][0]["am"]), ("реш.gm", lambda r: r["boards"][0]["gm"]), ("к1 am", lambda r: r["boards"][1]["am"]), ("к1 gm", lambda r: r["boards"][1]["gm"]), ("к2 am", lambda r: r["boards"][2]["am"]), ("к2 gm", lambda r: r["boards"][2]["gm"])], tg)
C = [r for r in T if ok(r) and sig(r) == "реш3x3cc1н + петляr45"]
reg("решётка 3x3 cc1 + петля вдоль d1", C, [("реш.am", lambda r: r["boards"][0]["am"]), ("реш.gm", lambda r: r["boards"][0]["gm"]), ("петля L", lambda r: r["boards"][1]["am"]), ("петля W", lambda r: r["boards"][1]["amy"]), ("петля gm", lambda r: r["boards"][1]["gm"])], tg)

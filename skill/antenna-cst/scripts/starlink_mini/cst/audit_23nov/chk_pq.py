# -*- coding: utf-8 -*-
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "src"))
import post
ref = json.load(open(r"C:\WORK\starlink_mini\cst\results\start_o9.json", encoding="utf-8"))["P"]
for tag in sys.argv[1:]:
    try:
        o, m = post.analyze(tag)
    except Exception as ex:
        print(tag, "нет данных"); continue
    p = m["params"]; f = o["f"]
    diff = {k: (ref.get(k), p.get(k)) for k in set(ref) | set(p) if ref.get(k) != p.get(k)}
    rx = (f >= 10.7) & (f <= 12.7); tx = (f >= 14.0) & (f <= 14.5)
    sR, sL = post.vs(o["eR"])[rx].max(), post.vs(o["eL"])[tx].max()
    aR, aL = o["AR_R"][rx].max(), o["AR_L"][tx].max()
    Js = 1.5 * max(sR, sL) / 2 + 0.1 * (max(0, aR - 3.74) + max(0, aL - 3.74))
    print("%-12s θ=%g φ=%g отличия от start_o9: %s" % (tag, p["theta"], p["phi"], diff))
    print("     K %.3f/%.3f, КЭ мин %.4f/%.4f, AR макс %.1f/%.1f дБ, Jс (без цепи) = %.3f, из них AR-часть %.3f" % (
        sR, sL, o["KE_R"][rx].min(), o["KE_L"][tx].min(), aR, aL, Js, 0.1 * (max(0, aR - 3.74) + max(0, aL - 3.74))))

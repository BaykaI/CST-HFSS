# -*- coding: utf-8 -*-
"""Подгонка вариантов с кольцом. fit1.py sym|asym|none тег..."""
import sys
import json
import numpy as np
sys.path.insert(0, r"C:\WORK\patch24\meta\panel_k\KA_")
import crm

mode = sys.argv[1]
base = json.load(open(r"C:\WORK\patch24\meta\panel_k\KA_\fit0.json"))["b0"]["p"]
res = {}
for tag in sys.argv[2:]:
    try:
        d = crm.load(tag)
    except Exception as e:
        print(tag, "нет данных", e)
        continue
    best = None
    fix = dict(crm.SYMRING) if mode.startswith("sym") else (dict(crm.NORING) if mode == "none" else {})
    # кабель и реактивность питания не зависят от МП: фиксируем по голому патчу
    fix.update(tau=base["tau"], a=base["a"])
    if "q" in mode:
        fix.update(Q1=base["Q1"], Q2=base["Q2"], R1=base["R1"], R2=base["R2"])
    if "r" in mode:
        fix.update(K1i=0.0, K2i=0.0)
    for fr in (2.60, 2.68, 2.76, 2.85):
        for K in (0.5, 1.5, 4.0):
            for Qr in (6, 15):
                x0 = dict(base, K1=K, K2=K, K1i=0.0, K2i=0.0, fr1=fr, fr2=fr, Qr1=Qr, Qr2=Qr, Bre=0.5, Bim=0.5, B2re=0.5, B2im=0.5)
                try:
                    p, info = crm.fit(d, x0, fix, 1, bounds=dict(fr1=(2.5, 3.2), fr2=(2.5, 3.2), Qr1=(4, 80), Qr2=(4, 80)))
                except Exception as e:
                    continue
                if best is None or info["cost"] < best[1]["cost"]:
                    best = (p, info)
    p, info = best
    crm.report(d, p, info, 1)
    res[tag] = p
fn = r"C:\WORK\patch24\meta\panel_k\KA_\fit_%s.json" % mode
try:
    old = json.load(open(fn))
except Exception:
    old = {}
old.update(res)
json.dump(old, open(fn, "w"), indent=1)

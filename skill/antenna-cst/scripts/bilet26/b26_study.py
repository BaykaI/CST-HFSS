# -*- coding: utf-8 -*-
"""Зависимости от размеров слоя 1 (замечание руководителя): K_стU в полосе, |Г| на f0, КУ и 2θ0,5 E/H на f0.
Меняется один размер, остальные - итоговые. Сферу FF и точку FFpts берёт из дизайна (их создаёт b26_final.py).
  b26_study.py base_json "L1:-4,-2,2,4;W1:-8,-4,4,8"   (python 3.12) -> study/study.jsonl"""
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b26_hfss as B  # noqa: E402

base = json.load(open(sys.argv[1], encoding="utf-8"))
plan = [(k, float(d)) for part in sys.argv[2].split(";") for k, ds in [part.split(":")] for d in ds.split(",")]
os.makedirs(os.path.join(B.ROOT, "study"), exist_ok=True)
logp = os.path.join(B.ROOT, "study", "study.jsonl")
h = B.connect()


def bw(th, y):
    im = int(np.argmax(y)); out = []
    for dn in (-1, 1):
        i = im
        while 0 <= i + dn < len(y) and y[i + dn] > y[im] - 3:
            i += dn
        j = i + dn
        if not 0 <= j < len(y):
            return float("nan")
        a, b = y[i] - y[im] + 3, y[j] - y[im] + 3
        out.append(th[i] + (th[j] - th[i]) * a / (a - b))
    return out[1] - out[0]


for k, dlt in [(None, 0.0)] + plan:
    x = dict(base)
    if k:
        x[k] = base[k] + dlt
    for kk, v in x.items():
        h[kk] = v if isinstance(v, str) else "%.3fmm" % v
    t0 = time.time()
    h.analyze_setup("Setup1", cores=4, tasks=1, use_auto_settings=False)
    f, s = B.s11(h)
    g = abs(s); v = (1 + g) / (1 - g); sel = (f >= B.F1) & (f <= B.F2)
    rec = {"var": k, "d": dlt, "val": x[k] if k else None, "Kmax": float(v[sel].max()),
           "G_f0": float(np.interp(B.F0, f, g)), "f_min": float(f[np.argmin(v)]), "Kmin": float(v.min())}
    for ph, nm in ((0, "E"), (90, "H")):
        d = h.post.get_solution_data(["dB(GainTotal)"], "Setup1 : FFpts", primary_sweep_variable="Theta",
                                     variations={"Freq": ["1.575GHz"], "Phi": ["%ddeg" % ph], "Theta": ["All"]},
                                     context="FF", report_category="Far Fields")
        th, gg = map(np.array, d.get_expression_data("dB(GainTotal)"))
        rec["G_" + nm] = float(gg.max()); rec["bw_" + nm] = bw(th, gg)
    rec["dt"] = round(time.time() - t0)
    open(logp, "a", encoding="utf-8").write(json.dumps(rec, ensure_ascii=False) + "\n")
    print("STUDY", json.dumps(rec, ensure_ascii=False), flush=True)
for kk, v in base.items():
    h[kk] = v if isinstance(v, str) else "%.3fmm" % v
h.save_project()
h.release_desktop(close_projects=False, close_desktop=False)
print("STUDY DONE", flush=True)

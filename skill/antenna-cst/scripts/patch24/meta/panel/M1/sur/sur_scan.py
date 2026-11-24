# -*- coding: utf-8 -*-
"""Перебор МП-1 по суррогату (ансамбль sur_ens.json). Ограничения: check_geom пусто, hole_clearance >= 2,3, Sm >= 53,
tm только 0,8/1,0/1,5/2,0. Семейства: A - квадратная решётка rot 0 со срезом ccut; B - решётка rot 45 (am/amy, pm/pmy).
  sur_scan.py A|B [выход.json]
Пишет для каждого допустимого варианта параметры и предсказания (среднее, СКО ансамбля, выход за обучение)."""
import itertools
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, r"C:\WORK\patch24\meta")
import mslib  # noqa: E402
from sur_feat2 import features, full  # noqa: E402
from sur_ens import predict_ens  # noqa: E402

ens = json.load(open(os.path.join(HERE, "sur_ens.json"), encoding="utf-8"))


def ok_geom(P):
    F = full(P)
    if mslib.check_geom(F):
        return False, "geom"
    hc = mslib.hole_clearance(F)
    if hc < mslib.HOLE_KEEP:
        return False, "hole"
    if F["Sm"] < 53:
        return False, "Sm"
    return True, hc


def fam_A():
    for N, pms, gaps, ccs in ((3, (14.0, 15.0, 16.0), (1.0, 2.0, 3.0), (1, 2)),
                              (4, (13.5, 14.3, 15.0), (1.5, 2.3, 3.0), (2, 3)),
                              (5, (12.0, 12.5, 13.0), (1.5, 2.0), (2, 3, 4))):
        for pm, g, cc in itertools.product(pms, gaps, ccs):
            for cm in (0.0, 2.0):
                base = dict(Nm=N, pm=pm, am=round(pm - g, 2), wm=1.5, ccut=cc, cm=cm, rot=0.0)
                span = (N - 1) * pm + pm - g
                base["Sm"] = float(max(60.0, np.ceil(span + 1.0)))
                yield base


def fam_B():
    for pm, pmy in itertools.product((13.0, 15.0, 17.0), (13.0, 15.0, 17.0)):
        for gu, gv in itertools.product((1.5, 3.0), (3.0, 5.0)):
            base = dict(Nm=3, pm=pm, pmy=pmy, am=pm - gu, amy=pmy - gv, wm=1.5, rot=45.0)
            ext = max(2 * pm + base["am"], 2 * pmy + base["amy"])
            base["Sm"] = float(max(60.0, np.ceil(ext / np.sqrt(2) * 1.0 + 8)))
            yield base


if __name__ == "__main__":
    fam = sys.argv[1]
    outp = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "scan_%s.json" % fam)
    gms = (4.0, 6.0, 8.0, 10.0, 12.0, 14.0, 16.0) if fam == "A" else (6.0, 8.0, 10.0, 12.0)
    tms = (0.8, 1.0, 1.5) if fam == "A" else (0.8, 1.5)
    gen = fam_A() if fam == "A" else fam_B()
    res = []
    t0 = time.time()
    nbad = {}
    for base in gen:
        okg, why = ok_geom(dict(base, tm=1.5, gm=6.0))
        if not okg:
            nbad[why] = nbad.get(why, 0) + 1
            continue
        for gm, tm in itertools.product(gms, tms):
            P = dict(base, gm=gm, tm=tm)
            X = features(P)
            o = predict_ens(X, ens, M=40)
            res.append(dict(P=P, hc=why, o=o))
        print("%6.0f с, %d вариантов" % (time.time() - t0, len(res)), flush=True)
    json.dump(res, open(outp, "w", encoding="utf-8"), ensure_ascii=False)
    print("готово", len(res), "отброшено геометрией", nbad)

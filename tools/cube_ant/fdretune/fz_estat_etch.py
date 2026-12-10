# -*- coding: utf-8 -*-
"""Доли ёмкостей при подтраве e по всем кромкам при меди 18 мкм (уровни FR_pirp): ёмкость перемычки (кольцо r_jr - e
в окне r_jr + 0,3 + e) и последовательная ёмкость ввода C_f + C_ш (островок r_i - e в окне r_i + 0,3 + e, диск r_d - e,
окно шляпы r_hs + e). Итог в fz_etch.json.
  python -B fz_estat_etch.py"""
import json
import sys
from pathlib import Path

sys.path.insert(0, r"C:\WORK\cube_ant\panel\S1")
sys.path.insert(0, r"C:\WORK\cube_ant\panel\F1")
import estat  # noqa: E402
import axcap  # noqa: E402

OUT = Path(r"C:\WORK\cube_ant\fdretune\fz_etch.json")
TCU = 0.018
RJ, RI, RD, RHS = 1.815, 5.367, 28.28, 1.65


def cj(e, rj=RJ):
    return estat.cj(r_p=0.4, r_a=rj - e, r_b=rj + 0.3 + e, h=0.01, tcu=TCU, z_h=14.514 - TCU, t=0.764)


def cs(e):
    lv = dict(gnd=0.0, hb=13.75, h_hat=14.514, b3=19.601, hd=20.365, tcu=TCU, zport=TCU + 0.5)
    d = axcap.cf_feed(RI - e, s_f=0.3 + 2 * e, r_d=RD - e, r_hs=RHS + e, lv=lv, h=0.02)
    return d["Cf"] + d["Ch"]


if __name__ == "__main__":
    es = [0.0, 0.0125, 0.025, 0.05]
    c0j, c0s = cj(0.0), cs(0.0)
    R = dict(e=es, cj=[], cs=[], cj_tr=[])
    for e in es:
        R["cj"].append(cj(e) / c0j - 1)
        R["cs"].append(cs(e) / c0s - 1)
    c0t = cj(0.0, RJ + 0.1)
    R["cj_tr0"] = c0t / c0j - 1          # кольцо +0,1 к номиналу
    for e in es:
        R["cj_tr"].append(cj(e, RJ + 0.1) / c0j - 1)
    OUT.write_text(json.dumps(R, indent=1), encoding="utf-8")
    print(json.dumps(R, indent=1))

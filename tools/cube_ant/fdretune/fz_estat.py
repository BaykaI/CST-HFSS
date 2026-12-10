# -*- coding: utf-8 -*-
"""Электростатика к меди 18 мкм: ёмкость перемычки C_j (estat.py ветки S1) и ёмкости ввода C_f + C_ш (axcap.py ветки F1)
при t_cu 0,035 и 0,018 на уровнях FR_pirp; таблица C_j(r_jr) и C_f + C_ш (r_i) при 0,018 для доводки.
  python -B fz_estat.py [jr|cf|all]"""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, r"C:\WORK\cube_ant\panel\S1")
sys.path.insert(0, r"C:\WORK\cube_ant\panel\F1")
import estat  # noqa: E402
import axcap  # noqa: E402

OUT = Path(r"C:\WORK\cube_ant\fdretune\fz_estat.json")


def lv(tcu):
    # уровни FR_pirp от z_top (верх эквивалентного слоя нижней платы), порт 0,5 над медью земли
    return dict(gnd=0.0, hb=13.75, h_hat=14.514, b3=19.601, hd=20.365, tcu=tcu, zport=tcu + 0.5)


def cj(r_jr, tcu, h=0.01):
    # z_h - низ меди шляпы над верхом меди земли
    return estat.cj(r_p=0.4, r_a=r_jr, r_b=r_jr + 0.3, h=h, tcu=tcu, z_h=14.514 - tcu, t=0.764)


def cfs(r_i, tcu, h=0.02):
    d = axcap.cf_feed(r_i, r_d=28.28, lv=lv(tcu), h=h)
    return d["Cf"], d["Ch"]


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    R = json.load(open(OUT, encoding="utf-8")) if OUT.exists() else {}
    t0 = time.time()
    if what in ("jr", "all"):
        for tcu in (0.035, 0.018):
            for r in (1.70, 1.815, 1.85, 1.90, 1.95):
                k = "cj_%.3f_%.3f" % (tcu, r)
                if k not in R:
                    R[k] = cj(r, tcu)
                    OUT.write_text(json.dumps(R, indent=1), encoding="utf-8")
                print(k, "%.5f пФ" % R[k], "%.1f с" % (time.time() - t0), flush=True)
    if what in ("cf", "all"):
        for tcu in (0.035, 0.018):
            for r in (5.0, 5.367, 5.6, 6.0):
                k = "cf_%.3f_%.3f" % (tcu, r)
                if k not in R:
                    R[k] = list(cfs(r, tcu))
                    OUT.write_text(json.dumps(R, indent=1), encoding="utf-8")
                print(k, "C_f %.5f C_ш %.5f сумма %.5f пФ" % (R[k][0], R[k][1], sum(R[k])), "%.1f с" % (time.time() - t0),
                      flush=True)

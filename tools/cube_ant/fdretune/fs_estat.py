# -*- coding: utf-8 -*-
"""Электростатика итога на покупных стойках (медь 18 мкм, уровни и размеры из словаря P итога, по образцу
fz_estat.py и fz_estat_etch.py прежнего финалиста): ёмкость перемычки C_j (estat.py ветки S1) и последовательная
ёмкость ввода C_s = C_f + C_ш (axcap.py ветки F1).
  * доли C_j и C_s при подтраве e по всем кромкам (кольцо r_jr - e в окне r_jr + 0,3 + e, островок r_i - e в окне
    r_i + 0,3 + 2e... как в fz_estat_etch.py), кольцо под подрезку (r_jr + dr) с подтравом и без;
  * срез наружной кромки кольца под подрезку по всему кругу на 0,1 и 0,2 и доля площади одной выемки L x D от
    кольцевой полосы той же глубины (оценка действия выемки, как в ФИНАЛ.md разд. 4.1);
  * таблицы C_j(r_jr) и C_s(r_i) на уровнях итога (для pkg\\trimdata.py, ключ estat в trim_sources.json).
Стойки и головки винтов в осесимметричную модель не входят (они в углах плат, далеко от кольца и островка).
  python -B fs_estat.py [ТЕГ_ИТОГА]     -> fs_etch.json, fs_tab_18.json (по умолчанию FS_c3)"""
import json
import math
import sys
import time
from pathlib import Path

import numpy as np

OUT = Path(r"C:\WORK\cube_ant\fdretune")
sys.path.insert(0, str(OUT))
sys.path.insert(0, r"C:\WORK\cube_ant\panel\S1")
sys.path.insert(0, r"C:\WORK\cube_ant\panel\F1")
import fs  # noqa: E402
import estat  # noqa: E402
import axcap  # noqa: E402

ES = [0.0, 0.0125, 0.02, 0.025, 0.05, 0.075, 0.1]


def geo_of(tag):
    P = fs.make(tag)
    hs, ds, hat, disk = fs.parts(P)
    g = P["_geo"]
    t = float(P["t_cu"])
    lv = dict(gnd=0.0, hb=float(hs["h"]), h_hat=float(hat["h"]), b3=float(ds["h"]), hd=float(disk["h"]), tcu=t,
              zport=t + float(P["g_port"]) if "g_port" in P else t + 0.5)
    G = dict(rj=float(g["r_jr"]), jwin=float(g["jwin"]), ri=float(g["r_i"]), s_f=float(g["s_f"]), rd=float(g["r_d"]),
             rhs=float(g["r_hs"]), t_hb=float(hs["t"]), dj=float(g["dj"]), r_f=float(P["r_f"]),
             a_db=round(2 * float(ds["rect"][1]) / math.sqrt(math.pi), 4), lv=lv)
    return P, G


def cj(G, r_a, r_b):
    lv = G["lv"]
    return estat.cj(r_p=G["dj"] / 2, r_a=r_a, r_b=r_b, h=0.01, tcu=lv["tcu"], z_h=lv["h_hat"] - lv["tcu"],
                    t=G["t_hb"])


def cs(G, e=0.0, ri=None):
    ri = G["ri"] if ri is None else ri
    d = axcap.cf_feed(ri - e, s_f=G["s_f"] + 2 * e, r_d=G["rd"] - e, r_hs=G["rhs"] + e, r_f=G["r_f"], lv=G["lv"],
                      a_db=G["a_db"], h=0.02)
    return d["Cf"] + d["Ch"]


def notch_area(r, depth, length):
    """Площадь меди, которую снимает прямоугольная выемка length x depth по наружной кромке круга r (fz.notches:
    от r - depth до r + 0,05 по радиусу, по хорде +-length/2), численно."""
    y = np.linspace(-length / 2, length / 2, 20001)
    w = np.clip(np.sqrt(np.maximum(r * r - y * y, 0.0)) - (r - depth), 0.0, None)
    return float(getattr(np, "trapezoid", None)(w, y) if hasattr(np, "trapezoid") else np.trapz(w, y))


def main(tag="FS_c3", dr=0.1, nl=1.0):
    t0 = time.time()
    P, G = geo_of(tag)
    rj, jw = G["rj"], G["jwin"]
    c0j = cj(G, rj, rj + jw)
    c0s = cs(G)
    R = dict(tag=tag, geo={k: v for k, v in G.items()}, e=ES, cj=[], cs=[], cj_tr=[], CJ0_pF=c0j, CS0_pF=c0s, dr_tr=dr)
    for e in ES:
        R["cj"].append(cj(G, rj - e, rj + jw + e) / c0j - 1)
        R["cs"].append(cs(G, e) / c0s - 1)
        R["cj_tr"].append(cj(G, rj + dr - e, rj + dr + jw + e) / c0j - 1)
        print("e %.4f: C_j %+.4f, C_s %+.4f, кольцо +%.2f %+.4f (%.1f с)" % (e, R["cj"][-1], R["cs"][-1], dr,
                                                                       R["cj_tr"][-1], time.time() - t0), flush=True)
    R["cj_tr0"] = R["cj_tr"][0]
    rt = rj + dr
    c_tr = cj(G, rt, rt + jw)
    R["cut"] = {}
    for dd in (0.1, 0.2):
        full = cj(G, rt - dd, rt + jw) / c_tr - 1                 # срез по всему кругу, окно то же
        a1 = notch_area(rt, dd, nl)
        band = math.pi * (rt * rt - (rt - dd) ** 2)
        R["cut"]["%.1f" % dd] = dict(full=full, notch_area=a1, band_area=band, frac=a1 / band,
                                     per_notch=full * a1 / band)
        print("срез кромки кольца %.3f на %.1f по кругу: C_j %+.2f %%, выемка %g x %.1f снимает %.4f мм² из %.4f "
              "(доля %.4f), оценка на выемку %+.2f %%" % (rt, dd, 100 * full, nl, dd, a1, band, a1 / band,
                                                          100 * full * a1 / band), flush=True)
    RJ = [round(x, 3) for x in np.arange(1.60, 2.101, 0.05)]
    RI = [round(x, 3) for x in np.arange(4.7, 5.61, 0.1)]
    T = dict(tag=tag, note="C_j(r_jr) при зазоре окна %.2f и C_s = C_f + C_ш (r_i) на уровнях итога, медь %.3f, пФ" % (
        jw, G["lv"]["tcu"]), RJ=RJ, CJ=[cj(G, r, r + jw) for r in RJ], RI=RI, CS=[cs(G, 0.0, r) for r in RI])
    (OUT / "fs_etch.json").write_text(json.dumps(R, ensure_ascii=False, indent=1), encoding="utf-8")
    (OUT / "fs_tab_18.json").write_text(json.dumps(T, ensure_ascii=False, indent=1), encoding="utf-8")
    print("C_j %.5f пФ (кольцо %.3f, окно %.3f), C_s %.5f пФ (островок %.3f), кольцо +%.2f: %+.2f %%; %.1f с" % (
        c0j, rj, rj + jw, c0s, G["ri"], dr, 100 * R["cj_tr0"], time.time() - t0))
    print("уровни от верха нижнего слоя: %s, a_db %.3f" % (G["lv"], G["a_db"]))


if __name__ == "__main__":
    main(*(sys.argv[1:2] or []))

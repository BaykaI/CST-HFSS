# -*- coding: utf-8 -*-
"""Таблица расчётов ветки S1: тег, полная высота, K_стU в B8 и B3 (наибольший в полосе), полосы K_стU <= 1,5.
  python table.py [--json]"""
import json
import sys
from pathlib import Path

sys.path.insert(0, r"C:\WORK\cube_ant")
import cubelib as L  # noqa: E402

NOTE = {
    "S1_a1": "кольцо перемычки r0,76 (ёмкость мала)",
    "S1_a2": "кольцо перемычки r0,84, островок r3,5: первый годный односторонний",
    "S1_a3": "кольцо перемычки r0,92 (ёмкость велика)",
    "S1_b2": "КР p8 +0,8",
    "S1_b3": "КР r_d -0,6",
    "S1_b4": "КР r_i +0,4",
    "S1_b5": "КР rp3 +0,8",
    "S1_b6": "КР g2 +0,6",
    "S1_c1": "островок перемычки r1,5 с широким окном: мода центра шляпы ушла, отвергнуто",
    "S1_d1": "суррогат с островком r1,5 (ошибка отображения), B3 сломан",
    "S1_d2": "то же",
    "S1_d3": "то же",
    "S1_e1": "суррогат, устойчивая цель",
    "S1_e2": "суррогат, устойчивая цель + запасная полоса B3: финалист",
    "S1_e3": "середина пути к e2",
    "S1_f1": "e2 + галтели PEC (std): сломано сеткой",
    "S1_f2": "e2: сетка fine + кабель в отверстие",
    "S1_f3": "e2 + цилиндры галтелей из вакуума (std): та же поломка, виновата сетка",
    "S1_f4": "e2: сетка 45/45/50",
    "S1_f5": "e2 + галтели PEC на сетке fine",
    "S1_t_g2p": "e2: зазор диска +0,2",
    "S1_t_g2m": "e2: зазор диска -0,2",
    "S1_t_g1p": "e2: зазор шляпы +0,2",
    "S1_t_g1m": "e2: зазор шляпы -0,2",
    "S1_t_et": "e2: подтрав 0,05",
    "S1_t_e43": "e2: eps 4,3",
    "S1_t_e47": "e2: eps 4,7",
    "S1_t_t69": "e2: платы 0,69",
    "S1_t_t84": "e2: платы 0,84",
}


def rows():
    out = []
    for d in sorted((L.RUNS).glob("S1_*")):
        t = d.name
        m = L.load(t)
        if m is None:
            continue
        if "error" in m:
            out.append(dict(tag=t, h_full_mm=0.0, k8=0.0, k3=0.0, note="ошибка: " + m["error"][:80]))
            continue
        if m.get("dry"):
            continue
        b = m["band15"]
        rng = lambda x: "нет" if not x else "%d-%d" % (round(1000 * x[0]), round(1000 * x[1]))  # noqa: E731
        note = NOTE.get(t, m["params"].get("desc", ""))
        note += "; K<=1,5 %s / %s МГц" % (rng(b["B8"]), rng(b["B3"]))
        out.append(dict(tag=t, h_full_mm=round(float(m["params"].get("_H") or m.get("h_ant")), 3),
                        k8=round(m["K"]["B8"], 3), k3=round(m["K"]["B3"], 3), note=note))
    return out


if __name__ == "__main__":
    r = rows()
    if "--json" in sys.argv:
        print(json.dumps(r, ensure_ascii=False))
    else:
        for q in r:
            print("%-10s H %.2f  B8 %.2f  B3 %.2f  %s" % (q["tag"], q["h_full_mm"], q["k8"], q["k3"], q["note"]))

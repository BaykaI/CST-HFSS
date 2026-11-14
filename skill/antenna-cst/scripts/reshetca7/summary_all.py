# -*- coding: utf-8 -*-
"""Сводка по всем решёткам (амплитуды равные): КНД, сектор узкого луча E/H/D, широкий луч по нормали (лучший допустимый
способ), широкий луч при отклонении до 10/20/30° -> итог/сводка.csv, итог/сводка.json, итог/сводка_секторы.png"""
import csv
import glob
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

LN = {"p20": "крест 20", "p28": "крест 28", "g21": "5×5 без углов", "g25": "5×5", "g32": "6×6 без углов", "g36": "6×6"}
RN = {"U": "укороченный", "K": "конусный", "G": "ступенчато-конусный", "P": "профилированный", "D": "с головкой"}
DN = {"d7p2": 7.2, "d8": 8.0, "d9": 9.0}
rows = []
for fn in sorted(glob.glob(os.path.join("итог", "scan_pp_*.json"))):
    pp = os.path.basename(fn)[5:-5]
    _, lay, d, r = pp.split("_")
    if r not in RN:
        continue
    s = json.load(open(fn, encoding="utf-8"))
    n = s["narrow"]
    D0 = float(np.mean([n["E"]["rows"][0]["D"][f] for f in ("33", "34", "35")]))
    best = (0.0, "—", 0.0)
    for f2 in glob.glob(os.path.join("итог", "wphase_%s_*.json" % pp)):
        q = json.load(open(f2, encoding="utf-8"))
        c = list(q["fam"].items()) if "fam" in q else [("подбор фаз всех излучателей", q["best"])]
        for nm, v in c:
            if v["ok"] and v["W"] > best[0]:
                best = (v["W"], nm, v["D0"])
    w = json.load(open(os.path.join("итог", "wscan_%s.json" % pp), encoding="utf-8")) if os.path.exists(
        os.path.join("итог", "wscan_%s.json" % pp)) else {}
    ws = {}
    for T in ("10", "20", "30"):
        ok = [(v["W"], k) for k, v in w.get(T, {}).items() if v and v["ok"]]
        ws[T] = max(ok) if ok else (0.0, "—")
    rows.append({"pp": pp, "расстановка": LN[lay], "N": s["N"], "шаг": DN[d], "излучатель": RN[r], "КНД": round(D0, 1),
                 "сектор_E": n["E"]["sector"], "сектор_H": n["H"]["sector"], "сектор_D": n["D"]["sector"],
                 "широкий_0": round(best[0], 1), "способ_0": best[1], "КНД_широкий": round(best[2], 1),
                 "широкий_10": round(ws["10"][0], 1), "широкий_20": round(ws["20"][0], 1), "широкий_30": round(ws["30"][0], 1)})
with open(os.path.join("итог", "сводка.csv"), "w", newline="", encoding="utf-8-sig") as fh:
    wr = csv.DictWriter(fh, fieldnames=list(rows[0]), delimiter=";")
    wr.writeheader()
    wr.writerows(rows)
json.dump(rows, open(os.path.join("итог", "сводка.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# рисунок: по расстановкам — сектор узкого луча (мин. из E/H) и ширина широкого луча по нормали
lays = list(LN.values())
rads = list(RN.values())
cols = {"укороченный": "#2a6fb0", "конусный": "#d4572a", "ступенчато-конусный": "#7a4fb0", "профилированный": "#2e9e5b",
        "с головкой": "#8a8a8a"}
fig, axs = plt.subplots(2, 3, figsize=(15, 8.5), sharey="row")
for c, step in enumerate((7.2, 8.0, 9.0)):
    for k, rad in enumerate(rads):
        sub = {r_["расстановка"]: r_ for r_ in rows if r_["шаг"] == step and r_["излучатель"] == rad}
        if not sub:
            continue
        x = np.arange(len(lays)) + (k - 2) * 0.16
        axs[0, c].bar(x, [min(sub[l]["сектор_E"], sub[l]["сектор_H"]) if l in sub else 0 for l in lays], 0.15, color=cols[rad], label=rad)
        axs[1, c].bar(x, [sub[l]["широкий_0"] if l in sub else 0 for l in lays], 0.15, color=cols[rad], label=rad)
        axs[1, c].scatter(x, [sub[l]["широкий_10"] if l in sub else np.nan for l in lays], s=14, color="k", zorder=3)
    for a in axs[:, c]:
        a.set_xticks(range(len(lays)))
        a.set_xticklabels(lays, rotation=25, fontsize=8)
        a.grid(axis="y", lw=0.3)
    axs[0, c].set_title("шаг %s мм" % ("%g" % step).replace(".", ","))
axs[0, 0].set_ylabel("сектор узкого луча, град\n(меньший из E и H; УБЛ ≤ −10 дБ)")
axs[1, 0].set_ylabel("широкий луч по нормали, град\n(точки — при отклонении до 10°)")
axs[0, 0].legend(fontsize=8)
fig.suptitle("Равные амплитуды, 33–35 ГГц: сектор сканирования узкого луча и ширина луча, расширенного фазами", fontsize=11)
fig.tight_layout()
fig.savefig(os.path.join("итог", "сводка_секторы.png"), dpi=130)
print(len(rows), "решёток")

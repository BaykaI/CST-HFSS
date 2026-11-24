# -*- coding: utf-8 -*-
"""Проверка модели K_стU: медианные параметры импеданса семейства (rot 0, ccut>=1) + моды прогона (CST) или суррогата."""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sur_model as SM  # noqa: E402

F1 = [r for r in SM.D if SM.in_F1(r)]
fam = [r for r in F1 if (r["p"].get("rot") or 0) == 0 and (r["p"].get("ccut") or 0) >= 1 and r["tag"] in SM.ZF]
P = np.array([SM.ZF[r["tag"]]["p"] for r in fam])
rho = np.array([[SM.ZF[r["tag"]]["p"][0] / r["Qu"], SM.ZF[r["tag"]]["p"][1] / r["Qv"]] for r in fam])
med = [float(np.median(rho[:, 0])), float(np.median(rho[:, 1]))] + [float(np.median(P[:, i])) for i in (2, 3, 4, 5, 6)]
print("семейство %d прогонов, медианы: rho_u %.2f rho_v %.2f R0 %.1f X0 %.1f Ls %.1f au %+.0f av %+.0f" % (
    len(fam), med[0], med[1], med[2], med[3], med[4], np.degrees(med[5]), np.degrees(med[6])))
print("разброс: rho_u %.2f rho_v %.2f R0 %.1f X0 %.1f Ls %.1f au %.0f av %.0f" % (
    rho[:, 0].std(), rho[:, 1].std(), P[:, 2].std(), P[:, 3].std(), P[:, 4].std(), np.degrees(P[:, 5].std()),
    np.degrees(P[:, 6].std())))
json.dump(dict(zmed=med), open(os.path.join(HERE, "sur_zmed.json"), "w"), indent=1)
model = json.load(open(SM.MJ, encoding="utf-8")) if os.path.exists(SM.MJ) else SM.fit(F1)
eK = []
for r in fam + [r for r in SM.D if r["tag"] in ("b0",)]:
    o1 = SM.chain(r["fu"], r["Qu"], r["fv"], r["Qv"], r["Ca"], r["Cph"], med)
    o = SM.predict(r["X"], model) if r["tag"] != "b0" else None
    o2 = SM.chain(o["fu"], o["Qu"], o["fv"], o["Qv"], o["Ca"], o["Cph"], med) if o else None
    print("%-18s K<=1,4 CST %-17s | моды CST + медиана %-17s Kmax %.2f/%.2f | суррогат + медиана %-17s" % (
        r["tag"], SM.fmtb(r["K14"]), SM.fmtb(o1["K14"]), o1["Kmax_b"], r["Kmax_b"], SM.fmtb(o2["K14"]) if o2 else "-"))
    if r["K14"] and o1["K14"]:
        eK.append([1000 * (o1["K14"][0] - r["K14"][0]), 1000 * (o1["K14"][1] - r["K14"][1])])
    else:
        eK.append([np.nan, np.nan])
eK = np.array(eK)
print("ошибка краёв полосы K (моды CST + медиана): низ СКО %.0f МГц, верх СКО %.0f МГц" % (
    np.sqrt(np.nanmean(eK[:, 0] ** 2)), np.sqrt(np.nanmean(eK[:, 1] ** 2))))

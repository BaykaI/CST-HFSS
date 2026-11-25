# -*- coding: utf-8 -*-
"""Проверки итогового опорного моста Ланге: сходимость по сетке, второй решатель, перемычки, чувствительность,
потери подводящих линий. Каждый этап пишет results/final_<этап>.json, расчёты берутся из кэша.

  python final.py <файл параметров json> <этапы через запятую: base,conv,td,jump,sens,line>
"""
import json
import sys
import time
import traceback
from pathlib import Path

import numpy as np

import langelib as ll
import langemetrics as lm

PF = Path(sys.argv[1])
P0 = json.loads(PF.read_text(encoding="utf-8"))
STAGES = sys.argv[2].split(",") if len(sys.argv) > 2 else ["base", "conv", "td", "jump", "sens", "line"]
NAME = PF.stem.replace("params_", "")
SM = sys.argv[3] if len(sys.argv) > 3 else "fd"        # сетка для этапов перемычек и чувствительности
CONV = sys.argv[4].split(",") if len(sys.argv) > 4 else ["fd1", "fd", "fdx"]
TDM = sys.argv[5].split(",") if len(sys.argv) > 5 else ["td"]
de = [None]


def run(tag, P, mesh="fd", keep=False, img=False):
    if de[0] is None:
        de[0] = ll.start_de()
    P = dict(P)
    if P.get("feed", "div") == "perp" and "fdx" not in P:
        P["fdx"] = ll.auto_fdx(P)
    for attempt in (1, 2):
        try:
            t0 = time.time()
            m = ll.run(de[0], P, tag, mesh=mesh, keep=keep, img=img)
            ll.log_progress("проверки опорного моста: %s (%s) готов за %.1f мин, разбаланс %+.2f/%+.2f дБ, K_стU %.2f, развязка %.1f дБ / "
                            "идут проверки (сетка, второй решатель, перемычки, допуски)" % (
                                tag, mesh, (time.time() - t0) / 60, m["imb_min"], m["imb_max"], m["vswr_max"], m["iso_min"]))
            return m
        except Exception:
            traceback.print_exc()
            try:
                de[0].close()
            except Exception:
                pass
            de[0] = ll.start_de()
    return None


def brief(m):
    if m is None:
        return None
    return dict(tag=m["tag"], mesh=m["mesh"], t_min=m["t_min"], imb=[m["imb_min"], m["imb_max"]], dph=[m["dph_min"], m["dph_max"]],
                vswr=m["vswr_max"], vswr_ports=m["vswr_ports"], iso=m["iso_min"], loss_max=m["loss_max"], loss_f0=m["loss_f0"],
                s21_f0=m["s21_f0"], s31_f0=m["s31_f0"], band_quad=m["band_quad"], band_all=m["band_all"], goal=m["goal"],
                mesh_stats=m.get("mesh_stats"), port_info=m.get("port_info"), snp=m["snp"], roles=m["roles"],
                vswr1_minima=m.get("vswr1_minima"), pass_=m["pass"])


def save(stage, data):
    (ll.RES / ("final_%s_%s.json" % (NAME, stage))).write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")


def fan_for(P, pjy):
    """Прибавка шага в зоне площадок, чтобы площадка шириной pjy встала между соседними пальцами с зазором gp."""
    ns = ll.evaluate(ll.full_params(P))
    need = pjy / 2 + ns["gp"] + ns["w_e"] / 2 + 0.005
    return round(max(need - ns["pitch"], 0.0), 3)


if "base" in STAGES:
    m = run(NAME + "_fd", P0, "fd", keep=True, img=True)
    save("base", brief(m))

if "conv" in STAGES:
    out = {}
    for mesh in CONV:
        out[mesh] = brief(run("%s_%s" % (NAME, mesh), P0, mesh, keep=(mesh == "fd")))
        save("conv", out)

if "td" in STAGES:
    out = {}
    for mesh in TDM:
        out[mesh] = brief(run("%s_%s" % (NAME, mesh), P0, mesh))
        save("td", out)

if "jump" in STAGES:
    out = {}
    wire = {k: P0[k] for k in ("jtype", "pjx", "pjy", "lj", "jw", "jterm", "jh", "jtk", "jair", "jeps") if k in P0}
    var = dict(wire=dict(wire), chip0402=dict(ll.JUMPERS["chip0402"]), via=dict(ll.JUMPERS["via"]))
    fan = fan_for(P0, 0.40)
    fx = round(max(0.3, 1.5 * fan / 0.42), 2)            # наклон крайних пальцев не круче 23 градусов
    if "wirefan" in STAGES:
        var["wire_fan"] = dict(wire, fanp=fan, fx=fx, lj=round(2 * (P0["w"] + P0["s"] + fan), 3))
    var["chip0402"].update(fanp=fan, fx=fx)
    var["via"].update(fanp=fan, fx=fx, lj=round(max(0.8, 2 * (P0["w"] + P0["s"] + fan) + 0.05), 3))
    for nm, j in var.items():
        P = dict(P0, **j)
        out[nm] = brief(run("%s_j_%s_%s" % (NAME, nm, SM), P, SM))
        if out[nm]:
            out[nm]["jumper"] = j
        save("jump", out)

if "sens" in STAGES:
    out = {}
    var = [("nominal", {}),
           ("gap_plus20", dict(dw=-0.020)), ("gap_minus20", dict(dw=+0.020)),
           ("eps_plus02", dict(eps=P0.get("eps", ll.DEFAULT["eps"]) + 0.2)), ("eps_minus02", dict(eps=P0.get("eps", ll.DEFAULT["eps"]) - 0.2)),
           ("h_plus10", dict(h=round(P0.get("h", ll.DEFAULT["h"]) * 1.1, 4))), ("h_minus10", dict(h=round(P0.get("h", ll.DEFAULT["h"]) * 0.9, 4))),
           ("tand_028", dict(tand=0.028))]
    for nm, d in var:
        out[nm] = brief(run("%s_s_%s_%s" % (NAME, nm, SM), dict(P0, **d), SM))
        if out[nm]:
            out[nm]["change"] = d
        save("sens", out)

if "line" in STAGES:
    # отрезок линии 50 Ом той же ширины на той же подложке: погонные потери и сопротивление, чтобы вычесть подводы
    import linecal
    if de[0] is None:
        de[0] = ll.start_de()
    res = linecal.line(de[0], NAME + "_line", dict(P0))
    save("line", res)
    print("линия 50 Ом:", json.dumps(res, ensure_ascii=False))
print("готово:", STAGES)

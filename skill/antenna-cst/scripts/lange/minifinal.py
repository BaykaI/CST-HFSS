# -*- coding: utf-8 -*-
"""Проверки итоговой точки миниатюрного варианта: рабочая сетка, сходимость, чувствительность к зазору и проницаемости
(для варианта с конденсаторами ещё к ёмкости). Каждый этап пишет results/minifinal_<имя>_<этап>.json.

  python minifinal.py <params_имя.json> <этапы: base,conv,sens> [сетка чувствительности] [сетки сходимости через запятую]
"""
import json
import sys
import time
import traceback
from pathlib import Path

import langelib as ll
import langemini as mi

PF = Path(sys.argv[1])
P0 = json.loads(PF.read_text(encoding="utf-8"))
NAME = PF.stem.replace("params_", "")
STAGES = sys.argv[2].split(",") if len(sys.argv) > 2 else ["base", "conv", "sens"]
SM = sys.argv[3] if len(sys.argv) > 3 else "fd1"
CONV = sys.argv[4].split(",") if len(sys.argv) > 4 else ["fd1", "fd", "fdx"]
TITLE = {"fold": "сложенный мост", "short": "укороченный мост", "mask": "укороченный мост под маской"}.get(NAME, NAME)
de = [None]


def run(tag, P, mesh, keep=False, img=False):
    for attempt in (1, 2):
        try:
            if de[0] is None:
                de[0] = ll.start_de()
            t0 = time.time()
            m = mi.run(de[0], P, tag, mesh=mesh, keep=keep, img=img, log=lambda *a: None)
            ll.log_progress("%s, проверки: %s (%s) готов за %.1f мин, разбаланс %+.2f/%+.2f дБ (предел ±0,5), K_стU %.2f (предел 1,3), "
                            "развязка %.1f дБ (требование 17) / идут проверки итоговой точки (сетка, допуски)"
                            % (TITLE, tag, mesh, (time.time() - t0) / 60, m["imb_min"], m["imb_max"], m["vswr_max"], m["iso_min"]))
            print("[%s] %s (%s): %s" % (time.strftime("%H:%M"), tag, mesh, ll.lm.summary(m)), flush=True)
            return m
        except Exception:
            traceback.print_exc()
            try:
                de[0].close()
            except Exception:
                pass
            de[0] = None
    return None


def brief(m):
    if m is None:
        return None
    return dict(tag=m["tag"], mesh=m["mesh"], t_min=m["t_min"], imb=[m["imb_min"], m["imb_max"]], dph=[m["dph_min"], m["dph_max"]],
                vswr=m["vswr_max"], vswr_ports=m["vswr_ports"], iso=m["iso_min"], loss_max=m["loss_max"], loss_f0=m["loss_f0"],
                s21_f0=m["s21_f0"], s31_f0=m["s31_f0"], band_quad=m["band_quad"], band_all=m["band_all"], goal=m["goal"],
                mesh_stats=m.get("mesh_stats"), port_info=m.get("port_info"), snp=m["snp"], roles=m["roles"],
                vswr1_minima=m.get("vswr1_minima"), vswr1_min_inside=m.get("vswr1_min_inside"), pass_=m["pass"],
                sizes=m.get("sizes"), geometry=m.get("geometry"), port_shift=m.get("port_shift"))


def save(stage, data):
    (ll.RES / ("minifinal_%s_%s.json" % (NAME, stage))).write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")


if "base" in STAGES:
    save("base", brief(run("mini_%s_fd" % NAME, P0, "fd", keep=True, img=True)))

if "conv" in STAGES:
    out = {}
    for mesh in CONV:
        out[mesh] = brief(run("mini_%s_%s" % (NAME, mesh), P0, mesh, keep=(mesh == "fd")))
        save("conv", out)

if "sens" in STAGES:
    pj = ll.RES / ("minifinal_%s_sens.json" % NAME)
    out = json.loads(pj.read_text(encoding="utf-8")) if pj.exists() else {}      # дополняет прежние расчёты
    eps0 = P0.get("eps", ll.DEFAULT["eps"])
    var = [("nominal", {}), ("gap_plus20", dict(dw=-0.020)), ("gap_minus20", dict(dw=+0.020)),
           ("eps_plus02", dict(eps=eps0 + 0.2)), ("eps_minus02", dict(eps=eps0 - 0.2))]
    if int(P0.get("mask", 0)):
        em = P0.get("epsm", ll.DEFAULT["epsm"])
        var += [("mask_eps_plus", dict(epsm=em + 0.3)), ("mask_eps_minus", dict(epsm=em - 0.3)), ("mask_thin", dict(tm=0.010))]
    if float(P0.get("cm", 0.0)) > 0:
        var += [("cap_plus", dict(cm=round(P0["cm"] + 0.02, 4))), ("cap_minus", dict(cm=round(P0["cm"] - 0.02, 4))),
                ("cap_esl0", dict(cesl=0.0))]
    if "only" in sys.argv:
        var = [v for v in var if v[0] in sys.argv[sys.argv.index("only") + 1].split(",")]
    for nm, d in var:
        out[nm] = brief(run("mini_%s_s_%s_%s" % (NAME, nm, SM), dict(P0, **d), SM))
        if out[nm]:
            out[nm]["change"] = d
        save("sens", out)
print("готово:", STAGES)

# -*- coding: utf-8 -*-
"""Пересчёты по замечаниям проверяющего (не больше 10 расчётов, один решатель одновременно).

  python fixrun.py            очередь из FIX ниже, итоги в results/fixrun.jsonl и progress.log
  python fixrun.py list       только показать задания и проверить геометрию (без CST)

Задания: допуски моста под маской (зазор ±30 мкм, толщина ядра ±10 %, тонкая маска, высокая перемычка, анизотропия ε),
третья сетка у моста под маской и у укороченного, временной решатель на мелкой сетке для опорного моста.
"""
import json
import sys
import time
import traceback
from pathlib import Path

import langelib as ll
import langemetrics as lm
import langemini as mi

# временной решатель: мелкая сетка, порт 1, видеокарта (процессор занят соседней очередью расчётов)
ll.MESH["tdxg"] = dict(td=1, spw=30, spb=30, ratio=60, edge=6, gpu=1)

PM = json.loads((ll.ROOT / "params_mask.json").read_text(encoding="utf-8"))
PS = json.loads((ll.ROOT / "params_short.json").read_text(encoding="utf-8"))
PR = json.loads((ll.ROOT / "params_ref.json").read_text(encoding="utf-8"))
H0 = PM["h"]


def hvar(k):
    """Толщина ядра k*h при неизменных размерах порта в миллиметрах (подводы и порты те же, меняется только ядро)."""
    return dict(h=round(H0 * k, 4), kp=PM["kp"] / k, ph=PM["ph"] / k)


FIX = [
    # имя, параметры, сетка, библиотека (mi: с фильтром ложных точек, ll: без пересчёта метрик), подпись
    ("fx_mask_gap_plus30", dict(PM, dw=-0.030), "fd", "mi", "зазор +30 мкм"),
    ("fx_mask_gap_minus30", dict(PM, dw=+0.030), "fd", "mi", "зазор -30 мкм"),
    ("fx_mask_h_minus10", dict(PM, **hvar(0.9)), "fd", "mi", "ядро -10 %"),
    ("fx_mask_h_plus10", dict(PM, **hvar(1.1)), "fd", "mi", "ядро +10 %"),
    ("ref_tdx", PR, "tdxg", "ll", "опорный мост, временной решатель, мелкая сетка"),
    ("mini_mask_fdxx", PM, "fdxx", "mi", "мост под маской, третья сетка"),
    ("mini_short_fdx", PS, "fdx", "mi", "укороченный, мелкая сетка"),
    ("fx_mask_thin", dict(PM, tm=0.010), "fd", "mi", "маска 10 мкм над медью"),
    ("fx_mask_jh30", dict(PM, jh=0.30), "fd", "mi", "перемычка на высоте 0,30 мм"),
    ("fx_mask_aniso", dict(PM, epsxy=PM.get("eps", ll.DEFAULT["eps"]) + 0.4), "fd", "mi", "ε в плоскости платы +0,4"),
]
OUT = ll.RES / "fixrun.jsonl"


def brief(m, note):
    ba = m.get("band_all")
    return dict(tag=m["tag"], note=note, mesh=m["mesh"], t_min=m["t_min"], imb=[m["imb_min"], m["imb_max"]],
                dph=[m["dph_min"], m["dph_max"]], vswr=m["vswr_max"], vswr_ports=m["vswr_ports"], iso=m["iso_min"],
                loss_max=m["loss_max"], loss_f0=m["loss_f0"], loss_all_max=m.get("loss_all_max"),
                s21_f0=m["s21_f0"], s31_f0=m["s31_f0"], f_cpl_max=m["f_cpl_max"], cpl_max=m["cpl_max"],
                band_all=[ba["f1"], ba["f2"]] if ba else None, cells=(m.get("mesh_stats") or {}).get("cells"),
                port_info=m.get("port_info"), roles_ok=m["roles"]["ok"], despiked=m.get("despiked"), snp=m["snp"])


if __name__ == "__main__":
    if "list" in sys.argv:
        for tag, P, mesh, lib, note in FIX:
            Pp = mi.prep(P) if lib == "mi" else ll.full_params(P)
            e, w, info = ll.check_geometry(Pp)
            print(tag, mesh, lib, note, "| ошибки:", e, "| замечания:", w, "| fdx %.3f зазор %.4f палец %.4f"
                  % (Pp["fdx"], info["gap_calc"], info["w_calc"]))
        sys.exit()
    only = sys.argv[1].split(",") if len(sys.argv) > 1 else None
    de = None
    times = []
    todo = [j for j in FIX if only is None or j[0] in only]
    for n, (tag, P, mesh, lib, note) in enumerate(todo):
        t0 = time.time()
        m = None
        for attempt in (1, 2):
            try:
                if de is None:
                    de = ll.start_de()
                if lib == "mi":
                    m = mi.run(de, P, tag, mesh=mesh, keep=False)
                else:
                    m = ll.run(de, P, tag, mesh=mesh, keep=False)
                break
            except ValueError as e:
                print("[%s] %s: отказ геометрии: %s" % (time.strftime("%H:%M"), tag, e), flush=True)
                break
            except Exception:
                traceback.print_exc()
                try:
                    de.close()
                except Exception:
                    pass
                de = None
        left = len(todo) - n - 1
        if m is None:
            ll.log_progress("исправления по замечаниям: %s (%s) НЕ посчитан, см. runs\\fixrun.err / в очереди ещё %d расчётов"
                            % (note, tag, left))
            continue
        b = brief(m, note)
        with open(OUT, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(b, ensure_ascii=False) + "\n")
        dt = (time.time() - t0) / 60
        times.append(dt)
        line = ("исправления по замечаниям: %s (%s, сетка %s) готов за %.1f мин: разбаланс %+.2f/%+.2f дБ (предел ±0,5), "
                "фаза %+.1f/%+.1f° (предел ±5), K_стU %.2f (предел 1,3), развязка %.1f дБ (требование 17), потери %.2f дБ "
                "/ в очереди ещё %d расчётов / осталось около %.0f мин"
                % (note, tag, mesh, dt, b["imb"][0], b["imb"][1], b["dph"][0], b["dph"][1], b["vswr"], b["iso"],
                   b["loss_max"], left, left * 12))
        print("[%s] %s | ячеек %s | пик связи %.2f ГГц %.2f дБ" % (time.strftime("%H:%M"), line, b["cells"], b["f_cpl_max"],
                                                                  b["cpl_max"]), flush=True)
        ll.log_progress(line)
    print("очередь пуста")

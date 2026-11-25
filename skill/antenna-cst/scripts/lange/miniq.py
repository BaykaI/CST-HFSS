# -*- coding: utf-8 -*-
"""Очередь расчётов миниатюрных вариантов: один решатель одновременно, список заданий перечитывается перед каждым расчётом.

  python miniq.py <файл заданий json> [что писать в журнал хода]
задания: [[имя, {параметры}, сетка], ...]; итог каждого расчёта дописывается в results/miniq.jsonl и progress.log
"""
import json
import sys
import time
import traceback
from pathlib import Path

import langelib as ll
import langemetrics as lm
import langemini as mi

JOBS = Path(sys.argv[1])
NOTE = sys.argv[2] if len(sys.argv) > 2 else "миниатюрные варианты"
OUT = ll.RES / "miniq.jsonl"
de = [None]
done = set()
t_start = time.time()
times = []


def brief(m):
    ba = m.get("band_all")
    return dict(tag=m["tag"], mesh=m["mesh"], t_min=m["t_min"], imb=[m["imb_min"], m["imb_max"]], dph=[m["dph_min"], m["dph_max"]],
                vswr=m["vswr_max"], vswr_ports=m["vswr_ports"], iso=m["iso_min"], loss_max=m["loss_max"], loss_f0=m["loss_f0"],
                s21_f0=m["s21_f0"], s31_f0=m["s31_f0"], goal=m["goal"], band_all=[ba["f1"], ba["f2"]] if ba else None,
                cells=(m.get("mesh_stats") or {}).get("cells"), roles_ok=m["roles"]["ok"], vmin_in=m.get("vswr1_min_inside"),
                params={k: v for k, v in m["params"].items() if ll.DEFAULT.get(k) != v})


while True:
    jobs = json.loads(JOBS.read_text(encoding="utf-8"))
    todo = [j for j in jobs if j[0] not in done]
    if not todo:
        break
    tag, P, mesh = todo[0][0], todo[0][1], (todo[0][2] if len(todo[0]) > 2 else "fd1")
    done.add(tag)
    t0 = time.time()
    m = None
    for attempt in (1, 2):
        try:
            if de[0] is None:
                de[0] = ll.start_de()
            m = mi.run(de[0], P, tag, mesh=mesh, keep=("keep" in todo[0][3:]), img=("img" in todo[0][3:]))
            break
        except ValueError as e:
            print("[%s] %s: отказ геометрии: %s" % (time.strftime("%H:%M"), tag, e), flush=True)
            break
        except Exception:
            traceback.print_exc()
            try:
                de[0].close()
            except Exception:
                pass
            de[0] = None
    if m is None:
        continue
    b = brief(m)
    with open(OUT, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(b, ensure_ascii=False) + "\n")
    dt = (time.time() - t0) / 60
    if dt > 0.2:
        times.append(dt)
    left = len(todo) - 1
    avg = sum(times) / len(times) if times else 3.0
    line = ("%s: %s (%s) готов за %.1f мин: разбаланс %+.2f/%+.2f дБ (предел ±0,5), фаза %+.1f/%+.1f° (предел ±5), K_стU %.2f (предел 1,3), "
            "развязка %.1f дБ (требование 17), потери %.2f дБ / в очереди ещё %d расчётов / осталось около %.0f мин"
            % (NOTE, tag, mesh, dt, b["imb"][0], b["imb"][1], b["dph"][0], b["dph"][1], b["vswr"], b["iso"], b["loss_max"], left,
               left * avg))
    print("[%s] %s | цель %.2f | порты K %s | ячеек %s" % (time.strftime("%H:%M"), line, b["goal"],
                                                           " ".join("%.2f" % v for v in b["vswr_ports"]), b["cells"]), flush=True)
    ll.log_progress(line)
print("очередь пуста, всего %.1f мин" % ((time.time() - t_start) / 60))

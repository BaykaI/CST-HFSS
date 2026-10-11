# -*- coding: utf-8 -*-
"""Итоговая антенна ветки thick_fr4: построение С НУЛЯ, расчёт, выгрузка.

  build_final.py [hand=1|-1] [mesh=coarse|fine|both] [tag=final]

Патч 2,4 ГГц с правой (hand=1) или левой (hand=-1) круговой поляризацией на
пакете из пяти склеенных плат FR4 1,6 мм (h = 8 мм) прямо на земле 50 x 50 мм,
один коаксиальный штырь SMA с ёмкостным диском на внутреннем слое (под верхней
платой) - компенсация индуктивности штыря и понижающий ёмкостный делитель.
Геометрия и настройки - в patchlib.py (build); здесь - итоговые значения.

Результаты: runs/<tag>_<mesh>/ (проект CST, data.npz с комплексными
E_theta/E_phi на сетке theta 0..90 шаг 5 x phi 0..355 шаг 5 и сечениями
шаг 1 градус, metrics.json), сводный results_<tag>.json в папке ветки."""
import json
import shutil
import sys
import time

sys.path.insert(0, r"C:\WORK\patch24\thick_fr4")
import patchlib as pl

# ---------------------------------------------------------- итоговые параметры
FINAL = dict(
    h=8.0,      # 5 x FR4 1,6 мм
    G=50.0,     # земля 50 x 50 мм (малая земля: меньше кросс-поляризация на 45 град и шире ДН)
    S=50.0,     # платы во всю землю
    Lx=25.3, Ly=25.3,   # сторона патча
    c=8.75,     # катет срезанных углов (разнос мод ~17 %)
    xf=9.5,     # штырь на оси x
    rd=2.6,     # ёмкостный диск на слое z = h - td
    td=1.6,     # верхняя плата между диском и патчем
    rp=0.635,   # штырь = жила SMA 1,27 мм
    hand=1,
)

args = dict(a.split("=", 1) for a in sys.argv[1:])
hand = int(args.get("hand", 1))
mk = args.get("mesh", "both")
tag = args.get("tag", "final")
P = dict(pl.DEFAULT)
P.update(FINAL)
P["hand"] = hand
if "params" in args:            # переопределение параметров из JSON-файла
    P.update(json.loads(open(args["params"], encoding="utf-8").read()))

meshes = ["coarse", "fine"] if mk == "both" else [mk]
de = pl.start_de()
out = {}
for m in meshes:
    t = "%s_%s%s" % (tag, "L" if hand < 0 else "R", "_" + m)
    t0 = time.time()
    res = pl.run_design(de, P, t, mesh=pl.MESH_FINE if m == "fine" else pl.MESH_COARSE)
    print(pl.summary_line(t, res), flush=True)
    out[m] = res
    shutil.copy(pl.ROOT / "runs" / t / "data.npz", pl.ROOT / ("ff_%s.npz" % t))
    print("  %s: %.1f мин" % (t, (time.time() - t0) / 60), flush=True)
(pl.ROOT / ("results_%s_%s.json" % (tag, "L" if hand < 0 else "R"))).write_text(
    json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
print("DONE", flush=True)

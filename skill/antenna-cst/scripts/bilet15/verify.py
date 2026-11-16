# -*- coding: utf-8 -*-
"""Проверка итогового варианта: TD мелкая сетка и FD (тетраэдры, адаптация на 3 частотах), ДН и КПД.
  verify.py best.json tag"""
import json
import sys

sys.path.insert(0, r"C:\WORK\bilet15")
import dplib as dl

P = json.load(open(sys.argv[1], encoding="utf-8"))["P"]
tag = sys.argv[2]
FF = [float(x) for x in sys.argv[4].split(",")] if len(sys.argv) > 4 else [1.365, 1.5, 1.635]
de = dl.start_de()
for mesh in sys.argv[3].split(",") if len(sys.argv) > 3 else ("tdfine", "fdfine"):
    o = dl.run(de, P, "%s_%s" % (tag, mesh), ff_freqs=FF, mesh=mesh)
    print(json.dumps(dict(mesh=mesh, vswr_at=o["vswr_at"], vmax=o["vswr_max_band"], eff=o["eff"],
                          g=o["gmax_dbi"], t=o["t_min"]), ensure_ascii=False), flush=True)

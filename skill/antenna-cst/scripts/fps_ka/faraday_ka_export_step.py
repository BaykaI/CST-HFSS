# -*- coding: utf-8 -*-
"""Экспорт 3D-моделей в STEP (и SAT, если STEP не поддержан лицензией) → results_faraday_ka/step/.
  Ячейка Cell_Ka34 — все тела, кроме воздуха (элемент целиком: излучатели, детали перехода, стержень, корпус).
  Faraday_Ka34_full — стержень с покрытием, обмоткой и скобами."""
import os
import sys

sys.path.insert(0, r"C:\Users\koste\HFSS\scripts")
import faraday_ka_build as F
from ansys.aedt.core import Hfss

OUT = os.path.join(F.ROOT, "results_faraday_ka", "step3d")
os.makedirs(OUT, exist_ok=True)
# AEDT не принимает кириллицу в имени файла экспорта — пишем латиницей, затем переименовываем
for des, name, ru_name in (("Cell_Ka34", "cell_element", "Элемент_в_ячейке_решётки"),
                           ("Faraday_Ka34_full", "rod_coil_yokes", "Стержень_с_обмоткой_и_скобами")):
    h = Hfss(project=F.PROJ, design=des, version="2024.2", non_graphical=False, new_desktop=False,
             solution_type="Modal", close_on_exit=False, remove_lock=True)
    objs = [o for o in h.modeler.solid_names if not o.lower().startswith("air")]
    ok = False
    for fmt in (".step", ".sat", ".x_t"):
        try:
            ok = h.export_3d_model(file_name=name, file_path=OUT, file_format=fmt, assignment_to_export=objs)
        except Exception as e:  # noqa: BLE001
            print(des, fmt, "ошибка:", e)
            ok = False
        print(des, fmt, ok, flush=True)
        if ok:
            src = os.path.join(OUT, name + fmt)
            if os.path.exists(src):
                os.replace(src, os.path.join(OUT, ru_name + fmt))
            break
    try:                                         # STL для просмотра/печати (по правилам пакета — STEP и STL)
        if h.export_3d_model(file_name=name, file_path=OUT, file_format=".stl", assignment_to_export=objs):
            os.replace(os.path.join(OUT, name + ".stl"), os.path.join(OUT, ru_name + ".stl"))
            print(des, ".stl True", flush=True)
    except Exception as e:  # noqa: BLE001
        print(des, ".stl ошибка:", e)
    if not ok:
        for msg in h.odesktop.GetMessages(h.project_name, des, 0)[-5:]:
            print("MSG:", msg[:300])
print("файлы:", os.listdir(OUT))

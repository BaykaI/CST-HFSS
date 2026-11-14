# -*- coding: utf-8 -*-
"""Снимки моделей решёток из CST (без решателя): открыть .cst, вид в перспективе, сохранить png.
Для спецификации без готовой модели (крест в гильзах) модель строится как в gen.py, но без расчёта (SHOTS_ONLY=1).
  python shots.py  -> paper\\shots\\<имя>.png"""
import os
import subprocess
import sys

sys.path.insert(0, r"C:\Program Files\CST Studio Suite 2026\Python")
import cst.interface as ci  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "paper", "shots")
os.makedirs(OUT, exist_ok=True)
MODELS = [("p20_d8_tubes_closed_m12", "крест (8 мм, Г), отдельные гильзы"), ("p20_d8_S", "крест (8 мм, Т)"),
          ("g21_d8_S", "5×5 без углов (8 мм, Т)"), ("g25_d8_S", "5×5 (8 мм, Т)"), ("g32_d8_S", "6×6 без углов (8 мм, Т)"),
          ("g36_d8_S", "6×6 (8 мм, Т)"), ("g25_d8_E1", "5×5 (8 мм, ГП)"), ("v_B3_p06", "5×5 (6,5 мм, Т)"),
          ("v_B4_p06", "6×6 без углов (6,5 мм, Т)"), ("g25_d8_SL16", "5×5 (8 мм, ТУ)")]
VBA = r'''Sub Main()
  On Error Resume Next
  Plot.DrawBox False
  Plot.DrawWorkplane False
  SelectTreeItem("Components")
  Plot.RestoreView "Perspective"
  Plot.ZoomToStructure
  Plot.Update
  Plot.StoreImage "%s", 1400, 1100
  Plot.RestoreView "Front"
  Plot.ZoomToStructure
  Plot.Update
  Plot.StoreImage "%s", 1100, 1100
End Sub
'''
for name, title in MODELS:
    cst = os.path.join(HERE, "work", name + ".cst")
    if not os.path.exists(cst):
        spec = os.path.join(HERE, "specs", name + ".json")
        if not os.path.exists(spec):
            print("нет модели и спецификации:", name)
            continue
        env = dict(os.environ, SHOTS_ONLY="1", PYTHONIOENCODING="utf-8")
        r = subprocess.run([sys.executable, os.path.join(HERE, "gen.py"), spec], env=env, capture_output=True, text=True)
        print("построено:", name, r.returncode, r.stdout[-200:], r.stderr[-300:])
        if not os.path.exists(cst):
            continue
    de = ci.DesignEnvironment.new()
    de.set_quiet_mode(True)
    prj = de.open_project(cst)
    f1 = os.path.join(OUT, name + "_persp.png")
    f2 = os.path.join(OUT, name + "_axis.png")
    prj.schematic.execute_vba_code(VBA % (f1, f2), timeout=600)
    prj.close()
    de.close()
    print(name, os.path.exists(f1), os.path.exists(f2), flush=True)

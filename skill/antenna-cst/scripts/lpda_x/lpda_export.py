# -*- coding: utf-8 -*-
"""Выгрузка для отчёта: объёмная ДН (сфера FF3D) и картинка модели.
  lpda_export.py tag   (python 3.12, тот же AEDT)"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lpda_hfss as LH

TAG = sys.argv[1]
OUT = os.path.join(LH.ROOT, "res", TAG)
FIG = os.path.join(LH.ROOT, "fig", TAG)
os.makedirs(FIG, exist_ok=True)
h = LH.connect()
ff3 = {}
for fq in ("8.75", "10", "11.25"):
    d = h.post.get_solution_data(["dB(GainTotal)"], "Setup1 : FFpts", primary_sweep_variable="Theta",
                                 variations={"Freq": ["%sGHz" % fq], "Phi": ["All"], "Theta": ["All"]},
                                 context="FF3D", report_category="Far Fields")
    raw = d._solutions_real["dB(GainTotal)"]          # массив (Freq, Phi, Theta, значение)
    ff3[fq] = [list(map(float, row)) for row in raw]
    print(fq, len(ff3[fq]))
json.dump(ff3, open(os.path.join(OUT, "ff3d_raw.json"), "w"))
h.modeler.fit_all()
h.post.export_model_picture(full_name=os.path.join(FIG, "model_iso.png"), show_axis=True, show_grid=False,
                            orientation="isometric", width=1600, height=1000)
h.release_desktop(close_projects=False, close_desktop=False)
print("EXPORT OK")

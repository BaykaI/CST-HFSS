# -*- coding: utf-8 -*-
"""Итоговая модель с элементами 0402: расчёт, S11, ДН (сечения E/H), КУ, картинки модели.
  b26_final.py tag   (python 3.12, B26_DES=StackedPatch_LC)"""
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b26_hfss as B  # noqa: E402

tag = sys.argv[1]
out = os.path.join(B.ROOT, "res", tag); os.makedirs(out, exist_ok=True)
fig = os.path.join(B.ROOT, "fig"); os.makedirs(fig, exist_ok=True)
h = B.connect()
FQ = [1.4805, 1.575, 1.6695]
if "FFpts" not in [sw.name for st in h.setups for sw in st.sweeps]:
    h.create_single_point_sweep("Setup1", "GHz", FQ, name="FFpts", save_single_field=True)
if "FF" not in [b.name for b in h.field_setups]:
    h.insert_infinite_sphere(theta_start=-180, theta_stop=180, theta_step=2, phi_start=0, phi_stop=90, phi_step=90, name="FF")
if os.environ.get("B26_FINE"):                       # проверка сходимости: мелкая сетка
    st = [x for x in h.setups if x.name == "Setup1"][0]
    st.props["MaxDeltaS"] = 0.005; st.props["MaximumPasses"] = 25; st.props["MinimumConvergedPasses"] = 3
    st.update()
x0 = json.loads(os.environ.get("B26_X", "{}"))
for k, v in x0.items():
    h[k] = v if isinstance(v, str) else "%.3fmm" % v
h.save_project()
t0 = time.time()
h.analyze_setup("Setup1", cores=4, tasks=1, use_auto_settings=False)
f, s = B.s11(h)
var = {k: h.get_evaluated_value(k) for k in h.variable_manager.design_variable_names}
json.dump({"f": f.tolist(), "re": s.real.tolist(), "im": s.imag.tolist(), "vars": var, "time_s": time.time() - t0},
          open(os.path.join(out, "s11.json"), "w"))
ff = {}
for fq in FQ:
    r = {}
    for ph in (0, 90):
        d = h.post.get_solution_data(["dB(GainTotal)"], "Setup1 : FFpts", primary_sweep_variable="Theta",
                                     variations={"Freq": ["%gGHz" % fq], "Phi": ["%gdeg" % ph], "Theta": ["All"]},
                                     context="FF", report_category="Far Fields")
        th, g = d.get_expression_data("dB(GainTotal)")
        r["th"] = list(map(float, th)); r["phi%d" % ph] = list(map(float, g))
    ff["%g" % fq] = r
json.dump(ff, open(os.path.join(out, "ff.json"), "w"))
h.modeler.fit_all()
h.post.export_model_picture(full_name=os.path.join(fig, "model_iso.png"), show_axis=True, show_grid=False,
                            orientation="isometric", width=1600, height=1100)
h.post.export_model_picture(full_name=os.path.join(fig, "model_top.png"), show_axis=True, show_grid=False,
                            orientation="top", width=1600, height=1100)
h.save_project()
v = (1 + abs(s)) / (1 - abs(s))
sel = (f >= B.F1) & (f <= B.F2)
print("FINAL %s %.0f c: K_стU в полосе max %.3f, min %.3f на %.4f ГГц" % (tag, time.time() - t0, v[sel].max(), v.min(),
                                                                         f[np.argmin(v)]))
h.release_desktop(close_projects=False, close_desktop=False)

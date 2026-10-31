# -*- coding: utf-8 -*-
"""Проверка ступенчатого перехода квадрат ε15 (s×s) → круг ε10 Ø D_r через λ/4-ступень Ø D_st: 2-портовая
металлическая структура, по 2 моды на порт. Дизайн Step_Ka34. Печатает |S11| по полосе для моды 1.
  faraday_ka_step.py [D_st=2.18] [L_st=1.05]"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, r"C:\Users\koste\HFSS\scripts")
import faraday_ka_build as F
import faraday_ka_element as EL
from ansys.aedt.core import Hfss

P, E = F.P, dict(EL.E)
E.update({k: float(v) for k, v in (a.split("=") for a in sys.argv[1:])})
OUT = os.path.join(F.ROOT, "results_faraday_ka", "step"); os.makedirs(OUT, exist_ok=True)
h = Hfss(project=F.PROJ, design="Step_Ka34", version="2024.2", non_graphical=False, new_desktop=False,
         solution_type="Modal", close_on_exit=False, remove_lock=True)
h.modeler.model_units = "mm"; md = h.modeler
if md.object_names:
    md.delete(md.object_names)
for b in list(h.boundaries):
    h.oboundary.DeleteBoundaries([b.name])
for sn in h.setup_names:
    h.delete_setup(sn)
for nm, eps, tg in (("buf15", P["eps_f"], P["tgd_f"]), ("cer10", E["eps_r"], E["tgd_r"])):
    if not h.materials.exists_material(nm):
        m = h.materials.add_material(nm); m.permittivity = eps; m.dielectric_loss_tangent = tg
s, hs = P["s"], P["s"] / 2
L1, L2 = 3.0, 4.0
E.setdefault("D_nk", 0.0); E.setdefault("L_nk", 0.0)      # «шейка»: круг ε15 между квадратом и ступенью ε10
b1 = md.create_box([-hs, -hs, 0], [s, s, L1], name="sq", material="buf15")
z = L1
if E["L_nk"] > 0:
    md.create_cylinder("Z", [0, 0, z], E["D_nk"] / 2, E["L_nk"], name="neck", material="buf15"); z += E["L_nk"]
if E["L_st"] > 0:
    md.create_cylinder("Z", [0, 0, z], E["D_st"] / 2, E["L_st"], name="step", material="cer10"); z += E["L_st"]
c2 = md.create_cylinder("Z", [0, 0, z], E["D_r"] / 2, L2, name="wg", material="cer10")
zt = z + L2
for name, obj, zf, r in (("P1", b1, 0.0, hs), ("P2", c2, zt, E["D_r"] / 2)):
    face = [f.id for f in obj.faces if abs(f.center[2] - zf) < 1e-6][0]
    modes = {}
    for i, (st, en) in enumerate((([-r, 0], [r, 0]), ([0, -r], [0, r])), 1):
        modes["Mode%d" % i] = {"ModeNum": i, "UseIntLine": True,
                               "IntLine": {"Start": ["%gmm" % st[0], "%gmm" % st[1], "%gmm" % zf],
                                           "End": ["%gmm" % en[0], "%gmm" % en[1], "%gmm" % zf]},
                               "AlignmentGroup": 1, "CharImp": "Zpi"}
    h._create_boundary(name, {"Faces": [face], "NumModes": 2, "UseLineModeAlignment": True, "DoDeembed": False,
                              "RenormalizeAllTerminals": False, "Modes": modes, "ShowReporterFilter": False,
                              "ReporterFilter": [True, True], "UseAnalyticAlignment": False}, "Wave Port")
st = h.create_setup("Setup1"); st.props["Frequency"] = "%gGHz" % P["f0"]; st.props["MaximumPasses"] = 12
st.props["MaxDeltaS"] = 0.005; st.update()
h.create_linear_count_sweep("Setup1", "GHz", P["f1"], P["f2"], 41, name="Sweep", sweep_type="Interpolating",
                            save_fields=False)
h.save_project()
h.analyze_setup("Setup1", cores=8, tasks=1, use_auto_settings=False)
sw = [n for n in h.existing_analysis_sweeps if n.startswith("Setup1 : Sweep")][0]
sd = h.post.get_solution_data(["S(P1:1,P1:1)", "S(P2:1,P1:1)", "S(P2:2,P1:1)"], setup_sweep_name=sw)
f = np.array([float(x) for x in sd.primary_sweep_values])
g = lambda e: np.array(sd.get_expression_data(e, "real")[1]) + 1j * np.array(sd.get_expression_data(e, "imag")[1])
s11, s21, s21x = abs(g("S(P1:1,P1:1)")), abs(g("S(P2:1,P1:1)")), abs(g("S(P2:2,P1:1)"))
rl = 20 * np.log10(s11 + 1e-9)
print("переход шейка D %g L %g, ступень D %g L %g: |S11| дБ: " % (E["D_nk"], E["L_nk"], E["D_st"], E["L_st"]) +
      " ".join("%g:%.1f" % (a, b) for a, b in zip(f[::5], rl[::5])) + " | макс %.1f, |S21| мин %.3f" % (rl.max(), s21.min()))
json.dump(dict(D_st=E["D_st"], L_st=E["L_st"], f=f.tolist(), rl=rl.tolist()),
          open(os.path.join(OUT, "step_nk%g_%g_D%g_L%g.json" % (E["D_nk"], E["L_nk"], E["D_st"], E["L_st"])), "w"))
h.release_desktop(close_projects=False, close_desktop=False)

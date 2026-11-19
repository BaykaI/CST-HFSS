# -*- coding: utf-8 -*-
"""HFSS FV_faza_ot_impulsa: параметрический расчёт по $Tp и отчёты «набег фазы 0…360° от длительности импульса».
Знак намагниченности: при 4πM < 0 (Tp ≤ Tz) фаза — по левой круговой волне (T_RR(−M) = T_LL(+M)), при 4πM > 0 — по правой.
Опорное состояние — после сброса (Tp = 0, левая волна)."""
import json
import os
import sys

import numpy as np
from ansys.aedt.core import Hfss

OUT = r"C:\Users\koste\HFSS\results_faraday_ka\unified"
pid = int(os.environ.get("FPS_PID", "0"))
h = Hfss(project=r"C:\Users\koste\HFSS\Faraday_PS_Ka34_magnet.aedt", design="FV_faza_ot_impulsa", version="2024.2",
         new_desktop=False, aedt_process_id=pid or None, close_on_exit=False)
TP = [float(x) for x in np.arange(0, 42.1, 2.0)]
d = json.load(open(os.path.join(OUT, "dataset.json")))
TZ = float(np.interp(0.0, d["m"], d["tp"]))                      # длительность, при которой 4πM = 0
print("4πM = 0 при Tp = %.2f мкс" % TZ, flush=True)
sw = [n for n in h.existing_analysis_sweeps if n.startswith("Setup1 : Sweep")][0]
if "solve" in sys.argv:
    try:
        h.odesign.DeleteFullVariation("All", False)       # старые решения — с прежним датасетом
    except Exception as ex:
        print("очистка решений:", str(ex)[:60], flush=True)
    for ps in list(h.parametrics.setups):
        ps.delete()
    ps = h.parametrics.add("$Tp", TP[0], TP[-1], TP[1] - TP[0], variation_type="LinearStep", name="Sweep_Tp")
    ps.props["Sim. Setups"] = ["Setup1"]; ps.update()
    ok = h.analyze_setup("Sweep_Tp", cores=8, tasks=1, use_auto_settings=False)
    print("решено:", ok, flush=True)
    h.save_project()
# опорное состояние: левая волна при Tp = 0
sd = h.post.get_solution_data(["TLL_re", "TLL_im"], setup_sweep_name=sw, variations={"$Tp": ["0"], "Freq": ["All"]})
f = [float(x) for x in sd.primary_sweep_values]
for nm, e in (("ds_ref_re", "TLL_re"), ("ds_ref_im", "TLL_im")):
    y = [float(v) for v in sd.get_expression_data(e)[1]]
    if h.dataset_exists(nm, is_project_dataset=False):
        h.design_datasets[nm].delete()
    h.create_dataset(nm, f, y, is_project_dataset=False, x_unit="GHz")
rel = lambda a: ("atan2(%s_im*pwl(ds_ref_re,Freq)-%s_re*pwl(ds_ref_im,Freq), %s_re*pwl(ds_ref_re,Freq)+%s_im*pwl(ds_ref_im,Freq))"
                 % (a, a, a, a))
for nm, e in (("dphi_L", rel("TLL")), ("dphi_R", rel("TRR")),
              ("nabeg_L", "if(dphi_L<-0.001, dphi_L+2*pi, dphi_L)"), ("nabeg_R", "if(dphi_R<-0.001, dphi_R+2*pi, dphi_R)")):
    try:
        h.ooutput_variable.DeleteOutputVariable(nm)
    except Exception:
        pass
    h.create_output_variable(nm, e)
for r in list(h.post.all_report_names):
    h.post.delete_report(r)
tl = ["%g" % t for t in TP if t <= TZ]; tr = ["%g" % t for t in TP if t > TZ]
for fr in ("32GHz", "34GHz", "36GHz"):
    pn = "Nabeg_fazy_0_360_ot_Tp_%s" % fr
    h.post.create_report(["nabeg_L"], setup_sweep_name=sw, variations={"$Tp": tl, "Freq": [fr]}, primary_sweep_variable="$Tp",
                         plot_name=pn)
    try:                                       # вторая кривая (4πM > 0) — в тот же отчёт
        h.post.oreportsetup.AddTraces(pn, sw, ["Domain:=", "Sweep"], ["$Tp:=", tr, "Freq:=", [fr]],
                                      ["X Component:=", "$Tp", "Y Component:=", ["nabeg_R"]], [])
    except Exception as ex:
        print("AddTraces:", str(ex)[:80], "→ отдельный отчёт", flush=True)
        h.post.create_report(["nabeg_R"], setup_sweep_name=sw, variations={"$Tp": tr, "Freq": [fr]},
                             primary_sweep_variable="$Tp", plot_name=pn + "_M_pol")
h.post.create_report(["IL_LL", "IL_RR"], setup_sweep_name=sw, variations={"$Tp": ["All"], "Freq": ["34GHz"]},
                     primary_sweep_variable="$Tp", plot_name="Poteri_ot_Tp_34GGc")
# данные для таблицы и рисунков отчёта
res = {}
for fr in (32, 34, 36):
    rows = []
    for t in TP:
        e = "nabeg_L" if t <= TZ else "nabeg_R"; il = "IL_LL" if t <= TZ else "IL_RR"
        sd = h.post.get_solution_data([e, il], setup_sweep_name=sw, variations={"$Tp": ["%g" % t], "Freq": ["%gGHz" % fr]})
        rows.append((t, float(np.degrees(sd.get_expression_data(e)[1][0])), float(sd.get_expression_data(il)[1][0])))
    res[fr] = rows
    print("%d ГГц: " % fr + " ".join("%g:%.0f" % (t, v) for t, v, _ in rows), flush=True)
json.dump(dict(TZ=TZ, data={str(k): v for k, v in res.items()}), open(os.path.join(OUT, "faza_ot_tp.json"), "w"), indent=1)
h.save_project()
print("отчёты:", h.post.all_report_names)

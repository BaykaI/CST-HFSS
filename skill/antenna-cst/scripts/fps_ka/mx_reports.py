# -*- coding: utf-8 -*-
"""Отчёты Maxwell (pulse_dyn) для единого проекта: 4πM от длительности импульса по потокосцеплению
(4πM = Ψ/(N·A), Гс; совпадает с полем M4pi_G для Tp = 12 мкс), фаза из датасетов HFSS — после расчёта HFSS."""
import os
import sys

from ansys.aedt.core import Maxwell3d

pid = int(os.environ.get("FPS_PID", "0"))
m = Maxwell3d(project=r"C:\Users\koste\HFSS\Faraday_PS_Ka34_magnet.aedt", design="pulse_dyn", solution_type="Transient",
              version="2024.2", new_desktop=not pid, close_on_exit=False, aedt_process_id=pid or None)
expr = "FluxLinkage(Wcoil)*1e4/(40*1.45e-3^2)"
try:
    m.ooutput_variable.DeleteOutputVariable("M4pi_Gs")
except Exception:
    pass
m.create_output_variable("M4pi_Gs", expr)
for r in list(m.post.all_report_names):
    if r.startswith("Namagnichennost") or r.startswith("Fazovyi"):
        m.post.delete_report(r)
tr = "Setup1 : Transient"
m.post.create_report(["M4pi_Gs"], setup_sweep_name=tr, primary_sweep_variable="Tp",
                     variations={"Time": ["52us"], "Tp": ["All"]}, plot_name="Namagnichennost_4piM_Gs_ot_dlitelnosti_impulsa")
m.post.create_report(["M4pi_Gs"], setup_sweep_name=tr, primary_sweep_variable="Time",
                     variations={"Time": ["All"], "Tp": ["All"]}, plot_name="Namagnichennost_4piM_Gs_vo_vremeni")
if len(sys.argv) > 1 and sys.argv[1] == "phase":
    for nm in ("ds_phi32", "ds_phi34", "ds_phi36"):
        pass
    m.post.create_report(["pwl($ds_nabeg34, M4pi_Gs)"], setup_sweep_name=tr, primary_sweep_variable="Tp",
                         variations={"Time": ["52us"], "Tp": ["All"]}, plot_name="Nabeg_fazy_34GGc_ot_dlitelnosti_impulsa")
out = r"C:\Users\koste\HFSS\results_faraday_ka\pulse_dyn"
for r in m.post.all_report_names:
    if r.startswith("Namagnich") or r.startswith("Nabeg"):
        print(m.post.export_report_to_csv(out, r))
m.save_project()
print("отчёты:", m.post.all_report_names)

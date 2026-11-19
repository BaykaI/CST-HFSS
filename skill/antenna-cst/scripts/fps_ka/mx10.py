# -*- coding: utf-8 -*-
"""Maxwell pulse_10V (единый проект): 4πM после импульса +10 В по потокосцеплению, отчёты и dataset_10V.json."""
import csv, json, os
import numpy as np
from ansys.aedt.core import Maxwell3d
U = r"C:\Users\koste\HFSS\results_faraday_ka\unified"; O = os.path.join(U, "v10")
pid = int(os.environ.get("FPS_PID", "0"))
m = Maxwell3d(project=r"C:\Users\koste\HFSS\FV_Faraday_Ka34_edinyi.aedt", design="pulse_10V", solution_type="Transient",
              version="2024.2", new_desktop=False, close_on_exit=False, aedt_process_id=pid or None)
try:
    m.ooutput_variable.DeleteOutputVariable("M4pi_Gs")
except Exception:
    pass
m.create_output_variable("M4pi_Gs", "FluxLinkage(Wcoil)*1e4/(40*1.45e-3^2)")
for r in list(m.post.all_report_names):
    m.post.delete_report(r)
tr = "Setup1 : Transient"
TP = ["1us", "2us", "3us", "4us", "5us", "6us"]; TEND = "21us"
m.post.create_report(["M4pi_Gs"], setup_sweep_name=tr, primary_sweep_variable="Tp",
                     variations={"Time": [TEND], "Tp": TP}, plot_name="1_Namagnichennost_4piM_Gs_ot_dlitelnosti_impulsa_10V")
m.post.create_report(["FluxLinkage(Wcoil)*1e4/(40*1.45e-3^2)"], setup_sweep_name=tr, primary_sweep_variable="Time",
                     variations={"Time": ["All"], "Tp": TP}, plot_name="2_Namagnichennost_4piM_Gs_vo_vremeni_10V")
m.post.create_report(["Current(Wcoil)"], setup_sweep_name=tr, primary_sweep_variable="Time",
                     variations={"Time": ["All"], "Tp": TP}, plot_name="3_Tok_obmotki_10V")
for r in m.post.all_report_names:
    print(m.post.export_report_to_csv(O, r))
tp, mv = [], []
# Tp = 0: состояние перед рабочим импульсом (t = 11 мкс, конец паузы) из варианта Tp = 1 мкс
sd0 = m.post.get_solution_data(["FluxLinkage(Wcoil)"], setup_sweep_name=tr, primary_sweep_variable="Time",
                               variations={"Time": ["11us"], "Tp": ["1us"]})
m0 = float(sd0.get_expression_data("FluxLinkage(Wcoil)")[1][0]) * 1e4 / (40 * 1.45e-3 ** 2)
tp.append(0.0); mv.append(m0); print("Tp = 0 (t = 11 мкс): 4πM = %.0f Гс" % m0, flush=True)
for t in TP:
    sd = m.post.get_solution_data(["FluxLinkage(Wcoil)"], setup_sweep_name=tr, primary_sweep_variable="Time",
                                  variations={"Time": [TEND], "Tp": [t]})
    v = float(sd.get_expression_data("FluxLinkage(Wcoil)")[1][0]) * 1e4 / (40 * 1.45e-3 ** 2)
    tp.append(float(t[:-2])); mv.append(v)
    print("Tp = %s: 4πM = %.0f Гс" % (t, v), flush=True)
# точка 4πM = 0 — для интерполяции модуля со знаком
tpa, ma = list(tp), list(mv)
for i in range(len(mv) - 1):
    if mv[i] < 0 <= mv[i + 1]:
        tz = tp[i] + (0 - mv[i]) * (tp[i + 1] - tp[i]) / (mv[i + 1] - mv[i])
        tpa.insert(i + 1, round(tz, 3)); ma.insert(i + 1, 0.0)
        print("4πM = 0 при Tp = %.2f мкс" % tz)
json.dump(dict(tp=tpa, m=ma, tp_calc=tp, m_calc=mv, shema="sbros -10V 8us, pauza 4us, +10V Tp, 40 vitkov, 1 Om, t=21us"),
          open(os.path.join(U, "dataset_10V.json"), "w"), indent=1)
m.save_project()

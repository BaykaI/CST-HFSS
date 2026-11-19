# -*- coding: utf-8 -*-
"""Демонстрационное окно HFSS (дизайн FV_faza_ot_impulsa в FV_Faraday_Ka34_edinyi.aedt) для импульса +10 В.
Пользователь меняет переменную проекта $Tp (длительность импульса +10 В, мкс), запускает Analyze → Setup1 и видит:
  Nabeg_fazy_seichas_tablica  — таблица набега фазы на 32/34/36 ГГц для текущей $Tp;
  Nabeg_fazy_seichas_ot_chastoty — набег фазы по частоте 32–36 ГГц для текущей $Tp;
  Nabeg_fazy_ot_dlitelnosti_10V — заранее посчитанная кривая по $Tp 0…6 мкс (34 ГГц и края полосы);
  Poteri_seichas — потери.
Намагниченность: датасет проекта $ds_M10 (Maxwell, импульс +10 В, 40 витков), Ms со знаком — HFSS считает знак сам.
  faraday_ka_demo_hfss.py setup | sweep | reports"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, r"C:\Users\koste\HFSS\scripts")
import faraday_ka_build as F  # noqa: E402
from ansys.aedt.core import Hfss  # noqa: E402

PROJ = os.environ.get("FPS_DEMO_PROJ", r"C:\Users\koste\HFSS\FV_Faraday_Ka34_edinyi.aedt")
DES = "FV_faza_ot_impulsa"
U = r"C:\Users\koste\HFSS\results_faraday_ka\unified"
pid = int(os.environ.get("FPS_PID", "0"))
h = Hfss(project=PROJ, design=DES, version="2024.2", new_desktop=False, aedt_process_id=pid or None, close_on_exit=False)
op = h.oproject


def setpv(name, val, desc=None, new=False):
    props = ["NAME:" + name, "Value:=", val] if not new else ["NAME:" + name, "PropType:=", "VariableProp", "UserDef:=", True, "Value:=", val]
    if desc:
        props += ["Description:=", desc]
    op.ChangeProperty(["NAME:AllTabs", ["NAME:ProjectVariableTab", ["NAME:PropServers", "ProjectVariables"],
                                        ["NAME:NewProps" if new else "NAME:ChangedProps", props]]])


def ovar(nm, e):
    try:
        h.ooutput_variable.DeleteOutputVariable(nm)
    except Exception:
        pass
    h.create_output_variable(nm, e)


def setup():
    d = json.load(open(os.path.join(U, "dataset_10V.json")))
    tp, m = d["tp"], d["m"]
    m = [v if abs(v) >= 22 else (22.0 if v >= 0 else -22.0) for v in m]    # Ms не ноль
    if h.dataset_exists("ds_M10", is_project_dataset=True):
        ds = h.project_datasets["$ds_M10"]; ds.x = list(tp); ds.y = list(m); ds.update()
    else:
        h.create_dataset("ds_M10", tp, m, is_project_dataset=True)
    pr = F.ferrite_props(1000.0); pr[0] = "NAME:LiFerritePS"
    pr[pr.index("saturation_mag:=") + 1] = "pwl($ds_M10, $Tp)*1gauss"
    h.odefinition_manager.EditMaterial("LiFerritePS", pr)
    setpv("$Tp", "2", "Pulse +10 V duration, us (0...6) after reset -10 V 8 us")
    # лишние выходные переменные прошлой схемы (левая/правая волна) — убрать
    for nm in ("TLL_re", "TLL_im", "phi_LL", "IL_LL", "dphi_L", "dphi_R", "nabeg_L", "nabeg_R", "nabeg_L_grad",
               "nabeg_R_grad", "dphi", "nabeg"):
        try:
            h.ooutput_variable.DeleteOutputVariable(nm)
        except Exception:
            pass
    # частотный свип 32…36 ГГц через 0,5 ГГц
    st = h.setups[0]
    for sw in list(st.sweeps):
        h.odesign.GetModule("AnalysisSetup").DeleteSweep("Setup1", sw.name)
    h.create_linear_count_sweep("Setup1", "GHz", 32, 36, 9, name="Sweep", sweep_type="Discrete", save_fields=False)
    for r in list(h.post.all_report_names):
        h.post.delete_report(r)
    h.save_project()
    print("датасет $ds_M10:", list(zip(tp, [round(v) for v in m])), flush=True)


def sweep():
    for ps in list(h.parametrics.setups):
        ps.delete()
    ps = h.parametrics.add("$Tp", 0, 6, 0.5, variation_type="LinearStep", name="Krivaya_Tp_0_6")
    ps.props["Sim. Setups"] = ["Setup1"]; ps.update()
    ok = h.analyze_setup("Krivaya_Tp_0_6", cores=8, tasks=1, use_auto_settings=False)
    print("решено:", ok, flush=True)
    setpv("$Tp", "2")
    ok = h.analyze_setup("Setup1", cores=8, tasks=1, use_auto_settings=False)       # текущая (номинальная) $Tp
    print("номинал решён:", ok, flush=True)
    h.save_project()


def reports():
    sw = [n for n in h.existing_analysis_sweeps if n.startswith("Setup1 : Sweep")][0]
    sd = h.post.get_solution_data(["TRR_re", "TRR_im"], setup_sweep_name=sw, variations={"$Tp": ["0"], "Freq": ["All"]})
    f = [float(x) for x in sd.primary_sweep_values]
    for nm, e in (("ds_ref_re", "TRR_re"), ("ds_ref_im", "TRR_im")):
        y = [float(v) for v in sd.get_expression_data(e)[1]]
        if h.dataset_exists(nm, is_project_dataset=False):
            dd = h.design_datasets[nm]; dd.x = f; dd.y = y; dd.update()
        else:
            h.create_dataset(nm, f, y, is_project_dataset=False, x_unit="GHz")
    ovar("dphi", "atan2(TRR_im*pwl(ds_ref_re,Freq)-TRR_re*pwl(ds_ref_im,Freq), TRR_re*pwl(ds_ref_re,Freq)+TRR_im*pwl(ds_ref_im,Freq))")
    ovar("Nabeg_fazy_grad", "if(dphi<-0.001, dphi+2*pi, dphi)*180/pi")
    ovar("Poteri_dB", "IL_RR")
    for r in list(h.post.all_report_names):
        h.post.delete_report(r)
    nom = {"$Tp": ["Nominal"]}
    h.post.create_report(["Nabeg_fazy_grad"], setup_sweep_name=sw, variations=dict(nom, Freq=["32GHz", "34GHz", "36GHz"]),
                         primary_sweep_variable="Freq", plot_type="Data Table", plot_name="1_Nabeg_fazy_seichas_tablica")
    h.post.create_report(["Nabeg_fazy_grad"], setup_sweep_name=sw, variations=dict(nom, Freq=["All"]),
                         primary_sweep_variable="Freq", plot_name="2_Nabeg_fazy_seichas_ot_chastoty")
    h.post.create_report(["Nabeg_fazy_grad"], setup_sweep_name=sw, variations={"$Tp": ["All"], "Freq": ["32GHz", "34GHz", "36GHz"]},
                         primary_sweep_variable="$Tp", plot_name="3_Nabeg_fazy_ot_dlitelnosti_impulsa_10V")
    h.post.create_report(["Poteri_dB"], setup_sweep_name=sw, variations=dict(nom, Freq=["All"]),
                         primary_sweep_variable="Freq", plot_name="4_Poteri_seichas_dB")
    # таблица для заметок и отчёта
    res = {}
    for fr in (32, 34, 36):
        sd = h.post.get_solution_data(["Nabeg_fazy_grad", "Poteri_dB"], setup_sweep_name=sw,
                                      variations={"$Tp": ["All"], "Freq": ["%gGHz" % fr]}, primary_sweep_variable="$Tp")
        res[fr] = list(zip([float(x) for x in sd.primary_sweep_values], [float(v) for v in sd.get_expression_data("Nabeg_fazy_grad")[1]],
                           [float(v) for v in sd.get_expression_data("Poteri_dB")[1]]))
    json.dump(res, open(os.path.join(U, "faza_10V.json"), "w"), indent=1)
    lines = ["FAZOVRASHCHATEL FARADEYA Ka: NABEG FAZY OT DLITELNOSTI IMPULSA +10 V",
             "Poryadok: 1) Project Variables: $Tp = dlitelnost impulsa +10 V, mks (0...6).",
             "          2) Setup1 -> Analyze (okolo 40 s).",
             "          3) Smotret otchety 1_ (tablica) i 2_ (po chastote). Otchet 3_ - zaranee poschitannaya krivaya.",
             "Shema upravleniya: sbros -10 V 8 mks -> pauza 4 mks -> impuls +10 V dlitelnostyu Tp (40 vitkov, 1 Om).",
             "", "Tp, mks | nabeg 32 GGc | nabeg 34 GGc | nabeg 36 GGc"]
    for i, (t, v34, _) in enumerate(res[34]):
        lines.append("%5.1f   | %8.0f     | %8.0f     | %8.0f" % (t, res[32][i][1], v34, res[36][i][1]))
    try:
        h.odesign.EditNotes("\n".join(lines))
    except Exception as ex:
        print("заметки:", str(ex)[:60])
    h.save_project()
    print("\n".join(lines[-12:]), flush=True)
    for r in h.post.all_report_names:
        h.post.export_report_to_jpg(U, r)
    print("отчёты:", h.post.all_report_names, flush=True)


if __name__ == "__main__":
    {"setup": setup, "sweep": sweep, "reports": reports}[sys.argv[1]]()

# -*- coding: utf-8 -*-
"""Единый проект: дизайн HFSS «FV_faza_ot_impulsa» в проекте Maxwell (Faraday_PS_Ka34_magnet.aedt).
Связь: Maxwell pulse_dyn → 4πM(Tp) → датасет проекта $ds_M_Tp (Tp, мкс → 4πM, Гс).
HFSS: фазовращатель как изделие (фланцы, корпус, переход, обмотка, скобы — невычисляемые, для вида), в расчёте —
металлизированный стержень: хвостовики ε15 + опоры + участок Фарадея 26 мм; двухмодовые волноводные порты на торцах
стержня (вариант А: фаза круговой волны). Переменная проекта $Tp (мкс); 4πMs = |pwl($ds_M_Tp, $Tp)|,
направление подмагничивания — знак намагниченности. Параметрический расчёт по $Tp.
Отчёты: «Nabeg_fazy_ot_dlitelnosti_impulsa» (0…360°), фаза T_RR, потери.
  faraday_ka_unified_hfss.py build | testsign | sweep | report"""
import json
import os
import sys

os.environ.setdefault("FPS_SET", '{"Lf":26}')
import numpy as np  # noqa: E402

sys.path.insert(0, r"C:\Users\koste\HFSS\scripts")
import faraday_ka_build as F  # noqa: E402
import faraday_ka_ps_flange as PF  # noqa: E402
from ansys.aedt.core import Hfss  # noqa: E402

PROJ = os.path.join(F.ROOT, "Faraday_PS_Ka34_magnet.aedt")
DES = "FV_faza_ot_impulsa"
OUT = os.path.join(F.ROOT, "results_faraday_ka", "unified")
os.makedirs(OUT, exist_ok=True)
TP_GRID = [float(x) for x in os.environ.get("FPS_TPGRID", ",".join("%g" % v for v in np.arange(0, 42.1, 2.0))).split(",")]
S = lambda a, i, b, j: "S(P%d:%d,P%d:%d)" % (a, i, b, j)
TRE = "0.5*(re(%s)+re(%s)+im(%s)-im(%s))" % (S(2, 1, 1, 1), S(2, 2, 1, 2), S(2, 1, 1, 2), S(2, 2, 1, 1))
TIM = "0.5*(im(%s)+im(%s)-re(%s)+re(%s))" % (S(2, 1, 1, 1), S(2, 2, 1, 2), S(2, 1, 1, 2), S(2, 2, 1, 1))


def connect(new=False):
    pid = int(os.environ.get("FPS_HPID", "0"))
    return Hfss(project=PROJ, design=DES, version="2024.2", non_graphical=False, new_desktop=new and not pid,
                solution_type="Modal", close_on_exit=False, remove_lock=True, aedt_process_id=pid or None)


def set_nonmodel(md, names):
    for nm in names:
        md.oeditor.ChangeProperty(["NAME:AllTabs", ["NAME:Geometry3DAttributeTab", ["NAME:PropServers", nm],
                                                    ["NAME:ChangedProps", ["NAME:Model", "Value:=", False]]]])


def dataset_from_maxwell(h):
    d = json.load(open(os.path.join(F.ROOT, "results_faraday_ka", "pulse_dyn", "maxwell_dyn.json")))
    tp, m = list(d["Tp_us"]), list(d["M4pi_G"])
    if "M_reset_G" in d:
        tp, m = [0.0] + tp, [d["M_reset_G"]] + m
    for e in d.get("extrap", []):
        tp.append(e["Tp_us"]); m.append(e["M4pi_G"])
    o = np.argsort(tp)
    tp, m = [float(tp[i]) for i in o], [float(m[i]) for i in o]
    if h.dataset_exists("ds_M_Tp", is_project_dataset=True):
        h.project_datasets["$ds_M_Tp"].delete()
    h.create_dataset("ds_M_Tp", tp, m, is_project_dataset=True)
    return tp, m


def build():
    h = connect(new=True)
    PF.connect = lambda: h
    PF.build(0, 0, 2376.0)                      # геометрия изделия (WR-порты потом заменяются)
    md = h.modeler
    # всё, кроме металлизированного стержня, — невычисляемое (вид изделия)
    rod = ["vstavka1", "opora_a", "ferrite", "opora_b", "vstavka2"]
    vis = [n for n in md.object_names if n not in rod and n not in md.oeditor.GetObjectsInGroup("Non Model")]
    for b in list(h.boundaries):
        if b.type in ("Wave Port",):
            h.oboundary.DeleteBoundaries([b.name])
    set_nonmodel(md, vis)
    # двухмодовые волноводные порты на торцах стержня (E ∥ x, E ∥ y)
    md.refresh_all_ids()
    hs = F.P["s"] / 2
    zmin = md["vstavka1"].bounding_box[2]; zmax = md["vstavka2"].bounding_box[5]
    for name, obj, zf in (("P1", "vstavka1", zmin), ("P2", "vstavka2", zmax)):
        face = [f.id for f in md[obj].faces if abs(f.center[2] - zf) < 1e-6][0]
        z = "%gmm" % zf
        modes = {}
        for i, (st, en) in enumerate((([-hs, 0], [hs, 0]), ([0, -hs], [0, hs])), 1):
            line = {"Start": ["%gmm" % st[0], "%gmm" % st[1], z], "End": ["%gmm" % en[0], "%gmm" % en[1], z]}
            modes["Mode%d" % i] = {"ModeNum": i, "UseIntLine": True, "IntLine": line, "AlignmentGroup": 1, "CharImp": "Zpi"}
        props = {"Faces": [face], "NumModes": 2, "UseLineModeAlignment": True, "DoDeembed": False,
                 "RenormalizeAllTerminals": False, "Modes": modes, "ShowReporterFilter": False,
                 "ReporterFilter": [True, True], "UseAnalyticAlignment": False}
        h._create_boundary(name, props, "Wave Port")
    # связь с Maxwell: $Tp → 4πM по датасету; модуль — в материал, знак — в величину подмагничивания
    tp, m = dataset_from_maxwell(h)
    h["$Tp"] = "0"
    h["$M4pi_s"] = "pwl($ds_M_Tp, $Tp)"
    h["$M4pi"] = "max(abs($M4pi_s), 22)*1gauss"
    for b in list(h.boundaries):
        if b.name == "MB_far":
            h.oboundary.DeleteBoundaries(["MB_far"])
    h.oboundary.AssignMagneticBias(["NAME:MB_far", "IsUniformBias:=", True,
                                    "Bias:=", "%g*if($M4pi_s<0,-1,1)" % (F.P["Hin"] * F.OE_TO_AM),
                                    "XAngle:=", "0deg", "YAngle:=", "0deg", "ZAngle:=", "0deg", "Objects:=", ["ferrite"]])
    for sn in h.setup_names:
        h.delete_setup(sn)
    st = h.create_setup("Setup1")
    st.props["Frequency"] = "34GHz"; st.props["MaximumPasses"] = 12; st.props["MaxDeltaS"] = 0.01
    st.props["MinimumConvergedPasses"] = 2; st.update()
    h.create_linear_count_sweep("Setup1", "GHz", 32, 36, 5, name="Sweep", sweep_type="Discrete", save_fields=False)
    for nm, e in (("TRR_re", TRE), ("TRR_im", TIM), ("phi_RR", "atan2(TRR_im, TRR_re)"),
                  ("IL_RR", "-10*log10(TRR_re^2+TRR_im^2)")):
        try:
            h.ooutput_variable.DeleteOutputVariable(nm)
        except Exception:
            pass
        h.create_output_variable(nm, e)
    h.save_project()
    json.dump(dict(tp=tp, m=m), open(os.path.join(OUT, "dataset.json"), "w"))
    print("построено:", DES, "датасет Tp/4πM:", list(zip(tp, m)), flush=True)


def testsign():
    """Проверка: отрицательная намагниченность через знак подмагничивания даёт фазу противоположного знака."""
    h = connect()
    res = {}
    for tpv in (0.0, TP_GRID[-1]):
        h["$Tp"] = "%g" % tpv
        ok = h.analyze_setup("Setup1", cores=8, tasks=1, use_auto_settings=False)
        sw = [n for n in h.existing_analysis_sweeps if n.startswith("Setup1 : Sweep")][0]
        sd = h.post.get_solution_data(["phi_RR", "IL_RR"], setup_sweep_name=sw)
        f = np.array(sd.primary_sweep_values, float)
        res[tpv] = (np.array(sd.get_expression_data("phi_RR")[1], float), np.array(sd.get_expression_data("IL_RR")[1], float))
        print("Tp %g мкс (решено %s): фаза T_RR на 32…36 ГГц %s; потери %s" % (
            tpv, ok, " ".join("%.1f" % v for v in res[tpv][0]), " ".join("%.2f" % v for v in res[tpv][1])), flush=True)
    d = res[TP_GRID[-1]][0] - res[0.0][0]
    print("разность фаз (сырая, mod 360):", " ".join("%.1f" % (((v + 180) % 360) - 180) for v in d), flush=True)
    h["$Tp"] = "0"; h.save_project()


def sweep():
    h = connect()
    for ps in list(h.parametrics.setups):
        ps.delete()
    sw = h.parametrics.add("$Tp", TP_GRID[0], TP_GRID[-1], TP_GRID[1] - TP_GRID[0], variation_type="LinearStep",
                           name="Sweep_Tp")
    sw.props["Sim. Setups"] = ["Setup1"]; sw.update()
    ok = h.analyze_setup("Sweep_Tp", cores=8, tasks=1, use_auto_settings=False)
    print("решено:", ok, flush=True)
    h.save_project()


def report():
    h = connect()
    swn = [n for n in h.existing_analysis_sweeps if n.startswith("Setup1 : Sweep")][0]
    sd = h.post.get_solution_data(["TRR_re", "TRR_im"], setup_sweep_name=swn, variations={"$Tp": ["0"], "Freq": ["All"]})
    f = [float(x) for x in sd.primary_sweep_values]
    for nm, e in (("ds_ref_re", "TRR_re"), ("ds_ref_im", "TRR_im")):
        y = [float(v) for v in sd.get_expression_data(e)[1]]
        if h.dataset_exists(nm, is_project_dataset=False):
            h.design_datasets[nm].delete()
        h.create_dataset(nm, f, y, is_project_dataset=False, x_unit="GHz")
    dphi = ("atan2(TRR_im*pwl(ds_ref_re,Freq)-TRR_re*pwl(ds_ref_im,Freq),"
            " TRR_re*pwl(ds_ref_re,Freq)+TRR_im*pwl(ds_ref_im,Freq))*180/pi")
    for nm, e in (("dphi", dphi), ("nabeg", "if(dphi<=0, -dphi, 360-dphi)")):
        try:
            h.ooutput_variable.DeleteOutputVariable(nm)
        except Exception:
            pass
        h.create_output_variable(nm, e)
    for r in list(h.post.all_report_names):
        h.post.delete_report(r)
    v = {"$Tp": ["All"], "Freq": ["32GHz", "34GHz", "36GHz"]}
    h.post.create_report(["nabeg"], setup_sweep_name=swn, variations=v, primary_sweep_variable="$Tp",
                         plot_name="Nabeg_fazy_0_360_ot_dlitelnosti_impulsa")
    h.post.create_report(["IL_RR"], setup_sweep_name=swn, variations=v, primary_sweep_variable="$Tp",
                         plot_name="Poteri_ot_dlitelnosti_impulsa")
    h.post.create_report(["$M4pi_s"], setup_sweep_name=swn, variations={"$Tp": ["All"], "Freq": ["34GHz"]},
                         primary_sweep_variable="$Tp", plot_name="Namagnichennost_4piM_ot_Tp_iz_Maxwell")
    out = {}
    for fr in (32, 34, 36):
        sd = h.post.get_solution_data(["nabeg", "IL_RR"], setup_sweep_name=swn,
                                      variations={"$Tp": ["All"], "Freq": ["%gGHz" % fr]}, primary_sweep_variable="$Tp")
        out[fr] = dict(tp=[float(x) for x in sd.primary_sweep_values],
                       nabeg=[float(x) for x in sd.get_expression_data("nabeg")[1]],
                       il=[float(x) for x in sd.get_expression_data("IL_RR")[1]])
    json.dump(out, open(os.path.join(OUT, "faza_ot_tp.json"), "w"), indent=1)
    for fr in out:
        print("%d ГГц: " % fr + " ".join("%g:%.0f" % (a, b) for a, b in zip(out[fr]["tp"], out[fr]["nabeg"])), flush=True)
    h.save_project()


if __name__ == "__main__":
    {"build": build, "testsign": testsign, "sweep": sweep, "report": report}[sys.argv[1]]()

# -*- coding: utf-8 -*-
"""Динамика импульсного управления в Maxwell 3D Transient (дизайн pulse_dyn в Faraday_PS_Ka34_magnet.aedt):
стержень Li-феррит (гистерезис), скобы LiZn-феррит, Lf 26 мм; металлизация стержня — медь (вихревые токи; слой
T_MET_MODEL с проводимостью, пересчитанной на поверхностную проводимость Cu 3 мкм); обмотка 40 витков питается от
напряжения через R = 1 Ом: сброс Vr за Tr, пауза Ts, рабочий импульс Vp длительностью Tp, пауза Ts.
Tp — переменная дизайна, параметрический расчёт по Tp. Отчёты в проекте:
  «M от длительности импульса» (4πM в Гс по объёму ферритового участка в конце),
  «Фаза от длительности импульса» (через датасет «фаза(M)» из HFSS, 32/34/36 ГГц),
  «Ток обмотки», «Потокосцепление обмотки» во времени для всех Tp.
  faraday_ka_pulse_dyn.py build | solve | report | grab   (FPS_PID — подключиться к открытому AEDT)"""
import json
import os
import sys

os.environ.setdefault("FPS_SET", '{"Lf":26}')
os.environ.setdefault("FPS_YLOOP", '{"Bs_G":4000,"Br_G":3200,"Hc_Oe":1.5}')
import numpy as np  # noqa: E402

sys.path.insert(0, r"C:\Users\koste\HFSS\scripts")
import faraday_ka_pulse as PU  # noqa: E402
from ansys.aedt.core import Maxwell3d  # noqa: E402

P, G = PU.P, PU.G
DES = os.environ.get("FPS_DDES", "pulse_dyn")
OUT = os.path.join(PU.F.ROOT, "results_faraday_ka", "pulse_dyn")
os.makedirs(OUT, exist_ok=True)
N_TURNS = 40
R_CIRC = 1.0
T_MET_MODEL = 0.01                     # мм
XB = 4.0                               # x торцов выводов = граница области, мм
SIGMA = 5.8e7 * 3e-3 / T_MET_MODEL     # та же поверхностная проводимость, что у 3 мкм меди
TP_LIST = [float(x) for x in os.environ.get("FPS_TP", "6,12,18,24,30").split(",")]   # мкс
DT_US = float(os.environ.get("FPS_DTUS", "2"))
TR, TS = float(os.environ.get("FPS_TR", "10")), float(os.environ.get("FPS_TS", "6"))   # мкс: сброс, пауза
STOP = float(os.environ.get("FPS_STOP", str(TR + TS + max(TP_LIST) + float(os.environ.get("FPS_TEND", str(TS))))))
VP, VR = float(os.environ.get("FPS_VP", "2")), float(os.environ.get("FPS_VR", "-8"))
MU0 = 4e-7 * np.pi


def connect():
    pid = int(os.environ.get("FPS_PID", "0"))
    return Maxwell3d(project=os.environ.get("FPS_DPROJ", PU.PROJ), design=DES, solution_type="Transient", version="2024.2", non_graphical=False,
                     new_desktop=not pid, close_on_exit=False, remove_lock=True, aedt_process_id=pid or None)


def build(m):
    md = m.modeler
    md.model_units = "mm"
    if md.object_names:
        md.delete(md.object_names)
    for b in list(m.boundaries):
        m.oboundary.DeleteBoundaries([b.name])
    for sn in m.setup_names:
        m.delete_setup(sn)
    PU.material(m)
    PU.material(m, "YokeHyst", PU.YLOOP)
    if not m.materials.exists_material("Cu_met"):
        cu = m.materials.add_material("Cu_met")
    else:
        cu = m.materials["Cu_met"]
    cu.conductivity = SIGMA
    hs, Lb, Lf = P["s"] / 2, P["Lb"], P["Lf"]
    Lt = 2 * Lb + Lf
    tm = T_MET_MODEL
    for nm, z0, L in (("buf1", 0, Lb), ("ferrite", Lb, Lf), ("buf2", Lb + Lf, Lb)):
        md.create_box([-hs, -hs, z0], [2 * hs, 2 * hs, L], name=nm, material="LiFerriteHyst")
    mo = md.create_box([-hs - tm, -hs - tm, 0], [2 * (hs + tm), 2 * (hs + tm), Lt], name="metal", material="Cu_met")
    mi = md.create_box([-hs, -hs, 0], [2 * hs, 2 * hs, Lt], name="metal_in", material="Cu_met")
    md.subtract(mo, [mi], keep_originals=False)
    a_in = hs + G["gap"]; a_out = a_in + G["t_coil"]
    # обмотка: один круглый провод Ø0,3 мм (8 граней), квадратная спираль вокруг стержня (N витков на Lf − 0,4 мм),
    # выводы начала и конца — прямые отрезки вдоль +x до границы области (x = XB), клеммы на торцах выводов
    r = a_in + G["t_coil"] / 2
    z0 = Lb + 0.2
    pitch = (Lf - 0.4) / N_TURNS
    corners = [(r, r), (-r, r), (-r, -r), (r, -r)]
    pts = [[XB, r, z0]]
    for k in range(N_TURNS):
        for c, (x, y) in enumerate(corners):
            pts.append([x, y, z0 + (k + c / 4) * pitch])
    zend = z0 + N_TURNS * pitch
    pts += [[r, r, zend], [XB, r, zend]]
    md.create_polyline(pts, name="wire", material="copper", xsection_type="Circle", xsection_orient="Auto",
                       xsection_width=G["t_coil"], xsection_num_seg=8, xsection_bend_type="Corner")
    turns = ["wire"]
    md.refresh_all_ids()
    ends = sorted([f for f in md["wire"].faces if abs(f.center[0] - XB) < 1e-4], key=lambda f: f.center[2])
    assert len(ends) == 2, "торцы выводов не найдены: %d" % len(ends)
    terms = [ends[0].id, ends[1].id]
    x0 = hs + tm                                   # ножки скоб опираются на металлизацию
    x1 = a_out + G["gap"]; x2 = x1 + G["t_yoke"]
    yokes = []
    for sgn, nm in ((1, "yoke_p"), (-1, "yoke_n")):
        xs = lambda a, b: [min(sgn * a, sgn * b), abs(b - a)]
        parts = [md.create_box([xs(x1, x2)[0], -hs, G["c_yoke"]], [xs(x1, x2)[1], 2 * hs, Lt - 2 * G["c_yoke"]],
                               name=nm, material="YokeHyst"),
                 md.create_box([xs(x0, x2)[0], -hs, G["c_yoke"]], [xs(x0, x2)[1], 2 * hs, Lb - 2 * G["c_yoke"]],
                               name=nm + "_l1", material="YokeHyst"),
                 md.create_box([xs(x0, x2)[0], -hs, Lb + Lf + G["c_yoke"]], [xs(x0, x2)[1], 2 * hs, Lb - 2 * G["c_yoke"]],
                               name=nm + "_l2", material="YokeHyst")]
        md.unite(parts)
        yokes.append(nm)
    md.create_region([0, 4, 4, 4, 3, 3], pad_type="Absolute Offset")      # +x — по торцам выводов
    # переменные и напряжение обмотки
    m["Tp"] = "%gus" % TP_LIST[1]
    m["Tr"] = "%gus" % TR; m["Ts"] = "%gus" % TS
    m["Vp"] = "%gV" % VP; m["Vr"] = "%gV" % VR
    volt = "if(Time<Tr, Vr, if(Time<Tr+Ts, 0V, if(Time<Tr+Ts+Tp, Vp, 0V)))"
    w = m.assign_winding(assignment=None, winding_type="Voltage", is_solid=False, voltage=volt,
                         resistance=R_CIRC, inductance=0, name="Wcoil")
    m.assign_coil([terms[0]], conductors_number=1, polarity="Positive", name="C_in")
    m.assign_coil([terms[1]], conductors_number=1, polarity="Negative", name="C_out")
    m.add_winding_coils(w.name, ["C_in", "C_out"])
    # цвета: феррит стержня, скобы, витки, металлизация
    for nm in ("buf1", "ferrite", "buf2"):
        md[nm].color = (150, 75, 30)
    for nm in yokes:
        md[nm].color = (40, 110, 200)
    for nm in turns:
        md[nm].color = (230, 140, 30)
    md["metal"].color = (235, 215, 90); md["metal"].transparency = 0.6
    md["Region"].transparency = 0.95
    m.eddy_effects_on(["metal"], enable_eddy_effects=True, enable_displacement_current=False)
    m.mesh.assign_length_mesh(["buf1", "ferrite", "buf2"], maximum_length=0.5, maximum_elements=300000, name="L_rod")
    m.mesh.assign_length_mesh(yokes + turns + ["metal"], maximum_length=0.6, maximum_elements=300000, name="L_yoke")
    st = m.create_setup("Setup1")
    st.props["StopTime"] = "%gus" % STOP
    st.props["TimeStep"] = "%gus" % DT_US
    st.props["SaveFieldsType"] = "Custom"
    st.props["SweepRanges"] = {"Subrange": [{"RangeType": "SinglePoints", "RangeStart": "%gus" % STOP,
                                             "RangeEnd": "%gus" % STOP}]}
    st.props["NonlinearSolverResidual"] = "0.001"
    st.update()
    # 4πMz, Гс, среднее по ферритовому участку: (Bz/μ0 − Hz)·μ0·1e4
    fr = m.ofieldsreporter
    fr.CalcStack("clear")
    fr.EnterQty("B"); fr.CalcOp("ScalarZ")
    fr.EnterQty("H"); fr.CalcOp("ScalarZ"); fr.EnterScalar(MU0); fr.CalcOp("*")
    fr.CalcOp("-"); fr.EnterScalar(1e4); fr.CalcOp("*")
    fr.EnterVol("ferrite"); fr.CalcOp("Mean")
    fr.AddNamedExpression("M4pi_G", "Fields")
    # датасет фаза(M) из HFSS (pulse_lizn26), x — 4πM, Гс (по возрастанию)
    rows = [l.strip().split(";") for l in open(os.path.join(PU.F.ROOT, "results_faraday_ka", "pulse_lizn26",
                                                           "Таблица_импульс_фаза.csv"), encoding="utf-8-sig")][1:]
    num = lambda v: float(v.replace(",", "."))
    M = np.array([num(r[4]) * 2200 for r in rows])
    for k, nm in ((5, "ds_phi32"), (6, "ds_phi34"), (7, "ds_phi36")):
        ph = np.array([num(r[k]) for r in rows])
        o = np.argsort(M); x, y = M[o], ph[o]
        x, iu = np.unique(x, return_index=True); y = y[iu]
        if m.dataset_exists(nm, is_project_dataset=False):
            m.design_datasets[nm].delete()
        m.create_dataset(nm, list(map(float, x)), list(map(float, y)), is_project_dataset=False)
    # параметрический расчёт по Tp
    for ps in list(m.parametrics.setups):
        ps.delete()
    sw = m.parametrics.add("Tp", TP_LIST[0], TP_LIST[-1], TP_LIST[1] - TP_LIST[0], variation_type="LinearStep",
                           name="Sweep_Tp")
    sw.props["Sim. Setups"] = ["Setup1"]
    sw.update()
    m.save_project()
    print("построено: шаг %g мкс, Stop %g мкс, Tp = %s мкс" % (DT_US, STOP, TP_LIST), flush=True)


def reports(m):
    for r in list(m.post.all_report_names):
        m.post.delete_report(r)
    tr = "Setup1 : Transient"
    m.post.create_report(expressions=["Current(Wcoil)"], setup_sweep_name=tr, primary_sweep_variable="Time",
                         variations={"Time": ["All"], "Tp": ["All"]}, plot_name="Tok_obmotki_ot_vremeni")
    m.post.create_report(expressions=["FluxLinkage(Wcoil)"], setup_sweep_name=tr, primary_sweep_variable="Time",
                         variations={"Time": ["All"], "Tp": ["All"]}, plot_name="Potokoscceplenie_obmotki_ot_vremeni")
    m.post.create_report(expressions=["InputVoltage(Wcoil)"], setup_sweep_name=tr, primary_sweep_variable="Time",
                         variations={"Time": ["All"], "Tp": ["All"]}, plot_name="Napryazhenie_impulsa")
    v = {"Time": ["%gus" % STOP], "Tp": ["All"]}
    m.post.create_report(expressions=["M4pi_G"], setup_sweep_name=tr, primary_sweep_variable="Tp", variations=v,
                         report_category="Fields", plot_name="Namagnichennost_4piM_Gs_ot_dlitelnosti_impulsa")
    m.post.create_report(expressions=["pwl(ds_phi32, M4pi_G)", "pwl(ds_phi34, M4pi_G)", "pwl(ds_phi36, M4pi_G)"],
                         setup_sweep_name=tr, primary_sweep_variable="Tp", variations=v, report_category="Fields",
                         plot_name="Fazovyi_sdvig_grad_ot_dlitelnosti_impulsa_32_34_36GGc")
    m.save_project()
    print("отчёты:", m.post.all_report_names, flush=True)


def grab(m):
    tr = "Setup1 : Transient"
    tp, mv = [], []
    for t in TP_LIST + [float(x) for x in os.environ.get("FPS_TPEXTRA", "").split(",") if x]:
        sd = m.post.get_solution_data(["M4pi_G"], setup_sweep_name=tr, report_category="Fields",
                                      primary_sweep_variable="Time",
                                      variations={"Time": ["%gus" % STOP], "Tp": ["%gus" % t]})
        if not sd:
            print("Tp = %g мкс: нет данных" % t, flush=True)
            continue
        v = float(sd.get_expression_data("M4pi_G", "real")[1][0])
        tp.append(t); mv.append(v)
        print("Tp = %g мкс: 4πM = %.0f Гс" % (t, v), flush=True)
    fn = os.path.join(OUT, "maxwell_dyn.json")
    old = json.load(open(fn)) if os.path.exists(fn) else {}
    res = dict(old, Tp_us=tp, M4pi_G=mv)
    json.dump(res, open(fn, "w"), indent=1)


if __name__ == "__main__":
    cmd = sys.argv[1]
    m = connect()
    if cmd in ("build", "all"):
        build(m)
    if cmd in ("solve", "all"):
        if os.environ.get("FPS_NOMINAL"):
            ok = m.analyze_setup("Setup1", cores=8, use_auto_settings=False)
        else:
            ok = m.analyze_setup("Sweep_Tp", cores=8, use_auto_settings=False)
        print("решено:", ok, flush=True)
        if not ok:
            for msg in m.odesktop.GetMessages(m.project_name, DES, 0)[-8:]:
                print("MSG:", msg[:300], flush=True)
    if cmd in ("report", "solve", "all"):
        reports(m)
    if cmd in ("grab", "solve", "all"):
        grab(m)
    m.save_project()
    if not os.environ.get("FPS_PID"):
        m.release_desktop(close_projects=True, close_desktop=True)

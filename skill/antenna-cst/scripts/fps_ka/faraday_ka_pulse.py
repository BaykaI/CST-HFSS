# -*- coding: utf-8 -*-
"""Импульсное управление фазовращателем: ток обмотки → остаточная намагниченность (Maxwell 3D Transient
с векторным гистерезисом) → карта M(z) для HFSS.

Модель: стержень 1,45×1,45 (буфер — ФВ — буфер, весь из Li-феррита), обмотка-гильза на участке ФВ (стренды, ток
задан ампер-витками), две П-скобы из того же феррита. Феррит задан НИСХОДЯЩЕЙ ветвью большой петли (Maxwell строит
по ней векторную модель гистерезиса): B = μ0·H + Js·th((H + Hc)/w), Js = 4πMs, Br = 4πMr → w = Hc/atanh(Br/Bs).
Параметры петли (типовой Li-феррит, при наличии паспорта — заменить): 4πMs 2900 Гс, 4πMr 2200 Гс, Hc 1,5 Э.
Начальное состояние — размагниченное (единичный вектор коэрцитивности нулевой).

Сценарий тока (вихревых токов нет — время условное, 1 мс/шаг): для каждого уровня NI_k
  0 → −NI_reset (сброс в −Mr) → 0 → +NI_k (рабочий импульс) → 0 → запись полей.
Выход: results_faraday_ka/pulse/Mz_NI<k>.txt (z, ⟨Mz⟩ по сечению, Гс), pulse_summary.json, FIG11_pulse.png.
"""
import json
import os
import sys

import numpy as np
from ansys.aedt.core import Maxwell3d

sys.path.insert(0, r"C:\Users\koste\HFSS\scripts")
import faraday_ka_build as F  # noqa: E402

PROJ = os.path.join(F.ROOT, "Faraday_PS_Ka34_magnet.aedt")
DES = os.environ.get("FPS_PDES", "pulse")
OUT = os.path.join(F.ROOT, "results_faraday_ka", os.environ.get("FPS_POUT", "pulse"))
os.makedirs(OUT, exist_ok=True)
P = F.P
G = dict(gap=0.05, t_coil=0.3, t_yoke=0.6, c_yoke=0.3)
MU0 = 4e-7 * np.pi
OE = 1000 / (4 * np.pi)                    # А/м в 1 Э
LOOP = dict(Bs_G=2900.0, Br_G=2200.0, Hc_Oe=1.5)
LOOP.update(json.loads(os.environ.get("FPS_LOOP", "{}")))
NI_RESET = float(os.environ.get("FPS_NIRESET", "80"))
LEVELS = [float(x) for x in os.environ.get("FPS_LEVELS", "0,4,8,12,16,24,40,80").split(",")]
NR, NH = int(os.environ.get("FPS_NR", "5")), 1     # шагов на фронт, шагов «полки»
STAIR = os.environ.get("FPS_STAIR") == "1"       # один сброс, затем растущие импульсы (свойство стирания)
MESH = [float(x) for x in os.environ.get("FPS_MESH", "0.25,0.4").split(",")]
NSTEP_MAX = int(os.environ.get("FPS_NSTEP", "0"))   # >0 — пробный расчёт: только первые N шагов
DT = 1e-3


# скобы: на СВЧ не работают — можно другой феррит (FPS_YLOOP, напр. LiZn 4πMs 4000 Гс); по умолчанию — как стержень
YLOOP = json.loads(os.environ.get("FPS_YLOOP", "null")) or dict(LOOP)
YMAT = "YokeHyst" if os.environ.get("FPS_YLOOP") else "LiFerriteHyst"


def bh_branch(loop=None):
    loop = loop or LOOP
    Js, Br, Hc = loop["Bs_G"] * 1e-4, loop["Br_G"] * 1e-4, loop["Hc_Oe"] * OE
    w = Hc / np.arctanh(Br / Js)
    Hmax = 8000.0
    core = np.arange(-Hc - 8 * w, -Hc + 8 * w + 1e-9, w / 4)
    H = np.unique(np.r_[-Hmax, -4000, -2000, -1000, core, 1000, 2000, 4000, Hmax])
    B = MU0 * H + Js * np.tanh((H + Hc) / w)
    B[0], B[-1] = -(MU0 * Hmax + Js), MU0 * Hmax + Js          # концы строго нечётно-симметричны
    return H, B


def material(m, name="LiFerriteHyst", loop=None):
    loop = loop or LOOP
    H, B = bh_branch(loop)
    pts = [["NAME:Point", float(h), float(b)] for h, b in zip(H, B)]
    props = ["NAME:" + name, "CoordinateSystemType:=", "Cartesian", "BulkOrSurfaceType:=", 1,
             ["NAME:PhysicsTypes", "set:=", ["Electromagnetic"]],
             ["NAME:permeability", "property_type:=", "nonlinear", "BTypeForSingleCurve:=", "normal",
              "HUnit:=", "A_per_meter", "BUnit:=", "tesla", "IsTemperatureDependent:=", False,
              ["NAME:BHCoordinates", ["NAME:DimUnits", "", ""]] + pts, ["NAME:Temperatures"]],
             "conductivity:=", "0",
             ["NAME:magnetic_coercivity", "property_type:=", "VectorProperty",
              "Magnitude:=", "%gA_per_meter" % (-loop["Hc_Oe"] * OE), "DirComp1:=", "0", "DirComp2:=", "0",
              "DirComp3:=", "0"]]
    dm = m.odefinition_manager
    if m.materials.exists_material(name):
        dm.EditMaterial(name, props)
    else:
        dm.AddMaterial(props)
    m.materials._load_from_project()


def schedule():
    """Точки (t, NI) кусочно-линейного тока и моменты записи полей."""
    t, pts, meas = 0.0, [(0.0, 0.0)], []

    def go(v, n):
        nonlocal t
        t += n * DT
        pts.append((t, v))
    for i, ni in enumerate(LEVELS):
        if not STAIR or i == 0:
            go(-NI_RESET, NR); go(-NI_RESET, NH); go(0.0, NR); go(0.0, NH)
        if STAIR:                                  # модель гистерезиса не зависит от скорости: импульс за 1 шаг
            if ni > 0:
                go(ni, 1)
            go(0.0, 1)
        else:
            go(ni, NR); go(ni, NH); go(0.0, NR); go(0.0, NH + 1)
        meas.append(t)
    return pts, meas


def build(m):
    md = m.modeler
    md.model_units = "mm"
    if md.object_names:
        md.delete(md.object_names)
    for b in list(m.boundaries):
        m.oboundary.DeleteBoundaries([b.name])
    for sn in m.setup_names:
        m.delete_setup(sn)
    material(m)
    if YMAT != "LiFerriteHyst":
        material(m, YMAT, YLOOP)
    hs, Lb, Lf = P["s"] / 2, P["Lb"], P["Lf"]
    Lt = 2 * Lb + Lf
    rod = [md.create_box([-hs, -hs, 0], [2 * hs, 2 * hs, Lb], name="buf1", material="LiFerriteHyst"),
           md.create_box([-hs, -hs, Lb], [2 * hs, 2 * hs, Lf], name="ferrite", material="LiFerriteHyst"),
           md.create_box([-hs, -hs, Lb + Lf], [2 * hs, 2 * hs, Lb], name="buf2", material="LiFerriteHyst")]
    a_in = hs + G["gap"]; a_out = a_in + G["t_coil"]
    co = md.create_box([-a_out, -a_out, Lb], [2 * a_out, 2 * a_out, Lf], name="coil", material="copper")
    ci = md.create_box([-a_in, -a_in, Lb], [2 * a_in, 2 * a_in, Lf], name="coil_in", material="copper")
    md.subtract(co, [ci], keep_originals=False)
    md.section("coil", "XZ")
    sheets = md.separate_bodies("coil_Section1")
    sheets = sheets if isinstance(sheets, list) else md.get_objects_in_group("Sheets")
    sh = [n for n in sheets if md[n].bounding_box[0] > 0][0]
    x1 = a_out + G["gap"]; x2 = x1 + G["t_yoke"]
    yokes = []
    for sgn, nm in ((1, "yoke_p"), (-1, "yoke_n")):
        xs = lambda a, b: [min(sgn * a, sgn * b), abs(b - a)]
        parts = [md.create_box([xs(x1, x2)[0], -hs, G["c_yoke"]], [xs(x1, x2)[1], 2 * hs, Lt - 2 * G["c_yoke"]],
                               name=nm, material=YMAT),
                 md.create_box([xs(hs, x2)[0], -hs, G["c_yoke"]], [xs(hs, x2)[1], 2 * hs, Lb - 2 * G["c_yoke"]],
                               name=nm + "_l1", material=YMAT),
                 md.create_box([xs(hs, x2)[0], -hs, Lb + Lf + G["c_yoke"]], [xs(hs, x2)[1], 2 * hs, Lb - 2 * G["c_yoke"]],
                               name=nm + "_l2", material=YMAT)]
        md.unite(parts)
        yokes.append(nm)
    md.create_region([300, 300, 300, 300, 100, 100])
    # ток: кусочно-линейный датасет NI(t), стренд-обмотка с 1 витком (ток = ампер-витки)
    pts, meas = schedule()
    ds = "ds_NI"
    if m.dataset_exists(ds, is_project_dataset=False):
        m.design_datasets[ds].delete()
    m.create_dataset(ds, [p[0] for p in pts], [p[1] for p in pts], is_project_dataset=False, x_unit="s", y_unit="A")
    w = m.assign_winding(assignment=None, winding_type="Current", is_solid=False, current="pwl(%s, Time)" % ds,
                         name="Wcoil")
    m.assign_coil(sh, conductors_number=1, polarity="Positive", name="Cterm")
    m.add_winding_coils(w.name, ["Cterm"])
    # сетка: переходный решатель без адаптации — задать явно
    m.mesh.assign_length_mesh([o.name for o in rod], maximum_length=MESH[0], maximum_elements=300000, name="L_rod")
    m.mesh.assign_length_mesh(yokes + ["coil"], maximum_length=MESH[1], maximum_elements=300000, name="L_yoke")
    st = m.create_setup("Setup1")
    st.props["StopTime"] = "%gs" % (pts[-1][0] if not NSTEP_MAX else NSTEP_MAX * DT)
    st.props["TimeStep"] = "%gs" % DT
    st.props["SaveFieldsType"] = "Custom"
    st.props["SweepRanges"] = {"Subrange": [{"RangeType": "SinglePoints", "RangeStart": "%.6gs" % t,
                                             "RangeEnd": "%.6gs" % t} for t in meas]}
    st.props["NonlinearSolverResidual"] = "0.001"
    st.update()
    m.save_project()
    json.dump(dict(LOOP=LOOP, YLOOP=YLOOP, Lf=P["Lf"], NI_RESET=NI_RESET, LEVELS=LEVELS, meas=meas, pts=pts), open(os.path.join(OUT, "setup.json"), "w"),
              indent=1)
    print("построено: шагов %d, записей %d" % (round(pts[-1][0] / DT), len(meas)), flush=True)
    return meas


def grab(m, meas):
    hs, Lb, Lf = P["s"] / 2, P["Lb"], P["Lf"]
    Lt = 2 * Lb + Lf
    q = 0.6 * hs
    res = {}
    for ni, t in zip(LEVELS, meas):
        vals = {}
        for qn in ("B", "H"):
            fn = os.path.join(OUT, "%s_NI%g.fld" % (qn, ni))
            m.post.export_field_file_on_grid(qn, solution="Setup1 : Transient", file_name=fn, grid_type="Cartesian",
                                             grid_start=[-q, -q, 0.25], grid_stop=[q, q, Lt - 0.25],
                                             grid_step=[q, q, 0.25], is_vector=True,
                                             intrinsics={"Time": "%.6gs" % t})
            arr = []
            for line in open(fn, encoding="utf-8", errors="ignore"):
                tk = line.replace(",", " ").split()
                if len(tk) >= 6:
                    try:
                        arr.append([float(v) for v in tk[:6]])
                    except ValueError:
                        pass
            a = np.array(arr)
            if np.abs(a[:, 2]).max() < 1:
                a[:, :3] *= 1e3                     # координаты в метрах → мм
            vals[qn] = a
        B, H = vals["B"], vals["H"]
        z = np.round(B[:, 2], 3)
        Mz = (B[:, 5] / MU0 - H[:, 5]) * MU0 * 1e4          # 4πMz, Гс
        zu = np.unique(z)
        Mm = np.array([Mz[z == zz].mean() for zz in zu])
        np.savetxt(os.path.join(OUT, "Mz_NI%g.txt" % ni), np.c_[zu, Mm], header="z, mm ; <4piMz> po secheniyu, G", encoding="utf-8")
        sel = (zu >= Lb) & (zu <= Lb + Lf)
        res[str(ni)] = dict(t=t, M4pi_mean=float(Mm[sel].mean()), M4pi_min=float(Mm[sel].min()),
                            M4pi_max=float(Mm[sel].max()))
        print("NI = %g А·вит: <4πMz> = %.0f Гс (%.0f…%.0f)" % (ni, Mm[sel].mean(), Mm[sel].min(), Mm[sel].max()),
              flush=True)
    json.dump(res, open(os.path.join(OUT, "pulse_summary.json"), "w"), indent=1)
    return res


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "all"
    pid = int(os.environ.get("FPS_PID", "0"))       # подключиться к уже открытому экземпляру AEDT (проект открыт в нём)
    m = Maxwell3d(project=PROJ, design=DES, solution_type="Transient", version="2024.2", non_graphical=False,
                  new_desktop=not pid, close_on_exit=False, remove_lock=True, aedt_process_id=pid or None)
    if cmd in ("build", "all"):
        meas = build(m)
    else:
        meas = json.load(open(os.path.join(OUT, "setup.json")))["meas"]
    if cmd in ("solve", "all"):
        ok = m.analyze_setup("Setup1", cores=8, use_auto_settings=False)
        print("решено:", ok, flush=True)
        if not ok:
            for msg in m.odesktop.GetMessages(m.project_name, DES, 0)[-6:]:
                print("MSG:", msg[:300], flush=True)
    if cmd in ("grab", "solve", "all"):
        grab(m, meas)
    m.save_project()
    m.release_desktop(close_projects=True, close_desktop=True)

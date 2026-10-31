# -*- coding: utf-8 -*-
"""Фазовращатель Фарадея Ka-диапазона (34 ГГц) в HFSS 2024 R2 через PyAEDT.

Модель по статье microwave-e.ru «Модернизация антенной решётки»: квадратный ферритовый
стержень s×s с металлизированной боковой поверхностью (= заполненный ферритом квадратный
волновод), продольная остаточная намагниченность |m|·4πMr, знак m — направление.
Волна круговой поляризации: фаза пропускания зависит от m → фазовращатель 0–360°.

Запуск:
  faraday_ka_build.py build                 — построить проект (стирает старую модель)
  faraday_ka_build.py run 1,0.5,0,-0.5,-1   — посчитать состояния m, S → results_faraday_ka/m_<m>.json
Переменные среды: FPS_SET='{"Lf":25,"s":1.45}' — переопределить параметры при build.
Перед запуском: export ANSYSEM_ROOT242="C:\\Program Files\\AnsysEM\\v242\\Win64"
"""
import json
import os
import sys

from ansys.aedt.core import Hfss

ROOT = r"C:\Users\koste\HFSS"
PROJ = os.path.join(ROOT, "Faraday_PS_Ka34.aedt")
DESIGN = "Faraday_Ka34"
OUT = os.path.join(ROOT, "results_faraday_ka")
os.makedirs(OUT, exist_ok=True)

# --- параметры (мм, ГГц, Гс, Э) ---
P = dict(
    s=1.45,        # сторона квадратного стержня; ε15: fc(TE10)=26,7 ГГц, fc(TE11)=37,8 ГГц
    Lf=25.0,       # длина ферритового участка
    Lb=2.0,        # буфер (изотропный диэлектрик ε=eps_f) под порты с каждой стороны
    eps_f=15.0,    # Li-феррит
    tgd_f=3e-4,
    M4pi=2200.0,   # 4πMr, Гс (остаточная намагниченность)
    dH=20.0,       # эффективная ширина линии, Э
    gL=2.0,        # фактор Ланде
    Hin=1.0,       # внутреннее поле, Э (остаточное состояние)
    f0=34.0, f1=32.0, f2=36.0, nf=81,
)
P.update(json.loads(os.environ.get("FPS_SET", "{}")))
OE_TO_AM = 1000.0 / (4 * 3.141592653589793)   # 1 Э = 79,577 А/м


def connect(new=False):
    return Hfss(project=PROJ, design=DESIGN, version="2024.2", non_graphical=False,
                new_desktop=new, solution_type="Modal", close_on_exit=False, remove_lock=True)


def ferrite_props(m4pi):
    return ["NAME:LiFerrite", "CoordinateSystemType:=", "Cartesian", "BulkOrSurfaceType:=", 1,
            ["NAME:PhysicsTypes", "set:=", ["Electromagnetic"]],
            "permittivity:=", str(P["eps_f"]), "dielectric_loss_tangent:=", str(P["tgd_f"]),
            "permeability:=", "1",
            "saturation_mag:=", "%ggauss" % m4pi, "lande_g_factor:=", str(P["gL"]),
            "delta_H:=", "%gOe" % P["dH"]]


def set_bias(hfss, sign):
    """Однородное внутреннее поле Hin (Э → А/м, число БЕЗ единиц: с «A_per_meter» HFSS пишет
    «unexpected unit type» и поле не действует). Направление по умолчанию +z; XAngle = 180° поворачивает
    систему координат тензора вокруг x и даёт −z (m < 0). Переменные в углах HFSS не принимает."""
    if any(b.name == "MagBias" for b in hfss.boundaries):
        hfss.oboundary.DeleteBoundaries(["MagBias"])
    hfss.oboundary.AssignMagneticBias(["NAME:MagBias", "IsUniformBias:=", True,
                                       "Bias:=", "%g" % (P["Hin"] * OE_TO_AM),
                                       "XAngle:=", "0deg" if sign >= 0 else "180deg", "YAngle:=", "0deg",
                                       "ZAngle:=", "0deg", "Objects:=", ["ferrite"]])


def build():
    hfss = connect(new=os.environ.get("FPS_NEW") == "1")
    hfss.modeler.model_units = "mm"
    md = hfss.modeler
    if md.object_names:
        md.delete(md.object_names)
    for bn in list(hfss.boundaries):
        hfss.oboundary.DeleteBoundaries([bn.name])
    for sn in hfss.setup_names:
        hfss.delete_setup(sn)
    for k in ("s", "Lf", "Lb"):
        hfss[k] = "%gmm" % P[k]
    # материалы
    dm = hfss.odefinition_manager
    if hfss.materials.exists_material("LiFerrite"):
        dm.EditMaterial("LiFerrite", ferrite_props(P["M4pi"]))
    else:
        dm.AddMaterial(ferrite_props(P["M4pi"]))
    if not hfss.materials.exists_material("buf15"):
        b = hfss.materials.add_material("buf15")
        b.permittivity = P["eps_f"]
        b.dielectric_loss_tangent = P["tgd_f"]
    # геометрия: буфер — феррит — буфер вдоль z; снаружи PEC (фон HFSS)
    b1 = md.create_box(["-s/2", "-s/2", "0mm"], ["s", "s", "Lb"], name="buf1", material="buf15")
    fr = md.create_box(["-s/2", "-s/2", "Lb"], ["s", "s", "Lf"], name="ferrite", material="LiFerrite")
    b2 = md.create_box(["-s/2", "-s/2", "Lb+Lf"], ["s", "s", "Lb"], name="buf2", material="buf15")
    fr.color = (160, 80, 40)
    # порты: 2 моды (TE10 x, TE01 y) с линиями интегрирования — фиксируем поляризацию
    hs = P["s"] / 2
    for name, obj, zf in (("P1", b1, 0.0), ("P2", b2, 2 * P["Lb"] + P["Lf"])):
        face = [f.id for f in obj.faces if abs(f.center[2] - zf) < 1e-6][0]
        z = "%gmm" % zf
        lines = (([-hs, 0], [hs, 0]), ([0, -hs], [0, hs]))     # мода 1: E ∥ x, мода 2: E ∥ y
        modes = {}
        for i, (st, en) in enumerate(lines, 1):
            line = {"Start": ["%gmm" % st[0], "%gmm" % st[1], z], "End": ["%gmm" % en[0], "%gmm" % en[1], z]}
            modes["Mode%d" % i] = {"ModeNum": i, "UseIntLine": True, "IntLine": line,
                                   "AlignmentGroup": 1, "CharImp": "Zpi"}
        props = {"Faces": [face], "NumModes": 2, "UseLineModeAlignment": True, "DoDeembed": False,
                 "RenormalizeAllTerminals": False, "Modes": modes, "ShowReporterFilter": False,
                 "ReporterFilter": [True, True], "UseAnalyticAlignment": False}
        hfss._create_boundary(name, props, "Wave Port")
    # подмагничивание: однородное внутреннее поле, направление по углам (ang вокруг x)
    set_bias(hfss, 1.0)
    # решатель
    st = hfss.create_setup("Setup1")
    st.props["Frequency"] = "%gGHz" % P["f0"]
    st.props["MaximumPasses"] = 12
    st.props["MaxDeltaS"] = 0.01
    st.props["MinimumConvergedPasses"] = 2
    st.update()
    hfss.create_linear_count_sweep("Setup1", "GHz", P["f1"], P["f2"], P["nf"], name="Sweep",
                                   sweep_type="Interpolating", save_fields=False)
    hfss.save_project()
    json.dump(P, open(os.path.join(OUT, "params.json"), "w"), indent=1)
    print("Построено:", PROJ)
    return hfss


def extract(hfss, m, mlev, exprs):
    sw = [n for n in hfss.existing_analysis_sweeps if n.startswith("Setup1 : Sweep")][0]
    sd = hfss.post.get_solution_data(exprs, setup_sweep_name=sw)
    out = {"m": m, "M4pi": mlev * (1 if m >= 0 else -1), "f": [float(x) for x in sd.primary_sweep_values]}
    for e in exprs:
        _, re_ = sd.get_expression_data(e, "real")
        _, im_ = sd.get_expression_data(e, "imag")
        out[e] = [[float(x), float(y)] for x, y in zip(re_, im_)]
    tag = ("m%+.2f" % m).replace("+", "p").replace("-", "n")
    json.dump(out, open(os.path.join(OUT, tag + ".json"), "w"))
    return out


def run(levels):
    hfss = connect(new=False)
    dm = hfss.odefinition_manager
    exprs = ["S(P%d:%d,P%d:%d)" % (a, i, b, j) for a in (1, 2) for i in (1, 2) for b in (1, 2) for j in (1, 2)]
    for m in levels:
        mlev = max(abs(m), 1e-2) * P["M4pi"]
        dm.EditMaterial("LiFerrite", ferrite_props(mlev))
        set_bias(hfss, m)
        hfss.save_project()
        ok = hfss.analyze_setup("Setup1", cores=8, tasks=1, use_auto_settings=False)  # без MPI-распределения частот
        extract(hfss, m, mlev, exprs)
        print("m = %+.2f: готово (%s)" % (m, ok), flush=True)
    hfss.save_project()


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "build"
    if cmd == "build":
        build()
    elif cmd == "extract":      # забрать уже решённое состояние m без пересчёта
        m = float(sys.argv[2]); h = connect(new=False)
        extract(h, m, max(abs(m), 1e-2) * P["M4pi"],
                ["S(P%d:%d,P%d:%d)" % (a, i, b, j) for a in (1, 2) for i in (1, 2) for b in (1, 2) for j in (1, 2)])
    elif cmd == "run":
        run([float(x) for x in sys.argv[2].split(",")])

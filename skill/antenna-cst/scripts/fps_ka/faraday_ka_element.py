# -*- coding: utf-8 -*-
"""Элемент проходной ФАР Ka по статье (от входа фазовращателя до апертуры) и приёмный ВДИ.
Тракт (ось z): порт P1 (2 моды, буфер ε15) → ферритовый фазовращатель Lf (подмагничивание ±z, m) → зазор ε15 →
КФПП: феррит Lp с поперечным полем Hx (λ/4-пластина, круговая → линейная по диагонали) → буфер ε15 →
ступенчатый переход: круглый волновод ε10 Ø D_st длиной λg/4 → круглый волновод ε10 Ø D_r с поглощающей
пластиной (хром на кварце, ⊥ E) → выход из корпуса (PEC-фланец) в воздух: апертурный ВДИ — стержень ε10 Ø D_r
с конусом; воздушный объём с границей излучения, дальняя зона «FF».
Приёмный ВДИ (rx): тот же тракт без феррита — порт в квадратном ε15 → переход → волновод → стержень.
  faraday_ka_element.py build [rx]            — построить дизайн Element_Ka34 (или RxVDI_Ka34)
  faraday_ka_element.py run 1,0,-1 [rx]       — состояния m (для rx — один расчёт), результаты → results_faraday_ka/element/
"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, r"C:\Users\koste\HFSS\scripts")
import faraday_ka_build as F
import faraday_ka_polarizer as PZ
from ansys.aedt.core import Hfss

OUT = os.path.join(F.ROOT, "results_faraday_ka", "element")
os.makedirs(OUT, exist_ok=True)
P = F.P
E = dict(Lp=float(json.load(open(os.path.join(PZ.OUT, "scan.json")))["Lp90"]) if os.path.exists(
             os.path.join(PZ.OUT, "scan.json")) else 4.0,
         gap=1.0, Lb2=1.0,                 # зазор ФВ–КФПП и буфер после КФПП, мм
         eps_r=10.0, tgd_r=5e-4,           # керамика излучателей и вставок
         D_nk=1.64, L_nk=1.0,              # шейка: круг ε15 той же площади, что квадрат (форма моды)
         D_st=2.18, L_st=1.05,             # λ/4-ступень (Z ≈ 180 Ом между 157 Ом квадрата ε15 и 207 Ом круга Ø2 ε10)
         D_r=2.0, L_wg=6.0,                # круглый волновод ε10 в корпусе
         L_abs=3.0, R_abs=200.0,           # поглощающая пластина: длина, Ом/кв
         L_cyl=2.0, L_cone=18.0, D_tip=0.6,  # апертурный стержень: цилиндр + конус 2 λ0
         R_air=12.0, z_air=4.0,            # воздушный объём: полуширина, запас за концом стержня
         flare_L=0.0, flare_D=3.5, flare_D0=2.0,   # раскрытие металла у фланца: длина, диаметр на выходе и в начале
         rod_D=2.0,                        # диаметр стержня снаружи корпуса (может отличаться от D_r)
         housing_D=0.0, air_back=3.0,      # конечный корпус: PEC-цилиндр Ø housing_D, воздух позади фланца; 0 — фланец бесконечный
         sheet_dir="d2")                   # плоскость пластины содержит z и диагональ, ортогональную E выхода
import glob as _glob
_chk = sorted(_glob.glob(os.path.join(PZ.OUT, "check_Lp*_cp.json")))
if _chk:                                        # пластина ⊥ E выхода КФПП: содержит ДРУГУЮ диагональ
    E["sheet_dir"] = "d1" if json.load(open(_chk[-1]))["main_axis"] == "d2" else "d2"
E.update(json.loads(os.environ.get("FPS_EL", "{}")))
DES = {False: "Element_Ka34", True: "RxVDI_Ka34"}


def connect(rx):
    return Hfss(project=F.PROJ, design=DES[rx], version="2024.2", non_graphical=False, new_desktop=False,
                solution_type="Modal", close_on_exit=False, remove_lock=True)


def build(rx=False):
    h = connect(rx)
    h.modeler.model_units = "mm"
    md = h.modeler
    names = []                                     # всё, включая Unclassified после неудачных булевых операций
    for g in ("Solids", "Sheets", "Lines", "Unclassified", "Non Model"):
        try:
            names += list(md.oeditor.GetObjectsInGroup(g))
        except Exception:
            pass
    if names:
        md.oeditor.Delete(["NAME:Selections", "Selections:=", ",".join(sorted(set(names)))])
    md.refresh_all_ids()
    for b in list(h.boundaries):
        h.oboundary.DeleteBoundaries([b.name])
    for sn in h.setup_names:
        h.delete_setup(sn)
    for nm, pr in (("LiFerrite", F.ferrite_props(P["M4pi"])), ("LiFerriteSat", PZ.sat_props())):
        PZ.ensure_mat(h, nm, pr)
    for nm, eps, tg in (("buf15", P["eps_f"], P["tgd_f"]), ("cer10", E["eps_r"], E["tgd_r"])):
        if not h.materials.exists_material(nm):
            m = h.materials.add_material(nm); m.permittivity = eps; m.dielectric_loss_tangent = tg
    s, hs, Lb = P["s"], P["s"] / 2, P["Lb"]
    z = 0.0
    port_round = rx and E.get("port_round", 0)       # тест запуска: порт прямо на круглом волноводе ε10
    if not port_round:
        b1 = md.create_box([-hs, -hs, z], [s, s, Lb], name="buf1", material="buf15"); z += Lb
    if not rx:
        md.create_box([-hs, -hs, z], [s, s, P["Lf"]], name="ferrite", material="LiFerrite"); z += P["Lf"]
        md.create_box([-hs, -hs, z], [s, s, E["gap"]], name="gap", material="buf15"); z += E["gap"]
        md.create_box([-hs, -hs, z], [s, s, E["Lp"]], name="pol", material="LiFerriteSat"); z += E["Lp"]
        md["pol"].material_name = "LiFerriteSat"; md["ferrite"].material_name = "LiFerrite"
        assert md["pol"].material_name.lower() == "liferritesat" and md["ferrite"].material_name.lower() == "liferrite"
        md.create_box([-hs, -hs, z], [s, s, E["Lb2"]], name="buf2", material="buf15"); z += E["Lb2"]
    if not port_round:
        if E.get("L_nk", 0) > 0:          # шейка: круг ε15 (форма моды), затем ступень ε10
            md.create_cylinder("Z", [0, 0, z], E["D_nk"] / 2, E["L_nk"], name="neck", material="buf15"); z += E["L_nk"]
        if E["L_st"] > 0:
            md.create_cylinder("Z", [0, 0, z], E["D_st"] / 2, E["L_st"], name="step", material="cer10"); z += E["L_st"]
    z_wg = z
    Lwg = E["L_wg"] - E["flare_L"]
    md.create_cylinder("Z", [0, 0, z], E["D_r"] / 2, Lwg, name="wg", material="cer10"); z += Lwg
    z_f = z + E["flare_L"]                                     # плоскость фланца корпуса
    md.create_cylinder("Z", [0, 0, z], E["rod_D"] / 2, E["L_cyl"] + E["flare_L"], name="rod", material="cer10")
    z += E["L_cyl"] + E["flare_L"]
    md.create_cone("Z", [0, 0, z], E["rod_D"] / 2, E["D_tip"] / 2, E["L_cone"], name="cone", material="cer10")
    z_end = z + E["L_cone"]
    md.unite(["rod", "cone"])
    R = E["R_air"]
    z_a0 = z_f - E["air_back"] if E["housing_D"] > 0 else z_f
    air = md.create_box([-R, -R, z_a0], [2 * R, 2 * R, z_end - z_a0 + E["z_air"]], name="air", material="vacuum")
    if E["flare_L"] > 0:                                       # раскрытие: отдельное тело воздуха вокруг стержня в металле
        fl = md.create_cone("Z", [0, 0, z_f - E["flare_L"]], E["flare_D0"] / 2, E["flare_D"] / 2, E["flare_L"],
                            name="flare", material="vacuum")
        md.subtract(fl, ["rod"], keep_originals=True)
    if E["housing_D"] > 0:                                     # корпус: PEC-цилиндр вокруг волновода, торец = фланец
        hz = md.create_cylinder("Z", [0, 0, z_a0], E["housing_D"] / 2, E["air_back"], name="housing", material="pec")
        md.subtract(hz, ["wg"] + (["flare"] if E["flare_L"] > 0 else []), keep_originals=True)
        md.subtract(air, ["housing", "wg"], keep_originals=True)    # воздух без корпуса и без волновода в нём
    md.subtract(air, ["rod"], keep_originals=True)
    md.refresh_all_ids(); air = md["air"]                                   # после булевых операций — свежие грани
    z_top = z_end + E["z_air"]                                              # наружные грани коробки, кроме фланца
    rad = [f.id for f in air.faces if abs(abs(f.center[0]) - R) < 1e-3 or abs(abs(f.center[1]) - R) < 1e-3
           or abs(f.center[2] - z_top) < 1e-3 or (E["housing_D"] > 0 and abs(f.center[2] - z_a0) < 1e-3
                                                  and abs(f.center[0]) + abs(f.center[1]) > 1e-3)]
    assert len(rad) >= 5, rad
    rb = h.assign_radiation_boundary_to_faces(rad, name="Rad")
    assert rb and any(b.name == "Rad" for b in h.boundaries), "граница излучения не назначена"
    print("Rad: %d граней" % len(rad))
    # порт: 2 моды в квадратном буфере (или на круглом волноводе при port_round)
    pobj, pr = (md["wg"], E["D_r"] / 2) if port_round else (b1, hs)
    face = [f.id for f in pobj.faces if abs(f.center[2]) < 1e-6][0]
    modes = {}
    for i, (st, en) in enumerate((([-pr, 0], [pr, 0]), ([0, -pr], [0, pr])), 1):
        modes["Mode%d" % i] = {"ModeNum": i, "UseIntLine": True,
                               "IntLine": {"Start": ["%gmm" % st[0], "%gmm" % st[1], "0mm"],
                                           "End": ["%gmm" % en[0], "%gmm" % en[1], "0mm"]},
                               "AlignmentGroup": 1, "CharImp": "Zpi"}
    h._create_boundary("P1", {"Faces": [face], "NumModes": 2, "UseLineModeAlignment": True, "DoDeembed": False,
                              "RenormalizeAllTerminals": False, "Modes": modes, "ShowReporterFilter": False,
                              "ReporterFilter": [True, True], "UseAnalyticAlignment": False}, "Wave Port")
    if not rx:
        F.set_bias(h, 1.0)
        h.oboundary.AssignMagneticBias(["NAME:MagBiasX", "IsUniformBias:=", True,
                                        "Bias:=", "%g" % (PZ.Q["Hx"] * F.OE_TO_AM), "XAngle:=", "0deg",
                                        "YAngle:=", "90deg", "ZAngle:=", "0deg", "Objects:=", ["pol"]])
        # поглощающая пластина в круглом волноводе: плоскость содержит z и диагональ d (⊥ E выхода)
        d = np.array([1, -1]) / np.sqrt(2) if E["sheet_dir"] == "d2" else np.array([1, 1]) / np.sqrt(2)
        r = E["D_r"] / 2 * 0.98
        z1 = z_wg + (E["L_wg"] - E["L_abs"]) / 2
        pts = [[-r * d[0], -r * d[1], z1], [r * d[0], r * d[1], z1], [r * d[0], r * d[1], z1 + E["L_abs"]],
               [-r * d[0], -r * d[1], z1 + E["L_abs"]], [-r * d[0], -r * d[1], z1]]
        sh = md.create_polyline(pts, close_surface=True, cover_surface=True, name="absorber")
        h.assign_impedance_to_sheet(sh.name, name="AbsSheet", resistance=E["R_abs"], reactance=0)
    h.insert_infinite_sphere(definition="Theta-Phi", theta_start=-180, theta_stop=180, theta_step=2, phi_start=0,
                             phi_stop=135, phi_step=45, name="FF")
    st = h.create_setup("Setup1")
    st.props["Frequency"] = "%gGHz" % P["f0"]; st.props["MaximumPasses"] = 14; st.props["MaxDeltaS"] = 0.01
    st.props["MinimumConvergedPasses"] = 2; st.update()
    h.create_linear_count_sweep("Setup1", "GHz", P["f1"], P["f2"], P["nf"], name="Sweep", sweep_type="Interpolating",
                                save_fields=False)
    h.create_linear_count_sweep("Setup1", "GHz", P["f1"], P["f2"], 3, name="FF", sweep_type="Discrete",
                                save_fields=True)
    h.save_project()
    json.dump(dict(E, z_f=z_f, z_end=z_end), open(os.path.join(OUT, "params_%s.json" % DES[rx]), "w"), indent=1)
    print("Построено:", DES[rx], "фланец z = %.2f мм, конец стержня z = %.2f мм" % (z_f, z_end))
    return h


def farfield(h, tag):
    """Дальняя зона при круговой волне на входе (моды 1 и 2 с фазами 0 и −90°): rEX, rEY, GainTotal."""
    # напрямую через API: PyAEDT edit_sources включает в список источников и MagBias и падает
    h.osolution.EditSources([["IncludePortPostProcessing:=", True, "SpecifySystemPower:=", False],
                             ["Name:=", "P1:1", "Magnitude:=", "1W", "Phase:=", "0deg"],
                             ["Name:=", "P1:2", "Magnitude:=", "1W", "Phase:=", "-90deg"]])
    res = {}
    ffsw = [n for n in h.existing_analysis_sweeps if n.startswith("Setup1 : FF")][0]
    for fr in (P["f1"], P["f0"], P["f2"]):
        for phi in (0, 45, 90, 135):
            sd = h.post.get_solution_data(["rEX", "rEY", "GainTotal"], setup_sweep_name=ffsw,
                                          domain="FF", report_category="Far Fields", primary_sweep_variable="Theta",
                                          variations={"Freq": ["%gGHz" % fr], "Phi": ["%ddeg" % phi], "Theta": ["All"]})
            if sd is False or sd is None:
                msgs = h.odesktop.GetMessages(h.project_name, h.design_name, 0)[-2:]
                raise RuntimeError("far field %g GHz phi %d: %s" % (fr, phi, [m[:200] for m in msgs]))
            th = [float(x) for x in sd.primary_sweep_values]
            rec = {"theta": th}
            for e in ("rEX", "rEY"):
                _, re_ = sd.get_expression_data(e, "real"); _, im_ = sd.get_expression_data(e, "imag")
                rec[e] = [[float(a), float(b)] for a, b in zip(re_, im_)]
            _, g = sd.get_expression_data("GainTotal", "real")
            rec["GainTotal"] = [float(x) for x in g]
            res["%g_%d" % (fr, phi)] = rec
    json.dump(res, open(os.path.join(OUT, tag + "_ff.json"), "w"))
    return res


def run(levels, rx=False):
    h = connect(rx)
    dm = h.odefinition_manager
    exprs = ["S(P1:%d,P1:%d)" % (i, j) for i in (1, 2) for j in (1, 2)]
    F.OUT = OUT
    for m in (levels if not rx else [None]):
        tag = "rx" if rx else ("m%+.2f" % m).replace("+", "p").replace("-", "n")
        if not rx:
            dm.EditMaterial("LiFerrite", F.ferrite_props(max(abs(m), 1e-2) * P["M4pi"]))
            F.set_bias(h, m)
        h.save_project()
        ok = h.analyze_setup("Setup1", cores=8, tasks=1, use_auto_settings=False)
        if not ok:
            for msg in h.odesktop.GetMessages(h.project_name, h.design_name, 0)[-4:]:
                print("MSG:", msg[:300], flush=True)
            raise RuntimeError("решение не удалось")
        sw = [n for n in h.existing_analysis_sweeps if n.startswith("Setup1 : Sweep")][0]
        sd = h.post.get_solution_data(exprs, setup_sweep_name=sw)
        out = {"m": m, "f": [float(x) for x in sd.primary_sweep_values]}
        for e in exprs:
            _, re_ = sd.get_expression_data(e, "real"); _, im_ = sd.get_expression_data(e, "imag")
            out[e] = [[float(x), float(y)] for x, y in zip(re_, im_)]
        json.dump(out, open(os.path.join(OUT, tag + "_s.json"), "w"))
        farfield(h, tag)
        print("%s: готово (%s)" % (tag, ok), flush=True)
    h.save_project()


if __name__ == "__main__":
    rx = "rx" in sys.argv[2:] or (len(sys.argv) > 2 and sys.argv[2] == "rx")
    if sys.argv[1] == "build":
        build(rx)
    elif sys.argv[1] == "ff":            # дальняя зона уже решённого состояния: ff <tag> [rx]
        farfield(connect(rx), sys.argv[2]); print("ff", sys.argv[2], "готово")
    else:
        run([float(x) for x in sys.argv[2].split(",")] if not rx or sys.argv[2] != "rx" else [], rx)

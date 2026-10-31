# -*- coding: utf-8 -*-
"""Элемент проходной ФАР целиком в бесконечной решётке: ячейка Флоке a×a (a = 0,55 λ0 = 4,85 мм), порты Флоке
с обеих сторон (2 моды каждый). Вдоль z: порт F1 (сторона облучателя) → воздух → приёмный ВДИ (конус, воротник) →
корпус: круглый волновод ε10 → ступень → шейка → буфер ε15 → фазовращатель (±z, m) → зазор → КФПП (+x) → буфер →
шейка → ступень → круглый волновод с поглощающей пластиной → апертурный ВДИ → воздух → порт F2.
Дизайн Cell_Ka34 в Faraday_PS_Ka34.aedt. Результаты: results_faraday_ka/cell/m*.json (S 4×4 между портами Флоке).
  faraday_ka_cell.py build
  faraday_ka_cell.py run 1,0.5,0,-0.5,-1
Параметры из faraday_ka_element.E (переопределение FPS_EL), плюс FPS_CELL='{"a":4.85,"D_h":4.8,"L_air":5}'."""
import json
import os
import sys

sys.path.insert(0, r"C:\Users\koste\HFSS\scripts")
import faraday_ka_build as F
import faraday_ka_element as EL
import faraday_ka_polarizer as PZ
from ansys.aedt.core import Hfss

DES = "Cell_Ka34"
OUT = os.path.join(F.ROOT, "results_faraday_ka", "cell")
os.makedirs(OUT, exist_ok=True)
P, E = F.P, EL.E
CL = dict(a=4.85, D_h=4.8, L_air=5.0)
CL.update(json.loads(os.environ.get("FPS_CELL", "{}")))
EXPRS = ["S(F%d:%d,F%d:%d)" % (a, i, b, j) for a in (1, 2) for i in (1, 2) for b in (1, 2) for j in (1, 2)]


def connect():
    return Hfss(project=F.PROJ, design=DES, version="2024.2", non_graphical=False, new_desktop=False,
                solution_type="Modal", close_on_exit=False, remove_lock=True)


def clear(h):
    md = h.modeler
    names = []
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


def build():
    h = connect()
    h.modeler.model_units = "mm"
    md = h.modeler
    clear(h)
    for nm, pr in (("LiFerrite", F.ferrite_props(P["M4pi"])), ("LiFerriteSat", PZ.sat_props())):
        PZ.ensure_mat(h, nm, pr)
    ins_eps, ins_L = E.get("ins_eps", 7.0), E.get("ins_L", 0.0)      # согласующая вставка в стержне за воротником
    ins_mat = "cer%g" % ins_eps
    for nm, eps, tg in (("buf15", P["eps_f"], P["tgd_f"]), ("cer10", E["eps_r"], E["tgd_r"]), (ins_mat, ins_eps, 5e-4)):
        m = h.materials[nm] if h.materials.exists_material(nm) else h.materials.add_material(nm)
        m.permittivity = eps; m.dielectric_loss_tangent = tg          # обновлять всегда (варианты ε)
    s, hs, Lb = P["s"], P["s"] / 2, P["Lb"]
    rD, Lc, Lk, Dt, Dr = E["rod_D"], E["L_cyl"], E["L_cone"], E["D_tip"], E["D_r"]
    inner = []                                   # тела внутри корпуса (вычитаются из корпуса)
    CYL = {}

    def cyl(z0, D, L, nm, mat):
        CYL[nm] = (z0, D, L)
        return md.create_cylinder("Z", [0, 0, z0], D / 2, L, name=nm, material=mat)
    box = lambda z0, L, nm, mat: md.create_box([-hs, -hs, z0], [s, s, L], name=nm, material=mat)
    # --- приёмный ВДИ: остриё в z = 0
    z = 0.0
    md.create_cone("Z", [0, 0, z], Dt / 2, rD / 2, Lk, name="rx_cone", material="cer10"); z += Lk
    if ins_L > 0:
        cyl(z, rD, ins_L, "rx_ins", ins_mat); z += ins_L
    cyl(z, rD, Lc, "rx_collar", "cer10"); z += Lc
    md.unite(["rx_cone", "rx_collar"] if ins_L <= 0 else ["rx_cone"])     # вставка остаётся отдельным телом
    rx_parts = ["rx_cone", "rx_collar", "rx_ins"] if ins_L > 0 else ["rx_cone"]
    z_h0 = z                                      # фланец приёмной стороны
    fl_D, fl_L = E.get("fl_D", 0.0), E.get("fl_L", 0.0)          # λ/4-ступень волновода у фланца (0 — нет)
    if fl_L > 0:
        inner.append(cyl(z, fl_D, fl_L, "rx_fl", "cer10")); z += fl_L
    inner.append(cyl(z, Dr, E["L_wg"] - fl_L, "rx_wg", "cer10")); z += E["L_wg"] - fl_L
    inner.append(cyl(z, E["D_st"], E["L_st"], "rx_step", "cer10")); z += E["L_st"]
    inner.append(cyl(z, E["D_nk"], E["L_nk"], "rx_neck", "buf15")); z += E["L_nk"]
    inner.append(box(z, Lb, "buf1", "buf15")); z += Lb
    inner.append(box(z, P["Lf"], "ferrite", "LiFerrite")); z += P["Lf"]
    inner.append(box(z, E["gap"], "gap", "buf15")); z += E["gap"]
    inner.append(box(z, E["Lp"], "pol", "LiFerriteSat")); z += E["Lp"]
    inner.append(box(z, E["Lb2"], "buf2", "buf15")); z += E["Lb2"]
    md["ferrite"].material_name = "LiFerrite"; md["pol"].material_name = "LiFerriteSat"
    assert md["pol"].material_name.lower() == "liferritesat" and md["ferrite"].material_name.lower() == "liferrite"
    inner.append(cyl(z, E["D_nk"], E["L_nk"], "tx_neck", "buf15")); z += E["L_nk"]
    inner.append(cyl(z, E["D_st"], E["L_st"], "tx_step", "cer10")); z += E["L_st"]
    z_wg = z
    inner.append(cyl(z, Dr, E["L_wg"] - fl_L, "tx_wg", "cer10")); z += E["L_wg"] - fl_L
    if fl_L > 0:
        inner.append(cyl(z, fl_D, fl_L, "tx_fl", "cer10")); z += fl_L
    z_h1 = z                                      # фланец апертурной стороны
    cyl(z, rD, Lc, "tx_collar", "cer10"); z += Lc
    if ins_L > 0:
        cyl(z, rD, ins_L, "tx_ins", ins_mat); z += ins_L
    md.create_cone("Z", [0, 0, z], rD / 2, Dt / 2, Lk, name="tx_cone", material="cer10"); z += Lk
    if ins_L <= 0:
        md.unite(["tx_collar", "tx_cone"])
    tx_parts = ["tx_collar", "tx_cone", "tx_ins"] if ins_L > 0 else ["tx_collar"]
    z_tip = z
    # --- корпус: PEC-цилиндр между фланцами без внутренних тел
    # корпус заполняет всё сечение ячейки (элементы сидят в сплошной металлической плите решётки);
    # цилиндр Ø D_h оставлял бы воздушные щели между соседями — паразитный щелевой волновод с резонансами
    a_ = CL["a"]
    hz = md.create_box([-a_ / 2, -a_ / 2, z_h0], [a_, a_, z_h1 - z_h0], name="housing", material="pec")
    gap_c = E.get("gap_c", 0.0)               # воздушный зазор между круглыми деталями и стенкой канала (на сторону)
    rings = []
    if gap_c > 0:
        for nm, (z0_, D_, L_) in CYL.items():
            if nm in [o.name for o in inner]:
                rg = md.create_cylinder("Z", [0, 0, z0_], D_ / 2 + gap_c, L_, name=nm + "_gap", material="vacuum")
                md.subtract(rg, [nm], keep_originals=True)
                rings.append(rg.name)
    md.subtract(hz, [o.name for o in inner] + rings, keep_originals=True)
    if gap_c > 0 and E.get("met", 0):
        # технологичный вариант: боковая поверхность керамики металлизирована (вжигание серебра) — стенку волновода
        # образует металлизация, зазор посадки остаётся снаружи (узкая коаксиальная щель, открытая к фланцу)
        md.refresh_all_ids()
        fids = [f.id for nm in CYL if nm + "_gap" in rings for f in md[nm].faces if not f.is_planar]
        h.oboundary.AssignPerfectE(["NAME:PerfE_met", "Faces:=", fids, "InfGroundPlane:=", False])
    # --- поглощающая пластина в выходном круглом волноводе
    import numpy as np
    d = np.array([1, -1]) / np.sqrt(2) if E["sheet_dir"] == "d2" else np.array([1, 1]) / np.sqrt(2)
    r = Dr / 2 * 0.98
    z1 = z_wg + (E["L_wg"] - fl_L - E["L_abs"]) / 2
    pts = [[-r * d[0], -r * d[1], z1], [r * d[0], r * d[1], z1], [r * d[0], r * d[1], z1 + E["L_abs"]],
           [-r * d[0], -r * d[1], z1 + E["L_abs"]], [-r * d[0], -r * d[1], z1]]
    if not E.get("no_abs", 0):
        sh = md.create_polyline(pts, close_surface=True, cover_surface=True, name="absorber")
        h.assign_impedance_to_sheet(sh.name, name="AbsSheet", resistance=E["R_abs"], reactance=0)
    # --- ячейка: воздух a×a от z = −L_air до z_tip + L_air без всех тел
    a = CL["a"]; za = -CL["L_air"]; zb = z_tip + CL["L_air"]
    # два отдельных воздушных объёма (корпус занимает всё сечение), у каждого свои периодические пары
    air1 = md.create_box([-a / 2, -a / 2, za], [a, a, z_h0 - za], name="air1", material="vacuum")
    md.subtract(air1, rx_parts, keep_originals=True)
    air2 = md.create_box([-a / 2, -a / 2, z_h1], [a, a, zb - z_h1], name="air2", material="vacuum")
    md.subtract(air2, tx_parts, keep_originals=True)
    md.refresh_all_ids(); air1 = md["air1"]; air2 = md["air2"]
    h.auto_assign_lattice_pairs("air1")
    h.auto_assign_lattice_pairs("air2")
    # углы сканирования — переменные дизайна (0° по умолчанию); пары решётки и порты Флоке берут их из пар
    h["scan_th"] = "0deg"; h["scan_ph"] = "0deg"
    for b in h.boundaries:
        if b.type == "Lattice Pair":
            b.props["PhaseDelay"] = "UseScanAngle"; b.props["Theta"] = "scan_th"; b.props["Phi"] = "scan_ph"
            b.update()
    f1 = [f.id for f in air1.faces if abs(f.center[2] - za) < 1e-6][0]
    f2 = [f.id for f in air2.faces if abs(f.center[2] - zb) < 1e-6][0]
    h.create_floquet_port(f1, [-a / 2, -a / 2, za], [a / 2, -a / 2, za], [-a / 2, a / 2, za], modes=2, name="F1",
                          renormalize=False, deembed_distance=0)
    h.create_floquet_port(f2, [-a / 2, -a / 2, zb], [a / 2, -a / 2, zb], [-a / 2, a / 2, zb], modes=2, name="F2",
                          renormalize=False, deembed_distance=0)
    # --- подмагничивание
    F.set_bias(h, 1.0)
    h.oboundary.AssignMagneticBias(["NAME:MagBiasX", "IsUniformBias:=", True, "Bias:=", "%g" % (PZ.Q["Hx"] * F.OE_TO_AM),
                                    "XAngle:=", "0deg", "YAngle:=", "90deg", "ZAngle:=", "0deg", "Objects:=", ["pol"]])
    st = h.create_setup("Setup1")
    st.props["Frequency"] = "%gGHz" % P["f0"]; st.props["MaximumPasses"] = 14; st.props["MaxDeltaS"] = 0.01
    st.props["MinimumConvergedPasses"] = 2; st.update()
    h.create_linear_count_sweep("Setup1", "GHz", P["f1"], P["f2"], 41, name="Sweep", sweep_type="Interpolating",
                                save_fields=False)
    h.save_project()
    json.dump(dict(E, **CL, z_h0=z_h0, z_h1=z_h1, z_tip=z_tip), open(os.path.join(OUT, "params_cell.json"), "w"), indent=1)
    print("Построено:", DES, "длина элемента %.1f мм, ячейка %g мм" % (z_tip, a))
    return h


def run(levels):
    h = connect()
    dm = h.odefinition_manager
    for m in levels:
        dm.EditMaterial("LiFerrite", F.ferrite_props(max(abs(m), 1e-2) * P["M4pi"]))
        F.set_bias(h, m)
        h.save_project()
        ok = h.analyze_setup("Setup1", cores=8, tasks=1, use_auto_settings=False)
        sweep = h.setups[0].sweeps[0]
        if not ok:                                   # интерполирующий свип не сошёлся — повтор дискретным
            print("m = %g: интерполяция не сошлась, повтор дискретным свипом" % m, flush=True)
            sweep.props["Type"] = "Discrete"; sweep.update()
            ok = h.analyze_setup("Setup1", cores=8, tasks=1, use_auto_settings=False)
            restore = True
        else:
            restore = False
        if not ok:
            for msg in h.odesktop.GetMessages(h.project_name, h.design_name, 0)[-4:]:
                print("MSG:", msg[:300], flush=True)
            raise RuntimeError("решение не удалось")
        sw = [n for n in h.existing_analysis_sweeps if n.startswith("Setup1 : Sweep")][0]
        sd = h.post.get_solution_data(EXPRS, setup_sweep_name=sw)
        out = {"m": m, "f": [float(x) for x in sd.primary_sweep_values]}
        for e in EXPRS:
            _, re_ = sd.get_expression_data(e, "real"); _, im_ = sd.get_expression_data(e, "imag")
            out[e] = [[float(x), float(y)] for x, y in zip(re_, im_)]
        tag = ("m%+.2f" % m).replace("+", "p").replace("-", "n")
        json.dump(out, open(os.path.join(OUT, tag + ".json"), "w"))
        if restore:
            sweep.props["Type"] = "Interpolating"; sweep.update()
        print("%s: готово" % tag, flush=True)
    h.save_project()


def scan(angles, m=1.0):
    """Сканирование луча: angles = [(θ, φ), ...] в градусах; состояние m. Результат: cell/scan_t<θ>_p<φ>_m<m>.json."""
    h = connect()
    h.odefinition_manager.EditMaterial("LiFerrite", F.ferrite_props(max(abs(m), 1e-2) * P["M4pi"]))
    F.set_bias(h, m)
    for th, ph in angles:
        h["scan_th"] = "%gdeg" % th; h["scan_ph"] = "%gdeg" % ph
        h.save_project()
        ok = h.analyze_setup("Setup1", cores=8, tasks=1, use_auto_settings=False)
        if not ok:
            sweep = h.setups[0].sweeps[0]
            sweep.props["Type"] = "Discrete"; sweep.update()
            ok = h.analyze_setup("Setup1", cores=8, tasks=1, use_auto_settings=False)
            sweep.props["Type"] = "Interpolating"; sweep.update()
        sw = [n for n in h.existing_analysis_sweeps if n.startswith("Setup1 : Sweep")][0]
        sd = h.post.get_solution_data(EXPRS, setup_sweep_name=sw)
        out = {"m": m, "theta": th, "phi": ph, "f": [float(x) for x in sd.primary_sweep_values]}
        for e in EXPRS:
            _, re_ = sd.get_expression_data(e, "real"); _, im_ = sd.get_expression_data(e, "imag")
            out[e] = [[float(x), float(y)] for x, y in zip(re_, im_)]
        json.dump(out, open(os.path.join(OUT, "scan_t%g_p%g_m%g.json" % (th, ph, m)), "w"))
        print("скан θ = %g°, φ = %g°: готово (%s)" % (th, ph, ok), flush=True)
    h["scan_th"] = "0deg"; h["scan_ph"] = "0deg"
    h.save_project()


if __name__ == "__main__":
    if sys.argv[1] == "build":
        build()
    elif sys.argv[1] == "scan":          # scan 30:0,30:90,45:45,60:0 [m]
        scan([tuple(float(v) for v in a.split(":")) for a in sys.argv[2].split(",")],
             float(sys.argv[3]) if len(sys.argv) > 3 else 1.0)
    else:
        run([float(x) for x in sys.argv[2].split(",")])

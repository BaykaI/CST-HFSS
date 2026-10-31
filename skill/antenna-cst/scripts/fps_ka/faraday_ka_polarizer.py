# -*- coding: utf-8 -*-
"""КФПП — квадрупольный ферритовый преобразователь поляризации на том же стержне s×s, в HFSS представлен
участком феррита длиной Lp с однородным поперечным подмагничиванием Hx (магниты NdFeB) — ферритовая
λ/4-пластина: моды E∥x и E∥y имеют разные постоянные распространения, при Δφ = 90° круговая волна → линейная
по диагонали сечения. Дизайн Polarizer_Ka34 в проекте Faraday_PS_Ka34.aedt.
  faraday_ka_polarizer.py scan        — участок Lp0, печать Δβ (°/мм) и требуемой Lp для 90° на f0
  faraday_ka_polarizer.py check <Lp>  — участок Lp, печать преобразования круговой волны в линейную по полосе
Результаты: results_faraday_ka/polarizer/*.json
"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, r"C:\Users\koste\HFSS\scripts")
import faraday_ka_build as F
from ansys.aedt.core import Hfss

DES = "Polarizer_Ka34"
OUT = os.path.join(F.ROOT, "results_faraday_ka", "polarizer")
os.makedirs(OUT, exist_ok=True)
P = F.P
Q = dict(Hx=2000.0, Ms4pi=2900.0, Lp0=6.0)          # поле магнитов, Э; 4πMs насыщенного феррита, Гс
EXPRS = ["S(P%d:%d,P%d:%d)" % (a, i, b, j) for a in (1, 2) for i in (1, 2) for b in (1, 2) for j in (1, 2)]


def connect():
    return Hfss(project=F.PROJ, design=DES, version="2024.2", non_graphical=False, new_desktop=False,
                solution_type="Modal", close_on_exit=False, remove_lock=True)


def sat_props():
    pr = F.ferrite_props(Q["Ms4pi"])
    pr[0] = "NAME:LiFerriteSat"
    return pr


def ensure_mat(h, name, props):
    """Материал через менеджер определений + обновление кэша PyAEDT (иначе create_box ставит vacuum)."""
    dm = h.odefinition_manager
    dm.EditMaterial(name, props) if h.materials.exists_material(name) else dm.AddMaterial(props)
    h.materials._load_from_project()


def build(Lp):
    h = connect()
    h.modeler.model_units = "mm"
    md = h.modeler
    if md.object_names:
        md.delete(md.object_names)
    for b in list(h.boundaries):
        h.oboundary.DeleteBoundaries([b.name])
    for sn in h.setup_names:
        h.delete_setup(sn)
    ensure_mat(h, "LiFerriteSat", sat_props())
    if not h.materials.exists_material("buf15"):
        b = h.materials.add_material("buf15"); b.permittivity = P["eps_f"]; b.dielectric_loss_tangent = P["tgd_f"]
    s, Lb = P["s"], P["Lb"]
    hs = s / 2
    b1 = md.create_box([-hs, -hs, 0], [s, s, Lb], name="buf1", material="buf15")
    md.create_box([-hs, -hs, Lb], [s, s, Lp], name="pol", material="LiFerriteSat")
    md["pol"].material_name = "LiFerriteSat"
    assert md["pol"].material_name.lower() == "liferritesat", md["pol"].material_name
    b2 = md.create_box([-hs, -hs, Lb + Lp], [s, s, Lb], name="buf2", material="buf15")
    for name, obj, zf in (("P1", b1, 0.0), ("P2", b2, 2 * Lb + Lp)):
        face = [f.id for f in obj.faces if abs(f.center[2] - zf) < 1e-6][0]
        z = "%gmm" % zf
        modes = {}
        for i, (st, en) in enumerate((([-hs, 0], [hs, 0]), ([0, -hs], [0, hs])), 1):
            modes["Mode%d" % i] = {"ModeNum": i, "UseIntLine": True,
                                   "IntLine": {"Start": ["%gmm" % st[0], "%gmm" % st[1], z],
                                               "End": ["%gmm" % en[0], "%gmm" % en[1], z]},
                                   "AlignmentGroup": 1, "CharImp": "Zpi"}
        h._create_boundary(name, {"Faces": [face], "NumModes": 2, "UseLineModeAlignment": True, "DoDeembed": False,
                                  "RenormalizeAllTerminals": False, "Modes": modes, "ShowReporterFilter": False,
                                  "ReporterFilter": [True, True], "UseAnalyticAlignment": False}, "Wave Port")
    # поперечное поле вдоль +x: повороты системы координат тензора (0, 90°, 0) переводят ось z в +x
    h.oboundary.AssignMagneticBias(["NAME:MagBiasX", "IsUniformBias:=", True, "Bias:=", "%g" % (Q["Hx"] * F.OE_TO_AM),
                                    "XAngle:=", "0deg", "YAngle:=", "90deg", "ZAngle:=", "0deg", "Objects:=", ["pol"]])
    st = h.create_setup("Setup1")
    st.props["Frequency"] = "%gGHz" % P["f0"]; st.props["MaximumPasses"] = 12; st.props["MaxDeltaS"] = 0.01
    st.props["MinimumConvergedPasses"] = 2; st.update()
    h.create_linear_count_sweep("Setup1", "GHz", P["f1"], P["f2"], P["nf"], name="Sweep", sweep_type="Interpolating",
                                save_fields=False)
    h.save_project()
    return h


def solve(h, tag):
    h.analyze_setup("Setup1", cores=8, tasks=1, use_auto_settings=False)
    F.OUT = OUT
    out = F.extract(h, 0.0, 0.0, EXPRS)
    os.replace(os.path.join(OUT, "mp0.00.json"), os.path.join(OUT, tag + ".json"))
    return out


def smat(d):
    f = np.array(d["f"]); S = np.zeros((len(f), 4, 4), complex)
    for a in (1, 2):
        for i in (1, 2):
            for b in (1, 2):
                for j in (1, 2):
                    v = np.array(d["S(P%d:%d,P%d:%d)" % (a, i, b, j)])
                    S[:, (a - 1) * 2 + i - 1, (b - 1) * 2 + j - 1] = v[:, 0] + 1j * v[:, 1]
    return f, S


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "scan":
        h = build(Q["Lp0"])
        d = solve(h, "scan_Lp%g" % Q["Lp0"])
        f, S = smat(d)
        i0 = int(np.argmin(abs(f - P["f0"])))
        dph = np.degrees(np.angle(S[:, 3, 1] / S[:, 2, 0]))          # arg S21yy − arg S21xx
        print("Lp0 = %g мм: Δφ(yy−xx) на %g ГГц = %.1f°, |S21xx| %.3f |S21yy| %.3f, |S11| %.3f/%.3f" % (
            Q["Lp0"], f[i0], dph[i0], abs(S[i0, 2, 0]), abs(S[i0, 3, 1]), abs(S[i0, 0, 0]), abs(S[i0, 1, 1])))
        dbeta = dph[i0] / Q["Lp0"]
        print("Δβ = %.2f °/мм → Lp(90°) = %.2f мм" % (dbeta, 90.0 / abs(dbeta)))
        json.dump(dict(Lp0=Q["Lp0"], dphi=dph[i0].item(), dbeta=dbeta.item(), Lp90=(90.0 / abs(dbeta)).item()),
                  open(os.path.join(OUT, "scan.json"), "w"), indent=1)
    elif cmd == "check":
        Lp = float(sys.argv[2])
        h = build(Lp)
        d = solve(h, "check_Lp%g" % Lp)
        f, S = smat(d)
        eR = np.array([1, -1j]) / np.sqrt(2)
        Eo = np.einsum("kij,j->ki", S[:, 2:, :2], eR)                     # выход при круговой волне на входе
        # линейная поляризация по диагоналям: d1 = (x+y)/√2, d2 = (x−y)/√2
        d1, d2 = np.array([1, 1]) / np.sqrt(2), np.array([1, -1]) / np.sqrt(2)
        a1, a2 = Eo @ d1, Eo @ d2
        xp = 20 * np.log10(np.minimum(abs(a1), abs(a2)) / np.maximum(abs(a1), abs(a2)))
        il = -20 * np.log10(np.sqrt(abs(a1) ** 2 + abs(a2) ** 2))
        gam = np.einsum("kij,j->ki", S[:, :2, :2], eR); rl = 20 * np.log10(np.linalg.norm(gam, axis=1))
        band = (f >= P["f1"]) & (f <= P["f2"])
        print("Lp = %g мм: ортогональная линейная составляющая (кросс-пол) макс %.1f дБ, на f0 %.1f дБ; "
              "потери макс %.2f дБ; |Γ| макс %.1f дБ" % (Lp, xp[band].max(), xp[int(np.argmin(abs(f - P["f0"])))],
                                                        il[band].max(), rl[band].max()))
        json.dump(dict(Lp=Lp, f=f.tolist(), xpol=xp.tolist(), il=il.tolist(), rl=rl.tolist(),
                       main_axis="d1" if abs(a1[40]) > abs(a2[40]) else "d2"),
                  open(os.path.join(OUT, "check_Lp%g_cp.json" % Lp), "w"))

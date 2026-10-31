# -*- coding: utf-8 -*-
"""Эталон: плоская волна через ферритовую пластину (ячейка Флоке), подмагничивание вдоль z (вдоль распространения).
Теория (Полдер): поворот θ = (k0·√ε/2)·(√(μ+κ) − √(μ−κ))·L.  Дизайн Faraday_PW в том же проекте.
  faraday_ka_planewave.py build          — построить
  faraday_ka_planewave.py run 1,1000,3000 — поля H (Э), печать поворота HFSS и по теории"""
import os
import sys

import numpy as np

sys.path.insert(0, r"C:\Users\koste\HFSS\scripts")
import faraday_ka_build as F
from ansys.aedt.core import Hfss

DES = "Faraday_PW"
Lf, La, a = 5.0, 1.0, 1.0      # толщина феррита, воздух с каждой стороны, сторона ячейки (мм)
F0 = 34.0


def connect(new):
    return Hfss(project=F.PROJ, design=DES, version="2024.2", non_graphical=False, new_desktop=new,
                solution_type="Modal", close_on_exit=False, remove_lock=True)


def theory(Hoe, m4pi=F.P["M4pi"], eps=F.P["eps_f"], f=F0 * 1e9, L=Lf * 1e-3):
    g = 2.8e6
    w0, wm = g * Hoe, g * m4pi
    mu = 1 + w0 * wm / (w0 ** 2 - f ** 2)
    ka = f * wm / (w0 ** 2 - f ** 2)
    k0 = 2 * np.pi * f / 3e8
    return np.degrees(k0 * np.sqrt(eps) / 2 * (np.sqrt(mu + ka) - np.sqrt(mu - ka)) * L), mu, ka


def build():
    h = connect(new=os.environ.get("FPS_NEW") == "1")
    h.modeler.model_units = "mm"
    md = h.modeler
    if md.object_names:
        md.delete(md.object_names)
    for b in list(h.boundaries):
        h.oboundary.DeleteBoundaries([b.name])
    for sn in h.setup_names:
        h.delete_setup(sn)
    dm = h.odefinition_manager
    if h.materials.exists_material("LiFerrite"):
        dm.EditMaterial("LiFerrite", F.ferrite_props(F.P["M4pi"]))
    else:
        dm.AddMaterial(F.ferrite_props(F.P["M4pi"]))
    z0 = 0.0
    air1 = md.create_box([-a / 2, -a / 2, z0], [a, a, La], name="air1", material="vacuum")
    fer = md.create_box([-a / 2, -a / 2, La], [a, a, Lf], name="ferrite", material="LiFerrite")
    air2 = md.create_box([-a / 2, -a / 2, La + Lf], [a, a, La], name="air2", material="vacuum")
    cell = md.unite([air1, fer, air2]) if False else None
    for o in ("air1", "ferrite", "air2"):
        h.auto_assign_lattice_pairs(o)
    ztop = 2 * La + Lf
    f1 = [f.id for f in md["air1"].faces if abs(f.center[2] - 0) < 1e-6][0]
    f2 = [f.id for f in md["air2"].faces if abs(f.center[2] - ztop) < 1e-6][0]
    h.create_floquet_port(f1, [-a / 2, -a / 2, 0], [a / 2, -a / 2, 0], [-a / 2, a / 2, 0], modes=2, name="F1",
                          renormalize=False, deembed_distance=La)
    h.create_floquet_port(f2, [-a / 2, -a / 2, ztop], [a / 2, -a / 2, ztop], [-a / 2, a / 2, ztop], modes=2,
                          name="F2", renormalize=False, deembed_distance=La)
    h.oboundary.AssignMagneticBias(["NAME:MagBias", "IsUniformBias:=", True, "Bias:=", "79.58",
                                    "XAngle:=", "0deg", "YAngle:=", "0deg", "ZAngle:=", "0deg",
                                    "Objects:=", ["ferrite"]])
    st = h.create_setup("Setup1")
    st.props["Frequency"] = "%gGHz" % F0
    st.props["MaximumPasses"] = 15
    st.props["MaxDeltaS"] = 0.005
    st.update()
    h.save_project()
    print("Построено:", DES)


def run(levels):
    h = connect(new=False)
    exprs = ["S(F%d:%d,F%d:%d)" % (a_, i, b_, j) for a_ in (1, 2) for i in (1, 2) for b_ in (1, 2) for j in (1, 2)]
    for Hoe in levels:
        if any(b.name == "MagBias" for b in h.boundaries):
            h.oboundary.DeleteBoundaries(["MagBias"])
        h.oboundary.AssignMagneticBias(["NAME:MagBias", "IsUniformBias:=", True, "Bias:=", "%g" % (Hoe * F.OE_TO_AM),
                                        "XAngle:=", "0deg", "YAngle:=", "0deg", "ZAngle:=", "0deg",
                                        "Objects:=", ["ferrite"]])
        h.save_project()
        ok = h.analyze_setup("Setup1", cores=8)
        sd = h.post.get_solution_data(exprs, setup_sweep_name="Setup1 : LastAdaptive")
        S = {}
        for e in exprs:
            _, re_ = sd.get_expression_data(e, "real")
            _, im_ = sd.get_expression_data(e, "imag")
            S[e] = complex(re_[0], im_[0])
        a11, a21 = S["S(F2:1,F1:1)"], S["S(F2:2,F1:1)"]
        a12, a22 = S["S(F2:1,F1:2)"], S["S(F2:2,F1:2)"]
        th = np.degrees(np.arctan2(abs(a21), abs(a11)))
        thT, mu, ka = theory(Hoe)
        print("H = %6.0f Э: HFSS |S21| xx %.3f yx %.3f xy %.3f yy %.3f, фаза yx−xx %6.1f°, поворот ≈ %5.1f° (mod 90); "
              "теория %6.1f° (μ %.3f, κ %.3f)" % (Hoe, abs(a11), abs(a21), abs(a12), abs(a22),
                                                  np.degrees(np.angle(a21 / a11)), th, thT, mu, ka), flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "build":
        build()
    else:
        run([float(x) for x in sys.argv[2].split(",")])

# -*- coding: utf-8 -*-
"""Плавный переход «круглый волновод Ø6 (воздух) → металлизированный стержень 1,45×1,45 ε15»:
воздушный конус Ø6 → Ø Dt длиной Lc, внутри керамическая пирамида ε15 от острия до сечения 1,45×1,45 (длина Lp,
основание на конце конуса). Обе поляризации H11 согласуются одинаково (симметрия 4-го порядка).
Перебор (Lc, Lp, Dt), каждая точка — новая геометрия. Проект FV_Faraday_Ka34_krug.aedt, дизайн Perehod_konus.
  faraday_ka_krug_konus.py scan "Lc,Lp,Dt;Lc,Lp,Dt;..." """
import json
import os
import sys

import numpy as np
from ansys.aedt.core import Hfss

ROOT = r"C:\Users\koste\HFSS"
PROJ = os.path.join(ROOT, "FV_Faraday_Ka34_krug.aedt")
OUT = os.path.join(ROOT, "results_faraday_ka", "krug")
D0, S, L_AIR, LV, LR = 6.0, 1.45, 2.0, 1.0, 3.0


def connect():
    pid = int(os.environ.get("KR_PID", "0"))
    return Hfss(project=PROJ, design="Perehod_konus", solution_type="Modal", version="2024.2", new_desktop=not pid,
                non_graphical=True, close_on_exit=False, aedt_process_id=pid or None, remove_lock=True)


def port(h, name, face, z, hs):
    modes = {}
    for i, (st, en) in enumerate((([-hs, 0], [hs, 0]), ([0, -hs], [0, hs])), 1):
        line = {"Start": ["%gmm" % st[0], "%gmm" % st[1], "%gmm" % z], "End": ["%gmm" % en[0], "%gmm" % en[1], "%gmm" % z]}
        modes["Mode%d" % i] = {"ModeNum": i, "UseIntLine": True, "IntLine": line, "AlignmentGroup": 1, "CharImp": "Zpi"}
    props = {"Faces": [face], "NumModes": 2, "UseLineModeAlignment": True, "DoDeembed": False,
             "RenormalizeAllTerminals": False, "Modes": modes, "ShowReporterFilter": False,
             "ReporterFilter": [True, True], "UseAnalyticAlignment": False}
    h._create_boundary(name, props, "Wave Port")


def perehod(md, z0, Lc, Lp, Dt, sign=1, tag="1"):
    """sign=+1: от Ø6 при z0 к стержню. Участок 1 (Lp): волновод Ø6, в нём пирамида ε15 от острия до 1,45×1,45;
    участок 2 (Lc): конус стенки Ø6 → Ø Dt вокруг стержня 1,45×1,45 ε15. Возвращает z конца."""
    zA = z0 + sign * Lp; zB = zA + sign * Lc
    c0 = min(z0, zA)
    md.create_cylinder("Z", [0, 0, c0], D0 / 2, Lp, name="krug_p" + tag, material="vacuum")
    a = md.create_rectangle("XY", [-S / 2, -S / 2, zA], [S, S], name="pir" + tag)
    b = md.create_rectangle("XY", [-0.01, -0.01, z0], [0.02, 0.02], name="pir" + tag + "_t")
    md.connect([a.name, b.name]); md["pir" + tag].material_name = "ceramic15"
    if Lc > 0:
        zb, rb, rt = (zA, D0 / 2, Dt / 2) if sign > 0 else (zB, Dt / 2, D0 / 2)
        md.create_cone("Z", [0, 0, zb], rb, rt, Lc, name="konus" + tag, material="vacuum")
        md.create_box([-S / 2, -S / 2, min(zA, zB)], [S, S, Lc], name="sterzh_k" + tag, material="ceramic15")
        md.subtract("konus" + tag, ["sterzh_k" + tag], keep_originals=True)
    md.subtract("krug_p" + tag, ["pir" + tag], keep_originals=True)
    return zB


def build(h, Lc, Lp, Dt):
    md = h.modeler; md.model_units = "mm"
    if md.object_names:
        md.delete(md.object_names)
    for b in list(h.boundaries):
        h.oboundary.DeleteBoundaries([b.name])
    for nm, e, tg in (("ceramic15", 15.0, 5e-4), ("buf15", 15.0, 3e-4)):
        if not h.materials.exists_material(nm):
            m = h.materials.add_material(nm); m.permittivity = e; m.dielectric_loss_tangent = tg
    md.create_cylinder("Z", [0, 0, 0], D0 / 2, L_AIR, name="krug", material="vacuum")
    z = perehod(md, L_AIR, Lc, Lp, Dt)
    md.create_box([-S / 2, -S / 2, z], [S, S, LV], name="vstavka", material="ceramic15")
    md.create_box([-S / 2, -S / 2, z + LV], [S, S, LR], name="sterzhen", material="buf15")
    zend = z + LV + LR
    md.refresh_all_ids()
    f1 = md["krug"].bottom_face_z.id
    f2 = md["sterzhen"].top_face_z.id
    port(h, "P1", f1, 0.0, 0.45 * D0); port(h, "P2", f2, zend, S / 2)
    if "Setup1" not in h.setup_names:
        st = h.create_setup("Setup1")
        st.props["Frequency"] = "34GHz"; st.props["MaximumPasses"] = 10; st.props["MaxDeltaS"] = 0.01
        st.props["MinimumConvergedPasses"] = 1; st.update()
        h.create_linear_count_sweep("Setup1", "GHz", 32, 36, 9, name="Sweep", sweep_type="Discrete", save_fields=False)


def scan(spec):
    h = connect()
    res = []
    fn = os.path.join(OUT, "konus_scan.json")
    if os.path.exists(fn):
        res = json.load(open(fn))
    for item in spec.split(";"):
        Lc, Lp, Dt = [float(v) for v in item.split(",")]
        build(h, Lc, Lp, Dt)
        h.analyze_setup("Setup1", cores=8, tasks=1, use_auto_settings=False)
        sw = [n for n in h.existing_analysis_sweeps if n.startswith("Setup1 : Sweep")][0]
        sd = h.post.get_solution_data(["dB(S(P1:1,P1:1))", "dB(S(P1:2,P1:2))", "dB(S(P2:1,P1:1))", "dB(S(P2:2,P1:1))"],
                                      setup_sweep_name=sw)
        g = lambda e: np.array(sd.get_expression_data(e)[1], float)
        s11, s22m, s21, x21 = g("dB(S(P1:1,P1:1))"), g("dB(S(P1:2,P1:2))"), g("dB(S(P2:1,P1:1))"), g("dB(S(P2:2,P1:1))")
        r = dict(Lc=Lc, Lp=Lp, Dt=Dt, f=[float(x) for x in sd.primary_sweep_values], s11=s11.tolist(), s11y=s22m.tolist(),
                 s21=s21.tolist(), x21=x21.tolist(), c=float(max(s11.max(), s22m.max())))
        res.append(r); json.dump(res, open(fn, "w"), indent=1)
        print("Lc %5.1f Lp %5.1f Dt %4.2f: max|S11| %6.1f дБ (x %.1f / y %.1f), min|S21| %5.2f дБ, развязка %5.1f дБ"
              % (Lc, Lp, Dt, r["c"], s11.max(), s22m.max(), s21.min(), x21.max()), flush=True)
    h.save_project()


if __name__ == "__main__":
    {"scan": lambda: scan(sys.argv[2])}[sys.argv[1]]()

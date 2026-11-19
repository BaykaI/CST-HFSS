# -*- coding: utf-8 -*-
"""Печатная ЛПА X-диапазона в HFSS (AEDT 2024 R2, PyAEDT 1.6), python 3.12.
Геометрия: плата RO4003C в плоскости XZ (толщина по Y), штанга вдоль Z, излучение в +Z.
Диполи вдоль X: плечо на верхней стороне (y = h) и плечо на нижней (y = 0), стороны чередуются
(перекрещивание фидера). Штанги на обеих сторонах платы друг над другом = двухпроводный фидер.
Питание: сосредоточенный порт 50 Ом поперёк подложки у вершины (короткий конец).
  lpda_hfss.py build  [json-переопределения]   - построить/перестроить проект
  lpda_hfss.py set k=v ...                       - поменять переменные
  lpda_hfss.py solve tag                          - расчёт и выгрузка S11 + ДН в res/<tag>
Переменные окружения: LPDA_DES (дизайн), LPDA_N (число диполей)."""
import json
import os
import sys
import time

import numpy as np
from ansys.aedt.core import Hfss

ROOT = r"C:\Users\koste\HFSS\LPDA_X"
PROJ = os.path.join(ROOT, "LPDA_X_10GHz_RL1-114.aedt")
DES = os.environ.get("LPDA_DES", "LPDA_lumped")
N = int(os.environ.get("LPDA_N", "8"))
PID = int(open(os.path.join(ROOT, "aedt_pid.txt")).read())

V0 = {
    "tau": "0.9", "sig": "0.16", "L1": "17.3mm", "w1": "1.0mm", "wmin": "0.35mm",
    "wb": "1.1mm", "h_sub": "0.508mm", "dfront": "1.0mm", "dback": "2.0mm",
    "mx": "2.0mm", "pad": "12mm",
}


def connect():
    return Hfss(project=PROJ, design=DES, version="2024.2", non_graphical=False, new_desktop=False,
                aedt_process_id=PID, solution_type="Modal", close_on_exit=False, remove_lock=True)


def build(over=None):
    h = connect()
    m = h.modeler
    m.model_units = "mm"
    if m.object_names:
        m.delete(m.object_names)
    for b in list(h.boundaries):
        b.delete()
    V = dict(V0)
    V.update(over or {})
    for k, v in V.items():
        h[k] = v
    h["N"] = str(N)
    h["ta"] = "(1-tau)/(4*sig)"                                     # tg(alpha)
    for k in range(1, N + 1):
        h["Ld%d" % k] = "L1*pow(tau,%d)" % (k - 1)
        h["zd%d" % k] = "-(Ld%d-L1*pow(tau,N-1))/(2*ta)" % k           # самый короткий диполь в z = 0
        h["wd%d" % k] = "max(w1*pow(tau,%d),wmin)" % (k - 1)
    if not h.materials.exists_material("RO4003C"):
        mt = h.materials.add_material("RO4003C")
        mt.permittivity = 3.55
        mt.dielectric_loss_tangent = 0.0027
    zb0, zf = "zd1-w1/2-dback", "dfront"
    top, bot = [], []
    # штанги (фидер): x от -wb/2 до wb/2, z от zb0 до zf
    top.append(m.create_rectangle("ZX", ["-wb/2", "h_sub", zb0], ["dfront-(" + zb0 + ")", "wb"], name="BoomTop"))
    bot.append(m.create_rectangle("ZX", ["-wb/2", "0mm", zb0], ["dfront-(" + zb0 + ")", "wb"], name="BoomBot"))
    for k in range(1, N + 1):
        s = 1 if k % 2 else -1                                      # сторона плеча верхнего слоя
        z0 = "zd%d-wd%d/2" % (k, k)
        top.append(m.create_rectangle("ZX", ["0mm", "h_sub", z0], ["wd%d" % k, "%sLd%d/2" % ("" if s > 0 else "-", k)],
                                      name="ArmT%d" % k))
        bot.append(m.create_rectangle("ZX", ["0mm", "0mm", z0], ["wd%d" % k, "%sLd%d/2" % ("-" if s > 0 else "", k)],
                                      name="ArmB%d" % k))
    if os.environ.get("LPDA_SHORT"):
        # короткозамыкатель фидера за самым длинным диполем (Кэррел: шлейф ~ lambda_max/8)
        h["r_via"] = "0.2mm"
        via = m.create_cylinder("Y", ["0mm", "0mm", zb0 + "+r_via+0.1mm"], "r_via", "h_sub", name="ShortVia", material="pec")
    m.unite([o.name for o in top]); top = m[top[0].name]; top.name = "Top"
    m.unite([o.name for o in bot]); bot = m[bot[0].name]; bot.name = "Bottom"
    sub = m.create_box(["-L1/2-mx", "0mm", zb0], ["L1+2*mx", "h_sub", "dfront-(" + zb0 + ")"], name="Substrate",
                       material="RO4003C")
    sub.transparency = 0.6
    if os.environ.get("LPDA_SHORT"):
        m.subtract(sub, ["ShortVia"], keep_originals=True)
    air = m.create_box(["-L1/2-mx-pad", "-pad", zb0 + "-pad"], ["L1+2*mx+2*pad", "h_sub+2*pad", "dfront-(" + zb0 + ")+2*pad"],
                       name="Air", material="air")
    air.transparency = 0.95
    h.assign_perfecte_to_sheets(["Top", "Bottom"], "PerfE_Cu")
    h.assign_radiation_boundary_to_objects("Air", "Rad")
    port = m.create_rectangle("XY", ["-wb/2", "0mm", "dfront"], ["wb", "h_sub"], name="PortSheet")
    zf_v, h_v = float(h.get_evaluated_value("dfront")) * 1e3, float(h.get_evaluated_value("h_sub")) * 1e3
    h.lumped_port(assignment=port.name, integration_line=[[0, 0, zf_v], [0, h_v, zf_v]],
                  impedance=50, name="P1", renormalize=True)
    if "Setup1" not in [s.name for s in h.setups]:
        st = h.create_setup("Setup1")
        st.props["MaximumPasses"] = 20
        st.props["MinimumPasses"] = 3
        st.props["MinimumConvergedPasses"] = 2
        st.props["PercentRefinement"] = 30
        st.update()
        h.create_linear_step_sweep("Setup1", "GHz", 7.5, 12.5, 0.025, name="Sweep", sweep_type="Interpolating",
                                   save_fields=False)
        sw = h.create_single_point_sweep("Setup1", "GHz", [8.75, 9.375, 10.0, 10.625, 11.25], name="FFpts",
                                         save_single_field=True)
    st = [s for s in h.setups if s.name == "Setup1"][0]
    if st.props.get("SolveType") != "MultiFrequency":
        st.enable_adaptive_setup_multifrequency(["8.75GHz", "10GHz", "11.25GHz"], 0.02)
    if "FF" not in [b.name for b in h.field_setups]:
        h.insert_infinite_sphere(theta_start=-180, theta_stop=180, theta_step=2, phi_start=0, phi_stop=90, phi_step=90, name="FF")
        h.insert_infinite_sphere(theta_start=0, theta_stop=180, theta_step=3, phi_start=0, phi_stop=360, phi_step=3, name="FF3D")
    h.save_project()
    print("BUILD OK", DES, "N", N, {k: h.get_evaluated_value(k) for k in ("zd1", "L1", "Ld%d" % N, "ta")})
    print("bbox Top", m["Top"].bounding_box)
    print("setup", h.setups[0].props.get("SolveType"), h.setups[0].props.get("MultipleAdaptiveFreqsSetup"))
    h.release_desktop(close_projects=False, close_desktop=False)


def setvars(pairs):
    h = connect()
    for p in pairs:
        k, v = p.split("=", 1)
        h[k] = v
    h.save_project()
    print("SET", pairs)
    h.release_desktop(close_projects=False, close_desktop=False)


def solve(tag):
    out = os.path.join(ROOT, "res", tag)
    os.makedirs(out, exist_ok=True)
    h = connect()
    t0 = time.time()
    ok = h.analyze_setup("Setup1", cores=8) if not os.environ.get("LPDA_NOSOLVE") else True
    dt = time.time() - t0
    d = h.post.get_solution_data(["re(S(P1,P1))", "im(S(P1,P1))"], "Setup1 : Sweep", primary_sweep_variable="Freq")
    f, re = map(np.array, d.get_expression_data("re(S(P1,P1))"))
    f, im = map(np.array, d.get_expression_data("im(S(P1,P1))"))
    if f.max() > 1e6:
        f = f / 1e9
    var = {k: h.get_evaluated_value(k) for k in h.variable_manager.design_variable_names}
    json.dump({"f": f.tolist(), "re": re.tolist(), "im": im.tolist(), "vars": var, "time_s": dt, "N": N},
              open(os.path.join(out, "s11.json"), "w"), indent=0)
    ff = {}
    for fq in (8.75, 9.375, 10.0, 10.625, 11.25):
        r = {}
        for ph in (0, 90):
            dd = h.post.get_solution_data(["dB(GainTotal)"], "Setup1 : FFpts", primary_sweep_variable="Theta",
                                          variations={"Freq": ["%gGHz" % fq], "Phi": ["%gdeg" % ph], "Theta": ["All"]},
                                          context="FF", report_category="Far Fields")
            th, gg = dd.get_expression_data("dB(GainTotal)")
            r["th"] = list(map(float, th)); r["phi%d" % ph] = list(map(float, gg))
        ff["%g" % fq] = r
    json.dump(ff, open(os.path.join(out, "ff.json"), "w"), indent=0)
    h.save_project()
    g = np.abs(re + 1j * im); v = (1 + g) / (1 - g)
    sel = (f >= 8.75) & (f <= 11.25)
    print("SOLVED %s %.0f s; КСВН в полосе max %.3f, min %.3f" % (tag, dt, v[sel].max(), v[sel].min()))
    h.release_desktop(close_projects=False, close_desktop=False)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "build":
        build(json.loads(sys.argv[2]) if len(sys.argv) > 2 else None)
    elif cmd == "set":
        setvars(sys.argv[2:])
    elif cmd == "solve":
        solve(sys.argv[2])

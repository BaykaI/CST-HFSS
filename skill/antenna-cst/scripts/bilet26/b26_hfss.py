# -*- coding: utf-8 -*-
"""Билет 26: двухэтажный патч L-диапазона (GPS L1), коаксиальное питание, FR-4 eps 4,4 tg 0,005.
ТЗ: f0 1,575 ГГц, полоса 12 % (1480,5-1669,5 МГц), K_стU <= 1,2. HFSS 2024 R2 через PyAEDT 1.6 (python 3.12).
Слои (z вверх): земля z=0 | плата 1 FR-4 h1 | патч 1 (питаемый) z=h1 | воздух ha (стойка) | плата 2 FR-4 t2 |
патч 2 на нижней (top2=0) или верхней (top2=1) стороне платы 2. Коаксиал 50 Ом (PTFE) снизу, длина Lc до порта.
Конденсатор: cap=1 -> кольцевой зазор gr вокруг площадки штыря на патче 1 и сосредоточенный C (Cs) поперёк зазора.
cap=0 -> зазора нет, последовательная C добавляется расчётом в плоскости земли (быстрый подбор).
  b26_hfss.py launch                 - свой AEDT, pid -> aedt_pid.txt
  b26_hfss.py build [json] [cap]     - построить дизайн
  b26_hfss.py solve tag              - расчёт, выгрузка S11 в res/<tag>"""
import json
import os
import sys
import time

import numpy as np
from ansys.aedt.core import Hfss

ROOT = r"C:\Users\koste\HFSS\bilet26"
PROJ = os.path.join(ROOT, "Bilet26_StackedPatch_GPS_L1.aedt")
DES = os.environ.get("B26_DES", "StackedPatch")
F1, F2, F0 = 1.4805, 1.6695, 1.575
V0 = {"G": "150mm", "h1": "3.0mm", "ha": "12mm", "t2": "1.0mm", "top2": "0",
      "L1": "44.3mm", "W1": "50mm", "L2": "62.5mm", "W2": "106.9mm", "xf": "-19.5mm", "dx2": "0mm",
      "r_in": "0.65mm", "r_out": "2.2mm", "Lc": "50mm", "pad": "50mm",
      "rp": "0.9mm", "gr": "0.5mm", "Cs": "4pF", "Lsh": "6.8nH"}


def pidfile():
    return os.path.join(ROOT, "aedt_pid.txt")


def connect(new=False):
    if new:
        return Hfss(project=PROJ, design=DES, version="2024.2", non_graphical=False, new_desktop=True,
                    solution_type="Modal", close_on_exit=False)
    return Hfss(project=PROJ, design=DES, version="2024.2", non_graphical=False, new_desktop=False,
                aedt_process_id=int(open(pidfile()).read()), solution_type="Modal", close_on_exit=False,
                remove_lock=True)


def build(over=None, cap=0):
    h = connect()
    m = h.modeler
    m.model_units = "mm"
    if m.object_names:
        m.delete(m.object_names)
    for b in list(h.boundaries):
        b.delete()
    V = dict(V0); V.update(over or {})
    for k, v in V.items():
        h[k] = v
    for nm, eps, tg in (("FR4_b26", 4.4, 0.005), ("PTFE_b26", 2.1, 0.0002)):
        if not h.materials.exists_material(nm):
            mt = h.materials.add_material(nm); mt.permittivity = eps; mt.dielectric_loss_tangent = tg
    z2 = "h1+ha+t2*top2"
    b1 = m.create_box(["-G/2", "-G/2", "0mm"], ["G", "G", "h1"], name="Board1", material="FR4_b26")
    b2 = m.create_box(["-G/2", "-G/2", "h1+ha"], ["G", "G", "t2"], name="Board2", material="FR4_b26")
    for b in (b1, b2):
        b.transparency = 0.7
    gnd = m.create_rectangle("XY", ["-G/2", "-G/2", "0mm"], ["G", "G"], name="Ground")
    m.subtract(gnd, m.create_circle("XY", ["xf", "0mm", "0mm"], "r_out", name="GndHole"), keep_originals=False)
    p1 = m.create_rectangle("XY", ["-L1/2", "-W1/2", "h1"], ["L1", "W1"], name="Patch1")
    p2 = m.create_rectangle("XY", ["dx2-L2/2", "-W2/2", z2], ["L2", "W2"], name="Patch2")
    cond = ["Ground", "Patch2"]
    if cap == 4:
        # ёмкостная запитка диском: плата 1 = FR-4 hd + FR-4 (h1-hd); штырь до диска радиуса rd на внутреннем слое z=hd
        for k, v in (("hd", "2.0mm"), ("rd", "6mm")):
            if k not in (over or {}):
                h[k] = v
        m.create_circle("XY", ["xf", "0mm", "hd"], "rd", name="Disc")
        cond += ["Patch1", "Disc"]
    elif cap == 3:
        # без навесных элементов: плата 1 = FR-4 hd + FR-4 (h1-hd); на внутреннем слое z=hd площадка wd x ld на штыре
        # (последовательная C до патча 1 через h1-hd) и короткозамкнутый шлейф ws x ls в -x к отверстию на землю (параллельная L)
        for k, v in (("hd", "2.0mm"), ("wd", "4mm"), ("ld", "15mm"), ("ws", "0.3mm"), ("ls", "9mm"), ("rv", "0.3mm")):
            if k not in (over or {}):
                h[k] = v
        m.create_rectangle("XY", ["xf-wd/2", "-ld/2", "hd"], ["wd", "ld"], name="Disc")
        m.create_rectangle("XY", ["xf-wd/2-ls", "-ws/2", "hd"], ["ls+0.1mm", "ws"], name="Stub")
        m.create_rectangle("XY", ["xf-wd/2-ls-rv", "-rv", "hd"], ["2*rv", "2*rv"], name="StubPad")
        m.unite(["Disc", "Stub", "StubPad"])
        m.create_cylinder("Z", ["xf-wd/2-ls", "0mm", "0mm"], "rv*0.7", "hd", name="GndVia", material="pec")
        cond += ["Patch1", "Disc"]
    elif cap == 2:
        # Г-звено: квадратная площадка штыря 2rp, вырез в патче с зазором gr; конденсатор Cs поперёк зазора по +x;
        # островок 2ri с отверстием на землю ниже по -y; катушка Lsh между площадкой и островком (длина lg)
        h["ri"] = "0.5mm"; h["lg"] = "1.2mm"; h["yi"] = "rp+lg+ri"; h["r_via"] = "0.2mm"
        m.subtract(p1, m.create_rectangle("XY", ["xf-rp-gr", "-(yi+ri+gr)", "h1"], ["2*(rp+gr)", "yi+ri+gr+rp+gr"],
                                          name="Cut"), keep_originals=False)
        m.create_rectangle("XY", ["xf-rp", "-rp", "h1"], ["2*rp", "2*rp"], name="ProbePad")
        m.create_rectangle("XY", ["xf-ri", "-yi-ri", "h1"], ["2*ri", "2*ri"], name="Island")
        via = m.create_cylinder("Z", ["xf", "-yi", "0mm"], "r_via", "h1", name="GndVia", material="pec")
        cond += ["Patch1", "ProbePad", "Island"]
        cs = m.create_rectangle("XY", ["xf+rp", "-0.25mm", "h1"], ["gr", "0.5mm"], name="CapSheet")
        ls = m.create_rectangle("XY", ["xf-0.25mm", "-(yi-ri)", "h1"], ["0.5mm", "lg"], name="IndSheet")
    elif cap:
        # кольцевой зазор: площадка rp на конце штыря, зазор gr, конденсатор поперёк зазора по +x
        m.subtract(p1, m.create_circle("XY", ["xf", "0mm", "h1"], "rp+gr", name="Ring"), keep_originals=False)
        pad_ = m.create_circle("XY", ["xf", "0mm", "h1"], "rp", name="ProbePad")
        cond += ["Patch1", "ProbePad"]
        cs = m.create_rectangle("XY", ["xf+rp", "-0.25mm", "h1"], ["gr", "0.5mm"], name="CapSheet")
    else:
        cond += ["Patch1"]
    cdiel = m.create_cylinder("Z", ["xf", "0mm", "-Lc"], "r_out", "Lc", name="CoaxDiel", material="PTFE_b26")
    probe = m.create_cylinder("Z", ["xf", "0mm", "-Lc"], "r_in", "Lc+h1" if cap not in (3, 4) else "Lc+hd", name="Probe", material="pec")
    m.subtract(cdiel, probe, keep_originals=True)
    m.subtract(b1, [probe] + (["GndVia"] if cap in (2, 3) else []), keep_originals=True)
    air = m.create_box(["-G/2-pad", "-G/2-pad", "-Lc"], ["G+2*pad", "G+2*pad", "Lc+h1+ha+t2+pad"], name="Air",
                       material="air")
    air.transparency = 0.95
    h.assign_perfecte_to_sheets(cond, "PerfE_Cu")
    # оплётка коаксиала: боковая поверхность диэлектрика
    curved = [f for f in cdiel.faces if not f.is_planar]
    side = [max(curved, key=lambda f: f.area).id]           # внешняя боковая поверхность (внутренняя - у штыря)
    h.assign_perfect_e(assignment=side, name="PerfE_CoaxShield")
    h.assign_radiation_boundary_to_objects("Air", "Rad")
    h.wave_port(assignment=cdiel.bottom_face_z.id, name="P1", modes=1, renormalize=True, impedance=50)
    if cap in (1, 2):
        h.assign_lumped_rlc_to_sheet(cs.name, start_direction=[[float(h.get_evaluated_value("xf")) * 1e3 +
                                     float(h.get_evaluated_value("rp")) * 1e3, 0, float(h.get_evaluated_value("h1")) * 1e3],
                                     [float(h.get_evaluated_value("xf")) * 1e3 + float(h.get_evaluated_value("rp")) * 1e3 +
                                      float(h.get_evaluated_value("gr")) * 1e3, 0, float(h.get_evaluated_value("h1")) * 1e3]],
                                     rlc_type="Serial", resistance=None, inductance=None, capacitance=float(h.get_evaluated_value("Cs")), name="C0402")   # числом: имя переменной PyAEDT портит
    if cap == 2:
        ev_ = lambda k: float(h.get_evaluated_value(k)) * 1e3
        x_, rp_, yi_, ri_, h1_ = ev_("xf"), ev_("rp"), ev_("yi"), ev_("ri"), ev_("h1")
        h.assign_lumped_rlc_to_sheet("IndSheet", start_direction=[[x_, -rp_, h1_], [x_, -(yi_ - ri_), h1_]],
                                     rlc_type="Serial", resistance=None, inductance=float(h.get_evaluated_value("Lsh")), capacitance=None, name="L0402")
    if "Setup1" not in [s.name for s in h.setups]:
        st = h.create_setup("Setup1")
        st.props["Frequency"] = "1.575GHz"
        st.props["MaximumPasses"] = 15
        st.props["MinimumPasses"] = 3
        st.props["MinimumConvergedPasses"] = 2
        st.props["MaxDeltaS"] = 0.02
        st.update()
        h.create_linear_step_sweep("Setup1", "GHz", 1.30, 1.85, 0.005, name="Sweep", sweep_type="Interpolating",
                                   save_fields=False)
    h.save_project()
    print("BUILD OK", DES, "cap", cap, "faces shield", len(side), "objects", len(m.object_names))
    h.release_desktop(close_projects=False, close_desktop=False)


def s11(h):
    d = h.post.get_solution_data(["re(S(P1,P1))", "im(S(P1,P1))"], "Setup1 : Sweep", primary_sweep_variable="Freq")
    f, re = map(np.array, d.get_expression_data("re(S(P1,P1))"))
    _, im = map(np.array, d.get_expression_data("im(S(P1,P1))"))
    if f.max() > 1e6:
        f = f / 1e9
    return f, re + 1j * im


def solve(h, tag):
    out = os.path.join(ROOT, "res", tag); os.makedirs(out, exist_ok=True)
    t0 = time.time()
    h.analyze_setup("Setup1", cores=8)
    f, s = s11(h)
    var = {k: h.get_evaluated_value(k) for k in h.variable_manager.design_variable_names}
    json.dump({"f": f.tolist(), "re": s.real.tolist(), "im": s.imag.tolist(), "vars": var, "time_s": time.time() - t0},
              open(os.path.join(out, "s11.json"), "w"))
    return f, s, time.time() - t0


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "launch":
        h = connect(new=True)
        open(pidfile(), "w").write(str(h.desktop_class.aedt_process_id))
        print("PID", h.desktop_class.aedt_process_id)
        h.release_desktop(close_projects=False, close_desktop=False)
    elif cmd == "build":
        build(json.loads(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2] else None,
              int(sys.argv[3]) if len(sys.argv) > 3 else 0)
    elif cmd == "solve":
        h = connect()
        f, s, dt = solve(h, sys.argv[2])
        v = (1 + abs(s)) / (1 - abs(s))
        print("SOLVED %.0f s, КСВН min %.2f на %.3f" % (dt, v.min(), f[np.argmin(v)]))
        h.release_desktop(close_projects=False, close_desktop=False)

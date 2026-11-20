# -*- coding: utf-8 -*-
"""Переход «круглый волновод Ø6,0 (воздух) → металлизированный стержень 1,45×1,45 ε15» для ФВ Фарадея Ka.
Три круглые заполненные ступени (PTFE ε2,1 → TMM4 ε4,4 → RO3006 ε6,15), затем квадратный хвостовик ε15.
Симметрия 4-го порядка: обе поляризации H11 согласуются одинаково. Подбор Di, Li по max|S11| в 32–36 ГГц
(Нелдер–Мид, свой сеанс AEDT). Проект FV_Faraday_Ka34_krug.aedt, дизайн Perehod_krug.
  faraday_ka_krug_perehod.py opt | check"""
import json
import math
import os
import sys

import numpy as np
from ansys.aedt.core import Hfss

ROOT = r"C:\Users\koste\HFSS"
D0 = float(os.environ.get("KR_D0", "6.0"))      # диаметр круглого волновода, мм (6,0 или 6,5)
SUF = "" if abs(D0 - 6.0) < 1e-6 else "%g" % (D0 * 10)
PROJ = os.path.join(ROOT, "FV_Faraday_Ka34_krug%s.aedt" % SUF)
OUT = os.path.join(ROOT, "results_faraday_ka", "krug" + SUF)
os.makedirs(OUT, exist_ok=True)
S, EPS_R = 1.45, 15.0
MATS = [("ptfe21", 2.1, 2e-4), ("tmm44", 4.4, 2e-3), ("ro615", 6.15, 2e-3), ("ceramic15", 15.0, 5e-4)]
N = len(MATS)
LTOT, LV, LR = 20.0, 1.0, 3.0       # воздух + ступени (постоянная длина), хвостовик ε15, участок стержня до порта 2
F0 = 34e9
C = 299792458.0
CORES, TASKS, GPUS = (int(os.environ.get(k, v)) for k, v in (("KR_CORES", "8"), ("KR_TASKS", "1"), ("KR_GPU", "0")))
DS = float(os.environ.get("KR_DS", "0.02"))     # MaxDeltaS при подборе (0,02 вдвое быстрее; итог проверяется полной моделью)


def lq(D, eps, f=F0):
    """λg/4 волны H11 в круглом волноводе Ø D мм, заполненном ε, мм."""
    k = 2 * math.pi * f / C * 1e-3
    kc = 1.8412 / (D / 2)
    b2 = k * k * eps - kc * kc
    return math.pi / 2 / math.sqrt(b2) if b2 > 0 else 3.0


def x0():
    # от трёхступенчатого решения (PTFE/RO3006/ε15, −11,7 дБ) + короткая ступень TMM4 между PTFE и RO3006
    fn = os.environ.get("KR_X0")
    if fn:
        return np.array(json.load(open(fn))["x"], float)
    return np.array([4.30, 3.40, 2.77, 1.60, 2.96, 0.40, 1.41, 0.96])


def connect():
    pid = int(os.environ.get("KR_PID", "0"))
    return Hfss(project=PROJ, design="Perehod_krug", solution_type="Modal", version="2024.2",
                new_desktop=not pid, non_graphical=True, close_on_exit=False, aedt_process_id=pid or None,
                remove_lock=True)


def port(h, name, face, z, hs):
    modes = {}
    for i, (st, en) in enumerate((([-hs, 0], [hs, 0]), ([0, -hs], [0, hs])), 1):
        line = {"Start": ["%gmm" % st[0], "%gmm" % st[1], z], "End": ["%gmm" % en[0], "%gmm" % en[1], z]}
        modes["Mode%d" % i] = {"ModeNum": i, "UseIntLine": True, "IntLine": line, "AlignmentGroup": 1, "CharImp": "Zpi"}
    props = {"Faces": [face], "NumModes": 2, "UseLineModeAlignment": True, "DoDeembed": False,
             "RenormalizeAllTerminals": False, "Modes": modes, "ShowReporterFilter": False,
             "ReporterFilter": [True, True], "UseAnalyticAlignment": False}
    h._create_boundary(name, props, "Wave Port")


def build(h, x):
    md = h.modeler; md.model_units = "mm"
    for nm, e, tg in MATS + [("ceramic15", 15.0, 5e-4), ("buf15", EPS_R, 3e-4)]:
        if not h.materials.exists_material(nm):
            m = h.materials.add_material(nm); m.permittivity = e; m.dielectric_loss_tangent = tg
    for i in range(N):
        h["D%d" % (i + 1)] = "%gmm" % x[i]; h["L%d" % (i + 1)] = "%gmm" % x[N + i]
    md.create_cylinder("Z", [0, 0, 0], D0 / 2, "%gmm-" % LTOT + "-".join("L%d" % (i + 1) for i in range(N)), name="krug", material="vacuum")
    z = "%gmm-" % LTOT + "-".join("L%d" % (i + 1) for i in range(N))
    for i, (nm, _, _) in enumerate(MATS, 1):
        md.create_cylinder("Z", [0, 0, z], "D%d/2" % i, "L%d" % i, name="st%d" % i, material=nm)
        z = z + "+L%d" % i
    md.create_box(["-%gmm" % (S / 2), "-%gmm" % (S / 2), z], ["%gmm" % S, "%gmm" % S, "%gmm" % LV], name="vstavka", material="ceramic15")
    md.create_box(["-%gmm" % (S / 2), "-%gmm" % (S / 2), z + "+%gmm" % LV], ["%gmm" % S, "%gmm" % S, "%gmm" % LR],
                  name="sterzhen", material="buf15")
    md.refresh_all_ids()
    f1 = [f.id for f in md["krug"].faces if abs(f.center[2]) < 1e-6][0]
    zend = LTOT + LV + LR
    f2 = [f.id for f in md["sterzhen"].faces if abs(f.center[2] - zend) < 1e-4][0]
    port(h, "P1", f1, "0mm", D0 / 2 * 0.9)
    port(h, "P2", f2, "%gmm" % zend, S / 2)
    st = h.create_setup("Setup1")
    st.props["Frequency"] = "34GHz"; st.props["MaximumPasses"] = 10; st.props["MaxDeltaS"] = DS
    st.props["MinimumConvergedPasses"] = 1; st.update()
    h.create_linear_count_sweep("Setup1", "GHz", 32, 36, 9, name="Sweep", sweep_type="Discrete", save_fields=False)
    h.save_project()


def evaluate(h, x):
    for i in range(N):
        h["D%d" % (i + 1)] = "%gmm" % x[i]; h["L%d" % (i + 1)] = "%gmm" % x[N + i]
    h.analyze_setup("Setup1", cores=CORES, tasks=TASKS, gpus=GPUS, use_auto_settings=False)
    sd = h.post.get_solution_data(["dB(S(P1:1,P1:1))", "dB(S(P1:2,P1:2))", "dB(S(P2:1,P1:1))"], setup_sweep_name=[n for n in h.existing_analysis_sweeps if n.startswith("Setup1 : Sweep")][0])
    a = np.array(sd.get_expression_data("dB(S(P1:1,P1:1))")[1], float)
    b = np.array(sd.get_expression_data("dB(S(P1:2,P1:2))")[1], float)
    return float(max(a.max(), b.max())), a, np.array(sd.primary_sweep_values, float)


def opt():
    from scipy.optimize import minimize
    h = connect()
    x = x0()
    if "Setup1" not in h.setup_names or os.environ.get("KR_REBUILD"):
        if h.modeler.object_names:
            h.modeler.delete(h.modeler.object_names)
        for b in list(h.boundaries):
            h.oboundary.DeleteBoundaries([b.name])
        for sn in h.setup_names:
            h.delete_setup(sn)
        build(h, x)
    st = h.get_setup("Setup1"); st.props["MaxDeltaS"] = DS; st.update()
    lo = np.array([3.9, 2.6, 2.3, 1.45, 0.3, 0.2, 0.3, 0.3]); hi = np.array([D0 - 0.3, 4.2, 3.4, 2.1, 4.0, 3.0, 3.0, 2.5])
    log = []
    best = [1e9, None]

    def cost(xx):
        xx = np.clip(xx, lo, hi)
        c, a, f = evaluate(h, xx)
        log.append(dict(x=xx.round(3).tolist(), c=c))
        if c < best[0]:
            best[0], best[1] = c, xx.copy()
            json.dump(dict(x=best[1].tolist(), c=c, s11=a.tolist(), f=f.tolist(), log=log, mats=[m[0] for m in MATS]),
                      open(os.path.join(OUT, "perehod_opt.json"), "w"), indent=1)
        print("%3d  max|S11| %6.1f дБ  D %s  L %s  (лучший %.1f)" % (len(log), c, xx[:N].round(2), xx[N:].round(2), best[0]), flush=True)
        return c
    c0 = cost(x)
    r = minimize(cost, x, method="Nelder-Mead", options=dict(maxfev=int(os.environ.get("KR_MAXFEV", "90")), xatol=0.02, fatol=0.2,
                                                                 initial_simplex=None))
    evaluate(h, best[1]); h.save_project()
    print("итог: max|S11| %.1f дБ, x = %s" % (best[0], best[1].round(3)), flush=True)
    h.release_desktop(close_projects=False, close_desktop=False)


if __name__ == "__main__":
    {"opt": opt}[sys.argv[1]]()

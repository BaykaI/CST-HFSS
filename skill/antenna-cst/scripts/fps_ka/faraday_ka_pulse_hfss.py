# -*- coding: utf-8 -*-
"""Фаза фазовращателя по реальной (неоднородной) намагниченности после импульса тока.
Ферритовый участок Lf делится на NSEG отрезков; каждому — свой материал (4πMs = |⟨4πMz⟩| отрезка из Maxwell,
faraday_ka_pulse.py → results_faraday_ka/pulse/Mz_NI<k>.txt) и своё подмагничивание (знак Mz → XAngle 0/180°).
Дизайн Faraday_Ka34_seg в Faraday_PS_Ka34.aedt (геометрия и порты как в Faraday_Ka34).
Фаза: arg T_RR(импульс) − arg T_RR(однородно m = +1, results_faraday_ka/mp1.00.json).
Выход: results_faraday_ka/pulse/hfss_NI<k>.json, pulse_phase.txt, FIG11_pulse.png.
  faraday_ka_pulse_hfss.py build | run [NI-list] | post"""
import glob
import json
import os
import sys

import numpy as np
from ansys.aedt.core import Hfss

sys.path.insert(0, r"C:\Users\koste\HFSS\scripts")
import faraday_ka_build as F  # noqa: E402

P = F.P
DES = "Faraday_Ka34_seg"
OUT = os.path.join(F.ROOT, "results_faraday_ka", os.environ.get("FPS_POUT", "pulse"))
NSEG = int(os.environ.get("FPS_NSEG", "10"))
EXPRS = ["S(P%d:%d,P%d:%d)" % (a, i, b, j) for a in (1, 2) for i in (1, 2) for b in (1, 2) for j in (1, 2)]


def connect():
    return Hfss(project=F.PROJ, design=DES, version="2024.2", non_graphical=False, new_desktop=False,
                solution_type="Modal", close_on_exit=False, remove_lock=True)


def seg_name(k):
    return "fer%02d" % k


def mat_props(name, m4pi):
    pr = F.ferrite_props(m4pi)
    pr[0] = "NAME:" + name
    return pr


def build():
    h = connect()
    md = h.modeler
    md.model_units = "mm"
    if md.object_names:
        md.delete(md.object_names)
    for b in list(h.boundaries):
        h.oboundary.DeleteBoundaries([b.name])
    for sn in h.setup_names:
        h.delete_setup(sn)
    dm = h.odefinition_manager
    if not h.materials.exists_material("buf15"):
        b = h.materials.add_material("buf15"); b.permittivity = P["eps_f"]; b.dielectric_loss_tangent = P["tgd_f"]
    s, Lb, Lf = P["s"], P["Lb"], P["Lf"]
    hs, ds = s / 2, Lf / NSEG
    b1 = md.create_box([-hs, -hs, 0], [s, s, Lb], name="buf1", material="buf15")
    for k in range(NSEG):
        nm = "LiFer%02d" % k
        if h.materials.exists_material(nm):
            dm.EditMaterial(nm, mat_props(nm, P["M4pi"]))
        else:
            dm.AddMaterial(mat_props(nm, P["M4pi"]))
    h.materials._load_from_project()
    for k in range(NSEG):
        o = md.create_box([-hs, -hs, Lb + k * ds], [s, s, ds], name=seg_name(k), material="LiFer%02d" % k)
        o.material_name = "LiFer%02d" % k
    b2 = md.create_box([-hs, -hs, Lb + Lf], [s, s, Lb], name="buf2", material="buf15")
    for name, obj, zf in (("P1", b1, 0.0), ("P2", b2, 2 * Lb + Lf)):
        face = [f.id for f in obj.faces if abs(f.center[2] - zf) < 1e-6][0]
        z = "%gmm" % zf
        modes = {}
        for i, (st, en) in enumerate((([-hs, 0], [hs, 0]), ([0, -hs], [0, hs])), 1):
            line = {"Start": ["%gmm" % st[0], "%gmm" % st[1], z], "End": ["%gmm" % en[0], "%gmm" % en[1], z]}
            modes["Mode%d" % i] = {"ModeNum": i, "UseIntLine": True, "IntLine": line, "AlignmentGroup": 1,
                                   "CharImp": "Zpi"}
        props = {"Faces": [face], "NumModes": 2, "UseLineModeAlignment": True, "DoDeembed": False,
                 "RenormalizeAllTerminals": False, "Modes": modes, "ShowReporterFilter": False,
                 "ReporterFilter": [True, True], "UseAnalyticAlignment": False}
        h._create_boundary(name, props, "Wave Port")
    set_state(h, [P["M4pi"]] * NSEG)
    st = h.create_setup("Setup1")
    st.props["Frequency"] = "%gGHz" % P["f0"]; st.props["MaximumPasses"] = 12; st.props["MaxDeltaS"] = 0.01
    st.props["MinimumConvergedPasses"] = 2; st.update()
    h.create_linear_count_sweep("Setup1", "GHz", P["f1"], P["f2"], P["nf"], name="Sweep", sweep_type="Interpolating",
                                save_fields=False)
    h.save_project()
    print("построено:", DES, NSEG, "отрезков", flush=True)


def set_state(h, m4pi):
    """m4pi — список 4πMz отрезков со знаком, Гс."""
    dm = h.odefinition_manager
    for k, v in enumerate(m4pi):
        dm.EditMaterial("LiFer%02d" % k, mat_props("LiFer%02d" % k, max(abs(v), 22.0)))
    for b in list(h.boundaries):
        if b.name.startswith("MB"):
            h.oboundary.DeleteBoundaries([b.name])
    for sg in (1, -1):
        objs = [seg_name(k) for k, v in enumerate(m4pi) if (v >= 0) == (sg > 0)]
        if objs:
            h.oboundary.AssignMagneticBias(["NAME:MB%s" % ("p" if sg > 0 else "n"), "IsUniformBias:=", True,
                                            "Bias:=", "%g" % (P["Hin"] * F.OE_TO_AM),
                                            "XAngle:=", "0deg" if sg > 0 else "180deg", "YAngle:=", "0deg",
                                            "ZAngle:=", "0deg", "Objects:=", objs])


def seg_profile(ni):
    a = np.loadtxt(os.path.join(OUT, "Mz_NI%g.txt" % ni))
    z, M = a[:, 0], a[:, 1]
    Lb, ds = P["Lb"], P["Lf"] / NSEG
    return [float(M[(z >= Lb + k * ds - 1e-6) & (z <= Lb + (k + 1) * ds + 1e-6)].mean()) for k in range(NSEG)]


def run(levels):
    h = connect()
    for ni in levels:
        prof = seg_profile(ni)
        set_state(h, prof)
        h.save_project()
        ok = h.analyze_setup("Setup1", cores=8, tasks=1, use_auto_settings=False)
        sw = [n for n in h.existing_analysis_sweeps if n.startswith("Setup1 : Sweep")][0]
        sd = h.post.get_solution_data(EXPRS, setup_sweep_name=sw)
        out = {"NI": ni, "profile_M4pi": prof, "f": [float(x) for x in sd.primary_sweep_values]}
        for e in EXPRS:
            _, re_ = sd.get_expression_data(e, "real"); _, im_ = sd.get_expression_data(e, "imag")
            out[e] = [[float(x), float(y)] for x, y in zip(re_, im_)]
        json.dump(out, open(os.path.join(OUT, "hfss_NI%g.json" % ni), "w"))
        print("NI = %g: готово (%s), профиль 4πMz: %s" % (ni, ok, " ".join("%.0f" % v for v in prof)), flush=True)
    h.save_project()


def smat(d):
    f = np.array(d["f"]); S = np.zeros((len(f), 4, 4), complex)
    for a in (1, 2):
        for i in (1, 2):
            for b in (1, 2):
                for j in (1, 2):
                    v = np.array(d["S(P%d:%d,P%d:%d)" % (a, i, b, j)])
                    S[:, (a - 1) * 2 + i - 1, (b - 1) * 2 + j - 1] = v[:, 0] + 1j * v[:, 1]
    return f, S


def post():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter
    import faraday_ka_post as PP
    ru = lambda x, nd=0: ("%.*f" % (nd, x)).replace(".", ",")
    FMT = FuncFormatter(lambda v, _: ("%g" % v).replace(".", ","))
    root = os.path.join(F.ROOT, "results_faraday_ka")
    f, Sref = smat(json.load(open(os.path.join(root, "mp1.00.json"))))
    ref = np.unwrap(np.angle(PP.cp(Sref)["T_RR"]))
    i0 = int(np.argmin(abs(f - P["f0"])))
    # однородная модель: фаза от m (для сравнения)
    uni = {}
    for fn in glob.glob(os.path.join(root, "m[pn][01].[0-9][0-9].json")):
        d = json.load(open(fn)); _, S = smat(d)
        uni[d["m"]] = np.degrees(np.unwrap(np.angle(PP.cp(S)["T_RR"])) - ref)[i0]
    summ = json.load(open(os.path.join(OUT, "pulse_summary.json")))
    rows, data = [], []
    for fn in sorted(glob.glob(os.path.join(OUT, "hfss_NI*.json")), key=lambda p: float(p.split("NI")[-1][:-5])):
        d = json.load(open(fn)); _, S = smat(d); c = PP.cp(S)
        dphi = np.degrees(np.unwrap(np.angle(c["T_RR"])) - ref)
        ph0 = dphi[i0] - 360 * round(dphi[i0] / 360 + 0.5) if dphi[i0] > 1 else dphi[i0]
        m_eq = summ[str(int(d["NI"])) if str(int(d["NI"])) in summ else str(d["NI"])]["M4pi_mean"] / P["M4pi"]
        il = -20 * np.log10(abs(c["T_RR"][i0]))
        data.append((d["NI"], ph0, m_eq, np.array(d["profile_M4pi"])))
        rows.append("%6g | %12s | %8s | %10s | %s" % (d["NI"], ru(ph0), ru(m_eq, 2), ru(il, 2),
                                                       " ".join("%.0f" % v for v in d["profile_M4pi"])))
    hdr = ["Импульсное управление: рабочий импульс NI после сброса −%g А·вит; фаза на %g ГГц относительно m = +1"
           % (json.load(open(os.path.join(OUT, "setup.json")))["NI_RESET"], P["f0"]),
           "NI, А·вит | Δφ (импульс) | ⟨m⟩     | потери, дБ | 4πMz по отрезкам 2,5 мм, Гс"]
    open(os.path.join(OUT, "pulse_phase.txt"), "w", encoding="utf-8").write("\n".join(hdr + rows) + "\n")
    print("\n".join(hdr + rows))
    setup = json.load(open(os.path.join(OUT, "setup.json")))
    fig, ax = plt.subplots(1, 3, figsize=(17, 4.8))
    # (а) один цикл управления: сброс → рабочий импульс (пример NI = 8 А·вит)
    pts = np.array(setup["pts"]); per = len(pts) // len(setup["LEVELS"])
    k8 = setup["LEVELS"].index(8.0) if 8.0 in setup["LEVELS"] else 2
    cyc = pts[1 + k8 * per - 1: 1 + (k8 + 1) * per]
    tt = (cyc[:, 0] - cyc[0, 0]) / (cyc[-1, 0] - cyc[0, 0]) * 100
    ax[0].plot(tt, cyc[:, 1], "-", lw=2)
    ax[0].axhline(0, color="k", lw=.6)
    ax[0].annotate("сброс −%g А·вит → m = +0,9" % setup["NI_RESET"], (14, -setup["NI_RESET"]), (32, -setup["NI_RESET"] * 0.75),
                   arrowprops=dict(arrowstyle="->"), fontsize=8)
    ax[0].annotate("рабочий импульс +NI\n(здесь 8 А·вит) → m(NI)", (64, 8), (46, -45), arrowprops=dict(arrowstyle="->"),
                   fontsize=8)
    ax[0].set_xlabel("время, % цикла (форма условная; длительность — мкс)"); ax[0].set_ylabel("ток обмотки N·I, А·вит")
    ax[0].set_title("Цикл управления (расчёт Maxwell)"); ax[0].grid(True, alpha=.4)
    # (б) фаза от рабочего импульса + однородная модель при том же ⟨m⟩
    ni = np.array([d[0] for d in data]); ph = np.array([d[1] for d in data]); mm = np.array([d[2] for d in data])
    ax[1].plot(ni, ph, "o-", label="Maxwell (гистерезис) → HFSS, 10 отрезков")
    um = np.array(sorted(uni)); uv = np.array([uni[m] for m in um]); uv = uv - 360 * np.round((uv + (1 - um) * 181) / 360)      # развернуть к ветви Δφ ≈ −(1−m)·181°
    ax[1].plot(ni, np.interp(mm, um, uv), "s--", color="gray", label="однородная модель при том же ⟨m⟩")
    ax[1].set_xlim(-1, 26)
    ax[1].set_xlabel("рабочий импульс N·I, А·вит"); ax[1].set_ylabel("Δφ на 34 ГГц относительно m = +1, °")
    ax[1].set_title("Фаза от импульса тока"); ax[1].grid(True, alpha=.4); ax[1].legend(fontsize=8, loc="upper right")
    for nn, pp in zip(ni, ph):
        if nn <= 24:
            ax[1].annotate(ru(pp) + "°", (nn, pp), (nn + 0.6, pp + 12), fontsize=8)
    for nn, _, _, prof in data:
        zc = P["Lb"] + (np.arange(NSEG) + 0.5) * P["Lf"] / NSEG
        ax[2].step(zc, prof, where="mid", label="N·I = %g" % nn)
    ax[2].set_xlabel("z вдоль стержня, мм"); ax[2].set_ylabel("4πMz, Гс")
    ax[2].set_title("Остаточная намагниченность по длине"); ax[2].grid(True, alpha=.4); ax[2].legend(fontsize=7, ncol=2)
    for a in ax:
        a.xaxis.set_major_formatter(FMT); a.yaxis.set_major_formatter(FMT)
    fig.tight_layout(); fig.savefig(os.path.join(root, "FIG11_pulse.png"), dpi=150)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "build":
        build()
    elif cmd == "run":
        lv = [float(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else \
            json.load(open(os.path.join(OUT, "setup.json")))["LEVELS"]
        run(lv)
    else:
        post()

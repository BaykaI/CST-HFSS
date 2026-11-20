# -*- coding: utf-8 -*-
"""ФВ Фарадея Ka в круглом волноводе Ø6,0 с круглыми фланцами, без поляризаторов (тракт круговой поляризации).
Дизайн FV_krug_flanec в FV_Faraday_Ka34_krug.aedt. Вдоль z:
  P1 | фланец + волновод Ø6 | переход (3 круглые ступени, из perehod_opt.json) | хвостовик ε15 | опора | феррит Lf 26 |
  опора | хвостовик | переход | волновод Ø6 + фланец | P2.
Порты на плоскостях фланцев, по 2 моды H11: :1 E∥x, :2 E∥y. Феррит: 4πMs = pwl($ds_M10, $Tp) (Maxwell, импульс +10 В).
Отчёты: поворот поляризации (|S21| в своей и в перекрёстной моде), фаза круговой волны (набег 0…360°), КСВН.
  faraday_ka_krug_full.py build | sweep | reports"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, r"C:\Users\koste\HFSS\scripts")
import faraday_ka_build as F  # noqa: E402
import faraday_ka_polarizer as PZ  # noqa: E402
from ansys.aedt.core import Hfss  # noqa: E402

ROOT = r"C:\Users\koste\HFSS"
D0 = float(os.environ.get("KR_D0", "6.0"))      # диаметр круглого волновода, мм (6,0 или 6,5)
SUF = "" if abs(D0 - 6.0) < 1e-6 else "%g" % (D0 * 10)
PROJ = os.environ.get("KR_PROJ", os.path.join(ROOT, "FV_Faraday_Ka34_krug%s.aedt" % SUF))
DES = "FV_krug_flanec"
OUT = os.path.join(ROOT, "results_faraday_ka", "krug" + SUF)
U = os.path.join(ROOT, "results_faraday_ka", "unified")
S, LF = 1.45, 26.0
MATS = [("ptfe21", 2.1, 2e-4), ("ro615", 6.15, 2e-3), ("ceramic15", 15.0, 5e-4)]
L_AIR, L_V, L_OP = 5.0, 1.0, 1.0            # волновод Ø6 от фланца, хвостовик ε15, опора
FL = dict(d=20.0, t=3.0, hole=3.2, pcd=14.0)  # круглый фланец (условный): Ø20×3, 4 отв. Ø3,2 на Ø14
BODY, BORE = 13.0, 3.8
Sp = lambda a, i, b, j: "S(P%d:%d,P%d:%d)" % (a, i, b, j)
TRE = "0.5*(re(%s)+re(%s)+im(%s)-im(%s))" % (Sp(2, 1, 1, 1), Sp(2, 2, 1, 2), Sp(2, 1, 1, 2), Sp(2, 2, 1, 1))
TIM = "0.5*(im(%s)+im(%s)-re(%s)+re(%s))" % (Sp(2, 1, 1, 1), Sp(2, 2, 1, 2), Sp(2, 1, 1, 2), Sp(2, 2, 1, 1))
# полное отражение круговой волны на фланце P1: |R·(1, −j)/√2|, R = [[S11xx, S11xy], [S11yx, S11yy]]
G2CP = "0.5*((re({a})+im({b}))^2+(im({a})-re({b}))^2+(re({c})+im({d}))^2+(im({c})-re({d}))^2)".format(
    a=Sp(1, 1, 1, 1), b=Sp(1, 1, 1, 2), c=Sp(1, 2, 1, 1), d=Sp(1, 2, 1, 2))
OVARS = (("TRR_re", TRE), ("TRR_im", TIM), ("Poteri_krug_dB", "-10*log10(TRR_re^2+TRR_im^2)"),
         ("KSVN_vhod", "(1+mag(S(P1:1,P1:1)))/(1-mag(S(P1:1,P1:1)))"),
         ("KSVN_krug", "(1+sqrt(%s))/(1-sqrt(%s))" % (G2CP, G2CP)))


_H = []


def connect():
    if _H:
        return _H[0]
    pid = int(os.environ.get("KR_PID", "0"))
    _H.append(Hfss(project=PROJ, design=DES, solution_type="Modal", version="2024.2", new_desktop=not pid,
                non_graphical=os.environ.get("KR_NG", "1") == "1", close_on_exit=False, aedt_process_id=pid or None,
                remove_lock=True))
    return _H[0]


def nonmodel(md, names):
    for nm in names:
        md.oeditor.ChangeProperty(["NAME:AllTabs", ["NAME:Geometry3DAttributeTab", ["NAME:PropServers", nm],
                                                    ["NAME:ChangedProps", ["NAME:Model", "Value:=", False]]]])


def port(h, name, face, z, hs):
    modes = {}
    for i, (st, en) in enumerate((([-hs, 0], [hs, 0]), ([0, -hs], [0, hs])), 1):
        line = {"Start": ["%.9gmm" % st[0], "%.9gmm" % st[1], "%.9gmm" % z], "End": ["%.9gmm" % en[0], "%.9gmm" % en[1], "%.9gmm" % z]}
        modes["Mode%d" % i] = {"ModeNum": i, "UseIntLine": True, "IntLine": line, "AlignmentGroup": 1, "CharImp": "Zpi"}
    props = {"Faces": [face], "NumModes": 2, "UseLineModeAlignment": True, "DoDeembed": False,
             "RenormalizeAllTerminals": False, "Modes": modes, "ShowReporterFilter": False,
             "ReporterFilter": [True, True], "UseAnalyticAlignment": False}
    h._create_boundary(name, props, "Wave Port")


def dataset(h):
    d = json.load(open(os.path.join(U, "dataset_10V.json")))
    tp = list(d["tp"]); m = [v if abs(v) >= 22 else (22.0 if v >= 0 else -22.0) for v in d["m"]]
    if h.dataset_exists("ds_M10", is_project_dataset=True):
        ds = h.project_datasets["$ds_M10"]; ds.x = tp; ds.y = m; ds.update()
    else:
        h.create_dataset("ds_M10", tp, m, is_project_dataset=True)


def build():
    opt = json.load(open(os.path.join(OUT, "perehod_opt.json")))
    MT = {m[0]: m for m in MATS + [("tmm44", 4.4, 2e-3), ("al2o3_98", 9.8, 1e-4)]}
    mats = [MT[n] for n in opt.get("mats", [m[0] for m in MATS])]
    N = len(mats)
    Dst, Lst = [round(v, 3) for v in opt["x"][:N]], [round(v, 3) for v in opt["x"][N:]]
    h = connect()
    md = h.modeler; md.model_units = "mm"
    names = []
    for grp in ("Solids", "Sheets", "Lines", "Unclassified", "Non Model"):
        try:
            names += list(md.oeditor.GetObjectsInGroup(grp))
        except Exception:
            pass
    if names:
        md.oeditor.Delete(["NAME:Selections", "Selections:=", ",".join(sorted(set(names)))])
    md.refresh_all_ids()
    for b in list(h.boundaries):
        h.oboundary.DeleteBoundaries([b.name])
    for sn in h.setup_names:
        h.delete_setup(sn)
    for nm, e, tg in mats + [("ceramic15", 15.0, 5e-4), ("buf15", F.P["eps_f"], F.P["tgd_f"])]:
        if not h.materials.exists_material(nm):
            m = h.materials.add_material(nm); m.permittivity = e; m.dielectric_loss_tangent = tg
    dataset(h)
    h["$Tp"] = "2"
    pr = F.ferrite_props(1000.0); pr[0] = "NAME:LiFerritePS"; pr[pr.index("saturation_mag:=") + 1] = "pwl($ds_M10, $Tp)*1gauss"
    PZ.ensure_mat(h, "LiFerritePS", pr)
    z = 0.0
    zs = {}

    def cyl(nm, D, L, mat):
        nonlocal z
        o = md.create_cylinder("Z", [0, 0, z], D / 2, L, name=nm, material=mat, num_sides=0)
        zs[nm] = (z, z + L); z += L
        return o

    def box(nm, L, mat):
        nonlocal z
        o = md.create_box([-S / 2, -S / 2, z], [S, S, L], name=nm, material=mat)
        zs[nm] = (z, z + L); z += L
        return o
    cyl("krug1", D0, L_AIR, "vacuum")
    for i, ((nm, _, _), D, L) in enumerate(zip(mats, Dst, Lst), 1):
        cyl("st1_%d" % i, D, L, nm)
    box("vstavka1", L_V, "ceramic15"); box("opora_a", L_OP, "buf15")
    box("ferrite", LF, "LiFerritePS")
    md["ferrite"].material_name = "LiFerritePS"
    box("opora_b", L_OP, "buf15"); box("vstavka2", L_V, "ceramic15")
    for i in range(N, 0, -1):
        cyl("st2_%d" % i, Dst[i - 1], Lst[i - 1], mats[i - 1][0])
    cyl("krug2", D0, L_AIR, "vacuum")
    z_end = z
    # металлизация стержня в расчёте: медь 3 мкм на боковых гранях от хвостовика до хвостовика
    md.refresh_all_ids()
    hs = S / 2; zm0, zm1 = zs["vstavka1"][0], zs["vstavka2"][1]
    fids = [f.id for nm in ("vstavka1", "opora_a", "ferrite", "opora_b", "vstavka2") for f in md[nm].faces
            if (abs(abs(f.center[0]) - hs) < 1e-4 or abs(abs(f.center[1]) - hs) < 1e-4)]
    h.assign_finite_conductivity(fids, material="copper", use_thickness=True, thickness="3um", name="Metall_Cu3um")
    h.oboundary.AssignMagneticBias(["NAME:MB_far", "IsUniformBias:=", True, "Bias:=", "%g" % (F.P["Hin"] * F.OE_TO_AM),
                                    "XAngle:=", "0deg", "YAngle:=", "0deg", "ZAngle:=", "0deg", "Objects:=", ["ferrite"]])
    # порты на плоскостях фланцев
    f1 = md["krug1"].bottom_face_z.id
    f2 = md["krug2"].top_face_z.id
    port(h, "P1", f1, 0.0, 0.45 * D0); port(h, "P2", f2, z_end, 0.45 * D0)
    # --- вид изделия (невычисляемое) ---
    vis = []
    for nm, zf in (("flanec1", 0.0), ("flanec2", z_end - FL["t"])):
        f = md.create_cylinder("Z", [0, 0, zf], FL["d"] / 2, FL["t"], name=nm, material="aluminum")
        cut = [md.create_cylinder("Z", [0, 0, zf], D0 / 2, FL["t"], name=nm + "_ap")]
        for k in range(4):
            a = np.pi / 4 + k * np.pi / 2
            cut.append(md.create_cylinder("Z", [FL["pcd"] / 2 * np.cos(a), FL["pcd"] / 2 * np.sin(a), zf], FL["hole"] / 2,
                                          FL["t"], name=nm + "_h"))
        md.subtract(f, [o.name for o in cut], keep_originals=False)
        md[nm].color = (212, 175, 55); vis.append(nm)
    zb0, zb1 = FL["t"], z_end - FL["t"]
    kb = md.create_box([-BODY / 2, -BODY / 2, zb0], [BODY, BODY, zb1 - zb0], name="korpus", material="aluminum")
    cut = [md.create_cylinder("Z", [0, 0, zb0], D0 / 2, L_AIR - zb0, name="k_k1"),
           md.create_cylinder("Z", [0, 0, z_end - L_AIR], D0 / 2, L_AIR - zb0, name="k_k2"),
           md.create_box([-0.75, -0.75, zm0], [1.5, 1.5, zm1 - zm0], name="k_okno"),
           md.create_cylinder("Z", [0, 0, zm0 + L_V], BORE / 2, zm1 - zm0 - 2 * L_V, name="k_rast")]
    for nm in zs:
        if nm.startswith("st"):
            i = int(nm[-1]) - 1
            cut.append(md.create_cylinder("Z", [0, 0, zs[nm][0]], Dst[i] / 2, zs[nm][1] - zs[nm][0], name="k_" + nm))
    a_in = hs + 0.05; r = a_in + 0.15
    for zz in (zs["ferrite"][0] + 0.2, zs["ferrite"][1] - 0.2):
        cut.append(md.create_cylinder("X", [0, r, zz], 0.3, BODY, name="k_vyvod"))
    md.subtract(kb, [o.name for o in cut], keep_originals=False)
    md.split("korpus", plane="ZX", sides="Both")
    halves = [x for x in md.object_names if x.startswith("korpus")]
    for i, x in enumerate(sorted(halves), 1):
        md[x].color = (212, 175, 55); md[x].transparency = 0.6
    vis += halves
    # обмотка 40 витков Ø0,3 и скобы LiZn
    zf0, zf1 = zs["ferrite"]; pitch = (LF - 0.4) / 40; XL = BODY / 2 + 0.6
    pts = [[XL, r, zf0 + 0.2]]
    for k in range(40):
        for c, (x, y) in enumerate([(r, r), (-r, r), (-r, -r), (r, -r)]):
            pts.append([x, y, zf0 + 0.2 + (k + c / 4) * pitch])
    pts += [[r, r, zf1 - 0.2], [XL, r, zf1 - 0.2]]
    w = md.create_polyline(pts, name="obmotka", material="copper", xsection_type="Circle", xsection_orient="Auto",
                           xsection_width=0.3, xsection_num_seg=8, xsection_bend_type="Corner")
    w.color = (230, 140, 30); vis.append("obmotka")
    a_out = a_in + 0.3; x1 = a_out + 0.05; x2 = x1 + 0.6
    ga, gb = zs["opora_a"], zs["opora_b"]
    for sgn, nm in ((1, "skoba_p"), (-1, "skoba_n")):
        xs = lambda a, b: [min(sgn * a, sgn * b), abs(b - a)]
        parts = [md.create_box([xs(x1, x2)[0], -hs, ga[0] + 0.15], [xs(x1, x2)[1], 2 * hs, gb[1] - ga[0] - 0.3], name=nm),
                 md.create_box([xs(hs, x2)[0], -hs, ga[0] + 0.15], [xs(hs, x2)[1], 2 * hs, ga[1] - ga[0] - 0.3], name=nm + "_1"),
                 md.create_box([xs(hs, x2)[0], -hs, gb[0] + 0.15], [xs(hs, x2)[1], 2 * hs, gb[1] - gb[0] - 0.3], name=nm + "_2")]
        md.unite([o.name for o in parts]); md[nm].color = (40, 110, 200); vis.append(nm)
    tm = 0.02
    mo = md.create_box([-hs - tm, -hs - tm, zm0], [S + 2 * tm, S + 2 * tm, zm1 - zm0], name="metallizaciya", material="copper")
    mi = md.create_box([-hs, -hs, zm0], [S, S, zm1 - zm0], name="metallizaciya_in")
    md.subtract(mo, [mi], keep_originals=False); md["metallizaciya"].color = (240, 200, 60)
    md["metallizaciya"].transparency = 0.55; vis.append("metallizaciya")
    nonmodel(md, vis)
    for nm, c in (("ferrite", (150, 75, 30)), ("opora_a", (150, 75, 30)), ("opora_b", (150, 75, 30)),
                  ("vstavka1", (215, 215, 205)), ("vstavka2", (215, 215, 205))):
        md[nm].color = c
    for nm in zs:
        if nm.startswith("st"):
            md[nm].color = {"1": (235, 235, 235), "2": (205, 225, 240), "3": (170, 200, 230), "4": (140, 180, 220)}[nm[-1]]
        if nm.startswith("krug"):
            md[nm].transparency = 0.85
    for sn in h.setup_names:
        h.delete_setup(sn)
    st = h.create_setup("Setup1")
    st.props["Frequency"] = "34GHz"; st.props["MaximumPasses"] = 12; st.props["MaxDeltaS"] = 0.01
    st.props["MinimumConvergedPasses"] = 2; st.update()
    h.create_linear_count_sweep("Setup1", "GHz", 32, 36, 9, name="Sweep", sweep_type="Discrete", save_fields=False)
    for nm, e in OVARS:
        h.create_output_variable(nm, e)
    h.save_project()
    json.dump(dict(z_end=z_end, zs=zs, D=Dst, L=Lst), open(os.path.join(OUT, "full_build.json"), "w"), indent=1)
    print("построено: длина %.2f мм, ступени D %s, L %s" % (z_end, np.round(Dst, 2), np.round(Lst, 2)), flush=True)


def sweep():
    h = connect()
    for ps in list(h.parametrics.setups):
        ps.delete()
    ps = h.parametrics.add("$Tp", 0, 6, 0.5, variation_type="LinearStep", name="Krivaya_Tp_0_6")
    ps.props["Sim. Setups"] = ["Setup1"]; ps.update()
    print("решено:", h.analyze_setup("Krivaya_Tp_0_6", cores=8, tasks=1, use_auto_settings=False), flush=True)
    h["$Tp"] = "2"
    print("номинал:", h.analyze_setup("Setup1", cores=8, tasks=1, use_auto_settings=False), flush=True)
    h.save_project()


def reports():
    h = connect()
    sw = [n for n in h.existing_analysis_sweeps if n.startswith("Setup1 : Sweep")][0]
    sd = h.post.get_solution_data(["TRR_re", "TRR_im"], setup_sweep_name=sw, variations={"$Tp": ["0"], "Freq": ["All"]})
    f = [float(x) for x in sd.primary_sweep_values]
    for nm, e in (("ds_ref_re", "TRR_re"), ("ds_ref_im", "TRR_im")):
        y = [float(v) for v in sd.get_expression_data(e)[1]]
        if h.dataset_exists(nm, is_project_dataset=False):
            dd = h.design_datasets[nm]; dd.x = f; dd.y = y; dd.update()
        else:
            h.create_dataset(nm, f, y, is_project_dataset=False, x_unit="GHz")
    for r in list(h.post.all_report_names):
        h.post.delete_report(r)
    for nm, e in OVARS[3:] + (("dphi", "atan2(TRR_im*pwl(ds_ref_re,Freq)-TRR_re*pwl(ds_ref_im,Freq), TRR_re*pwl(ds_ref_re,Freq)+TRR_im*pwl(ds_ref_im,Freq))"),
                  ("Nabeg_fazy_grad", "if(dphi<-0.001, dphi+2*pi, dphi)*180/pi")):
        try:
            h.ooutput_variable.DeleteOutputVariable(nm)
        except Exception:
            pass
        h.create_output_variable(nm, e)
    nom = {"$Tp": ["Nominal"]}
    allt = {"$Tp": ["All"], "Freq": ["34GHz"]}
    h.post.create_report(["mag(S(P2:1,P1:1))", "mag(S(P2:2,P1:1))"], setup_sweep_name=sw, variations=allt,
                         primary_sweep_variable="$Tp", plot_name="1_Povorot_polyarizacii_S21_ot_Tp_34GHz")
    h.post.create_report(["Nabeg_fazy_grad"], setup_sweep_name=sw, variations={"$Tp": ["All"], "Freq": ["32GHz", "34GHz", "36GHz"]},
                         primary_sweep_variable="$Tp", plot_name="2_Nabeg_fazy_krugovoi_volny_ot_Tp")
    h.post.create_report(["Nabeg_fazy_grad"], setup_sweep_name=sw, variations=dict(nom, Freq=["32GHz", "34GHz", "36GHz"]),
                         primary_sweep_variable="Freq", plot_type="Data Table", plot_name="3_Nabeg_fazy_seichas_tablica")
    h.post.create_report(["mag(S(P2:1,P1:1))", "mag(S(P2:2,P1:1))", "Poteri_krug_dB"], setup_sweep_name=sw,
                         variations=dict(nom, Freq=["34GHz"]), primary_sweep_variable="Freq", plot_type="Data Table",
                         plot_name="4_S21_seichas_tablica")
    h.post.create_report(["KSVN_krug", "KSVN_vhod"], setup_sweep_name=sw, variations=dict(nom, Freq=["All"]),
                         primary_sweep_variable="Freq", plot_name="5_KSVN_flanca_seichas")
    h.post.create_report(["KSVN_krug"], setup_sweep_name=sw, variations={"$Tp": ["All"], "Freq": ["32GHz", "34GHz", "36GHz"]},
                         primary_sweep_variable="$Tp", plot_name="6_KSVN_krugovoi_volny_ot_Tp")
    res = {}
    for fr in (32, 34, 36):
        sd = h.post.get_solution_data(["Nabeg_fazy_grad", "mag(S(P2:1,P1:1))", "mag(S(P2:2,P1:1))", "KSVN_vhod", "KSVN_krug", "Poteri_krug_dB"],
                                      setup_sweep_name=sw, variations={"$Tp": ["All"], "Freq": ["%gGHz" % fr]},
                                      primary_sweep_variable="$Tp")
        tp = [float(x) for x in sd.primary_sweep_values]
        res[fr] = {k: [float(v) for v in sd.get_expression_data(k)[1]] for k in
                   ("Nabeg_fazy_grad", "mag(S(P2:1,P1:1))", "mag(S(P2:2,P1:1))", "KSVN_vhod", "KSVN_krug", "Poteri_krug_dB")}
        res[fr]["tp"] = tp
    json.dump(res, open(os.path.join(OUT, "faza_krug.json"), "w"), indent=1)
    for r in h.post.all_report_names:
        h.post.export_report_to_jpg(OUT, r)
    h.save_project()
    r34 = res[34]
    for i, t in enumerate(r34["tp"]):
        print("Tp %4.1f: |S21 xx| %.3f |S21 yx| %.3f  набег %5.0f°  КСВН лин. %.2f круг. %.2f" % (t, r34["mag(S(P2:1,P1:1))"][i],
              r34["mag(S(P2:2,P1:1))"][i], r34["Nabeg_fazy_grad"][i], r34["KSVN_vhod"][i], r34["KSVN_krug"][i]), flush=True)


if __name__ == "__main__":
    for cmd in sys.argv[1:]:
        {"build": build, "sweep": sweep, "reports": reports}[cmd]()

# -*- coding: utf-8 -*-
"""Фазовращатель Фарадея Ka как отдельный прибор для волноводного тракта 7,2×3,4 (фланцы ГОСТ 13317-89, черт. 28):
дизайн PS_flange34 в Faraday_PS_Ka34.aedt (HFSS).
Вдоль z: порт P1 | фланец □26×3 (4 отв. Ø3,5 на 16×17) + волновод 7,2×3,4 L_WG | переход L_T: стенки сужаются
7,2×3,4 → 1,45×1,45, внутри клин ε15 от острия до полного сечения | буфер | поляризатор КФПП Lp (поперечное поле
2 кЭ под ±45° к E) | зазор | участок Фарадея Lf 26 (LiFerritePS, 4πMs = $M4pi, подмагничивание +z) | зазор |
поляризатор | буфер | переход | волновод + фланец | порт P2. Порты — волноводные, мода TE10 (E ∥ y).
Фазовый сдвиг = arg S21(состояние) − arg S21(после сброса), по датасету опорного состояния.
  faraday_ka_ps_flange.py build <pin> <pout> | polcheck | sweep <M_ref> <M_tgt> | report"""
import json
import os
import sys

os.environ.setdefault("FPS_SET", '{"Lf":26}')
import numpy as np  # noqa: E402

sys.path.insert(0, r"C:\Users\koste\HFSS\scripts")
import faraday_ka_build as F  # noqa: E402
import faraday_ka_polarizer as PZ  # noqa: E402
from ansys.aedt.core import Hfss  # noqa: E402

DES = "PS_flange34"
OUT = os.path.join(F.ROOT, "results_faraday_ka", "ps_flange")
os.makedirs(OUT, exist_ok=True)
P = F.P
A_WG, B_WG = 7.2, 3.4
L_WG, L_T, L_BUF, L_GAP = 3.0, 20.0, 1.0, 1.0
BODY = 13.0                        # сечение корпуса, мм
BORE = 3.8                         # расточка под стержень с обмоткой и скобами
L_WR0 = 4.0                        # волновод 7,2×3,4 от плоскости фланца до первой ступени
# ступени трансформатора (от волновода к стержню): a, b, материал, λg/4 на 34 ГГц
SEC = [(4.0, 2.15, "ptfe21", 2.34), (2.6, 1.6, "tmm44", 1.79), (2.2, 1.35, "ro615", 1.51)]
KL = float(os.environ.get("FPS_KL", "1.0"))  # общий множитель длин ступеней
L_WR = 6.0                         # отрезок волновода 7,2×3,4 от плоскости фланца до стенки (в нём λ/4-уступ)
WM0, LM0 = 3.0, 1.0                # начальные ширина и длина λ/4-уступа, мм (подбираются)
LP = 7.449
FL = dict(side=26.0, t=3.0, hole=3.5, hx=16.0, hy=17.0)
H_POL = 2000.0                     # Э
POL = os.environ.get("FPS_POL") == "1"   # по умолчанию — «чистый» фазовращатель без поляризаторов


def connect():
    pid = int(os.environ.get("FPS_HPID", "0"))
    return Hfss(project=F.PROJ, design=DES, version="2024.2", non_graphical=False, new_desktop=False,
                solution_type="Modal", close_on_exit=False, remove_lock=True, aedt_process_id=pid or None)


def rect(md, z, a, b, name):
    return md.create_rectangle("XY", [-a / 2, -b / 2, z], [a, b], name=name)


def frustum(md, z0, a0, b0, z1, a1, b1, name, mat):
    s0 = rect(md, z0, a0, b0, name); s1 = rect(md, z1, a1, b1, name + "_e")
    md.connect([s0.name, s1.name])
    o = md[name]; o.material_name = mat
    return o


def bias(h, name, objs, ang):
    h.oboundary.AssignMagneticBias(["NAME:" + name, "IsUniformBias:=", True, "Bias:=", "%g" % (H_POL * F.OE_TO_AM),
                                    "XAngle:=", "0deg", "YAngle:=", "90deg", "ZAngle:=", "%gdeg" % ang, "Objects:=", objs])


def build(pin, pout, m_ref=2376.0):
    h = connect()
    md = h.modeler
    md.model_units = "mm"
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
    s, Lf = P["s"], P["Lf"]
    h["$M4pi"] = "%ggauss" % abs(m_ref)          # модуль; знак — направлением подмагничивания
    if not h.materials.exists_material("buf15"):
        b = h.materials.add_material("buf15"); b.permittivity = P["eps_f"]; b.dielectric_loss_tangent = P["tgd_f"]
    for nm, e, tg in (("ptfe21", 2.1, 2e-4), ("tmm44", 4.4, 2e-3), ("ro615", 6.15, 2e-3)):
        if not h.materials.exists_material(nm):
            mm = h.materials.add_material(nm); mm.permittivity = e; mm.dielectric_loss_tangent = tg
    if not h.materials.exists_material("ceramic15"):
        c = h.materials.add_material("ceramic15"); c.permittivity = 15.0; c.dielectric_loss_tangent = 5e-4
    PZ.ensure_mat(h, "LiFerriteSat", PZ.sat_props())
    pr = F.ferrite_props(1000.0); pr[0] = "NAME:LiFerritePS"; pr[pr.index("saturation_mag:=") + 1] = "$M4pi"
    PZ.ensure_mat(h, "LiFerritePS", pr)
    z = 0.0
    secs = []                                   # (имя, z0, z1)

    def box(nm, L, mat, a=s, b=s):
        nonlocal z
        o = md.create_box([-a / 2, -b / 2, z], [a, b, L], name=nm, material=mat)
        secs.append((nm, z, z + L)); z += L
        return o
    # переход по US 3982213 (Smith, Soong, 1976): λ/4-уступ того же феррита на всю высоту волновода B, без металлизации,
    # в конце отрезка волновода 7,2×3,4; затем торцевая стенка и металлизированный стержень
    z_t0 = z
    box("wg1", L_WR0, "vacuum", A_WG, B_WG)
    for i, (a_, b_, mat, lq) in enumerate(SEC):            # ступенчатый трансформатор: заполненные отрезки волновода
        box("st1_%d" % (i + 1), KL * lq, mat, a_, b_)
    box("buf_a", L_BUF, "ceramic15")
    pol1 = box("pol_in", LP, "LiFerriteSat") if POL else None
    box("opora_a", L_GAP, "buf15")             # феррит: опорный участок под ножку скобы (на СВЧ — без гиротропии)
    fer = box("ferrite", Lf, "LiFerritePS")
    box("opora_b", L_GAP, "buf15")
    pol2 = box("pol_out", LP, "LiFerriteSat") if POL else None
    box("buf_b", L_BUF, "ceramic15")
    for i, (a_, b_, mat, lq) in reversed(list(enumerate(SEC))):
        box("st2_%d" % (i + 1), KL * lq, mat, a_, b_)
    box("wg2", L_WR0, "vacuum", A_WG, B_WG)
    z_end = z
    for o, mat in ((pol1, "LiFerriteSat"), (pol2, "LiFerriteSat"), (fer, "LiFerritePS")):
        if o is not None:
            o.material_name = mat
    # фланцы (металл, для конструкции; поле внутри волновода)
    for nm, zf in (("flange1", 0.0), ("flange2", z_end - FL["t"])):
        f = md.create_box([-FL["side"] / 2, -FL["side"] / 2, zf], [FL["side"], FL["side"], FL["t"]], name=nm, material="pec")
        holes = [md.create_cylinder("Z", [sx * FL["hx"] / 2, sy * FL["hy"] / 2, zf], FL["hole"] / 2, FL["t"],
                                    name=nm + "_h%d%d" % (i, j)) for i, sx in enumerate((-1, 1)) for j, sy in enumerate((-1, 1))]
        ap = md.create_box([-A_WG / 2, -B_WG / 2, zf], [A_WG, B_WG, FL["t"]], name=nm + "_ap")
        md.subtract(f, [o.name for o in holes] + [ap.name], keep_originals=False)
        f.color = (190, 190, 200)
    # обмотка и скобы — снаружи металлизации, на СВЧ не влияют: невычисляемые объекты (Model = False), для вида
    zs = {nm: (a, b) for nm, a, b in secs}
    hs = s / 2; a_in = hs + 0.05; a_out = a_in + 0.3; x1 = a_out + 0.05; x2 = x1 + 0.6
    r = a_in + 0.15
    zf0, zf1 = zs["ferrite"]
    pitch = (Lf - 0.4) / 40
    XL = BODY / 2 + 0.6                          # выводы выходят за корпус
    pts = [[XL, r, zf0 + 0.2]]
    for k in range(40):
        for c, (x, y) in enumerate([(r, r), (-r, r), (-r, -r), (r, -r)]):
            pts.append([x, y, zf0 + 0.2 + (k + c / 4) * pitch])
    pts += [[r, r, zf1 - 0.2], [XL, r, zf1 - 0.2]]
    wire = md.create_polyline(pts, name="obmotka", material="copper", xsection_type="Circle", xsection_orient="Auto",
                              xsection_width=0.3, xsection_num_seg=8, xsection_bend_type="Corner")
    wire.color = (230, 140, 30)
    nonmodel = ["obmotka"]
    ga, gb = zs["opora_a"], zs["opora_b"]
    for sgn, nm in ((1, "skoba_p"), (-1, "skoba_n")):
        xs = lambda a, b: [min(sgn * a, sgn * b), abs(b - a)]
        parts = [md.create_box([xs(x1, x2)[0], -hs, ga[0] + 0.15], [xs(x1, x2)[1], 2 * hs, gb[1] - ga[0] - 0.3], name=nm, material="vacuum"),
                 md.create_box([xs(hs, x2)[0], -hs, ga[0] + 0.15], [xs(hs, x2)[1], 2 * hs, ga[1] - ga[0] - 0.3], name=nm + "_1", material="vacuum"),
                 md.create_box([xs(hs, x2)[0], -hs, gb[0] + 0.15], [xs(hs, x2)[1], 2 * hs, gb[1] - gb[0] - 0.3], name=nm + "_2", material="vacuum")]
        md.unite([o.name for o in parts])
        md[nm].color = (40, 110, 200)
        nonmodel.append(nm)
    for nm in nonmodel:
        md.oeditor.ChangeProperty(["NAME:AllTabs", ["NAME:Geometry3DAttributeTab", ["NAME:PropServers", nm],
                                                    ["NAME:ChangedProps", ["NAME:Model", "Value:=", False]]]])
    # корпус (металл, невычисляемый — СВЧ-тракт задан металлизацией и каналами): между фланцами; каналы 7,2×3,4 до уступов,
    # торцевые стенки 1 мм с окном 1,5×1,5 под хвостовик вставки, расточка Ø3,8 под стержень с обмоткой и скобами,
    # 2 отверстия Ø0,6 под выводы обмотки
    zb0, zb1 = FL["t"], z_end - FL["t"]
    kb = md.create_box([-BODY / 2, -BODY / 2, zb0], [BODY, BODY, zb1 - zb0], name="korpus", material="aluminum")
    zr0 = zs["buf_a"][0]                                   # начало стержня (хвостовик вставки)
    cut = [md.create_box([-A_WG / 2, -B_WG / 2, zb0], [A_WG, B_WG, L_WR0 - zb0], name="k_wg1"),
           md.create_box([-A_WG / 2, -B_WG / 2, z_end - L_WR0], [A_WG, B_WG, L_WR0 - zb0], name="k_wg2"),
           md.create_box([-0.75, -0.75, zr0], [1.5, 1.5, z_end - 2 * zr0], name="k_okno"),
           md.create_cylinder("Z", [0, 0, zr0 + L_BUF], BORE / 2, z_end - 2 * (zr0 + L_BUF), name="k_rast")]
    for nm, a0_, b0_ in [(n, None, None) for n in zs if n.startswith("st")]:
        za, zb_ = zs[nm]
        a_, b_ = [(a, b) for (a, b, _, _) in SEC][int(nm[-1]) - 1]
        cut.append(md.create_box([-a_ / 2, -b_ / 2, za], [a_, b_, zb_ - za], name="k_" + nm))
    for zz in (zs["ferrite"][0] + 0.2, zs["ferrite"][1] - 0.2):
        cut.append(md.create_cylinder("X", [0, r, zz], 0.3, BODY, name="k_vyvod"))
    md.subtract(kb, [o.name for o in cut], keep_originals=False)
    md.oeditor.ChangeProperty(["NAME:AllTabs", ["NAME:Geometry3DAttributeTab", ["NAME:PropServers", "korpus"],
                                                ["NAME:ChangedProps", ["NAME:Model", "Value:=", False]]]])
    # вид готового изделия: корпус из двух половин (разъём по XZ), винты М1,6, проходные изоляторы с штырями выводов
    nm_split = md.split("korpus", plane="ZX", sides="Both")
    halves = [x for x in md.object_names if x.startswith("korpus")]
    for x in halves:
        md.oeditor.ChangeProperty(["NAME:AllTabs", ["NAME:Geometry3DAttributeTab", ["NAME:PropServers", x],
                                                    ["NAME:ChangedProps", ["NAME:Model", "Value:=", False]]]])
        md[x].color = (212, 175, 55); md[x].transparency = 0.0
    if len(halves) == 2:
        md[halves[0]].name = "korpus_polovina1"; md[halves[1]].name = "korpus_polovina2"
    vint = []
    for zz in (zb0 + 4.0, (zb0 + zb1) / 2, zb1 - 4.0):
        for xx in (-4.5, 4.5):
            vint.append(md.create_cylinder("Y", [xx, BODY / 2, zz], 1.4, 1.0, name="vint", material="steel_stainless").name)
            hx = md.create_box([xx - 0.8, BODY / 2 + 0.75, zz - 0.15], [1.6, 0.3, 0.3], name="shlic")
            md.subtract(vint[-1], [hx.name], keep_originals=False)
    viv = []
    for zz in (zs["ferrite"][0] + 0.2, zs["ferrite"][1] - 0.2):
        viv.append(md.create_cylinder("X", [BODY / 2, r, zz], 0.9, 1.2, name="izolyator", material="Teflon (tm)").name)
        viv.append(md.create_cylinder("X", [BODY / 2 + 1.2, r, zz], 0.3, 2.5, name="shtyr", material="copper").name)
    for x in vint + viv:
        md.oeditor.ChangeProperty(["NAME:AllTabs", ["NAME:Geometry3DAttributeTab", ["NAME:PropServers", x],
                                                    ["NAME:ChangedProps", ["NAME:Model", "Value:=", False]]]])
    for x in vint:
        md[x].color = (110, 110, 115)
    for x in viv:
        md[x].color = (245, 245, 240) if x.startswith("izol") else (230, 190, 60)
    for fl in ("flange1", "flange2"):
        md[fl].color = (212, 175, 55); md[fl].transparency = 0.0
    # керамическая вставка = λ/4-уступ + хвостовик 1,45×1,45 (одна деталь)
    md["buf_a"].name = "vstavka1"; md["buf_b"].name = "vstavka2"     # хвостовики ε15 (металлизированы)
    for nm in zs:
        if nm.startswith("st"):
            md[nm].color = {"1": (235, 235, 235), "2": (190, 215, 235), "3": (150, 190, 225)}[nm[-1]]
    # металлизация (вид): оболочка 0,02 мм по боковым граням от стенки до стенки — хвостовики вставок, опоры, Фарадей;
    # на уступах её нет. Невычисляемый объект: в расчёте металлизацию даёт граница PEC
    tmet = 0.02
    zm0, zm1 = zs["buf_a"][0], zs["buf_b"][1]
    mo = md.create_box([-hs - tmet, -hs - tmet, zm0], [s + 2 * tmet, s + 2 * tmet, zm1 - zm0], name="metallizaciya", material="copper")
    mi = md.create_box([-hs, -hs, zm0], [s, s, zm1 - zm0], name="metallizaciya_in", material="copper")
    md.subtract(mo, [mi], keep_originals=False)
    md.oeditor.ChangeProperty(["NAME:AllTabs", ["NAME:Geometry3DAttributeTab", ["NAME:PropServers", "metallizaciya"],
                                                ["NAME:ChangedProps", ["NAME:Model", "Value:=", False]]]])
    md["metallizaciya"].color = (240, 200, 60); md["metallizaciya"].transparency = 0.55
    # металлизация в расчёте: конечная проводимость, медь 3 мкм, на боковых гранях стержня от стенки до стенки
    md.refresh_all_ids()
    fids = []
    for nm in ("vstavka1", "opora_a", "ferrite", "opora_b", "vstavka2"):
        for f in md[nm].faces:
            cx, cy, cz = f.center
            if (abs(abs(cx) - hs) < 1e-4 or abs(abs(cy) - hs) < 1e-4) and zm0 - 1e-6 <= cz <= zm1 + 1e-6:
                fids.append(f.id)
    h.assign_finite_conductivity(fids, material="copper", use_thickness=True, thickness="3um", name="Metall_Cu3um")
    print("граней металлизации:", len(fids), flush=True)
    # цвета
    for nm in ("vstavka1", "vstavka2"):
        md[nm].color = (215, 215, 205)              # керамика ε15
    for nm in ("opora_a", "opora_b"):
        md[nm].color = (150, 75, 30)                # тот же ферритовый брус, что и участок Фарадея (одна деталь)
    for nm in ():
        md[nm].color = (170, 170, 170)
    md["ferrite"].color = (150, 75, 30)
    if POL:
        md["pol_in"].color = (120, 60, 170); md["pol_out"].color = (120, 60, 170)
    for nm in ("wg1", "wg2"):
        md[nm].transparency = 0.8
    # порты TE10, линия интегрирования ∥ y
    md.refresh_all_ids()
    for name, obj, zf in (("P1", "wg1", 0.0), ("P2", "wg2", z_end)):
        face = [f.id for f in md[obj].faces if abs(f.center[2] - zf) < 1e-6][0]
        h.wave_port(face, integration_line=[[0, -B_WG / 2, zf], [0, B_WG / 2, zf]], modes=1, name=name,
                    renormalize=False)
    # подмагничивание: Фарадей +z; поляризаторы — поперечно, под углом pin/pout к оси x
    h.oboundary.AssignMagneticBias(["NAME:MB_far", "IsUniformBias:=", True, "Bias:=", "%g" % (P["Hin"] * F.OE_TO_AM),
                                    "XAngle:=", "180deg" if m_ref < 0 else "0deg", "YAngle:=", "0deg", "ZAngle:=", "0deg",
                                    "Objects:=", ["ferrite"]])
    if POL:
        bias(h, "MB_pin", ["pol_in"], pin)
        bias(h, "MB_pout", ["pol_out"], pout)
    st = h.create_setup("Setup1")
    st.props["Frequency"] = "34GHz"; st.props["MaximumPasses"] = 14; st.props["MaxDeltaS"] = 0.01
    st.props["MinimumConvergedPasses"] = 2; st.update()
    if os.environ.get("FPS_FAST"):              # подбор перехода: дискретно 9 точек
        h.create_linear_count_sweep("Setup1", "GHz", 32, 36, 9, name="Sweep", sweep_type="Discrete", save_fields=False)
    else:
        h.create_linear_count_sweep("Setup1", "GHz", 32, 36, 41, name="Sweep", sweep_type="Interpolating", save_fields=False)
    h.save_project()
    json.dump(dict(pin=pin, pout=pout, length=z_end, z_taper=z_t0, m_ref=m_ref), open(os.path.join(OUT, "build.json"), "w"))
    print("построено: %s, длина %.2f мм, k = %g, %s" % (DES, z_end, KL, "поляризаторы %g°/%g°" % (pin, pout) if POL else "без поляризаторов"), flush=True)


def polcheck():
    h = connect()
    ok = h.analyze_setup("Setup1", cores=8, tasks=1, use_auto_settings=False)
    sw = [n for n in h.existing_analysis_sweeps if n.startswith("Setup1 : Sweep")][0]
    sd = h.post.get_solution_data(["dB(S(P2,P1))", "dB(S(P1,P1))"], setup_sweep_name=sw)
    f = np.array(sd.primary_sweep_values, float)
    s21 = np.array(sd.get_expression_data("dB(S(P2,P1))")[1], float); s11 = np.array(sd.get_expression_data("dB(S(P1,P1))")[1], float)
    b = json.load(open(os.path.join(OUT, "build.json")))
    res = dict(b, f=f.tolist(), s21=s21.tolist(), s11=s11.tolist())
    json.dump(res, open(os.path.join(OUT, "polcheck_%g_%g.json" % (b["pin"], b["pout"])), "w"))
    for ff in (32, 34, 36):
        i = int(np.argmin(abs(f - ff)))
        print("%s: %g ГГц |S21| %.2f дБ, |S11| %.1f дБ" % (ok, ff, s21[i], s11[i]), flush=True)


def sweep(m_ref, m_tgt):
    assert m_ref * m_tgt > 0, "опорное и целевое состояния должны быть одного знака (одно направление подмагничивания)"
    m_ref, m_tgt = abs(m_ref), abs(m_tgt)
    h = connect()
    for ps in list(h.parametrics.setups):
        ps.delete()
    npts = int(os.environ.get("FPS_NPTS", "2"))
    sw = h.parametrics.add("$M4pi", min(m_ref, m_tgt), max(m_ref, m_tgt), npts, variation_type="LinearCount", name="Sweep_M")
    sw.props["Sim. Setups"] = ["Setup1"]; sw.update()
    json.dump(dict(M_ref=m_ref, M_target=m_tgt), open(os.path.join(OUT, "sweep.json"), "w"))
    ok = h.analyze_setup("Sweep_M", cores=8, tasks=1, use_auto_settings=False)
    print("решено:", ok, flush=True)
    h.save_project()


def report():
    h = connect()
    c = json.load(open(os.path.join(OUT, "sweep.json")))
    sw = [n for n in h.existing_analysis_sweeps if n.startswith("Setup1 : Sweep")][0]
    ref = {"$M4pi": ["%ggauss" % c["M_ref"]], "Freq": ["All"]}
    sd = h.post.get_solution_data(["re(S(P2,P1))", "im(S(P2,P1))"], setup_sweep_name=sw, variations=ref)
    f = [float(x) for x in sd.primary_sweep_values]
    for nm, e in (("ds_ref_re", "re(S(P2,P1))"), ("ds_ref_im", "im(S(P2,P1))")):
        y = [float(v) for v in sd.get_expression_data(e)[1]]
        if h.dataset_exists(nm, is_project_dataset=False):
            h.design_datasets[nm].delete()
        h.create_dataset(nm, f, y, is_project_dataset=False, x_unit="GHz")
    expr = ("atan2(im(S(P2,P1))*pwl(ds_ref_re,Freq)-re(S(P2,P1))*pwl(ds_ref_im,Freq),"
            " re(S(P2,P1))*pwl(ds_ref_re,Freq)+im(S(P2,P1))*pwl(ds_ref_im,Freq))*180/pi")
    try:
        h.ooutput_variable.DeleteOutputVariable("dphi")
    except Exception:
        pass
    h.create_output_variable("dphi", expr)
    for r in list(h.post.all_report_names):
        h.post.delete_report(r)
    allv = {"$M4pi": ["All"], "Freq": ["All"]}
    h.post.create_report(["ang_deg(S(P2,P1))"], setup_sweep_name=sw, variations=allv, primary_sweep_variable="Freq",
                         plot_name="Raznost_faz_vhod_vyhod_S21_grad")
    h.post.create_report(["dphi"], setup_sweep_name=sw, variations={"$M4pi": ["%ggauss" % c["M_target"]], "Freq": ["All"]},
                         primary_sweep_variable="Freq", plot_name="Fazovyi_sdvig_otnositelno_sbrosa_grad")
    h.post.create_report(["dB(S(P2,P1))", "dB(S(P1,P1))"], setup_sweep_name=sw, variations=allv,
                         primary_sweep_variable="Freq", plot_name="S21_S11_dB")
    h.post.create_report(["mag(S(P2,P1))", "ang_deg(S(P2,P1))"], setup_sweep_name=sw,
                         variations={"$M4pi": ["All"], "Freq": ["34GHz"]}, primary_sweep_variable="$M4pi",
                         plot_name="S21_ot_namagnichennosti_34GGc")
    h.post.create_report(["ang_deg(S(P2,P1))", "dphi", "dB(S(P2,P1))", "dB(S(P1,P1))"], setup_sweep_name=sw,
                         variations={"$M4pi": ["All"], "Freq": ["32GHz", "34GHz", "36GHz"]},
                         primary_sweep_variable="Freq", plot_type="Data Table", plot_name="Tablica_32_34_36GGc")
    sd = h.post.get_solution_data(["dphi", "dB(S(P2,P1))", "dB(S(P1,P1))"], setup_sweep_name=sw,
                                  variations={"$M4pi": ["%ggauss" % c["M_target"]], "Freq": ["All"]})
    fq = np.array(sd.primary_sweep_values, float)
    d = np.array(sd.get_expression_data("dphi")[1], float)
    s21 = np.array(sd.get_expression_data("dB(S(P2,P1))")[1], float); s11 = np.array(sd.get_expression_data("dB(S(P1,P1))")[1], float)
    json.dump(dict(c, f=fq.tolist(), dphi=d.tolist(), s21=s21.tolist(), s11=s11.tolist()),
              open(os.path.join(OUT, "result.json"), "w"), indent=1)
    for ff in (32, 34, 36):
        i = int(np.argmin(abs(fq - ff)))
        print("%g ГГц: сдвиг %.1f°, |S21| %.2f дБ, |S11| %.1f дБ" % (ff, d[i], s21[i], s11[i]), flush=True)
    h.save_project()



def optmatch(wm_list, lm_list):
    """Подбор λ/4-уступа: параметрический wm × Lm при почти размагниченном феррите (без поворота поляризации)."""
    h = connect()
    h["$M4pi"] = "22gauss"
    for ps in list(h.parametrics.setups):
        ps.delete()
    sw = h.parametrics.add("wm", wm_list[0], wm_list[-1], len(wm_list), variation_type="LinearCount", name="Opt_match")
    sw.add_variation("Lm", lm_list[0], lm_list[-1], len(lm_list), variation_type="LinearCount")
    sw.props["Sim. Setups"] = ["Setup1"]; sw.update()
    ok = h.analyze_setup("Opt_match", cores=int(os.environ.get("FPS_CORES", "6")), tasks=1, use_auto_settings=False)
    print("решено:", ok, flush=True)
    swn = [n for n in h.existing_analysis_sweeps if n.startswith("Setup1 : Sweep")][0]
    res = []
    for wv in np.linspace(wm_list[0], wm_list[-1], len(wm_list)):
        for lv in np.linspace(lm_list[0], lm_list[-1], len(lm_list)):
            sd = h.post.get_solution_data(["dB(S(P1,P1))", "dB(S(P2,P1))"], setup_sweep_name=swn,
                                          variations={"wm": ["%gmm" % wv], "Lm": ["%gmm" % lv], "$M4pi": ["22gauss"], "Freq": ["All"]})
            if not sd:
                continue
            s11 = np.array(sd.get_expression_data("dB(S(P1,P1))")[1], float)
            s21 = np.array(sd.get_expression_data("dB(S(P2,P1))")[1], float)
            res.append(dict(wm=float(wv), Lm=float(lv), s11max=float(s11.max()), s21min=float(s21.min()), s11=s11.tolist()))
    res.sort(key=lambda r: r["s11max"])
    json.dump(res, open(os.path.join(OUT, "optmatch.json"), "w"), indent=1)
    for r in res[:6]:
        print("wm %.2f Lm %.2f: |S11| макс %.1f дБ, |S21| мин %.2f дБ" % (r["wm"], r["Lm"], r["s11max"], r["s21min"]), flush=True)
    h.save_project()


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "build":
        build(float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]) if len(sys.argv) > 4 else 2376.0)
    elif cmd == "optmatch":
        optmatch([float(x) for x in sys.argv[2].split(",")], [float(x) for x in sys.argv[3].split(",")])
    elif cmd == "polcheck":
        polcheck()
    elif cmd == "sweep":
        sweep(float(sys.argv[2]), float(sys.argv[3]))
    else:
        report()

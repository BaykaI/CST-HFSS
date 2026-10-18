# -*- coding: utf-8 -*-
"""Реверс ГНСС-антенны заказчика (фото 18.10.2026, C:\\WORK\\gnss_helix\\photo): цилиндрическая спираль правой навивки
на печатном каркасе над круглым экраном с N-разъёмом, обтекатель «пуля».

Оси: z = 0 - верхняя поверхность экрана, ось каркаса - ось z. Провод PEC по оси паза на радиусе R
(= наружный радиус каркаса), начало витка z0 при phi = 180 град, правая навивка (RHCP вдоль +z).
Питание (предварительно, уточняется у заказчика): коаксиальный ввод 50 Ом сквозь экран под началом спирали,
вертикальный провод от экрана до начала витка; волноводный порт на конце коаксиала.
Обработка - из C:\\WORK\\array_restore\\model\\elem_C\\ecore.py (зонды дальнего поля -> AR, G RHCP широкополосно).

Размеры по фото (штангенциркуль): экран D101,9; каркас D50,42; верх каркаса - низ экрана 42,94;
верх верхнего витка - низ экрана 36,92; шаг витков 8,3; глубиномер: высота каркаса над экраном ~37,3
=> толщина экрана ~5,6; провод ~D1,0 (по пикселям)."""
import json
import math
import shutil
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, r"C:\WORK\array_restore\model\elem_C")
import ecore as E  # noqa: E402  (обработка ДН, зонды, полосы)

ROOT = Path(r"C:\WORK\gnss_helix")
RUNS = ROOT / "runs"
GNSS = (1.5, 1.8)                      # рабочая полоса (заказчик, 18.10.2026)
E.TEL = GNSS                           # summarize() в ecore считает «полосу телеметрии» - здесь ГНСС L1

DEF = dict(
    tag="test",
    # спираль
    R=25.21, rw=0.625, z0=2.5, pitch=7.5, nt=3.0,
    # ввод: "direct" - вертикально от экрана в начало витка; "kraus" - жила в отверстии экрана на радиусе rf (фото 9),
    # вверх до hl, радиально к каркасу, дуга dlow на высоте hl до нижнего винта, подъём dramp до z1, nt витков
    feed="kraus", hand=-1, rf=29.5, ha=4.5, hl=2.0, dlow=66.0, dramp=360.0, z1=10.0,
    # герметик (розовый RTV, фото 7, 9) вокруг ввода: сектор r = R..R+rtv_w над низким участком, высота hl+rw+rtv_t,
    # и столбик вокруг жилы радиуса rtv_r до высоты ha+rtv_t
    rtv=1, eps_rtv=3.0, tand_rtv=0.02, rtv_w=3.5, rtv_t=0.6, rtv_r=3.5,
    # каркас (печать)
    former=1, Rf=25.21, tw=3.0, hf=37.9, tfl=2.5, rh=10.5, eps=2.7, tand=0.01,
    # экран (заказчик: 5 мм)
    gR=50.95, tp=5.0,
    # ввод: коаксиал 50 Ом (PTFE) - тыл розетки N в экране: жила D2,0, фторопласт D6,7
    rp=1.0, Rd=3.35, eps_ptfe=2.1, Lc=10.0, tsh=0.8,
    # обтекатель (0 - нет): тело вращения r(z) = Rb (1 - (z/Hr)^kr), стенка tr, фланец до gR толщиной tfr
    rad=1, Rb=39.0, Hr=75.0, kr=2.2, tr=3.0, tfr=3.0, eps_r=2.9, tand_r=0.01,
    fmin=1.0, fmax=2.3, spw=20.0, mf=1.0, ss=-40,
    ff=[1.3, 1.5, 1.575, 1.65, 1.8, 2.0], probes=True, keep=True,
)


def full(p):
    q = dict(DEF)
    q.update(p)
    return q


V, start_de, cyl, sphere, brick = E.V, E.start_de, E.cyl, E.sphere, E.brick
NL = chr(10)


def cylx(name, r, x1, x2, z, y=0.0, mat="PEC"):
    """Цилиндр вдоль x"""
    return NL.join(['With Cylinder', '.Reset', '.Name "%s"' % name, '.Component "ant"', '.Material "%s"' % mat,
                    '.OuterRadius "%.6f"' % r, '.InnerRadius "0"', '.Axis "x"', '.Xrange "%.6f", "%.6f"' % (x1, x2),
                    '.Ycenter "%.6f"' % y, '.Zcenter "%.6f"' % z, '.Segments "0"', '.Create', 'End With', ''])


def tangent(P, t=0.0):
    K = P["pitch"] / (2 * math.pi)
    R = P["R"]
    v = np.array([-R * math.sin(math.pi + t), R * math.cos(math.pi + t), K])
    return v / np.linalg.norm(v)


def arc(H, name, R, ph0, dph, za, zb, rw, mat="PEC"):
    """Провод по винтовой дуге радиуса R: угол ph0 -> ph0 + dph (рад, знак = направление), z: za -> zb (линейно)."""
    L = abs(dph)
    s = 1.0 if dph >= 0 else -1.0
    v = np.array([-R * math.sin(ph0) * s, R * math.cos(ph0) * s, (zb - za) / L])
    v /= np.linalg.norm(v)
    x0, y0 = R * math.cos(ph0), R * math.sin(ph0)
    H(name + " curve", 'With AnalyticalCurve\n.Reset\n.Name "p_%s"\n.Curve "c_%s"\n'
      '.LawX "%.6f*cos(%.8f+%.8f*t)"\n.LawY "%.6f*sin(%.8f+%.8f*t)"\n.LawZ "%.6f+%.8f*t"\n'
      '.ParameterRange "0", "%.8f"\n.Create\nEnd With' % (name, name, R, ph0, s, R, ph0, s, za, (zb - za) / L, L))
    ux, uy = -math.sin(ph0) * s, math.cos(ph0) * s          # не нужен строго - любая перпендикулярная ось
    H(name + " profile", 'WCS.ActivateWCS "local"\nWCS.SetOrigin "%.6f", "%.6f", "%.6f"\n'
      'WCS.SetNormal "%.8f", "%.8f", "%.8f"\nWCS.SetUVector "%.8f", "%.8f", "%.8f"\n'
      'With Circle\n.Reset\n.Name "q_%s"\n.Curve "c_%s"\n.Radius "%.6f"\n.Xcenter "0"\n.Ycenter "0"\n'
      '.Segments "0"\n.Create\nEnd With\nWCS.ActivateWCS "global"'
      % (x0, y0, za, v[0], v[1], v[2], math.cos(ph0), math.sin(ph0), 0.0, name, name, rw))
    H(name + " sweep", 'With SweepCurve\n.Reset\n.Name "%s"\n.Component "ant"\n.Material "%s"\n'
      '.Twistangle "0.0"\n.Taperangle "0.0"\n.ProjectProfileToPathAdvanced "True"\n'
      '.Path "c_%s:p_%s"\n.Curve "c_%s:q_%s"\n.Create\nEnd With' % (name, mat, name, name, name, name))
    return R * math.cos(ph0 + dph), R * math.sin(ph0 + dph), zb


def wire_kraus(H, P):
    """Ввод «по Краусу» (как на фото 7): жила выходит из экрана в точке phi = 180°, провод идёт низко над экраном
    (высота hl) дугой dlow, затем подъём (dramp) до z1 и регулярные витки nt с шагом pitch; hand = +1 правая, -1 левая."""
    R, rw, s = P["R"], P["rw"], float(P.get("hand", 1))
    hl, z1 = P["hl"], P["z1"]
    ph = math.pi
    rf = P["rf"]
    names = ["Lead", "Knee0", "Jog", "Knee00"]
    ha = max(float(P.get("ha", hl)), hl)
    H("lead", cyl("Lead", rw, 0, 0, ha, -rf, 0) + sphere("Knee00", rw, -rf, 0, ha) +
      cylx("Jog", rw, -rf, -R, ha) +
      sphere("Knee0", rw, -R, 0, ha))
    x, y, z = arc(H, "Low", R, ph, s * math.radians(P["dlow"]), ha, hl, rw)
    ph += s * math.radians(P["dlow"])
    H("knee1", sphere("Knee1", rw, x, y, z))
    x, y, z = arc(H, "Ramp", R, ph, s * math.radians(P["dramp"]), hl, z1, rw)
    ph += s * math.radians(P["dramp"])
    H("knee2", sphere("Knee2", rw, x, y, z))
    x, y, z = arc(H, "Helix", R, ph, s * 2 * math.pi * P["nt"], z1, z1 + P["pitch"] * P["nt"], rw)
    H("end", sphere("End", rw, x, y, z))
    return names + ["Low", "Knee1", "Ramp", "Knee2", "Helix", "End"]


def rtv_build(H, P, wires):
    """Герметик: сектор вдоль низкого участка (Rotate прямоугольного профиля) + столбик вокруг жилы."""
    R, rw, rf = P["R"], P["rw"], P["rf"]
    hl, ha = P["hl"], max(P.get("ha", P["hl"]), P["hl"])
    h = hl + rw + P["rtv_t"]
    r0, r1 = R, R + P["rtv_w"]
    dl = float(P["dlow"])
    st = 180.0 - dl if float(P.get("hand", 1)) < 0 else 180.0
    prof = [(r0, 0.0), (r1, 0.0), (r1, h), (r0, h), (r0, 0.0)]
    s = ['With Rotate', '.Reset', '.Name "Rtv"', '.Component "ant"', '.Material "RTV"', '.Mode "Pointlist"',
         '.StartAngle "%.4f"' % st, '.Angle "%.4f"' % dl, '.Height "0.0"', '.RadiusRatio "1.0"', '.NSteps "0"',
         '.SplitClosedEdges "True"', '.SegmentedProfile "False"', '.SimplifySolid "True"',
         '.UseAdvancedSegmentedRotation "True"', '.CutEndOff "False"',
         '.Origin "0.0", "0.0", "0.0"', '.Rvector "1.0", "0.0", "0.0"', '.Zvector "0.0", "0.0", "1.0"',
         '.Point "%.4f", "%.4f"' % prof[0]] + ['.LineTo "%.4f", "%.4f"' % q for q in prof[1:]] + ['.Create', 'End With']
    H("rtv band", NL.join(s))
    H("rtv post", cyl("RtvPost", P["rtv_r"], 0, 0, ha + P["rtv_t"], -rf, 0, mat="RTV") +
      'Solid.Add "ant:Rtv", "ant:RtvPost"')
    for w in wires:
        try:
            H("rtv insert " + w, 'Solid.Insert "ant:Rtv", "ant:%s"' % w)
        except Exception:
            P.setdefault("_insert_fail", []).append("rtv:" + w)


def build(prj, P):
    H = prj.model3d.add_to_history
    R, rw, z0, K = P["R"], P["rw"], P["z0"], P["pitch"] / (2 * math.pi)
    xf, yf = (-P["rf"] if P.get("feed") == "kraus" else -R), 0.0
    tp, Lc = P["tp"], P["Lc"]
    zport = -tp - Lc
    f0 = 0.5 * (P["fmin"] + P["fmax"])
    H("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
    for nm, e, td, col in (("Former", P["eps"], P["tand"], '"0.95","0.93","0.8"'), ("PTFE", P["eps_ptfe"], 0.0002, '"0.9","0.9","0.9"'),
                           ("Radome", P["eps_r"], P["tand_r"], '"0.8","0.85","1"'),
                           ("RTV", P.get("eps_rtv", 3.0), P.get("tand_rtv", 0.02), '"0.95","0.6","0.55"')):
        H("material " + nm, 'With Material\n.Reset\n.Name "%s"\n.Type "Normal"\n.Epsilon "%g"\n.Mue "1"\n'
          '.TanD "%g"\n.TanDFreq "%g"\n.TanDGiven "True"\n.TanDModel "ConstTanD"\n.Colour %s\n.Create\nEnd With'
          % (nm, e, td, f0, col))
    H("ground", cyl("Gnd", P["gR"], 0, -tp, 0) + cyl("GHole", P["Rd"], 0, -tp, 0, xf, yf) +
      'Solid.Subtract "ant:Gnd", "ant:GHole"\n')
    H("coax", cyl("Ptfe", P["Rd"], P["rp"], zport, 0, xf, yf, mat="PTFE") +
      cyl("Shield", P["Rd"] + P["tsh"], P["Rd"], zport, -tp, xf, yf) + cyl("Pin", P["rp"], 0, zport, 0, xf, yf))
    if P.get("feed") == "kraus":
        wires = wire_kraus(H, P)
        if P.get("rtv"):
            rtv_build(H, P, wires)
    else:
        wires = wire_direct(H, P)
    if P["former"]:
        Rf, tw, hf = P["Rf"], P["tw"], P["hf"]
        H("former", cyl("Wall", Rf, Rf - tw, 0, hf, mat="Former") + cyl("Floor", Rf - tw, P["rh"], 0, P["tfl"], mat="Former") +
          'Solid.Add "ant:Wall", "ant:Floor"')
        for w in wires:                      # врезка провода в каркас; сбой булевой операции не роняет расчёт
            try:
                H("insert " + w, 'Solid.Insert "ant:Wall", "ant:%s"' % w)
            except Exception:
                P.setdefault("_insert_fail", []).append(w)
    tail(H, P, xf, yf, zport)


def wire_direct(H, P):
    R, rw, z0, K = P["R"], P["rw"], P["z0"], P["pitch"] / (2 * math.pi)
    xf, yf = -R, 0.0
    H("lead", cyl("Lead", rw, 0, 0, z0, xf, yf) + sphere("Knee0", rw, xf, yf, z0))
    tn = tangent(P)
    H("helix curve", 'With AnalyticalCurve\n.Reset\n.Name "path"\n.Curve "hc"\n'
      '.LawX "%.6f*cos(pi+t)"\n.LawY "%.6f*sin(pi+t)"\n.LawZ "%.6f+%.8f*t"\n'
      '.ParameterRange "0", "%.8f"\n.Create\nEnd With' % (R, R, z0, K, 2 * math.pi * P["nt"]))
    H("helix profile", 'WCS.ActivateWCS "local"\nWCS.SetOrigin "%.6f", "0", "%.6f"\n'
      'WCS.SetNormal "%.8f", "%.8f", "%.8f"\nWCS.SetUVector "1", "0", "0"\n'
      'With Circle\n.Reset\n.Name "prof"\n.Curve "hc"\n.Radius "%.6f"\n.Xcenter "0"\n.Ycenter "0"\n'
      '.Segments "0"\n.Create\nEnd With\nWCS.ActivateWCS "global"' % (-R, z0, tn[0], tn[1], tn[2], rw))
    H("helix sweep", 'With SweepCurve\n.Reset\n.Name "Helix"\n.Component "ant"\n.Material "PEC"\n'
      '.Twistangle "0.0"\n.Taperangle "0.0"\n.ProjectProfileToPathAdvanced "True"\n'
      '.Path "hc:path"\n.Curve "hc:prof"\n.Create\nEnd With')
    ph_end = math.pi + 2 * math.pi * P["nt"]
    H("helix ends", sphere("Knee1", rw, -R, 0, z0) +
      sphere("End", rw, R * math.cos(ph_end), R * math.sin(ph_end), z0 + K * 2 * math.pi * P["nt"]))
    return ["Lead", "Knee0", "Helix", "Knee1", "End"]


def radome_profile(P, n=16):
    """Контур обтекателя в (r, z): наружная кривая r = Rb (1 - (z/Hr)^kr), внутренняя - сдвиг на tr по нормали.
    Точек мало и шаг ровный (иначе у вершины мелкие ячейки и шаг по времени 0,5 пс)."""
    Rb, Hr, kr, tr = P["Rb"], P["Hr"], P["kr"], P["tr"]
    z = np.linspace(0, Hr, n)
    r = Rb * (1 - (z / Hr) ** kr)
    dr = -Rb * kr * z ** (kr - 1) / Hr ** kr
    nn = np.sqrt(1 + dr ** 2)
    ri, zi = r - tr / nn, np.maximum(z + tr * dr / nn, 0.0)
    ok = ri > 3.0
    ri, zi = ri[ok], zi[ok]
    zi[0] = 0.0
    ztop = Hr - tr * 1.6                       # внутренняя вершина (стенка у вершины толще)
    pts = [(float(a), float(c)) for a, c in zip(r, z)]             # наружная: (Rb, 0) ... (0, Hr)
    pts += [(0.0, float(ztop))] + [(float(a), float(c)) for a, c in zip(ri[::-1], zi[::-1])]
    return pts


def radome_vba(P):
    pts = radome_profile(P)
    s = ['With Rotate', '.Reset', '.Name "Dome"', '.Component "ant"', '.Material "Radome"', '.Mode "Pointlist"',
         '.StartAngle "0.0"', '.Angle "360"', '.Height "0.0"', '.RadiusRatio "1.0"', '.NSteps "0"',
         '.SplitClosedEdges "True"', '.SegmentedProfile "False"', '.SimplifySolid "True"',
         '.UseAdvancedSegmentedRotation "True"', '.CutEndOff "False"',
         '.Origin "0.0", "0.0", "0.0"', '.Rvector "1.0", "0.0", "0.0"', '.Zvector "0.0", "0.0", "1.0"',
         '.Point "%.4f", "%.4f"' % pts[0]]
    s += ['.LineTo "%.4f", "%.4f"' % p for p in pts[1:]] + ['.LineTo "%.4f", "%.4f"' % pts[0], '.Create', 'End With']
    fl = cyl("Flange", P["gR"], P["Rb"] - 0.5 * P["tr"], 0, P["tfr"], mat="Radome") + 'Solid.Add "ant:Dome", "ant:Flange"'
    return NL.join(s) + NL + fl


def tail(H, P, xf, yf, zport):
    if P["rad"]:
        H("radome", radome_vba(P))
    H("boundaries", 'With Boundary\n.Xmin "expanded open"\n.Xmax "expanded open"\n'
      '.Ymin "expanded open"\n.Ymax "expanded open"\n.Zmin "open"\n.Zmax "expanded open"\n'
      '.Xsymmetry "none"\n.Ysymmetry "none"\n.Zsymmetry "none"\nEnd With')
    a = P["Rd"] + P["tsh"]
    H("port", 'With Port\n.Reset\n.PortNumber "1"\n.Label "coax"\n.NumberOfModes "1"\n'
      '.AdjustPolarization "False"\n.PolarizationAngle "0.0"\n.ReferencePlaneDistance "0"\n'
      '.Coordinates "Free"\n.Orientation "zmin"\n.PortOnBound "True"\n.ClipPickedPortToBound "False"\n'
      '.Xrange "%.6f", "%.6f"\n.Yrange "%.6f", "%.6f"\n.Zrange "%.6f", "%.6f"\n.Create\nEnd With'
      % (xf - a, xf + a, yf - a, yf + a, zport, zport))
    H("frequency", 'Solver.FrequencyRange "%g", "%g"' % (P["fmin"], P["fmax"]))
    if P["ff"]:
        H("farfield monitors", "".join(
            'With Monitor\n.Reset\n.Name "ff%d"\n.Domain "Frequency"\n.FieldType "Farfield"\n.MonitorValue "%g"\n'
            '.ExportFarfieldSource "False"\n.UseSubvolume "False"\n.Create\nEnd With\n' % (int(round(f * 1000)), f) for f in P["ff"]))
    if P["probes"]:
        H("farfield probes", "".join(
            'With Probe\n.Reset\n.AutoLabel 1\n.Field "efarfield"\n.SetCoordinateSystemType "Spherical"\n'
            '.SetPosition1 "%g"\n.SetPosition2 "%g"\n.SetPosition3 "100000"\n.Orientation "All"\n.Origin "zero"\n'
            '.Create\nEnd With\n' % (th, ph) for th, ph in E.probe_points()))
    s = P["spw"] * P["mf"]
    H("mesh", 'With Mesh\n.MeshType "PBA"\n.SetCreator "High Frequency"\nEnd With\n'
      'With MeshSettings\n.SetMeshType "Hex"\n.Set "Version", 1%%\n'
      '.Set "StepsPerWaveNear", "%g"\n.Set "StepsPerWaveFar", "%g"\n.Set "WavelengthRefinementSameAsNear", "1"\n'
      '.Set "StepsPerBoxNear", "%g"\n.Set "StepsPerBoxFar", "1"\n'
      '.Set "RatioLimitGeometry", "%g"\n.Set "EquilibrateOn", "1"\n.Set "Equilibrate", "1.5"\nEnd With'
      % (s, s, s, 20 * P["mf"]))
    H("solver", 'ChangeSolverType "HF Time Domain"\n'
      'With Solver\n.Method "Hexahedral"\n.CalculationType "TD-S"\n.StimulationPort "1"\n'
      '.StimulationMode "1"\n.SteadyStateLimit "%g"\n.MeshAdaption "False"\n'
      '.AutoNormImpedance "True"\n.NormingImpedance "50"\n.CalculateModesOnly "False"\n'
      '.SParaSymmetry "False"\n.StoreTDResultsInCache "False"\n.FullDeembedding "False"\nEnd With' % P["ss"])


def analyze(P, res):
    """S11 -> КСВН, Zin (в плоскости экрана), зонды -> AR/G RHCP; сводка по полосе ГНСС."""
    Q = dict(P)
    Q.update(gnd="sq200", tp=P["tp"])           # ecore.analyze берёт длину линии tp + Lc при gnd == "sq200"
    out = E.analyze(Q, res, {})
    if float(P.get("hand", 1)) < 0 and "GR0" in out:      # левая навивка: основная поляризация - LHCP
        out["GR0"], out["GL0"] = out["GL0"], out["GR0"]
        out["copol"] = "LHCP"
        out["summary"] = E.summarize(np.array(out["f"]), out)
    else:
        out["copol"] = "RHCP"
    return out


def reanalyze(tag):
    d = RUNS / tag
    old = json.loads((d / "res.json").read_text(encoding="utf-8"))
    P = full(old["params"])
    out = analyze(P, E.read_1d(d / ("gnss_%s.cst" % tag)))
    for k in ("params", "cells", "t_solve_min", "solver_ok", "ff", "t_total_min"):
        if k in old:
            out[k] = old[k]
    (d / "res.json").write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    return out


def run_one(de, P, log=print, ff_step=3.0, images=False):
    P = full(P)
    d = RUNS / P["tag"]
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True, exist_ok=True)
    prj_path = d / ("gnss_%s.cst" % P["tag"])
    (d / "params.json").write_text(json.dumps(P, ensure_ascii=False), encoding="utf-8")
    t0 = time.time()
    prj = de.new_mws()
    try:
        prj.save(str(prj_path), allow_overwrite=True)
        build(prj, P)
        prj.save()
        if images:
            E.snap(prj, d)
        ok, cells, dt = E.solve(prj, d)
        log("  [%s] решатель ok=%s ячеек %d за %.1f мин" % (P["tag"], ok, cells, dt / 60))
        prj.save()
        res = E.read_1d(prj_path)
        out = analyze(P, res)
        out.update(params=P, cells=cells, t_solve_min=dt / 60, solver_ok=ok)
        if P["ff"]:
            items = E.ff_items(prj, d)
            ffd = d / "ff"
            ffd.mkdir(exist_ok=True)
            ffm = {}
            for fr in P["ff"]:
                it = [i for i in items if i.endswith("ff%d [1]" % int(round(fr * 1000)))]
                if not it:
                    continue
                try:
                    fn = ffd / ("ff3d_%.3f.txt" % fr)
                    er, et = E.export3d(prj, it[0], fr, ff_step, fn)
                    m, _ = E.ff_metrics(E.parse3d(fn))
                    m.update(eff_rad=er, eff_tot=et)
                    ffm["%.3f" % fr] = m
                except Exception as e:
                    log("  ДН %.3f ГГц: ошибка %r" % (fr, e))
            out["ff"] = ffm
        prj.save()
    finally:
        try:
            prj.close()
        except Exception:
            pass
    out["t_total_min"] = (time.time() - t0) / 60
    (d / "res.json").write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    return out


def short(o):
    s = o["summary"]
    txt = "КСВН<=2: %s; минимумы %s; 1,5-1,8: КСВН max %.2f" % (
        s["vswr_le2"], ["%.2f@%.3f" % (v, f) for f, v in s["minima"]], s["tel_vswr_max"])
    if "ar0_le3" in s:
        txt += "; AR0<=3 дБ: %s; 1,5-1,8: AR0 max %.2f дБ, G(0) %.1f..%.1f дБи" % (
            s["ar0_le3"], s["tel_ar0_max"], s["tel_gr0_min"], s["tel_gr0_max"])
    if "tel_ar30_max" in s:
        txt += ", AR(30°) max %.2f" % s["tel_ar30_max"]
    return txt


if __name__ == "__main__":
    tag = sys.argv[1]
    P = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8")) if len(sys.argv) > 2 else {}
    P["tag"] = tag
    de = start_de()
    try:
        o = run_one(de, P, images="img" in sys.argv[3:])
        print(short(o), flush=True)
        for k, m in o.get("ff", {}).items():
            print("  %s ГГц: %s G_co(0) %.2f дБи, AR0 %.2f дБ, AR30max %.1f, ширина %.0f°, КПД %.2f" % (
                k, m["sense"], max(m["GR0"], m["GL0"]), m["AR0"], m["AR30max"], m["hpbw_mean"], m["eff_tot"]), flush=True)
    finally:
        de.close()

# -*- coding: utf-8 -*-
"""Вивальди с реальным вводом: коаксиальный кабель 50 Ом сзади по оси (y < 0), плавный срез оплётки (балун
Данкана-Минервы) внутри изолирующего блока, центральная жила через перемычку на левую лапу, остаток оплётки через
«ножку» на правую. Опционально ферритовые трубки на кабеле за блоком. Порт — коаксиальный, на конце кабеля y = -Lext.
Симметрия только z = 0 (магнитная). Все ВВ-зазоры внутри твёрдого диэлектрика блока.

Сечение кабеля (по умолчанию ~RG-213 / РК 50-7-11): жила ri, ПЭ до rd (eps 2,25), оплётка rd..ro.
"""
import json
import shutil
import sys
import time
from pathlib import Path

import numpy as np
sys.path.insert(0, r"C:\WORK\viv12kv")
import vivlib as V

FBASE = dict(V.BASE)
FBASE.update(
    pla=0.0, blk=1.0, eps_b=2.6, tand_b=0.002, Wb=20.0, Tb=8.0, Lb=240.0,
    ri=1.03, rd=3.62, ro=3.92, eps_c=2.25, tand_c=0.0003,     # кабель ~RG-213: Z ~ 50 Ом
    yj=3.0,                                                   # конец кабеля y = -yj (под горлом)
    Lbal=80.0,                                                # длина плавного среза оплётки
    cut_end=0.6,                                              # у верха остаётся полоса x > cut_end*ro
    Lbk=110.0,                                                # блок начинается с y = -Lbk
    Lext=250.0,                                               # кабель до порта (граница области)
    nfer=0.0, Lfer=25.0, tfer=6.0, mu_f=10.0, tandm_f=1.0, eps_f=12.0, fer_gap=2.0, fer_y0=120.0,
    pz=12.0,
)


def block_outline(P):
    """Контур блока в плане: прямоугольник |x| <= Wb до y = yf0, затем расширение до Wb2 на конце y = Lb."""
    Wb, Lbk, Lb = P["Wb"], P["Lbk"], P["Lb"]
    Wb2 = P.get("Wb2", Wb)
    yf0 = P.get("yf0", Lb)
    if Wb2 <= Wb + 0.01 or yf0 >= Lb - 0.01:
        return [(-Wb, -Lbk), (Wb, -Lbk), (Wb, Lb), (-Wb, Lb), (-Wb, -Lbk)]
    return [(-Wb, -Lbk), (Wb, -Lbk), (Wb, yf0), (Wb2, Lb), (-Wb2, Lb), (-Wb, yf0), (-Wb, -Lbk)]


def build_feed(prj, P):
    H = prj.model3d.add_to_history
    Vb = lambda c: prj.schematic.execute_vba_code("Sub Main()\n" + c + "\nEnd Sub\n", timeout=600)
    H("units", 'With Units\n.SetUnit "Length", "mm"\n.SetUnit "Frequency", "GHz"\n.SetUnit "Time", "ns"\nEnd With')
    for k in ("t", "fmin", "fmax", "eps_b", "tand_b", "Wb", "Tb", "Lb", "Lbk", "Lext", "ri", "rd", "ro", "eps_c", "tand_c", "yj"):
        Vb('StoreParameter "%s", "%r"' % (k, float(P[k])))
    Vb("RebuildOnParametricChange False, False")
    for nm, e, td, col in (("BLK", "eps_b", "tand_b", '"0.9", "0.75", "0.3"'), ("PE", "eps_c", "tand_c", '"0.95", "0.95", "0.95"')):
        H("material " + nm, 'With Material\n.Reset\n.Name "%s"\n.Folder ""\n.FrqType "all"\n.Type "Normal"\n'
          '.Epsilon "%s"\n.Mu "1"\n.TanD "%s"\n.TanDFreq "2"\n.TanDGiven "True"\n.TanDModel "ConstTanD"\n'
          '.Colour %s\n.Create\nEnd With' % (nm, e, td, col))
    H("component", 'Component.New "ant"')
    Q = dict(P)
    Q["Lext"] = 0.0                                   # лапы кончаются на y = 0
    pr = V.arm_outline(Q)
    pl = [(-x, y) for x, y in pr][::-1]
    H("arm R", V.extrude_pts("armR", "PEC", pr, "-t/2", "t"))
    H("arm L", V.extrude_pts("armL", "PEC", pl, "-t/2", "t"))
    if P.get("redge", 0) > 0:                         # полное скругление кромки щели R = t/2
        rim = V.rim_polyline(P, int(P.get("nrim", 40)))
        rR = V.tube_polyline(H, "rimR", rim, P["t"] / 2, "PEC")
        rL = V.tube_polyline(H, "rimL", [(-p[0], p[1], p[2]) for p in rim], P["t"] / 2, "PEC")
        H("rim merge", 'Solid.Add "ant:armR", "ant:%s"\nSolid.Add "ant:armL", "ant:%s"' % (rR, rL))
    if P.get("rsl", 0) > 0:                           # кант ПЭ на кромку щели (U-профиль) до y = ysl
        Q2 = dict(P)
        Q2["yre"] = P["ysl"]
        Q2["rb"] = P["t"] / 2 + 0.02
        sl = [(x, y, P["rsl"]) for x, y, r in V.rim_polyline(Q2, int(P.get("nsl", 40)))]
        sR = V.tube_polyline(H, "slR", sl, P["rsl"], "BLK")
        sL = V.tube_polyline(H, "slL", [(-p[0], p[1], p[2]) for p in sl], P["rsl"], "BLK")
        H("sleeve insert", 'Solid.Insert "ant:%s", "ant:armR"\nSolid.Insert "ant:%s", "ant:armL"' % (sR, sL))
    ri, rd, ro, yj, Lbal = P["ri"], P["rd"], P["ro"], P["yj"], P["Lbal"]

    def cyl(name, mat, r_out, r_in, y1, y2, xc=0.0):
        return ('With Cylinder\n.Reset\n.Name "%s"\n.Component "ant"\n.Material "%s"\n.OuterRadius "%g"\n'
                '.InnerRadius "%g"\n.Axis "y"\n.Yrange "%g", "%g"\n.Xcenter "%g"\n.Zcenter "0"\n.Segments "0"\n.Create\nEnd With'
                % (name, mat, r_out, r_in, y1, y2, xc))
    yb = -P["Lext"]
    H("coax inner", cyl("inner", "PEC", ri, 0, yb, -yj))
    H("coax diel", cyl("diel", "PE", rd, ri, yb, -yj))
    H("coax outer", cyl("outer", "PEC", ro, rd, yb, -yj))
    # плавный срез оплётки: убрать часть x < x_cut(y), x_cut от -ro-1 (y = -yj-Lbal) до cut_end*ro (y = -yj)
    y0c, y1c = -yj - Lbal, -yj + 0.01
    ys = np.linspace(y0c, y1c, 60)
    u = (ys - y0c) / (y1c - y0c)
    xcut = -ro - 1.0 + (P["cut_end"] * ro + ro + 1.0) * u ** P.get("cut_p", 1.5)   # cut_p = 1 — прямой (лазерный) вырез
    poly = [(-ro - 3.0, y0c)] + list(zip(xcut, ys)) + [(-ro - 3.0, y1c), (-ro - 3.0, y0c)]
    H("cut body", V.extrude_pts("cutter", "PEC", poly, "-(ro+2)", "2*(ro+2)"))
    H("cut", 'Solid.Subtract "ant:outer", "ant:cutter"')
    # «ножка» правой лапы до полосы оплётки и перемычка жилы на левую лапу (внутри блока)
    xf0 = P.get("xf0", max(P["cut_end"] * ro + 0.5, P["xe"] + 1.0))
    H("foot", 'With Brick\n.Reset\n.Name "foot"\n.Component "ant"\n.Material "PEC"\n'
      '.Xrange "%g", "%g"\n.Yrange "%g", "0"\n.Zrange "-t/2", "t/2"\n.Create\nEnd With' % (xf0, ro + 2.0, -yj))
    if P.get("node2", 0) > 0:
        # узел 2: жила — круглый стержень: сфера на торце (0,-yj), горизонтально до x = -xb, затем вверх до шины левой лапы
        xb = P["xe"] + P.get("rb", P["t"] / 2)        # центр шины левой лапы
        yt = -yj + ri                                 # ось стержня: низ стержня на торце кабеля (не в ПЭ кабеля)
        H("tab", 'With Sphere\n.Reset\n.Name "tab"\n.Component "ant"\n.Material "PEC"\n.Axis "z"\n.CenterRadius "%g"\n'
          '.TopRadius "0"\n.BottomRadius "0"\n.Center "0", "%g", "0"\n.Segments "0"\n.Create\nEnd With' % (ri * 1.01, yt))
        H("tab h", 'With Cylinder\n.Reset\n.Name "tabh"\n.Component "ant"\n.Material "PEC"\n.OuterRadius "%g"\n.InnerRadius "0"\n'
          '.Axis "x"\n.Xrange "%g", "0"\n.Ycenter "%g"\n.Zcenter "0"\n.Segments "0"\n.Create\nEnd With' % (ri, -xb, yt))
        H("tab c", 'With Sphere\n.Reset\n.Name "tabc"\n.Component "ant"\n.Material "PEC"\n.Axis "z"\n.CenterRadius "%g"\n'
          '.TopRadius "0"\n.BottomRadius "0"\n.Center "%g", "%g", "0"\n.Segments "0"\n.Create\nEnd With' % (ri * 1.01, -xb, yt))
        H("tab v", 'With Cylinder\n.Reset\n.Name "tabv"\n.Component "ant"\n.Material "PEC"\n.OuterRadius "%g"\n.InnerRadius "0"\n'
          '.Axis "y"\n.Yrange "%g", "0"\n.Xcenter "%g"\n.Zcenter "0"\n.Segments "0"\n.Create\nEnd With' % (ri, yt, -xb))
        H("tab merge", 'Solid.Add "ant:tab", "ant:tabh"\nSolid.Add "ant:tab", "ant:tabc"\nSolid.Add "ant:tab", "ant:tabv"')
    else:
        # перемычка жилы: только y <= 0 и x <= -0,5 (зазор до правой лапы и ножки >= 1,5 мм)
        H("tab", 'With Brick\n.Reset\n.Name "tab"\n.Component "ant"\n.Material "PEC"\n'
          '.Xrange "%g", "-0.5"\n.Yrange "%g", "0"\n.Zrange "%g", "%g"\n.Create\nEnd With' % (-(P["xe"] + 6.0), -yj, -ri, ri))
    H("merge", 'Solid.Add "ant:armR", "ant:foot"\nSolid.Add "ant:armL", "ant:tab"\nSolid.Add "ant:armL", "ant:inner"\n'
      'Solid.Add "ant:armR", "ant:outer"')
    # изолирующий блок, лапы и кабель вставлены
    H("block", V.extrude_pts("block", "BLK", block_outline(P), "-Tb", "2*Tb"))
    H("block insert", 'Solid.Insert "ant:block", "ant:armR"\nSolid.Insert "ant:block", "ant:armL"\n'
      'Solid.Insert "ant:block", "ant:diel"')
    if P.get("rad", 0) > 0:                           # обтекатель: короб из ПК толщиной rt, зазор rg до антенны
        rt, rg = P.get("rt", 3.0), P.get("rg", 20.0)
        X1, Y0, Y1, Z1 = P["xg"] + rg, -P["Lbk"] - 5.0, P["yh"] + rg, P["Tb"] + rg
        H("material PC", 'With Material\n.Reset\n.Name "PC"\n.Folder ""\n.FrqType "all"\n.Type "Normal"\n.Epsilon "2.9"\n'
          '.Mu "1"\n.TanD "0.01"\n.TanDFreq "2"\n.TanDGiven "True"\n.TanDModel "ConstTanD"\n.Colour "0.7", "0.85", "1"\n'
          '.Transparency "70"\n.Create\nEnd With')
        H("radome", 'With Brick\n.Reset\n.Name "radome"\n.Component "ant"\n.Material "PC"\n.Xrange "%g", "%g"\n.Yrange "%g", "%g"\n'
          '.Zrange "%g", "%g"\n.Create\nEnd With\nWith Brick\n.Reset\n.Name "radin"\n.Component "ant"\n.Material "PC"\n'
          '.Xrange "%g", "%g"\n.Yrange "%g", "%g"\n.Zrange "%g", "%g"\n.Create\nEnd With\nSolid.Subtract "ant:radome", "ant:radin"\n'
          'Solid.Insert "ant:radome", "ant:armR"\nSolid.Insert "ant:radome", "ant:diel"'
          % (-X1 - rt, X1 + rt, Y0 - rt, Y1 + rt, -Z1 - rt, Z1 + rt, -X1, X1, Y0, Y1, -Z1, Z1))
    # ферриты на кабеле за блоком
    if int(P["nfer"]) > 0:
        H("material FER", 'With Material\n.Reset\n.Name "FER"\n.Folder ""\n.FrqType "all"\n.Type "Normal"\n'
          '.Epsilon "%g"\n.Mu "%g"\n.TanDM "%g"\n.TanDMFreq "0.5"\n.TanDMGiven "True"\n.TanDMModel "ConstTanD"\n'
          '.Colour "0.2", "0.2", "0.2"\n.Create\nEnd With' % (P["eps_f"], P["mu_f"], P["tandm_f"]))
        for k in range(int(P["nfer"])):
            ya = -P["fer_y0"] - k * (P["Lfer"] + P["fer_gap"])
            H("fer %d" % k, cyl("fer%d" % k, "FER", ro + 1.0 + P["tfer"], ro + 1.0, ya - P["Lfer"], ya))
    H("port", 'With Port\n.Reset\n.PortNumber "1"\n.NumberOfModes "1"\n.AdjustPolarization "False"\n'
      '.PolarizationAngle "0.0"\n.ReferencePlaneDistance "0"\n.Coordinates "Free"\n.Orientation "ymin"\n'
      '.PortOnBound "True"\n.ClipPickedPortToBound "False"\n'
      '.Xrange "%g", "%g"\n.Yrange "-Lext", "-Lext"\n.Zrange "%g", "%g"\n.Create\nEnd With' % (-ro, ro, -ro, ro))
    sp = P["sp"]
    H("background", 'With Background\n.ResetBackground\n.Type "Normal"\n.Epsilon "1.0"\n.Mu "1.0"\n'
      '.XminSpace "%g"\n.XmaxSpace "%g"\n.YminSpace "0"\n.YmaxSpace "%g"\n.ZminSpace "%g"\n.ZmaxSpace "%g"\n'
      '.ApplyInAllDirections "False"\nEnd With' % (sp, sp, sp, sp, sp))
    H("boundaries",
      'With Boundary\n.Xmin "open"\n.Xmax "open"\n.Ymin "open"\n.Ymax "open"\n.Zmin "open"\n.Zmax "open"\n'
      '.Xsymmetry "none"\n.Ysymmetry "none"\n.Zsymmetry "magnetic"\n.ApplyInAllDirections "False"\nEnd With')
    H("frequency", 'Solver.FrequencyRange "fmin", "fmax"')
    for f in V.FF:
        H("ff %g" % f, 'With Monitor\n.Reset\n.Name "farfield (f=%g)"\n.Domain "Frequency"\n.FieldType "Farfield"\n'
          '.MonitorValue "%g"\n.ExportFarfieldSource "False"\n.UseSubvolume "False"\n.Create\nEnd With' % (f, f))
    for i, (th, ph) in enumerate([(90, 90), (90, 75), (90, 60), (75, 90), (60, 90), (90, 105), (90, 120)]):
        H("probe %d" % i, 'With Probe\n.Reset\n.ID %d\n.AutoLabel 1\n.Field "efarfield"\n'
          '.SetCoordinateSystemType "Spherical"\n.SetPosition1 "%g"\n.SetPosition2 "%g"\n.SetPosition3 "1000"\n'
          '.Orientation "all"\n.Origin "zero"\n.Create\nEnd With' % (i, th, ph))
    H("mesh",
      'With Mesh\n.MeshType "PBA"\n.SetCreator "High Frequency"\nEnd With\n'
      'With MeshSettings\n.SetMeshType "Hex"\n.Set "Version", 1%%\n'
      '.Set "StepsPerWaveNear", "%d"\n.Set "StepsPerWaveFar", "%d"\n.Set "WavelengthRefinementSameAsNear", "0"\n'
      '.Set "StepsPerBoxNear", "10"\n.Set "StepsPerBoxFar", "1"\n.Set "RatioLimitGeometry", "%d"\n'
      '.Set "EquilibrateOn", "1"\n.Set "Equilibrate", "1.5"\nEnd With' % (int(P["nwn"]), int(P["nwf"]), int(P["rlim"])))
    H("solver",
      'ChangeSolverType "HF Time Domain"\nWith Solver\n.Method "Hexahedral"\n.CalculationType "TD-S"\n'
      '.StimulationPort "1"\n.StimulationMode "1"\n.SteadyStateLimit "-40"\n.MeshAdaption "False"\n'
      '.AutoNormImpedance "True"\n.NormingImpedance "50"\n.StoreTDResultsInCache "False"\n.FullDeembedding "False"\nEnd With')


def run_feed(de, P, tag):
    d = V.ROOT / "runs" / tag
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True, exist_ok=True)
    full = dict(FBASE)
    full.update(P)
    prj = de.new_mws()
    path = d / (tag + ".cst")
    try:
        prj.save(str(path), allow_overwrite=True)
        build_feed(prj, full)
        prj.save()
        st, dt = V.solve(prj, d)
        prj.save()
        if "ok=True" not in st:
            raise RuntimeError("solver: " + st)
        import cst.results as cr
        m3 = cr.ProjectFile(str(path), allow_interactive=True).get_3d()
        f, s11 = V._item(m3, "1D Results\\S-Parameters\\S1,1")
        m = V.metrics(f, s11)
        eff, g0 = V.farfield_axis(prj, d)
        prj.save()
        m["G0"], m["eff"] = g0, eff
        m.update(solver=st, t_min=dt / 60, params=full)
        np.savez(d / "res.npz", f=f, s50=s11)
        (d / "metrics.json").write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
        return m
    finally:
        try:
            prj.close()
        except Exception:
            pass


if __name__ == "__main__":
    tag = sys.argv[1]
    P = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8")) if len(sys.argv) > 2 else {}
    de = V.start_de()
    try:
        m = run_feed(de, P, tag)
        print(json.dumps({k: v for k, v in m.items() if k != "params"}, ensure_ascii=False), flush=True)
    finally:
        de.close()

# -*- coding: utf-8 -*-
"""Вивальди с «бесконечным балуном»: кабель 50 Ом (~RG-213) уложен вдоль тыльной кромки правой лапы (оплётка касается
кромки по всей длине), от угла лапы уходит назад (-y) к порту на границе. В горле кабель кончается на y = -yj,
жила идёт вниз на 6 мм и перемычкой под щелью — на левую лапу. Узел горла в блоке ПЭ. Ферритов нет (nfer=0 по умолчанию).
Симметрия z = 0 магнитная."""
import json
import shutil
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, r"C:\WORK\viv12kv")
import vivlib as V
import vivfeed as F

IBASE = dict(F.FBASE)
IBASE.update(Wb=30.0, Tb=8.0, Lbk=25.0, yj=3.0, nseg=14, drop=8.0, Lext=250.0)


def build_inf(prj, P):
    H = prj.model3d.add_to_history
    Vb = lambda c: prj.schematic.execute_vba_code("Sub Main()\n" + c + "\nEnd Sub\n", timeout=600)
    H("units", 'With Units\n.SetUnit "Length", "mm"\n.SetUnit "Frequency", "GHz"\n.SetUnit "Time", "ns"\nEnd With')
    for k in ("t", "fmin", "fmax", "eps_b", "tand_b", "Wb", "Tb", "Lb", "Lbk", "Lext"):
        Vb('StoreParameter "%s", "%r"' % (k, float(P[k])))
    Vb("RebuildOnParametricChange False, False")
    for nm, e, td in (("BLK", P["eps_b"], P["tand_b"]), ("PE", P["eps_c"], P["tand_c"])):
        H("material " + nm, 'With Material\n.Reset\n.Name "%s"\n.Folder ""\n.FrqType "all"\n.Type "Normal"\n'
          '.Epsilon "%g"\n.Mu "1"\n.TanD "%g"\n.TanDFreq "2"\n.TanDGiven "True"\n.TanDModel "ConstTanD"\n.Create\nEnd With' % (nm, e, td))
    H("component", 'Component.New "ant"')
    Q = dict(P)
    Q["Lext"] = 0.0
    pr = V.arm_outline(Q)
    pl = [(-x, y) for x, y in pr][::-1]
    H("arm R", V.extrude_pts("armR", "PEC", pr, "-t/2", "t"))
    H("arm L", V.extrude_pts("armL", "PEC", pl, "-t/2", "t"))
    ri, rd, ro, yj = P["ri"], P["rd"], P["ro"], P["yj"]
    off = ro - 0.15                                  # ось кабеля от кромки: оплётка заходит в лапу на 0,15 мм
    # путь кабеля: порт (низ) -> вверх к углу лапы -> вдоль тыльной кромки вниз к горлу -> вниз до y = -yj
    yy = np.linspace(0, P["yd"], 3000)
    bx = V.xb_curve(yy, P)
    s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(bx), np.diff(yy)))])
    u = np.linspace(0, s[-1], int(P["nseg"]) + 1)
    px, py = np.interp(u, s, bx), np.interp(u, s, yy)
    tx, ty = np.gradient(px), np.gradient(py)
    L = np.hypot(tx, ty)
    nx, ny = ty / L, -tx / L                          # наружная нормаль к тыльной кромке (правая)
    cx, cy = px + off * nx, py + off * ny
    cx[0], cy[0] = P["xa"] + off, 0.0                 # у горла кабель идёт вертикально вдоль ножки
    pts = [(cx[-1], -P["Lext"])] + list(zip(cx[::-1], cy[::-1])) + [(cx[0], -yj)]
    pts = [p for i, p in enumerate(pts) if i == 0 or np.hypot(p[0] - pts[i - 1][0], p[1] - pts[i - 1][1]) > 0.5]

    def layer(name, r, mat):
        names = []
        for i in range(len(pts) - 1):
            (x1, y1), (x2, y2) = pts[i], pts[i + 1]
            Ls = float(np.hypot(x2 - x1, y2 - y1))
            H("wcs %s%d" % (name, i), 'WCS.ActivateWCS "local"\nWCS.SetOrigin "%g", "%g", "0"\nWCS.SetNormal "%g", "%g", "0"\n'
              'WCS.SetUVector "0", "0", "1"' % (x1, y1, (x2 - x1) / Ls, (y2 - y1) / Ls))
            H("cyl %s%d" % (name, i), 'With Cylinder\n.Reset\n.Name "%s%d"\n.Component "ant"\n.Material "%s"\n.OuterRadius "%g"\n'
              '.InnerRadius "0"\n.Axis "z"\n.Zrange "0", "%g"\n.Xcenter "0"\n.Ycenter "0"\n.Segments "0"\n.Create\nEnd With'
              % (name, i, mat, r, Ls))
            names.append("%s%d" % (name, i))
        H("wcs glob %s" % name, 'WCS.ActivateWCS "global"')
        for i in range(1, len(pts) - 1):
            H("sph %s%d" % (name, i), 'With Sphere\n.Reset\n.Name "%ss%d"\n.Component "ant"\n.Material "%s"\n.Axis "z"\n'
              '.CenterRadius "%g"\n.TopRadius "0"\n.BottomRadius "0"\n.Center "%g", "%g", "0"\n.Segments "0"\n.Create\nEnd With'
              % (name, i, mat, r, pts[i][0], pts[i][1]))
            names.append("%ss%d" % (name, i))
        H("union %s" % name, "\n".join('Solid.Add "ant:%s", "ant:%s"' % (names[0], n) for n in names[1:]))
        return names[0]
    o = layer("oc", ro, "PEC")
    dA = layer("dA", rd, "PE")
    H("outer hollow", 'Solid.Subtract "ant:%s", "ant:%s"' % (o, dA))
    d = layer("dc", rd, "PE")
    iA = layer("iA", ri, "PEC")
    H("diel hollow", 'Solid.Subtract "ant:%s", "ant:%s"' % (d, iA))
    i_ = layer("ic", ri, "PEC")
    # жила вниз на 6 мм, перемычка под щелью к левой лапе
    xe, xa = P["xe"], P["xa"]
    xcab = cx[0]
    yb_ = -yj - 6.0
    H("inner tail", 'With Brick\n.Reset\n.Name "itail"\n.Component "ant"\n.Material "PEC"\n'
      '.Xrange "%g", "%g"\n.Yrange "%g", "%g"\n.Zrange "%g", "%g"\n.Create\nEnd With' % (xcab - ri, xcab + ri, yb_ - ri, -yj, -ri, ri))
    H("bridge", 'With Brick\n.Reset\n.Name "bridge"\n.Component "ant"\n.Material "PEC"\n'
      '.Xrange "%g", "%g"\n.Yrange "%g", "%g"\n.Zrange "%g", "%g"\n.Create\nEnd With' % (-(xe + 6), xcab, yb_ - ri, yb_ + ri, -ri, ri))
    H("riser", 'With Brick\n.Reset\n.Name "riser"\n.Component "ant"\n.Material "PEC"\n'
      '.Xrange "%g", "-0.5"\n.Yrange "%g", "0"\n.Zrange "%g", "%g"\n.Create\nEnd With' % (-(xe + 6), yb_ - ri, -ri, ri))
    cut = layer("cu", ro, "PEC")                     # сплошной футляр кабеля — только для выреза в блоке
    H("block", 'With Brick\n.Reset\n.Name "block"\n.Component "ant"\n.Material "BLK"\n'
      '.Xrange "-Wb", "Wb"\n.Yrange "-Lbk", "Lb"\n.Zrange "-Tb", "Tb"\n.Create\nEnd With')
    H("block insert", 'Solid.Insert "ant:block", "ant:armR"\nSolid.Insert "ant:block", "ant:armL"\n'
      'Solid.Insert "ant:block", "ant:%s"\nSolid.Delete "ant:%s"\nSolid.Insert "ant:block", "ant:itail"\n'
      'Solid.Insert "ant:block", "ant:bridge"\nSolid.Insert "ant:block", "ant:riser"' % (cut, cut))
    H("merge", 'Solid.Add "ant:armR", "ant:%s"\nSolid.Add "ant:armL", "ant:%s"\nSolid.Add "ant:armL", "ant:itail"\n'
      'Solid.Add "ant:armL", "ant:bridge"\nSolid.Add "ant:armL", "ant:riser"' % (o, i_))
    xp = pts[0][0]
    H("port", 'With Port\n.Reset\n.PortNumber "1"\n.NumberOfModes "1"\n.AdjustPolarization "False"\n'
      '.PolarizationAngle "0.0"\n.ReferencePlaneDistance "0"\n.Coordinates "Free"\n.Orientation "ymin"\n'
      '.PortOnBound "True"\n.ClipPickedPortToBound "False"\n'
      '.Xrange "%g", "%g"\n.Yrange "-Lext", "-Lext"\n.Zrange "%g", "%g"\n.Create\nEnd With' % (xp - ro, xp + ro, -ro, ro))
    sp = P["sp"]
    H("background", 'With Background\n.ResetBackground\n.Type "Normal"\n.Epsilon "1.0"\n.Mu "1.0"\n'
      '.XminSpace "%g"\n.XmaxSpace "%g"\n.YminSpace "0"\n.YmaxSpace "%g"\n.ZminSpace "%g"\n.ZmaxSpace "%g"\n'
      '.ApplyInAllDirections "False"\nEnd With' % (sp, sp, sp, sp, sp))
    H("boundaries", 'With Boundary\n.Xmin "open"\n.Xmax "open"\n.Ymin "open"\n.Ymax "open"\n.Zmin "open"\n.Zmax "open"\n'
      '.Xsymmetry "none"\n.Ysymmetry "none"\n.Zsymmetry "magnetic"\n.ApplyInAllDirections "False"\nEnd With')
    H("frequency", 'Solver.FrequencyRange "fmin", "fmax"')
    for f in V.FF:
        H("ff %g" % f, 'With Monitor\n.Reset\n.Name "farfield (f=%g)"\n.Domain "Frequency"\n.FieldType "Farfield"\n'
          '.MonitorValue "%g"\n.ExportFarfieldSource "False"\n.UseSubvolume "False"\n.Create\nEnd With' % (f, f))
    H("mesh", 'With Mesh\n.MeshType "PBA"\n.SetCreator "High Frequency"\nEnd With\n'
      'With MeshSettings\n.SetMeshType "Hex"\n.Set "Version", 1%%\n.Set "StepsPerWaveNear", "%d"\n.Set "StepsPerWaveFar", "%d"\n'
      '.Set "WavelengthRefinementSameAsNear", "0"\n.Set "StepsPerBoxNear", "10"\n.Set "StepsPerBoxFar", "1"\n'
      '.Set "RatioLimitGeometry", "%d"\n.Set "EquilibrateOn", "1"\n.Set "Equilibrate", "1.5"\nEnd With'
      % (int(P["nwn"]), int(P["nwf"]), int(P["rlim"])))
    H("solver", 'ChangeSolverType "HF Time Domain"\nWith Solver\n.Method "Hexahedral"\n.CalculationType "TD-S"\n'
      '.StimulationPort "1"\n.StimulationMode "1"\n.SteadyStateLimit "-40"\n.MeshAdaption "False"\n'
      '.AutoNormImpedance "True"\n.NormingImpedance "50"\n.StoreTDResultsInCache "False"\n.FullDeembedding "False"\nEnd With')


if __name__ == "__main__":
    tag = sys.argv[1]
    P = dict(IBASE)
    if len(sys.argv) > 2:
        P.update(json.loads(Path(sys.argv[2]).read_text(encoding="utf-8")))
    F.build_feed = build_inf                          # тот же прогон/обработка, что и у осевого ввода
    F.FBASE = P
    de = V.start_de()
    try:
        m = F.run_feed(de, {}, tag)
        print(json.dumps({k: v for k, v in m.items() if k not in ("params", "mins")}, ensure_ascii=False), flush=True)
    finally:
        de.close()

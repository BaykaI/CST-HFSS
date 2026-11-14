# -*- coding: utf-8 -*-
"""Антенна на метаповерхности из валькнутов (по схеме патча 5 ГГц с метаповерхностью, C:\\WORK\\stacked15\\ms):
земля -> FR4 h1 -> питаемый квадратный патч Lp (коаксиальный штырь в (0, yf)) -> FR4 h2 -> сетка N x N валькнутов
с шагом p на верхней стороне. Ячейки - куски из pieces_ms.json (зазор плетения 0,3 мм при cs = 0,2788).
Расчёт и выгрузка - vklib.run (FD на тетраэдрах: косые зазоры).
python mant.py <tag> '{json}' 'f1,f2,..' [fd|fdfine]"""
import json
import sys

import vklib

ROOT = vklib.ROOT
MSP = json.load(open(ROOT / "pieces_ms.json"))
PIECES = MSP["pieces"]

DEFAULT = dict(
    GND=100.0, h1=3.0, h2=3.0, eps=4.4, tand=0.02, tcu=0.035, tgnd=0.035,
    p=16.0, N=4, cs=MSP["sc_ref"],     # шаг сетки, число ячеек по стороне, масштаб рисунка валькнута
    cx0=-2.0, cy0=5.77,                # центр рамки рисунка при масштабе 1 (совмещается с центром ячейки)
    Lp=26.0, yf=-7.0,                  # сторона патча, положение штыря по y
    fs=1.0,                            # масштаб рисунка ячейки внутри шага (1 -> 14,5 мм при шаге 16)
    msx=0.0, msy=0.0,                  # сдвиг метаповерхности относительно центра патча
    mirror=0.0,                        # 1 - левые колонки ячеек зеркальны (симметрия yz)
    ri=0.635, ro=2.05, tsh=0.5, Lcx=12.0, rp=0.635,
    fmin=1.8, fmax=3.2,
)
MESH = dict(fd=dict(tet=1, cpw=6, cpb=10, minp=3, maxp=10, dS=0.01, adapt=[2.45]),
            fdfine=dict(tet=1, cpw=8, cpb=14, minp=4, maxp=14, dS=0.005, adapt=[2.3, 2.45, 2.6]),
            fdwide=dict(tet=1, cpw=8, cpb=14, minp=4, maxp=14, dS=0.005, adapt=[2.3, 2.6, 2.9]))


def build(prj, P, ff_freqs, mesh=None, pieces=PIECES):
    P = dict(P)
    P["xf"] = 0.0
    hd = float(P.get("hd", 0))      # >0: штырь кончается диском rd на высоте h1, патч выше на hd (ёмкостная связь)
    P["hd"] = hd
    P["rd"] = float(P.get("rd", 0))
    ag = float(P.get("ag", 0))      # >0: воздушный зазор на каждом из 3 стыков плат (h1 и h2 - по 2 платы)
    P["ag"] = ag
    for k_ in ("ag1", "ag2", "ag3"):    # зазоры по стыкам А|Б, Б|В (над патчем), В|Г; по умолчанию ag
        P[k_] = float(P.get(k_, ag)) if P.get(k_) is not None else ag
    ag = P["ag1"] + P["ag2"] + P["ag3"]
    P["rr"] = float(P.get("rr", 0))  # >0: разгрузочное отверстие радиуса rr в прокладке над штырём
    P["zp"] = float(P["h1"]) + hd + P["ag1"]   # высота патча
    P["z2"] = P["zp"] + float(P["h2"]) + P["ag2"] + P["ag3"]
    if float(P.get("Wp", 0)) <= 0:
        P["Wp"] = P["Lp"]          # ширина патча (поперёк тока); по умолчанию квадрат
    # круговая поляризация: pa - поворот патча и штыря (град), cc - срез углов (+x+y и -x-y) до поворота
    pa, cc = float(P.get("pa", 0)), float(P.get("cc", 0))
    P["pa"], P["cc"] = pa, cc
    if pa and float(P.get("rotfeed", 1)):      # rotfeed 0: штырь остаётся на оси y (ромб - питание по диагонали)
        import math
        y0 = float(P["yf"])
        P["xf"], P["yf"] = -y0 * math.sin(math.radians(pa)), y0 * math.cos(math.radians(pa))
    P["fsy"] = float(P.get("fsy", 0)) or float(P["fs"])   # анизотропия ячейки: масштаб рисунка по y
    P["py"] = float(P.get("py", 0)) or float(P["p"])      # шаг ячеек по y
    lines = ['  StoreParameter "%s", "%s"' % (k, repr(float(v))) for k, v in P.items() if not isinstance(v, str)]
    prj.schematic.execute_vba_code("Sub Main()\n" + "\n".join(lines) + "\nEnd Sub\n", timeout=600)
    H = prj.model3d.add_to_history
    H("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
    H("materials",
      'With Material\n.Reset\n.Name "FR4"\n.Type "Normal"\n.Epsilon "eps"\n.Mue "1"\n'
      '.TanD "tand"\n.TanDFreq "2.45"\n.TanDGiven "True"\n.TanDModel "ConstTanD"\n'
      '.Colour "0.2","0.6","0.2"\n.Transparency "40"\n.Create\nEnd With\n'
      'With Material\n.Reset\n.Name "PTFE"\n.Type "Normal"\n.Epsilon "2.1"\n.Mue "1"\n'
      '.TanD "0.0002"\n.TanDFreq "2.45"\n.TanDGiven "True"\n.TanDModel "ConstTanD"\n'
      '.Colour "0.9","0.9","0.9"\n.Create\nEnd With\n'
      'With Material\n.Reset\n.Name "Cu"\n.Type "Lossy metal"\n.Sigma "5.8e7"\n.Mue "1"\n'
      '.Rho "8930"\n.Colour "1","0.6","0.2"\n.Create\nEnd With')
    g = '"-GND/2", "GND/2"'
    H("ground",
      'With Brick\n.Reset\n.Name "Gnd"\n.Component "ant"\n.Material "Cu"\n'
      '.Xrange %s\n.Yrange %s\n.Zrange "-tgnd", "0"\n.Create\nEnd With\n'
      'With Cylinder\n.Reset\n.Name "GHole"\n.Component "ant"\n.Material "Cu"\n'
      '.OuterRadius "ro"\n.InnerRadius "0"\n.Axis "z"\n.Zrange "-tgnd", "0"\n'
      '.Xcenter "xf"\n.Ycenter "yf"\n.Segments "0"\n.Create\nEnd With\n'
      'Solid.Subtract "ant:Gnd", "ant:GHole"' % (g, g))
    H("substrates",
      'With Brick\n.Reset\n.Name "Sub1"\n.Component "ant"\n.Material "FR4"\n'
      '.Xrange %s\n.Yrange %s\n.Zrange "0", "zp"\n.Create\nEnd With\n'
      'With Brick\n.Reset\n.Name "Sub2"\n.Component "ant"\n.Material "FR4"\n'
      '.Xrange %s\n.Yrange %s\n.Zrange "zp+tcu", "z2+tcu"\n.Create\nEnd With' % (g, g, g, g))
    if ag > 0:      # зазоры: вырезать слои воздуха на стыках А|Б (h1/2), Б|В (над патчем), В|Г (середина h2)
        gs = ""
        for nm_, key_, sub_, z0_ in (("G1", "ag1", "Sub1", "h1/2"), ("G2", "ag2", "Sub2", "zp+tcu"),
                                     ("G3", "ag3", "Sub2", "zp+tcu+ag2+h2/2")):
            if P[key_] > 0:
                gs += ('With Brick\n.Reset\n.Name "%s"\n.Component "ant"\n.Material "Vacuum"\n'
                       '.Xrange %s\n.Yrange %s\n.Zrange "%s", "%s+%s"\n.Create\nEnd With\n'
                       'Solid.Subtract "ant:%s", "ant:%s"\n' % (nm_, g, g, z0_, z0_, key_, sub_, nm_))
        H("air gaps", gs)
    if P["rr"] > 0:
        H("solder relief",
          'With Cylinder\n.Reset\n.Name "Rel"\n.Component "ant"\n.Material "Vacuum"\n'
          '.OuterRadius "rr"\n.InnerRadius "0"\n.Axis "z"\n.Zrange "zp+tcu", "zp+tcu+ag2+h2/2"\n'
          '.Xcenter "xf"\n.Ycenter "yf"\n.Segments "0"\n.Create\nEnd With\n'
          'Solid.Subtract "ant:Sub2", "ant:Rel"')
    if not (pa or cc):
        H("patch",
          'With Brick\n.Reset\n.Name "Patch"\n.Component "ant"\n.Material "Cu"\n'
          '.Xrange "-Wp/2", "Wp/2"\n.Yrange "-Lp/2", "Lp/2"\n.Zrange "zp", "zp+tcu"\n.Create\nEnd With')
    else:
        import math
        w2, l2 = float(P["Wp"]) / 2, float(P["Lp"]) / 2
        c_ = abs(cc)
        if cc > 0:      # срез углов +x+y и -x-y
            pp = [(-w2 + c_, -l2), (w2, -l2), (w2, l2 - c_), (w2 - c_, l2), (-w2, l2), (-w2, -l2 + c_)]
        elif cc < 0:    # срез углов +x-y и -x+y
            pp = [(-w2, -l2), (w2 - c_, -l2), (w2, -l2 + c_), (w2, l2), (-w2 + c_, l2), (-w2, l2 - c_)]
        else:
            pp = [(-w2, -l2), (w2, -l2), (w2, l2), (-w2, l2)]
        ca, sa = math.cos(math.radians(pa)), math.sin(math.radians(pa))
        pp = [(x * ca - y * sa, x * sa + y * ca) for x, y in pp]
        r = ('With Extrude\n.Reset\n.Name "Patch"\n.Component "ant"\n.Material "Cu"\n.Mode "Pointlist"\n'
             '.Height "tcu"\n.Twist "0"\n.Taper "0"\n.Origin "0", "0", "zp"\n.Uvector "1", "0", "0"\n.Vvector "0", "1", "0"\n')
        r += '.Point "%.5f", "%.5f"\n' % pp[0] + "".join('.LineTo "%.5f", "%.5f"\n' % q for q in pp[1:])
        H("patch", r + '.Create\nEnd With')
    if hd > 0 and P["rd"] > 0:
        H("feed disc",
          'With Cylinder\n.Reset\n.Name "Disc"\n.Component "ant"\n.Material "Cu"\n'
          '.OuterRadius "rd"\n.InnerRadius "0"\n.Axis "z"\n.Zrange "h1", "h1+tcu"\n'
          '.Xcenter "xf"\n.Ycenter "yf"\n.Segments "0"\n.Create\nEnd With\n'
          'Solid.Insert "ant:Sub1", "ant:Disc"')
    N = int(P["N"])
    s = ""
    cell = P.get("cell", "")
    if cell:
        # ячейка из geom3.py (cell_<имя>.json, мм при шаге 16): многоугольники с отверстиями, масштаб p/16
        polys = json.load(open(ROOT / ("cell_%s.json" % cell)))

        def ex(name, pts, ox, oy, mat="Cu"):
            r = ('With Extrude\n.Reset\n.Name "%s"\n.Component "ms"\n.Material "%s"\n'
                 '.Mode "Pointlist"\n.Height "tcu"\n.Twist "0"\n.Taper "0"\n'
                 '.Origin "0", "0", "z2+tcu"\n.Uvector "1", "0", "0"\n.Vvector "0", "1", "0"\n' % (name, mat))
            r += '.Point "%s+(p/16)*fs*(%g)", "%s+(p/16)*fsy*(%g)"\n' % (ox, pts[0][0], oy, pts[0][1])
            for x, y in pts[1:]:
                r += '.LineTo "%s+(p/16)*fs*(%g)", "%s+(p/16)*fsy*(%g)"\n' % (ox, x, oy, y)
            return r + '.Create\nEnd With\n'
        for i in range(N):
            for j in range(N):
                ox, oy = "((%g)*p+msx)" % (i - (N - 1) / 2), "((%g)*py+msy)" % (j - (N - 1) / 2)
                mir = float(P.get("mirror", 0)) > 0 and i < N / 2     # левые колонки - зеркально по x
                fl = (lambda q: [(-x, y) for x, y in q[::-1]]) if mir else (lambda q: q)
                for k, pg in enumerate(polys):
                    s += ex("C%d%d_%d" % (i, j, k), fl(pg["ext"]), ox, oy)
                    for m, hl in enumerate(pg["holes"]):
                        s += ex("H%d%d_%d_%d" % (i, j, k, m), fl(hl), ox, oy)
                        s += 'Solid.Subtract "ms:C%d%d_%d", "ms:H%d%d_%d_%d"\n' % (i, j, k, i, j, k, m)
        N = 0
    for i in range(N):
        for j in range(N):
            # центр ячейки (i - (N-1)/2)*p; рисунок сдвигается так, чтобы центр его рамки попал в центр ячейки
            ox = "((%g)*p-cs*cx0)" % (i - (N - 1) / 2)
            oy = "((%g)*p-cs*cy0)" % (j - (N - 1) / 2)
            for n, pc in enumerate(pieces):
                s += ('With Extrude\n.Reset\n.Name "C%d%d_%d"\n.Component "ms"\n.Material "Cu"\n'
                      '.Mode "Pointlist"\n.Height "tcu"\n.Twist "0"\n.Taper "0"\n'
                      '.Origin "0", "0", "z2+tcu"\n.Uvector "1", "0", "0"\n.Vvector "0", "1", "0"\n' % (i, j, n))
                x, y = pc["pts"][0]
                s += '.Point "%s+cs*(%g)", "%s+cs*(%g)"\n' % (ox, x, oy, y)
                for x, y in pc["pts"][1:]:
                    s += '.LineTo "%s+cs*(%g)", "%s+cs*(%g)"\n' % (ox, x, oy, y)
                s += '.Create\nEnd With\n'
    H("metasurface", s)
    H("coax",
      'With Cylinder\n.Reset\n.Name "PTFE"\n.Component "ant"\n.Material "PTFE"\n'
      '.OuterRadius "ro"\n.InnerRadius "ri"\n.Axis "z"\n.Zrange "-Lcx", "0"\n'
      '.Xcenter "xf"\n.Ycenter "yf"\n.Segments "0"\n.Create\nEnd With\n'
      'With Cylinder\n.Reset\n.Name "Shield"\n.Component "ant"\n.Material "PEC"\n'
      '.OuterRadius "ro+tsh"\n.InnerRadius "ro"\n.Axis "z"\n.Zrange "-Lcx", "-tgnd"\n'
      '.Xcenter "xf"\n.Ycenter "yf"\n.Segments "0"\n.Create\nEnd With\n'
      'With Cylinder\n.Reset\n.Name "Pin"\n.Component "ant"\n.Material "PEC"\n'
      '.OuterRadius "ri"\n.InnerRadius "0"\n.Axis "z"\n.Zrange "-Lcx", "0"\n'
      '.Xcenter "xf"\n.Ycenter "yf"\n.Segments "0"\n.Create\nEnd With\n'
      'With Cylinder\n.Reset\n.Name "Pin2"\n.Component "ant"\n.Material "PEC"\n'
      '.OuterRadius "rp"\n.InnerRadius "0"\n.Axis "z"\n.Zrange "0", "zp-hd"\n'
      '.Xcenter "xf"\n.Ycenter "yf"\n.Segments "0"\n.Create\nEnd With\n'
      'Solid.Insert "ant:Sub1", "ant:Pin2"')
    H("boundaries",
      'With Boundary\n.Xmin "expanded open"\n.Xmax "expanded open"\n'
      '.Ymin "expanded open"\n.Ymax "expanded open"\n.Zmin "open"\n.Zmax "expanded open"\n'
      '.Xsymmetry "none"\n.Ysymmetry "none"\n.Zsymmetry "none"\nEnd With')
    H("port",
      'With Port\n.Reset\n.PortNumber "1"\n.Label "coax"\n.NumberOfModes "1"\n'
      '.AdjustPolarization "False"\n.PolarizationAngle "0.0"\n.ReferencePlaneDistance "0"\n'
      '.Coordinates "Free"\n.Orientation "zmin"\n.PortOnBound "True"\n.ClipPickedPortToBound "False"\n'
      '.Xrange "xf-(ro+tsh)", "xf+(ro+tsh)"\n.Yrange "yf-(ro+tsh)", "yf+ro+tsh"\n'
      '.Zrange "-Lcx", "-Lcx"\n.Create\nEnd With')
    H("frequency", 'Solver.FrequencyRange "fmin", "fmax"')
    mon = ""
    for f in ff_freqs:
        mon += ('With Monitor\n.Reset\n.Name "%s"\n.Domain "Frequency"\n.FieldType "Farfield"\n'
                '.MonitorValue "%g"\n.ExportFarfieldSource "False"\n.UseSubvolume "False"\n'
                '.Create\nEnd With\n' % (vklib.pl.ff_name(f), f))
    if mon:
        H("farfield monitors", mon)
    M = mesh
    ad = ('.AddSampleInterval "%g", "%g", "1", "Single", "True"\n' % (M["adapt"][0], M["adapt"][0]) if len(M["adapt"]) == 1
          else '.AddSampleInterval "%g", "%g", "%d", "Equidistant", "True"\n' % (M["adapt"][0], M["adapt"][-1], len(M["adapt"])))
    H("mesh and solver",
      'With Mesh\n.MeshType "Tetrahedral"\nEnd With\n'
      'With MeshSettings\n.SetMeshType "Tet"\n.Set "Version", 1%%\n'
      '.Set "StepsPerWaveNear", "%d"\n.Set "StepsPerWaveFar", "%d"\n'
      '.Set "StepsPerBoxNear", "%d"\n.Set "StepsPerBoxFar", "1"\n'
      '.Set "VolMeshGradation", "1.5"\n.Set "SrfMeshGradation", "1.5"\nEnd With\n'
      'With MeshAdaption3D\n.SetType "HighFrequencyTet"\n.SetAdaptionStrategy "Energy"\n'
      '.MinPasses "%d"\n.MaxPasses "%d"\n.MaxDeltaS "%g"\n.NumberOfDeltaSChecks "1"\n'
      '.MultiFrequencyRefinement "True"\nEnd With\n'
      'ChangeSolverType "HF Frequency Domain"\n'
      'With FDSolver\n.SetMethod "Tetrahedral", "General purpose"\n.Stimulation "All", "1"\n'
      '.MeshAdaptionTet "True"\n.AutoNormImpedance "True"\n.NormingImpedance "50"\n'
      '.AddMonitorSamples "True"\n.ExtrudeOpenBC "True"\n'
      '.ResetSampleIntervals "all"\n%s'
      '.AddSampleInterval "", "", "", "Automatic", "False"\n'
      '.SetNumberOfResultDataSamples "1001"\nEnd With'
      % (M["cpw"], M["cpw"], M["cpb"], M["minp"], M["maxp"], M["dS"], ad))


if __name__ == "__main__":
    tag = sys.argv[1]
    P = dict(DEFAULT)
    if len(sys.argv) > 2 and sys.argv[2]:
        P.update(json.loads(sys.argv[2]))
    ffs = [float(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 and sys.argv[3] else []
    mesh = MESH[sys.argv[4] if len(sys.argv) > 4 else "fd"]
    vklib.build = build
    vklib.DEFAULT = P
    de = vklib.pl.start_de()
    o = vklib.run(de, {}, tag, ff_freqs=ffs, mesh=mesh)
    print(vklib.summary(o))

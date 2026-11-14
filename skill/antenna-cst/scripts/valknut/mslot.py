# -*- coding: utf-8 -*-
"""Метаповерхностная антенна с питанием через щель (по схеме Liu, Chen, Qing, IEEE TAP 2014), ячейки - валькнуты:
  z < 0:   плата питания FR4 hf, снизу микрополосковая линия wl (вдоль y от края платы, шлейф Lst за центр щели);
  z = 0:   земля со щелью Ls x Ws (длинная сторона по x, поперёк линии);
  0..h:    платы FR4 под метаповерхностью (h = 3 + 3);
  z = h:   сетка N x N ячеек cell_<cell>.json (geom3.py), шаг p, масштаб рисунка fs.
Волноводный порт на краю платы Ymin (граница open). Расчёт - vklib.run (FD на тетраэдрах).
python mslot.py <tag> '{json}' 'f1,f2,..' [fd|fdfine]"""
import json
import sys

import vklib

ROOT = vklib.ROOT

DEFAULT = dict(
    GND=100.0, hf=1.5, h=6.0, eps=4.4, tand=0.02, tcu=0.035,
    wl=2.9,                       # ширина линии 50 Ом на FR4 1,5
    Ls=30.0, Ws=1.6, Lst=14.0,    # щель и шлейф за её центром
    p=16.0, N=4, fs=0.93, cell="slot",
    fmin=1.8, fmax=3.2,
)
MESH = dict(fd=dict(tet=1, cpw=6, cpb=10, minp=3, maxp=10, dS=0.01, adapt=[2.45]),
            fdfine=dict(tet=1, cpw=8, cpb=14, minp=4, maxp=14, dS=0.005, adapt=[2.3, 2.45, 2.6]))


def build(prj, P, ff_freqs, mesh=None):
    lines = ['  StoreParameter "%s", "%s"' % (k, repr(float(v))) for k, v in P.items() if not isinstance(v, str)]
    prj.schematic.execute_vba_code("Sub Main()\n" + "\n".join(lines) + "\nEnd Sub\n", timeout=600)
    H = prj.model3d.add_to_history
    H("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
    H("materials",
      'With Material\n.Reset\n.Name "FR4"\n.Type "Normal"\n.Epsilon "eps"\n.Mue "1"\n'
      '.TanD "tand"\n.TanDFreq "2.45"\n.TanDGiven "True"\n.TanDModel "ConstTanD"\n'
      '.Colour "0.2","0.6","0.2"\n.Transparency "40"\n.Create\nEnd With\n'
      'With Material\n.Reset\n.Name "Cu"\n.Type "Lossy metal"\n.Sigma "5.8e7"\n.Mue "1"\n'
      '.Rho "8930"\n.Colour "1","0.6","0.2"\n.Create\nEnd With')
    g = '"-GND/2", "GND/2"'
    H("feed board",
      'With Brick\n.Reset\n.Name "FeedSub"\n.Component "ant"\n.Material "FR4"\n'
      '.Xrange %s\n.Yrange %s\n.Zrange "-hf", "0"\n.Create\nEnd With\n'
      'With Brick\n.Reset\n.Name "Line"\n.Component "ant"\n.Material "Cu"\n'
      '.Xrange "-wl/2", "wl/2"\n.Yrange "-GND/2", "Lst"\n.Zrange "-hf-tcu", "-hf"\n.Create\nEnd With' % (g, g))
    H("ground with slot",
      'With Brick\n.Reset\n.Name "Gnd"\n.Component "ant"\n.Material "Cu"\n'
      '.Xrange %s\n.Yrange %s\n.Zrange "0", "tcu"\n.Create\nEnd With\n'
      'With Brick\n.Reset\n.Name "Slot"\n.Component "ant"\n.Material "Cu"\n'
      '.Xrange "-Ls/2", "Ls/2"\n.Yrange "-Ws/2", "Ws/2"\n.Zrange "0", "tcu"\n.Create\nEnd With\n'
      'Solid.Subtract "ant:Gnd", "ant:Slot"' % (g, g))
    H("ms board",
      'With Brick\n.Reset\n.Name "MSSub"\n.Component "ant"\n.Material "FR4"\n'
      '.Xrange %s\n.Yrange %s\n.Zrange "tcu", "tcu+h"\n.Create\nEnd With' % (g, g))
    polys = json.load(open(ROOT / ("cell_%s.json" % P["cell"])))

    def ex(name, pts, ox, oy):
        r = ('With Extrude\n.Reset\n.Name "%s"\n.Component "ms"\n.Material "Cu"\n'
             '.Mode "Pointlist"\n.Height "tcu"\n.Twist "0"\n.Taper "0"\n'
             '.Origin "0", "0", "tcu+h"\n.Uvector "1", "0", "0"\n.Vvector "0", "1", "0"\n' % name)
        r += '.Point "%s+(p/16)*fs*(%g)", "%s+(p/16)*fs*(%g)"\n' % (ox, pts[0][0], oy, pts[0][1])
        for x, y in pts[1:]:
            r += '.LineTo "%s+(p/16)*fs*(%g)", "%s+(p/16)*fs*(%g)"\n' % (ox, x, oy, y)
        return r + '.Create\nEnd With\n'
    N = int(P["N"])
    s = ""
    for i in range(N):
        for j in range(N):
            ox, oy = "(%g)*p" % (i - (N - 1) / 2), "(%g)*p" % (j - (N - 1) / 2)
            for k, pg in enumerate(polys):
                s += ex("C%d%d_%d" % (i, j, k), pg["ext"], ox, oy)
                for m, hl in enumerate(pg["holes"]):
                    s += ex("H%d%d_%d_%d" % (i, j, k, m), hl, ox, oy)
                    s += 'Solid.Subtract "ms:C%d%d_%d", "ms:H%d%d_%d_%d"\n' % (i, j, k, i, j, k, m)
    H("metasurface", s)
    H("boundaries",
      'With Boundary\n.Xmin "expanded open"\n.Xmax "expanded open"\n'
      '.Ymin "open"\n.Ymax "expanded open"\n.Zmin "expanded open"\n.Zmax "expanded open"\n'
      '.Xsymmetry "none"\n.Ysymmetry "none"\n.Zsymmetry "none"\nEnd With')
    # порт на торце платы питания: от низа (с запасом под линией) до земли, по x - 6 ширин линии
    H("port",
      'With Port\n.Reset\n.PortNumber "1"\n.Label "line"\n.NumberOfModes "1"\n'
      '.AdjustPolarization "False"\n.PolarizationAngle "0.0"\n.ReferencePlaneDistance "0"\n'
      '.Coordinates "Free"\n.Orientation "ymin"\n.PortOnBound "True"\n.ClipPickedPortToBound "False"\n'
      '.Xrange "-3*wl-2*hf", "3*wl+2*hf"\n.Yrange "-GND/2", "-GND/2"\n'
      '.Zrange "-hf-tcu-4*hf", "tcu"\n.Create\nEnd With')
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

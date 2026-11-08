"""Проверка предела полосы патча на многослойной плате FR-4 (экран — нижний слой).
Квадратный патч, коаксиальное питание; добротность из импеданса, полоса КСВН<=S = (S-1)/(Q*sqrt(S)).
usage: python patch_q.py <f0_GHz> <h_mm> <tag>"""
import sys, os, math, json, time
sys.path.insert(0, __import__("os").environ.get("CLOVER4_ROOT", __import__("os").path.dirname(__import__("os").path.abspath(__file__))))
from crun import *
from clover import cyl, brick

f0 = float(sys.argv[1]); h = float(sys.argv[2]); tag = sys.argv[3]
er = 4.5
lam = 300.0 / f0
ee = (er + 1) / 2 + (er - 1) / 2 / math.sqrt(1 + 12 * h / 20)
L = 0.49 * lam / math.sqrt(er) * 1.0
W = L
G = 2.2 * L
path = os.path.join(ROOT, f"patch_{tag}.cst")
de = cst.interface.DesignEnvironment.new(); de.set_quiet_mode(True)
prj = de.new_mws(); m = prj.model3d; n = [0]


def H(name, vba):
    n[0] += 1; m.add_to_history(f"{n[0]:03d} {name}", vba)


H("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
H("params", "\n".join(f'MakeSureParameterExists "{a}", "{b}"' for a, b in
                      dict(L=L, W=W, G=G, h=h, xf=L * 0.22, epsr=er).items()))
H("mat", f'With Material\n.Reset\n.Name "FR4"\n.FrqType "all"\n.Type "Normal"\n.Epsilon "epsr"\n.Mu "1"\n'
         f'.TanD "0.02"\n.TanDFreq "{f0}"\n.TanDGiven "True"\n.TanDModel "ConstTanD"\n.Create\nEnd With\n'
         f'With Material\n.Reset\n.Name "PTFE"\n.FrqType "all"\n.Type "Normal"\n.Epsilon "2.1"\n.Mu "1"\n.Create\nEnd With')
H("geom", "\n".join([
    brick("sub", "b", "FR4", "-G/2", "G/2", "-G/2", "G/2", "0", "h"),
    brick("gnd", "b", "PEC", "-G/2", "G/2", "-G/2", "G/2", "-0.035", "0"),
    brick("patch", "b", "PEC", "-L/2", "L/2", "-W/2", "W/2", "h", "h+0.035"),
    'With Cylinder\n.Reset\n.Name "pin"\n.Component "b"\n.Material "PEC"\n.OuterRadius "0.255"\n.InnerRadius "0"\n'
    '.Axis "z"\n.Zrange "-10", "h+0.035"\n.Xcenter "xf"\n.Ycenter "0"\n.Segments "0"\n.Create\nEnd With',
    'With Cylinder\n.Reset\n.Name "ptfe"\n.Component "b"\n.Material "PTFE"\n.OuterRadius "0.84"\n.InnerRadius "0"\n'
    '.Axis "z"\n.Zrange "-10", "0"\n.Xcenter "xf"\n.Ycenter "0"\n.Segments "0"\n.Create\nEnd With',
    'With Cylinder\n.Reset\n.Name "tube"\n.Component "b"\n.Material "PEC"\n.OuterRadius "1.1"\n.InnerRadius "0.84"\n'
    '.Axis "z"\n.Zrange "-10", "-0.035"\n.Xcenter "xf"\n.Ycenter "0"\n.Segments "0"\n.Create\nEnd With',
    'Solid.Insert "b:ptfe", "b:pin"', 'Solid.Insert "b:sub", "b:pin"', 'Solid.Insert "b:gnd", "b:ptfe"',
    'Solid.Add "b:gnd", "b:tube"', 'Solid.Add "b:patch", "b:pin"']))
H("port", '''With Port
.Reset
.PortNumber "1"
.NumberOfModes "1"
.Coordinates "Free"
.Orientation "zmin"
.PortOnBound "True"
.Xrange "xf-1.6", "xf+1.6"
.Yrange "-1.6", "1.6"
.Zrange "-10", "-10"
.Create
End With''')
H("freq", f'Solver.FrequencyRange "{0.75 * f0:.3f}", "{1.25 * f0:.3f}"')
H("bg", 'With Background\n.XminSpace "0"\n.XmaxSpace "0"\n.YminSpace "0"\n.YmaxSpace "0"\n.ZminSpace "0"\n.ZmaxSpace "0"\nEnd With')
H("bnd", 'With Boundary\n.Xmin "expanded open"\n.Xmax "expanded open"\n.Ymin "expanded open"\n.Ymax "expanded open"\n'
         '.Zmin "open"\n.Zmax "expanded open"\n.ApplyInAllDirections "False"\nEnd With')
H("mesh", 'With Mesh\n.MeshType "PBA"\n.LinesPerWavelength "20"\n.MinimumStepNumber "10"\n.Automesh "True"\nEnd With')
H("solver", 'With Solver\n.Method "Hexahedral"\n.CalculationType "TD-S"\n.StimulationPort "All"\n.SteadyStateLimit "-40"\n'
            '.AutoNormImpedance "True"\n.NormingImpedance "50"\n.TimeStepStabilityFactor "0.8"\nEnd With')
prj.save(path, allow_overwrite=True)
P = dict(L=L, W=W, G=G, h=h, xf=L * 0.22, epsr=er)
m.run_solver(); prj.save()
f, s = read(path, S11, P)
z = [50 * (1 + x) / (1 - x) for x in s]
# резонанс — максимум R; добротность по производной реактанса: Q = f0/(2R) * dX/df
i0 = max(range(len(z)), key=lambda i: z[i].real)
fr, R = f[i0], z[i0].real
dX = (z[i0 + 3].imag - z[i0 - 3].imag) / (f[i0 + 3] - f[i0 - 3])
Q = abs(fr / (2 * R) * dX)
bw15 = 0.5 / (Q * math.sqrt(1.5)) * 100
bw2 = 1.0 / (Q * math.sqrt(2.0)) * 100
res = dict(f0=f0, h=h, L=L, fres=fr, R=R, Q=Q, bw15=bw15, bw2=bw2)
json.dump(res, open(os.path.join(ROOT, "final", f"patch_{tag}.json"), "w"))
print("ГОТОВО", json.dumps(res, ensure_ascii=False), flush=True)
de.close()

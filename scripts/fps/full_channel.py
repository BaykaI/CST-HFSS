# -*- coding: utf-8 -*-
"""Сквозная модель канала одной геометрией (проверка каскада channel.py):
  10x5 eps2.55 -> переход (2 ступени) -> стержень s=3.8: аттенюатор (плёнка A, ротатор La, плёнка B)
  -> пластина a -> участок Фарадея Lf -> пластина b (обратный квадруполь) -> переход обратно -> 10x5
  -> ридж-переход (A, B в eps2.55, C воздух) -> двухгребневый волновод Вивальди.
Размеры - из оптимизаций: trS38 (переход), rF (ридж), core_s3.8 (ядро), att s3.8 La20 (аттенюатор).

  full_channel.py <метка> m=1 ma=0
Выход: out/<метка>.json (S1,1  S2,1  S1,2  S2,2)."""
import json
import shutil
import sys
from pathlib import Path

import cst.interface as ci
import cst.results as cr

sys.path.insert(0, r"C:\WORK\fps\kit2\ferrite_ps_kit\scripts")
from geom import mat_dielectric, mat_ferrite

W = Path(r"C:\WORK\fps")
tag = sys.argv[1]
P = dict(m=1.0, ma=0.0, s=3.8, M4pi=1200.0, Mp=1200.0, Hq=10.0, Hin=1.0, eps_f=15.0, gL=2.0, dHf=20.0,
         eps_w=2.55, eps1=4.0, eps2=9.8, a=10.0, b=5.0,
         w1=8.2254, h1=4.6047, L1=3.4015, w2=5.1257, h2=4.3169, L2=2.3706, Lfd=4.0, Lb=4.0,
         La=20.0, Lr=14.0, Lt=4.0, Lg=1.0, tf=0.1, Rs=100.0,
         Lp=6.38, Lf=60.0,
         bw=6.4508, aw=10.005, sr=2.3088, g2=1.2, gA=3.7988, LA=3.8266, gB=2.5360, LB=4.1310, gC=1.2, LC=4.1368,
         Lrr=5.0, f_min=12.5, f_max=16.0)
P.update({k: float(v) for k, v in (a.split("=", 1) for a in sys.argv[2:])})
P["mlev"] = max(abs(P["m"]), 1e-3)
P["msign"] = 1.0 if P["m"] >= 0 else -1.0
P["mlev_a"] = max(abs(P["ma"]), 1e-3)
prj_path = W / "work" / (tag + ".cst")
for p in (prj_path, prj_path.with_suffix("")):
    if p.is_dir():
        shutil.rmtree(p, ignore_errors=True)
    elif p.exists():
        p.unlink()

g = P
# --- раскладка по z (числа) ---
z = 0.0
seg = []


def add(name, L):
    global z
    seg.append((name, z, z + L))
    z += L
    return seg[-1]


add("feed1", g["Lfd"]); add("s1a", g["L1"]); add("s2a", g["L2"]); add("rbufA", g["Lb"])
attB1 = add("attB1", 2 * g["Lg"] + g["Lr"]); add("rot", g["La"]); attB2 = add("attB2", 2 * g["Lg"] + g["Lr"])
add("cbufA", g["Lb"]); plA = add("plA", g["Lp"]); add("far", g["Lf"]); plB = add("plB", g["Lp"]); add("cbufB", g["Lb"])
add("rbufB", g["Lb"]); add("s2b", g["L2"]); add("s1b", g["L1"]); add("feed2", 2 * g["Lfd"])
add("rA", g["LA"]); add("rB", g["LB"]); add("rC", g["LC"]); add("rR", g["Lrr"])
Z = {n: (z1, z2) for n, z1, z2 in seg}


def brick(name, comp, mat, x, y, zz):
    return ('With Brick\n.Reset\n.Name "%s"\n.Component "%s"\n.Material "%s"\n.Xrange "%g", "%g"\n'
            '.Yrange "%g", "%g"\n.Zrange "%g", "%g"\n.Create\nEnd With\n' % (name, comp, mat, -x / 2, x / 2, -y / 2, y / 2,
                                                                         zz[0], zz[1]))


SECT = {"xp": ([(0, 0), (1, -1), (1, 1)], ("Hq", "0", "0")), "xn": ([(0, 0), (-1, 1), (-1, -1)], ("-Hq", "0", "0")),
        "yp": ([(0, 0), (1, 1), (-1, 1)], ("0", "-Hq", "0")), "yn": ([(0, 0), (-1, -1), (1, -1)], ("0", "Hq", "0"))}

de = ci.DesignEnvironment()
import atexit
atexit.register(lambda: de.close() if de.is_connected() else None)
de.set_quiet_mode(True)
prj = de.new_mws()
prj.save(str(prj_path), allow_overwrite=True)
V = lambda c, t=3600: prj.schematic.execute_vba_code("Sub Main()\n" + c + "\nEnd Sub\n", timeout=t)
V("\n".join('  StoreParameter "%s", "%s"' % (k, v) for k, v in P.items() if k not in ("m", "ma")))
H = prj.model3d.add_to_history
H("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
H("background", 'With Background\n.ResetBackground\n.Type "PEC"\nEnd With')
sig = 1.0 / (g["Rs"] * g["tf"] * 1e-3)
H("materials", mat_dielectric("wg", "eps_w", 0.0005) + mat_dielectric("t1", "eps1", 0.0003) +
  mat_dielectric("t2", "eps2", 0.0003) + mat_dielectric("buf", "eps_f", 0.0003) +
  mat_ferrite("ferZ", "mlev*M4pi", "0", "0", "msign*Hin") + mat_ferrite("ferA", "mlev_a*M4pi", "0", "0", "Hin") +
  "".join(mat_ferrite("fq" + k + "a", "Mp", *hb) for k, (_, hb) in SECT.items()) +
  "".join(mat_ferrite("fq" + k + "b", "Mp", *("-(%s)" % h for h in hb)) for k, (_, hb) in SECT.items()) +
  '\nWith Material\n .Reset\n .Name "film"\n .FrqType "all"\n .Type "Anisotropic"\n'
  ' .EpsilonX "eps_f"\n .EpsilonY "eps_f"\n .EpsilonZ "eps_f"\n .MuX "1"\n .MuY "1"\n .MuZ "1"\n'
  ' .SigmaX "0"\n .SigmaY "%g"\n .SigmaZ "%g"\n .Create\nEnd With' % (sig, sig))
s = g["s"]
body = ""
body += brick("feed1", "CH", "wg", g["b"], g["a"], Z["feed1"])
body += brick("s1a", "CH", "t1", g["h1"], g["w1"], Z["s1a"]) + brick("s2a", "CH", "t2", g["h2"], g["w2"], Z["s2a"])
for n in ("rbufA", "attB1", "attB2", "cbufA", "cbufB", "rbufB"):
    body += brick(n, "CH", "buf", s, s, Z[n])
body += brick("rot", "CH", "ferA", s, s, Z["rot"]) + brick("far", "CH", "ferZ", s, s, Z["far"])
body += brick("s2b", "CH", "t2", g["h2"], g["w2"], Z["s2b"]) + brick("s1b", "CH", "t1", g["h1"], g["w1"], Z["s1b"])
body += brick("feed2", "CH", "wg", g["b"], g["a"], Z["feed2"])
body += brick("rAB", "CH", "wg", g["bw"], g["aw"], (Z["rA"][0], Z["rB"][1]))
body += brick("rCR", "CH", "Vacuum", g["bw"], g["aw"], (Z["rC"][0], Z["rR"][1]))
H("body", body)
# гребни ридж-перехода
rid, ins = "", ""
for n, gap in (("rA", "gA"), ("rB", "gB"), ("rC", "gC"), ("rR", "g2")):
    for sgn, nm in ((1, "p"), (-1, "n")):
        x1, x2 = (g[gap] / 2, g["bw"] / 2) if sgn > 0 else (-g["bw"] / 2, -g[gap] / 2)
        rid += ('With Brick\n.Reset\n.Name "%s%s"\n.Component "RG"\n.Material "PEC"\n.Xrange "%g", "%g"\n'
                '.Yrange "%g", "%g"\n.Zrange "%g", "%g"\n.Create\nEnd With\n'
                % (n, nm, x1, x2, -g["sr"] / 2, g["sr"] / 2, Z[n][0], Z[n][1]))
        ins += 'Solid.Insert "CH:%s", "RG:%s%s"\n' % ("rAB" if n in ("rA", "rB") else "rCR", n, nm)
H("ridges", rid)
H("ridge cut", ins)
# пластины: 4 сектора, a - прямой квадруполь, b - обратный
for end, zz in (("a", Z["plA"]), ("b", Z["plB"])):
    for k, (tri, _) in SECT.items():
        pts = "\n".join('.%s "%g", "%g"' % ("Point" if i == 0 else "LineTo", x * s / 2, y * s / 2)
                        for i, (x, y) in enumerate(tri + [tri[0]]))
        H("sector %s%s" % (k, end),
          'WCS.ActivateWCS "local"\nWCS.SetNormal 0, 0, 1\nWCS.SetOrigin 0, 0, "%g"\nWCS.SetUVector 1, 0, 0\n'
          'With Polygon\n.Reset\n.Name "p%s%s"\n.Curve "c%s%s"\n%s\n.Create\nEnd With\n'
          'With ExtrudeCurve\n.Reset\n.Name "Q%s%s"\n.Component "CH"\n.Material "fq%s%s"\n.Thickness "%g"\n'
          '.Twistangle "0.0"\n.Taperangle "0.0"\n.DeleteProfile "True"\n.Curve "c%s%s:p%s%s"\n.Create\nEnd With\n'
          'WCS.ActivateWCS "global"' % (zz[0], k, end, k, end, pts, k, end, k, end, zz[1] - zz[0], k, end, k, end))
# плёнки аттенюатора: слой tf в плоскости x = 0, шестиугольник со скосами Lt
for nm, host in (("A", "attB1"), ("B", "attB2")):
    z0 = Z[host][0] + g["Lg"]
    L, Lt = g["Lr"], g["Lt"]
    poly = [(z0, 0), (z0 + Lt, s / 2), (z0 + L - Lt, s / 2), (z0 + L, 0), (z0 + L - Lt, -s / 2), (z0 + Lt, -s / 2),
            (z0, 0)]
    pts = "\n".join('.%s "%g", "%g"' % ("Point" if i == 0 else "LineTo", u, v) for i, (u, v) in enumerate(poly))
    H("film " + nm,
      'WCS.ActivateWCS "local"\nWCS.SetNormal 1, 0, 0\nWCS.SetOrigin "%g", 0, 0\nWCS.SetUVector 0, 0, 1\n'
      'With Polygon\n.Reset\n.Name "f%s"\n.Curve "cf%s"\n%s\n.Create\nEnd With\n'
      'With ExtrudeCurve\n.Reset\n.Name "F%s"\n.Component "CH"\n.Material "film"\n.Thickness "%g"\n'
      '.Twistangle "0.0"\n.Taperangle "0.0"\n.DeleteProfile "True"\n.Curve "cf%s:f%s"\n.Create\nEnd With\n'
      'WCS.ActivateWCS "global"\nSolid.Insert "CH:%s", "CH:F%s"' % (-g["tf"] / 2, nm, nm, pts, nm, g["tf"], nm, nm,
                                                                   host, nm))
zt = z
port = ('With Port\n.Reset\n.PortNumber "%d"\n.NumberOfModes "1"\n.AdjustPolarization "False"\n'
        '.PolarizationAngle "0.0"\n.ReferencePlaneDistance "0"\n.Coordinates "Free"\n.Orientation "%s"\n'
        '.PortOnBound "True"\n.ClipPickedPortToBound "False"\n.Xrange "%g", "%g"\n.Yrange "%g", "%g"\n'
        '.Zrange "%g", "%g"\n.Create\nEnd With\n')
H("ports", port % (1, "zmin", -g["b"] / 2, g["b"] / 2, -g["a"] / 2, g["a"] / 2, 0, 0) +
  port % (2, "zmax", -g["bw"] / 2, g["bw"] / 2, -g["aw"] / 2, g["aw"] / 2, zt, zt))
H("boundaries", 'With Boundary\n.Xmin "electric"\n.Xmax "electric"\n.Ymin "electric"\n.Ymax "electric"\n'
                '.Zmin "electric"\n.Zmax "electric"\nEnd With')
H("freq", 'Solver.FrequencyRange "f_min", "f_max"')
V('  ChangeSolverType "HF Time Domain"\n'
  '  With Mesh\n    .MeshType "PBA"\n  End With\n'
  '  With MeshSettings\n    .SetMeshType "Hex"\n    .Set "StepsPerWaveNear", "20"\n    .Set "StepsPerWaveFar", "20"\n'
  '    .Set "StepsPerBoxNear", "10"\n  End With\n'
  '  With Solver\n    .Method "Hexahedral"\n    .StimulationPort "All"\n    .StimulationMode "All"\n'
  '    .SteadyStateLimit "-45"\n    .MeshAdaption "False"\n  End With')
prj.save()
V("  Dim ok As Boolean\n  ok = Solver.Start", 36000)
prj.save()
de.close()
m3 = cr.ProjectFile(str(prj_path), allow_interactive=True).get_3d()
out = {"params": P, "length_mm": zt}
for n in m3.get_tree_items():
    if n.startswith("1D Results\\S-Parameters\\"):
        it = m3.get_result_item(n)
        out.setdefault("f", list(it.get_xdata()))
        out[n.split("\\")[-1]] = [[complex(v).real, complex(v).imag] for v in it.get_ydata()]
(W / "out" / (tag + ".json")).write_text(json.dumps(out), encoding="utf-8")
print(tag, "готово, длина %.1f мм" % zt)

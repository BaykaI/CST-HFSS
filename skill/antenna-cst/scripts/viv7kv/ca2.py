# -*- coding: utf-8 -*-
"""Компактная комбинированная антенна по Wang & Xie (XJTU, IEEE TAP 2017; AMEREM 2018): ТЕМ-рупор с профилем
волнового сопротивления Клопфенштейна (50 Ом в точке питания -> Z2 в раскрыве) + магнитный диполь (виток: верхняя
полоса от кромки раскрыва назад и задняя стенка вниз к основанию).
  основание z = 0, y = 0..L, ширина W; электрод - Nseg плоских трапеций: высота h(y) = g + (H - g)*((y - y0)/(L - y0))^ph,
  ширина w(y) из Z(y) Клопфенштейна по формуле микрополоска в воздухе над основанием (Хаммерстад, eps = 1).
Питание - дискретный порт 50 Ом (основание - вершина электрода), половина модели. python ca2.py <tag> '<json>'"""
import json
import sys

import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.special import i1

sys.path.insert(0, r"C:\WORK\viv7kv")
import ca  # noqa: E402
import p7  # noqa: E402

DEF2 = dict(L=180.0, H=150.0, W=80.0, g=4.5, y0=8.0, Z1=50.0, Z2=150.0, Gm=0.03, ph=1.8, Wl=20.0, loop=1.0,
            nseg=16, tp=1.5, fmin=0.2, fmax=5.5, sp=120.0, nwn=15, nwf=10, rlim=15)


def z_ms(w, h, er=1.0):
    """Волновое сопротивление полоски ширины w над плоскостью на высоте h (Хаммерстад), подложка er."""
    u = w / h
    z0 = 60.0 * np.log(8.0 / u + u / 4.0) if u <= 1 else 120 * np.pi / (u + 1.393 + 0.667 * np.log(u + 1.444))
    ee = (er + 1) / 2 + (er - 1) / 2 / np.sqrt(1 + 12 / u)
    return z0 / np.sqrt(ee)


def w_for(z, h, er=1.0):
    return brentq(lambda w: z_ms(w, h, er) - z, 1e-3 * h, 200 * h)


def klopf(x, Z1, Z2, Gm):
    """Профиль Клопфенштейна, x = 0..1."""
    G0 = 0.5 * np.log(Z2 / Z1)
    A = np.arccosh(max(abs(G0) / Gm, 1.0000001))
    t = 2 * x - 1

    def phi(t_):
        f = lambda y: (i1(A * np.sqrt(max(1 - y * y, 1e-12))) / (A * np.sqrt(max(1 - y * y, 1e-12)))) if A > 0 else 0.5
        return quad(f, 0, t_)[0]
    lnz = 0.5 * np.log(Z1 * Z2) + G0 / np.cosh(A) * A * A * phi(t)
    return float(np.exp(lnz))


def profile(P):
    L, H, g, y0, ph = P["L"], P["H"], P["g"], P["y0"], P["ph"]
    n = int(P["nseg"])
    xs = np.linspace(0, 1, n + 1) ** 1.3            # гуще у питания
    ys = y0 + (L - y0) * xs
    hs = g + (H - P["tp"] - g) * xs ** ph
    zs = np.array([klopf(x, P["Z1"], P["Z2"], P["Gm"]) for x in xs])
    Lpe = float(P.get("Lpe", 0.0)) if float(P.get("pe", 0)) > 0 else 0.0
    ws = np.array([min(w_for(z, h, 2.3 if y < y0 + Lpe else 1.0), P["W"]) for z, h, y in zip(zs, hs, ys)])
    return ys, hs, ws, zs


def build2(prj, P):
    H_ = prj.model3d.add_to_history
    H_("units", 'With Units\n.SetUnit "Length", "mm"\n.SetUnit "Frequency", "GHz"\n.SetUnit "Time", "ns"\nEnd With')
    H_("component", 'Component.New "ant"')
    L, Hh, W, g, y0, tp, Wl = (P[k] for k in ("L", "H", "W", "g", "y0", "tp", "Wl"))
    H_("base", 'With Brick\n.Reset\n.Name "base"\n.Component "ant"\n.Material "PEC"\n.Xrange "%g", "%g"\n'
       '.Yrange "%g", "%g"\n.Zrange "%g", "0"\n.Create\nEnd With' % (-W / 2, W / 2, -tp, L, -tp))
    ys, hs, ws, zs = profile(P)
    for i in range(len(ys) - 1):
        v = np.array([0.0, ys[i + 1] - ys[i], hs[i + 1] - hs[i]])
        Ls = float(np.linalg.norm(v))
        v /= Ls
        trap = [(-ws[i] / 2, 0.0), (ws[i] / 2, 0.0), (ws[i + 1] / 2, Ls * 1.002), (-ws[i + 1] / 2, Ls * 1.002),
                (-ws[i] / 2, 0.0)]
        nm = "elec" if i == 0 else "elec%d" % i
        H_("electrode %d" % i, ca.extr(nm, trap, (0.0, ys[i], hs[i]), (1, 0, 0), v, tp))
        if i > 0:
            H_("electrode merge %d" % i, 'Solid.Add "ant:elec", "ant:%s"' % nm)
    if float(P.get("pe", 0)) > 0:      # вкладыш ПЭ под вершиной электрода (электрод внутри блока)
        Lpe = float(P["Lpe"])
        kk = int(np.searchsorted(ys, y0 + Lpe))
        hpe = float(hs[min(kk, len(hs) - 1)]) + tp + 2.0
        wpe = float(ws[min(kk, len(ws) - 1)]) + 10.0
        H_("material PE", 'With Material\n.Reset\n.Name "PE"\n.Folder ""\n.FrqType "all"\n.Type "Normal"\n.Epsilon "2.3"\n'
           '.Mu "1"\n.TanD "0.0003"\n.TanDFreq "2"\n.TanDGiven "True"\n.TanDModel "ConstTanD"\n'
           '.Colour "0.9", "0.75", "0.3"\n.Create\nEnd With')
        H_("pe block", 'With Brick\n.Reset\n.Name "peblk"\n.Component "ant"\n.Material "PE"\n.Xrange "%g", "%g"\n'
           '.Yrange "%g", "%g"\n.Zrange "0", "%g"\n.Create\nEnd With\nSolid.Insert "ant:peblk", "ant:elec"'
           % (-wpe / 2, wpe / 2, y0 - 3, y0 + Lpe, hpe))
    if float(P.get("loop", 1)) > 0:
        H_("top", 'With Brick\n.Reset\n.Name "top"\n.Component "ant"\n.Material "PEC"\n.Xrange "%g", "%g"\n'
           '.Yrange "0", "%g"\n.Zrange "%g", "%g"\n.Create\nEnd With' % (-Wl / 2, Wl / 2, L, Hh - tp, Hh))
        H_("rear", 'With Brick\n.Reset\n.Name "rear"\n.Component "ant"\n.Material "PEC"\n.Xrange "%g", "%g"\n'
           '.Yrange "%g", "0"\n.Zrange "-%g", "%g"\n.Create\nEnd With' % (-Wl / 2, Wl / 2, -tp, tp, Hh))
        H_("merge", 'Solid.Add "ant:base", "ant:rear"\nSolid.Add "ant:elec", "ant:top"\nSolid.Add "ant:base", "ant:elec"')
    if float(P.get("coax", 0)) > 0:
        # реальный ввод: RG-213 снизу через основание, жила к вершине электрода внутри вкладыша ПЭ, порт на торце
        ri, rd, ro, Lc = 1.03, 3.62, 4.5, float(P.get("Lc", 60.0))
        yc = y0 + ri + 0.5
        cyl = lambda nm, mat, r1, r0, z1, z2: ('With Cylinder\n.Reset\n.Name "%s"\n.Component "ant"\n.Material "%s"\n'
                                               '.OuterRadius "%g"\n.InnerRadius "%g"\n.Axis "z"\n.Zrange "%g", "%g"\n'
                                               '.Xcenter "0"\n.Ycenter "%g"\n.Segments "0"\n.Create\nEnd With'
                                               % (nm, mat, r1, r0, z1, z2, yc))
        H_("material PEc", 'With Material\n.Reset\n.Name "PEc"\n.Folder ""\n.FrqType "all"\n.Type "Normal"\n.Epsilon "2.25"\n'
           '.Mu "1"\n.TanD "0.0003"\n.TanDFreq "2"\n.TanDGiven "True"\n.TanDModel "ConstTanD"\n'
           '.Colour "0.95", "0.95", "0.95"\n.Create\nEnd With')
        H_("base hole", cyl("bhole", "PEC", rd, 0, -tp - 1, 0.01) + '\nSolid.Subtract "ant:base", "ant:bhole"')
        H_("coax inner", cyl("inner", "PEC", ri, 0, -Lc, g + 0.5))
        H_("coax diel", cyl("cdiel", "PEc", rd, ri, -Lc, 0))
        H_("coax outer", cyl("outer", "PEC", ro, rd, -Lc, 0))
        if float(P.get("pe", 0)) > 0:
            H_("pe insert inner", 'Solid.Insert "ant:peblk", "ant:inner"')
        hv = "base" if float(P.get("loop", 1)) > 0 else "elec"       # с витком электрод уже слит с основанием
        H_("coax merge", 'Solid.Add "ant:%s", "ant:inner"\nSolid.Add "ant:base", "ant:outer"' % hv)
        H_("port", 'With Port\n.Reset\n.PortNumber "1"\n.NumberOfModes "1"\n.AdjustPolarization "False"\n'
           '.PolarizationAngle "0.0"\n.ReferencePlaneDistance "0"\n.Coordinates "Free"\n.Orientation "zmin"\n'
           '.PortOnBound "True"\n.ClipPickedPortToBound "False"\n.Xrange "%g", "%g"\n.Yrange "%g", "%g"\n'
           '.Zrange "%g", "%g"\n.Create\nEnd With' % (-ro, ro, yc - ro, yc + ro, -Lc, -Lc))
    else:
        H_("port", 'With DiscretePort\n.Reset\n.PortNumber "1"\n.Type "SParameter"\n.Label ""\n.Impedance "50"\n'
           '.VoltagePortImpedance "0.0"\n.Voltage "1.0"\n.Current "1.0"\n.SetP1 "False", "0", "%g", "0"\n'
           '.SetP2 "False", "0", "%g", "%g"\n.InvertDirection "False"\n.LocalCoordinates "False"\n.Monitor "True"\n'
           '.Radius "0.0"\n.Wire ""\n.Position "end1"\n.Create\nEnd With' % (y0, y0, g))
    # окружение, мониторы, сетка, решатель - как в ca.build (общий хвост)
    ca._tail(prj, P)
    if float(P.get("coax", 0)) > 0:      # порт на нижней границе: снизу без запаса
        sp = P["sp"]
        H_("background coax", 'With Background\n.ResetBackground\n.Type "Normal"\n.Epsilon "1.0"\n.Mu "1.0"\n'
           '.XminSpace "%g"\n.XmaxSpace "%g"\n.YminSpace "%g"\n.YmaxSpace "%g"\n.ZminSpace "0"\n.ZmaxSpace "%g"\n'
           '.ApplyInAllDirections "False"\nEnd With' % (sp, sp, sp, sp, sp))


def main():
    tag = sys.argv[1]
    P = dict(DEF2)
    P.update(json.loads(sys.argv[2]))
    ys, hs, ws, zs = profile(P)
    print("профиль: y %s\n h %s\n w %s\n Z %s" % (np.round(ys, 1), np.round(hs, 1), np.round(ws, 1), np.round(zs, 0)))
    ca.build = build2
    ca.run(tag, P)
    p7.analyze(tag, plot=True)
    print(ca.line(tag), flush=True)


if __name__ == "__main__":
    main()

# -*- coding: utf-8 -*-
"""Опорный расчёт: простой широкий печатный диполь (две прямоугольные пластины, питание в центре) на FR4 1 мм без экрана.
Сколько нужно длины/ширины, чтобы на 880–960 МГц был КСВН ≤1,5 без согласования. fatdip.py L,W [L,W ...]"""
import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, r"C:\WORK\gsm80")
import diplib as gl

OUT = gl.ROOT / "fatdip"; OUT.mkdir(exist_ok=True)


def build(prj, L, W, g=2.0):
    H = prj.model3d.add_to_history
    pars = dict(L=L, W=W, g=g, t_sub=1.0, t_cu=0.035, eps=4.5, tand=0.022, fmin=0.5, fmax=2.6)
    prj.schematic.execute_vba_code("Sub Main()\n" + "\n".join('  StoreParameter "%s", "%s"' % (k, repr(float(v))) for k, v in pars.items())
                                   + "\nEnd Sub\n", timeout=300)
    H("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
    H("materials",
      'With Material\n.Reset\n.Name "FR4"\n.Type "Normal"\n.Epsilon "eps"\n.Mue "1"\n.TanD "tand"\n.TanDFreq "1.5"\n'
      '.TanDGiven "True"\n.TanDModel "ConstTanD"\n.Colour "0.85","0.80","0.35"\n.Create\nEnd With\n'
      'With Material\n.Reset\n.Name "Cu"\n.Type "Lossy metal"\n.Sigma "5.8e7"\n.Mue "1"\n.Rho "8930"\n.Colour "1","0.6","0.2"\n.Create\nEnd With')
    H("board", 'With Brick\n.Reset\n.Name "Board"\n.Component "d"\n.Material "FR4"\n'
               '.Xrange "-L/2-3", "L/2+3"\n.Yrange "-W/2-3", "W/2+3"\n.Zrange "-t_sub", "0"\n.Create\nEnd With')
    H("arms", 'With Brick\n.Reset\n.Name "A1"\n.Component "d"\n.Material "Cu"\n.Xrange "g/2", "L/2"\n.Yrange "-W/2", "W/2"\n'
              '.Zrange "0", "t_cu"\n.Create\nEnd With\n'
              'With Brick\n.Reset\n.Name "A2"\n.Component "d"\n.Material "Cu"\n.Xrange "-L/2", "-g/2"\n.Yrange "-W/2", "W/2"\n'
              '.Zrange "0", "t_cu"\n.Create\nEnd With')
    H("port", 'With DiscretePort\n.Reset\n.PortNumber "1"\n.Type "SParameter"\n.Label "feed"\n.Impedance "50"\n'
              '.VoltagePortImpedance "0.0"\n.Voltage "1.0"\n.Current "1.0"\n.SetP1 "False", "-g/2", "0", "t_cu"\n'
              '.SetP2 "False", "g/2", "0", "t_cu"\n.InvertDirection "False"\n.LocalCoordinates "False"\n.Monitor "True"\n'
              '.Radius "0.0"\n.Wire ""\n.Position "end1"\n.Create\nEnd With')
    gl.finish(H, gl.MESH)


if __name__ == "__main__":
    de = gl.start_de()
    for a in sys.argv[1:]:
        L, W = map(float, a.split(","))
        tag = "fd_L%.0f_W%.0f" % (L, W); d = OUT / tag; d.mkdir(exist_ok=True)
        prj = de.new_mws(); path = d / (tag + ".cst"); prj.save(str(path), allow_overwrite=True)
        try:
            build(prj, L, W); prj.save(); st, dt = gl.solve(prj); prj.save()
            f, s = gl.read_s11(path); np.savez(d / "s11.npz", f=f, s11=s)
            z = 50 * (1 + s) / (1 - s); g = np.abs(s); v = (1 + g) / (1 - np.minimum(g, 0.999))
            m = (f > 0.6) & (f < 1.4); i = np.where(m)[0][np.argmin(np.abs(z[m].imag) + 1e3 * (z[m].real < 15))]
            dz = (z[i + 2] - z[i - 2]) / (f[i + 2] - f[i - 2]); Q = f[i] * abs(dz) / (2 * z[i].real)
            ok = f[(v <= 1.5) & m]
            bw = (ok.max() - ok.min()) * 1e3 if len(ok) else 0
            print("%s: резонанс %.0f МГц, R=%.0f Ом, Q=%.1f, полоса КСВН<=1,5 ~%.0f МГц (%s)" % (tag, f[i] * 1e3, z[i].real, Q, bw, st), flush=True)
        except Exception as e:
            print(tag, "ОТКАЗ", repr(e)[:200], flush=True)
        finally:
            try: prj.close()
            except Exception: pass
    print("DONE")

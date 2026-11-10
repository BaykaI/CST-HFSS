# -*- coding: utf-8 -*-
"""Виды и сечения деталей Вивальди 7 кВ (N200P2_8ba9c5d3) прямо из STEP (CadQuery/OCP, системный Python 3.12).

  load(name)                     - тело из C:\\WORK\\viv7kv\\parts\\step\\<name>.step (кэш)
  hlr(shape, n, xdir)            - ортогональная проекция с удалением невидимых линий: n - направление К НАБЛЮДАТЕЛЮ,
                                   xdir - ось u листа; v = n × xdir. Возвращает (видимые, невидимые) списки ломаных (u, v).
  section(shape, o, n, xdir)     - сечение плоскостью (точка o, нормаль n к наблюдателю): список замкнутых контуров (u, v).
Система координат модели: x - поперёк щели, y - к раскрыву (излучение), z - по толщине (z > 0 - крышка вкладыша).
"""
from functools import lru_cache
from pathlib import Path

import numpy as np
import cadquery as cq
from OCP.BRepLib import BRepLib
from OCP.HLRAlgo import HLRAlgo_Projector
from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape
from OCP.gp import gp_Ax2, gp_Dir, gp_Pnt
from OCP.TopAbs import TopAbs_EDGE
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS

STEP = Path(r"C:\WORK\viv7kv\pkg\step")      # STEP пакета (build_parts7.py), не parts\step


@lru_cache(maxsize=None)
def load(name):
    return cq.importers.importStep(str(STEP / (name + ".step"))).val()


def compound(names):
    return cq.Compound.makeCompound([load(n) for n in names])


def _edges(shp):
    out = []
    if shp is None or shp.IsNull():
        return out
    ex = TopExp_Explorer(shp, TopAbs_EDGE)
    while ex.More():
        out.append(cq.Edge(TopoDS.Edge_s(ex.Current())))
        ex.Next()
    return out


def _disc(e, step=0.25):
    try:
        L = e.Length()
    except Exception:
        return None
    if L < 1e-4:
        return None
    if e.geomType() == "LINE":
        ts = [0.0, 1.0]
    else:
        ts = list(np.linspace(0, 1, max(3, int(L / step) + 1)))
    try:
        P = e.positions(ts)
    except Exception:
        return None
    return np.array([(p.x, p.y, p.z) for p in P])


def hlr(shape, n=(0, 0, 1), xdir=(1, 0, 0), hidden=False, smooth=False, step=0.25):
    algo = HLRBRep_Algo()
    algo.Add(shape.wrapped)
    algo.Projector(HLRAlgo_Projector(gp_Ax2(gp_Pnt(0, 0, 0), gp_Dir(*n), gp_Dir(*xdir))))
    algo.Update()
    algo.Hide()
    h = HLRBRep_HLRToShape(algo)
    vis_c = [h.VCompound(), h.OutLineVCompound()] + ([h.Rg1LineVCompound()] if smooth else [])
    hid_c = [h.HCompound(), h.OutLineHCompound()] if hidden else []
    res = []
    for comps in (vis_c, hid_c):
        lines = []
        for c in comps:
            if c is None or c.IsNull():
                continue
            BRepLib.BuildCurves3d_s(c)
            for e in _edges(c):
                p = _disc(e, step)
                if p is not None:
                    lines.append(p[:, :2])
        res.append(lines)
    return res[0], res[1]


def section(shape, o=(0, 0, 0), n=(0, 0, 1), xdir=(1, 0, 0), size=600.0, step=0.25):
    o, n, xd = (np.array(a, float) for a in (o, n, xdir))
    yd = np.cross(n, xd)
    pl = cq.Face.makePlane(size, size, cq.Vector(*o), cq.Vector(*n))
    cut = shape.intersect(pl)
    loops = []
    for f in cut.Faces():
        for w in [f.outerWire()] + f.innerWires():
            pts = []
            for e in w.Edges():
                p = _disc(e, step)
                if p is None:
                    continue
                pts.append(p)
            if not pts:
                continue
            # стыковка рёбер в замкнутый контур (рёбра могут быть в обратном направлении)
            chain = [pts.pop(0)]
            while pts:
                end = chain[-1][-1]
                best, bi, rev = 1e9, 0, False
                for i, q in enumerate(pts):
                    for r, qq in ((False, q[0]), (True, q[-1])):
                        dd = np.linalg.norm(qq - end)
                        if dd < best:
                            best, bi, rev = dd, i, r
                q = pts.pop(bi)
                chain.append(q[::-1] if rev else q)
            P = np.vstack(chain) - o
            loops.append(np.column_stack([P @ xd, P @ yd]))
    return loops


def bbox(shape):
    b = shape.BoundingBox()
    return b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    for nm in ("p1_lapa_prav", "p2_lapa_lev", "p3_trubka", "p5_korpus", "p6_kryshka", "p7_kant_prav", "p7_kant_lev",
               "p10_polukhomut", "p13_plenka_hs", "p17_razem_N", "p9_vint", "p9c_vint_flanec", "p4_pe", "p4_core",
               "p4_jacket", "p4_braid_asm"):
        s = load(nm)
        print("%-16s V=%8.2f см3  bbox %s" % (nm, s.Volume() / 1e3, " ".join("%.2f" % v for v in bbox(s))))


def clip(shape, x0=-500, x1=500, y0=-500, y1=500, z0=-500, z1=500):
    """Часть тела внутри параллелепипеда (для видов разрезов: оставшаяся за секущей плоскостью половина)."""
    b = cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))
    return shape.intersect(b)

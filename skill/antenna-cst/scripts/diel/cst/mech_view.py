# -*- coding: utf-8 -*-
"""STL деталей механической модели + картинка: кассета закрыта / раскрыта / в стенде."""
import struct
import sys
from pathlib import Path

import numpy as np

LC = float(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1][0].isdigit() else 15.0
OUT = Path(r"C:\WORK\diel\cst\mech")
PRJ = OUT / ("mech_L%g.cst" % LC)
CAS = ["Cell:HalfA", "Cell:HalfB", "Hardware:PinRound", "Hardware:PinDiamond", "Hardware:MagnetA1",
       "Hardware:MagnetB1", "Hardware:MagnetA2", "Hardware:MagnetB2", "Sample:Sample"]
FIX = ["Fixture:KVP1", "Fixture:KVP2", "Fixture:KVP1_sma", "Fixture:KVP2_sma", "Fixture:Base", "Fixture:Bracket1",
       "Fixture:Rail", "Fixture:Carriage", "Fixture:PushPlate", "Fixture:Springs", "Fixture:Plunger",
       "Fixture:Clamp", "Fixture:Lever"] + ["Fixture:KVP%dPin%d" % (i, k) for i in (1, 2) for k in range(1, 5)]
COL = {"HalfA": "#b8bec8", "HalfB": "#9aa3b0", "Sample": "#f0902a", "KVP1": "#c9a55a", "KVP2": "#c9a55a",
       "KVP1_sma": "#d8b870", "KVP2_sma": "#d8b870", "Base": "#8a9099", "Bracket1": "#a0a6ae",
       "Carriage": "#a0a6ae", "Springs": "#5577aa"}


def fn_of(p):
    return OUT / ("stl_L%g_%s.stl" % (LC, p.replace(":", "_")))


def export():
    import cst.interface as ci
    de = ci.DesignEnvironment()
    de.set_quiet_mode(True)
    try:
        prj = de.open_project(str(PRJ))
        for p in CAS + FIX:
            c, n = p.split(":")
            prj.schematic.execute_vba_code(
                'Sub Main()\n  With STL\n    .Reset\n    .FileName "%s"\n    .Component "%s"\n    .Name "%s"\n'
                '    .ScaleToUnit True\n    .Write\n  End With\nEnd Sub\n' % (fn_of(p), c, n), timeout=600)
        prj.close()
    finally:
        de.close()


def read_stl(fn):
    b = fn.read_bytes()
    if b[:5] == b"solid" and b"facet" in b[:400]:
        v = [list(map(float, l.split()[1:4])) for l in b.decode(errors="ignore").splitlines()
             if l.strip().startswith("vertex")]
        t = np.array(v).reshape(-1, 3, 3)
    else:
        n = struct.unpack("<I", b[80:84])[0]
        a = np.frombuffer(b[84:84 + n * 50], dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]))
        t = a["v"].reshape(-1, 3, 3).astype(float)
    return t * 1000 if np.abs(t).max() < 1 else t   # CST пишет в метрах


def draw():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    tri = {p: read_stl(fn_of(p)) for p in CAS + FIX if fn_of(p).exists()}
    light = np.array([0.35, -0.55, 0.75])

    def add(ax, t, name, shift=(0, 0, 0)):
        t = t + np.array(shift)
        v = t[:, :, [2, 0, 1]]                 # на экране: z модели вправо, x вглубь, y вверх
        n = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0])
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
        sh = 0.5 + 0.5 * np.abs(n @ light)
        base = np.array(matplotlib.colors.to_rgb(COL.get(name, "#5b6069")))
        ax.add_collection3d(Poly3DCollection(v, facecolor=np.clip(base[None] * sh[:, None], 0, 1), edgecolor="none"))

    fig = plt.figure(figsize=(17, 6.8))
    views = [("Кассета закрыта (магниты, без винтов)", CAS, {}, (-5, LC + 5), (-22, 22), (-20, 20)),
             ("Кассета раскрыта: B снята со штифтов", CAS, {"HalfB": 24, "MagnetB1": 24, "MagnetB2": 24},
              (-5, LC + 5), (-22, 46), (-20, 20)),
             ("В стенде: КВП1 неподвижен, КВП2 на каретке, рычажный прижим", CAS + FIX, {},
              (-70, LC + 100), (-40, 40), (-35, 45))]
    for k, (title, parts, sh, zl, xl, yl) in enumerate(views):
        ax = fig.add_subplot(1, 3, k + 1, projection="3d")
        for p in parts:
            if p in tri:
                nm = p.split(":")[1]
                add(ax, tri[p], nm, (sh.get(nm, 0), 0, 0))
        ax.set_xlim(*zl)
        ax.set_ylim(*xl)
        ax.set_zlim(*yl)
        ax.set_box_aspect((zl[1] - zl[0], xl[1] - xl[0], yl[1] - yl[0]))
        ax.view_init(elev=22, azim=-60)
        ax.set_xlabel("z (ось), мм", labelpad=6)
        ax.set_ylabel("x", labelpad=4)
        ax.set_zlabel("y", labelpad=4)
        ax.set_title(title, fontsize=10, pad=2)
    fig.suptitle("Кассета-ячейка 16×8, L = %g мм: разъём по середине широких стенок, штифты Ø4 + 2 пары магнитов; "
                 "в стенде базируется штифтами в отверстиях фланцев ГОСТ и зажимается рычагом через пружины"
                 % LC, fontsize=11, y=0.99)
    fig.subplots_adjust(left=0.01, right=0.99, top=0.9, bottom=0.02, wspace=0.05)
    fn = OUT / ("Кассета_16x8_L%g.png" % LC)
    fig.savefig(fn, dpi=115)
    print("picture:", fn.name.encode("ascii", "replace"))


if __name__ == "__main__":
    if "noexport" not in sys.argv:
        export()
    draw()

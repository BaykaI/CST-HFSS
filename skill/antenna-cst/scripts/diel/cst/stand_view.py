# -*- coding: utf-8 -*-
"""Картинка стенда: STL всех тел сборки (имена берутся из CST) + рендер matplotlib.
Слева - закрыто (измерение), справа - открыто: траверса отведена, вставка поднята."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, r"C:\WORK\diel\cst")
from mech_view import read_stl  # noqa: E402

OUT = Path(r"C:\WORK\diel\cst\mech\stand")
STL = OUT / "stl"
PRJ = OUT / "stand_asm.cst"
NAMES = OUT / "names.txt"


def export():
    import cst.interface as ci
    STL.mkdir(exist_ok=True)
    de = ci.DesignEnvironment()
    de.set_quiet_mode(True)
    try:
        prj = de.open_project(str(PRJ))
        V = lambda c: prj.schematic.execute_vba_code("Sub Main()\n" + c + "\nEnd Sub\n", timeout=900)
        V('  Dim h As Integer, i As Integer\n  h = FreeFile\n  Open "%s" For Output As #h\n'
          '  For i = 0 To Solid.GetNumberOfShapes - 1\n    Print #h, Solid.GetNameOfShapeFromIndex(i)\n  Next i\n'
          '  Close #h' % NAMES)
        for full in NAMES.read_text(encoding="cp1251").split():
            c, n = full.split(":")
            V('  With STL\n    .Reset\n    .FileName "%s"\n    .Component "%s"\n    .Name "%s"\n'
              '    .ScaleToUnit True\n    .Write\n  End With' % (STL / (c + "__" + n + ".stl"), c, n))
        prj.close()
    finally:
        de.close()


COL = {"Insert": "#aab3c0", "Port": "#8d97a6", "KVP": "#c9a55a", "Frame": "#7d838c", "Sample": "#f0902a",
       "Hardware": "#4a4f57"}
MOVING = ("Port_Port2", "KVP_KVP2")


def draw():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    parts = {f.stem: read_stl(f) for f in sorted(STL.glob("*.stl"))}
    light = np.array([0.3, -0.6, 0.75])
    fig = plt.figure(figsize=(18, 13))
    views = [("Измерение: прижим пружинами 2×200 Н, эксцентрик не касается траверсы", False,
              (-75, 140), (-60, 75), (-50, 75), (24, -62)),
             ("Смена образца: эксцентрик отвёл траверсу на 11 мм, вставка снята со штифтов", True,
              (-75, 140), (-60, 75), (-50, 75), (24, -62)),
             ("Крупно (закрыто): порт 1 со штифтами, вставка с ручкой, порт 2", False,
              (-30, 45), (-45, 45), (-40, 40), (28, -70)),
             ("Крупно (открыто): штифты порта 1 и вставка с образцом", True,
              (-30, 50), (-45, 45), (-40, 75), (28, -70))]
    for k, (title, opened, zl, xl, yl, vw) in enumerate(views):
        ax = fig.add_subplot(2, 2, k + 1, projection="3d")
        V, C = [], []
        for nm, t in parts.items():
            comp, solid = nm.split("__")
            t = t.copy()
            if opened:
                if comp in MOVING or solid.startswith(("KVP2", "Port2")):
                    t[..., 2] += 11
                if comp.startswith("Insert") or comp == "Sample":
                    t[..., 1] += 32
                    t[..., 2] += 4
                if solid == "CamDisc":
                    t[..., 2] += 11
            v = t[:, :, [2, 0, 1]]
            keep = ((v[..., 0] >= zl[0] - 5) & (v[..., 0] <= zl[1] + 5)).all(axis=1)
            v = v[keep]
            if not len(v):
                continue
            n = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0])
            n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
            sh = 0.45 + 0.55 * np.abs(n @ light)
            key = next((p for p in COL if comp.startswith(p)), "Hardware")
            base = np.array(matplotlib.colors.to_rgb(COL[key]))
            V.append(v)
            C.append(np.clip(base[None] * sh[:, None], 0, 1))
        ax.add_collection3d(Poly3DCollection(np.concatenate(V), facecolor=np.concatenate(C), edgecolor="none"))
        ax.set_xlim(*zl)
        ax.set_ylim(*xl)
        ax.set_zlim(*yl)
        ax.set_box_aspect((zl[1] - zl[0], xl[1] - xl[0], yl[1] - yl[0]))
        ax.view_init(elev=vw[0], azim=vw[1])
        ax.set_xlabel("z (ось канала), мм", labelpad=8)
        ax.set_ylabel("x", labelpad=6)
        ax.set_zlabel("y", labelpad=4)
        ax.set_title(title, fontsize=10, pad=0)
    fig.suptitle("Стенд быстрой смены образца 16×8 под покупные КВП (фланец ГОСТ 13317-89): порт 1 неподвижен "
                 "(2 штифта), траверса порта 2 на тягах, цельная вставка 15 мм с пояском", fontsize=11, y=0.98)
    fig.subplots_adjust(left=0.0, right=1.0, top=0.94, bottom=0.02, wspace=0.0, hspace=0.08)
    fn = OUT / "Стенд_16x8.png"
    fig.savefig(fn, dpi=110)
    print("ok")


if __name__ == "__main__":
    if "noexport" not in sys.argv:
        export()
    draw()

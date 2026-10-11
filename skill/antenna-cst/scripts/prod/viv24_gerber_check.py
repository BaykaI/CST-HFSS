# -*- coding: utf-8 -*-
"""Независимая проверка выходных Gerber/Excellon: разбор файлов (регионы G36/G37, полярность LPD/LPC, контур D10),
площадь меди и габариты, отверстия; картинка review\\gerber_check.png (рисуется только из файлов).
  gerber_check.py <папка платы>"""
import re
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, Polygon


def parse_gerber(p):
    txt = p.read_text(encoding="ascii")
    assert "%MOMM*%" in txt and "%FSLAX46Y46*%" in txt, "формат"
    regs, pol, cur, inreg, path = [], "D", None, False, []
    for ln in txt.splitlines():
        if ln.startswith("%LP"):
            pol = ln[3]
        elif ln.startswith("G36"):
            inreg, cur = True, []
        elif ln.startswith("G37"):
            regs.append((pol, cur)); inreg = False
        else:
            m = re.match(r"X(-?\d+)Y(-?\d+)D0([123])\*", ln)
            if m:
                pt = (int(m.group(1)) / 1e6, int(m.group(2)) / 1e6)
                if inreg:
                    cur.append(pt)
                else:
                    path.append((pt, m.group(3)))
    assert txt.rstrip().endswith("M02*"), "нет M02"
    return regs, path


def area(pts):
    a = np.array(pts); x, y = a[:, 0], a[:, 1]
    return 0.5 * abs(float(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y)))


def parse_drl(p):
    tools, holes, cur = {}, [], None
    for ln in p.read_text(encoding="ascii").splitlines():
        m = re.match(r"T(\d+)C([\d.]+)", ln)
        if m:
            tools[m.group(1)] = float(m.group(2)); continue
        m = re.match(r"T(\d+)$", ln)
        if m:
            cur = tools[m.group(1)]; continue
        m = re.match(r"X([-\d.]+)Y([-\d.]+)", ln)
        if m:
            holes.append((float(m.group(1)), float(m.group(2)), cur))
    return holes


if __name__ == "__main__":
    d = Path(sys.argv[1])
    name = d.name
    regs_t, _ = parse_gerber(d / (name + "_Top.gtl"))
    regs_b, _ = parse_gerber(d / (name + "_Bot.gbl"))
    _, outline = parse_gerber(d / (name + "_Contour.gko"))
    holes = parse_drl(d / (name + "_PTH.drl"))
    ol = np.array([p for p, _ in outline])
    print("контур: X %.3f..%.3f Y %.3f..%.3f (точек %d, замкнут: %s)" % (ol[:, 0].min(), ol[:, 0].max(), ol[:, 1].min(), ol[:, 1].max(),
          len(ol), np.allclose(ol[0], ol[-1])))
    for nm, regs in (("Top", regs_t), ("Bot", regs_b)):
        dark = sum(area(r) for p, r in regs if p == "D"); clear = sum(area(r) for p, r in regs if p == "C")
        closed = all(np.allclose(r[0], r[-1]) for _, r in regs)
        allp = np.vstack([np.array(r) for _, r in regs])
        inside = (allp[:, 0] >= ol[:, 0].min() - 1e-9).all() and (allp[:, 0] <= ol[:, 0].max() + 1e-9).all() and \
                 (allp[:, 1] >= ol[:, 1].min() - 1e-9).all() and (allp[:, 1] <= ol[:, 1].max() + 1e-9).all()
        print("%s: регионов %d (тёмных %d, clear %d), площадь меди %.1f мм2 (clear %.1f), замкнуты: %s, внутри контура: %s"
              % (nm, len(regs), sum(p == "D" for p, _ in regs), sum(p == "C" for p, _ in regs), dark - clear, clear, closed, inside))
    print("отверстий: %d, диаметры %s" % (len(holes), sorted({h[2] for h in holes})))
    fig, axs = plt.subplots(1, 2, figsize=(11, 9.5))
    for ax, (nm, regs, col) in zip(axs, (("Top", regs_t, "#c8792e"), ("Bot", regs_b, "#1f5fbf"))):
        ax.plot(ol[:, 0], ol[:, 1], "k-", lw=1)
        for p, r in regs:
            ax.add_patch(Polygon(r, closed=True, fc=col if p == "D" else "white", ec="none"))
        for x, y, dd in holes:
            ax.add_patch(Circle((x, y), dd / 2, fc="white", ec="k", lw=0.3))
        ax.set_aspect("equal"); ax.set_xlim(-3, ol[:, 0].max() + 3); ax.set_ylim(-3, ol[:, 1].max() + 3)
        ax.set_title("из файла %s_%s" % (name, nm)); ax.grid(alpha=0.25)
    fig.tight_layout(); fig.savefig(Path(r"C:\WORK\prod\viv24\review") / "gerber_check.png", dpi=80)
    print("ok")

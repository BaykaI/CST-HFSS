# -*- coding: utf-8 -*-
"""DXF 1:1 для ЧПУ/ЭЭО (мм, начало координат - центр окна, X ∥ a) + график фаз мер по полосе.
python mkcam.py -> C:\\WORK\\calkit\\out\\cam\\*.dxf, C:\\WORK\\calkit\\out\\Фазы_мер.png"""
import json
import math
from pathlib import Path

import ezdxf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(r"C:\WORK\calkit")
OUT = ROOT / "out"
CAM = OUT / "cam"
CAM.mkdir(parents=True, exist_ok=True)
K = json.loads((ROOT / "kit.json").read_text(encoding="utf-8"))
C0 = 299.792458


def outline(W, ch):
    h = W / 2
    return [(-h + ch, -h), (h - ch, -h), (h, -h + ch), (h, h - ch), (h - ch, h), (-h + ch, h), (-h, h - ch), (-h, -h + ch)]


def part_dxf(path, k, window, title):
    doc = ezdxf.new("R2010", setup=True)
    doc.header["$INSUNITS"] = 4                       # мм
    for n, c in (("CONTOUR_MILL", 7), ("WINDOW_EDM", 1), ("HOLES_EDM", 3), ("CENTER", 8), ("NOTES", 2)):
        doc.layers.add(n, color=c)
    m = doc.modelspace()
    m.add_lwpolyline(outline(k["W"], k["ch"]), close=True, dxfattribs={"layer": "CONTOUR_MILL"})
    if window:
        a2, b2 = k["a"] / 2, k["b"] / 2
        m.add_lwpolyline([(-a2, -b2), (a2, -b2), (a2, b2), (-a2, b2)], close=True, dxfattribs={"layer": "WINDOW_EDM"})
    for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
        m.add_circle((sx * k["A"] / 2, sy * k["A1"] / 2), k["d"] / 2, dxfattribs={"layer": "HOLES_EDM"})
    h = k["W"] / 2 + 3
    m.add_line((-h, 0), (h, 0), dxfattribs={"layer": "CENTER", "linetype": "CENTER"})
    m.add_line((0, -h), (0, h), dxfattribs={"layer": "CENTER", "linetype": "CENTER"})
    txt = [title, "1:1 mm, origin = window center, X || a (wide wall)"]
    if window:
        txt += ["WINDOW_EDM: %.3f x %.3f, tol %s, corner R <= %.2f, 1 rough + >=3 skim passes"
                % (k["a"], k["b"], k["wnd_tol"].replace("±", "+/-"), k["R"]),
                "HOLES_EDM: 4 x D%.1f H9 (%.3f..%.3f), same setup as window, position D0.02"
                % (k["d"], k["d"], k["d"] + (0.030 if k["d"] < 6 else 0.036))]
    else:
        txt += ["HOLES_EDM: 4 x D%.1f H9, position D0.05" % k["d"]]
    for i, t in enumerate(txt):
        m.add_text(t, height=0.8, dxfattribs={"layer": "NOTES"}).set_placement((-h, -h - 2 - 1.3 * i))
    doc.saveas(str(path))


def main():
    for key, k in K.items():
        tag = "16x8" if key == "16x8" else "7.2x3.4"
        code = "KNV16" if key == "16x8" else "KNV7"
        part_dxf(CAM / ("%s.01_Sekciya_%s_okno_otv.dxf" % (code, tag)), k, True,
                 "%s.01-01/-02/-03 section %s (L per drawing)" % (code, tag))
        part_dxf(CAM / ("%s.02_KZ_%s_otv.dxf" % (code, tag)), k, False, "%s.02 short %s, L = %.1f" % (code, tag, k["Lsc"]))
    # график фаз
    fig, axs = plt.subplots(1, 2, figsize=(13, 5.2))
    for ax, (key, k) in zip(axs, K.items()):
        f = np.linspace(k["f1"], k["f2"], 300)
        lg = (C0 / f) / np.sqrt(1 - (C0 / f / (2 * k["a"])) ** 2)
        d = {s["lab"]: s["L"] for s in k["sec"]}
        for lab, L, st in (("КЗ+λ/8 (= эл. длина Line λ/4 для TRL)", d["λ/8"], "-"), ("КЗ+λ/4 (Open в SOL)", d["λ/4"], "-"),
                           ("КЗ+λ/8+λ/4 (= 3λ/8)", d["λ/8"] + d["λ/4"], "-"), ("КЗ+λ/2 (контрольная)", d["λ/2"], "--")):
            ax.plot(f, 720 * L / lg, st, label=lab)
        ax.axhspan(20, 160, color="0.92", zorder=0)
        ax.axhline(360, color="k", lw=1.2, ls=":")
        ax.text(k["f1"] + 0.1, 365, "360° = КЗ", fontsize=8)
        ax.axvline(k["f0"], color="0.5", lw=0.8)
        ax.set_title("%s: сдвиг фазы отражения относительно КЗ (f0 = %s ГГц)" %
                     ("16×8" if key == "16x8" else "7,2×3,4", ("%.2f" % k["f0"]).replace(".", ",")), fontsize=10)
        ax.set_xlabel("Частота, ГГц")
        ax.set_ylabel("Градусы")
        ax.set_xlim(k["f1"], k["f2"])
        ax.set_ylim(0, 500)
        ax.set_yticks(range(0, 501, 45))
        ax.grid(alpha=0.3)
        ax.text(k["f1"] + 0.1, 25, "серое - допустимая электрическая длина Line TRL (20…160°)", fontsize=8, color="0.35")
    axs[0].legend(fontsize=8, loc="upper left")
    fig.tight_layout()
    fig.savefig(OUT / "Фазы_мер.png", dpi=130)
    print("ok")


if __name__ == "__main__":
    main()

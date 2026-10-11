# -*- coding: utf-8 -*-
"""Сборка архива стержневой антенны по шаблону (STEP/STL, CST + макрос 2024, чертежи PDF/DXF, графики, паспорт).
Конфигурация антенны — словарь CFG (см. make_pkg_art.py / make_pkg_143.py)."""
import json
import shutil
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import numpy as np
from matplotlib.backends.backend_pdf import PdfPages

import drawlib as dl
import pkglib as pl

ru = pl.ru


def fmt(x):
    return ru(("%.2f" % x).rstrip("0").rstrip("."))


def rod_polygon(prof):
    """prof: [(s, r), ...] по оси (s от внутреннего конца) -> замкнутый контур (s, ±r) с вертикальными ступенями."""
    up = [(prof[0][0], 0.0)]
    for s, r in prof:
        up.append((s, r))
    up.append((prof[-1][0], 0.0))
    lo = [(s, -r) for s, r in reversed(prof)]
    return up[:-1] + [(prof[-1][0], 0.0)] + lo


def draw_rod_sheet(S, prof, X0, Y0, k, dims_len, dims_dia, notes_xy=None):
    """Вид стержня сбоку. prof — [(s, r)] с повторами s для ступеней; X0,Y0 — начало оси на листе; k — масштаб."""
    P = lambda s, r: (X0 + s * k, Y0 + r * k)
    pts = [P(s, r) for s, r in prof] + [P(s, -r) for s, r in reversed(prof)]
    S.poly(pts, dl.LW_MAIN)
    for (s1, r1), (s2, r2) in zip(prof[:-1], prof[1:]):          # линии перехода между участками
        if abs(s1 - s2) < 1e-9 and r1 > 0 and r2 > 0:
            continue
    seen = set()
    for s, r in prof:                                          # видимые рёбра (границы участков)
        if s in seen or s in (prof[0][0], prof[-1][0]):
            continue
        seen.add(s)
        rr = max(rv for sv, rv in prof if abs(sv - s) < 1e-9)
        S.line(P(s, rr), P(s, -rr), dl.LW_THIN)
    S.center(P(prof[0][0] - 4 / k, 0), P(prof[-1][0] + 4 / k, 0))
    for (s1, s2, off, txt) in dims_len:
        S.dim(P(s1, 0), P(s2, 0), off, txt, "h")
    for (s, r, off, txt) in dims_dia:
        S.dim(P(s, -r), P(s, r), off, txt, "v")


def write_dxf_profile(path, prof, extra=()):
    """DXF 1:1 (мм): контур стержня в осевом сечении (слой CONTOUR), ось (CENTER), доп. контуры (WAVEGUIDE)."""
    import ezdxf
    doc = ezdxf.new("R2010")
    doc.layers.add("CONTOUR", color=7); doc.layers.add("CENTER", color=1, linetype="CENTER"); doc.layers.add("WAVEGUIDE", color=3)
    msp = doc.modelspace()
    pts = [(s, r) for s, r in prof] + [(s, -r) for s, r in reversed(prof)]
    msp.add_lwpolyline(pts, close=True, dxfattribs={"layer": "CONTOUR"})
    msp.add_line((prof[0][0] - 3, 0), (prof[-1][0] + 3, 0), dxfattribs={"layer": "CENTER"})
    for poly in extra:
        msp.add_lwpolyline(poly, close=True, dxfattribs={"layer": "WAVEGUIDE"})
    doc.saveas(str(path))


def check_and_save(S, pdf, png, log):
    bad = S.check()
    log.append("%s: %s" % (Path(png).name, "наездов нет" if not bad else "; ".join(bad[:6])))
    S.save(pdf, png)
    return bad


def readme(path, text):
    Path(path).write_text(text.strip() + "\n", encoding="utf-8")


def copy_cst(src_cst, dst_dir, name):
    dst_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src_cst, dst_dir / (name + ".cst"))
    src_dir = Path(src_cst).with_suffix("")
    if src_dir.exists():
        shutil.copytree(src_dir, dst_dir / name, ignore=shutil.ignore_patterns("*.lok", "ModelCache", "*.bak*", "Hex*", "*.dmp"))
    for lok in dst_dir.rglob("*.lok"):
        lok.unlink()

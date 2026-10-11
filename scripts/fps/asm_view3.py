# -*- coding: utf-8 -*-
"""Сборка всей ФАР для снимка: решётка Вивальди 8x8 (импорт STEP) + 64 канала (упрощённо, в реальных размерах:
переход, аттенюатор, фазовращатель Фарадея, переход, ридж) + 4 квадранта общей запитки 1:16 (с зеркалированием).
Показаны объёмы трактов (заполнение волноводов); металл корпуса не рисуется.

  asm_view.py <метка>"""
import json
import re
import shutil
import sys
from pathlib import Path

import cst.interface as ci

sys.path.insert(0, r"C:\WORK\fps")
from feedgeom import Geo, TGeo, build_quad3, cyl, load_materials, A, B

W = Path(r"C:\WORK\fps")
tag = sys.argv[1]
D = 11.505
ZPORT = -8.0                          # плоскость портов решётки (z = -Lw)
LCH = 181.4 - 12.0                    # длина канала (плёнки аттенюатора 9 мм, зазоры 0.5 мм)
ZCH = ZPORT - LCH                     # вход каналов
_q = build_quad3(Geo("tmp"), {k: dict(Lb=3.2, w1=0.9, w2=2.5, sp=4.4, nb=4) for k in ("cA", "cB", "cC")})
ZQ = ZCH - _q["ZOUT"]                 # z-сдвиг квадрантов (выходы квадранта на ZOUT)


def channel(g, X, Y, z0):
    """Упрощённый канал (z0 - вход 10x5, вверх до порта решётки)."""
    s, segs = 3.8, []
    z = z0
    def seg(L, x, y, mat):
        nonlocal z
        g.box(X - x / 2, X + x / 2, Y - y / 2, Y + y / 2, z, z + L, mat)
        z += L
    # вход повёрнут: E || y (размеры x <-> y), поворот поляризации на 90° делает сердцевина Фарадея
    seg(4.0, A, B, "wg"); seg(3.40, 8.23, 4.60, "t1"); seg(2.37, 5.13, 4.32, "t2"); seg(4.0, s, s, "buf")
    seg(10.0, s, s, "film"); seg(20.0, s, s, "ferA"); seg(10.0, s, s, "film")
    seg(4.0, s, s, "buf"); seg(6.38, s, s, "plate"); seg(60.0, s, s, "fer"); seg(6.38, s, s, "plate"); seg(4.0, s, s, "buf")
    seg(4.0, s, s, "buf"); seg(2.37, 4.32, 5.13, "t2"); seg(3.40, 4.60, 8.23, "t1"); seg(8.0, B, A, "wg")
    seg(3.83 + 4.13, 6.45, 10.005, "wg"); seg(4.14 + 5.0, 6.45, 10.005, "air")
    return z


def colmat(name, eps, rgb):
    return ('\nWith Material\n .Reset\n .Name "%s"\n .FrqType "all"\n .Type "Normal"\n .Epsilon "%g"\n .Mu "1"\n'
            ' .Colour "%g", "%g", "%g"\n .Create\nEnd With' % (name, eps, *rgb))


params = json.loads((W / "work" / "quadF_params.json").read_text(encoding="utf-8")) \
    if (W / "work" / "quadF_params.json").exists() else json.loads((W / "work" / "quadT_params.json").read_text(encoding="utf-8"))
CP, RB = params["CP"], params["RB"]

prj_path = W / "work" / (tag + ".cst")
for p in (prj_path, prj_path.with_suffix("")):
    if p.is_dir():
        shutil.rmtree(p, ignore_errors=True)
    elif p.exists():
        p.unlink()
de = ci.DesignEnvironment()
import atexit
atexit.register(lambda: de.close() if de.is_connected() else None)
de.set_quiet_mode(True)
prj = de.new_mws()
prj.save(str(prj_path), allow_overwrite=True)
V = lambda c, t=7200: prj.schematic.execute_vba_code("Sub Main()\n" + c + "\nEnd Sub\n", timeout=t)
H = prj.model3d.add_to_history
H("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
H("materials", colmat("wg", 2.55, (0.55, 0.75, 0.95)) + colmat("t1", 4, (0.4, 0.6, 0.9)) +
  colmat("t2", 9.8, (0.3, 0.45, 0.8)) + colmat("buf", 15, (0.85, 0.85, 0.6)) + colmat("fer", 15, (0.6, 0.15, 0.15)) +
  colmat("ferA", 15, (0.8, 0.45, 0.1)) + colmat("plate", 15, (0.35, 0.6, 0.3)) + colmat("film", 15, (0.3, 0.3, 0.3)) +
  colmat("air", 1, (0.9, 0.95, 1.0)) + colmat("ptfe", 2.1, (0.95, 0.95, 0.85)) + colmat("board", 3.0, (0.2, 0.55, 0.3)) + load_materials())
# решётка: STEP из проекта решётки
arr_step = W / "work" / "array.stp"
if not arr_step.exists():
    d2 = ci.DesignEnvironment()
    d2.set_quiet_mode(True)
    try:
        pa = d2.open_project(r"C:\WORK\viv\work\arr8eA_ffe.cst")
        pa.schematic.execute_vba_code('Sub Main()\n  With STEP\n    .Reset\n    .FileName "%s"\n    .WriteAll\n'
                                      '  End With\nEnd Sub\n' % arr_step, timeout=1800)
    finally:
        d2.close()
H("array", 'With STEP\n.Reset\n.FileName "%s"\n.Id "1"\n.ScaleToUnit "True"\n.ImportAttributes "True"\n.Read\nEnd With'
  % arr_step)
# каналы
gc = Geo("CHANNELS")
for n in range(64):
    ix, iy = n % 8, n // 8
    channel(gc, (ix - 3.5) * D, (iy - 3.5) * D, ZCH)
blocks = gc.vba
for i in range(0, len(blocks), 200):
    H("channels %d" % i, "\n".join(blocks[i:i + 200]))
# квадранты: локальный квадрант 3 (x>0, y>0), остальные - зеркалом; компактная версия
for q, (sx, sy) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
    gq = TGeo("FEED%d" % q, sx * 2 * D, sy * 2 * D, sx, sy, ZQ)
    build_quad3(gq, CP)
    for i in range(0, len(gq.vba), 200):
        H("feed%d %d" % (q, i), "\n".join(gq.vba[i:i + 200]))
# сравнивающее устройство + ЛЗ: полосковая плата под квадрантами, переходы волновод-полосок, разъёмы Σ/Δ
gb = Geo("COMPARATOR")
XIN = 2 * D - 8.55
for sx in (-1, 1):
    for sy in (-1, 1):
        gb.straight(sx * XIN, sy * XIN, ZQ - 10.0, ZQ)                        # переход волновод-полосок
gb.box(-55.0, 55.0, -55.0, 55.0, ZQ - 16.0, ZQ - 10.0, mat="board")
for k, (xx, yy) in enumerate(((-20.0, 0.0), (0.0, 0.0), (20.0, 0.0))):       # Σ, Δaz, Δel
    cyl(gb, xx, yy, ZQ - 30.0, ZQ - 16.0, 2.1, "ptfe")
    cyl(gb, xx, yy, ZQ - 30.0, ZQ - 16.0, 0.65, "PEC")
H("comparator board", "\n".join(gb.vba))
prj.save()
V('  SelectTreeItem("Components")\n  Plot.DrawBox False\n  Plot.SetGradientBackground True\n  Plot.WireFrame False')
for name, view in (("iso", "Perspective"), ("front", "Front"), ("right", "Right")):
    V('  Plot.RestoreView "%s"\n  Plot.ZoomToStructure\n  Plot.Update\n  Plot.ExportImage "%s", 1800, 1300'
      % (view, str(W / "work" / ("%s_%s.png" % (tag, name)))))
prj.save()
de.close()
print("готово", tag, "| глубина от раскрыва до разъёмов Σ/Δ: %.0f мм" % (ZPORT + 30.0 - (ZQ - 30.0)))

# -*- coding: utf-8 -*-
"""Кросс-поляризация ячейки Вивальди (бесконечная решётка, FD) + варианты подавления.

  cellx.py <метка> <theta> <phi> [имя=значение ...]

База - viv_cell2.cst с доведёнными параметрами (cell_ps2/state.json). Дополнительно:
  ns, zs0, ps, tgs - «нарезка» верхней части пластины горизонтальными щелями (как в sliced notch):
     ns щелей высотой tgs с шагом ps начиная с z = zs0 (щель режет пластину по всей ширине ячейки,
     полоски между щелями - плавающие, связаны ёмкостно);
Сохраняет в cellx/<метка>.json комплексные S (порт 1 -> Флоке TE/TM) и активный S11 на сетке частот.
Свой экземпляр CST (тихий режим), чужие не трогаются."""
import json
import shutil
import sys
import time
from pathlib import Path

import cst.interface as ci
import cst.results as cr

W = Path(r"C:\WORK\viv")
SRC = W / "viv_cell2.cst"
OUT = W / "cellx"
OUT.mkdir(exist_ok=True)
BASE = json.loads((W / "cell_ps2" / "state.json").read_text(encoding="utf-8"))["cur"]
SLICE_VBA = '''Dim ns As Integer, zs0 As Double, ps As Double, tgs As Double, d As Double, s As Double, k As Integer
ns = CInt(RestoreDoubleParameter("ns"))
zs0 = RestoreDoubleParameter("zs0")
ps = RestoreDoubleParameter("ps")
tgs = RestoreDoubleParameter("tgs")
d = RestoreDoubleParameter("d")
s = RestoreDoubleParameter("s")
Dim sw As Double
sw = RestoreDoubleParameter("sw")
For k = 0 To ns - 1
  With Brick
    .Reset
    .Name "sl" & k
    .Component "Cut"
    .Material "Vacuum"
    If sw > 0 Then
      .Xrange d / 2 - sw, d / 2
    Else
      .Xrange -d / 2, d / 2
    End If
    .Yrange -s / 2 - 0.1, s / 2 + 0.1
    .Zrange zs0 + k * ps, zs0 + k * ps + tgs
    .Create
  End With
  Solid.Subtract "Metal:Base", "Cut:sl" & k
  If sw > 0 Then
    With Brick
      .Reset
      .Name "sm" & k
      .Component "Cut"
      .Material "Vacuum"
      .Xrange -d / 2, -d / 2 + sw
      .Yrange -s / 2 - 0.1, s / 2 + 0.1
      .Zrange zs0 + k * ps, zs0 + k * ps + tgs
      .Create
    End With
    Solid.Subtract "Metal:Base", "Cut:sm" & k
  End If
Next k'''


def main():
    tag, theta, phi = sys.argv[1], sys.argv[2], sys.argv[3]
    pars = dict(BASE)
    pars.setdefault("sw", "0")
    pars.update((a.split("=", 1) for a in sys.argv[4:]))
    dst = OUT / (tag + ".cst")
    for p in (dst, dst.with_suffix("")):
        if p.is_dir():
            shutil.rmtree(p, ignore_errors=True)
        elif p.exists():
            p.unlink()
    shutil.copy2(SRC, dst)
    shutil.copytree(SRC.with_suffix(""), dst.with_suffix(""), dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns("*.lok", "Temp", "ModelCache", "*.tmp", "Result"))
    de = ci.DesignEnvironment()
    de.set_quiet_mode(True)
    try:
        prj = de.open_project(str(dst))
        V = lambda code, t=900: prj.schematic.execute_vba_code("Sub Main()\n" + code + "\nEnd Sub\n", timeout=t)
        pars.update(theta=theta, phi=phi, f_min="13", f_max="15.5")
        V("\n".join('  StoreParameter "%s", "%s"' % (k, v) for k, v in pars.items()), 1800)
        if int(float(pars.get("ns", 0))) > 0:
            # щели - после объединения пластины с основанием (история: unite -> slices)
            prj.model3d.add_to_history("slices", SLICE_VBA)
        V("  RebuildOnParametricChange False, False", 1800)
        t0 = time.time()
        V("  FDSolver.Start", 7200)
        dt = (time.time() - t0) / 60
        prj.save()
    finally:
        de.close()
    m3 = cr.ProjectFile(str(dst), allow_interactive=True).get_3d()
    res = {}
    for n in m3.get_tree_items():
        if n.startswith("1D Results\\S-Parameters\\"):
            it = m3.get_result_item(n)
            y = [complex(v) for v in it.get_ydata()]
            res[n.split("\\")[-1]] = dict(f=list(it.get_xdata()), re=[v.real for v in y], im=[v.imag for v in y])
    (OUT / (tag + ".json")).write_text(json.dumps(dict(pars=pars, minutes=dt, S=res)), encoding="utf-8")
    print(tag, "готово за %.1f мин:" % dt, ", ".join(res), flush=True)


if __name__ == "__main__":
    main()

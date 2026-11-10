# -*- coding: utf-8 -*-
"""Взаимное влияние двух антенн (полная облегчённая модель v7lib: кабель, балун, вкладыш, рамка, кант):
вторая антенна - копия всех тел со сдвигом d по оси (x - бок о бок в плоскости лап, плоскость E; z - друг над другом,
плоскость H), второй порт на её кабеле. Возбуждается порт 1: S11, S21 (связь), КПД.
python arr2.py <tag> <params.json> <x|z> <d, мм>"""
import json
import shutil
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, r"C:\WORK\viv7kv")
import v7lib as L  # noqa: E402

V, F = L.V, L.F
L.STALL_S = 900.0       # без симметрии подготовка решателя идёт минутами без роста CPU - не снимать раньше 15 мин
sys.stdout.reconfigure(encoding="utf-8")
tag, pj, ax, dist = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
P = dict(F.FBASE)
P.update(json.loads(Path(pj).read_text(encoding="utf-8")))
d = L.ROOT / "runs" / tag
shutil.rmtree(d, ignore_errors=True)
d.mkdir(parents=True)
de = V.start_de()
try:
    prj = de.new_mws()
    path = d / (tag + ".cst")
    prj.save(str(path), allow_overwrite=True)
    F.build_feed(prj, P)
    H = prj.model3d.add_to_history
    vb = lambda c: prj.schematic.execute_vba_code("Sub Main()\n" + c + "\nEnd Sub\n", timeout=600)
    lst = d / "shapes.txt"
    vb('Dim h As Integer, i As Long\nh = FreeFile\nOpen "%s" For Output As #h\nFor i = 0 To Solid.GetNumberOfShapes - 1\n'
       'Print #h, Solid.GetNameOfShapeFromIndex(i)\nNext i\nClose #h' % lst)
    names = [s.strip() for s in lst.read_text(errors="ignore").splitlines() if s.strip()]
    H("component 2", 'Component.New "ant2"')
    vec = (dist, 0, 0) if ax == "x" else (0, 0, dist)
    for i, nm in enumerate(names):
        H("copy %d" % i, 'With Transform\n.Reset\n.Name "%s"\n.Vector "%g", "%g", "%g"\n.UsePickedPoints "False"\n'
          '.InvertPickedPoints "False"\n.MultipleObjects "True"\n.GroupObjects "False"\n.Repetitions "1"\n'
          '.MultipleSelection "False"\n.Destination "ant2"\n.Material ""\n.Transform "Shape", "Translate"\nEnd With'
          % (nm, vec[0], vec[1], vec[2]))
    ro = P["ro"]
    H("port 2", 'With Port\n.Reset\n.PortNumber "2"\n.NumberOfModes "1"\n.AdjustPolarization "False"\n'
      '.PolarizationAngle "0.0"\n.ReferencePlaneDistance "0"\n.Coordinates "Free"\n.Orientation "ymin"\n'
      '.PortOnBound "True"\n.ClipPickedPortToBound "False"\n.Xrange "%g", "%g"\n.Yrange "-Lext", "-Lext"\n'
      '.Zrange "%g", "%g"\n.Create\nEnd With' % (vec[0] - ro, vec[0] + ro, vec[2] - ro, vec[2] + ro))
    if ax == "z":       # друг над другом: симметрия z = 0 нарушена
        H("boundaries 2", 'With Boundary\n.Xsymmetry "none"\n.Ysymmetry "none"\n.Zsymmetry "none"\nEnd With')
    prj.save()
    st, dt = V.solve(prj, d)
    prj.save()
    import cst.results as cr
    m3 = cr.ProjectFile(str(path), allow_interactive=True).get_3d()
    f, s11 = V._item(m3, "1D Results\\S-Parameters\\S1,1")
    f2, s21 = V._item(m3, "1D Results\\S-Parameters\\S2,1")
    prj.close()
finally:
    de.close()
np.savez(d / "res.npz", f=f, s50=s11, s21=s21)
v = (1 + np.abs(s11)) / (1 - np.minimum(np.abs(s11), .999))
sel = (f >= 0.5) & (f <= 5.0)
c = 20 * np.log10(np.maximum(np.abs(s21), 1e-9))
out = dict(tag=tag, axis=ax, d=dist, vswr_max=float(v[sel].max()), s21_max_db=float(c[sel].max()),
           f_s21max=float(f[sel][np.argmax(c[sel])]), t_min=dt / 60, solver=st,
           s21_at={"%g" % x: float(np.interp(x, f, c)) for x in (0.5, 0.7, 1, 1.5, 2, 3, 4, 5)})
(d / "arr2.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print("%s ось %s d=%g мм: КСВН макс %.2f, связь макс %.1f дБ на %.2f ГГц | %s | %.1f мин" % (
    tag, ax, dist, out["vswr_max"], out["s21_max_db"], out["f_s21max"],
    " ".join("%s:%.1f" % (k, val) for k, val in out["s21_at"].items()), dt / 60), flush=True)

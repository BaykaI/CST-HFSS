# -*- coding: utf-8 -*-
"""Финальный прогон рабочей точки (sw3_01) для выдачи: мелкая сетка, ДН на 5 частотах, экспорт STEP/STL, картинки.
  final_run.py  ->  C:\\WORK\\rod143\\final\\ (проект CST, res.npz, metrics.json, img/, export/)"""
import json
import shutil
import struct
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, r"C:\WORK\rod143")
import rodlib as rl

OUT = rl.ROOT / "final"
TAG = "Rod_ABS_14.3GHz"
rl.FF = (13.9, 14.1, 14.3, 14.5, 14.7)
SRC = sys.argv[1] if len(sys.argv) > 1 else "N2_015"
P = json.load(open(rl.ROOT / "runs" / SRC / "metrics.json", encoding="utf-8"))["params"]
P.update(dc=0, merge=1, nwl=25)


def read_stl(fn):
    b = Path(fn).read_bytes()
    if b[:5] == b"solid" and b"facet" in b[:400]:
        v = [list(map(float, l.split()[1:4])) for l in b.decode(errors="ignore").splitlines() if l.strip().startswith("vertex")]
        t = np.array(v).reshape(-1, 3, 3)
    else:
        n = struct.unpack("<I", b[80:84])[0]
        a = np.frombuffer(b[84:84 + n * 50], dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]))
        t = a["v"].reshape(-1, 3, 3).astype(float)
    return t * 1000 if np.abs(t).max() < 1 else t


def write_stl_mm(tri, path, title):
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    with open(path, "wb") as fh:
        fh.write(title.encode("ascii")[:80].ljust(80, b" "))
        fh.write(struct.pack("<I", len(tri)))
        for k in range(len(tri)):
            fh.write(struct.pack("<12fH", *n[k], *tri[k].reshape(-1), 0))


shutil.rmtree(OUT, ignore_errors=True)
(OUT / "img").mkdir(parents=True)
(OUT / "export").mkdir()
de = rl.start_de()
prj = de.new_mws()
path = OUT / (TAG + ".cst")
V = lambda c, t=900: prj.schematic.execute_vba_code("Sub Main()\n" + c + "\nEnd Sub\n", timeout=t)
try:
    prj.save(str(path), allow_overwrite=True)
    full = dict(rl.BASE, **P)
    rl.build(prj, full)
    prj.save()
    st, dt = rl.solve(prj, OUT)
    prj.save()
    print("solver", st, "%.1f мин" % (dt / 60))
    f, s11 = rl.read_s11(path)
    eff, pat = rl.farfield(prj, OUT)
    m = rl.metrics(f, s11, eff, pat)
    # объёмы (проверка макроса), экспорт
    vf = OUT / "vol.txt"
    V('Dim h As Integer\nh = FreeFile\nOpen "%s" For Output As #h\nPrint #h, "rod " & Solid.GetVolume("ant:rod")\n'
      'Print #h, "waveguide " & Solid.GetVolume("ant:waveguide")\nClose #h' % vf)
    m["vol"] = {a.split()[0]: float(a.split()[1].replace(",", ".")) for a in vf.read_text().splitlines()}
    for nm, sel in (("rod", 'SelectTreeItem "Components\\ant\\rod"'), ("waveguide", 'SelectTreeItem "Components\\ant\\waveguide"')):
        V('%s\nWith STEP\n.Reset\n.FileName "%s"\n.WriteSelectedSolids\nEnd With' % (sel, OUT / "export" / (nm + ".stp")))
        V('With STL\n.Reset\n.FileName "%s"\n.Component "ant"\n.Name "%s"\n.ScaleToUnit True\n.Write\nEnd With'
          % (OUT / "export" / (nm + "_raw.stl"), nm))
        tri = read_stl(OUT / "export" / (nm + "_raw.stl"))
        write_stl_mm(tri.astype(np.float32), OUT / "export" / (nm + ".stl"), "STL mm, %s, %s" % (TAG, nm))
        m["stl_" + nm] = [len(tri), [round(float(x), 3) for x in tri.reshape(-1, 3).min(0)], [round(float(x), 3) for x in tri.reshape(-1, 3).max(0)]]
    V('With STEP\n.Reset\n.FileName "%s"\n.WriteAll\nEnd With' % (OUT / "export" / "assembly.stp"))
    # картинки модели и 3D ДН
    for view, nm in (("Perspective", "persp"), ("Left", "side")):
        V(' SelectTreeItem "Components"\n Plot.DrawBox False\n Plot.WireFrame False\n Plot.RestoreView "%s"\n Plot.ZoomToStructure\n'
          ' Plot.Update\n Plot.ExportImage "%s", 1800, 1100' % (view, OUT / "img" / ("model_%s.png" % nm)))
    V('  SelectTreeItem "Farfields\\farfield (f=14.3) [1]"\n  FarfieldPlot.Reset\n  FarfieldPlot.SetPlotMode "realized gain"\n'
      '  FarfieldPlot.PlotType "3d"\n  FarfieldPlot.SetScaleLinear False\n  FarfieldPlot.Plot\n  Plot.RestoreView "Perspective"\n'
      '  Plot.Update\n  Plot.ExportImage "%s", 1400, 1100' % (OUT / "img" / "ff3d_14.3.png"))
    prj.save()
    m.update(solver=st, t_min=dt / 60, params=full)
    np.savez(OUT / "res.npz", f=f, s11=s11, th=rl.TH, ff=np.array(rl.FF), **{"p" + k.replace(".", "_"): np.array(v) for k, v in pat.items()})
    (OUT / "metrics.json").write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in m.items() if k not in ("params",)}, ensure_ascii=False)[:1500])
finally:
    try:
        prj.close()
    except Exception:
        pass
    de.close()

# -*- coding: utf-8 -*-
"""Диагностика резонанса: облегчённая полная модель + мониторы H на заданных частотах, выгрузка |H| в плоскости
над лапой (z = t/2 + 0,5) - карта поверхностного тока. python diag_h.py <tag> <params.json> f1,f2,..."""
import json
import shutil
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, r"C:\WORK\viv7kv")
import v7lib as L  # noqa: E402

V, F = L.V, L.F
sys.stdout.reconfigure(encoding="utf-8")
tag = sys.argv[1]
P = dict(F.FBASE)
P.update(json.loads(Path(sys.argv[2]).read_text(encoding="utf-8")))
fl = [float(x) for x in sys.argv[3].split(",")]
d = L.ROOT / "runs" / tag
shutil.rmtree(d, ignore_errors=True)
d.mkdir(parents=True)
de = V.start_de()
try:
    prj = de.new_mws()
    path = d / (tag + ".cst")
    prj.save(str(path), allow_overwrite=True)
    F.build_feed(prj, P)
    for f in fl:
        prj.model3d.add_to_history("hmon %g" % f, 'With Monitor\n.Reset\n.Name "h-field (f=%g)"\n.Dimension "Volume"\n'
                                   '.Domain "Frequency"\n.FieldType "Hfield"\n.MonitorValue "%g"\n.UseSubvolume "False"\n'
                                   '.Create\nEnd With' % (f, f))
    prj.save()
    st, dt = V.solve(prj, d)
    prj.save()
    print("решатель", st, "%.1f мин" % (dt / 60), flush=True)
    xs = np.arange(-P["xg"] - 20, P["xg"] + 20.01, 3.0)
    ys = np.arange(-120, P["yh"] + 20.01, 3.0)
    zt = P["t"] / 2 + 0.5
    pf = d / "pts.txt"
    pf.write_text("\n".join("%.2f %.2f %.2f" % (x, y, zt) for y in ys for x in xs) + "\n")
    for f in fl:
        of = d / ("H_%g.txt" % f)
        prj.schematic.execute_vba_code(
            'Sub Main()\n  SelectTreeItem "2D/3D Results\\H-Field\\h-field (f=%g) [1]"\n  With ASCIIExport\n    .Reset\n'
            '    .FileName "%s"\n    .SetPointFile "%s"\n    .Execute\n  End With\nEnd Sub\n' % (f, of, pf), timeout=1800)
    prj.close()
finally:
    de.close()

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
Q = dict(P)
Q["Lext"] = 0.0
pr = np.array(V.arm_outline(Q))
fig, axs = plt.subplots(1, len(fl), figsize=(5.2 * len(fl), 6.5))
axs = np.atleast_1d(axs)
for ax, f in zip(axs, fl):
    rows = []
    for ln in (d / ("H_%g.txt" % f)).read_text(errors="ignore").splitlines():
        v = ln.replace(",", ".").split()
        try:
            rows.append([float(q) for q in v])
        except ValueError:
            pass
    a = np.array(rows)
    H = np.sqrt(np.sum(a[:, 3:] ** 2, axis=1))
    Hm = H.reshape(len(ys), len(xs))
    im = ax.imshow(20 * np.log10(Hm / np.nanmax(Hm) + 1e-6), origin="lower", extent=(xs[0], xs[-1], ys[0], ys[-1]),
                   vmin=-30, vmax=0, cmap="inferno")
    for sx in (1, -1):
        ax.plot(sx * pr[:, 0], pr[:, 1], "c-", lw=0.8)
    ax.set_title("|H| над лапой, %g ГГц, дБ" % f)
    ax.set_aspect("equal")
fig.colorbar(im, ax=axs, shrink=0.7)
fig.savefig(d / ("H_map_%s.png" % tag), dpi=100)
print("карта", d / ("H_map_%s.png" % tag))

# -*- coding: utf-8 -*-
"""Ток антенны вдоль оси платы I(x) (амплитуда и фаза) по закону Ампера: контур вокруг сечения платы в поле H.
Модель считается на кластере (одна точка), поле H выгружается ASCII на сетке 1 мм.
  currents.py tag base.json [freqs через запятую]"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, r"C:\WORK\gsm80")
import diplib as gl

tag = sys.argv[1]
P = dict(gl.SLEEVE, **json.load(open(sys.argv[2], encoding="utf-8")))
P = {k: v for k, v in P.items() if isinstance(v, (int, float))}
FR = [float(v) for v in (sys.argv[3] if len(sys.argv) > 3 else "0.92,1.71,1.795,1.88").split(",")]
d = gl.ROOT / "runs" / tag; d.mkdir(parents=True, exist_ok=True)
path = d / (tag + ".cst")
Y = P["Wb"] / 2 + 3; Z = 3.0
if not all((d / ("h_%g.txt" % f)).exists() for f in FR):
    de = gl.start_de(); prj = de.new_mws(); prj.save(str(path), allow_overwrite=True)
    try:
        gl.build_sleeve(prj, P, gl.MESH)
        prj.model3d.add_to_history("h-field monitors", "\n".join(
            'With Monitor\n.Reset\n.Name "h-field (f=%g)"\n.Dimension "Volume"\n.Domain "Frequency"\n.FieldType "Hfield"\n'
            '.MonitorValue "%g"\n.UseSubvolume "False"\n.Create\nEnd With' % (f, f) for f in FR))
        prj.save()
        st, dt = gl.solve_dc(prj, path)
        print(st, "%.1f мин" % (dt / 60), flush=True)
        for f in FR:
            fn = d / ("h_%g.txt" % f)
            prj.schematic.execute_vba_code(
                'Sub Main()\n  SelectTreeItem "2D/3D Results\\H-Field\\h-field (f=%g) [1]"\n  With ASCIIExport\n    .Reset\n'
                '    .FileName "%s"\n    .Mode "FixedWidth"\n    .Step "1"\n    .SetSubvolume "-10", "%g", "%g", "%g", "%g", "%g"\n'
                '    .UseSubvolume "True"\n    .Execute\n  End With\nEnd Sub\n' % (f, fn, P["Lb"] + 10, -Y, Y, -Z, Z), timeout=1200)
        eff, pat, tilt = gl.sleeve_ff(prj, d)
        json.dump(dict(eff=eff, pat=pat, tilt=tilt, el=gl.EL_FF), open(d / "ff.json", "w"), indent=1)
    finally:
        prj.close(); de.close()
out = {}
for f in FR:
    fn = d / ("h_%g.txt" % f)
    a = np.loadtxt(fn, skiprows=2)
    x, y, z = a[:, 0], a[:, 1], a[:, 2]
    H = a[:, 3:9:2] + 1j * a[:, 4:9:2] if a.shape[1] >= 9 else None
    xs = np.unique(np.round(x, 3)); I = []
    for xv in xs:
        m = np.abs(x - xv) < 1e-3
        xm, ym, zm, Hm = x[m], y[m], z[m], H[m]
        def line(sel, coord, comp):
            o = np.argsort(coord[sel]); c = coord[sel][o]; h = Hm[sel][o, comp]
            return np.trapezoid(h, c)
        bot = np.abs(zm + Z) < 1e-3; top = np.abs(zm - Z) < 1e-3; rgt = np.abs(ym - Y) < 1e-3; lft = np.abs(ym + Y) < 1e-3
        I.append(line(bot, ym, 1) + line(rgt, zm, 2) - line(top, ym, 1) - line(lft, zm, 2))
    I = np.array(I)
    k = 2 * np.pi * f / 299.792458                                     # 1/мм
    ok = (xs >= 0) & (xs <= P["Lb"])
    # ДН линейного тока вдоль x (элементарные диполи, множитель cos(el)): наклон G(+20)/G(-20)
    def af(el):
        s = np.sin(np.radians(el))
        return abs(np.trapezoid(I[ok] * np.exp(1j * k * xs[ok] * s), xs[ok])) ** 2 * np.cos(np.radians(el)) ** 2
    out["%g" % f] = dict(x=xs.tolist(), Ire=I.real.tolist(), Iim=I.imag.tolist(), tilt_line=float(10 * np.log10(af(20) / af(-20))))
    print("f=%g: наклон по модели линейного тока %+.2f дБ" % (f, out["%g" % f]["tilt_line"]), flush=True)
json.dump(out, open(d / "current.json", "w"))
print("ok")

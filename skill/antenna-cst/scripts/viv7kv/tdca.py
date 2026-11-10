# -*- coding: utf-8 -*-
"""Проверка пробоя комбинированной антенны (ca2, ввод RG-213) импульсом PPM0731 Vp (по умолчанию 7 кВ):
датчики E в опасных точках, пиковое |E|(t) в кВ/мм. Нормы: воздух у металла <= 3 (<= 4 для суб-нс), ПЭ <= 15.
python tdca.py <tag> <params.json> [Vp]"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, r"C:\WORK\viv7kv")
import v7lib as L  # noqa: E402
import ca  # noqa: E402
import ca2  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
tag = sys.argv[1]
P = dict(ca2.DEF2)
P.update(json.loads(Path(sys.argv[2]).read_text(encoding="utf-8")))
P["coax"] = 1.0
Vp = float(sys.argv[3]) if len(sys.argv) > 3 else 7000.0
ys, hs, ws, zs = ca2.profile(P)
h_at = lambda y: float(np.interp(y, ys, hs))
w_at = lambda y: float(np.interp(y, ys, ws))
y0, g, tp, Lpe = P["y0"], P["g"], P["tp"], float(P.get("Lpe", 30.0))
yc = y0 + 1.03 + 0.5
ye = y0 + Lpe + 1.0
pts = [("вершина_ПЭ_центр", 0.0, yc + 3.0, g / 2), ("вершина_ПЭ_кромка", w_at(yc + 3) / 2 + 0.3, yc + 3.0, h_at(yc + 3)),
       ("вход_кабеля_в_основание_ПЭ", 0.0, yc + 3.62 + 0.3, 0.5),
       ("выход_из_ПЭ_под_электродом", 0.0, ye, h_at(ye) / 2), ("выход_из_ПЭ_кромка", w_at(ye) / 2 + 0.5, ye, h_at(ye)),
       ("тройная_точка_над_ПЭ", 0.0, y0 + Lpe + 0.5, h_at(y0 + Lpe) + tp + 0.4)]
for fr in (0.25, 0.4, 0.6):
    y = y0 + fr * (P["L"] - y0)
    pts.append(("рупор_%.0f%%_центр" % (100 * fr), 0.0, y, h_at(y) / 2))
    pts.append(("рупор_%.0f%%_кромка" % (100 * fr), w_at(y) / 2 + 0.5, y, h_at(y)))
_b2 = ca2.build2


def build_probes(prj, Q):
    _b2(prj, Q)
    H = prj.model3d.add_to_history
    for i, (nm, x, y, z) in enumerate(pts):
        H("eprobe %d" % i, 'With Probe\n.Reset\n.ID %d\n.AutoLabel 1\n.Field "efield"\n.Orientation "all"\n'
          '.Xpos "%g"\n.Ypos "%g"\n.Zpos "%g"\n.Create\nEnd With' % (100 + i, x, y, z))


ca.build = build_probes
ca.run(tag, P)
import cst.results as cr  # noqa: E402
d = L.ROOT / "runs" / tag
m3 = cr.ProjectFile(str(d / (tag + ".cst")), allow_interactive=True).get_3d()
items = m3.get_tree_items()
dt, N = 2.0e-12, 2 ** 16
tt = (np.arange(N) - N // 8) * dt
fr_ = np.fft.rfftfreq(N, dt) / 1e9
vi = L.ppm_pulse(tt, Vp, L.KR, L.KF)
A = np.fft.rfft(vi / np.sqrt(50.0)) * dt
out = {}
print("Пиковое |E| при Vp = %.1f кВ (импульс PPM0731 по паспорту), кВ/мм:" % (Vp / 1e3))
for nm, x, y, z in pts:
    comps = []
    for c in ("X", "Y", "Z"):
        k = [it for it in items if "Probes\\E-Field" in it and "Probe Signals" not in it and
             ("(%g %g %g)" % (x, y, z)).replace(" ", "") in it.replace(" ", "") and "(%s)" % c in it]
        if not k:
            continue
        it = m3.get_result_item(k[0], run_id=max(m3.get_run_ids(k[0])))
        fh = np.array(it.get_xdata())
        Hc = np.array([complex(q) for q in it.get_ydata()])
        Hu = np.interp(fr_, fh, Hc.real, left=0, right=0) + 1j * np.interp(fr_, fh, Hc.imag, left=0, right=0)
        comps.append(np.fft.irfft(Hu * A / dt, n=N))
    E = float(np.sqrt(sum(c ** 2 for c in comps)).max() / 1e6) if comps else float("nan")
    out[nm] = E
    print("  %-30s (%6.1f %6.1f %6.1f)  %5.2f" % (nm, x, y, z, E))
(d / "tdca.json").write_text(json.dumps(dict(Vp=Vp, pts=pts, E=out), ensure_ascii=False, indent=1), encoding="utf-8")

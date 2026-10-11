# -*- coding: utf-8 -*-
"""Переходный расчёт пробоя: модель vivfeed + датчики E-поля (TD) в опасных точках, импульс статьи (3-я производная
гауссианы, sigma 0,147 нс) пиковым напряжением Vp на входе 50 Ом. Пиковое |E|(t) в точках сравнивается со статикой.
python td_probe.py <tag> <json> [Vp, В]"""
import json
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, r"C:\WORK\viv12kv")
import vivlib as V
import vivfeed as F

tag = sys.argv[1]
Pj = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
Vp = float(sys.argv[3]) if len(sys.argv) > 3 else 12000.0
P = dict(F.FBASE)
P.update(Pj)
# точки: (имя, x, y, z) — горло, щель вдоль оси, выход кромок из блока (воздух), конец канта/блока
xs = lambda y: float(V.xs_curve(np.array([y]), P)[0])
pts = [("горло_y5", 0.0, 5.0, 0.0), ("горло_y50", 0.0, 50.0, 0.0), ("щель_y150", 0.0, 150.0, 0.0),
       ("щель_y250", 0.0, 250.0, 0.0), ("щель_y330", 0.0, 330.0, 0.0)]
for yv in (240.0, 280.0, 300.0, 330.0, 380.0, 420.0):
    pts.append(("кромка_y%d" % yv, -(xs(yv) - 0.4), yv, 0.0))        # 0,4 мм от кромки щели в щели (у металла)
pts += [("ES_горячая_точка", -28.0, 301.0, 0.0), ("ES_горячая_точка2", -20.3, 277.0, 1.0)]
if P.get("rsl", 0) > 0:                       # кант: воздух у его поверхности и за его концом
    rs, ysl = P["rsl"], P["ysl"]
    for yv in (280.0, 330.0, 380.0):
        pts.append(("кант_поверх_y%d" % yv, -(xs(yv) - (rs - P["t"] / 2) - 0.5), yv, 0.0))
    for dy in (2.0, 10.0):
        yv = ysl + rs + dy
        pts.append(("за_кантом_+%d" % dy, -(xs(yv) - 0.4), yv, 0.0))
orig = F.build_feed


def build_with_probes(prj, Q):
    orig(prj, Q)
    H = prj.model3d.add_to_history
    for i, (nm, x, y, z) in enumerate(pts):
        H("eprobe %d" % i, 'With Probe\n.Reset\n.ID %d\n.AutoLabel 1\n.Field "efield"\n.Orientation "all"\n'
          '.Xpos "%g"\n.Ypos "%g"\n.Zpos "%g"\n.Create\nEnd With' % (100 + i, x, y, z))


F.build_feed = build_with_probes
F.FBASE = P
de = V.start_de()
try:
    m = F.run_feed(de, {}, tag)
finally:
    de.close()
import cst.results as cr
d = V.ROOT / "runs" / tag
m3 = cr.ProjectFile(str(d / (tag + ".cst")), allow_interactive=True).get_3d()
items = m3.get_tree_items()
SIG = 0.147e-9
dt = 2.5e-12
N = 2 ** 15
t = (np.arange(N) - N // 4) * dt
xg = t / SIG
vi = -(xg ** 3 - 3 * xg) * np.exp(-xg ** 2 / 2)
vi = Vp * vi / np.abs(vi).max()
A = np.fft.rfft(vi / np.sqrt(50.0)) * dt
fr = np.fft.rfftfreq(N, dt) / 1e9
out = []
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
        Hu = np.interp(fr, fh, Hc.real, left=0, right=0) + 1j * np.interp(fr, fh, Hc.imag, left=0, right=0)
        comps.append(np.fft.irfft(Hu * A / dt, n=N))
    if not comps:
        out.append((nm, x, y, z, float("nan")))
        continue
    Et = np.sqrt(sum(c ** 2 for c in comps)) / 1e6           # кВ/мм
    out.append((nm, x, y, z, float(Et.max())))
    print("%-20s (%7.1f %6.1f %4.1f)  пик |E| %.2f кВ/мм при Vp = %.0f кВ" % (nm, x, y, z, Et.max(), Vp / 1e3), flush=True)
(d / "td_probe.json").write_text(json.dumps(dict(Vp=Vp, pts=out), ensure_ascii=False, indent=1), encoding="utf-8")

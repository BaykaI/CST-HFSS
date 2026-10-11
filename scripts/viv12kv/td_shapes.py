# -*- coding: utf-8 -*-
"""Пик |E| в точках датчиков для разных форм импульса 12 кВ по готовым спектрам датчиков (runs/<td_tag>) и
статическим полям (es/<es_tag>, точки те же). Ниже fmin спектр датчика достраивается к статике (H(0) = E_стат/В)."""
import sys
import json
from pathlib import Path
import numpy as np
import cst.results as cr
sys.path.insert(0, r"C:\WORK\viv12kv")
import vivlib as V
import vivfeed as F

td_tag, es_tag, jfile = sys.argv[1], sys.argv[2], sys.argv[3]
P = dict(F.FBASE)
P.update(json.loads(Path(jfile).read_text(encoding="utf-8")))
xs = lambda y: float(V.xs_curve(np.array([y]), P)[0])
pts = [("горло_y5", 0.0, 5.0, 0.0), ("горло_y50", 0.0, 50.0, 0.0), ("щель_y150", 0.0, 150.0, 0.0),
       ("щель_y250", 0.0, 250.0, 0.0), ("щель_y330", 0.0, 330.0, 0.0)]
for yv in (240.0, 280.0, 300.0, 330.0, 380.0, 420.0):
    pts.append(("кромка_y%d" % yv, -(xs(yv) - 0.4), yv, 0.0))
pts += [("ES_горячая_точка", -28.0, 301.0, 0.0), ("ES_горячая_точка2", -20.3, 277.0, 1.0)]
if P.get("rsl", 0) > 0:
    rs, ysl = P["rsl"], P["ysl"]
    for yv in (280.0, 330.0, 380.0):
        pts.append(("кант_поверх_y%d" % yv, -(xs(yv) - (rs - P["t"] / 2) - 0.5), yv, 0.0))
    for dy in (2.0, 10.0):
        yv = ysl + rs + dy
        pts.append(("за_кантом_+%d" % dy, -(xs(yv) - 0.4), yv, 0.0))
# статика в этих точках (В/м на 1 В)
d = V.ROOT / "es" / es_tag
pf, of = d / ("pts_%s.txt" % td_tag), d / ("E_%s.txt" % td_tag)
pf.write_text("\n".join("%.3f %.3f %.3f" % p[1:] for p in pts) + "\n")
if not of.exists():
    de = V.start_de()
    prj = de.open_project(str(d / (es_tag + ".cst")))
    prj.schematic.execute_vba_code('Sub Main()\n  SelectTreeItem "2D/3D Results\\E-Field [Es]"\n  With ASCIIExport\n    .Reset\n'
                                   '    .FileName "%s"\n    .SetPointFile "%s"\n    .Execute\n  End With\nEnd Sub\n' % (of, pf), timeout=600)
    prj.close()
    de.close()
U = json.loads((d / "es_res.json").read_text(encoding="utf-8"))["U"]
rows = []
for l in of.read_text(errors="ignore").splitlines():
    try:
        r = [float(q) for q in l.replace(",", ".").split()]
        if len(r) >= 6:
            rows.append(r)
    except ValueError:
        pass
Es = {nm: np.array(r[3:6]) / U for (nm, *_), r in zip(pts, rows)}       # вектор статики на 1 В (В/м)
m3 = cr.ProjectFile(str(V.ROOT / "runs" / td_tag / (td_tag + ".cst")), allow_interactive=True).get_3d()
items = m3.get_tree_items()
dt, N = 2.5e-12, 2 ** 17
t = (np.arange(N) - N // 8) * dt
fr = np.fft.rfftfreq(N, dt) / 1e9
Vp = 12000.0


def shape(kind):
    if kind == "статья: двуполярный 0,25 нс":
        x = t / 0.147e-9
        v = -(x ** 3 - 3 * x) * np.exp(-x ** 2 / 2)
    elif kind == "однополярный гаусс 0,25 нс":
        v = np.exp(-0.5 * (t / (0.25e-9 / 2.355)) ** 2)
    elif kind == "двойная экспонента 0,1/2,5 нс":
        v = np.where(t > 0, (1 - np.exp(-t / 0.04e-9)) * np.exp(-t / 3.6e-9), 0.0)
    else:                                                     # прямоугольный 1 нс, фронты 0,1 нс
        v = 0.5 * (np.tanh(t / 0.04e-9) - np.tanh((t - 1e-9) / 0.04e-9))
    return Vp * v / np.abs(v).max()


kinds = ["статья: двуполярный 0,25 нс", "однополярный гаусс 0,25 нс", "двойная экспонента 0,1/2,5 нс", "прямоугольный 1 нс"]
res = {k: {} for k in kinds}
for nm, x, y, z in pts:
    H = []
    for c, ci in (("X", 0), ("Y", 1), ("Z", 2)):
        k = [it for it in items if "Probes\\E-Field" in it and "Probe Signals" not in it and
             ("(%g %g %g)" % (x, y, z)).replace(" ", "") in it.replace(" ", "") and "(%s)" % c in it]
        if not k:
            H = None
            break
        it = m3.get_result_item(k[0], run_id=max(m3.get_run_ids(k[0])))
        fh = np.array(it.get_xdata()); Hc = np.array([complex(q) for q in it.get_ydata()])
        # от 0 до fmin: линейно от статики (на 1 √W: E/В * sqrt(50)) к первой точке спектра
        h0 = Es[nm][ci] * np.sqrt(50.0)
        fe = np.concatenate([[0.0], fh]); He = np.concatenate([[h0], Hc])
        H.append(np.interp(fr, fe, He.real, right=0) + 1j * np.interp(fr, fe, He.imag, right=0))
    if H is None:
        continue
    for kd in kinds:
        A = np.fft.rfft(shape(kd) / np.sqrt(50.0)) * dt
        Et = np.sqrt(sum(np.fft.irfft(h * A / dt, n=N) ** 2 for h in H)) / 1e6
        res[kd][nm] = float(Et.max())
print("%-20s" % "точка" + "".join("%14s" % k.split(":")[0][:13] for k in kinds))
for nm, *_ in pts:
    if nm in res[kinds[0]]:
        print("%-20s" % nm + "".join("%14.2f" % res[k][nm] for k in kinds))
print("(кВ/мм при пике 12 кВ на входе 50 Ом; столбцы:", "; ".join(kinds), ")")
(V.ROOT / "runs" / td_tag / "td_shapes.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")

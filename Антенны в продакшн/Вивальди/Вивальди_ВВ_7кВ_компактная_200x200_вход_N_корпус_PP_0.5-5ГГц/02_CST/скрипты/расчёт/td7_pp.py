# -*- coding: utf-8 -*-
"""Проверка пробоя импульсом PPM0731 (паспорт: фронт 120 пс, ПШПВ 350 пс; и рис. 1) амплитудой Vp на входе 50 Ом:
облегчённая полная модель (кабель RG-213, балун, вкладыш ПЭ, без ферритов) + датчики E в опасных точках. Пиковое |E|(t),
кВ/мм. Нормы (отчёт viv12kv): воздух у металла <= 3 кВ/мм (суб-нс <= 4), в ПЭ <= 15, вдоль поверхности ПЭ <= 1,5.
python td7.py <tag> <params.json> [Vp, В] [доп_датчики.json]
Копия td7.py для пакета (C:/WORK/viv7kv/pkg/td7_pp.py): добавлены доп. датчики 4-м аргументом."""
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
Vp = float(sys.argv[3]) if len(sys.argv) > 3 else 7000.0
xs = lambda y: float(V.xs_curve(np.array([max(y, 0.0)]), P)[0])
Lb, Tb, t = P["Lb"], P["Tb"], P["t"]
pts = [("горло_y5_ПЭ", 0.0, 5.0, 0.0), ("горло_y5_у_кромки", -(xs(5) - 0.4), 5.0, 0.0),
       ("узел_ввода_жила", -1.0, -2.0, 0.0), ("узел_ввода_ножка", 2.0, -2.0, 0.0),
       ("выход_из_вкладыша_центр", 0.0, Lb + 1.0, 0.0), ("выход_из_вкладыша_кромка", -(xs(Lb + 1) - 0.4), Lb + 1.0, 0.0),
       ("тройная_точка_кромка_над_листом", -(xs(Lb + 0.5) + 0.5), Lb + 0.5, t / 2 + 0.3),
       ("над_вкладышем_воздух", 0.0, max(Lb / 2, 3.0), Tb + 0.3)]
if float(P.get("rsl", 0)) > 0:          # кант ПЭ на кромке щели до y = ysl
    rs, ys_ = float(P["rsl"]), float(P["ysl"])
    ye_ = ys_ + 1.0
    pts += [("кант_над_листом_воздух", -(xs(Lb + 10) + 1.5), Lb + 10.0, rs + 0.4),
            ("кант_конец_тройная_точка", -(xs(ye_) + 0.5), ye_, t / 2 + 0.3),
            ("за_кантом_кромка_воздух", -(xs(ye_ + 2) - 0.4), ye_ + 2.0, 0.0),
            ("за_кантом_+10_кромка", -(xs(ye_ + 10) - 0.4), ye_ + 10.0, 0.0)]
if float(P.get("ytg", 0)) > Lb + 2:      # язык вкладыша: воздух в щели и тройные точки за его концом
    yt = float(P["ytg"])
    pts += [("за_языком_центр_воздух", 0.0, yt + 1.0, 0.0), ("за_языком_+5_центр", 0.0, yt + 5.0, 0.0),
            ("торец_языка_над_листом", -(xs(yt + 0.5) + 2.0), yt + 0.5, t / 2 + 0.3)]
if "hs" in P:                            # полухомутик: поле в модельной плёнке (U = E * dfm)
    pts += [("U_плёнка_полухомут", -(float(P["ro"]) + float(P.get("dfm", 0.5)) / 2), -P["hl"] - P["wl"] / 2, 0.0)]
if "cdc" in P and "dcy" in P:            # разрыв в боковой стойке: поле в прорези (U = E * dcg)
    pts += [("U_разрыв_рамки", -float(P["xc"]) + float(P["wl"]) / 2, float(P["dcy"]), 0.0)]
elif "cdc" in P:                         # разрыв рамки по постоянному току: поле в прорези (U = E * dcg)
    pts += [("U_разрыв_рамки", -float(P.get("dcx", 30.0)), -P["hl"] - P["wl"] / 2, 0.0)]
    if float(P["cdc"]) <= 0:              # разомкнутая рамка: ПЭ-проставка в прорези - поле у угла конца перекладины
        _x0 = -float(P.get("dcx", 30.0)) - float(P.get("dcg", 3.0)) / 2
        pts += [("разрыв_рамки_ПЭ_угол", _x0 + 0.3, -P["hl"] - P["wl"] + 0.3, t / 2 - 0.3),
                ("разрыв_рамки_ПЭ_торец", _x0 + 0.3, -P["hl"] - P["wl"] / 2, 0.0)]
if "dcf" in P:                           # плёночный конденсатор: поле в модельной плёнке (U = E * dfm), в прорези лопаток
    _xg, _g, _W, _Hp = -float(P.get("dcx", 30.0)), float(P.get("dcg", 3.0)), float(P.get("dcw", 22.0)), float(P.get("dch", 22.0))
    _yb = -P["hl"] - P["wl"]
    pts += [("U_плёнка_центр", _xg - _g / 2 - _W / 2, _yb + _Hp / 2, t / 2 + float(P.get("dfm", 1.0)) / 2),
            ("U_плёнка_у_прорези", _xg - _g / 2 - 1.0, _yb + _Hp / 2, t / 2 + float(P.get("dfm", 1.0)) / 2),
            ("U_прорезь_лопаток", _xg, _yb + _Hp / 2, 0.0)]
for yv in (Lb + 10, 60, 100, 150, 200, 250, 300):
    if yv < P["yh"] - 20 and yv > Lb:
        pts.append(("щель_y%d_центр" % yv, 0.0, float(yv), 0.0))
        pts.append(("щель_y%d_кромка" % yv, -(xs(yv) - 0.4), float(yv), 0.0))
# --- доп. датчики (копия пакета, 10.11.2026): 4-й аргумент - JSON [[имя, x, y, z], ...] ---
if len(sys.argv) > 4:
    pts += [tuple(p) for p in json.loads(Path(sys.argv[4]).read_text(encoding="utf-8"))]
    print("доп. датчики:", pts[-3:], flush=True)
_orig = F.build_feed


def build_with_probes(prj, Q):
    _orig(prj, Q)
    H = prj.model3d.add_to_history
    for i, (nm, x, y, z) in enumerate(pts):
        H("eprobe %d" % i, 'With Probe\n.Reset\n.ID %d\n.AutoLabel 1\n.Field "efield"\n.Orientation "all"\n'
          '.Xpos "%g"\n.Ypos "%g"\n.Zpos "%g"\n.Create\nEnd With' % (100 + i, x, y, z))


F.build_feed = build_with_probes
de = V.start_de()
try:
    F.run_feed(de, P, tag)
finally:
    de.close()
import cst.results as cr  # noqa: E402
d = L.ROOT / "runs" / tag
m3 = cr.ProjectFile(str(d / (tag + ".cst")), allow_interactive=True).get_3d()
items = m3.get_tree_items()
dt, N = 2.0e-12, 2 ** 16
tt = (np.arange(N) - N // 8) * dt
fr = np.fft.rfftfreq(N, dt) / 1e9
out = {}
for pn, (kr, kf) in (("typ", (L.KR, L.KF)), ("fig1", (1.0, 1.0))):
    vi = L.ppm_pulse(tt, Vp, kr, kf)
    A = np.fft.rfft(vi / np.sqrt(50.0)) * dt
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
        Et = np.sqrt(sum(c ** 2 for c in comps)) / 1e6 if comps else np.array([np.nan])
        out.setdefault(nm, {})[pn] = float(np.nanmax(Et))
print("Пиковое |E| при Vp = %.1f кВ, кВ/мм (импульс паспорта типовой / рис. 1):" % (Vp / 1e3))
for nm, x, y, z in pts:
    print("  %-34s (%6.1f %6.1f %4.1f)  %5.2f / %5.2f" % (nm, x, y, z, out[nm]["typ"], out[nm]["fig1"]))
(d / "td7.json").write_text(json.dumps(dict(Vp=Vp, pts=pts, E=out), ensure_ascii=False, indent=1), encoding="utf-8")

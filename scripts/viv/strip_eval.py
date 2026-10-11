# -*- coding: utf-8 -*-
"""Оценка краевого лепестка на полосе из N элементов вдоль X, бесконечной по Y.

  strip_eval.py <метка> kw=.. kh=.. eb=..

Строит полосу (build_arr.py, NY = 1, периодичность по Y), считает порты 1..N/2
(временной решатель, локально), остальные столбцы S - отражением x -> -x.
Активный КСВН при сканировании в E-плоскости (theta = 0, 15, 30; по симметрии
это же для -15, -30 у противоположного края) с Тейлором 30 дБ вдоль X.
Печатает и пишет в strip/<метка>.json: худший по крайним и по остальным."""
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np

W = Path(r"C:\WORK\viv")
PY = r"C:\Program Files\CST Studio Suite 2026\Python\python.exe"
N, D = 8, 11.505
CELL = dict(L="22", R="0.15", g="1.1", s="2.3088", tip="0.4", bw="6.4508", d=str(D), g2="1.2", l2="5.64")
tag = sys.argv[1]
opt = dict(a.split("=", 1) for a in sys.argv[2:])
kw, kh, eb = float(opt.get("kw", 1)), float(opt.get("kh", 1)), float(opt.get("eb", 0))
g = float(CELL["g"])
ebx = kw * (D / 2 - g / 2) + eb          # основание - под всем лепестком плюс вылет eb
OUTD = W / "strip"
OUTD.mkdir(exist_ok=True)
prj = OUTD / (tag + ".cst")


def run(args, t):
    r = subprocess.run([PY, "-u"] + args, capture_output=True, text=True, timeout=t, cwd=str(W))
    if r.returncode != 0:
        raise RuntimeError(r.stderr[-400:])
    return r.stdout


run([str(W / "build_arr.py"), str(N), str(prj)] + ["%s=%s" % kv for kv in CELL.items()] +
    ["edge=1", "ebx=%.4f" % ebx, "eby=0", "NY=1", "kw=%g" % kw, "kh=%g" % kh], 1800)

# расчёт: только порты 1..N/2 (симметрия по x), без дальнего поля
code = r'''
import sys
import cst.interface as ci
de = ci.DesignEnvironment(); de.set_quiet_mode(True)
prj = de.open_project(r"%s")
V = lambda c, t=900: prj.schematic.execute_vba_code("Sub Main()\n" + c + "\nEnd Sub\n", timeout=t)
V('  With MeshSettings\n    .SetMeshType "Hex"\n    .Set "StepsPerWaveNear", "20"\n    .Set "StepsPerWaveFar", "20"\n  End With\n'
  '  On Error Resume Next\n  Monitor.Delete "farfield (f=13.5)"\n  Monitor.Delete "farfield (f=14.25)"\n  Monitor.Delete "farfield (f=15)"\n  On Error GoTo 0\n'
  '  With Solver\n    .StimulationPort "Selected"\n    .ResetExcitationModes\n%s\n  End With')
prj.save()
V("  Dim ok As Boolean\n  ok = Solver.Start", 7200)
prj.save(); de.close()
''' % (prj, "\\n".join('    .ActivateExcitation "portmode", "%d", "1", "True"' % k for k in range(1, N // 2 + 1)))
(OUTD / (tag + "_run.py")).write_text(code, encoding="utf-8")
run([str(OUTD / (tag + "_run.py"))], 7200)

# S-матрица
import cst.results as cr
m3 = cr.ProjectFile(str(prj), allow_interactive=True).get_3d()
names = set(m3.get_tree_items())
nm = lambda i, j: ("1D Results\\S-Parameters\\S%d,%d" % (i, j)) if ("1D Results\\S-Parameters\\S%d,%d" % (i, j)) in names \
    else "1D Results\\S-Parameters\\S%d(1),%d(1)" % (i, j)
f, S = None, None
for j in range(1, N // 2 + 1):
    for i in range(1, N + 1):
        it = m3.get_result_item(nm(i, j))
        y = np.array([complex(v) for v in it.get_ydata()])
        if S is None:
            f = np.array(it.get_xdata())
            S = np.zeros((len(f), N, N), complex)
        S[:, i - 1, j - 1] = y
for n in range(N // 2, N):                 # отражение x -> -x
    for m in range(N):
        S[:, m, n] = S[:, N - 1 - m, N - 1 - n]
np.savez(OUTD / (tag + "_S.npz"), f=f, S=S)

sys.path.insert(0, str(W))
from taylor import taylor
w = np.array(taylor(N, 30, 4))
x = (np.arange(N) - (N - 1) / 2) * D
k0 = 2 * math.pi * 14.25e9 / 299792458.0 * 1e-3
band = (f >= 13.5) & (f <= 15.0)
res = {}
for th in (0, 15, 30):
    a = w * np.exp(-1j * k0 * x * math.sin(math.radians(th)))
    G = np.einsum("fmn,n->fm", S, a) / a[None, :]
    vs = ((1 + abs(G)) / (1 - np.clip(abs(G), 0, .999)))[band].max(axis=0)
    res[th] = [round(float(v), 3) for v in vs]
edge = max(max(v[0], v[-1]) for v in res.values())
inner = max(max(v[1:-1]) for v in res.values())
out = dict(tag=tag, kw=kw, kh=kh, eb=eb, edge=edge, inner=inner, per_theta=res)
(OUTD / (tag + ".json")).write_text(json.dumps(out, indent=1), encoding="utf-8")
print("%s kw=%g kh=%g eb=%g: крайние %.3f, остальные %.3f | 30°: %s"
      % (tag, kw, kh, eb, edge, inner, " ".join("%.2f" % v for v in res[30])), flush=True)

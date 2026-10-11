# -*- coding: utf-8 -*-
"""Diagnostic sweep: which parameter controls the upper resonance?"""
import sys, time, json, math
sys.path.insert(0, r"C:\WORK\antenna_check")
from pathlib import Path
from lib_cst import get_project

OUT = Path(r"C:\WORK\antenna_check\cst_run\sweep"); OUT.mkdir(parents=True, exist_ok=True)
BASE = dict(L_feed=49.0, L_cross=8.0, L_arm=34.0, alpha_arm=35.0,
            L_return=55.0, alpha_return=32.0, L_ground_h=22.0, w_arm=1.25)

CASES = [
    ("base",        {}),
    ("arm40_a45",   dict(L_arm=40, alpha_arm=45)),
    ("arm46_a52",   dict(L_arm=46, alpha_arm=52)),
    ("arm52_a58",   dict(L_arm=52, alpha_arm=58)),
    ("ret48",       dict(L_return=48)),
    ("ret42",       dict(L_return=42)),
    ("feed44",      dict(L_feed=44)),
]

de, prj = get_project()

def vba(code, timeout=7200):
    prj.schematic.execute_vba_code(code, timeout=timeout)

def set_params(over):
    lines = []
    for k, v in {**BASE, **over}.items():
        lines.append('  StoreParameter "%s", "%s"' % (k, repr(float(v))))
    body = "Sub Main()\n" + "\n".join(lines) + '\n  RebuildOnParametricChange "False", "False"\nEnd Sub\n'
    vba(body, timeout=1800)

def export(name):
    fn = OUT / ("%s_S11.txt" % name)
    code = ('Sub Main()\n'
            '  SelectTreeItem("1D Results\S-Parameters\S1,1")\n'
            '  With ASCIIExport\n    .Reset\n    .SetVersion "2010"\n'
            '    .FileName "%s"\n    .Execute\n  End With\nEnd Sub\n') % str(fn)
    vba(code, timeout=900)
    return fn

def metrics(fn):
    d = []
    for line in Path(fn).read_text(errors="replace").splitlines():
        t = line.replace(',', '.').split()
        if len(t) >= 2:
            try: d.append((float(t[0]), float(t[1])))
            except ValueError: pass
    out = {}
    for lo, hi, tag in [(0.824, 0.960, "low"), (1.710, 1.990, "high")]:
        sel = [(f, s) for f, s in d if lo <= f <= hi]
        w = max(sel, key=lambda r: r[1]); b = min(sel, key=lambda r: r[1])
        g = 10 ** (w[1] / 20.0)
        out[tag] = dict(worst_vswr=(1 + g) / (1 - g), min_db=b[1], min_MHz=b[0] * 1000)
    # resonances = local minima below -6 dB over the whole span
    res = []
    for i in range(1, len(d) - 1):
        if d[i][1] < d[i-1][1] and d[i][1] <= d[i+1][1] and d[i][1] < -6:
            res.append((round(d[i][0]*1000, 1), round(d[i][1], 2)))
    out["resonances"] = res
    out["objective"] = max(out["low"]["worst_vswr"], out["high"]["worst_vswr"])
    return out

results = {}
for name, over in CASES:
    t0 = time.time()
    print("=== %s %s" % (name, over), flush=True)
    try:
        set_params(over)
    except Exception as e:
        print("   REBUILD FAILED:", str(e).strip().splitlines()[-1][:160], flush=True)
        results[name] = dict(error="rebuild failed", params=over); continue
    try:
        vba('Sub Main()\n  Dim ok As Boolean\n  ok = FDSolver.Start\nEnd Sub\n', timeout=7200)
    except Exception as e:
        print("   SOLVER FAILED:", str(e).strip().splitlines()[-1][:160], flush=True)
        results[name] = dict(error="solver failed", params=over); continue
    m = metrics(export(name)); m["params"] = over
    results[name] = m
    print("   low %.3f  high %.3f  obj %.3f  res %s  (%.1f min)"
          % (m["low"]["worst_vswr"], m["high"]["worst_vswr"], m["objective"],
             m["resonances"], (time.time()-t0)/60), flush=True)
    (OUT / "sweep_results.json").write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")

print("\nDONE", flush=True)

# -*- coding: utf-8 -*-
"""Feasibility-checked sweep with verified rebuild + clean results per case."""
import sys, time, json, math
sys.path.insert(0, r"C:\WORK\antenna_check")
from pathlib import Path
from lib_cst import get_project

OUT = Path(r"C:\WORK\antenna_check\cst_run\sweep2"); OUT.mkdir(parents=True, exist_ok=True)
FLAG = Path(r"C:\WORK\antenna_check\cst_run\flag.txt")

BASE = dict(L_feed=49.0, L_cross=8.0, L_arm=34.0, alpha_arm=35.0, L_return=55.0,
            alpha_return=32.0, L_ground_h=22.0, w_arm=1.25, W_top=66.0, W_sub=110.0,
            bow=13.0, H_total=80.0, w_gnd=2.0, gap_cpw=0.6, w_feed=1.6, feed_gap=0.5)

def feasible(p):
    """Replicate the macro's own geometry guards before touching CST."""
    H_sub = p["H_total"] - 1.6
    def halfw(z):
        t = max(0.0, min(1.0, z / H_sub))
        return (1-t)*p["W_sub"]/2 + t*p["W_top"]/2 + 4*p["bow"]*t*(1-t)
    x_gnd = p["w_feed"]/2 + p["gap_cpw"] + p["w_gnd"]/2
    z_split = p["feed_gap"] + p["L_feed"]
    ra, rr = math.radians(p["alpha_arm"]), math.radians(p["alpha_return"])
    z_tip = z_split + p["L_arm"]*math.cos(ra)
    x_tip = p["L_cross"] + p["L_arm"]*math.sin(ra)
    z_sh  = p["L_return"]*math.cos(rr)
    x_foot = x_gnd + p["L_ground_h"] + p["L_return"]*math.sin(rr)
    if p["W_top"] > p["W_sub"]:            return "W_top > W_sub"
    if not 5 < p["alpha_arm"] < 85:        return "alpha_arm out of 5..85"
    if not 5 < p["alpha_return"] < 85:     return "alpha_return out of 5..85"
    if z_tip > H_sub:                      return "arm tip above board (z=%.1f > %.1f)" % (z_tip, H_sub)
    if abs(x_tip) > halfw(z_tip):          return "arm tip past edge (x=%.1f > %.1f)" % (x_tip, halfw(z_tip))
    if z_sh > H_sub:                       return "return shoulder above board"
    if abs(x_foot) > halfw(z_sh):          return "return foot past edge (x=%.1f > %.1f)" % (x_foot, halfw(z_sh))
    if z_split - p["w_arm"]/2 <= z_sh + p["w_gnd"]/2:
        return "signal and ground copper touch"
    return None

CASES = [("base", {})]
for a in (45, 60, 75):
    CASES.append(("a%d" % a, dict(alpha_arm=a)))
for lr in (50, 52, 58, 62):
    CASES.append(("ret%d" % lr, dict(L_return=lr)))
for wt, la in ((90, 40), (90, 46), (90, 52), (104, 52), (104, 58)):
    CASES.append(("wtop%d_arm%d" % (wt, la), dict(W_top=wt, L_arm=la)))
for lg in (16, 28):
    CASES.append(("gh%d" % lg, dict(L_ground_h=lg)))

de, prj = get_project()
def vba(code, timeout=7200):
    prj.schematic.execute_vba_code(code, timeout=timeout)

def apply_and_rebuild(p):
    lines = ['  StoreParameter "%s", "%s"' % (k, repr(float(v))) for k, v in p.items()]
    body = ("Sub Main()\n" + "\n".join(lines) + "\n"
            "  On Error Resume Next\n  DeleteResults\n  On Error GoTo 0\n"
            "  Dim ok As Boolean\n"
            '  ok = RebuildOnParametricChange(False, False)\n'
            "  Dim f As Integer\n  f = FreeFile\n"
            '  Open "%s" For Output As #f\n'
            '  Print #f, "rebuild=" & ok\n'
            '  Print #f, "L_arm=" & RestoreDoubleParameter("L_arm")\n'
            '  Print #f, "alpha_arm=" & RestoreDoubleParameter("alpha_arm")\n'
            '  Print #f, "L_return=" & RestoreDoubleParameter("L_return")\n'
            '  Print #f, "W_top=" & RestoreDoubleParameter("W_top")\n'
            '  Print #f, "nshapes=" & Solid.GetNumberOfShapes\n'
            '  On Error Resume Next\n'
            '  Print #f, "signal_vol=" & Solid.GetVolume("Antenna:Signal")\n'
            '  Print #f, "ground_vol=" & Solid.GetVolume("Antenna:Ground")\n'
            '  On Error GoTo 0\n'
            "  Close #f\nEnd Sub\n") % str(FLAG)
    vba(body, timeout=1800)
    return FLAG.read_text(errors="replace")

def export(name):
    fn = OUT / ("%s_S11.txt" % name)
    if fn.exists(): fn.unlink()
    code = ('Sub Main()\n  SelectTreeItem("1D Results\S-Parameters\S1,1")\n'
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
    out = {"points": len(d)}
    if len(d) != 1003:
        out["warning"] = "expected 1003 points, got %d (stale or stacked curves)" % len(d)
    if len(d) < 10:
        out["error"] = "export empty or unreadable (%d points) - result not usable" % len(d)
        return out
    for lo, hi, tag in [(0.824, 0.960, "low"), (1.710, 1.990, "high")]:
        sel = [(f, s) for f, s in d if lo <= f <= hi]
        if not sel:
            out["error"] = "no points inside %s band" % tag
            return out
        w = max(sel, key=lambda r: r[1]); b = min(sel, key=lambda r: r[1])
        g = 10 ** (w[1] / 20.0)
        out[tag] = dict(worst_vswr=round((1+g)/(1-g), 3), min_db=round(b[1], 2), min_MHz=round(b[0]*1000, 1))
    res = [(round(d[i][0]*1000, 1), round(d[i][1], 2)) for i in range(1, len(d)-1)
           if d[i][1] < d[i-1][1] and d[i][1] <= d[i+1][1] and d[i][1] < -6]
    out["resonances"] = res
    out["objective"] = round(max(out["low"]["worst_vswr"], out["high"]["worst_vswr"]), 3)
    return out

def run_series(CASES, OUT):
    print("=== feasibility pre-check ===", flush=True)
    todo = []
    for name, over in CASES:
        p = {**BASE, **over}
        why = feasible(p)
        print("  %-14s %-34s %s" % (name, str(over), "OK" if why is None else "SKIP: " + why), flush=True)
        if why is None: todo.append((name, over, p))
    print("\n%d of %d cases are geometrically valid\n" % (len(todo), len(CASES)), flush=True)

    results = {}
    for name, over, p in todo:
        t0 = time.time()
        print("=== %s %s" % (name, over), flush=True)
        try:
            flag = apply_and_rebuild(p)
        except Exception as e:
            print("   REBUILD ERROR:", str(e).strip().splitlines()[-1][:160], flush=True)
            results[name] = dict(error="rebuild exception", params=over); continue
        if "rebuild=True" not in flag.replace(" ", ""):
            print("   REBUILD REPORTED FAILURE:\n" + flag, flush=True)
            results[name] = dict(error="rebuild returned False", flag=flag, params=over); continue
        try:
            vba('Sub Main()\n  Dim ok As Boolean\n  ok = FDSolver.Start\nEnd Sub\n', timeout=7200)
        except Exception as e:
            print("   SOLVER ERROR:", str(e).strip().splitlines()[-1][:160], flush=True)
            results[name] = dict(error="solver exception", params=over); continue
        m = metrics(export(name)); m["params"] = over; m["flag"] = flag.strip().splitlines()
        results[name] = m
        if "error" in m:
            print("   RESULT UNUSABLE:", m["error"], flush=True)
            (OUT / "sweep2_results.json").write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
            continue
        print("   low %.3f  high %.3f  obj %.3f  res %s  (%.1f min)%s"
              % (m["low"]["worst_vswr"], m["high"]["worst_vswr"], m["objective"],
                 m["resonances"], (time.time()-t0)/60,
                 "  << " + m["warning"] if "warning" in m else ""), flush=True)
        (OUT / "sweep2_results.json").write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    print("\nDONE", flush=True)

if __name__ == '__main__':
    run_series(CASES, OUT)

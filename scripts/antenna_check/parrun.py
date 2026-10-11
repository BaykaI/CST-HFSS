# -*- coding: utf-8 -*-
"""Parallel runner: N CST instances, each with its own project copy.

Fixes applied after review:
  * every case writes the FULL parameter set, so nothing leaks in from the previous run
  * export is guarded: no result in the tree -> case marked unusable, no crash
  * duplicate reference cases allowed, to measure reproducibility across workers
"""
import sys, json, math, shutil, threading, time
sys.path.insert(0, r"C:\WORK\antenna_check")
from pathlib import Path
import cst.interface as ci
import sweep2

SRC = Path(r"C:\WORK\antenna_check\cst_run\A34_W125_rebuild.cst")
lock = threading.Lock()

# every parameter the geometry depends on - always written in full
FULL = dict(W_sub=120.0, W_top=95.0, H_total=95.0, bow=13.0,
            L_return=71.0, alpha_return=42.0, L_ground_h=7.0,
            L_arm=34.0, alpha_arm=35.0, w_arm=4.2, L_cross=8.0,
            gap_cpw=0.9, w_feed=1.6, w_gnd=2.0, feed_gap=0.5,
            L_par=48.0, alpha_par=35.0, w_par=2.5)

def derive(p):
    p = dict(p)
    z = p["L_return"] * math.cos(math.radians(p["alpha_return"]))
    # clearance must account for both copper widths, otherwise wider ground strips
    # trip the macro's "signal and ground copper touch" guard
    need = z + p["w_gnd"] / 2.0 + p["w_arm"] / 2.0 + 1.5
    # L_feed is a FREE parameter when given explicitly; the rule is only a fallback
    if "L_feed" not in p:
        p["L_feed"] = round(max(49.0, need), 1)
    return p

def make_copy(i):
    dst = SRC.parent / ("par%d.cst" % i)
    for pth in (dst, dst.with_suffix("")):
        if pth.is_dir(): shutil.rmtree(pth, ignore_errors=True)
        elif pth.exists(): pth.unlink()
    shutil.copy2(SRC, dst)
    d = SRC.with_suffix("")
    if d.is_dir():
        shutil.copytree(d, dst.with_suffix(""), dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns("*.lok", "Temp", "ModelCache", "*.tmp"))
    return dst

copy_lock = threading.Lock()

def worker(wid, cases, out, results):
    """Startup used to sit outside the try: a failed copy or open killed the thread
    silently and its whole chunk of cases vanished from the results."""
    try:
        with copy_lock:                      # concurrent copies of one source collide
            path = make_copy(wid)
        de = ci.DesignEnvironment()
        prj = de.open_project(str(path))
    except Exception as e:
        with lock:
            print("[w%d] ЗАПУСК НЕ УДАЛСЯ: %s" % (wid, str(e).strip().splitlines()[-1][:140]), flush=True)
            print("[w%d] потеряны варианты: %s" % (wid, ", ".join(n for n, _ in cases)), flush=True)
        for n, o in cases:
            results[n] = dict(error="worker startup failed", params=o)
        return
    for name, over in cases:
        t0 = time.time()
        p = derive({**FULL, **over})
        flag = path.parent / ("flag_w%d.txt" % wid)
        try:
            lines = ['  StoreParameter "%s", "%s"' % (k, repr(float(v))) for k, v in p.items()]
            vba = ("Sub Main()\n" + "\n".join(lines) + "\n"
                   "  On Error Resume Next\n  DeleteResults\n  On Error GoTo 0\n"
                   "  Dim ok As Boolean\n  ok = RebuildOnParametricChange(False, False)\n"
                   "  Dim f As Integer\n  f = FreeFile\n"
                   '  Open "%s" For Output As #f\n  Print #f, "rebuild=" & ok\n  Close #f\n'
                   "End Sub\n") % str(flag)
            prj.schematic.execute_vba_code(vba, timeout=1800)
            if "rebuild=True" not in flag.read_text(errors="replace").replace(" ", ""):
                with lock: print("[w%d] %-14s ПЕРЕСТРОЕНИЕ НЕ УДАЛОСЬ" % (wid, name), flush=True)
                results[name] = dict(error="rebuild failed", params=over); continue
            prj.schematic.execute_vba_code(
                'Sub Main()\n  Dim ok As Boolean\n  ok = FDSolver.Start\nEnd Sub\n', timeout=7200)
            # guard: is there actually a result to export?
            chk = path.parent / ("chk_w%d.txt" % wid)
            prj.schematic.execute_vba_code(
                'Sub Main()\n  Dim f As Integer\n  f = FreeFile\n'
                '  Open "%s" For Output As #f\n'
                '  Print #f, "has=" & ResultTree.DoesTreeItemExist("1D Results\S-Parameters\S1,1")\n'
                '  Close #f\nEnd Sub\n' % str(chk), timeout=600)
            if "True" not in chk.read_text(errors="replace"):
                with lock: print("[w%d] %-14s РЕЗУЛЬТАТА НЕТ (солвер не выдал S11)" % (wid, name), flush=True)
                results[name] = dict(error="no S11 in result tree", params=over); continue
            fn = out / ("%s_S11.txt" % name)
            if fn.exists(): fn.unlink()
            prj.schematic.execute_vba_code(
                'Sub Main()\n  SelectTreeItem("1D Results\S-Parameters\S1,1")\n'
                '  With ASCIIExport\n    .Reset\n    .SetVersion "2010"\n'
                '    .FileName "%s"\n    .Execute\n  End With\nEnd Sub\n' % str(fn), timeout=900)
            m = sweep2.metrics(fn); m["params"] = over; m["full"] = p
            results[name] = m
            with lock:
                if "error" in m:
                    print("[w%d] %-14s НЕПРИГОДНО: %s" % (wid, name, m["error"]), flush=True)
                else:
                    print("[w%d] %-14s low %.3f high %.3f obj %.3f res %s (%.1f мин)"
                          % (wid, name, m["low"]["worst_vswr"], m["high"]["worst_vswr"],
                             m["objective"], [f for f, d in m["resonances"]], (time.time()-t0)/60), flush=True)
        except Exception as e:
            with lock: print("[w%d] %-14s ОШИБКА: %s" % (wid, name, str(e).strip().splitlines()[-1][:110]), flush=True)
            results[name] = dict(error="exception", params=over)
        (out / "results.json").write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    try: de.close()
    except Exception: pass

def close_all():
    """Nothing may hold the source project open while we copy it."""
    for info in list(ci.running_design_environments()):
        try:
            ci.DesignEnvironment.connect(info).close()
        except Exception:
            pass
    time.sleep(4)

def run_parallel(CASES, OUT, nworkers=4):
    OUT.mkdir(parents=True, exist_ok=True)
    close_all()
    todo = []
    for name, over in CASES:
        why = sweep2.feasible(derive({**FULL, **over}))
        if why: print("ПРОПУСК %-14s %s" % (name, why), flush=True)
        else: todo.append((name, over))
    print("%d из %d вариантов допустимы, воркеров: %d\n" % (len(todo), len(CASES), nworkers), flush=True)
    chunks = [todo[i::nworkers] for i in range(nworkers)]
    results = {}
    ts = [threading.Thread(target=worker, args=(i, c, OUT, results)) for i, c in enumerate(chunks) if c]
    t0 = time.time()
    for t in ts: t.start()
    for t in ts: t.join()
    print("\nобщее время %.1f мин на %d вариантов" % ((time.time()-t0)/60, len(todo)), flush=True)
    (OUT / "results.json").write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    return results

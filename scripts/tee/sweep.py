# -*- coding: utf-8 -*-
"""Параллельный перебор для волноводного тройника: 4 экземпляра CST.
Метрика - худший КСВН Н-плеча (S3,3) и Е-плеча (S4,4) в полосе 12-16 ГГц."""
import json
import shutil
import sys
import threading
import time
from pathlib import Path

import cst.interface as ci

SRC = Path(r"C:\WORK\tee\magic_tee.cst")
BAND = (12.0, 16.0)

FULL = dict(s1=2.0, l1=1.0, w1=1.5, h=4.0, t7=1.5, w7=2.0,
            s3=1.0, l2=1.0, w2=1.5, l3=3.0, N_rows=1)

lock = threading.Lock()
copy_lock = threading.Lock()


def load(p):
    d = []
    for line in Path(p).read_text(errors="replace").splitlines():
        t = line.replace(",", ".").split()
        if len(t) >= 2:
            try:
                d.append((float(t[0]), float(t[1])))
            except ValueError:
                pass
    return d


def vswr(s):
    g = 10 ** (s / 20.0)
    return 99.0 if g >= 0.999 else (1 + g) / (1 - g)


def metrics(files):
    out = {}
    for tag, fn in files.items():
        d = load(fn)
        if len(d) < 200:
            return dict(error="выгрузка %s пуста (%d точек)" % (tag, len(d)))
        band = [(f, s) for f, s in d if BAND[0] <= f <= BAND[1]]
        w = max(band, key=lambda r: r[1])
        out[tag] = dict(worst=round(vswr(w[1]), 3), at=round(w[0], 2))
    out["obj"] = round(max(out["H"]["worst"], out["E"]["worst"]), 3)
    return out


def worker(wid, cases, results, out_dir, tagpref):
    try:
        with copy_lock:
            dst = SRC.parent / ("%s%d.cst" % (tagpref, wid))
            for p in (dst, dst.with_suffix("")):
                if p.is_dir():
                    shutil.rmtree(p, ignore_errors=True)
                elif p.exists():
                    p.unlink()
            shutil.copy2(SRC, dst)
            if SRC.with_suffix("").is_dir():
                shutil.copytree(SRC.with_suffix(""), dst.with_suffix(""), dirs_exist_ok=True,
                                ignore=shutil.ignore_patterns("*.lok", "Temp", "ModelCache", "*.tmp"))
        de = ci.DesignEnvironment()
        prj = de.open_project(str(dst))
    except Exception as e:
        with lock:
            print("[w%d] ЗАПУСК НЕ УДАЛСЯ: %s" % (wid, str(e)[:130]), flush=True)
        for n, _ in cases:
            results[n] = dict(error="startup failed")
        return

    for name, over in cases:
        t0 = time.time()
        p = {**FULL, **over}
        try:
            lines = ['  StoreParameter "%s", "%s"' % (k, repr(float(v))) for k, v in p.items()]
            prj.schematic.execute_vba_code(
                "Sub Main()\n" + "\n".join(lines) +
                "\n  On Error Resume Next\n  DeleteResults\n  On Error GoTo 0\n"
                "  RebuildOnParametricChange False, False\nEnd Sub\n", timeout=1800)
            prj.schematic.execute_vba_code(
                'Sub Main()\n  Dim ok As Boolean\n  ok = Solver.Start\nEnd Sub\n', timeout=10800)
            files = {}
            for tag, sp in (("H", "3,3"), ("E", "4,4")):
                fn = out_dir / ("%s_S%s.txt" % (name, sp.replace(",", "_")))
                if fn.exists():
                    fn.unlink()
                prj.schematic.execute_vba_code(
                    'Sub Main()\n  SelectTreeItem("1D Results\\S-Parameters\\S%s")\n'
                    '  Plot1D.PlotView "magnitudedb"\n'
                    '  With ASCIIExport\n    .Reset\n    .SetVersion "2010"\n'
                    '    .FileName "%s"\n    .Execute\n  End With\nEnd Sub\n' % (sp, fn), timeout=900)
                files[tag] = fn
            m = metrics(files)
        except Exception as e:
            m = dict(error=str(e).strip().splitlines()[-1][:120])
        m["params"] = over
        results[name] = m
        with lock:
            if "error" in m:
                print("[w%d] %-18s ОШИБКА: %s" % (wid, name, m["error"]), flush=True)
            else:
                print("[w%d] %-18s H %6.2f (%.1f)  E %6.2f (%.1f)  цель %6.2f  (%.1f мин)"
                      % (wid, name, m["H"]["worst"], m["H"]["at"], m["E"]["worst"], m["E"]["at"],
                         m["obj"], (time.time() - t0) / 60), flush=True)
    try:
        de.close()
    except Exception:
        pass


def run(cases, out_name, tagpref="wk"):
    out_dir = SRC.parent / out_name
    out_dir.mkdir(parents=True, exist_ok=True)
    for f in ci.running_design_environments():
        try:
            ci.DesignEnvironment.connect(f).close()
        except Exception:
            pass
    time.sleep(3)
    results = {}
    chunks = [cases[i::4] for i in range(4)]
    ts = [threading.Thread(target=worker, args=(i, c, results, out_dir, tagpref))
          for i, c in enumerate(chunks) if c]
    t0 = time.time()
    for t in ts:
        t.start()
    for t in ts:
        t.join()
    (out_dir / "results.json").write_text(json.dumps(results, indent=2, ensure_ascii=False),
                                          encoding="utf-8")
    ok = [(n, m) for n, m in results.items() if "obj" in m]
    ok.sort(key=lambda r: r[1]["obj"])
    print("\nлучшие 5 из %d за %.1f мин:" % (len(cases), (time.time() - t0) / 60), flush=True)
    for n, m in ok[:5]:
        print("  %-18s цель %6.2f   H %6.2f   E %6.2f   %s"
              % (n, m["obj"], m["H"]["worst"], m["E"]["worst"], m["params"]), flush=True)
    return results

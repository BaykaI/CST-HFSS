# -*- coding: utf-8 -*-
"""Инструменты для тройника v5: параллельный перебор на 4 своих экземплярах CST.

ВАЖНО: чужие экземпляры CST (открытые пользователем) не закрываются и не
убиваются. Каждый воркер запускает свой DesignEnvironment и закрывает только его.

Метрика: худший КСВН каждого из 4 портов в полосе BAND; цель = максимум из них.
"""
import json
import shutil
import threading
import time
from pathlib import Path

import cst.interface as ci

SRC = Path(r"C:\WORK\tee5\tee5.cst")
BAND = (13.6, 14.4)
BASE = {}                      # полный набор параметров, задаётся из сценария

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


def band_worst(d):
    b = [(f, s) for f, s in d if BAND[0] <= f <= BAND[1]]
    w = max(b, key=lambda r: r[1])
    return round(vswr(w[1]), 3), round(w[0], 2)


def V(prj, code, t=10800):
    prj.schematic.execute_vba_code("Sub Main()\n" + code + "\nEnd Sub\n", timeout=t)


MESH_STEPS = None   # если задано - плотность сетки (шагов на длину волны) после каждой перестройки


def set_params(prj, p):
    V(prj, "\n".join('  StoreParameter "%s", "%s"' % (k, repr(float(v)) if isinstance(v, (int, float)) else v)
                     for k, v in p.items()) +
      "\n  On Error Resume Next\n  DeleteResults\n  On Error GoTo 0\n"
      "  RebuildOnParametricChange False, False", 1800)
    if MESH_STEPS:
        V(prj, '  With MeshSettings\n    .SetMeshType "Hex"\n'
               '    .Set "StepsPerWaveNear", "%d"\n    .Set "StepsPerWaveFar", "%d"\n'
               '  End With\n  Mesh.Update' % (MESH_STEPS, MESH_STEPS), 1800)


SOLVE_TIMEOUT = 1500   # с; зависший расчёт не должен держать раунд часами


def solve_eval(prj, out_dir, name):
    V(prj, "  Dim ok As Boolean\n  ok = Solver.Start", SOLVE_TIMEOUT)
    res = {}
    for k in (1, 2, 3, 4):
        fn = out_dir / ("%s_S%d%d.txt" % (name, k, k))
        if fn.exists():
            fn.unlink()
        V(prj, '  SelectTreeItem("1D Results\\S-Parameters\\S%d,%d")\n'
               '  Plot1D.PlotView "magnitudedb"\n'
               '  With ASCIIExport\n    .Reset\n    .SetVersion "2010"\n'
               '    .FileName "%s"\n    .Execute\n  End With' % (k, k, fn), 900)
        d = load(fn)
        if len(d) < 50:
            return dict(error="пустая выгрузка S%d%d" % (k, k))
        res["p%d" % k] = band_worst(d)
    res["obj"] = max(res["p%d" % k][0] for k in (1, 2, 3, 4))
    return res


def worker(wid, cases, results, out_dir, pref):
    try:
        with copy_lock:
            dst = SRC.parent / ("%s%d.cst" % (pref, wid))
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
        try:
            de.set_quiet_mode(True)      # без модальных окон
        except Exception:
            pass
        prj = de.open_project(str(dst))
    except Exception as e:
        with lock:
            print("[w%d] ЗАПУСК НЕ УДАЛСЯ: %s" % (wid, str(e)[:130]), flush=True)
        for n, _ in cases:
            results[n] = dict(error="startup failed")
        return
    for name, over in cases:
        t0 = time.time()
        try:
            set_params(prj, {**BASE, **over})
            m = solve_eval(prj, out_dir, name)
        except Exception as e:
            m = dict(error=str(e).strip().splitlines()[-1][:120])
        m["params"] = over
        results[name] = m
        with lock:
            if "error" in m:
                print("[w%d] %-22s ОШИБКА: %s" % (wid, name, m["error"]), flush=True)
            else:
                print("[w%d] %-22s 1:%5.3f 2:%5.3f 3:%5.3f 4:%5.3f  цель %5.3f  (%.1f мин)"
                      % (wid, name, m["p1"][0], m["p2"][0], m["p3"][0], m["p4"][0],
                         m["obj"], (time.time() - t0) / 60), flush=True)
    try:
        de.close()
    except Exception:
        pass


def run(cases, out_name, pref="w", nworkers=4):
    out_dir = SRC.parent / out_name
    out_dir.mkdir(parents=True, exist_ok=True)
    results = {}
    chunks = [cases[i::nworkers] for i in range(nworkers)]
    ts = [threading.Thread(target=worker, args=(i, c, results, out_dir, pref))
          for i, c in enumerate(chunks) if c]
    t0 = time.time()
    for t in ts:
        t.start()
    for t in ts:
        t.join()
    (out_dir / "results.json").write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    ok = sorted([(n, m) for n, m in results.items() if "obj" in m], key=lambda r: r[1]["obj"])
    print("\nлучшие 6 из %d за %.1f мин:" % (len(cases), (time.time() - t0) / 60), flush=True)
    for n, m in ok[:6]:
        print("  %-22s цель %5.3f   1:%5.3f 2:%5.3f 3:%5.3f 4:%5.3f   %s"
              % (n, m["obj"], m["p1"][0], m["p2"][0], m["p3"][0], m["p4"][0], m["params"]), flush=True)
    return results

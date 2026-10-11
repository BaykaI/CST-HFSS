# -*- coding: utf-8 -*-
"""Доводка тройника на 14,3 ГГц на кластере CST DC, пакетная версия.

Длинный распределённый перебор CST зависает (фронтенд перестаёт забирать
результаты после ~10-14 заданий), короткий из 4 вариантов проходит чисто.
Поэтому раунд поиска по образцу (ps143) режется на пачки по BATCH вариантов,
пачки отправляются параллельно из NFE своих копий проекта, каждая - отдельным
параметрическим перебором по индексу ci (параметры = Choose(ci, ...)).
Пачка, не уложившаяся в тайм-аут, снимается (только свой экземпляр CST, по pid),
экземпляр поднимается заново, варианты пачки пересчитываются (до 2 повторов).

Состояние поиска - общее с ps143 (ps143/state.json)."""
import math
import queue
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

import cst.interface as ci
import cst.results as cr

sys.path.insert(0, r"C:\WORK\tee5")
import t5
import ps143
from dcps import GEOM, DC, metrics

NFE = 8               # своих фронтендов
BATCH = 1             # один вариант на перебор: при нескольких CST теряет результаты при сборке
NLOC = 4              # плюс локальные решатели на этом ПК (гибрид)
TIMEOUT = 420
ROOT = Path(r"C:\WORK\tee5\dcps2")


class Frontend:
    def __init__(self, wid):
        self.wid = wid
        self.gen = 0
        self.de = self.prj = None
        self.open()

    def V(self, code, t=900):
        return self.prj.schematic.execute_vba_code("Sub Main()\n" + code + "\nEnd Sub\n", timeout=t)

    def open(self):
        self.gen += 1
        self.path = ROOT / ("f%d_%d.cst" % (self.wid, self.gen))
        self.seen = set()
        ROOT.mkdir(exist_ok=True)
        with t5.copy_lock:
            shutil.copy2(t5.SRC, self.path)
            shutil.copytree(t5.SRC.with_suffix(""), self.path.with_suffix(""), dirs_exist_ok=True,
                            ignore=shutil.ignore_patterns("*.lok", "Temp", "ModelCache", "*.tmp", "Result"))
        self.de = ci.DesignEnvironment()
        self.de.set_quiet_mode(True)
        self.prj = self.de.open_project(str(self.path))
        self.V("\n".join('  StoreParameter "%s", "%s"' % kv for kv in t5.BASE.items()) +
               '\n  StoreParameter "ci", "1"\n  RebuildOnParametricChange False, False', 1800)
        self.prj.model3d.add_to_history("distributed computing", DC)
        self.V('  With MeshSettings\n    .SetMeshType "Hex"\n'
               '    .Set "StepsPerWaveNear", "%d"\n    .Set "StepsPerWaveFar", "%d"\n  End With'
               % (t5.MESH_STEPS, t5.MESH_STEPS))
        self.prj.save()

    def kill(self):
        try:
            pid = self.de.pid()
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(pid)], capture_output=True, timeout=60)
        except Exception:
            pass
        time.sleep(3)

    def sweep(self, points):
        n = len(points)
        code = ['  StoreParameter "ci", "1"']
        for g in GEOM:
            code.append('  StoreParameter "%s", "Choose(ci, %s)"'
                        % (g, ", ".join("%.4f" % float(p[g]) for _, p in points)))
        code.append("  RebuildOnParametricChange False, False")
        self.V("\n".join(code), 600)
        self.V('  With ParameterSweep\n    .SetSimulationType "Transient"\n'
               '    .UseDistributedComputing "True"\n'
               '    .DeleteAllSequences\n    .AddSequence "S"\n'
               '    .AddParameter_ArbitraryPoints "S", "ci", "%s"\n  End With'
               % ";".join(str(i + 1) for i in range(n)))
        self.V("  ParameterSweep.Start", TIMEOUT)
        self.prj.save()
        m3 = cr.ProjectFile(str(self.path), allow_interactive=True).get_3d()
        got = {}
        for rid in m3.get_run_ids("1D Results\\S-Parameters\\S2,2", skip_nonparametric=True):
            if rid in self.seen:
                continue
            self.seen.add(rid)
            c = int(round(m3.get_parameter_combination(rid).get("ci", 0)))
            if not 1 <= c <= n:
                continue
            try:          # упавший на узле вариант оставляет неполный набор - пропускаем его
                curves = {}
                for k in (1, 2, 3, 4):
                    it = m3.get_result_item("1D Results\\S-Parameters\\S%d,%d" % (k, k), run_id=rid)
                    curves[k] = (list(it.get_xdata()),
                                 [20 * math.log10(max(abs(complex(v)), 1e-12)) for v in it.get_ydata()])
                got[points[c - 1][0]] = metrics(curves)
            except Exception:
                pass
        return got


jobs = queue.Queue()
done = {}
dlock = threading.Lock()


def fe_worker(wid):
    fe = Frontend(wid)
    while True:
        batch = jobs.get()
        if batch is None:
            break
        t0 = time.time()
        try:
            got = fe.sweep(batch)
            note = ""
        except Exception as e:
            got = {}
            note = " СБОЙ (%s) - перезапуск фронтенда" % str(e).strip().splitlines()[-1][:60]
            fe.kill()
            try:
                fe.open()
            except Exception as e2:
                note += ", не поднялся: %s" % str(e2)[:60]
        with dlock:
            for k, _ in batch:
                done[k] = got.get(k, dict(error="нет результата"))
        print("    [f%d] пачка %d: получено %d за %.1f мин%s"
              % (wid, len(batch), sum(k in got for k, _ in batch), (time.time() - t0) / 60, note),
              flush=True)
        jobs.task_done()
    try:
        fe.prj.save()
        fe.de.close()
    except Exception:
        pass


def local_worker(wid):
    """Локальный решатель на этом ПК, берёт точки из той же очереди, что и фронтенды."""
    dst = t5.SRC.parent / ("pl%d.cst" % wid)
    with t5.copy_lock:
        for p in (dst, dst.with_suffix("")):
            if p.is_dir():
                shutil.rmtree(p, ignore_errors=True)
            elif p.exists():
                p.unlink()
        shutil.copy2(t5.SRC, dst)
        shutil.copytree(t5.SRC.with_suffix(""), dst.with_suffix(""), dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns("*.lok", "Temp", "ModelCache", "*.tmp", "Result"))

    def open_cst():
        d = ci.DesignEnvironment()
        d.set_quiet_mode(True)
        return d, d.open_project(str(dst))

    de, prj = open_cst()
    while True:
        batch = jobs.get()
        if batch is None:
            break
        t0 = time.time()
        got, note = {}, ""
        for key, p in batch:
            try:
                t5.set_params(prj, {**t5.BASE, **p})
                got[key] = t5.solve_eval(prj, ps143.OUT, "L%d" % wid)
            except Exception as e:
                note = " СБОЙ (%s) - перезапуск" % str(e).strip().splitlines()[-1][:60]
                try:
                    subprocess.run(["taskkill", "/F", "/T", "/PID", str(de.pid())],
                                   capture_output=True, timeout=60)
                except Exception:
                    pass
                time.sleep(3)
                try:
                    de, prj = open_cst()
                except Exception:
                    pass
        with dlock:
            for k, _ in batch:
                done[k] = got.get(k, dict(error="нет результата"))
        print("    [L%d] точка: получено %d за %.1f мин%s"
              % (wid, len(got), (time.time() - t0) / 60, note), flush=True)
        jobs.task_done()
    try:
        de.close()
    except Exception:
        pass


def any_worker(i):
    if i < NFE:
        fe_worker(i)
    else:
        local_worker(i - NFE)


def evaluate(points):
    res, todo = {}, list(points)
    for attempt in range(3):
        if not todo:
            break
        with dlock:
            for k, _ in todo:
                done.pop(k, None)
        for i in range(0, len(todo), BATCH):
            jobs.put(todo[i:i + BATCH])
        jobs.join()
        with dlock:
            for k, _ in todo:
                res[k] = done[k]
        todo = [(k, p) for k, p in todo if "obj" not in res[k]]
        if todo:
            print("    без результата %d - повтор" % len(todo), flush=True)
    return res


if __name__ == "__main__":
    ps143.evaluate = evaluate
    ps143.pool_worker = any_worker
    ps143.NWORK = NFE + NLOC
    try:
        ps143.main(int(sys.argv[1]) if len(sys.argv) > 1 else 30)
    finally:
        for _ in range(NFE + NLOC):   # закрыть свои экземпляры CST
            jobs.put(None)
        time.sleep(30)

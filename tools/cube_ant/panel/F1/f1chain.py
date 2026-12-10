# -*- coding: utf-8 -*-
"""Цепочка своих расчётов FD ветки F1: для каждого тега ждать сборки проекта обработчиками (runs/<тег>/metrics.json
с dry), затем частотный решатель через очередь-замок fdq.py (по одному), результат в fdcheck/<тег>_fd.
Время каждого расчёта (ожидание замка, решатель) и K_стU пишутся в журнал journal.log.
  python -B f1chain.py jobs.json            jobs.json: [[тег, [ключи fdcheck.py run ...]], ...]
Остановка после текущего расчёта: файл STOP_chain в папке F1."""
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(r"C:\WORK\cube_ant")
F1 = ROOT / "panel" / "F1"
FD = ROOT / "fdcheck"
PY = r"C:\Program Files\CST Studio Suite 2026\Python\python.exe"
JL = F1 / "journal.log"


def log(s):
    s = time.strftime("%d.%m %H:%M:%S ") + s
    print(s, flush=True)
    with open(JL, "a", encoding="utf-8") as fh:
        fh.write(s + "\n")


def built(tag):
    d = ROOT / "runs" / tag
    if (d / "error.txt").exists():
        return "error"
    if (d / "metrics.json").exists() and (d / (tag + ".cst")).exists():
        return "ok"
    return None


def main():
    jobs = json.load(open(sys.argv[1], encoding="utf-8"))
    for tag, args in jobs:
        out = tag + "_fd"
        for k, a in enumerate(args):
            if a == "--out":
                out = args[k + 1]
        if (F1 / "STOP_chain").exists():
            log("цепочка остановлена файлом STOP_chain")
            break
        if (FD / out / "res.npz").exists():
            log("%s: уже посчитан (%s), пропуск" % (tag, out))
            continue
        t0 = time.time()
        st = None
        while time.time() - t0 < 3600:
            st = built(tag)
            if st:
                break
            time.sleep(10)
        if st != "ok":
            log("%s: проект не собран (%s) за %.1f мин, пропуск" % (tag, st, (time.time() - t0) / 60))
            continue
        tb = time.time()
        cmd = [PY, "-B", str(ROOT / "fdcheck" / "fdq.py"), "run", tag] + (["--out", out] if "--out" not in args else []) \
            + list(args)
        if "--sym" not in args:
            cmd += ["--sym", "1"]
        log("%s: проект собран (ожидание %.1f мин), FD %s" % (tag, (tb - t0) / 60, " ".join(cmd[3:])))
        with open(F1 / ("_fd_%s.txt" % out), "w", encoding="utf-8") as fh:
            rc = subprocess.call(cmd, stdout=fh, stderr=subprocess.STDOUT, cwd=str(F1))
        te = time.time()
        msg = "%s -> %s: код %d, всего %.1f мин" % (tag, out, rc, (te - tb) / 60)
        try:
            m = json.load(open(FD / out / "metrics.json", encoding="utf-8"))
            mm = m["metrics"]
            msg += ", решатель %.1f мин (сетка %.1f), тетраэдров %s, K_стU B8 %.3f, B3 %.3f" % (
                m.get("t_solve_min") or 0, m.get("t_mesh0_min") or 0, (m.get("solver") or "").split("cells=")[-1],
                mm["B8"]["kmax"], mm["B3"]["kmax"])
            lg = m.get("log", {})
            msg += ", проходов %d, развёртка %d точек, память %s ГБ" % (
                len(lg.get("passes", [])), len(lg.get("sweep", [])), lg.get("summary", {}).get("peak_mem_gb"))
        except Exception as e:
            msg += ", нет метрик: %r" % e
        log(msg)


if __name__ == "__main__":
    main()

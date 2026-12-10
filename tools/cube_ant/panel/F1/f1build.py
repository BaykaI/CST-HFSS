# -*- coding: utf-8 -*-
"""Сборка проектов ветки F1 без расчёта (dry) своим экземпляром CST, когда обработчики очереди заняты длинными
расчётами. Тег захватывается файлом claims/<тег> (как это делают обработчики cq.py, атомарно), поэтому обработчик его
уже не возьмёт; уже собранные и захваченные другими теги пропускаются. Свой CST закрывается по своему PID.
  python -B f1build.py jobs_<пачка>.json тег [тег ...]"""
import atexit
import ctypes
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(r"C:\WORK\cube_ant")
F1 = ROOT / "panel" / "F1"
sys.path.insert(0, str(ROOT))
import cubelib as L  # noqa: E402

JL = F1 / "journal.log"


def log(s):
    s = time.strftime("%d.%m %H:%M:%S ") + s
    print(s, flush=True)
    with open(JL, "a", encoding="utf-8") as fh:
        fh.write(s + "\n")


def done(tag):
    d = ROOT / "runs" / tag
    return (d / "metrics.json").exists() or (d / "error.txt").exists()


def claim(tag):
    try:
        fd = os.open(str(ROOT / "claims" / tag), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        os.write(fd, ("F1build %s" % time.strftime("%H:%M:%S")).encode())
        os.close(fd)
        return True
    except FileExistsError:
        return False


def main():
    jobs = dict((t, P) for t, P in json.load(open(F1 / sys.argv[1], encoding="utf-8")))
    tags = sys.argv[2:]
    de = None
    pid = None
    k32 = ctypes.windll.kernel32
    k32.SetPriorityClass(k32.GetCurrentProcess(), 0x00004000)
    try:
        for tag in tags:
            if done(tag):
                log("сборка %s: уже есть" % tag)
                continue
            if not claim(tag):
                log("сборка %s: захвачен обработчиком, пропуск" % tag)
                continue
            if de is None:
                import cst.interface as ci
                de = ci.DesignEnvironment()
                de.set_quiet_mode(True)
                pid = de.pid()
                (F1 / ("_my_cst_pid_build_%d.txt" % os.getpid())).write_text(str(pid))
                atexit.register(lambda: de.close() if de.is_connected() else None)
            t0 = time.time()
            P = dict(jobs[tag])
            P["dry"] = 1
            try:
                m = L.run(de, P, tag, log=lambda *a: None)
                log("сборка %s своим CST (PID %s): %.1f мин, %s" % (tag, pid, (time.time() - t0) / 60, L.line(m)))
            except Exception as e:
                d = ROOT / "runs" / tag
                d.mkdir(parents=True, exist_ok=True)
                (d / "error.txt").write_text(repr(e)[:3000], encoding="utf-8")
                log("сборка %s: ОШИБКА %r" % (tag, e))
    finally:
        if de is not None:
            try:
                de.close()
            except Exception:
                pass
            time.sleep(3)
            out = subprocess.run(["tasklist", "/FI", "PID eq %d" % pid, "/NH"], capture_output=True, text=True,
                                 encoding="cp866", errors="replace").stdout
            if str(pid) in out:
                subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True)
            log("свой CST сборки закрыт (PID %s)" % pid)


if __name__ == "__main__":
    main()

# -*- coding: utf-8 -*-
"""Очередь локального частотного решателя: не больше одного расчёта FD на процессоре одновременно.

  python -B fdq.py run <тег> [ключи fdcheck.py run ...]     ждать замок, затем fdcheck.py run с теми же ключами
  python -B fdq.py free                                     кто держит замок, идёт ли решатель FD

Замок C:\\WORK\\cube_ant\\fd.lock (os.open O_EXCL, внутри PID и время). Перед запуском ждём, пока не будет
процесса Solver_HF_Tet_FD_AMD64 (его мог запустить кто-то без замка). Замок мёртвого процесса снимается.
Потоков по умолчанию 16 (из 32), чтобы не душить обработчики очереди на видеокарте."""
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(r"C:\WORK\cube_ant")
LOCK = ROOT / "fd.lock"
PY = r"C:\Program Files\CST Studio Suite 2026\Python\python.exe"
FDCHECK = ROOT / "fdcheck" / "fdcheck.py"


def alive(pid):
    out = subprocess.run(["tasklist", "/FI", "PID eq %d" % pid, "/NH"], capture_output=True, text=True,
                         encoding="cp866", errors="replace").stdout
    return str(pid) in out


def fd_running():
    out = subprocess.run(["tasklist", "/FI", "IMAGENAME eq Solver_HF_Tet_FD_AMD64.exe", "/NH"], capture_output=True,
                         text=True, encoding="cp866", errors="replace").stdout
    return "Solver_HF_Tet_FD" in out


def take(max_wait=6 * 3600):
    t0 = time.time()
    while True:
        try:
            fd = os.open(str(LOCK), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(fd, ("%d %s" % (os.getpid(), time.strftime("%H:%M:%S"))).encode())
            os.close(fd)
            break
        except FileExistsError:
            try:
                pid = int(LOCK.read_text().split()[0])
                if not alive(pid):
                    LOCK.unlink()
                    continue
            except (ValueError, IndexError, OSError):
                pass
            if time.time() - t0 > max_wait:
                raise TimeoutError("замок FD занят дольше %d с" % max_wait)
            time.sleep(15)
    while fd_running():                     # чужой расчёт без замка
        time.sleep(15)


def give():
    try:
        if LOCK.read_text().split()[0] == str(os.getpid()):
            LOCK.unlink()
    except OSError:
        pass


if __name__ == "__main__":
    if sys.argv[1] == "free":
        print("замок:", LOCK.read_text() if LOCK.exists() else "свободен", "| решатель FD идёт:", fd_running())
        sys.exit(0)
    args = sys.argv[1:]
    if "--threads" not in args:
        args += ["--threads", "16"]
    take()
    try:
        env = dict(os.environ, PYTHONIOENCODING="utf-8")
        rc = subprocess.call([PY, "-B", str(FDCHECK)] + args, env=env)
    finally:
        give()
    sys.exit(rc)

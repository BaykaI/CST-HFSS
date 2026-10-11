# -*- coding: utf-8 -*-
"""Пул постоянных рабочих CST с общей очередью заданий на диске.

  python pool.py worker <wid>        — рабочий: свой экземпляр CST, берёт задания из dip/queue
                                       wid вида dN — кластерный: точка считается на узлах CST DC (перебор из 1 варианта)
  from pool import Pool; Pool(2, ndc=8).run([(tag, P), ...]) -> {tag: result}

Задание = queue/<tag>.job (json с параметрами). Рабочий забирает его переименованием (атомарно),
считает gl.run_design и пишет results/<tag>.json. Результат с тем же тегом повторно не считается.
Сбой на кластере -> задание уходит в queue/<tag>.ljob, его берут только локальные рабочие."""
import importlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, r"C:\WORK\gsm80")
import diplib as gl

Q = gl.ROOT / "queue"; RES = gl.ROOT / "results"; STOP = gl.ROOT / "queue" / "STOP"
PY = r"C:\Program Files\CST Studio Suite 2026\Python\python.exe"
for d in (Q, RES):
    d.mkdir(exist_ok=True)


def claim(job, wid):
    """Захват задания: атомарное создание замка <job>.lock (O_EXCL). Переименование на Windows при одновременном
    доступе отдавало один файл нескольким рабочим. -> (P, lock) или None."""
    lock = job.with_name(job.name + ".lock")
    try:
        fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except OSError:
        return None
    os.write(fd, wid.encode()); os.close(fd)
    P = None
    for _ in range(20):
        try:
            P = json.loads(job.read_text(encoding="utf-8")); break
        except FileNotFoundError:
            break                                      # уже забран и снят другим
        except (OSError, ValueError):
            time.sleep(0.5)                            # файл занят (антивирус) — подождать
    if P is None:
        lock.unlink(missing_ok=True); return None
    for _ in range(20):
        try:
            job.unlink(); break
        except FileNotFoundError:
            break
        except OSError:
            time.sleep(0.5)
    return P, lock


def worker(wid):
    dc = wid.startswith("d")
    log = open(gl.ROOT / ("worker%s.log" % wid), "a", encoding="utf-8")
    say = lambda *a: (log.write(time.strftime("%H:%M:%S ") + " ".join(map(str, a)) + "\n"), log.flush())
    de = gl.start_de(); say("CST pid", de.pid(), "кластер" if dc else "локально")
    mt = os.path.getmtime(gl.__file__)
    while not STOP.exists():
        try:                                           # правка diplib подхватывается без перезапуска рабочих
            if os.path.getmtime(gl.__file__) != mt:
                time.sleep(1); importlib.reload(gl); mt = os.path.getmtime(gl.__file__); say("diplib перезагружен")
        except Exception as e:
            say("diplib не перезагружен:", repr(e)[:200]); mt = os.path.getmtime(gl.__file__)
        got = None
        for pat in (("*.job",) if dc else ("*.ljob", "*.job")):
            for job in sorted(Q.glob(pat)):
                got = claim(job, wid)
                if got:
                    break
            if got:
                break
        if not got:
            time.sleep(2); continue
        P, lock = got; tag = lock.name.rsplit(".", 2)[0]
        t0 = time.time()
        try:
            try:
                m = gl.run_design(de, P, tag, keep=False, dc=dc)
                r = dict(ok=True, vswr1=m["vswr1"], vswr2=m["vswr2"], t=time.time() - t0, w=wid)
            except Exception as e:
                r = dict(ok=False, err=repr(e)[:300])
                if dc:                                 # кластер не справился — отдать локальным, свой CST перезапустить
                    say(tag, "сбой на кластере за %.0f с -> локально:" % (time.time() - t0), r["err"])
                    (Q / (tag + ".ltmp")).write_text(json.dumps(P), encoding="utf-8")
                    os.replace(Q / (tag + ".ltmp"), Q / (tag + ".ljob"))
                    try:
                        subprocess.run(["taskkill", "/F", "/T", "/PID", str(de.pid())], capture_output=True)
                    except Exception:
                        pass
                    de = gl.start_de(); say("CST перезапущен, pid", de.pid())
                    continue
                if not de.is_connected():
                    de = gl.start_de(); say("CST перезапущен, pid", de.pid())
            (RES / (tag + ".json")).write_text(json.dumps(r, ensure_ascii=False), encoding="utf-8")
            say(tag, r)
        except Exception as e:                         # рабочий не должен умирать
            say(tag, "ошибка рабочего:", repr(e)[:300])
        finally:
            lock.unlink(missing_ok=True)
    say("STOP")


class Pool:
    def __init__(self, n=4, ndc=0):
        STOP.unlink(missing_ok=True)
        alive = self.alive()
        self.procs = []
        for w in [str(i) for i in range(n)] + ["d%d" % i for i in range(ndc)]:
            if w not in alive:
                self.procs.append(subprocess.Popen([PY, "-u", __file__, "worker", w], cwd=r"C:\WORK\gsm80",
                                                   stdout=subprocess.DEVNULL, stderr=open(gl.ROOT / ("worker%s.err" % w), "a")))
                time.sleep(6)                          # не поднимать CST одновременно

    @staticmethod
    def alive():
        out = subprocess.run(["powershell", "-NoProfile", "-Command",
                              "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'pool.py.? worker' } | "
                              "ForEach-Object { $_.CommandLine }"], capture_output=True, text=True).stdout
        return {ln.strip().split()[-1] for ln in out.splitlines() if ln.strip()}

    def run(self, designs, timeout=3600):
        todo = []
        for tag, P in designs:
            busy = any((Q / (tag + e)).exists() for e in (".job", ".ljob", ".job.lock", ".ljob.lock"))
            if not (RES / (tag + ".json")).exists() and not busy:   # уже считается/в очереди — не ставить второй раз
                (Q / (tag + ".tmp")).write_text(json.dumps(P), encoding="utf-8")
                os.replace(Q / (tag + ".tmp"), Q / (tag + ".job"))
            todo.append(tag)
        t0 = time.time()
        while time.time() - t0 < timeout:
            if all((RES / (t + ".json")).exists() for t in todo):
                break
            time.sleep(3)
        return {t: json.loads((RES / (t + ".json")).read_text(encoding="utf-8")) if (RES / (t + ".json")).exists()
                else dict(ok=False, err="timeout") for t in todo}


def s11(tag):
    d = np.load(gl.ROOT / "runs" / tag / "s11.npz")
    return d["f"], d["s11"]


import numpy as np  # noqa: E402

if __name__ == "__main__" and sys.argv[1] == "worker":
    worker(sys.argv[2])

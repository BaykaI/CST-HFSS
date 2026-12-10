# -*- coding: utf-8 -*-
"""Цепочка расчётов FD через очередь-замок fdq.py с записью времени и итогов в журнал сводки.
  python -B chain.py тег:имя[:ключи через запятую] ...      например FR_et20:FR_et20_fd  FR_pi:FR_pi_fd:--ff,1
Ждёт проект runs/<тег>/<тег>.cst (сборка может идти параллельно) не дольше 20 мин."""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(r"C:\WORK\cube_ant")
PY = r"C:\Program Files\CST Studio Suite 2026\Python\python.exe"
JL = ROOT / "fdretune" / "журнал.log"


def log(s):
    s = time.strftime("%d.%m %H:%M:%S ") + s
    print(s, flush=True)
    with open(JL, "a", encoding="utf-8") as fh:
        fh.write(s + "\n")


def main():
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    for spec in sys.argv[1:]:
        parts = spec.split(":")
        tag, out = parts[0], parts[1]
        extra = parts[2].split(",") if len(parts) > 2 and parts[2] else []
        prj = ROOT / "runs" / tag / (tag + ".cst")
        t0 = time.time()
        while not ((ROOT / "runs" / tag / "metrics.json").exists() and prj.exists()):
            if time.time() - t0 > 1200:
                log("%s: проект не собран за 20 мин, пропуск" % tag)
                break
            time.sleep(10)
        else:
            args = [PY, "-B", str(ROOT / "fdcheck" / "fdq.py"), "run", tag, "--out", out, "--sym", "1"] + extra
            log("FD %s -> %s %s: в очередь" % (tag, out, " ".join(extra)))
            t1 = time.time()
            rc = subprocess.call(args, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            mp = ROOT / "fdcheck" / out / "metrics.json"
            s = ""
            if mp.exists():
                m = json.load(open(mp, encoding="utf-8"))
                mm = m.get("metrics", {})
                lg = m.get("log", {}).get("summary", {})
                p = m.get("log", {}).get("passes", [])
                s = ("K_стU B8 %.3f, B3 %.3f, K<=1,5 %s / %s, решатель %.1f мин, тетраэдров %s, память %s ГБ" % (
                    mm["B8"]["kmax"], mm["B3"]["kmax"], mm["B8"]["band15"], mm["B3"]["band15"],
                    m.get("t_solve_min", 0) or 0, p[-1].get("cells") if p else "?", lg.get("peak_mem_gb")))
                if m.get("eff"):
                    s += ", КПД изл/полн %s" % ", ".join("%s %.3f/%.3f" % (k, v[0], v[1]) for k, v in m["eff"].items())
                if m.get("ff_err"):
                    s += ", ДН не выгружена: %s" % m["ff_err"][:150]
            log("FD %s -> %s: код %d, всего %.1f мин (с ожиданием замка), %s" % (tag, out, rc, (time.time() - t1) / 60, s))


if __name__ == "__main__":
    main()

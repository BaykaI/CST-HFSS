# -*- coding: utf-8 -*-
"""Перевод расчётов FD полной модели и допусков финалиста в runs (pkg\\fd2runs.py, без копии проекта), чтобы gen_doc
нашёл их по описанию «проверка F1_c2_fd: ...» (допуски) и «F1_c2_fd: ...» (проверка модели).
  python -B conv_tol.py"""
import os
import subprocess
import time
from pathlib import Path

ROOT = Path(r"C:\WORK\cube_ant")
PY = r"C:\Program Files\CST Studio Suite 2026\Python\python.exe"
JL = ROOT / "fdretune" / "журнал.log"
NOM = "F1_c2_fd"
JOBS = [
    ("F1_c2_fd_full", "F1_c2_fd_full", "%s: полная модель без симметрии, критерий dS 0,02" % NOM),
    ("F1_tc_e43_fd", "F1_c2_fd_e43", "проверка %s: eps 4,3" % NOM),
    ("F1_tc_e47_fd", "F1_c2_fd_e47", "проверка %s: eps 4,7" % NOM),
    ("F1_tc_t69_fd", "F1_c2_fd_t69", "проверка %s: платы шляпы и диска 0,69" % NOM),
    ("F1_tc_t84_fd", "F1_c2_fd_t84", "проверка %s: платы шляпы и диска 0,84" % NOM),
    ("F1_tc_et_fd", "F1_c2_fd_et", "проверка %s: подтрав 0,05 по контуру меди" % NOM),
    ("FR_et20_fd", "F1_c2_fd_et20", "проверка %s: подтрав 0,02 по контуру меди" % NOM),
    ("F1_tc_g1p_fd", "F1_c2_fd_g1p", "проверка %s: зазор шляпы +0,2" % NOM),
    ("F1_tc_g1m_fd", "F1_c2_fd_g1m", "проверка %s: зазор шляпы -0,2" % NOM),
    ("F1_tc_g2p_fd", "F1_c2_fd_g2p", "проверка %s: зазор диска +0,2" % NOM),
    ("F1_tc_g2m_fd", "F1_c2_fd_g2m", "проверка %s: зазор диска -0,2" % NOM),
    ("F1_tc_jm_fd", "F1_c2_fd_jm", "проверка %s: кольцо перемычки r_jr -0,03 (ёмкость перемычки -1,4 %%)" % NOM),
    ("F1_tc_jp_fd", "F1_c2_fd_jp", "проверка %s: кольцо перемычки r_jr +0,03 (ёмкость перемычки +1,4 %%)" % NOM),
]


def log(s):
    s = time.strftime("%d.%m %H:%M:%S ") + s
    print(s, flush=True)
    for _ in range(20):
        try:
            with open(JL, "a", encoding="utf-8") as fh:
                fh.write(s + "\n")
            return
        except OSError:
            time.sleep(0.5)


def main():
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    for name, tag, desc in JOBS:
        if (ROOT / "runs" / tag).exists():
            log("перевод %s -> runs\\%s: папка уже есть, пропуск" % (name, tag))
            continue
        r = subprocess.run([PY, "-B", str(ROOT / "pkg" / "fd2runs.py"), name, tag, "--no-project", "--desc", desc],
                           capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
        tail = [x for x in r.stdout.splitlines() if "итог" in x or "K_стU:" in x]
        log("перевод %s -> runs\\%s (%s): код %d; %s" % (name, tag, desc, r.returncode, " | ".join(x.strip() for x in tail)))
        if r.returncode:
            log("  stderr: %s" % r.stderr[-400:].replace("\n", " "))


if __name__ == "__main__":
    main()

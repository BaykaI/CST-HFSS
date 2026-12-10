# -*- coding: utf-8 -*-
"""Перевод расчётов FD ветки FZ в runs (pkg\\fd2runs.py) по мере готовности: ждёт строку «-> <имя>: код 0» цепочки в
журнал_FZ.log, затем переводит с описанием, по которому gen_doc находит допуски сам.
  python -B fz_autoconv.py"""
import sys
import time
from pathlib import Path

sys.path.insert(0, r"C:\WORK\cube_ant\fdretune")
import fz  # noqa: E402

NOM = "FZ_c18_fd"
JOBS = [  # имя FD, тег runs, описание, копировать проект
    ("FZ_c18_full", "FZ_c18_full", "%s: полная модель без симметрии, критерий dS 0,02" % NOM, False),
    ("FZ_c18_tr_fd", "FZ_c18_trim", "вариант платы шляпы под подрезку к %s: кольцо перемычки больше на 0,1 мм по "
                                    "радиусу (окно тоже, зазор 0,3), до подрезки" % NOM, True),
    ("FZ_c18_et_fd", "FZ_c18_fd_et", "проверка %s: подтрав 0,05 по контуру меди" % NOM, False),
    ("FZ_c18_e47_fd", "FZ_c18_fd_e47", "проверка %s: eps 4,7" % NOM, False),
    ("FZ_c18_ga05_fd", "FZ_c18_fd_ga05", "проверка %s: воздух 0,05 мм под прокладкой нижней платы" % NOM, False),
    ("FZ_c18_e43_fd", "FZ_c18_fd_e43", "проверка %s: eps 4,3" % NOM, False),
    ("FZ_c18_t84_fd", "FZ_c18_fd_t84", "проверка %s: платы шляпы и диска 0,84" % NOM, False),
    ("FZ_c18_t69_fd", "FZ_c18_fd_t69", "проверка %s: платы шляпы и диска 0,69" % NOM, False),
    ("FZ_c18_g2p_fd", "FZ_c18_fd_g2p", "проверка %s: зазор диска +0,2" % NOM, False),
]


def done(name):
    try:
        txt = fz.JL.read_text(encoding="utf-8")
    except OSError:
        return None
    for ln in txt.splitlines():
        if ("-> %s: код" % name) in ln:
            return ln
    return None


def main():
    left = list(JOBS)
    t_end = time.time() + 3.5 * 3600
    while left and time.time() < t_end:
        if (fz.OUT / "_fz_stop_conv").exists():
            break
        for job in list(left):
            name, tag, desc, prj = job
            ln = done(name)
            if ln is None:
                continue
            left.remove(job)
            if "код 0" not in ln:
                fz.log("автоперевод %s: расчёт с ошибкой, не переводится" % name)
                continue
            if (fz.ROOT / "runs" / tag / "metrics.json").exists():
                fz.log("автоперевод %s -> runs\\%s: папка уже есть, пропуск" % (name, tag))
                continue
            fz.conv(name, tag, desc, project=prj)
        time.sleep(20)
    fz.log("автоперевод закончен, не переведено: %s" % ", ".join(j[0] for j in left))


if __name__ == "__main__":
    main()

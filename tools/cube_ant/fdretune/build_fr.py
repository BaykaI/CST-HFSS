# -*- coding: utf-8 -*-
"""Проверочные варианты сводки FD у финалиста (размеры F1_c2): подтрав 0,02 и два совместных отклонения для сверки
суперпозиции. Сборка без расчёта (dry) своим экземпляром CST, тег захватывается файлом claims/<тег>, свой CST
закрывается по своему PID. Генератор S1 и cubelib не правятся (словарь P через panel/F1/f1gen.make, подтрав через
устойчивость/etchP.etch_P).
  python -B build_fr.py тег [тег ...]       FR_et20, FR_cdn, FR_cup"""
import atexit
import ctypes
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(r"C:\WORK\cube_ant")
OUT = ROOT / "fdretune"
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "panel" / "F1"))
sys.path.insert(0, str(ROOT / "panel" / "S1"))
sys.path.insert(0, str(ROOT / "устойчивость"))
import cubelib as L  # noqa: E402
import etchP  # noqa: E402
import f1gen as G  # noqa: E402

JL = OUT / "журнал.log"
P_BEST = [23.485, 28.28, 5.367, 1.815, 13.81, 5.052]
VARS = {
    "FR_et20": dict(desc="подтрав 0,02 по всем кромкам", etch=0.02, kw={}),
    "FR_cdn": dict(desc="совместно: ε 4,5, платы шляпы и диска 0,789, зазоры шляпы и диска +0,06", etch=0.0,
                   kw=dict(eps=4.5, t_hb=0.789, t_db=0.789, dg1=0.06, dg2=0.06)),
    "FR_cup": dict(desc="совместно: подтрав 0,0125 и ε 4,3", etch=0.0125, kw=dict(eps=4.3)),
    # плёнка под нижней платой: воздух 0,05 вместо 0,1; полиимид 0,1 (ε 3,4, tgδ 0,004) вместо воздуха - нижняя плата
    # и плёнка одним слоем 0,6 мм с той же ёмкостью на единицу площади (поле в этом слое нормально к плате):
    # ε = 0,6 / (0,5 / 4,4 + 0,1 / 3,4) = 4,194, tgδ = (0,5 / 4,4 * 0,02 + 0,1 / 3,4 * 0,004) / (0,5 / 4,4 + 0,1 / 3,4)
    "FR_ga05": dict(desc="плёнка под нижней платой: воздух 0,05 вместо 0,1", etch=0.0, kw={}, post="ga05"),
    "FR_pi": dict(desc="плёнка под нижней платой: полиимид 0,1 (ε 3,4) вместо воздуха", etch=0.0, kw={}, post="pi"),
    "FR_pirp": dict(desc="полиимид 0,1 под нижней платой, штыри диска на радиусе 14,11 (доводка B3)", etch=0.0,
                    kw={}, post="pi", p=[23.485, 28.28, 5.367, 1.815, 14.11, 5.052]),
}


def post(P, kind):
    if kind == "ga05":
        P["g_air"] = 0.05
    elif kind == "pi":
        d1, e1, t1 = 0.5, 4.4, 0.02
        d2, e2, t2 = 0.1, 3.4, 0.004
        s = d1 / e1 + d2 / e2
        P["g_air"] = 0.0
        P["t_p"] = d1 + d2
        P["eps"] = round((d1 + d2) / s, 4)
        P["tand"] = round((d1 / e1 * t1 + d2 / e2 * t2) / s, 5)
        for it in P["slabs"]:                  # платы шляпы и диска остаются FR4 4,4 / 0,02
            it["eps"], it["tand"] = e1, t1
    return P


def log(s):
    s = time.strftime("%d.%m %H:%M:%S ") + s
    print(s, flush=True)
    with open(JL, "a", encoding="utf-8") as fh:
        fh.write(s + "\n")


def make(tag):
    v = VARS[tag]
    P, kw = G.make(v.get("p", P_BEST), desc="сводка FD, финалист, %s" % v["desc"], **v["kw"])
    if v["etch"]:
        P = etchP.etch_P(P, v["etch"])
    if v.get("post"):
        P = post(P, v["post"])
    P["x_tol"] = tag
    P["dry"] = 1
    return P


def claim(tag):
    try:
        fd = os.open(str(ROOT / "claims" / tag), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        os.write(fd, ("fdretune %s" % time.strftime("%H:%M:%S")).encode())
        os.close(fd)
        return True
    except FileExistsError:
        return False


def main():
    tags = sys.argv[1:]
    k32 = ctypes.windll.kernel32
    k32.SetPriorityClass(k32.GetCurrentProcess(), 0x00004000)
    de, pid = None, None
    try:
        for tag in tags:
            d = ROOT / "runs" / tag
            if (d / "metrics.json").exists():
                log("сборка %s: уже есть" % tag)
                continue
            if not claim(tag):
                log("сборка %s: тег захвачен, пропуск" % tag)
                continue
            P = make(tag)
            (OUT / ("P_%s.json" % tag)).write_text(json.dumps(P, ensure_ascii=False), encoding="utf-8")
            if de is None:
                import cst.interface as ci
                de = ci.DesignEnvironment()
                de.set_quiet_mode(True)
                pid = de.pid()
                (OUT / ("_my_cst_pid_build_%d.txt" % os.getpid())).write_text(str(pid))
                atexit.register(lambda: de.close() if de.is_connected() else None)
            t0 = time.time()
            try:
                m = L.run(de, P, tag, log=lambda *a: None)
                log("сборка %s своим CST (PID %s): %.1f мин, %s" % (tag, pid, (time.time() - t0) / 60, L.line(m)))
            except Exception as e:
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

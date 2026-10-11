# -*- coding: utf-8 -*-
"""Параллельный поиск по образцу (pattern search) для тройника v5.

4 своих постоянных экземпляра CST, очередь заданий. Каждый раунд: из текущей
точки пробуются шаги +-d по каждому параметру; переход в лучшую точку, затем
пробуется комбинированный шаг из лучших улучшений; нет улучшения - шаги вдвое.

Цель: max КСВН по 4 портам в 13,9-14,7 ГГц (центр 14,3) (+ 0,1 * среднее - как разрешение
ничьих). Требование заказчика: цель <= 1,2.

Геометрические ограничения проверяются до расчёта (иначе CST рисует чепуху
или порт попадает на ступеньку)."""
import json
import queue
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

import cst.interface as ci

sys.path.insert(0, r"C:\WORK\tee5")
import t5

OUT = Path(r"C:\WORK\tee5\ps143")
OUT.mkdir(exist_ok=True)
STATE = OUT / "state.json"

# честная постановка: порты вынесены на 10 мм за грани куба (продолжающийся
# волновод 16x8), а геометрия устройства остаётся в кубе 35
CUBE_L = 17.5
# старт - лучший вариант перебора по коэффициентам подобия (f143b);
# модель tee5_final: порты на Lg = 10 мм за гранями куба, xV3 = xV
START = json.loads(Path(r"C:\WORK\tee5\start143.json").read_text(encoding="utf-8"))
t5.SRC = Path(r"C:\WORK\tee5\tee5_final.cst")
t5.BASE = dict(Lg=10, xV3="xV", f_min=13.3, f_max=15.3)
STEP = dict(xV=0.2, yV=0.15, xV2=0.25, zV2=0.5, yV3=0.3, zV3=0.2,
            r1=0.12, h1=0.2, x1=0.25, x2=0.25, z2=0.3, h2=0.4, hs=0.1, ls=0.5)
BOUNDS = dict(xV=(12, 17), yV=(5.5, 8.5), zV=(20, 34.8), xV2=(1.5, 8), zV2=(10, 22),
              yV3=(2, 11), zV3=(7, 12), r1=(0.3, 2.5), h1=(1.0, 7.0),
              x1=(11, 18), x2=(0.8, 7), z2=(3, 12), h2=(8, 19.5), hs=(0.2, 2.5), ls=(1, 6))
MIN_STEP = 0.05
NWORK = 4             # число своих экземпляров CST
GOAL = 1.16           # останов, когда все порты не хуже (запас на сетку и порты)


def feasible(p):
    y0 = (8 - p["yV"]) / 2
    y1 = (8 + p["yV"]) / 2
    if p["zV"] / 2 > CUBE_L - 0.1:
        return "секция упирается в боковые порты"
    if p["xV"] + p["xV2"] + p["ls"] > 8 + CUBE_L - 0.8:
        return "ступенька Н-плеча у порта"
    if y1 + p["yV3"] > 4 + CUBE_L - 1.0:
        return "ступенька Е-плеча у порта"
    if p["h2"] > 4 + CUBE_L - 1.0:
        return "брусок у порта Е-плеча"
    if p["h1"] <= y0 + 0.2:
        return "штырь нулевой высоты"
    if p["x2"] >= p["xV"] - 1:
        return "брусок во всю секцию"
    if p["x1"] + p["r1"] > p["xV"] + p["xV2"]:
        return "штырь за окном"
    for k, (lo, hi) in BOUNDS.items():
        if not lo - 1e-9 <= p[k] <= hi + 1e-9:
            return "%s вне пределов" % k
    return None


def score(m):
    vals = [m["p%d" % k][0] for k in (1, 2, 3, 4)]
    return max(vals) + 0.1 * sum(vals) / 4


# ---------------------------------------------------------------- пул CST
jobs = queue.Queue()
done = {}
dlock = threading.Lock()


def pool_worker(wid):
    dst = t5.SRC.parent / ("pq%d.cst" % wid)
    with t5.copy_lock:
        for p in (dst, dst.with_suffix("")):
            if p.is_dir():
                shutil.rmtree(p, ignore_errors=True)
            elif p.exists():
                p.unlink()
        shutil.copy2(t5.SRC, dst)
        if t5.SRC.with_suffix("").is_dir():
            shutil.copytree(t5.SRC.with_suffix(""), dst.with_suffix(""), dirs_exist_ok=True,
                            ignore=shutil.ignore_patterns("*.lok", "Temp", "ModelCache", "*.tmp"))
    def open_cst():
        d = ci.DesignEnvironment()
        try:
            d.set_quiet_mode(True)     # без модальных окон - они вешали экземпляр
        except Exception:
            pass
        return d, d.open_project(str(dst))

    def kill_cst(d):
        # только СВОЙ экземпляр, по его pid; вместе с дочерним солвером
        try:
            pid = d.pid()
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(pid)],
                           capture_output=True, timeout=60)
        except Exception:
            pass
        time.sleep(3)
        for lk in dst.with_suffix("").glob("*.lok"):
            try:
                lk.unlink()
            except Exception:
                pass

    de, prj = open_cst()
    while True:
        item = jobs.get()
        if item is None:
            break
        key, p = item
        try:
            t5.set_params(prj, {**t5.BASE, **p})
            m = t5.solve_eval(prj, OUT, "w%d" % wid)
        except Exception as e:
            m = dict(error=str(e).strip().splitlines()[-1][:120])
            # экземпляр мог зависнуть или умереть - поднимаем свежий
            kill_cst(de)
            try:
                de, prj = open_cst()
            except Exception as e2:
                m["error"] += " | перезапуск не удался: " + str(e2)[:60]
        with dlock:
            done[key] = m
        jobs.task_done()
    try:
        de.close()
    except Exception:
        pass


def evaluate(points):
    """points: список (ключ, параметры) -> {ключ: метрика}."""
    with dlock:
        for k, _ in points:
            done.pop(k, None)
    for item in points:
        jobs.put(item)
    jobs.join()
    with dlock:
        return {k: done[k] for k, _ in points}


def fmt(m):
    if "error" in m:
        return "ОШИБКА " + m["error"][:60]
    return "1:%.3f 2:%.3f 3:%.3f 4:%.3f" % tuple(m["p%d" % k][0] for k in (1, 2, 3, 4))


def main(max_rounds=30):
    t5.BAND = (13.9, 14.7)
    t5.MESH_STEPS = 20
    threads = [threading.Thread(target=pool_worker, args=(i,), daemon=True) for i in range(NWORK)]
    for t in threads:
        t.start()

    if STATE.exists():
        st = json.loads(STATE.read_text(encoding="utf-8"))
        cur, step, cur_m, rnd = st["cur"], st["step"], st["m"], st["round"]
        print("продолжение с раунда %d, цель %.3f" % (rnd, score(cur_m)), flush=True)
    else:
        cur, step, rnd = dict(START), dict(STEP), 0
        cur_m = evaluate([("start", cur)])["start"]
        print("старт: %s  -> %.3f" % (fmt(cur_m), score(cur_m)), flush=True)

    names = list(STEP.keys())
    while rnd < max_rounds and max(step.values()) > MIN_STEP:
        rnd += 1
        t0 = time.time()
        cands = []
        for n in names:
            for sgn in (+1, -1):
                p = dict(cur)
                p[n] = round(cur[n] + sgn * step[n], 4)
                why = feasible(p)
                if why is None:
                    cands.append(("r%d_%s%s" % (rnd, n, "+" if sgn > 0 else "-"), p, n, sgn))
        res = evaluate([(k, p) for k, p, _, _ in cands])
        ok = [(k, p, n, sg, res[k]) for k, p, n, sg in cands if "obj" in res[k]]
        if len(ok) < len(cands) / 2:
            # больше половины расчётов упало - это сбой, а не отсутствие улучшений;
            # шаги не трогаем, чтобы не «съесть» неисследованные мелкие шаги
            print("раунд %2d: упало %d из %d расчётов - ОСТАНОВ без изменения шагов"
                  % (rnd, len(cands) - len(ok), len(cands)), flush=True)
            break
        base = score(cur_m)
        improv = sorted([c for c in ok if score(c[4]) < base - 1e-4], key=lambda c: score(c[4]))
        line = "раунд %2d (%4.1f мин, %d точек): " % (rnd, (time.time() - t0) / 60, len(cands))
        if improv:
            best = improv[0]
            # комбинированный шаг из всех улучшающих направлений (по одному на параметр)
            comb = dict(cur)
            used = set()
            for k, p, n, sg, m in improv:
                if n not in used:
                    comb[n] = p[n]
                    used.add(n)
            new_p, new_m, how = best[1], best[4], best[0]
            if len(used) > 1 and feasible(comb) is None:
                cm = evaluate([("r%d_comb" % rnd, comb)])["r%d_comb" % rnd]
                if "obj" in cm and score(cm) < score(new_m):
                    new_p, new_m, how = comb, cm, "комбинация %d шагов" % len(used)
            cur, cur_m = dict(new_p), new_m
            # удачным направлениям шаг немного увеличиваем
            for n in used:
                step[n] = min(step[n] * 1.3, STEP[n] * 2)
            print(line + "%s -> %s  цель %.3f" % (how, fmt(cur_m), score(cur_m)), flush=True)
        else:
            for n in names:
                step[n] = step[n] / 2
            print(line + "улучшений нет, шаг /2 (макс %.3f)" % max(step.values()), flush=True)
        STATE.write_text(json.dumps(dict(cur=cur, step=step, m=cur_m, round=rnd),
                                    indent=1, ensure_ascii=False), encoding="utf-8")
        if max(cur_m["p%d" % k][0] for k in (1, 2, 3, 4)) <= GOAL:
            print("ЦЕЛЬ ДОСТИГНУТА: все порты <= %.3f" % GOAL, flush=True)
            break

    for _ in threads:
        jobs.put(None)
    print("итоговая точка:", json.dumps({k: cur[k] for k in names}, ensure_ascii=False), flush=True)
    print("итог:", fmt(cur_m), flush=True)


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 30)

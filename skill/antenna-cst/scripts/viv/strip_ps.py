# -*- coding: utf-8 -*-
"""Поиск формы краевого лепестка на модели полосы (strip_eval.py), цель:
max(худший крайний, худший внутренний) активный КСВН, E-плоскость 0..30°, Тейлор 30 дБ.
Параллельно NP вариантов (отдельные процессы). Состояние - strip/state.json."""
import json
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

W = Path(r"C:\WORK\viv")
PY = r"C:\Program Files\CST Studio Suite 2026\Python\python.exe"
ST = W / "strip" / "state.json"
NP = int(sys.argv[1]) if len(sys.argv) > 1 else 3
START = dict(kw=1.0, kh=1.0, eb=0.0)
STEP = dict(kw=0.4, kh=0.3, eb=3.0)
MINS = dict(kw=0.05, kh=0.04, eb=0.4)
BND = dict(kw=(0.2, 3.5), kh=(0.4, 2.2), eb=(0.0, 15.0))
cnt = [0]


def ev(p):
    cnt[0] += 1
    tag = "s%03d" % cnt[0]
    r = subprocess.run([PY, "-u", str(W / "strip_eval.py"), tag] + ["%s=%.4f" % kv for kv in p.items()],
                       capture_output=True, text=True, cwd=str(W), timeout=3600)
    try:
        js = json.loads((W / "strip" / (tag + ".json")).read_text(encoding="utf-8"))
        return max(js["edge"], js["inner"]), js
    except Exception:
        return None, None


def main():
    if ST.exists():
        s = json.loads(ST.read_text(encoding="utf-8"))
        cur, step, cobj, cnt[0] = s["cur"], s["step"], s["obj"], s["cnt"]
    else:
        cur, step = dict(START), dict(STEP)
        cobj, js = ev(cur)
        print("старт %s: %.3f (крайние %.3f, внутр. %.3f)" % (cur, cobj, js["edge"], js["inner"]), flush=True)
    rnd = 0
    while any(step[k] > MINS[k] for k in step) and rnd < 15:
        rnd += 1
        cands = []
        for k in step:
            for sg in (1, -1):
                p = dict(cur)
                p[k] = round(cur[k] + sg * step[k], 4)
                if BND[k][0] <= p[k] <= BND[k][1]:
                    cands.append((k, p))
        t0 = time.time()
        with ThreadPoolExecutor(NP) as ex:
            res = list(ex.map(lambda c: ev(c[1]), cands))
        ok = sorted([(o, c, js) for (o, js), c in zip(res, cands) if o is not None], key=lambda r: r[0])
        if ok and ok[0][0] < cobj - 1e-3:
            o, (k, p), js = ok[0]
            cur, cobj = p, o
            step[k] = min(step[k] * 1.3, STEP[k] * 2)
            print("раунд %d (%.1f мин): %s -> %.3f (крайние %.3f, внутр. %.3f)"
                  % (rnd, (time.time() - t0) / 60, cur, o, js["edge"], js["inner"]), flush=True)
        else:
            for k in step:
                step[k] /= 2
            print("раунд %d (%.1f мин): улучшений нет, шаги /2" % (rnd, (time.time() - t0) / 60), flush=True)
        ST.write_text(json.dumps(dict(cur=cur, step=step, obj=cobj, cnt=cnt[0]), indent=1), encoding="utf-8")
    print("итог:", cur, cobj, flush=True)


if __name__ == "__main__":
    main()

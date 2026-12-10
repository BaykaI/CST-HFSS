# -*- coding: utf-8 -*-
"""Пачка ветки F1: сборка словарей P, проверка правил, постановка сборки проектов (dry) в q.json и файл заданий FD.
  python -B batch.py имя_пачки тег=p8,r_d,r_i,r_jr,rp3,g2[;ключ=значение...] ... [go] [run]
  go  - поставить сборку в q.json; run - запустить цепочку FD (f1chain.py) в фоне после сборки"""
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, r"C:\WORK\cube_ant")
sys.path.insert(0, r"C:\WORK\cube_ant\panel\F1")
import cubelib as L  # noqa: E402
import f1gen as G1  # noqa: E402

F1 = Path(r"C:\WORK\cube_ant\panel\F1")
PY = r"C:\Program Files\CST Studio Suite 2026\Python\python.exe"


def parse_val(v):
    try:
        return float(v)
    except ValueError:
        return v


def jobs_from_args(args):
    jobs = []
    for a in args:
        if "=" not in a:
            continue
        tag, spec = a.split("=", 1)
        parts = spec.split(";")
        p = [float(x) for x in parts[0].split(",")]
        extra = {}
        for kv in parts[1:]:
            k, v = kv.split("=", 1)
            extra[k] = parse_val(v)
        P, kw = G1.make(p, **extra)
        jobs.append((tag, P, kw, p, extra))
    return jobs


if __name__ == "__main__":
    name = sys.argv[1]
    jobs = jobs_from_args(sys.argv[2:])
    for tag, P, kw, p, extra in jobs:
        Q, mesh, ffl, warn, geo = L.prepare(P)
        print(tag, p, extra, "H", P["_H"], "правила", G1.G.rules(kw), warn)
    js = F1 / ("jobs_%s.json" % name)
    old = json.load(open(js, encoding="utf-8")) if js.exists() else []
    have = {t for t, _ in old}
    old += [[t, P] for t, P, *_ in jobs if t not in have]
    js.write_text(json.dumps(old, ensure_ascii=False), encoding="utf-8")
    if "go" in sys.argv:
        print("в очередь:", L.enqueue("q.json", [[t, P] for t, P, *_ in jobs]))
    fj = F1 / ("fd_%s.json" % name)
    fj.write_text(json.dumps([[t, []] for t, *_ in jobs]), encoding="utf-8")
    if "run" in sys.argv:
        out = open(F1 / ("_chain_%s.txt" % name), "w", encoding="utf-8")
        pr = subprocess.Popen([PY, "-B", str(F1 / "f1chain.py"), str(fj)], stdout=out, stderr=subprocess.STDOUT,
                              cwd=str(F1), creationflags=0x00000008 | 0x00000200)
        (F1 / ("_chain_%s.pid" % name)).write_text(str(pr.pid))
        print("цепочка FD запущена, PID", pr.pid)

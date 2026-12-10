# -*- coding: utf-8 -*-
"""Проверки финалиста ветки S1 по допускам (сетка std, кроме fc):
  fc  - сетка fine, кабель в отверстие (feed = coax, плата управления с FR4);
  e43, e47 - eps всех FR4 4,3 и 4,7;
  t69, t84 - платы шляпы и диска 0,69 и 0,84 (один ламинат; зазоры между платами задаёт кондуктор);
  et  - подтрав 0,05 по всему контуру меди (медь меньше на 0,05, зазоры ёмкостей шире на 0,1);
  g1p, g1m - зазор шляпы над медью земли +-0,2; g2p, g2m - зазор диска над медью шляпы +-0,2.
  python s1tol.py тег_финалиста префикс [go] [only=a,b]"""
import copy
import json
import sys

sys.path.insert(0, r"C:\WORK\cube_ant")
sys.path.insert(0, r"C:\WORK\cube_ant\panel\S1")
import cubelib as L  # noqa: E402
import s1gen as G  # noqa: E402

VARS = [
    ("fc", dict(mesh="fine", feed="coax"), "сетка fine, кабель в отверстие"),
    ("e43", dict(eps=4.3), "eps 4,3"),
    ("e47", dict(eps=4.7), "eps 4,7"),
    ("t69", dict(t_hb=0.69, t_db=0.69), "платы шляпы и диска 0,69"),
    ("t84", dict(t_hb=0.84, t_db=0.84), "платы шляпы и диска 0,84"),
    ("et", dict(etch=0.05), "подтрав 0,05 по контуру меди"),
    ("g1p", dict(dg1=0.2), "зазор шляпы +0,2"),
    ("g1m", dict(dg1=-0.2), "зазор шляпы -0,2"),
    ("g2p", dict(dg2=0.2), "зазор диска +0,2"),
    ("g2m", dict(dg2=-0.2), "зазор диска -0,2"),
    ("jm", dict(r_jr=None), "кольцо перемычки r_jr -0,02 (ёмкость перемычки -1,5 %)"),
    ("jp", dict(r_jr=None), "кольцо перемычки r_jr +0,02 (ёмкость перемычки +1,5 %)"),
]


def jobs_for(tag, prefix, only=None):
    m = L.load(tag)
    g = dict(m["params"]["_geo"])
    g.pop("desc", None)
    out = []
    for suf, ch, d in VARS:
        if only and suf not in only:
            continue
        kw = copy.deepcopy(g)
        kw.update(ch)
        if suf in ("jm", "jp"):
            kw["r_jr"] = round(g["r_jr"] + (-0.02 if suf == "jm" else 0.02), 4)
        kw["desc"] = "S1 проверка %s: %s" % (tag, d)
        P = G.build(**kw)
        for k in ("x_p", "x_names"):
            if k in m["params"]:
                P[k] = m["params"][k]
        out.append(["%s_%s" % (prefix, suf), P])
    return out


if __name__ == "__main__":
    tag, prefix = sys.argv[1], sys.argv[2]
    only = None
    for a in sys.argv[3:]:
        if a.startswith("only="):
            only = a[5:].split(",")
    jobs = jobs_for(tag, prefix, only)
    for t, P in jobs:
        Q, mesh, ffl, warn, geo = L.prepare(P)
        print(t, P["_H"], warn, P["desc"])
    if "go" in sys.argv:
        print(L.enqueue("q.json" if "q" in sys.argv else "qopt.json", jobs))
        fn = r"C:\WORK\cube_ant\panel\S1\jobs_tol_%s.json" % prefix
        old = json.load(open(fn, encoding="utf-8")) if __import__("os").path.exists(fn) else []
        json.dump(old + jobs, open(fn, "w", encoding="utf-8"), ensure_ascii=False)



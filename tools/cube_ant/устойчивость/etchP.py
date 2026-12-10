# -*- coding: utf-8 -*-
"""Подтрав меди по ВСЕМ кромкам для любого готового словаря P (cubelib), независимо от генератора: медь (cu и листы
sheets без cut) меньше на e по контуру, вырезы (cut = 1) больше на e. Так подтрав задаётся одинаково для
двусторонних и односторонних вариантов.
  python etchP.py проверка                  сверка с подтравом генератора односторонних (S1_e2 -> S1_t_et)
  python etchP.py тег новый_тег [e] [go]     построить вариант с подтравом e (0,05) из runs/тег и поставить в qopt.json"""
import copy
import json
import sys

sys.path.insert(0, r"C:\WORK\cube_ant")
import cubelib as L  # noqa: E402

SKIP = ("_H", "_lv", "_geo", "x_p")


def shrink(s, e, grow):
    s = copy.deepcopy(s)
    d = e if grow else -e
    if "circ" in s:
        x, y, r = s["circ"]
        s["circ"] = [x, y, round(r + d, 4)]
    elif "rect" in s:
        x1, x2, y1, y2 = s["rect"]
        s["rect"] = [round(x1 - d, 4), round(x2 + d, 4), round(y1 - d, 4), round(y2 + d, 4)]
    else:
        raise ValueError("неизвестная фигура: %s" % s)
    return s


def etch_P(P, e):
    Q = copy.deepcopy(P)
    Q["cu"] = [shrink(s, e, bool(s.get("cut"))) for s in Q.get("cu") or []]
    Q["sheets"] = [shrink(s, e, bool(s.get("cut"))) for s in Q.get("sheets") or []]
    return Q


def load_P(tag):
    m = json.load(open(r"C:\WORK\cube_ant\runs\%s\metrics.json" % tag, encoding="utf-8"))
    return m["params"]


def check():
    a = etch_P(load_P("S1_e2"), 0.05)
    b = load_P("S1_t_et")
    bad = 0
    for k in ("cu", "sheets"):
        A = sorted(json.dumps(s, sort_keys=True) for s in a.get(k) or [])
        B = sorted(json.dumps(s, sort_keys=True) for s in b.get(k) or [])
        for s in sorted(set(A) ^ set(B)):
            print("отличие", k, "мой" if s in A else "генератор", s)
            bad += 1
    print("отличий:", bad)


if __name__ == "__main__":
    if sys.argv[1] == "проверка":
        check()
    else:
        tag, new = sys.argv[1], sys.argv[2]
        e = float(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[3] != "go" else 0.05
        P = etch_P(load_P(tag), e)
        P["desc"] = "%s: подтрав %s по всем кромкам меди" % (tag, ("%g" % e).replace(".", ","))
        Q, mesh, ffl, warn, geo = L.prepare(P)
        print(new, warn, P["desc"])
        if "go" in sys.argv:
            print(L.enqueue("qopt.json", [[new, P]]))

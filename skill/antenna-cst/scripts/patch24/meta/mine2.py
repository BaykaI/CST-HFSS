# -*- coding: utf-8 -*-
"""Разбор всех посчитанных вариантов по новым (совокупным) критериям пользователя 24.11 12:20:
  «у широкополосной де факто полоса сузилась, у направленной уехал КЭ в другую полосу,
   у поляризационной убило полосу. Все нужно лечить».
  mine2.py [bw2|dir2|lp2|all] [N]  - таблица лучших по режиму (msobj.evaluate) с ключевыми числами."""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, r"C:\WORK\patch24\meta")
import msobj  # noqa: E402

ROOT = Path(r"C:\WORK\patch24\meta\runs")


def mesh_name(m):
    n = (m.get("mesh") or {}).get("nwl", 20)
    return {20: "груб", 34: "мелк", 50: "св.мелк"}.get(n, str(n))


def struct(P):
    s = "N%s a%s p%s g%s c%s cc%s" % (P.get("Nm"), P.get("am"), P.get("pm"), P.get("gm"), P.get("cm", 0), P.get("ccut", 0))
    if P.get("amy") and P.get("amy") != P.get("am"):
        s += " ay%s" % P.get("amy")
    if P.get("low"):
        L = P["low"]
        s += " | low N%s a%s p%s g%s c%s cc%s" % (L.get("Nm"), L.get("am"), L.get("pm"), L.get("gm"), L.get("cm", 0), L.get("ccut", 0))
    return s


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    N = int(sys.argv[2]) if len(sys.argv) > 2 else 15
    rows = []
    for d in sorted(ROOT.iterdir()):
        if not (d / "data.npz").exists() or not (d / "metrics.json").exists():
            continue
        try:
            dd = msobj.load(d.name)
        except Exception as e:  # noqa: BLE001
            print("пропуск", d.name, e)
            continue
        r = dict(tag=d.name, mesh=mesh_name(dd["m"]), st=struct(dd["m"].get("params", {})))
        for md in ("bw2", "dir2", "lp2"):
            try:
                J, s = msobj.evaluate(md, dd)
            except Exception as e:  # noqa: BLE001
                J, s = 99.0, {"err": str(e)}
            r[md] = (J, s)
        rows.append(r)
    modes = ("bw2", "dir2", "lp2") if mode == "all" else (mode,)
    for md in modes:
        print("\n==== режим %s, лучшие %d из %d" % (md, N, len(rows)))
        for r in sorted(rows, key=lambda q: q[md][0])[:N]:
            J, s = r[md]
            keys = [k for k in s if k not in ("J",)]
            txt = " ".join("%s=%s" % (k, ("%.3f" % s[k]) if isinstance(s[k], float) else s[k]) for k in keys)
            print("%7.3f %-22s %-7s %s\n        %s" % (J, r["tag"], r["mesh"], txt, r["st"]))


if __name__ == "__main__":
    main()

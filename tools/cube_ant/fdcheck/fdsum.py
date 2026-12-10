# -*- coding: utf-8 -*-
"""Сводка расчётов FD: сетка, проходы адаптации, время, память, K_стU на частотах адаптации и в полосах.
  python -B fdsum.py [имя ...]    (по умолчанию все папки fdcheck/*_fd*)"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fdcheck as fc  # noqa: E402

FREQS = [0.88, 0.92, 0.96, 1.71, 1.795, 1.88]


def comma(v, nd=2):
    return ("%.*f" % (nd, v)).replace(".", ",")


def one(name):
    d = fc.FD / name
    m = json.load(open(d / "metrics.json", encoding="utf-8"))
    z = np.load(d / "res.npz")
    f, k = z["f"], z["K"]
    lg = m["log"]
    ps = lg["passes"]
    npass = max([p.get("pass_", 0) for p in ps] or [0])
    last = [p for p in ps if p.get("pass_") == npass]
    cells = max([p.get("cells", 0) or 0 for p in ps] or [0])
    dof = max([p.get("dof", 0) or 0 for p in ps] or [0])
    # dS по частотам: последние два значения
    dsl = {}
    for p in ps:
        if p.get("dS") is not None:
            dsl.setdefault(round(p["f"], 3), []).append(p["dS"])
    ds_tail = {fq: v[-2:] for fq, v in dsl.items()}
    kf = {fq: float(np.interp(fq, f, k)) for fq in FREQS}
    mm = m["metrics"]
    return dict(name=name, sym=m.get("sym"), dS=m.get("dS"), checks=m.get("checks"), cpw=m.get("cpw"),
                bc=m.get("bc", "Default"), passes=npass, cells=cells, dof=dof, t=m.get("t_solve_min"),
                mem=lg["summary"].get("peak_mem_gb"), samples=lg["summary"].get("sweep_samples"), kf=kf,
                ds_tail=ds_tail, B8=mm["B8"], B3=mm["B3"], last_pass_freqs=[p["f"] for p in last])


def main():
    names = sys.argv[1:] or sorted(p.name for p in fc.FD.iterdir()
                                   if p.is_dir() and "_fd" in p.name and (p / "metrics.json").exists())
    rows = []
    for nm in names:
        try:
            rows.append(one(nm))
        except Exception as e:
            print(nm, "нет данных:", e)
    print("| Расчёт | Симметрия | dS x проходов | Ячеек на волну | Граница | Проходов | Тетраэдров | Степеней свободы | "
          "Время, мин | Память, ГБ | Точек развёртки |")
    print("|---|---|---|---|---|---|---|---|---|---|---|")
    for r in rows:
        print("| %s | %s | %s x %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
            r["name"], "1/4" if r["sym"] else "полная", comma(r["dS"], 3), r["checks"], r["cpw"],
            "PML" if r["bc"] == "PML" else "SIBC", r["passes"], r["cells"], r["dof"],
            comma(r["t"], 1) if r["t"] else "-", comma(r["mem"], 1) if r["mem"] else "-", r["samples"]))
    print()
    print("| Расчёт | " + " | ".join("K %s" % comma(x, 3).rstrip("0") for x in FREQS) +
          " | B8 наиб. | B3 наиб. | мин. B8 |")
    print("|---|" + "---|" * (len(FREQS) + 3))
    for r in rows:
        mins = ", ".join("%d (%s)" % (round(a * 1000), comma(b)) for a, b in r["B8"]["mins"]) or "нет"
        print("| %s | " % r["name"] + " | ".join(comma(r["kf"][x]) for x in FREQS) +
              " | %s | %s | %s |" % (comma(r["B8"]["kmax"]), comma(r["B3"]["kmax"]), mins))
    print()
    for r in rows:
        print(r["name"], "последние dS:", {k: [round(x, 4) for x in v] for k, v in r["ds_tail"].items()})


if __name__ == "__main__":
    main()

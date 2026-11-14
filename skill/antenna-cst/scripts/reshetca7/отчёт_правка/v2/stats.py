# -*- coding: utf-8 -*-
"""Статистика отчёта без ступенчато-конусного элемента (pp_*_G). Запуск из C:\WORK\reshetca7."""
import glob, json, os, sys
import numpy as np
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, "."); sys.path.insert(0, "paper")
import wide_rule as WR
IT = "итог"
J = lambda n: json.load(open(os.path.join(IT, n), encoding="utf-8"))
SUM_ALL = J("сводка.json"); SB = J("strict_broadside.json")
for tag, SUM in (("ВСЕ", SUM_ALL), ("БЕЗ G", [r for r in SUM_ALL if not r["pp"].endswith("_G")])):
    print("=====", tag, len(SUM))
    mn = lambda r: min(r["сектор_E"], r["сектор_H"])
    wide0 = lambda r: SB[r["pp"]].get("W") or 0.0
    els = sorted({r["излучатель"] for r in SUM})
    for d in (7.2, 8.0, 9.0):
        print(" шаг", d, {e[:6]: round(float(np.mean([mn(r) for r in SUM if r["шаг"] == d and r["излучатель"] == e])), 1) for e in els if any(r["шаг"] == d and r["излучатель"] == e for r in SUM)})
    good = [e for e in ("конусный", "ступенчато-конусный", "укороченный") if e in els]
    dd = [r["сектор_D"] - mn(r) for r in SUM if r["шаг"] == 7.2 and r["излучатель"] in good and not r["расстановка"].startswith("крест")]
    print(" диагональ дальше на", min(dd), max(dd), "макс сектор_D", max(r["сектор_D"] for r in SUM))
    row = lambda lay, d, e: next((r for r in SUM if r["расстановка"] == lay and r["шаг"] == d and r["излучатель"] == e), None)
    for a, b in (("5×5 без углов", "5×5"), ("6×6 без углов", "6×6")):
        print(" ", a, "минус", b, {e[:6]: mn(row(a, 7.2, e)) - mn(row(b, 7.2, e)) for e in els})
    print(" КНД крест28-крест20", round(float(np.mean([row("крест 28", 7.2, e)["КНД"] - row("крест 20", 7.2, e)["КНД"] for e in els])), 2),
          "крест28 секторы", {e[:6]: mn(row("крест 28", 7.2, e)) for e in els})
    w89 = [wide0(r) for r in SUM if r["шаг"] > 7.5 and wide0(r) > 0]
    print(" ширина при 8 и 9:", round(min(w89), 1), round(max(w89), 1), "нет решения:", sum(1 for r in SUM if wide0(r) == 0),
          [r["pp"] for r in SUM if wide0(r) == 0])
    print(" ndrop", sum(1 for r in SUM if wide0(r) < WR.best(r["pp"])[0] - 1.0))
    meth = {}
    for r in SUM:
        m_ = SB[r["pp"]].get("method")
        if m_:
            meth[WR.LAB.get(m_, m_)] = meth.get(WR.LAB.get(m_, m_), 0) + 1
    print(" законы", meth)
    pps = {r["pp"] for r in SUM}
    brk = []
    for fn in glob.glob(os.path.join(IT, "scan_pp_*.json")):
        pp = os.path.basename(fn)[5:-5]
        if tag == "БЕЗ G" and (pp.endswith("_G") or pp.endswith("_GD")):
            continue
        s_ = json.load(open(fn, encoding="utf-8"))
        for nm, v in s_["wide"].items():
            brk.append(min(v["E"]["sector"], v["H"]["sector"]))
    brk = np.array(brk)
    print(" решений", len(brk), "ломаются на 2°", int((brk == 0).sum()), ">=10°", int((brk >= 10).sum()))
    xs = [os.path.basename(f) for f in glob.glob(os.path.join(IT, "xphase_pp_*.json"))]
    print(" кресты xphase", len([x for x in xs if tag == "ВСЕ" or not x.endswith("_G.json")]))

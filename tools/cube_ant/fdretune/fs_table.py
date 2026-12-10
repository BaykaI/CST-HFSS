# -*- coding: utf-8 -*-
"""Таблица расчётов FD серии FS_ (перенастройка меди под покупные стойки) для FS_ЗАМЕТКИ.md.
  python -B fs_table.py ТЕГ [ТЕГ ...]     строки таблицы Markdown по fdcheck\\<тег>_fd\\metrics.json и fs_vars.json"""
import json
import sys
from pathlib import Path

ROOT = Path(r"C:\WORK\cube_ant")
FD = ROOT / "fdcheck"
OUT = ROOT / "fdretune"


def fmt(v, nd=3):
    return ("%.*f" % (nd, float(v))).replace(".", ",")


def row(tag, V, F):
    v = V.get(tag, {})
    p = v.get("p") or F[v.get("base", "FZ_c18")]["p"] if v else F["FZ_c18"]["p"]
    ny = v.get("nylon")
    nyl = "нет стоек" if not v.get("stands") else "%s (ε %s, tgd %s)" % (ny["state"], fmt(ny["eps"], 1),
                                                                       fmt(ny["tand"], 3))
    m = json.load(open(FD / (tag + "_fd") / "metrics.json", encoding="utf-8"))
    mm = m["metrics"]
    conv = any("All broadband sweep convergence" in s for s in m["log"].get("summary", {}).get("conv_lines", []))
    cells = []
    for b in ("B8", "B3"):
        x = mm[b]
        cells.append("%s (%s / %s)" % (fmt(x["kmax"], 3), fmt(x["kedge"][0], 2), fmt(x["kedge"][1], 2)))
    mins = "; ".join("%d" % round(f * 1000) for b in ("B8", "B3") for f, k in mm[b]["mins"])
    bands = " / ".join("%d...%d" % (round(mm[b]["band15"][0] * 1000), round(mm[b]["band15"][1] * 1000))
                       if mm[b]["band15"] else "нет" for b in ("B8", "B3"))
    eff = m.get("eff") or {}
    e8 = [eff[k][1] for k in eff if float(k) < 1.2]
    e3 = [eff[k][1] for k in eff if float(k) > 1.2]
    effs = "%s...%s / %s...%s" % (fmt(min(e8), 2), fmt(max(e8), 2), fmt(min(e3), 2), fmt(max(e3), 2)) if eff else "-"
    what = v.get("what") or v.get("desc", "")
    return "| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
        what, "; ".join(fmt(x, 3) for x in p[:5]), nyl, cells[0], cells[1], mins, bands, effs,
        "%s, %s" % (m["log"]["passes"][-1].get("cells"), "сошлась" if conv else "НЕ СОШЛАСЬ"), tag)


if __name__ == "__main__":
    V = json.load(open(OUT / "fs_vars.json", encoding="utf-8"))
    F = json.load(open(OUT / "fz_vars.json", encoding="utf-8"))
    print("| Расчёт | p8; r_d; r_i; r_jr; rp3, мм | Полиамид | K_стU B8 (880 / 960) | K_стU B3 (1710 / 1880) | "
          "Минимумы, МГц | K_стU ≤ 1,5, МГц | КПД полный B8 / B3 | Тетраэдров, развёртка | Тег |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for t in sys.argv[1:]:
        print(row(t, V, F))

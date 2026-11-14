# -*- coding: utf-8 -*-
"""VBA-макрос для CST 2024: строит модель с нуля в пустом проекте - все параметры (StoreParameter, в порядке проекта)
и ВСЕ действующие пункты истории (AddToHistory, скрытые/отключённые пункты пропускаются - их нет и в модели).
  make_bas22.py <папка проекта (распакованная)> <out.bas>"""
import json
import sys
from pathlib import Path

HEADER = [
    "' Patch antenna with two U-slots, 2.2-2.9 GHz, linear polarization (production model).",
    "' Two FR4 boards KB-6160 1.5 mm, air gap 8 mm on M3 nylon standoffs, probe pin from microstrip feed, edge SMA.",
    "' Model: copy of the developer model (all its history items) + production items appended at the end:",
    "'   lossy FR4 (tand 0.02) and copper 5.8e7 S/m, standoff/key holes, nylon standoffs and screws, SMA ground pads,",
    "'   discrete farfield monitors 2.10-3.00 GHz.",
    "' Usage (CST Studio Suite 2024 and newer): File -> New -> empty MW&RF&OPTICAL project (any template),",
    "'   Home -> Macros -> Run VBA macro -> select this file. Then Simulation -> Start (Time Domain solver).",
    "' Units: mm, GHz. Generated automatically from the CST 2026 project history.",
]


def q(s):
    return '"' + s.replace('"', '""') + '"'


def make(prj_dir, out):
    prj_dir = Path(prj_dir)
    H = json.loads((prj_dir / "Model" / "3D" / "ModelHistory.json").read_text(encoding="utf-8"))["history"]
    P = json.loads((prj_dir / "Model" / "Parameters.json").read_text(encoding="utf-8"))["parameters"]
    items = [h for h in H if not h.get("hidden")]
    main = ["Sub Main()"]
    main += ["  StoreParameter %s, %s" % (q(p["name"]), q(p["expr"])) for p in P]
    subs = []
    for k, h in enumerate(items, 1):
        nm = "Hist%03d" % k
        main.append("  %s" % nm)
        body = ["Sub %s()" % nm, "  Dim s As String", '  s = ""']
        body += ["  s = s & %s & vbLf" % q(ln) for ln in h["code"]]
        body += ["  AddToHistory %s, s" % q(h["caption"]), "End Sub", ""]
        subs += body
    main += ["  Plot.ZoomToStructure", "End Sub", ""]
    txt = "\r\n".join(HEADER + [""] + main + subs) + "\r\n"
    bad = sorted({ch for ch in txt if ord(ch) > 127})
    if bad:
        raise SystemExit("не-ASCII символы в макросе: %r" % bad[:20])
    Path(out).write_text(txt, encoding="ascii")
    return len(P), len(items), len(H) - len(items)


if __name__ == "__main__":
    n_p, n_h, n_skip = make(sys.argv[1], sys.argv[2])
    print("параметров %d, пунктов истории %d (пропущено скрытых %d) -> %s" % (n_p, n_h, n_skip, sys.argv[2]))

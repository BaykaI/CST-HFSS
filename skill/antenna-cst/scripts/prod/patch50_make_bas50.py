# -*- coding: utf-8 -*-
"""VBA-макрос для CST 2024 (и новее), строящий модель с нуля в пустом проекте: StoreParameter всех параметров
(в порядке Parameters.json) + AddToHistory всех пунктов истории (ModelHistory.json) - кроме скрытых (hidden=True:
CST их не исполняет; в исходной модели это пункт 23 - дубль сдвига патча на a0).
  make_bas50.py <папка_проекта (распакованная)> <out.bas> "<строка заголовка>" """
import json
import sys
from pathlib import Path


def q(s):
    return '"' + s.replace('"', '""') + '"'


def make(prjdir, out, title):
    prjdir = Path(prjdir)
    H = json.loads((prjdir / "Model" / "3D" / "ModelHistory.json").read_text(encoding="utf-8"))
    P = json.loads((prjdir / "Model" / "Parameters.json").read_text(encoding="utf-8"))["parameters"]
    bas = ["' " + title,
           "' Usage (CST Studio Suite 2024 or newer): File -> New project (empty, MW & RF & Optical) ->",
           "'   Home -> Macros -> Run VBA Macro (or open this file in the VBA editor and press Run).",
           "' Builds the full parametric model in the History List: %d parameters, %d history steps" % (len(P), 0),
           "'   (materials, boards, patch with U-slots, feed line, pin, port, monitors, mesh, solver settings).",
           "' Then start the solver: Simulation -> Start (Time Domain). Units: mm, GHz.",
           "' History steps marked hidden in the source project (not executed by CST) are skipped.",
           "Sub Main()", "  Dim s As String"]
    for p in P:
        bas.append("  StoreParameter %s, %s" % (q(p["name"]), q(p["expr"])))
    n = 0; skipped = []
    for i, h in enumerate(H["history"]):
        if h.get("hidden"):
            skipped.append((i, h["caption"]))
            continue
        code = h["code"] if isinstance(h["code"], list) else h["code"].splitlines()
        bas.append('  s = ""')
        for ln in code:
            bas.append("  s = s & " + q(ln.rstrip("\r\n")) + " & vbLf")
        bas.append("  AddToHistory " + q(h["caption"]) + ", s")
        n += 1
    bas[3] = "' Builds the full parametric model in the History List: %d parameters, %d history steps" % (len(P), n)
    bas += ["  Plot.ZoomToStructure", "End Sub"]
    txt = "\r\n".join(bas) + "\r\n"
    txt.encode("ascii")                      # проверка: только ASCII
    Path(out).write_text(txt, encoding="ascii", newline="")
    return dict(n_params=len(P), n_steps=n, skipped=skipped)


if __name__ == "__main__":
    print(make(sys.argv[1], sys.argv[2], sys.argv[3]))

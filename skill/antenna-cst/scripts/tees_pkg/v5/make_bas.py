# -*- coding: utf-8 -*-
"""Макрос для CST 2024 (и новее): строит итоговую модель тройника v5 с нуля в пустом проекте.
StoreParameter всех параметров (порядок Parameters.json) + AddToHistory всех пунктов истории (ModelHistory.json)
+ пункт «mesh and solver» (сетка 30 шагов на длину волны, TD; в итоговом проекте эти настройки заданы вне истории).
  make_bas.py <папка_проекта> <out.bas>"""
import json
import sys
from pathlib import Path


def q(s):
    return '"' + s.replace('"', '""') + '"'


MESH_SOLVER = """With MeshSettings
  .SetMeshType "Hex"
  .Set "Version", 1%
  .Set "StepsPerWaveNear", "30"
  .Set "StepsPerWaveFar", "30"
  .Set "StepsPerBoxNear", "10"
  .Set "StepsPerBoxFar", "10"
End With
With Mesh
  .MeshType "PBA"
End With
ChangeSolverType("HF Time Domain")
With Solver
  .Method "Hexahedral"
  .StimulationPort "All"
  .StimulationMode "All"
  .SteadyStateLimit "-40"
  .MeshAdaption "False"
End With"""


def make(prjdir, out):
    prjdir = Path(prjdir)
    H = json.loads((prjdir / "Model" / "3D" / "ModelHistory.json").read_text(encoding="utf-8"))
    H = H["history"] if isinstance(H, dict) else H
    P = json.loads((prjdir / "Model" / "Parameters.json").read_text(encoding="utf-8"))["parameters"]
    steps = [(h["caption"], h["code"] if isinstance(h["code"], list) else h["code"].splitlines())
             for h in H if not h.get("hidden")]
    skipped = [h["caption"] for h in H if h.get("hidden")]
    steps.append(("mesh and solver", MESH_SOLVER.splitlines()))
    bas = ["' Waveguide double (magic-type) tee v5, 13.6-14.4 GHz, WG 16 x 8 mm, fits in a 35 mm cube.",
           "' Usage (CST Studio Suite 2024 or newer): File -> New project (empty, MW & RF & Optical) ->",
           "'   Home -> Macros -> Run VBA Macro (or open this file in the VBA editor and press Run).",
           "' Builds the full parametric model in the History List: %d parameters, %d history steps" % (len(P), len(steps)),
           "'   (units, PEC background, vacuum cavity, PEC post / block / step subtracted, 4 waveguide ports,",
           "'   frequency 13-15 GHz, hex mesh 30 steps per wavelength, Time Domain solver).",
           "' Ports are Lg = 10 mm beyond the cube faces (16 x 8 waveguide stubs) - see README_CST.txt.",
           "' Then start the solver: Simulation -> Start (Time Domain). Units: mm, GHz.",
           "Sub Main()", "  Dim s As String"]
    for p in P:
        bas.append("  StoreParameter %s, %s" % (q(p["name"]), q(p["expr"])))
    for cap, code in steps:
        bas.append('  s = ""')
        for ln in code:
            bas.append("  s = s & " + q(ln.rstrip("\r\n")) + " & vbLf")
        bas.append("  AddToHistory " + q(cap) + ", s")
    bas += ["  Plot.ZoomToStructure", "End Sub"]
    txt = "\r\n".join(bas) + "\r\n"
    txt.encode("ascii")                      # только ASCII: открывается в любой локали
    Path(out).write_text(txt, encoding="ascii", newline="")
    return dict(n_params=len(P), n_steps=len(steps), skipped=skipped)


if __name__ == "__main__":
    print(make(sys.argv[1], sys.argv[2]))

# -*- coding: utf-8 -*-
"""VBA-макрос, строящий модель с нуля (для старых версий CST): make_bas.py params.json out.bas [fine|coarse]"""
import json
import sys

sys.path.insert(0, r"C:\WORK\patch24\thick_fr4")
import patchlib as pl

P = dict(pl.DEFAULT)
P.update(json.load(open(sys.argv[1], encoding="utf-8")))
mesh = pl.MESH_COARSE if len(sys.argv) > 3 and sys.argv[3] == "coarse" else pl.MESH_FINE
steps = []


class _S:
    def execute_vba_code(self, code, timeout=None):
        steps.append(("params", code))


class _M:
    def add_to_history(self, cap, code):
        steps.append((cap, code))


class Prj:
    schematic = _S()
    model3d = _M()


pl.build(Prj(), P, mesh=mesh)


def q(s):
    return '"' + s.replace('"', '""') + '"'


out = ["' Patch 2.45 GHz RHCP, FR4 stack 6 x 1.6 mm, single coax feed.",
       "' Usage: new empty MW&RF project -> Home -> VBA Macros -> Run (or open in editor and Run).",
       "' Builds a parametric model in the History List. hand = -1 gives LHCP.",
       "Sub Main()", "  Dim s As String"]
for cap, code in steps:
    if cap == "params":
        for line in code.splitlines():
            if line.strip().startswith("StoreParameter"):
                out.append("  " + line.strip())
        continue
    out.append("  s = \"\"")
    for line in code.splitlines():
        out.append("  s = s & " + q(line) + " & vbLf")
    out.append("  AddToHistory " + q(cap) + ", s")
out.append("  Plot.ZoomToStructure")
out.append("End Sub")
open(sys.argv[2], "w", encoding="ascii").write("\r\n".join(out) + "\r\n")
print(len(steps), "шагов ->", sys.argv[2])

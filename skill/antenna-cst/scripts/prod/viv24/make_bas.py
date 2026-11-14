# -*- coding: utf-8 -*-
"""Макрос для CST 2024: полная история модели (все пункты ModelHistory.json проекта) + параметры.
DXF берутся из папки DXF рядом с проектом (GetProjectPath("Root") & "\\DXF\\"), иначе - диалог выбора Top.dxf.
Перед импортом DXF копируются в папку модели проекта под именами <имя>_<Id>.dxf, как в исходном проекте,
и импортируются со ссылкой "*<имя>.dxf" (проект самодостаточен, как оригинал).
  make_bas.py <ModelHistory.json> <out.bas> [params.json]"""
import json
import re
import sys
from pathlib import Path

SKIP_CAPS = ("(for backward compatibility)",)      # пункты, добавленные CST 2026 при конвертации (в 2024 не нужны)


def q(s):
    return '"' + s.replace('"', '""') + '"'


def selfcheck_lines(n_solids, n_vias, via_h):
    """Проверка в конце макроса: число тел и переходов (цилиндров D1,0 высотой via_h).
    Сообщение выводится ТОЛЬКО при несовпадении (номера граней/рёбер в Pick...FromId в другой версии CST)."""
    return ["  Dim nS As Long, nV As Long, i As Long, nm As String, msg As String",
            "  Dim x1 As Double, x2 As Double, y1 As Double, y2 As Double, z1 As Double, z2 As Double",
            "  nS = Solid.GetNumberOfShapes",
            "  nV = 0",
            "  For i = 0 To nS - 1",
            "    nm = Solid.GetNameOfShapeFromIndex(i)",
            "    Solid.GetLooseBoundingBoxOfShape nm, x1, x2, y1, y2, z1, z2",
            "    If Abs((z2 - z1) - %s) < 0.01 And Abs((x2 - x1) - 1) < 0.01 And Abs((y2 - y1) - 1) < 0.01 Then nV = nV + 1" % via_h,
            "  Next i",
            '  msg = ""',
            '  If nS <> %d Then msg = msg & "solids: " & nS & " (expected %d); "' % (n_solids, n_solids),
            '  If nV <> %d Then msg = msg & "vias D1.0: " & nV & " (expected %d); "' % (n_vias, n_vias),
            '  If msg <> "" Then',
            '    msg = "Model check FAILED: " & msg & vbLf & "Face/edge numbers in Pick...FromId items may differ in this CST version: "',
            '    msg = msg & "re-pick the via faces (define extrude selected) and the potentials of port 1 manually."',
            '    MsgBox msg, vbExclamation',
            "  End If"]


def build(hist_json, out_bas, params, title_lines, check=None):
    H = json.load(open(hist_json, encoding="utf-8"))["history"]
    imports = []                                   # (имя, Id) для копирования DXF
    items = []
    for it in H:
        cap, code = it["caption"], list(it["code"])
        if any(s in cap for s in SKIP_CAPS):
            continue
        if cap.startswith("import dxf file:"):
            fn = idv = None
            for ln in code:
                m = re.search(r'\.FileName\s+"\*?([^"]+)"', ln)
                if m:
                    fn = Path(m.group(1)).name
                m = re.search(r'\.Id\s+"(\d+)"', ln)
                if m:
                    idv = m.group(1)
            imports.append((fn, idv))
            cap = "import dxf file: %s" % fn
            code = [re.sub(r'\.FileName\s+"[^"]*"', '.FileName "*%s"' % fn, ln) for ln in code]
        items.append((cap, code, it.get("hidden", False)))
    names = sorted({fn for fn, _ in imports})
    L = ["' " + t for t in title_lines]
    L += ["Option Explicit", "",
          "Function DxfDir() As String",
          "  Dim p As String, f As String",
          '  p = GetProjectPath("Root") & "\\DXF\\"',
          '  If Dir$(p & "Top.dxf") <> "" Then',
          "    DxfDir = p",
          "    Exit Function",
          "  End If",
          '  f = GetFilePath("Top.dxf", "dxf", GetProjectPath("Root"), "Select Top.dxf (folder 02_CST\\DXF of the package)", 0)',
          '  If f = "" Then',
          '    DxfDir = ""',
          "  Else",
          '    DxfDir = Left$(f, InStrRev(f, "\\"))',
          "  End If",
          "End Function", "",
          "Sub Main()",
          "  Dim s As String, d As String, m As String",
          "  d = DxfDir()",
          '  If d = "" Then',
          '    MsgBox "DXF folder not found: put KeepOut.dxf, Top.dxf, Bottom.dxf into <project folder>\\DXF\\", vbCritical',
          "    Exit Sub",
          "  End If"]
    for n in names:
        L.append('  If Dir$(d & %s) = "" Then' % q(n))
        L.append('    MsgBox "File not found: " & d & %s, vbCritical' % q(n))
        L.append("    Exit Sub")
        L.append("  End If")
    L.append('  m = GetProjectPath("Model3D")')
    L.append('  If Right$(m, 1) <> "\\" Then m = m & "\\"')
    for fn, idv in imports:
        stem = Path(fn).stem
        L.append('  FileCopy d & %s, m & %s' % (q(fn), q("%s_%s.dxf" % (stem, idv))))
    for k, v in params:
        L.append("  StoreParameter %s, %s" % (q(k), q(v)))
    for cap, code, hidden in items:
        L.append('  s = ""')
        L += ["  s = s & " + q(ln) + " & vbLf" for ln in code]
        L.append("  AddToHistory " + q(cap) + ", s")
    if check:
        L += selfcheck_lines(*check)
    L += ["  Plot.ZoomToStructure", "End Sub"]
    txt = "\r\n".join(L) + "\r\n"
    txt.encode("ascii")                          # макрос - только ASCII
    Path(out_bas).write_text(txt, encoding="ascii")
    return len(items), len(params), imports


if __name__ == "__main__":
    pj = sys.argv[3] if len(sys.argv) > 3 else None
    params = json.load(open(pj, encoding="utf-8")) if pj else [["h_diel", "1.93"], ["h", "0.035"]]
    n, k, imp = build(sys.argv[1], sys.argv[2], params, ["test"])
    print("пунктов истории:", n, "параметров:", k, "импортов DXF:", imp)

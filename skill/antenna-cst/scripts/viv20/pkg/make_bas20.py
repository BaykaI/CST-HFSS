# -*- coding: utf-8 -*-
"""НЕ ИСПОЛЬЗУЕТСЯ ДЛЯ ПАКЕТА (пишет только bascheck\). Макрос для CST 2024: модель Вивальди L (вариант 20) с нуля = параметры (как StoreParameter в viv20.build) + все
пункты истории итогового проекта (Model\\3D\\ModelHistory.json проекта пакета) в том же порядке. Только ASCII.
В конце макрос сам проверяет число тел (3: ant:Sub, ant:Top, ant:Line) и объём меди, сообщение - только при ошибке.
  python make_bas20.py"""
import json
import sys
from pathlib import Path

sys.path.insert(0, r"C:\WORK\gostlib")
import libpath  # noqa: E402

NAME = "Вивальди_экспоненциальная_FR4_160x223_1.20-1.78ГГц_1.5ГГц"
PKG = libpath.pkg_dir(NAME)
PRJ = "Вивальди_L_вариант20"
HIST = PKG / "02_CST" / PRJ / "Model" / "3D" / "ModelHistory.json"
OUT = PKG / "02_CST" / (PRJ + "_build_CST2024.bas")
OUT_ASCII = Path(r"C:\WORK\viv20\pkg\bascheck\viv20_build_CST2024.bas")   # копия с ASCII-именем для проверки
PAR = json.loads(Path(r"C:\WORK\viv20\runs\f20_fdx\metrics.json").read_text(encoding="utf-8"))["params"]


def q(s):
    return '"' + s.replace('"', '""') + '"'


def build(top_vol=None, line_vol=None):
    H = json.loads(HIST.read_text(encoding="utf-8"))["history"]
    L = ["' Vivaldi L-band printed antenna, variant 20 (FR4 160 x 223.105 x 1.5 mm, exponential taper,",
         "' stripline-to-slot transition with circular cavity and radial stub, two-section matching network).",
         "' Builds the final model from scratch in CST Studio Suite 2024 or newer: parameters + %d history items" % len(H),
         "' (copied 1:1 from the final project Model\\3D\\ModelHistory.json, CST 2026).",
         "' Usage: File -> New -> MW&RF&OPTICAL project (empty), save it, then Home -> Macros -> Run VBA macro -> this file.",
         "' Solver: Frequency Domain, tetrahedral mesh with adaptation, 1.0-2.2 GHz, waveguide port 1 at y = 0.",
         "Option Explicit", "",
         "Sub Main()",
         "  Dim s As String"]
    for k, v in PAR.items():
        L.append("  StoreParameter %s, %s" % (q(k), q(repr(float(v)))))
    for it in H:
        L.append('  s = ""')
        L += ["  s = s & " + q(ln) + " & vbLf" for ln in it["code"]]
        L.append("  AddToHistory " + q(it["caption"]) + ", s")
    L += ["  Dim nS As Long, msg As String, v As Double",
          "  nS = Solid.GetNumberOfShapes",
          '  msg = ""',
          '  If nS <> 3 Then msg = msg & "solids: " & nS & " (expected 3); "']
    if top_vol:
        L += ['  v = Solid.GetVolume("ant:Top")',
              '  If Abs(v - %.6f) > 0.01 Then msg = msg & "volume ant:Top " & v & " (expected %.4f); "' % (top_vol, top_vol)]
    if line_vol:
        L += ['  v = Solid.GetVolume("ant:Line")',
              '  If Abs(v - %.6f) > 0.001 Then msg = msg & "volume ant:Line " & v & " (expected %.4f); "' % (line_vol, line_vol)]
    L += ['  If msg <> "" Then MsgBox "Model check FAILED: " & msg, vbExclamation',
          "  Plot.ZoomToStructure", "End Sub"]
    txt = "\r\n".join(L) + "\r\n"
    txt.encode("ascii")
    # 17.11: макрос пакета делает координатор (C:/WORK/viv20/make_bas.py); файл пакета НЕ перезаписывать
    OUT_ASCII.parent.mkdir(parents=True, exist_ok=True)
    OUT_ASCII.write_text(txt, encoding="ascii")
    return len(H), len(PAR)


if __name__ == "__main__":
    a = sys.argv[1:]
    tv = float(a[0]) if a else None
    lv = float(a[1]) if len(a) > 1 else None
    print(build(tv, lv), OUT)

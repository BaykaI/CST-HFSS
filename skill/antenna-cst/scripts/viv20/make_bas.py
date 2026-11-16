# -*- coding: utf-8 -*-
"""Макрос VBA (.bas), строящий итоговую Вивальди варианта 20 с нуля в CST 2024/2026, из истории итогового проекта.
Параметры - StoreParameter, каждый шаг истории - AddToHistory (модель остаётся в History List и переживает перестроение).
  make_bas.py [проект_dir] [out.bas]"""
import json
import sys
from pathlib import Path

prj = Path(sys.argv[1] if len(sys.argv) > 1 else r"C:\WORK\viv20\runs\f20_fdx")
out = Path(sys.argv[2] if len(sys.argv) > 2 else r"C:\WORK\viv20\out\Вивальди_L_вариант20_build_CST2024.bas")
H = json.load(open(prj / prj.name / "Model" / "3D" / "ModelHistory.json", encoding="utf-8"))["history"]
P = json.load(open(prj / "metrics.json", encoding="utf-8"))["params"]


def q(s):
    return s.replace('"', '""')


M = json.load(open(prj / "metrics.json", encoding="utf-8"))
b17 = M.get("band17") or [0, 0]
mon = any(ln.strip() == "With Monitor" for it in H for ln in it.get("code", []))
L = ["' Антенна Вивальди L-диапазона, вариант 20 (FR4 160 x 223 мм, %s-%s ГГц при K_стU <= 1,7, K_стU в 1312,5-1687,5 МГц <= %s)."
     % (("%.2f" % b17[0]).replace(".", ","), ("%.2f" % b17[1]).replace(".", ","), ("%.3f" % M["vswr_max_band"]).replace(".", ",")),
     "' Строит модель с нуля: параметры, материалы, геометрия, порт, границы, %sсетка и решатель FD." % ("монитор ДН, " if mon else ""),
     "' Запуск: CST Studio Suite 2024/2026, новый проект MWS -> Macros -> Run Macro (или Home -> Macros -> Load VBA Macro).",
     "' Размеры в мм. Геометрия раскрыва задана точками экспоненты x(u) = c1*exp(R*u) + c2 по итоговым параметрам.",
     "Option Explicit", "", "Sub Main ()", "  Dim hs As String", ""]
L.append("  ' --- параметры ---")
for k, v in P.items():
    if isinstance(v, (int, float)):
        L.append('  StoreParameter "%s", "%s"' % (k, repr(float(v))))
L.append("")
for it in H:
    if it.get("type") != "vba":
        continue
    L.append("  ' --- %s ---" % it["caption"])
    L.append('  hs = ""')
    for line in it["code"]:
        L.append('  hs = hs & "%s" & vbLf' % q(line))
    L.append('  AddToHistory "%s", hs' % q(it["caption"]))
    L.append("")
L += ["  RebuildOnParametricChange False, False", "End Sub", ""]
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text("\r\n".join(L), encoding="cp1251", errors="strict", newline="")
print(out, len(H), "шагов истории,", len(L), "строк")

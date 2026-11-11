# -*- coding: utf-8 -*-
"""Макрос для CST 2024 по истории итогового проекта N200P2_8ba9c5d3 (Вивальди ВВ 7 кВ, 0,5-5 ГГц).
StoreParameter (все параметры проекта) + AddToHistory всех видимых пунктов истории (геометрия, материалы, порт, сетка,
мониторы, датчики, решатель). Решатель макрос не запускает. Без CST: читается Model/3D/ModelHistory.json и Parameters.json.
python make_bas.py"""
import json
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
SRC = Path(r"C:\WORK\viv7kv\runs\N200P2_8ba9c5d3")
OUT = Path(r"C:\WORK\viv7kv\pkg\cst")
NAME = "Vivaldi_7kV_N200P2"
M = json.loads((SRC / "metrics.json").read_text(encoding="utf-8"))


def q(s):
    return '"' + str(s).replace('"', '""') + '"'


def params():
    """Параметры проекта (Parameters.json CST, иначе metrics.json)."""
    pj = SRC / "N200P2_8ba9c5d3" / "Model" / "Parameters.json"
    out = {}
    try:
        d = json.loads(pj.read_text(encoding="utf-8"))
        items = d.get("parameters", d) if isinstance(d, dict) else d
        for it in items:
            nm = it.get("name") or it.get("Name")
            ex = it.get("expr", it.get("expression", it.get("value")))
            if nm is not None and ex is not None:
                out[nm] = str(ex)
    except Exception as e:
        print("Parameters.json не разобран:", e)
    if not out:
        out = {k: repr(float(v)) for k, v in M["params"].items() if isinstance(v, (int, float))}
    return out


def make_bas(path):
    H = json.load(open(SRC / "N200P2_8ba9c5d3" / "Model" / "3D" / "ModelHistory.json", encoding="utf-8"))
    H = H["history"] if isinstance(H, dict) else H
    P = params()
    L = ["' Антенна Вивальди ВВ 7 кВ компактная, вариант N200P2_8ba9c5d3 (0,5-5 ГГц, вход N, вкладыш печатный).",
         "' Макрос для CST Studio Suite 2024: новый пустой проект MW Studio (High Frequency), Macros -> Run Macro.",
         "' Строит модель, материалы, порт, сетку, мониторы ДН и датчики поля, задаёт решатель (временная область).",
         "' Расчёт не запускает: после макроса Simulation -> Start.",
         "Option Explicit", "", "Sub Main()", "  Dim s As String"]
    for k in sorted(P, key=str.lower):
        L.append("  StoreParameter %s, %s" % (q(k), q(P[k])))
    L.append("  RebuildOnParametricChange False, False")
    n = 0
    for it in H:
        if it.get("hidden"):
            continue
        code = it["code"] if isinstance(it["code"], list) else it["code"].split("\n")
        L.append('  s = ""')
        L += ["  s = s & " + q(ln.rstrip("\r")) + " & vbLf" for ln in code]
        L.append("  AddToHistory " + q(it["caption"]) + ", s")
        n += 1
    L += ["  Plot.ZoomToStructure", "End Sub"]
    txt = "\r\n".join(L) + "\r\n"
    bad = sorted({ch for ch in txt if ch.encode("cp1251", "replace") == b"?" and ch != "?"})
    path.write_bytes(txt.encode("cp1251", "replace"))
    return n, len(P), bad


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    n, np_, bad = make_bas(OUT / (NAME + "_CST2024.bas"))
    print("макрос: параметров %d, пунктов истории %d, символы вне cp1251: %s" % (np_, n, bad))

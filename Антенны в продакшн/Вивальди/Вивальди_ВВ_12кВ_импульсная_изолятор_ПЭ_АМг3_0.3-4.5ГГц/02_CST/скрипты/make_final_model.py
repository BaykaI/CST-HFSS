# -*- coding: utf-8 -*-
"""Итоговая модель ВВ-антенны Вивальди 12 кВ (вариант G8) для выдачи:
  C:\\WORK\\viv12kv\\Итоговая_модель_CST_G8\\
    Vivaldi_12kV_G8.cst + папка проекта  - CST 2026 с результатами (без Temp)
    Vivaldi_12kV_G8_CST2024.bas            - макрос для CST 2024 (StoreParameter + AddToHistory всех пунктов истории)
    Vivaldi_12kV_G8_без_результатов.zip    - лёгкий архив проекта (без Result/Temp/ModelCache) для пересылки
    README.txt                             - что это, параметры, характеристики
python make_final_model.py"""
import json
import shutil
import sys
import zipfile
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
SRC = Path(r"C:\WORK\viv12kv\runs\G8_fillet")
OUT = Path(r"C:\WORK\viv12kv\Итоговая_модель_CST_G8")
NAME = "Vivaldi_12kV_G8"
M = json.loads((SRC / "metrics.json").read_text(encoding="utf-8"))
P = M["params"]


def q(s):
    return '"' + str(s).replace('"', '""') + '"'


def make_bas(path):
    H = json.load(open(SRC / "G8_fillet" / "Model" / "3D" / "ModelHistory.json", encoding="utf-8"))
    H = H["history"] if isinstance(H, dict) else H
    L = ["' Антенна Вивальди ВВ 12 кВ, вариант G8 (0,3-4,5 ГГц). Макрос для CST Studio Suite 2024:",
         "' Macros -> Run Macro в ПУСТОМ проекте MW Studio; строит модель, порт, сетку, мониторы и решатель.",
         "Option Explicit", "", "Sub Main()", "  Dim s As String"]
    for k in sorted(P):
        v = P[k]
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            L.append("  StoreParameter %s, %s" % (q(k), q(repr(float(v)))))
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
    return n, bad


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    dst = OUT / NAME
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copy2(SRC / "G8_fillet.cst", OUT / (NAME + ".cst"))
    shutil.copytree(SRC / "G8_fillet", dst, ignore=shutil.ignore_patterns("Temp", "*.lok"))
    n, bad = make_bas(OUT / (NAME + "_CST2024.bas"))
    print("макрос: пунктов истории", n, "символы вне cp1251:", bad)
    z = OUT / (NAME + "_без_результатов.zip")
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.write(OUT / (NAME + ".cst"), NAME + ".cst")
        for f in dst.rglob("*"):
            rel = f.relative_to(OUT)
            if f.is_file() and not ({"Result", "Temp", "ModelCache"} & set(rel.parts)):
                zf.write(f, rel.as_posix())
        zf.write(OUT / (NAME + "_CST2024.bas"), NAME + "_CST2024.bas")
    keys = ["vswr_max", "vswr_mean", "frac15", "G0", "eff"]
    mm = {k: M.get(k) for k in keys if k in M}
    R = ["Антенна Вивальди ВВ 12 кВ (наносекундные импульсы), итоговый вариант G8, 0,3-4,5 ГГц.",
         "Источник: C:\\WORK\\viv12kv\\runs\\G8_fillet (расчёт 11.10.2026, CST Studio Suite 2026, временная область).",
         "",
         "ФАЙЛЫ",
         "  %s.cst + папка %s - проект CST 2026 С РЕЗУЛЬТАТАМИ (S11, ДН на 13 частотах, датчики поля); открыть в CST 2026." % (NAME, NAME),
         "  %s_CST2024.bas - макрос для CST 2024: новый пустой проект MW Studio -> Macros -> Run Macro -> этот файл" % NAME,
         "      (параметры StoreParameter + %d пунктов истории: геометрия, материалы, порт, сетка, мониторы, решатель)." % n,
         "  %s_без_результатов.zip - тот же проект без папок Result/Temp/ModelCache (для пересылки; после открытия" % NAME,
         "      запустить расчёт заново).",
         "",
         "КОНСТРУКЦИЯ (кратко): лапы АМг3 3 мм с кантами по кромкам щели, изолятор горловины ПЭ-500 (eps_b, tand_b),",
         "ввод кабеля RG-213 по оси, балун - латунная трубка с прямым вырезом, 3 ферритовых сердечника на кабеле;",
         "порт - коаксиальный 50 Ом на конце кабеля. КД по ЕСКД - C:\\WORK\\viv12kv\\Чертежи_ГОСТ (МГТУ.464656.101СБ).",
         "",
         "ПАРАМЕТРЫ (StoreParameter):"]
    for k in sorted(P):
        if isinstance(P[k], (int, float)) and not isinstance(P[k], bool):
            R.append("  %-8s = %s" % (k, ("%g" % P[k]).replace(".", ",")))
    R += ["", "ХАРАКТЕРИСТИКИ (расчёт, из metrics.json): " + json.dumps(mm, ensure_ascii=False),
          "КСВН не более 2,01 (средний 1,26) в 0,3-4,5 ГГц; усиление на оси 3,1 / 6,3 / 7,2 / 9,2 / 9,5 / 11,2 / 12,0 дБи",
          "на 0,3 / 0,5 / 1 / 2 / 3 / 4 / 4,5 ГГц. Всё - расчёт: образец не изготавливался и не измерялся."]
    (OUT / "README.txt").write_text("\n".join(R) + "\n", encoding="utf-8")
    sz = lambda p: sum(f.stat().st_size for f in p.rglob("*") if f.is_file()) / 1e6
    print("проект с результатами: %.0f МБ; архив без результатов: %.1f МБ" % (sz(dst), z.stat().st_size / 1e6))


if __name__ == "__main__":
    main()

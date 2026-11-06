# -*- coding: utf-8 -*-
"""Сборка пакета «Антенны в продакшн» для элемента проходной ФАР Ka с ферритовым ФВ Фарадея и копирование в
репозиторий antenna-cst (C:\\Users\\koste\\HFSS\\HFSS-CST.microwaveModeling).
  01_STEP_STL  — STEP/SAT модели ячейки (экспорт из HFSS), README
  02_HFSS      — проекты HFSS (без результатов), README; CST-проверка — скрипт
  03_Чертежи   — ЕСКД PDF/PNG/DXF (3 листа) + наглядный эскиз сборки, README
  04_Характеристики — графики, таблицы, управляющая характеристика CSV
  ПАСПОРТ.txt, ГАЙД_как_сделать_самому.md
Скрипты — в skill/antenna-cst/scripts/fps_ka/ репозитория."""
import glob
import json
import os
import shutil
import sys

import numpy as np

ROOT = r"C:\Users\koste\HFSS"
RES = os.path.join(ROOT, "results_faraday_ka")
REPO = os.path.join(ROOT, "HFSS-CST.microwaveModeling")
NAME = "ФВ_Фарадея_элемент_проходной_ФАР_стержень1.45_Li-феррит_32-36ГГц_34ГГц"
PKG = os.path.join(REPO, "Антенны в продакшн", "!Элементы волноводного тракта", NAME)
DESK = os.path.join(os.path.expanduser("~"), "Desktop", "Антенны в продакшн", NAME)   # рабочая копия изделий
SCR = os.path.join(REPO, "skill", "antenna-cst", "scripts", "fps_ka")


def cp(src, dst_dir, new=None):
    os.makedirs(dst_dir, exist_ok=True)
    shutil.copy2(src, os.path.join(dst_dir, new or os.path.basename(src)))


def main():
    for d in ("01_STEP_STL", "02_HFSS", "03_Чертежи", "04_Характеристики"):
        os.makedirs(os.path.join(PKG, d), exist_ok=True)
    # --- 01 STEP
    for f in glob.glob(os.path.join(RES, "step3d", "*")):
        cp(f, os.path.join(PKG, "01_STEP_STL"))
    open(os.path.join(PKG, "01_STEP_STL", "README.txt"), "w", encoding="utf-8").write(
        "Модели STEP и STL (экспорт из HFSS, мм): ячейка решётки с элементом целиком (Cell_Ka34) и стержень с обмоткой и скобами\n"
        "(Faraday_Ka34_full). Корпус в модели ячейки — фрагмент плиты 4,85×4,85 мм; воздух и порты не экспортируются.\n")
    # --- 02 HFSS
    for f in ("Faraday_PS_Ka34.aedt", "Faraday_PS_Ka34_magnet.aedt"):
        cp(os.path.join(ROOT, f), os.path.join(PKG, "02_HFSS"))
    open(os.path.join(PKG, "02_HFSS", "README.txt"), "w", encoding="utf-8").write(
        "HFSS 2024 R2 (AEDT v242), проекты без результатов (*.aedtresults не включены — пересчитать).\n"
        "Faraday_PS_Ka34.aedt — дизайны:\n"
        "  Faraday_Ka34       — фазовращатель: стержень 1,45×1,45, Lf 26 мм, порты по 2 моды;\n"
        "  Faraday_Ka34_full  — то же + медное покрытие, обмотка, 2 скобы (на СВЧ не влияют);\n"
        "  Faraday_PW         — эталон: плоская волна через пластину феррита (ячейка Флоке), проверка тензора;\n"
        "  Polarizer_Ka34     — КФПП, λ/4-пластина 7,45 мм, поперечное поле 2 кЭ;\n"
        "  Step_Ka34          — переход квадрат ε15 → круг ε10 (шейка + ступень);\n"
        "  Element_Ka34       — тракт ФВ → апертурный ВДИ (одиночный, граница излучения);\n"
        "  RxVDI_Ka34         — приёмный ВДИ;\n"
        "  Cell_Ka34          — ГЛАВНАЯ модель: элемент целиком в ячейке решётки (порты Флоке с двух сторон).\n"
        "  Faraday_Ka34_seg   — ФВ, феррит разбит на 10 отрезков (намагниченность из Maxwell по импульсу тока);\n"
        "Faraday_PS_Ka34_magnet.aedt — Maxwell 3D: магнитостатика (обмотка, скобы, размагничивание) и Transient\n"
        "  с векторным гистерезисом: pulse (подробно, Li-скобы), stair (лестница импульсов, Li-скобы, Lf 25),\n"
        "  stair26 (ИТОГ: скобы LiZn, Lf 26). Скрипты fps_ka/faraday_ka_pulse*.py.\n"
        "Состояние намагниченности m задаётся скриптами (fps_ka/faraday_ka_cell.py run 1,0.5,0,-0.5,-1): величина —\n"
        "материал LiFerrite (4πM = |m|·2200 Гс), знак — MagBias (XAngle 0/180°). Вручную: Edit material + Edit MagBias.\n"
        "Проверка в CST 2024 — скрипт fps_ka/faraday_ka_cst_check.py.\n")
    # --- 03 Чертежи
    for f in glob.glob(os.path.join(RES, "drawings", "*")):
        cp(f, os.path.join(PKG, "03_Чертежи", "Расчётное_исполнение"))
    for f in glob.glob(os.path.join(RES, "drawings_tech", "*")):
        cp(f, os.path.join(PKG, "03_Чертежи", "Технологичное_исполнение"))
    cp(os.path.join(RES, "FIG6_assembly.png"), os.path.join(PKG, "03_Чертежи"), "Наглядный_эскиз_сборки.png")
    open(os.path.join(PKG, "03_Чертежи", "README.txt"), "w", encoding="utf-8").write(
        "ЧЕРТЕЖИ (03_Чертежи), ЕСКД: ГОСТ 2.104 (основная надпись ф. 1 / 2а), 2.301–2.307, 2.109, 2.316, 2.309.\n"
        "РЕКОМЕНДУЕМОЕ — Технологичное_исполнение (металлизированная керамика, 3 плиты с круглыми отверстиями):\n"
        "  Лист1_Сборка_техн — МГТУ.464657.180СБ, A3, 4:1, сечения А–А, Б–Б 10:1, позиции 1–9, ТТ;\n"
        "  Лист2 — стержень в сборе МГТУ.468795.161СБ (общий для обоих исполнений);\n"
        "  Лист3_Детали_техн — МГТУ.715111.182: штифт-излучатель 10:1, вкладыш и вкладыш -01, шейка, плиты 2,5:1.\n"
        "  Обоснование — ТЕХНОЛОГИЧНОСТЬ.md в корне пакета.\n"
        "Расчётное_исполнение — точно как модель (керамика вклеена в профилированные каналы), для справки:\n"
        "Чертежи_элемент_ФАР_Ka.pdf — все листы.\n"
        "  Лист1_Сборка — МГТУ.464657.160СБ «Элемент проходной ФАР. Сборочный чертёж», A3, 4:1, сечения А–А и Б–Б 10:1,\n"
        "                 позиции 1–9, состав, ТТ.\n"
        "  Лист2_Стержень_в_сборе — МГТУ.468795.161СБ, A3, 4:1, сечения через обмотку и через ножки скоб 10:1.\n"
        "  Лист3_Детали — МГТУ.715111.162 «Излучатель. Детали перехода», 5:1 и 10:1.\n"
        "PNG — каждый лист (проверены глазами и автоматической проверкой наездов: пусто), DXF — лист целиком в мм листа.\n"
        "Наглядный_эскиз_сборки.png — продольное сечение по модели (не ЕСКД), 13 позиций.\n"
        "Графы «Разраб./Пров./…», литера, организация, масса — не заполнены (при согласовании).\n"
        "Обозначения (ГОСТ 2.201) — условные, блок МГТУ …160–171; коды классификатора сверить при согласовании.\n")
    # --- 04 Характеристики
    ch = os.path.join(PKG, "04_Характеристики")
    for src, new in (("FIG8_cell.png", "Элемент_в_решётке_потери_отражение_фаза.png"),
                     ("FIG9_KSVN_cell.png", "КСВН_элемента_в_решётке.png"),
                     ("FIG4_element.png", "Одиночный_элемент_Г_фаза_КУ.png"),
                     ("FIG5_patterns.png", "ДН_излучателей.png"),
                     ("FIG1_s_params.png", "ФВ_отдельно_S-параметры.png"),
                     ("FIG2_control.png", "ФВ_управляющая_характеристика.png"),
                     ("FIG3_maxwell.png", "Магнитная_цепь_Maxwell.png"),
                     ("FIG7_hfss_model.png", "Модель_HFSS.png"),
                     ("FIG10_scan.png", "Сканирование_луча.png"),
                     ("FIG11_pulse.png", "Импульсное_управление_фаза_от_тока.png")):
        if os.path.exists(os.path.join(RES, src)):
            cp(os.path.join(RES, src), ch, new)
    for src, new in (("cell/cell.txt", "Таблица_элемент_в_решётке.txt"), ("control.txt", "Таблица_ФВ.txt"),
                     ("element/element.txt", "Таблица_одиночный_элемент.txt"),
                     ("cell/scan.txt", "Таблица_сканирование.txt"), ("pulse/pulse_phase.txt", "Таблица_импульс_фаза.txt"), ("cell/tolerances.txt", "Таблица_допуски.txt")):
        if os.path.exists(os.path.join(RES, src)):
            cp(os.path.join(RES, src), ch, new)
    S = json.load(open(os.path.join(RES, "cell", "cell_summary.json")))
    f = np.array(S["f"]); ms = sorted(float(k) for k in S if k not in ("f", "sense"))
    with open(os.path.join(ch, "Управляющая_характеристика.csv"), "w", encoding="utf-8-sig") as fh:
        fh.write("f, ГГц;" + ";".join("Δφ(m=%s), град" % ("%g" % m).replace(".", ",") for m in ms) + "\n")
        for i in range(0, len(f), 2):
            fh.write(("%g" % f[i]).replace(".", ",") + ";" +
                     ";".join(("%.1f" % S[str(m)]["dphi"][i]).replace(".", ",") for m in ms) + "\n")
    iu = os.path.join(ch, "Импульсное_управление")
    for fn in glob.glob(os.path.join(RES, "pulse_lizn26", "*.csv")) + [os.path.join(RES, "pulse_lizn26", "discrete.txt")]:
        cp(fn, iu)
    if os.path.exists(os.path.join(RES, "FIG13_pulse_LiZn_Lf26.png")):
        cp(os.path.join(RES, "FIG13_pulse_LiZn_Lf26.png"), iu, "Фаза_от_импульса_дискреты.png")
    for fn in glob.glob(os.path.join(RES, "pulse_time", "*")):
        cp(fn, os.path.join(iu, "По_длительности"))
    if os.path.exists(os.path.join(RES, "FIG14_pulse_time.png")):
        cp(os.path.join(RES, "FIG14_pulse_time.png"), os.path.join(iu, "По_длительности"), "Фаза_от_длительности.png")
    old = os.path.join(iu, "Lf25_Li")
    for fn in glob.glob(os.path.join(RES, "pulse_stair", "*.csv")) + [os.path.join(RES, "pulse_stair", "discrete.txt")]:
        cp(fn, old)
    if os.path.exists(os.path.join(RES, "FIG12_pulse_table.png")):
        cp(os.path.join(RES, "FIG12_pulse_table.png"), old, "Фаза_от_импульса_дискреты.png")
    # --- паспорт и гайд
    for fn in ("ПАСПОРТ.txt", "ГАЙД_как_сделать_самому.md", "ТЕХНОЛОГИЧНОСТЬ.md", "ОТЧЁТ_фазовращатель_Фарадея_Ka.md"):
        cp(os.path.join(RES, fn), PKG)
    # --- скрипты
    os.makedirs(SCR, exist_ok=True)
    for f in glob.glob(os.path.join(ROOT, "scripts", "faraday_ka_*.py")):
        cp(f, SCR)
    cp(os.path.join(RES, "ГАЙД_как_сделать_самому.md"), SCR, "README.md")
    shutil.copytree(PKG, DESK, dirs_exist_ok=True)
    print("пакет:", PKG)
    print("копия:", DESK)
    print("скрипты:", SCR)


if __name__ == "__main__":
    main()

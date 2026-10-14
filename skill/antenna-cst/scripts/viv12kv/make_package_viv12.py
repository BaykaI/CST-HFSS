# -*- coding: utf-8 -*-
"""Производственный пакет ВВ-антенны Вивальди 12 кВ (G8) в «Антенны в продакшн\\Вивальди\\…» (путь - gostlib.libpath).
python make_package_viv12.py"""
import json
import shutil
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"C:\WORK\gostlib")
import libpath  # noqa: E402

V = Path(r"C:\WORK\viv12kv")
NAME = "Вивальди_ВВ_12кВ_импульсная_изолятор_ПЭ_АМг3_0.3-4.5ГГц"
PK = libpath.pkg_dir(NAME)
FM = V / "Итоговая_модель_CST_G8"
M = json.loads((V / "runs" / "G8_fillet" / "metrics.json").read_text(encoding="utf-8"))


def cp(src, dst):
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


def main():
    if PK.exists():
        shutil.rmtree(PK)
    D = {k: PK / k for k in ("01_STEP", "02_CST", "03_Чертежи", "04_Характеристики", "06_Отчёты")}
    for d in D.values():
        d.mkdir(parents=True)
    # 01 STEP
    cp(V / "_stepx" / "g8_all.stp", D["01_STEP"] / "Vivaldi_12kV_G8_модель.stp")
    (D["01_STEP"] / "README.txt").write_text(
        "STEP AP214 из CST 2026 - все тела расчётной модели G8 (лапы с кантами, блок изолятора, трубка балуна, кабель\n"
        "RG-213 с жилой/изоляцией/оплёткой, ферриты). Для изготовления пользоваться КД (03_Чертежи) и DXF 1:1.\n",
        encoding="utf-8")
    # 02 CST
    shutil.copy2(FM / "Vivaldi_12kV_G8.cst", D["02_CST"] / "Vivaldi_12kV_G8.cst")
    shutil.copytree(FM / "Vivaldi_12kV_G8", D["02_CST"] / "Vivaldi_12kV_G8", ignore=shutil.ignore_patterns("Temp", "*.lok"))
    cp(FM / "Vivaldi_12kV_G8_CST2024.bas", D["02_CST"] / "Vivaldi_12kV_G8_CST2024.bas")
    cp(FM / "README.txt", D["02_CST"] / "README.txt")
    sc = D["02_CST"] / "скрипты"
    for f in ("vivlib.py", "vivfeed.py", "g8.json", "make_final_model.py", "check_bas.py", "export_step_g8.py",
              "drawings_gost.py", "drawings_simple.py", "make_zapiska.py", "make_package_viv12.py"):
        if (V / f).exists():
            cp(V / f, sc / f)
    # 03 Чертежи: ЕСКД + наглядный
    G = V / "Чертежи_ГОСТ"
    for f in G.iterdir():
        if f.is_file():
            cp(f, D["03_Чертежи"] / f.name)
    shutil.copytree(G / "DXF_1-1", D["03_Чертежи"] / "DXF_1-1")
    S = V / "Чертёж_простой"
    cp(S / "Вивальди_12кВ_простой_чертёж.pdf", D["03_Чертежи"] / "Наглядный_чертёж.pdf")
    for i, f in enumerate(sorted(S.glob("Лист_*.png")), 1):
        cp(f, D["03_Чертежи"] / ("Наглядный_лист%d_%s" % (i, f.name.split("_", 2)[2])))
    rd = (D["03_Чертежи"] / "README.txt")
    rd.write_text(rd.read_text(encoding="utf-8") + "\nНАГЛЯДНЫЙ ЧЕРТЁЖ (не ГОСТ, дополнение): Наглядный_чертёж.pdf + Наглядный_лист1..4_*.png -\n"
                  "общий вид и состав, устройство и сборка, высокое напряжение, характеристики.\n", encoding="utf-8")
    # 04 Характеристики
    R = V / "report"
    for f in ("КСВН_G8_и_статья.png", "ДН_G8_fillet.png", "pics_final_G8.png", "pics_throat_field.png"):
        if (R / f).exists():
            cp(R / f, D["04_Характеристики"] / f)
    # 06 Отчёты
    for f in ("Технический_отчёт_Вивальди_12кВ_сравнение.docx", "Записка_Вивальди_12кВ.docx", "Записка_Вивальди_12кВ.pdf"):
        if (R / f).exists():
            cp(R / f, D["06_Отчёты"] / f)
    if (R / "_check" / "Технический_отчёт_Вивальди_12кВ_сравнение.pdf").exists():
        cp(R / "_check" / "Технический_отчёт_Вивальди_12кВ_сравнение.pdf", D["06_Отчёты"] / "Технический_отчёт_Вивальди_12кВ_сравнение.pdf")
    # Паспорт
    P = M["params"]
    T = ["ПАСПОРТ. Антенна Вивальди высоковольтная 12 кВ (наносекундные импульсы), МГТУ.464656.101, вариант G8.",
         "Разработка 10-14.10.2026 (CST Studio Suite 2026). Прототип - Pantoja et al. (препринт и журнальная версия).",
         "",
         "1. НАЗНАЧЕНИЕ. Излучение коротких импульсов амплитудой до 12 кВ (вход 50 Ом, кабель RG-213 / РК 50-7-11).",
         "",
         "2. ХАРАКТЕРИСТИКИ (расчёт; образец не изготавливался, измерений и ВВ-испытаний не было)",
         "   Полоса                        0,3-4,5 ГГц",
         "   КСВН, макс. / средний          2,01 / 1,26 (не более 1,5 на 93 % полосы)",
         "   Усиление на оси, дБи           3,1 / 6,3 / 7,2 / 9,2 / 9,5 / 11,2 / 12,0 на 0,3 / 0,5 / 1 / 2 / 3 / 4 / 4,5 ГГц",
         "   Поле в воздухе при 12 кВ       не более 1,8 кВ/мм (запас не менее 2,1 к норме для нс-импульсов)",
         "   Сравнение с прототипом         06_Отчёты (технический отчёт ГОСТ 7.32 и записка)",
         "",
         "3. КОНСТРУКЦИЯ: лапы АМг3 3 мм с кантами ПЭ Ø7 на кромках щели; изолятор горловины ПЭ-500 (корпус + крышка,",
         "   стыки на компаунде под вакуумом); ввод кабеля по оси; балун - латунная трубка Ø7,8/7,3 с прямым вырезом;",
         "   3 ферритовых сердечника на кабеле; кронштейн СТЭФ; обтекатель ПК 2 мм (только для улицы).",
         "   Габарит 633 × 772 × 33 мм (без кабеля и обтекателя), масса в сборе около 2,2 кг.",
         "",
         "4. ФАЙЛЫ",
         "   01_STEP - модель всех тел; 02_CST - проект CST 2026 с результатами + макрос для CST 2024 (проверен: те же 9 тел",
         "   и объём) + скрипты; 03_Чертежи - КД по ЕСКД МГТУ.464656.101 (спецификация, СБ, 7 деталей, DXF 1:1) и наглядный",
         "   чертёж; 04_Характеристики - КСВН (с прототипом), ДН, вид модели, поле в горловине; 06_Отчёты - технический",
         "   отчёт (docx/pdf) и записка для ознакомления.",
         "",
         "5. ПАРАМЕТРЫ МОДЕЛИ: " + ", ".join("%s=%s" % (k, ("%g" % v).replace(".", ","))
                                             for k, v in sorted(P.items()) if isinstance(v, (int, float)) and not isinstance(v, bool)),
         "",
         "6. ОТКРЫТЫЕ ВОПРОСЫ: ВВ-испытание до 24 кВ - типовое или приёмо-сдаточное; трубка 7,3H9 - расточить по реальному",
         "   кабелю; изготовить образец, измерить КСВН/ДН/импульс, провести ВВ-испытания ступенями."]
    (PK / "ПАСПОРТ.txt").write_text("\n".join(T) + "\n", encoding="utf-8")
    n = sum(1 for f in PK.rglob("*") if f.is_file())
    big = [(f.name, f.stat().st_size // 10 ** 6) for f in PK.rglob("*") if f.is_file() and f.stat().st_size > 9.5e7
           and "Result" not in f.parts]
    print("пакет:", PK, "файлов", n, "крупнее 95 МБ вне Result:", big)


if __name__ == "__main__":
    main()

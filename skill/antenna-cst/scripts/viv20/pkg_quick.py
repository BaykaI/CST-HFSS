# -*- coding: utf-8 -*-
"""Быстрая выкладка: итоговые размеры и проект CST Вивальди варианта 20 в пакет библиотеки «Антенны в продакшн»."""
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, r"C:\WORK\gostlib")
import libpath  # noqa: E402

NAME = "Вивальди_экспоненциальная_FR4_160x223_1.20-1.78ГГц_1.5ГГц"
PKG = libpath.pkg_dir(NAME)
SRC = Path(r"C:\WORK\viv20\runs\f20_fdx")
CST = PKG / "02_CST"
CST.mkdir(parents=True, exist_ok=True)
nm = "Вивальди_L_вариант20"
skip = lambda d, names: [n for n in names if n.startswith("SolCoef") or n == "FieldSetFile.fsf" or n.endswith(".lok")
                         or n in ("Temp", "ModelCache")]
shutil.copy2(SRC / "f20_fdx.cst", CST / (nm + ".cst"))
if (CST / nm).exists():
    shutil.rmtree(CST / nm)
shutil.copytree(SRC / "f20_fdx", CST / nm, ignore=skip)
P = json.load(open(r"C:\WORK\viv20\v20_final.json", encoding="utf-8"))["P"]
M = json.load(open(SRC / "metrics.json", encoding="utf-8"))
out = dict(
    описание="Печатная антенна Вивальди L-диапазона, вариант 20: FR4, экспоненциальный раскрыв, переход полосок-щель "
             "с круглым резонатором и радиальным шлейфом, двухсекционная согласующая цепь на полосковой линии. Размеры в мм.",
    параметры=P,
    результат=dict(решатель="CST FD, тетраэдры, плотная адаптация (fdx)", K_стU_макс_в_1312_1688МГц=round(M["vswr_max_band"], 3),
                   полоса_K_стU_1_7_ГГц=[round(v, 4) for v in M["band17"]], КУ_дБи=M["gmax_dbi"],
                   КПД_излучения_и_полный=M["eff"]),
    обозначения=dict(B="ширина платы", Lb="длина платы", h="толщина FR4", s="ширина щели", Rc="радиус резонатора",
                     yc="центр резонатора по y", y0="начало раскрыва", Wa="ширина раскрыва", R="коэффициент раскрыва, 1/мм",
                     w="ширина линии 50 Ом", xl="x вертикального участка линии", yx="y пересечения линии со щелью",
                     xs="вынос шлейфа за щель", rs="радиус шлейфа", ast="угол шлейфа, град",
                     lp="линия от порта до цепи", w2_l2="первая секция цепи", w1_l1="вторая секция цепи"))
(CST / "итоговые_размеры.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
print(PKG)
print(sum(f.stat().st_size for f in CST.rglob("*") if f.is_file()) / 1e6, "МБ")

# -*- coding: utf-8 -*-
"""Чертёж тройника 14,3 ГГц v3 (куб 35), корпус МГТУ.731146.162 (тройник МГТУ.468518.161), 3 листа A3 по ЕСКД (C:\\WORK\\gostlib\\eskd.py +
C:\\WORK\\tees_pkg\\eskd_tees.py): лист 1 (форма 1) - виды граней, ТТ; лист 2 (форма 2а) - сечения А–А (Z = 17,5) и
Б–Б (Y = 15); лист 3 (форма 2а) - сечение В–В (X = 17,695), выносной элемент Г (штыри), таблица элементов полости.
Размеры - из параметров итогового проекта CST (Parameters.json), координаты от угла куба.
  drawings.py -> C:\\WORK\\tees_pkg\\t143\\draw\\ (PDF, PNG, DXF) + check.txt (наезды)"""
import json
import sys
from pathlib import Path

sys.path.insert(0, r"C:\WORK\tees_pkg")
from eskd_tees import E, View, cut_line, white, axes_icon, finish, f2  # noqa: E402,F401

OUT = Path(r"C:\WORK\tees_pkg\t143\draw")
OUT.mkdir(exist_ok=True)
PRJ = Path(r"C:\WORK\tee5\final143c\m40_L10\Model\Parameters.json")
P = {p["name"]: float(p["value"]) for p in json.load(open(PRJ, encoding="utf-8"))["parameters"]}

# ---------------------------------------------------------------- геометрия в координатах от угла куба
C = P["cube"]
OX, OY, OZ = C / 2 - P["a"] / 2, C / 2 - P["b"] / 2, C / 2          # перенос: модель CST -> угол куба
y0, y1 = OY + (P["b"] - P["yV"]) / 2, OY + (P["b"] + P["yV"]) / 2   # пол и потолок центральной секции
xW0 = OX + P["xV"]                       # начало окна
xH0 = OX + P["xV"] + P["xV2"]            # начало Н-плеча
G = dict(
    side=(OX, OX + P["a"], OY, OY + P["b"]),                        # X, Y отверстия боковых плеч
    core=(OX, xW0, y0, y1, OZ - P["zV"] / 2, OZ + P["zV"] / 2),
    win=(xW0, xH0, y0, y1, OZ - P["zV2"] / 2, OZ + P["zV2"] / 2),
    harm=(xH0, C, OY, OY + P["b"], OZ - P["a"] / 2, OZ + P["a"] / 2),
    estep=(OX + P["a"] / 2 - P["xV3"] / 2, OX + P["a"] / 2 + P["xV3"] / 2, y1, y1 + P["yV3"], OZ - P["zV3"] / 2, OZ + P["zV3"] / 2),
    earm=(OX, OX + P["a"], y1 + P["yV3"], C, OZ - P["b"] / 2, OZ + P["b"] / 2),
    block=(OX, OX + P["x2"], y0, OY + P["h2"], OZ - P["z2"] / 2, OZ + P["z2"] / 2),
    hstep=(xH0, xH0 + P["ls"], OY, OY + P["hs"], OZ - P["a"] / 2, OZ + P["a"] / 2),
)
POST1 = dict(x=OX + P["x1"], z=OZ, r=P["r1"], ya=y0, yb=OY + P["h1"])
CP1 = dict(x=OX + P["xc"], z=OZ, r=P["rc1"], ya=y0, yb=y0 + P["dh1"])
CP2 = dict(x=OX + P["xc"], z=OZ, r=P["rc2"], ya=y0 + P["dh1"], yb=y0 + P["dh1"] + P["dh2"])

# ---------------------------------------------------------------- основная надпись
# обозначения ГОСТ 2.201 (блок 161-169 семейства tees, ПРАВИЛА_КД.md): тройник двойной 468518, корпус-куб 731146
TEE_CODE = "МГТУ.468518.161"          # Тройник волноводный двойной 14,3 ГГц (изделие из одной детали)
TITLE = "Корпус тройника\nволноводного 14,3 ГГц"
CODE = "МГТУ.731146.162"
MAT = "Латунь Л63 ГОСТ 15527-2004"
VOL_METAL = 36751.76          # мм³, CST (Solid.GetVolume куба с полостью)
MASS = E.num(VOL_METAL * 8.5e-6, 2)               # кг, латунь Л63 8,5 г/см³
MASS_D16 = E.num(VOL_METAL * 2.78e-6, 2)          # кг, Д16Т 2,78 г/см³
NSHEETS = "3"
PDF_NAME = "Чертежи_Тройник_14.3ГГц_куб35.pdf"
SHEET_NAMES = ("Лист1_Общий_вид", "Лист2_Разрезы_А-А_Б-Б", "Лист3_Разрез_В-В_элемент_Г")   # 14.11: сечения -> разрезы (видимые рёбра)
STALE = ("Лист3_Сечение_В-В_элемент_I", "Лист2_Сечения_А-А_Б-Б", "Лист3_Сечение_В-В_элемент_Г")          # прежние имена (до ЕСКД), удаляются из OUT
LOG = []

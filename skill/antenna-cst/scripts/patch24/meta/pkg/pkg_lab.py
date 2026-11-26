# -*- coding: utf-8 -*-
r"""Методические указания к лабораторной работе «Метаповерхности над патч-антенной круговой поляризации».

  pkg_lab.py <kit.json> <папка вывода> [--chars характеристики.json] [--sample <папка изготовленного образца>]
             [--log журнал.txt] [--work <папка рисунков>] [--pages] [--draft] [--no-pdf]

Пишет в папку вывода DOCX и PDF (A4, 10-24 страницы): 1 цель; 2 краткая теория (Г, K_стU, потери рассогласования,
КНД и КУ; поляризация, КЭ и их измерение вращением линейной антенны; две моды патча и условие КП, направление вращения;
метаповерхность над патчем и её механизмы; сводная таблица главных величин свойств МП рядом с патчем; подраздел на
каждую МП набора, тексты о механизме строятся из подгонки мод, полос и КЭ); 3 объект исследования и макет (состав,
крепление, сборка ярусами, ориентация, переворот платы);
4 оборудование и меры безопасности; 5 порядок выполнения (опыт 1 K_стU; опыт 2 поляризация подгонкой P(ψ) по всей
частотной характеристике, полный оборот у патча для оценки юстировки, дальняя зона по таблице для реальных антенн,
оценка погрешности от переотражений, развязки и несоосности, окно стробирования по звону антенны; опыт 3 КУ сравнением
и разностью ΔG, ДН суммы R + L); 6 ожидаемые результаты расчёта по каждой МП, неопределённость по разнице сеток (у патча
без МП по прогону библиотеки патча той же модели) и сравнение с измеренным K_стU изготовленного патча; 7 содержание
отчёта; 8 контрольные вопросы; список литературы; приложение А с ответами для преподавателя.

Все числа берутся при генерации: характеристики из словаря pkg_mpdata (файл --chars, если он построен по тем же
данным, иначе тот же расчёт в памяти), геометрия патча и плат из того же словаря и mslib, частоты и добротности мод u
и v подгонкой двухмодовой модели к полю расчёта в зените, ширина луча суммы R + L по сечениям ДН прогонов, оценка
неопределённости по прогонам тех же моделей на другой сетке (папка прогонов МП, для патча без МП и папка прогонов
библиотеки патча), окно стробирования по добротностям мод, влияние несоосности по сечениям ДН, крепление по
pkg_mpdata.mount_info, измеренный K_стU из оцифровки в папке изготовленного образца (--sample, иначе
05_Изготовленный_образец пакета патча на Рабочем столе, только чтение; без неё раздел сравнения пишется без измерения,
код 1). Рисунки: графики в стиле пакета (pkg_plots), разнесённый вид наглядного листа (pkg_simple.exploded_scene), фото
образца, приведённое к виду сверху по калибровке снимка (PHOTO_CAL), свои схемы.

МП набора может состоять из одной, двух или трёх плат (в параметрах МП вложенные словари low, нижняя плата, и top2,
третья плата над основной). Платы, их имена («нижняя», «средняя», «верхняя»), обозначения и ярусы втулок берутся из
pkg_mpdata (boards[] характеристик, layers описания платы, mount.tiers), описание конструкции, рисунок плат (виды
сверху и вид сбоку каждой МП в одном масштабе), разнесённый вид, порядок сборки и таблицы строятся по числу плат.
Если высота платы не набирается из стандартных втулок, в тексте прямо сказано о подрезке втулки.

--chars как у других генераторов пакета: файл берётся, если его отпечаток совпадает, иначе характеристики считаются
заново и файл перезаписывается (держать его в служебной папке вне пакета). Необязательный раздел описания набора
"lab": {"compiler": составитель, "faculty": факультет, "department": кафедра, "udc": УДК} заполняет титульный лист
(без него строка составителя пустая, факультет, кафедра и УДК по умолчанию из DEPT и UDC).

Вёрстка: Times New Roman 12, поля 30/15/20/20 мм, формулы Word (OMML) с номерами, рисунки и таблицы с подписями по
ГОСТ, номера рисунков, таблиц, формул и ссылок на литературу в порядке появления (два прохода сборки). Шапки таблиц без
переноса внутри слова (кегль подбирается по метрикам Times New Roman), в тексте автоматический перенос по-русски (кроме
заголовков, подписей и шапок). После выгрузки PDF ищутся пустоты внизу страниц перед рисунком или таблицей: рисунок,
который почти помещается, уменьшается (не меньше 0,9 ширины), иначе рисунок или таблица пропускает вперёд себя следующие
абзацы своего подраздела (абзац перед формулой от неё не отрывается), до FIT_ITER проходов. Свойства DOCX (название,
автор) задаются явно, Word при выгрузке PDF документ не пересохраняет. Следы шаблона python-docx (миниатюра первой
страницы, customXml) в пакет не пишутся, docProps/app.xml после выгрузки PDF переписывается по статистике Word (число
страниц, слов, знаков, версия Word, организация).

Нужен python-docx: если его нет в текущем Python (Python CST), скрипт перезапускается системным Python, где он есть.
PDF делает Word через COM (отдельный экземпляр), --pages дополнительно сохраняет страницы PDF в PNG в папке рисунков.
Рисунки пишутся во временную папку (с --work в указанную и остаются). Код выхода: 0; 1 замечания (страниц вне 10-24,
нет данных образца, слова шапки шире столбца); 2 ошибки сборки набора (без --draft файлы не пишутся, с --draft
пишется пробный выпуск с пометкой на титуле), ошибки проверки текста (длинное тире, « - », КСВН, служебные сведения,
десятичная точка) или нет PDF. Служебные сведения (теги прогонов, пути, источник чисел, ход вёрстки) только в журнале
--log."""
import datetime
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
OUT_DOCX = "Методические_указания_МП_над_патчем_КП.docx"
PAGES_OK = (10, 24)       # набор из МП в две и три платы: рисунок плат с видами сбоку и таблица свойств добавляют объём


# ====================================================================== python-docx: перезапуск системным Python
def _python_candidates():
    c = []
    for nm in ("python", "python3"):
        p = shutil.which(nm)
        if p and "WindowsApps" not in p:
            c.append([p])
    base = Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "Python"
    if base.exists():
        for d in sorted(base.glob("Python3*"), reverse=True):
            if (d / "python.exe").exists():
                c.append([str(d / "python.exe")])
    p = shutil.which("py")
    if p:
        c.append([p, "-3"])
    out, seen = [], set()
    for x in c:
        k = os.path.normcase(x[0])
        if k not in seen and os.path.normcase(sys.executable) != k:
            seen.add(k)
            out.append(x)
    return out


def ensure_docx(argv):
    try:
        import docx  # noqa: F401
        import win32com.client  # noqa: F401
        return
    except ImportError:
        pass
    if os.environ.get("PKG_LAB_REEXEC"):
        print("ОШИБКА: нет python-docx или pywin32 и после перезапуска")
        sys.exit(2)
    env = dict(os.environ, PKG_LAB_REEXEC="1", PYTHONIOENCODING="utf-8")
    for exe in _python_candidates():
        try:
            ok = subprocess.run(exe + ["-c", "import docx, numpy, scipy, matplotlib, win32com.client"],
                                capture_output=True, env=env, timeout=120).returncode == 0
        except (OSError, subprocess.SubprocessError):
            ok = False
        if ok:
            print("python-docx нет в %s, перезапуск: %s" % (sys.executable, " ".join(exe)))
            sys.stdout.flush()
            sys.exit(subprocess.call(exe + [str(Path(__file__).resolve())] + argv[1:], env=env))
    print("ОШИБКА: не найден Python с python-docx, numpy, scipy, matplotlib и pywin32")
    sys.exit(2)


if __name__ == "__main__":
    ensure_docx(sys.argv)

import numpy as np  # noqa: E402
import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Arc, Circle, Ellipse, FancyArrowPatch, Patch, Polygon, Rectangle  # noqa: E402
from matplotlib.ticker import FixedLocator, MaxNLocator, MultipleLocator  # noqa: E402

sys.path.insert(0, str(HERE))
import pkg_mpdata as D  # noqa: E402
import pkg_plots as GP  # noqa: E402  (задаёт стиль графиков пакета)
import pkg_passport as PS  # noqa: E402
import pkg_simple as SM  # noqa: E402

from docx import Document  # noqa: E402
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT  # noqa: E402
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK  # noqa: E402
from docx.oxml import OxmlElement, parse_xml  # noqa: E402
from docx.oxml.ns import qn  # noqa: E402
from docx.shared import Cm, Mm, Pt, RGBColor  # noqa: E402

fk, fg, fmhz = D.fk, D.fg, D.fmhz
C_MMGHZ = PS.C_MMGHZ
INK, INK2, MUTED, AXIS, BANDC = GP.INK, GP.INK2, GP.MUTED, GP.AXIS, GP.BANDC
BASEC = D.BASE_COLOR
CU, CUE = "#c98a2b", "#7a4c10"
FR4C, FR4E = "#dfe8d2", "#6c8a4d"
NYC, NYE = "#f4f1ea", "#8d897c"
DPI = 220
TW_CM = 16.5                                  # ширина текста: A4 минус поля 30 и 15 мм
FONT = "Times New Roman"
LINE = 1.0                                    # межстрочный интервал основного текста
NBSP, THIN, NBHY, MINUS = "\u00a0", "\u2009", "\u2011", "\u2212"
VOID_PT = 60.0                                # пустота внизу страницы перед рисунком или таблицей, которую надо
#                                               заполнить, пт (около четырёх строк текста)
LINE_PT = 16.0                                # высота строки основного текста, пт (оценка для переноса абзаца)
SPLIT_LINES = (5, 3)                          # абзац не короче 5 строк может начаться в пустоте, если в ней 3 строки
TAIL_PT = 200.0                               # последняя страница (приложение) короче этого: хвост поджимается
ANS_SIZE = (11.0, 10.0, 0.5)                  # кегль ответов приложения: обычный, наименьший, шаг поджатия
LEAD_MAX = 260                                # абзац длиннее (знаков) не держится с формулой после него
FIT_ITER = 5                                  # проходов заполнения пустот
STEP_PSI = 15                                 # шаг поворота линейной антенны в опыте 2, град (0...180 - шаг)
MEAS_PROM = 0.02                              # значимость минимума измеренной кривой (оцифровка экрана)
FIT_OK = 0.05                                 # невязка двухмодовой модели, при которой частоты мод приводятся
REFL_DB = (-20.0, -30.0)                      # уровни переотражений для оценки погрешности КЭ, дБ
XPOL_DB = (-25.0, -30.0)                      # поляризационная развязка вспомогательной антенны для оценки, дБ
H_ANT = 1.0                                   # высота антенн над полом в опытах 2 и 3 (задержка отражения от пола), м
GATE_NTAU = 5                                 # окно стробирования не короче GATE_NTAU постоянных времени звона Q/(πf)
GATE_STEP = 5                                 # окно округляется вверх до кратного GATE_STEP нс (рекомендуется до + шаг)
OFFAXIS_DEG = (3.0, 5.0)                      # отклонение направления от оси антенны для оценки юстировки, град
N_REP = 3                                     # повторов ΔG в опыте 3 (при недостатке времени на один меньше)
T_EXP = dict(e1=30, e1_more=5, e2=25, e2_full=40, e3_one=30, e3_two=(45, 60), e3_three=(60, 75), e4=20)
# время опытов, мин: e1 на весь опыт 1 (e1_more на каждую МП из трёх плат), e3 на одну МП из одной, двух и трёх плат,
# e4 на одно сечение ДН
DN_STEP = 5                                   # шаг поворота исследуемой антенны по θ в опыте 4, град
DN_SPAN = 90                                  # ДН снимают в секторе θ от -DN_SPAN до +DN_SPAN, град
DN_FIT_DB = -4.0                              # парабола для ширины луча строится по точкам ДН выше этого уровня, дБ
FERRITE_GHZ = 1.0                             # обычные защёлки из NiZn феррита работают примерно до этой частоты, ГГц
COMPANY = "МГТУ им. Н. Э. Баумана"             # организация в свойствах DOCX
G_ND = 2                                      # знаков у КУ и КНД, дБи (сетка даёт 0,04 дБ, разности по напечатанному)
AUX = (("полуволновый вибратор", None), ("рупор, раскрыв 150 мм", 150.0), ("рупор, раскрыв 250 мм", 250.0))
REF_HORNS = (150.0, 250.0)                    # эталонные рупоры опыта 3 (наибольший размер раскрыва), мм
NBRIG = (2, 3)                                # студентов в бригаде
DEPT = ("Факультет «Радиоэлектроника и лазерная техника»", "Кафедра «Радиоэлектронные системы и устройства»")
UDC = "621.396.67"
AUTHOR = "Кафедра «Радиоэлектронные системы и устройства» МГТУ им. Н. Э. Баумана"
TITLE = "Метаповерхности над патч-антенной круговой поляризации"
SAMPLE_DEF = (Path.home() / "Desktop" / "Антенны в продакшн" / "Патчи" /
              "Патч_КП_правая_срезанные_углы_воздух_2платы_FR4_2.4-2.5ГГц_2.45ГГц" / "05_Изготовленный_образец")
# калибровка фото образца сверху: (имя, ширина, высота, байт) -> [(пиксель снимка, угол стойки (знак x, знак y))];
# стойки стоят в точках (±corner; ±corner) платы патча, ключ на оси y. Другой снимок: фото без приведения к виду сверху.
PHOTO_CAL = {("01_Патч_сверху.jpg", 2400, 1800, 608566): [((427, 237), (1, 1)), ((1635, 233), (1, -1)),
                                                         ((489, 1429), (-1, 1)), ((1946, 1428), (-1, -1))]}

plt.rcParams.update({"font.size": 8.2, "axes.titlesize": 8.4, "axes.labelsize": 8.2, "xtick.labelsize": 7.6,
                     "ytick.labelsize": 7.6, "legend.fontsize": 7.6})


# ====================================================================== форматирование
NODATA = "нет расчёта"


def fc(x, nd=2):
    """Число с десятичной запятой, половина округляется вверх, как D.rhu (1,125 -> 1,13); None/nan -> «-»."""
    if x is None:
        return "-"
    try:
        xf = float(x)
    except (TypeError, ValueError):
        return str(x)
    if not math.isfinite(xf):
        return "-"
    q = Decimal(repr(xf)).quantize(Decimal(1).scaleb(-nd), rounding=ROUND_HALF_UP)
    s = format(q, "f")
    if s.lstrip("-").strip("0.") == "":
        s = s.lstrip("-")
    return s.replace(".", ",")


def sg_txt(x, nd=2):
    """Число в тексте со знаком минус (знак U+2212 ставит rich), положительное без знака."""
    return NODATA if x is None else fc(x, nd)


def fthr(v, thr, nd=2):
    """Значение рядом с порогом: если при nd знаках оно совпало бы с порогом, ещё один знак («0,697»)."""
    if v is None:
        return NODATA
    s = fc(v, nd)
    if s == fc(thr, nd) and abs(float(v) - float(thr)) > 1e-9:
        return fc(v, nd + 1)
    return s


def side_thr(v, thr):
    """«ниже порога» / «выше порога» для значения у порога (иначе пусто)."""
    if v is None or fc(v, 2) != fc(thr, 2) or abs(float(v) - float(thr)) <= 1e-9:
        return ""
    return ", %s порога" % ("ниже" if v < thr else "выше")


def rd(a, b, nd=1):
    """Разность a - b по неокруглённым значениям (сравнение с порогами, допуски); None, если одного из значений нет.
    Разности, которые печатаются рядом с самими значениями, считает rdp. nd оставлен для совместимости вызовов."""
    if a is None or b is None:
        return None
    return float(a) - float(b)


def rnd(x, nd):
    """Значение так, как его печатает fc(x, nd) (половина вверх)."""
    return float(Decimal(repr(float(x))).quantize(Decimal(1).scaleb(-nd), rounding=ROUND_HALF_UP))


def rdp(a, b, nd):
    """Разность a - b по напечатанным значениям (округлённым до nd знаков, как fc): число в тексте сходится с
    вычитанием чисел, стоящих рядом. None, если одного из значений нет."""
    if a is None or b is None:
        return None
    return rnd(a, nd) - rnd(b, nd)


def pol_factor_db(e):
    """Поправка формулы (14) от КУ по обеим поляризациям к КУ правой КП: 10lg((1 + КЭ)²/(2(1 + КЭ²))), дБ."""
    e = float(e)
    return 10 * math.log10((1 + e) ** 2 / (2 * (1 + e * e)))


def narrower(pairs):
    """Сужение луча по парам (без МП, с МП) в сечениях φ = 0° и 90° по напечатанным градусам: «уже на 3° и 6°»."""
    ds = [rdp(b_, m_, 0) for b_, m_ in pairs]
    if all(d >= 0 for d in ds):
        return "уже на %s° и %s°" % tuple(fc(d, 0) for d in ds)
    if all(d <= 0 for d in ds):
        return "шире на %s° и %s°" % tuple(fc(-d, 0) for d in ds)
    return "меняется на %s° и %s°" % tuple(fc(-d, 0) for d in ds)


def dsign(x, nd=1, unit="дБ"):
    """Изменение в тексте: «на 1,2 дБ больше» / «на 0,4 дБ меньше»."""
    if x is None:
        return NODATA
    return "на %s %s %s" % (fc(abs(x), nd), unit, "больше" if x >= 0 else "меньше")


def shift_words(x, unit="МГц", nd=0):
    """Сдвиг частоты словами: «на 8 МГц вверх» / «на 17 МГц вниз» / «не сдвигается»."""
    if x is None:
        return NODATA
    if fc(abs(x), nd) in ("0", "0,0"):
        return "почти не сдвигается"
    return "на %s %s %s" % (fc(abs(x), nd), unit, "вверх" if x > 0 else "вниз")


def mhz_int(f):
    return int(D.rhu(float(f) * 1000))


def seg_edges(s):
    """Края участка полосы в МГц, как напечатаны в паспорте (pkg_mpdata.seg_mhz: одно округление точного края)."""
    return D.seg_mhz(s)


def trio(dct, ref, nd=2, thr=None):
    """Значения на опорных частотах «1,29 / 1,10 / 1,07»; у порога thr ещё один знак."""
    out = []
    for q in ref:
        v = (dct or {}).get(fk(q))
        out.append(NODATA if v is None else (fthr(v, thr, nd) if thr is not None else fc(v, nd)))
    return " / ".join(out)


def ghz_list(ref):
    return " / ".join(fc(q, 2) for q in ref)


def band_cell(b, short=False, unit=False, edge="край расчёта"):
    """Полоса из словаря pkg_mpdata.band_rule: «2377-2607 (230 МГц, 9,2 %)», «нет, ближайшая 2340-2445».
    unit: «2377-2607 МГц (230 МГц)» для текста; edge: слово для полосы, упёршейся в край данных."""
    if b is None:
        return NODATA
    u = " МГц" if unit else ""
    a = b.get("at_f0")
    if a:
        par = "%d МГц" % a["mhz"]
        if a.get("pct") is not None and not short:
            par += ", %s %%" % fc(a["pct"], 1)
        t = "%d-%d%s (%s)" % (seg_edges(a) + (u, par.replace(" ", NBSP)))   # скобка не рвётся
        if a.get("lo_open") or a.get("hi_open"):
            t += ", " + edge
        if b["overlap_mhz"] < b["band_mhz"]:
            t += ", в рабочей полосе %d из %d%s" % (b["overlap_mhz"], b["band_mhz"], u)
        return t
    n = b.get("nearest")
    if n:
        t = "нет, ближайшая %d-%d%s" % (seg_edges(n) + (u,))
        if b["overlap_mhz"]:
            t += ", в рабочей полосе %d из %d%s" % (b["overlap_mhz"], b["band_mhz"], u)
        return t
    return "нет"


NUMW = {2: "два", 3: "три", 4: "четыре"}
POS_W = ("положение", "положения", "положений")
REC_W = ("запись", "записи", "записей")
NUM_GEN = {1: "одной", 2: "двух", 3: "трёх", 4: "четырёх", 5: "пяти", 6: "шести", 7: "семи", 8: "восьми"}
NUM_BOARDS = {1: "одна плата", 2: "две платы", 3: "три платы", 4: "четыре платы", 5: "пять плат", 6: "шесть плат",
              7: "семь плат", 8: "восемь плат"}


def seg_of(b):
    """Участок полосы из pkg_mpdata.band_rule: содержащий f0, иначе ближайший, иначе None."""
    if not b:
        return None
    return b.get("at_f0") or b.get("nearest")


def seg_txt(s):
    return "%d-%d МГц (%d МГц)" % (seg_edges(s) + (s["mhz"],))


def seg_mid(s):
    return sum(seg_edges(s)) / 2.0


def bw_short(b):
    """Полоса для текста ответа: «67 МГц (2408-2475 МГц)» или «нет»."""
    a = (b or {}).get("at_f0")
    if not a:
        return "нет"
    return "%d МГц (%d-%d МГц)" % ((a["mhz"],) + seg_edges(a))


def band_sent(name, bm, bb, low=False):
    """Предложение о полосе с платой и без МП: «полоса K_стU ≤ 1,4 с платой 2328-2562 МГц (234 МГц), без МП ...»;
    если с платой полосы, содержащей f0, нет, «полосы ..., содержащей f0, с платой нет (ближайшая ...)»."""
    def part(b, full=True):
        if b.get("at_f0"):
            a = b["at_f0"]
            if full:
                return band_cell(b, True, True)
            return "%d-%d МГц (%d МГц)" % (seg_edges(a) + (a["mhz"],))
        n = b.get("nearest")
        if not n:
            return "нет"
        t = "нет (ближайшая %d-%d МГц" % seg_edges(n)
        if b["overlap_mhz"] and full:
            t += ", в рабочей полосе %d из %d МГц" % (b["overlap_mhz"], b["band_mhz"])
        return t + ")"
    if bm.get("at_f0"):
        s = "полоса %s с платой %s, без МП %s." % (name, part(bm), part(bb, False))
    else:
        s = "полосы %s, содержащей %s, с платой %s, без МП %s." % (name, F0S, part(bm), part(bb, False))
    return s if low else cap(s)


def mins_cell(K, sep="\n"):
    ms = [m for m in K["minima"] if m["K"] < D.K_THR[-1]]
    if not ms:
        g = K["global_min"]
        return "нет ниже %s, наименьший %s на %s" % (fc(D.K_THR[-1], 0), fc(g["K"], 2), fmhz(g["f"]))
    return sep.join("%s на %s" % (fc(m["K"], 2), fmhz(m["f"])) for m in ms)


def cap(s):
    return s[:1].upper() + s[1:] if s else s


def plain(text):
    """Текст без разметки (для проверок)."""
    t = re.sub(r"\*\*([^*]+)\*\*", r"\1", text)
    t = re.sub(r"\*([^*]+)\*", r"\1", t)
    return re.sub(r"[_^]\{([^}]*)\}", r"\1", t)


# обозначения (разметка: *курсив*, _{нижний}, ^{верхний}, **жирный**)
KST = "*K*_{стU}"
F0S = "*f*_{0}"
FC = "*f*_{ц}"                     # центр пары мод √(f_u f_v)
FU, FV, QU, QV = "*f*_{u}", "*f*_{v}", "*Q*_{u}", "*Q*_{v}"
EU, EV, ER, EL = "*E*_{u}", "*E*_{v}", "*E*_{R}", "*E*_{L}"
GR, DR = "*G*_{R}", "*D*_{R}"
W05 = "2θ_{0,5р}"
PMIN, PMAX = "*P*_{min}", "*P*_{max}"
L1S, L2S = "*L*_{1}", "*L*_{2}"


# ====================================================================== OMML (формулы Word)
M_NS = "http://schemas.openxmlformats.org/officeDocument/2006/math"
W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


def _esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def m_run(text, plain_=False, size=24):
    sty = '<m:rPr><m:sty m:val="p"/></m:rPr>' if plain_ else ""
    return ('<m:r>%s<w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math"/><w:sz w:val="%d"/>'
            '<w:szCs w:val="%d"/></w:rPr><m:t xml:space="preserve">%s</m:t></m:r>' % (sty, size, size, _esc(text)))


def _is_latin(c):
    return ("a" <= c <= "z") or ("A" <= c <= "Z")


class Math:
    r"""Подмножество LaTeX -> OMML: \frac{}{}, \sqrt{}, x_{}, x^{}, \left( \right), \left| \right|, \left[ \right],
    \text{}, \lg, \arg, \quad, \cdot. Латинские буквы курсивом, остальное прямо."""

    def __init__(self, s, size=24):
        self.s, self.i, self.size = s, 0, size

    def run(self, t, plain_):
        return m_run(t, plain_, self.size)

    def group(self):
        if self.i < len(self.s) and self.s[self.i] == "{":
            self.i += 1
            out = self.seq(stop="}")
            self.i += 1
            return out
        c = self.s[self.i]
        self.i += 1
        return [self.run(c, not _is_latin(c))]

    def raw(self):
        assert self.s[self.i] == "{"
        j = self.s.index("}", self.i)
        t = self.s[self.i + 1:j]
        self.i = j + 1
        return t

    def seq(self, stop=None):
        out = []
        while self.i < len(self.s):
            c = self.s[self.i]
            if stop == "}" and c == "}":
                return out
            if stop == "right" and self.s.startswith("\\right", self.i):
                return out
            if self.s.startswith("\\,", self.i):         # тонкий пробел
                self.i += 2
                out.append(self.run(THIN, True))
                continue
            if c == "\\":
                mm = re.match(r"\\([A-Za-z]+)", self.s[self.i:])
                nm = mm.group(1)
                self.i += len(mm.group(0))
                if nm == "frac":
                    a = self.group()
                    b = self.group()
                    out.append("<m:f><m:num>%s</m:num><m:den>%s</m:den></m:f>" % ("".join(a), "".join(b)))
                elif nm == "sqrt":
                    a = self.group()
                    out.append('<m:rad><m:radPr><m:degHide m:val="1"/></m:radPr><m:deg/><m:e>%s</m:e></m:rad>'
                               % "".join(a))
                elif nm == "text":
                    out.append(self.run(self.raw(), True))
                elif nm in ("lg", "arg", "cos", "sin"):
                    # перед степенью (cos²) тонкий пробел не ставится, иначе показатель отрывается от имени функции
                    nxt = self.s[self.i] if self.i < len(self.s) else ""
                    out.append(self.run(nm if nxt == "^" else nm + THIN, True))
                elif nm == "sum":
                    out.append(self.run("∑", True))
                elif nm in ("min", "max"):
                    out.append(self.run(nm, True))
                elif nm == "quad":
                    out.append(self.run("\u2003", True))
                elif nm == "cdot":
                    out.append(self.run("\u00b7", True))
                elif nm == "left":
                    beg = self.s[self.i]
                    self.i += 1
                    inner = self.seq(stop="right")
                    self.i += len("\\right")
                    end = self.s[self.i]
                    self.i += 1
                    out.append('<m:d><m:dPr><m:begChr m:val="%s"/><m:endChr m:val="%s"/></m:dPr><m:e>%s</m:e></m:d>'
                               % (_esc(beg), _esc(end), "".join(inner)))
                else:
                    raise ValueError("формула: неизвестная команда \\%s" % nm)
                continue
            if c in "_^":
                base = out.pop() if out else self.run("", True)
                self.i += 1
                g1 = self.group()
                other = "^" if c == "_" else "_"
                if self.i < len(self.s) and self.s[self.i] == other:
                    self.i += 1
                    g2 = self.group()
                    sub, sup = (g1, g2) if c == "_" else (g2, g1)
                    out.append("<m:sSubSup><m:e>%s</m:e><m:sub>%s</m:sub><m:sup>%s</m:sup></m:sSubSup>"
                               % (base, "".join(sub), "".join(sup)))
                elif c == "_":
                    out.append("<m:sSub><m:e>%s</m:e><m:sub>%s</m:sub></m:sSub>" % (base, "".join(g1)))
                else:
                    out.append("<m:sSup><m:e>%s</m:e><m:sup>%s</m:sup></m:sSup>" % (base, "".join(g1)))
                continue
            if c == "{":
                out.append("".join(self.group()))
                continue
            self.i += 1
            if c == " ":
                continue
            out.append(self.run(c, not _is_latin(c)))
        return out

    def xml(self):
        body = "".join(self.seq())
        return ('<m:oMathPara xmlns:m="%s" xmlns:w="%s"><m:oMathParaPr><m:jc m:val="center"/></m:oMathParaPr>'
                '<m:oMath>%s</m:oMath></m:oMathPara>' % (M_NS, W_NS, body))


# ====================================================================== двухмодовая модель поля в зените
def _rho_model(p, f):
    a, ph, fu, qu, fv, qv = p
    return a * np.exp(1j * ph) * (1 + 1j * qu * (f / fu - fu / f)) / (1 + 1j * qv * (f / fv - fv / f))


def fit_modes(run, hand):
    """ρ(f) = E_v/E_u = C (1 + jQ_u(f/f_u - f_u/f)) / (1 + jQ_v(f/f_v - f_v/f)) по мониторам дальнего поля в зените.
    u вдоль длинной диагонали патча (1, hand)/√2, v вдоль диагонали срезов (1, -hand)/√2."""
    from scipy.optimize import least_squares
    o = np.argsort(run.ffq)
    f = run.ffq[o].astype(float)
    if len(f) < 7:
        return None
    ex, ey = run.Et[o, run.i0], run.Ep[o, run.i0]
    h = 1.0 if hand >= 0 else -1.0
    eu, ev = (ex + h * ey) / math.sqrt(2), (ex - h * ey) / math.sqrt(2)
    rho = ev / eu
    sc = float(np.abs(rho).mean())

    def res(p):
        d = _rho_model(p, f) - rho
        return np.concatenate([d.real, d.imag]) / sc

    best = None
    lo_b, hi_b = float(f[0]) - 0.6, float(f[-1]) + 0.8
    for fu0 in np.arange(f[0] - 0.1, f[-1] + 0.05, 0.05):
        for dfv in (0.03, 0.08, 0.15, 0.25):
            for q0 in (6.0, 12.0, 25.0):
                p0 = [sc, 0.0, fu0, q0, fu0 + dfv, q0]
                try:
                    r = least_squares(res, p0, bounds=([0.05, -np.pi, lo_b, 1.5, lo_b, 1.5],
                                                       [20, np.pi, hi_b, 200, hi_b, 200]))
                except ValueError:
                    continue
                if best is None or r.cost < best.cost:
                    best = r
    if best is None:
        return None
    a, ph, fu, qu, fv, qv = best.x
    if fv < fu:                                       # u ниже v по определению (длинная диагональ)
        pass
    resid = float(np.max(np.abs(_rho_model(best.x, f) - rho) / np.abs(rho)))
    q = math.sqrt(qu * qv)
    f0m = math.sqrt(fu * fv)

    def ke_model(ff):
        ff = np.asarray(ff, float)
        du = 1 + 1j * qu * (ff / fu - fu / ff)
        dv = 1 + 1j * qv * (ff / fv - fv / ff)
        Eu, Ev = 1 / du, a * np.exp(1j * ph) / dv
        Ex, Ey = (Eu + Ev) / math.sqrt(2), h * (Eu - Ev) / math.sqrt(2)
        s = getattr(run, "sign", 1)
        R, L = np.abs(Ex + 1j * s * Ey), np.abs(Ex - 1j * s * Ey)
        return (R - L) / (R + L)

    return dict(fu=float(fu), Qu=float(qu), fv=float(fv), Qv=float(qv), C=float(a), phC=float(np.degrees(ph)),
                resid=resid, Q=q, f0m=f0m, qd=q * (fv - fu) / f0m, f=f, rho=rho, p=best.x, ke_model=ke_model)


def ke_band_coef(thr):
    """Ширина полосы КЭ >= thr одной пары мод при Q(f_v - f_u)/f0 = 1 в долях f0/Q: sin 2χ = 2/(x² + 2)."""
    s2 = math.sin(2 * math.atan(thr))
    return math.sqrt(2.0 / s2 - 2.0)


def rho_at(run, hand, freqs):
    """Отношение составляющих поля в зените по диагоналям патча ρ = E_v/E_u на частотах freqs по мониторам дальнего
    поля расчёта (между мониторами линейная интерполяция комплексного ρ): {fk(q): (|ρ|, arg ρ в градусах)}, вне
    диапазона мониторов None. Диагонали как в fit_modes: u = (1, hand)/√2, v = (1, -hand)/√2."""
    o = np.argsort(run.ffq)
    f = run.ffq[o].astype(float)
    ex, ey = run.Et[o, run.i0], run.Ep[o, run.i0]
    h = 1.0 if hand >= 0 else -1.0
    rho = ((ex - h * ey) / math.sqrt(2)) / ((ex + h * ey) / math.sqrt(2))
    out = {}
    for q in freqs:
        if len(f) < 2 or q < f[0] - 1e-9 or q > f[-1] + 1e-9:
            out[fk(q)] = None
            continue
        r = complex(np.interp(q, f, rho.real), np.interp(q, f, rho.imag))
        out[fk(q)] = (abs(r), math.degrees(math.atan2(r.imag, r.real)))
    return out


def ke_of_rho(a, deg):
    """КЭ на оси по отношению составляющих по диагоналям: sin 2χ = 2|ρ| sin δ/(1 + |ρ|²), КЭ = tg χ."""
    s2 = max(-1.0, min(1.0, 2 * a * math.sin(math.radians(deg)) / (1 + a * a)))
    return math.tan(0.5 * math.asin(s2))


K_BANDS = ("band_%s" % fc(D.K_THR[0], 1).replace(",", "."), "band_%s" % fc(D.K_THR[1], 1).replace(",", "."))
K_BAND_THR = (fc(D.K_THR[0], 1), fc(D.K_THR[1], 0))       # полосы согласования: ключи характеристик и пороги словами


def joint_band(c):
    """Совместная полоса по общему правилу пакета (pkg_mpdata, раздел joint характеристик): участок частот, содержащий
    f0, где сразу K_стU ≤ K_THR[0] и КЭ на оси ≥ KE_THR. {lo, hi, mhz, ...} или None."""
    return ((c or {}).get("joint") or {}).get("at_f0") or None


def joint_txt(j, unit=True):
    """«2391-2527 МГц (136 МГц)» или «нет»."""
    if not j:
        return "нет"
    return ("%d-%d МГц (%d МГц)" if unit else "%d-%d (%d МГц)") % (seg_edges(j) + (j["mhz"],))


def patch_variants(sample_dir):
    """Стороны L вариантов платы патча из паспорта пакета патча (строка о том, что вариант образца не определён):
    [39.7, 40.1, 40.5] или None, если паспорта или такой строки нет (только чтение)."""
    d = Path(sample_dir) if sample_dir else SAMPLE_DEF
    try:
        txt = (d.parent / "ПАСПОРТ.txt").read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError):
        return None
    m = re.search(r"вариант\w*\s+патча\s*\(L\s*([0-9.,/ ]+)\)[^\n]*не определ", txt)
    if not m:
        return None
    try:
        v = [float(x.strip().replace(",", ".")) for x in m.group(1).split("/") if x.strip()]
    except ValueError:
        return None
    return v if len(v) >= 2 else None


def dn_sens(run, fq, err_db):
    """Чувствительность отсчёта 2θ0,5р суммы R + L к ошибке уровня: полуразность ширины луча по уровням -3 ∓ err_db
    в сечениях φ = 0 и 90° (наибольшая), град; None, если сечений нет."""
    out = None
    for p0 in (0, 90):
        c = cut3(run, fq, p0)
        if c is None:
            continue
        th, S = np.asarray(c["th"], float), np.asarray(c["S"], float)
        ws = []
        for lv in (-3.0 - err_db, -3.0 + err_db):
            i0 = int(np.argmax(S))
            lft = rgt = None
            for i in range(i0, 0, -1):
                if S[i - 1] <= lv <= S[i]:
                    lft = th[i - 1] + (lv - S[i - 1]) * (th[i] - th[i - 1]) / (S[i] - S[i - 1] or 1e-12)
                    break
            for i in range(i0, len(S) - 1):
                if S[i + 1] <= lv <= S[i]:
                    rgt = th[i] + (lv - S[i]) * (th[i + 1] - th[i]) / (S[i + 1] - S[i] or 1e-12)
                    break
            ws.append(None if None in (lft, rgt) else rgt - lft)
        if None not in ws:
            d = abs(ws[0] - ws[1]) / 2.0
            out = d if out is None else max(out, d)
    return out


def ripple_db(refl_db):
    """Наибольшая ошибка относительного уровня при переотражении refl_db к прямому сигналу: 20lg(1 + 10^(refl/20)),
    дБ."""
    return 20 * math.log10(1 + 10 ** (refl_db / 20.0))


def dn_parab_bias(runs, step=None, lev=None):
    """Наибольшее отличие ширины луча суммы R + L, найденной по параболе F = F0 - k(θ - θ0)² (точки с шагом step
    выше уровня lev, дБ; ширина по уровню -3 дБ от вершины параболы, 2√(3/k)), от точной по сечениям φ = 0 и 90°,
    град. None без сечений."""
    step = DN_STEP if step is None else step
    lev = DN_FIT_DB if lev is None else lev
    out = None
    for run, fq in runs:
        for p0 in (0, 90):
            c = cut3(run, fq, p0)
            if c is None:
                continue
            th, S = np.asarray(c["th"], float), np.asarray(c["S"], float)
            true = D.hpbw(th, S).get("w")
            g = np.arange(-float(DN_SPAN), DN_SPAN + 1e-9, step)
            s = np.interp(g, th, S)
            s = s - s.max()
            m = s >= lev
            if true is None or int(m.sum()) < 4:
                continue
            co = np.polyfit(g[m], s[m], 2)
            if co[0] >= 0:
                continue
            w = 2 * math.sqrt(3.0 / -co[0])
            out = max(out or 0.0, abs(w - true))
    return out


def sgs(x, nd=2):
    """Число со знаком для таблиц изменений: «+0,08», «−0,13», «0,00»."""
    if x is None:
        return NODATA
    s = fc(abs(x), nd)
    return s if s == fc(0, nd) else ("+" if x > 0 else MINUS) + s


def rho_rng(rh, ref):
    """Диапазоны |E_v/E_u| и сдвига фаз на опорных частотах: (мин, макс, мин°, макс°) или None."""
    v = [rh.get(fk(q)) for q in ref]
    if not v or any(x is None for x in v):
        return None
    return min(x[0] for x in v), max(x[0] for x in v), min(x[1] for x in v), max(x[1] for x in v)


def rng_txt(lo, hi, nd, unit=""):
    """«от 0,82 до 1,26» или одно значение, если после округления они совпали."""
    a, b = fc(lo, nd), fc(hi, nd)
    return ("%s%s" % (a, unit)) if a == b else ("от %s до %s%s" % (a, b, unit))


def mins_in_band(c, band):
    """Минимумы K_стU ниже порога K_THR[-1]: (в рабочей полосе, вне её)."""
    ms = [m for m in c["K"]["minima"] if m["K"] < D.K_THR[-1]]
    ins = [m for m in ms if D.where(m["f"], band) == "в полосе"]
    return ins, [m for m in ms if m not in ins]


def min_txt(m):
    return "%s на %s МГц" % (fc(m["K"], 2), fmhz(m["f"]))


def mins_words(c, band):
    """Где стоят минимумы K_стU относительно рабочей полосы, прямо: «минимум 1,13 на 2425 МГц в рабочей полосе»,
    «минимум 1,06 на 2522 МГц выше рабочей полосы, в самой полосе минимума нет»."""
    ins, outs = mins_in_band(c, band)

    def place(m):
        if abs(m["f"] - band[0]) < 0.0015 or abs(m["f"] - band[1]) < 0.0015:
            return "на краю рабочей полосы"
        w = D.where(m["f"], band)
        return "в рабочей полосе" if w == "в полосе" else w.replace("полосы", "рабочей полосы")
    parts = ["минимум %s %s" % (min_txt(m), place(m)) for m in ins + outs]
    if not parts:
        g = c["K"]["global_min"]
        return "минимумов ниже %s нет (наименьший %s)" % (fc(D.K_THR[-1], 0), min_txt(g))
    t = " и ".join(parts)
    if not ins:
        t += ", в самой полосе минимума нет"
    return t


# ====================================================================== измеренный K_стU изготовленного патча
def read_measured(sample_dir):
    d = Path(sample_dir) if sample_dir else SAMPLE_DEF
    csv = d / "K_стU_измерение_оцифровка.csv"
    if not csv.exists():
        return None
    f, k = [], []
    for ln in csv.read_text(encoding="utf-8-sig").splitlines()[1:]:
        p = ln.strip().split(";")
        if len(p) < 2:
            continue
        try:
            f.append(float(p[0].replace(",", ".")))
            k.append(float(p[1].replace(",", ".")))
        except ValueError:
            continue
    if len(f) < 20:
        return None
    f, k = np.array(f), np.array(k)
    o = np.argsort(f)
    f, k = f[o], k[o]
    photo = None
    for nm in ("01_Патч_сверху.jpg", "01_Патч_сверху.png"):
        if (d / nm).exists():
            photo = d / nm
            break
    return dict(f=f, K=k, dir=str(d), photo=photo)


def meas_chars(meas, base, pm=None):
    """Характеристики измеренной кривой. Минимумы берутся из характеристик набора (pm = ch["patch_meas"], тот же
    расчёт, что в паспорте: середина плоского дна оцифрованной кривой), чтобы методичка и паспорт давали одни числа."""
    f, K = meas["f"], meas["K"]
    ref, f0, band = base["ref_freqs"], base["f0"], tuple(base["band"])
    at = {fk(q): (float(np.interp(q, f, K)) if f[0] <= q <= f[-1] else None) for q in ref}
    km, kf = D.max_in_band(f, K, band)
    b14 = D.band_rule(f, K, "<=", D.K_THR[0], f0, band, pct=True)
    pmins = ((pm or {}).get("K") or {}).get("minima") if (pm or {}).get("source") == "csv" else None
    if pmins:
        mins = [(float(m["f"]), float(m["K"])) for m in pmins]
    else:
        mins = D.minima_full(f, K, prom=MEAS_PROM)
    return dict(at=at, max_band=dict(K=km, f=kf), band_14=b14, minima=[dict(f=a, K=b) for a, b in mins],
                rng=(float(f[0]), float(f[-1])))


# ====================================================================== геометрия плат
def low_P(P):
    return D.mslib.low_params(P)


def lam0(f0):
    return C_MMGHZ / f0


def poly_perim(pts):
    """Периметр многоугольника, мм."""
    p = np.asarray(pts, float)
    d = np.roll(p, -1, axis=0) - p
    return float(np.hypot(d[:, 0], d[:, 1]).sum())


def board_class(P, bjson, hand, l0):
    """Описание одной платы: петля (мало крупных элементов) или решётка, её анизотропия относительно срезов патча.
    Периметр кольца или петли по наружному контуру с учётом срезанных углов: 2(a + b) - n·c(2 - √2)."""
    rings = D.mslib.ring_polys(P)
    n = len(rings)
    am = float(P["am"])
    amy = float(P.get("amy") or am)
    big = max(am, amy)
    perims = sorted(poly_perim(r[1]) for r in rings)
    out = dict(n=n, am=am, amy=amy, pm=float(P["pm"]), wm=float(P["wm"]), tm=float(P["tm"]), gm=float(P["gm"]),
               Sm=float(P["Sm"]), rot=float(P.get("rot") or 0), rings=rings, P=P,
               perim=(perims[-1] if perims else None))     # у решётки периметр целого (наибольшего) кольца
    if n == 1 or (n <= 3 and big >= 0.18 * l0):         # одно кольцо в центре платы или мало крупных элементов
        ang = out["rot"] + (0.0 if am >= amy else 90.0)
        u_ang = 45.0 * (1 if hand >= 0 else -1)

        def close(a, b):
            d = (a - b) % 180.0
            return min(d, 180.0 - d) < 15.0
        along = "u" if close(ang, u_ang) else "v" if close(ang, -u_ang) else "x" if close(ang, 0) else \
            "y" if close(ang, 90) else "other"
        perim = math.pi * am if int(P.get("ms_shape") or 0) == 1 else out["perim"]
        cm = float(P.get("cm") or 0.0)
        out.update(kind="loop", along=along, perim=perim, long=big, short=min(am, amy), cm=cm,
                   cut=ring_cut_diag(P) if cm > 1e-6 else None, square=abs(am - amy) < 1e-6)
        return out
    gi = SM.geom_info(P, bjson or {})
    out.update(kind="array", diag=gi["diag"], gi=gi, n_removed=len(gi["cut_removed"]) + len(gi["hole_removed"]),
               n_corner=len(gi["cut_removed"]), scaled=len(gi["cut_scaled"]), cm=gi["cm"], N=int(P["Nm"]))
    return out


def model_boards(P):
    """Сколько плат МП в модели расчёта по параметрам (mslib): основная, нижняя (low) и третья над основной (top2)."""
    t2 = getattr(D.mslib, "top2_params", None)
    return 1 + (1 if D.mslib.low_params(P) else 0) + (1 if (t2 and t2(P)) else 0)


POS_NAMES = {1: [""], 2: ["нижняя", "верхняя"], 3: ["нижняя", "средняя", "верхняя"]}   # имена плат, если их нет в данных
PLATA = dict(nom="плата", acc="плату", gen="платы", dat="плате", ins="платой", prep="плате")
ORD_GEN = {1: "первого", 2: "второго", 3: "третьего", 4: "четвёртого"}
ORD_NOM = {1: "первый", 2: "второй", 3: "третий", 4: "четвёртый"}


def adj_case(name, case="nom"):
    """Имя платы («нижняя», «средняя», «верхняя», «третья») в падеже: nom, acc («нижнюю») и косвенные gen, dat, ins,
    prep («нижней»). Слова с другими окончаниями не меняются."""
    if case == "nom" or not name:
        return name
    form = getattr(D, "name_acc" if case == "acc" else "name_gen", None)   # формы имён плат из pkg_mpdata
    if form is not None:
        try:
            v = form(name)
            if v and v != name:
                return v
        except Exception:                            # noqa: BLE001
            pass
    out = []
    for w in name.split(" "):
        for end, acc, obl in (("яя", "юю", "ей"), ("ая", "ую", "ой"), ("ья", "ью", "ьей")):
            if w.endswith(end):
                w = w[:-len(end)] + (acc if case == "acc" else obl)
                break
        out.append(w)
    return " ".join(out)


def plata(b, case="nom", single="плата МП"):
    """Плата словами в падеже: «нижняя плата», «среднюю плату», у МП из одной платы «плата МП» («плату МП»)."""
    nm = (b or {}).get("name") or ""
    if not nm:
        return single.replace("плата", PLATA[case], 1)
    return "%s %s" % (adj_case(nm, case), PLATA[case])


def join_and(xs, last=" и "):
    """«а, б и в»."""
    xs = [x for x in xs if x]
    return (", ".join(xs[:-1]) + last + xs[-1]) if len(xs) > 1 else (xs[0] if xs else "")


def n_boards_words(n, case="gen"):
    """«из одной платы», «из двух плат», «из трёх плат»."""
    return "%s %s" % (NUM_GEN.get(n, str(n)), "платы" if n == 1 else "плат")


def item_layers(it, e=None):
    """Платы МП снизу вверх: boards[] словаря характеристик pkg_mpdata (role, name, designation, gm, Sm, ...), одна,
    две или три. Если у платы МП из нескольких плат в данных нет имени, оно даётся по месту (нижняя, средняя,
    верхняя). У словаря старого формата без boards платы восстанавливаются по описанию набора (без обозначений)."""
    bl = it.get("boards")
    if not bl:
        top = dict(it["board"], designation=it.get("designation") or "")
        lay = (e["board"].get("layers") if e is not None else None) or []
        if len(lay) > 1:
            bl = [dict(name=L.get("name") or "", role=L.get("role"), designation=L.get("designation") or "",
                       gm=float(L["gm"]), Sm=float(L["Sm"]), tm=float(L["tm"])) for L in lay]
        else:
            bl = [top]
    n = len(bl)
    if n > 1 and (any(not b.get("name") for b in bl) or len({b.get("name") for b in bl}) < n):
        nm = D.board_names(n) if hasattr(D, "board_names") else (
            POS_NAMES.get(n) or ["%d-я снизу" % (k + 1) for k in range(n)])
        bl = [dict(b, name=nm[k]) for k, b in enumerate(bl)]
    elif n == 1 and bl[0].get("name"):
        bl = [dict(bl[0], name="")]
    return bl


def item_boards(e, it, hand, l0):
    """Платы МП снизу вверх (одна, две или три) с классом рисунка (board_class): геометрия по описанию плат
    pkg_mpdata (layers словаря платы), имя, обозначение и ключ или метка из boards[] характеристик."""
    lay = e["board"].get("layers") or []
    Ps = [L["P"] for L in lay] or [e["board"]["P"]]
    bjs = item_layers(it, e)
    out = []
    for k, Pb in enumerate(Ps):
        bj = bjs[k] if k < len(bjs) else {}
        bc = board_class(Pb, bj, hand, l0)
        bc.update(name=bj.get("name") or "", bj=bj, des=bj.get("designation") or "", k=k,
                  side=int(Pb.get("ms_side") or 1))
        out.append(bc)
    return out


def two_board_mount(P):
    """Крепление двухплатной МП: втулки под нижнюю плату и между платами, общий винт (mount_info по верхней плате)."""
    Q = low_P(P)
    mt = D.mount_info(P)
    if not Q:
        return None
    g1 = float(Q["gm"])
    g2 = float(P["gm"]) - float(Q["gm"]) - float(Q["tm"])

    def sp(g):
        if g < D.GM_MIN - 1e-9:
            return "нет"
        pieces, cut = D.spacer_set(round(g, 3))
        parts = [fg(x) for x in pieces] + ([fg(cut["blank"])] if cut else [])
        t = " + ".join(parts) + " мм"
        if cut:
            t += (", укоротить до %s мм" if len(parts) == 1 else " (последнюю укоротить до %s мм)") % fg(cut["to"])
        return t
    return dict(low=sp(g1), up=sp(g2), g1=g1, g2=g2, screw=mt["screw_short"])


# ====================================================================== рисунки
def _ff0_axis(ax, lo, hi, f0, label=True, width_in=None):
    """Ось f/f0: шаг делений по ширине оси, чтобы подписи не наезжали (не больше одной на 0,42 дюйма)."""
    ax.set_xlim(lo / f0, hi / f0)
    wid = (hi - lo) / f0
    if width_in is None:
        width_in = ax.get_position().width * ax.figure.get_figwidth()
    nmax = max(2, int(width_in / 0.42))
    step = next(s for s in (0.01, 0.02, 0.04, 0.05, 0.1, 0.2, 0.5) if wid / s <= nmax)
    ax.xaxis.set_major_locator(MultipleLocator(step))
    ax.xaxis.set_minor_locator(MultipleLocator(step / 2))
    ax.xaxis.set_major_formatter(GP.cfmt(2 if step < 0.1 else 1))
    ax.tick_params(which="minor", length=1.5, width=0.5)
    if label:
        ax.set_xlabel(r"$f/f_0$", labelpad=1)


def _save(fig, path):
    fig.savefig(path, dpi=DPI, facecolor="white")
    plt.close(fig)
    return path


def _patch_pts(P):
    L, c, hd = float(P["Lx"]), float(P["c"]), float(P["hand"])
    pts = [(-L / 2, -L / 2), (L / 2 - c, -L / 2), (L / 2, -L / 2 + c), (L / 2, L / 2), (-L / 2 + c, L / 2),
           (-L / 2, L / 2 - c)]
    return [(x, hd * y) for x, y in pts]


def _uv_dirs(hand):
    h = 1.0 if hand >= 0 else -1.0
    return np.array([1.0, h]) / math.sqrt(2), np.array([1.0, -h]) / math.sqrt(2)


def _axes_xy(ax, x0, y0, L=9.0, fs=7.5):
    for dx, dy, t in ((L, 0, "x"), (0, L, "y")):
        ax.annotate("", xy=(x0 + dx, y0 + dy), xytext=(x0, y0),
                    arrowprops=dict(arrowstyle="-|>", lw=0.7, color=INK2, mutation_scale=6), zorder=8)
        ax.text(x0 + dx + (1.2 if dx else 0), y0 + dy + (1.0 if dy else 0), t, fontsize=fs, color=INK2,
                ha="left" if dx else "center", va="center" if dx else "bottom", style="italic")


def fig_patch_modes(path, X):
    P, fit, base_run = X["P0"], X["fit_base"], X["kit"]["base"]
    f0 = X["f0"]
    W, H = 6.5, 2.7
    fig = plt.figure(figsize=(W, H))
    ax = fig.add_axes([0.0, 0.0, 0.39, 0.93])
    G = float(P["G"])
    ax.add_patch(Rectangle((-G / 2, -G / 2), G, G, fc="#eeede8", ec="#b5b3aa", lw=0.7, zorder=1))
    ax.add_patch(Polygon(_patch_pts(P), closed=True, fc="#f0c890", ec=CUE, lw=0.9, zorder=2))
    du, dv = _uv_dirs(P["hand"])
    for d, nm in ((du, "u"), (dv, "v")):
        a, b = -d * 25.0, d * 25.0
        ax.plot([a[0], b[0]], [a[1], b[1]], color=INK2, lw=0.6, ls=(0, (5, 2, 1, 2)), zorder=3)
        ax.annotate("", xy=tuple(b), xytext=tuple(b - d * 5), zorder=4,
                    arrowprops=dict(arrowstyle="-|>", lw=0.7, color=INK2, mutation_scale=7))
        ax.text(b[0] + d[0] * 3.2, b[1] + d[1] * 3.2, nm, fontsize=9, style="italic", ha="center", va="center",
                color=INK, zorder=9)
    xf = float(P["xf"])
    ax.add_patch(Circle((xf, 0.0), 1.3, fc=INK, ec="white", lw=0.5, zorder=5))
    ax.add_patch(Circle((0.0, 0.0), 0.9, fc="white", ec=INK, lw=0.6, zorder=5))
    ax.annotate("штырь\nпитания", xy=(xf + 1.0, -0.8), xytext=(G / 2 + 2.0, -4.0), fontsize=7, color=INK,
                ha="left", va="center", arrowprops=dict(arrowstyle="-", lw=0.5, color=INK2), zorder=6)
    ax.annotate("закоротка", xy=(-0.8, 0.8), xytext=(-12.0, G / 2 - 3.6), fontsize=7, color=INK, ha="center",
                va="center", arrowprops=dict(arrowstyle="-", lw=0.5, color=INK2), zorder=6,
                bbox=dict(fc="#eeede8", ec="none", pad=0.5))
    L, c, hd = float(P["Lx"]), float(P["c"]), float(P["hand"])
    corner = np.array([L / 2 - c / 3, (-L / 2 + c / 3) * hd])
    ax.annotate("срезанный\nугол", xy=tuple(corner), xytext=(G / 2 + 2.0, -22.0 * hd), fontsize=7, color=INK,
                ha="left", va="center", arrowprops=dict(arrowstyle="-", lw=0.5, color=INK2), zorder=6)
    _axes_xy(ax, -G / 2 - 8.0, -G / 2 - 7.0, L=7.0)
    ax.set_xlim(-G / 2 - 16, G / 2 + 15)
    ax.set_ylim(-G / 2 - 9, G / 2 + 4)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.text(0.5, 1.0, "а) патч, вид сверху", transform=ax.transAxes, fontsize=8.4, ha="center", va="bottom")
    # ---- справа: отношение E_v/E_u и КЭ (по расчёту поля и по модели (1))
    lo = max(float(fit["f"][0]) - 0.07, float(base_run.fa[0]))
    hi = min(float(fit["f"][-1]) + 0.07, float(base_run.fa[-1]))
    ff = np.linspace(lo, hi, 600)
    rm = _rho_model(fit["p"], ff)
    x0, w = 0.505, 0.485
    yin = [(1.8, 0.56), (1.17, 0.56), (0.54, 0.56)]
    axs = [fig.add_axes([x0, b / H, w, h / H]) for b, h in yin]
    a1, a2, a3 = axs
    for a in axs:
        GP.style_ax(a)
        for fm_ in (fit["fu"], fit["fv"]):
            if lo <= fm_ <= hi:
                a.axvline(fm_ / f0, color=MUTED, lw=0.7, ls=GP.DOT, zorder=1)
    a1.plot(ff / f0, 20 * np.log10(np.abs(rm)), color=BASEC, lw=1.3, zorder=3)
    a1.plot(fit["f"] / f0, 20 * np.log10(np.abs(fit["rho"])), "o", ms=3.4, mfc="white", mec=INK, mew=0.9, zorder=4)
    a1.axhline(0, color=AXIS, lw=0.8, zorder=2)
    a1.set_ylabel(r"$|E_v/E_u|$, дБ", fontsize=7.4, labelpad=2)
    a2.plot(ff / f0, np.degrees(np.angle(rm)), color=BASEC, lw=1.3, zorder=3)
    a2.plot(fit["f"] / f0, np.degrees(np.angle(fit["rho"])), "o", ms=3.4, mfc="white", mec=INK, mew=0.9, zorder=4)
    a2.axhline(90, color=MUTED, lw=0.9, ls=GP.DOT, zorder=2)
    a2.set_ylim(0, 180)
    a2.yaxis.set_major_locator(MultipleLocator(45))
    a2.set_ylabel(r"$\arg(E_v/E_u)$, °", fontsize=7.4, labelpad=2)
    a3.plot(ff / f0, fit["ke_model"](ff), color=BASEC, lw=1.3, zorder=3)
    fq = np.arange(math.ceil(lo / 0.02) * 0.02, hi, 0.02)        # зонд КЭ на оси, точки через 20 МГц
    a3.plot(fq / f0, np.interp(fq, base_run.fa, base_run.ke_axis), "o", ms=3.4, mfc="white", mec=INK, mew=0.9,
            zorder=4)
    a3.axhline(D.KE_THR, color=MUTED, lw=0.9, ls=GP.DOT, zorder=2)
    a3.set_ylim(0, 1.02)
    a3.yaxis.set_major_locator(MultipleLocator(0.5))
    a3.yaxis.set_major_formatter(GP.cfmt(1))
    a3.set_ylabel("КЭ на оси", fontsize=7.4, labelpad=2)
    for a in axs:
        _ff0_axis(a, lo, hi, f0, label=(a is a3))
        if a is not a3:
            a.tick_params(labelbottom=False)
    a1.yaxis.set_major_locator(MaxNLocator(4))
    a1.yaxis.set_major_formatter(GP.cfmt())
    for fm_, nm in ((fit["fu"], "u"), (fit["fv"], "v")):
        if lo <= fm_ <= hi:
            a2.text(fm_ / f0 + 0.002, 176, r" $f_%s$" % nm, fontsize=7.6, ha="left", va="top",
                    color=INK, zorder=6)
    fig.text(x0, 2.635 / H, "б) поле в зените без МП", fontsize=8.4, ha="left", va="center")
    hl = [Line2D([], [], ls="none", marker="o", ms=3.4, mfc="white", mec=INK), Line2D([], [], color=BASEC, lw=1.3)]
    fig.legend(hl, ["расчёт CST", "двухмодовая модель"], loc="center", bbox_to_anchor=(x0 + w / 2, 2.48 / H),
               ncol=2, fontsize=6.8, handlelength=1.8, columnspacing=1.2, handletextpad=0.4)
    return _save(fig, path)


def fig_polarization(path, X):
    fig = plt.figure(figsize=(6.5, 1.9))
    ax = fig.add_axes([0.0, 0.0, 0.33, 0.8])
    a, b, tau = 1.0, 0.52, 28.0
    ax.add_patch(Ellipse((0, 0), 2 * a, 2 * b, angle=tau, fc="none", ec=INK, lw=1.3, zorder=3))
    t = math.radians(tau)
    ax.plot([-1.25 * math.cos(t), 1.25 * math.cos(t)], [-1.25 * math.sin(t), 1.25 * math.sin(t)], color=INK2, lw=0.6,
            ls=(0, (5, 2, 1, 2)))
    for dx, dy, nm in ((1.35, 0, "x"), (0, 1.15, "y")):
        ax.annotate("", xy=(dx, dy), xytext=(-dx * 0.9 if dx else 0, -dy * 0.9 if dy else 0),
                    arrowprops=dict(arrowstyle="-|>", lw=0.7, color=INK2, mutation_scale=7))
        ax.text(dx + (0.07 if dx else 0.06), dy + (0.0 if dx else 0.0), nm, fontsize=8, style="italic", ha="left",
                va="center" if dx else "top", color=INK2)
    ax.annotate("", xy=(a * math.cos(t), a * math.sin(t)), xytext=(0, 0),
                arrowprops=dict(arrowstyle="-|>", lw=0.9, color=INK, mutation_scale=7))
    ax.text(0.5 * a * math.cos(t) + 0.03, 0.5 * a * math.sin(t) + 0.1, "a", fontsize=8.5, style="italic")
    ax.annotate("", xy=(-b * math.sin(t), b * math.cos(t)), xytext=(0, 0),
                arrowprops=dict(arrowstyle="-|>", lw=0.9, color=INK, mutation_scale=7))
    ax.text(-0.5 * b * math.sin(t) - 0.17, 0.5 * b * math.cos(t), "b", fontsize=8.5, style="italic")
    ax.add_patch(Arc((0, 0), 1.1, 1.1, theta1=0, theta2=tau, color=INK2, lw=0.7))
    ax.text(0.62, 0.13, "τ", fontsize=8.5)
    # оси рисунка 1 (вид на антенну сверху, навстречу волне, z к наблюдателю): правая КП E = x̂ cos ωt + ŷ sin ωt
    # (E_L = (Eθ - jEφ)/√2 = 0 в зените) вращается от x к y, то есть против часовой стрелки
    ph = np.radians(np.linspace(62, 92, 20))
    pts = np.column_stack([a * np.cos(ph), b * np.sin(ph)]) @ np.array([[math.cos(t), math.sin(t)],
                                                                         [-math.sin(t), math.cos(t)]])
    ax.add_patch(FancyArrowPatch(tuple(pts[-3]), tuple(pts[-1]), arrowstyle="-|>", mutation_scale=9, color=INK,
                                 lw=1.0))
    ax.set_xlim(-1.45, 1.6)
    ax.set_ylim(-1.15, 1.3)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.text(0.165, 0.935, "а) правая КП, вид сверху", fontsize=8.0, ha="center", va="center")
    fig.text(0.165, 0.855, "(навстречу волне)", fontsize=8.0, ha="center", va="center")
    ax2 = fig.add_axes([0.45, 0.21, 0.53, 0.65])
    GP.style_ax(ax2)
    x = np.linspace(-90, 90, 721)
    kes = [(1.0, "КЭ = 1 (круговая)", INK, "-")]
    kes.append((D.KE_THR, "КЭ = %s (порог)" % fc(D.KE_THR, 1), BASEC, GP.DASH))
    lin_shown = False
    for e, lab in X["pol_examples"]:
        if abs(e) < 0.005:                         # пример совпадает с линейной поляризацией: одна кривая, не две
            lab = lab.replace(")", ", линейная)") if lab.endswith(")") else lab + " (линейная)"
            lin_shown = True
        kes.append((e, lab, X["pol_ex_color"], "-"))
    if not lin_shown:
        kes.append((0.0, "КЭ = 0 (линейная)", MUTED, GP.DOT))
    for e, lab, col, ls in kes:
        y = 10 * np.log10(np.maximum(np.cos(np.radians(x)) ** 2 + e * e * np.sin(np.radians(x)) ** 2, 1e-4))
        ax2.plot(x, y, color=col, lw=1.3 if ls == "-" else 1.1, ls=ls, label=lab)
    ax2.set_xlim(-90, 90)
    ax2.set_ylim(-30, 2)
    ax2.xaxis.set_major_locator(MultipleLocator(30))
    ax2.yaxis.set_major_locator(MultipleLocator(10))
    ax2.xaxis.set_major_formatter(GP.cfmt(0))
    ax2.yaxis.set_major_formatter(GP.cfmt(0))
    ax2.set_xlabel(r"$\psi - \tau$, °", labelpad=1)
    ax2.set_ylabel(r"$P/P_{\max}$, дБ")
    ax2.legend(loc="lower center", ncol=2, fontsize=6.7, handlelength=2.0, columnspacing=1.0,
               bbox_to_anchor=(0.5, 0.0), frameon=True, framealpha=0.92, edgecolor="none")
    fig.text(0.45, 0.935, "б) приём линейной антенной, повёрнутой на угол ψ", fontsize=8.0, va="center")
    return _save(fig, path)


def draw_top(ax, P, rings, Sm, title, bjson=None, uv=True):
    P0 = D.ms_full({})
    G = float(P0["G"])
    ax.add_patch(Rectangle((-G / 2, -G / 2), G, G, fc="#eeede8", ec="#b5b3aa", lw=0.6, zorder=1))
    ax.add_patch(Polygon(_patch_pts(P0), closed=True, fc="#f6dfbf", ec="#b06d1f", lw=0.8, ls="--", zorder=2))
    ax.add_patch(Rectangle((-Sm / 2, -Sm / 2), Sm, Sm, fc=(0.86, 0.91, 0.82, 0.55), ec=FR4E, lw=0.9, zorder=3))
    for r in rings:
        ax.add_patch(Polygon(r[1], closed=True, fc=CU, ec=CUE, lw=0.4, zorder=4))
        if r[2]:
            ax.add_patch(Polygon(r[2], closed=True, fc="#e3ead9", ec=CUE, lw=0.4, zorder=5))
    kh = D.key_hole()
    for x, y in D.mslib.HOLES:
        ax.add_patch(Circle((x, y), kh["corner_d"] / 2, fc="white", ec=INK2, lw=0.6, zorder=6))
    b = bjson or {}
    if (b.get("key") or {}).get("use"):                # ось ключа платы из характеристик (штатная или смещённая)
        ax.add_patch(Circle(tuple(b["key"].get("xy") or kh["key"]), kh["key_d"] / 2, fc="white", ec=INK2, lw=0.6,
                            zorder=6))
    elif b.get("mark") and not b.get("sym90") and (b["mark"].get("side") or 1) == 1:
        mx, my = b["mark"]["xy"]
        a = 3.5
        h = a * math.sqrt(3) / 2
        ax.add_patch(Polygon([(mx - a / 2, my - h / 2), (mx + a / 2, my - h / 2), (mx, my + h / 2)], closed=True,
                             fc=INK2, ec="none", zorder=6))
    ax.add_patch(Circle((float(P0["xf"]), 0), 1.1, fc=INK, ec="white", lw=0.4, zorder=7))
    half = max(G, Sm) / 2
    if uv:
        du, dv = _uv_dirs(P0["hand"])
        for d, nm in ((du, "u"), (dv, "v")):
            p = d * (half * math.sqrt(2) + 1.0)
            ax.plot([-p[0] * 0.15, p[0]], [-p[1] * 0.15, p[1]], color=INK2, lw=0.5, ls=(0, (5, 2, 1, 2)), zorder=7.5)
            q = d * (half * math.sqrt(2) + 4.0)
            ax.text(q[0], q[1], nm, fontsize=8, style="italic", ha="center", va="center", color=INK, zorder=9)
    _axes_xy(ax, -half - 5.0, -half - 5.0, L=8.0, fs=7)
    lim = half + 7.5
    ax.set_xlim(-lim, lim)
    ax.set_ylim(-lim, lim)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.text(0.5, 1.0, title, transform=ax.transAxes, fontsize=8.0, ha="center", va="bottom")


LETTERS = "абвгдежзиклмнопрстуфхцшщэюя"


def layout_panels(X):
    """Панели общего рисунка плат: по одной на каждую плату МП снизу вверх (вид сверху), а если в наборе есть МП из
    нескольких плат, ещё вид сбоку каждой МП с высотами плат. У каждой МП свои буквы подряд."""
    out, letters = [], {}
    multi = any(len(X["boards"][it["key"]]) > 1 for _, it in X["items"])
    for e, it in X["items"]:
        bcs = X["boards"][it["key"]]
        for bc in bcs:
            k = len(out)
            out.append(dict(kind="top", key=it["key"], name=bc["name"], P=bc["P"], bj=bc["bj"], letter=LETTERS[k],
                            gm=bc["gm"], des=bc["des"] or it.get("designation") or ""))
            letters.setdefault(it["key"], []).append(LETTERS[k])
        if multi:
            k = len(out)
            out.append(dict(kind="side", key=it["key"], name="вид сбоку", boards=bcs, letter=LETTERS[k]))
            letters[it["key"]].append(LETTERS[k])
    return out, letters


def fig_layouts(path, X):
    """Платы набора одним рисунком. Набор из одноплатных МП: виды сверху в ряд (зазоры даны в тексте и таблице
    крепления). Если есть МП из двух или трёх плат: строка на каждую МП, слева виды сверху её плат снизу вверх,
    справа вид сбоку в масштабе с высотами плат над медью патча."""
    pans = X["lay_panels"]
    W, th = 6.5, 0.2
    if not any(pn["kind"] == "side" for pn in pans):
        n = len(pans)
        per = n if n <= 5 else 3 if n in (6, 9) else 4      # до пяти плат в один ряд
        nr = (n + per - 1) // per
        pw = W / per
        ph = min(pw, 1.62) + th
        H = nr * ph
        fig = plt.figure(figsize=(W, H))
        for k, pn in enumerate(pans):
            r, c = divmod(k, per)
            ax = fig.add_axes([c / per, 1 - (r + 1) * ph / H, 1.0 / per, (ph - th) / H])
            ttl = "%s) %s%s" % (pn["letter"], pn["key"], (", " + pn["name"]) if pn["name"] else "")
            draw_top(ax, pn["P"], D.mslib.ring_polys(pn["P"]), float(pn["P"]["Sm"]), ttl, pn["bj"])
        return _save(fig, path)
    rows = []
    for e, it in X["items"]:
        rows.append([pn for pn in pans if pn["key"] == it["key"]])
    nb = max(len(r) - 1 for r in rows)                   # наибольшее число плат у одной МП
    pw = 1.42 if nb >= 3 else 1.5                        # ширина вида сверху, дюймы
    ws = W - nb * pw                                     # ширина вида сбоку
    ztop = max(bc["gm"] + bc["tm"] for r in rows for bc in r[-1]["boards"])
    ph = pw + th
    H = len(rows) * ph
    fig = plt.figure(figsize=(W, H))
    for r, row in enumerate(rows):
        y0 = 1 - (r + 1) * ph / H
        for c, pn in enumerate(row[:-1]):
            ax = fig.add_axes([c * pw / W, y0, pw / W, (ph - th) / H])
            ttl = "%s) %s%s" % (pn["letter"], pn["key"], (", " + pn["name"]) if pn["name"] else "")
            draw_top(ax, pn["P"], D.mslib.ring_polys(pn["P"]), float(pn["P"]["Sm"]), ttl, pn["bj"])
        sd = row[-1]
        ax = fig.add_axes([nb * pw / W, y0, ws / W, (ph - th) / H])
        draw_side(ax, sd["boards"], "%s) %s, вид сбоку, мм" % (sd["letter"], sd["key"]), ztop=ztop,
                  box=(ws, ph - th))
    return _save(fig, path)


def _decollide(zs, gap):
    """Сдвинуть подписи по высоте вверх, чтобы между соседними было не меньше gap (порядок сохраняется)."""
    order = sorted(range(len(zs)), key=lambda i: zs[i])
    out = list(zs)
    last = None
    for i in order:
        if last is not None and out[i] < last + gap:
            out[i] = last + gap
        last = out[i]
    return out


def draw_side(ax, boards, title, ztop=None, box=None):
    """Вид сбоку в масштабе: земля, стойки, плата патча, втулки, платы МП снизу вверх (boards: описания item_boards),
    медь колец в проекции на ось x, высоты низа плат над медью патча размерами. ztop: наибольшая высота верха плат
    по набору (один масштаб у всех МП), box: размер панели в дюймах (ширина, высота)."""
    P0 = D.ms_full({})
    G, hb, ga, td, h = (float(P0[k]) for k in ("G", "hb", "ga", "td", "h"))
    tcu = 0.45                                          # медь условно утолщена
    xh = abs(D.mslib.HOLES[0][0])
    bds = []
    for bc in boards:
        B = bc["P"]
        zb = h + float(P0["tcu"]) + float(B["gm"])
        bds.append(dict(B=B, zb=zb, zt=zb + float(B["tm"]), Sm=float(B["Sm"]), side=int(B.get("ms_side") or 1),
                        name=bc.get("name") or "", gm=float(B["gm"])))
    ax.add_patch(Rectangle((-G / 2, -tcu), G, tcu, fc=CU, ec=CUE, lw=0.4, zorder=3))
    ax.add_patch(Rectangle((-G / 2, 0), G, hb, fc=FR4C, ec=FR4E, lw=0.6, zorder=3))
    ax.add_patch(Rectangle((-G / 2, hb + ga), G, td, fc=FR4C, ec=FR4E, lw=0.6, zorder=3))
    for s in (-1, 1):
        ax.add_patch(Rectangle((s * xh - 2.4, hb), 4.8, ga, fc=NYC, ec=NYE, lw=0.5, zorder=2))
    pl = _patch_pts(P0)
    ax.add_patch(Rectangle((min(x for x, _ in pl), h), max(x for x, _ in pl) - min(x for x, _ in pl), tcu, fc=CU,
                           ec=CUE, lw=0.4, zorder=4))
    xf, rd = float(P0["xf"]), float(P0["rd"])
    ax.add_patch(Rectangle((xf - rd, hb + ga - tcu), 2 * rd, tcu, fc=CU, ec=CUE, lw=0.4, zorder=4))
    ax.plot([xf, xf], [-4.5, hb + ga - tcu], color=CUE, lw=1.0, zorder=4)
    ax.plot([0, 0], [0, h], color=CUE, lw=1.0, zorder=4)
    ax.add_patch(Rectangle((xf - 6.35, -tcu - 1.6), 12.7, 1.6, fc="#d9b25a", ec="#8a6a1f", lw=0.5, zorder=3))
    ax.add_patch(Rectangle((xf - 3.2, -tcu - 7.5), 6.4, 5.9, fc="#d9b25a", ec="#8a6a1f", lw=0.5, zorder=3))
    zprev = h
    for bd in bds:
        if bd["zb"] - zprev > 0.3:
            for s in (-1, 1):
                ax.add_patch(Rectangle((s * xh - 2.5, zprev), 5.0, bd["zb"] - zprev, fc=NYC, ec=NYE, lw=0.5,
                                       zorder=2))
        Sm = bd["Sm"]
        ax.add_patch(Rectangle((-Sm / 2, bd["zb"]), Sm, bd["zt"] - bd["zb"], fc=FR4C, ec=FR4E, lw=0.6, zorder=3))
        zc = bd["zt"] if bd["side"] > 0 else bd["zb"] - tcu
        iv = sorted((min(x for x, _ in r[1]), max(x for x, _ in r[1])) for r in D.mslib.ring_polys(bd["B"]))
        merged = []
        for lo, hi in iv:                               # проекция меди на ось x
            if merged and lo <= merged[-1][1] + 0.05:
                merged[-1][1] = max(merged[-1][1], hi)
            else:
                merged.append([lo, hi])
        for lo, hi in merged:
            ax.add_patch(Rectangle((lo, zc), hi - lo, tcu, fc=CU, ec=CUE, lw=0.4, zorder=4))
        zprev = bd["zt"]
    zmax = bds[-1]["zt"]
    for s in (-1, 1):                                   # гайка или головка винта сверху
        ax.add_patch(Rectangle((s * xh - 2.3, zmax), 4.6, 1.6, fc=NYC, ec=NYE, lw=0.5, zorder=3))
    xr = max([G / 2] + [bd["Sm"] / 2 for bd in bds]) + 3.0
    zref = h + float(P0["tcu"])
    step = 7.5                                          # шаг размерных линий по x, мм
    ndim = 0
    lying = False
    for bd in bds:
        g = bd["gm"]
        if g < D.GM_MIN:
            ax.text(bd["Sm"] / 2 + 1.0, (bd["zb"] + bd["zt"]) / 2, "на плате патча", fontsize=6.8, ha="left",
                    va="center", color=INK)
            lying = True
            continue
        x = xr + step * ndim
        ndim += 1
        ax.annotate("", xy=(x, bd["zb"]), xytext=(x, zref), arrowprops=dict(arrowstyle="<|-|>", lw=0.6, color=INK,
                                                                           mutation_scale=5, shrinkA=0, shrinkB=0))
        ax.plot([bd["Sm"] / 2 + 0.5, x + 1.0], [bd["zb"], bd["zb"]], color=INK2, lw=0.4)
        txt = fg(round(g, 2))
        if g >= 3.4 * len(txt) + 3.0:                   # подпись вдоль размерной линии, слева от неё
            ax.text(x - 0.7, (bd["zb"] + zref) / 2, txt, fontsize=6.8, rotation=90, ha="right", va="center",
                    color=INK)
        else:                                           # короткий размер: подпись под размерной линией
            ax.text(x, zref - 1.2, txt, fontsize=6.8, ha="center", va="top", color=INK)
    if ndim:
        ax.plot([G / 2 + 0.5, xr + step * (ndim - 1) + 1.0], [zref, zref], color=INK2, lw=0.4)
    labs = [(0.5 * hb, -G / 2, "земля"), (h, -G / 2, "патч")]
    for bd in bds:
        labs.append(((bd["zb"] + bd["zt"]) / 2, -bd["Sm"] / 2, bd["name"] or "плата МП"))
    zl = _decollide([z for z, _, _ in labs], 4.6)
    xl = min(x for _, x, _ in labs) - 2.0
    for (z, xe, t), z2 in zip(labs, zl):
        ax.text(xl, z2, t, fontsize=6.8, ha="right", va="center", color=INK2)
        ax.plot([xl + 0.4, xe], [z2, z], color=INK2, lw=0.4)
    x0, x1 = xl - 17.0, xr + step * (max(ndim, 1) - 1) + 4.0 + (16 if lying else 0)
    zhi = max(zmax, (h + float(P0["tcu"]) + ztop) if ztop else zmax) + 3.5
    y0, y1 = -9.0, max(zhi, max(zl) + 3)
    if box:                                             # панель заполняется целиком, масштаб по x и y один
        need = (y1 - y0) * box[0] / box[1]
        if need > x1 - x0:
            pad = (need - (x1 - x0)) / 2
            x0, x1 = x0 - pad, x1 + pad
        else:
            y1 = y0 + (x1 - x0) * box[1] / box[0]
    ax.set_xlim(x0, x1)
    ax.set_ylim(y0, y1)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.text(0.5, 1.0, title, transform=ax.transAxes, fontsize=8.0, ha="center", va="bottom")


def scene_item(e, it):
    """Описание МП для pkg_simple.exploded_scene (как в pkg_simple.build): платы снизу вверх и крепление."""
    P = SM.full_params(e["item"].get("params") or e["run"].params)
    bjs = item_layers(it, e)
    boards = []
    for (role, Pb), bj in zip(D.board_params(P), bjs):
        boards.append(dict(role=role, name=bj.get("name") or "", P=Pb, bj=bj,
                           gi=SM.geom_info(Pb, bj), gm=float(Pb["gm"]), des=bj.get("designation") or ""))
    return dict(key=it["key"], P=P, boards=boards, two=len(boards) > 1, gi=boards[-1]["gi"], mt=it["mount"])


def tier_label(t):
    """Втулки одного яруса на одну стойку для выноски: «втулка 3 мм», «втулки 20 + 12 мм»."""
    parts = [fg(p) for p in t.get("pieces") or []] + ([fg(t["cut"]["to"])] if t.get("cut") else [])
    if not parts:
        return ""
    return ("втулка %s мм" if len(parts) == 1 else "втулки %s мм") % " + ".join(parts)


def photo_top(path, half=30.5, ppm=12.0):
    """Фото образца, приведённое к виду сверху (гомография по четырём стойкам из PHOTO_CAL): ось x вправо, ось y
    вверх, мм от центра патча. None, если калибровки этого снимка нет."""
    from PIL import Image
    p = Path(path)
    im = Image.open(p).convert("RGB")
    cal = PHOTO_CAL.get((p.name, im.size[0], im.size[1], p.stat().st_size))
    if not cal:
        return None
    c = float(D.key_hole()["corner"])
    A = []
    for (u, v), (sx, sy) in cal:
        x, y = sx * c, sy * c
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y, -u])
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y, -v])
    Hm = np.linalg.svd(np.array(A, float))[2][-1].reshape(3, 3)       # мм -> пиксели снимка
    n = int(round(2 * half * ppm))
    T = np.array([[1.0 / ppm, 0.0, -half], [0.0, -1.0 / ppm, half], [0.0, 0.0, 1.0]])   # пиксель вида -> мм
    M = Hm @ T
    M = M / M[2, 2]
    tr = getattr(Image, "Transform", Image).PERSPECTIVE
    rs = getattr(Image, "Resampling", Image).BICUBIC
    out = im.transform((n, n), tr, tuple(float(v) for v in M.flatten()[:8]), rs, fillcolor=(255, 255, 255))
    return dict(img=np.asarray(out), half=half)


def _photo_panel(ax, top, P0):
    """Фото сверху в осях патча: оси x и y, ключ, проекция штыря питания, срезанные углы."""
    h = top["half"]
    ax.imshow(top["img"], extent=(-h, h, -h, h), zorder=1)
    kh = D.key_hole()
    xf = float(P0["xf"])
    for dx, dy, nm in ((1, 0, "x"), (0, 1, "y")):
        ax.plot([-dx * (h - 1.0), dx * (h - 2.5)], [-dy * (h - 1.0), dy * (h - 2.5)], color="white", lw=1.6,
                zorder=3)
        ax.annotate("", xy=(dx * (h - 0.6), dy * (h - 0.6)), xytext=(-dx * (h - 1.0), -dy * (h - 1.0)), zorder=4,
                    arrowprops=dict(arrowstyle="-|>", lw=0.8, color=INK, mutation_scale=7, shrinkA=0, shrinkB=0))
        ax.text(dx * (h - 1.2) + (0 if dx else 1.6), dy * (h - 1.2) + (1.6 if dx else 0), nm, fontsize=8,
                style="italic", color=INK, ha="center", va="center", zorder=6,
                bbox=dict(fc="white", ec="none", pad=0.4, alpha=0.85))
    ax.add_patch(Circle((xf, 0.0), 1.6, fc="none", ec="#c62828", lw=1.1, zorder=5))
    ax.annotate("штырь питания\n(под патчем)", xy=(xf + 1.0, -1.2), xytext=(xf + 2.0, -13.0), fontsize=6.4,
                color=INK, ha="left", va="center", zorder=6, arrowprops=dict(arrowstyle="-", lw=0.6, color="#c62828"),
                bbox=dict(fc="white", ec="none", pad=0.6, alpha=0.85))
    kx, ky = kh["key"]
    ax.add_patch(Circle((kx, ky), kh["key_d"] / 2 + 0.9, fc="none", ec="#c62828", lw=1.1, zorder=5))
    ax.annotate("ключ", xy=(kx - 1.6, ky + 0.6), xytext=(kx - 12.0, ky + 2.6), fontsize=6.4, color=INK,
                ha="center", va="center", zorder=6, arrowprops=dict(arrowstyle="-", lw=0.6, color="#c62828"),
                bbox=dict(fc="white", ec="none", pad=0.6, alpha=0.85))
    ax.set_xlim(-h, h)
    ax.set_ylim(-h, h)
    ax.set_aspect("equal")
    ax.axis("off")


def fig_mockup(path, X):
    e, it = X["mock_item"]
    si = scene_item(e, it)
    try:
        scene = SM.exploded_scene(si)
    except TypeError:                                   # прежний вид exploded_scene(P, gi, mt)
        scene = SM.exploded_scene(si["P"], si["gi"], si["mt"])
    u0, v0, u1, v1 = scene.bbox()
    top = X.get("photo_top")
    photo = (X.get("meas") or {}).get("photo")
    H = 2.55 if len(si["boards"]) <= 2 else 3.05      # три платы: сцена выше
    fig = plt.figure(figsize=(6.5, H))
    wl = 0.6 if (top is not None or photo) else 1.0
    ax = fig.add_axes([0.0, 0.0, wl, 0.92])
    scene.render(ax, 0.0, 0.0, 1.0)
    A = dict(scene.anchor)
    left = [("A", "плата земли"), ("S5", "стойка 5 мм"), ("B", "плата патча"), ("sma", "розетка SMA")]
    tiers = list((si["mt"] or {}).get("tiers") or [])
    right = [("W", "шпилька М2,5\nс гайкой" if fastener_of(it) == "stud" else "винт М2,5")]
    for li, b in enumerate(si["boards"]):
        right.append(("M%d" % li, ("%s плата МП" % b["name"]) if b["name"] else "плата МП"))
        if li < len(tiers):                             # выноска к нижней втулке яруса («G0_0»; прежде «G0»)
            ga = "G%d_0" % li if ("G%d_0" % li) in A else "G%d" % li
            right.append((ga, tier_label(tiers[li]) or "втулка"))
    right += [("M", "плата МП"), ("G", "втулка"), ("cut", "срезанные\nуглы патча")]
    gis = [b["gi"] for b in si["boards"]]
    if "keyline" in A:
        left.append(("keyline", "ключи ⌀%s\nна одной оси" % fg(D.key_hole()["key_d"])
                     if all(g["key"] and not g.get("key_shift") for g in gis)
                     else ("ключи ⌀%s у одной\nкромки" % fg(D.key_hole()["key_d"])) if all(g["key"] for g in gis)
                     else "ключ платы патча\n(на плате МП метка)"))
    span = v1 - v0
    du = u1 - u0

    def place(lst, x_text, ha):
        pts = [(k, t, A[k]) for k, t in lst if k in A]
        pts.sort(key=lambda p: -p[2][1])
        sep = min(0.085, 0.8 / max(len(pts), 1)) * span
        ys, last = [], None
        for k, t, (xa, ya) in pts:
            y = ya if last is None else min(ya, last - sep * (1.0 + 0.45 * t.count("\n")))
            ys.append(y)
            last = y
        for (k, t, (xa, ya)), y in zip(pts, ys):
            ax.annotate(t, xy=(xa, ya), xytext=(x_text, y), fontsize=6.8, ha=ha, va="center", color=INK,
                        arrowprops=dict(arrowstyle="-", lw=0.5, color=INK2, shrinkA=1, shrinkB=0), zorder=20,
                        linespacing=1.1)
            ax.plot([xa], [ya], "o", ms=1.8, color=INK, zorder=21)
        return min(ys) if ys else v0
    yl = place(left, u0 - 0.03 * du, "right")
    yr = place(right, u1 + 0.03 * du, "left")
    ylo = min(v0, yl - 0.05 * span, yr - 0.05 * span)
    ax.set_xlim(u0 - 0.42 * du, u1 + 0.46 * du)
    ax.set_ylim(ylo - 0.02 * span, v1 + 0.02 * span)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.text(0.5, 1.0, "а) разнесённый вид (%s)" % it["key"], transform=ax.transAxes, fontsize=8.2, ha="center",
            va="bottom")
    if top is not None:
        hp = min(0.86, (1 - wl - 0.02) * 6.5 / H)       # фото квадратное, по центру высоты
        ax2 = fig.add_axes([wl + 0.015, 0.02 + (0.86 - hp) / 2, 1 - wl - 0.02, hp])
        _photo_panel(ax2, top, X["P0"])
        ax2.text(0.5, 1.015, "б) изготовленный патч, вид сверху", transform=ax2.transAxes, fontsize=8.2,
                 ha="center", va="bottom")
    elif photo:
        from PIL import Image
        arr = np.asarray(Image.open(photo).convert("RGB"))
        g = arr.mean(axis=2)
        mask = g < np.percentile(g, 97) - 12
        ys_, xs_ = np.nonzero(mask)
        if len(xs_):
            pad = 20
            arr = arr[max(0, ys_.min() - pad):min(arr.shape[0], ys_.max() + pad),
                      max(0, xs_.min() - pad):min(arr.shape[1], xs_.max() + pad)]
        ax2 = fig.add_axes([wl + 0.01, 0.08, 1 - wl - 0.015, 0.76])
        ax2.imshow(arr)
        ax2.set_aspect("equal")
        ax2.axis("off")
        ax2.text(0.5, 1.02, "б) изготовленный патч без МП", transform=ax2.transAxes, fontsize=8.2, ha="center",
                 va="bottom")
    return _save(fig, path)


def fig_setup(path, X):
    fig = plt.figure(figsize=(6.5, 1.85))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 100)
    ax.set_ylim(1, 37)
    ax.axis("off")
    ax.plot([2, 98], [5, 5], color=INK2, lw=0.8)
    for x in np.arange(31, 69, 2.6):
        ax.add_patch(Polygon([(x, 5), (x + 1.3, 9.2), (x + 2.6, 5)], closed=True, fc="#9aa3a8", ec="#6c757a", lw=0.4))
    ax.text(50, 3.2, "радиопоглощающий материал в точках отражения", fontsize=7, ha="center", va="center",
            color=INK2)
    ax.plot([16, 16], [5, 22.5], color="#a07d4f", lw=2.2)
    ax.add_patch(Polygon([(12.5, 23.0), (19.5, 20.0), (19.5, 30.0), (12.5, 27.0)], closed=True, fc="#c9ced2",
                         ec="#5b6166", lw=0.7))
    ax.add_patch(Rectangle((10.0, 23.6), 2.5, 2.8, fc="#c9ced2", ec="#5b6166", lw=0.7))
    ax.add_patch(Arc((19.8, 25.0), 3.6, 12.0, theta1=-70, theta2=70, color=INK, lw=0.9))
    ax.annotate("", xy=(20.3, 30.9), xytext=(21.2, 29.5), arrowprops=dict(arrowstyle="-|>", lw=0.8, color=INK,
                                                                         mutation_scale=7))
    ax.text(22.6, 31.0, "ψ", fontsize=9)
    ax.text(2.0, 33.2, "вспомогательная линейная антенна\n(поворот на угол ψ вокруг линии визирования)",
            fontsize=7, ha="left", va="bottom", color=INK)
    xa = 80.0
    ax.plot([xa + 0.5, xa + 0.5], [5, 17.5], color="#a07d4f", lw=2.2)
    ax.add_patch(Ellipse((xa + 0.5, 17.5), 10.0, 2.0, fc="#d7d2c4", ec="#7d776a", lw=0.6, zorder=2))
    for x0_, w_, h0, h1, c0, c1 in ((xa - 3.2, 0.8, 18.8, 31.2, FR4C, FR4E), (xa - 0.2, 0.9, 19.5, 30.5, FR4C, FR4E),
                                    (xa + 2.6, 0.9, 19.0, 31.0, FR4C, FR4E)):
        ax.add_patch(Rectangle((x0_, h0), w_, h1 - h0, fc=c0, ec=c1, lw=0.6, zorder=3))
    for yy in (20.0, 23.0, 26.0, 29.0):
        ax.add_patch(Rectangle((xa - 3.45, yy), 0.25, 1.6, fc=CU, ec=CUE, lw=0.2, zorder=4))
    ax.add_patch(Rectangle((xa - 0.45, 21.0), 0.25, 8.0, fc=CU, ec=CUE, lw=0.3, zorder=4))
    ax.add_patch(Rectangle((xa + 3.5, 19.0), 0.25, 12.0, fc=CU, ec=CUE, lw=0.3, zorder=4))
    ax.add_patch(Arc((xa + 0.5, 17.5), 14.0, 4.4, theta1=200, theta2=340, color=INK, lw=0.9))
    ax.annotate("", xy=(xa + 7.1, 16.3), xytext=(xa + 6.2, 15.75), arrowprops=dict(arrowstyle="-|>", lw=0.8,
                                                                                  color=INK, mutation_scale=7))
    ax.text(xa + 8.4, 14.6, "θ", fontsize=9)
    ax.text(98.0, 32.4, "исследуемая антенна (плата МП, патч,\nземля) на поворотном устройстве", fontsize=7,
            ha="right", va="bottom", color=INK)
    ax.plot([19.6, xa - 3.3], [25.0, 25.0], color=INK2, lw=0.7, ls=(0, (6, 2, 1.5, 2)))
    ax.text(50, 25.8, "линия визирования", fontsize=7, ha="center", va="bottom", color=INK2)
    ax.annotate("", xy=(19.6, 22.0), xytext=(xa - 3.3, 22.0), arrowprops=dict(arrowstyle="<|-|>", lw=0.7, color=INK,
                                                                              mutation_scale=6, shrinkA=0, shrinkB=0))
    ax.text(50, 21.3, "R (дальняя зона)", fontsize=7.4, ha="center", va="top", style="italic", color=INK)
    ax.add_patch(Rectangle((73.18, 9.73), 3.0, 1.7, angle=10.6, fc="#3a3a3a", ec="#111111", lw=0.4, zorder=5))
    ax.text(74.5, 9.0, "ферритовая\nзащёлка", fontsize=6.6, ha="center", va="top", color=INK, linespacing=1.05)
    ax.add_patch(Rectangle((41, 10.5), 18, 6.5, fc="#eeede8", ec=INK2, lw=0.8))
    ax.text(50, 14.9, "ВАЦ", fontsize=8.5, ha="center", va="center", weight="bold")
    for xp, nm in ((44.0, "1"), (56.0, "2")):
        ax.add_patch(Circle((xp, 11.9), 0.8, fc="white", ec=INK, lw=0.6))
        ax.text(xp, 12.95, nm, fontsize=6.5, ha="center", va="bottom")
    ax.plot([44.0, 30, 12.0, 11.2], [11.1, 10.0, 16.0, 23.6], color="#3d5a80", lw=1.0)
    ax.plot([56.0, 70, 86.0, xa + 3.1], [11.1, 10.0, 13.0, 19.0], color="#3d5a80", lw=1.0)
    ax.text(31, 11.4, "кабель", fontsize=6.8, ha="center", va="bottom", color="#3d5a80")
    return _save(fig, path)


def fig_measured(path, X):
    meas, base = X["meas"], X["ch"]["base"]
    cv = X["ch"]["curves"]["base"]
    f0 = base["f0"]
    fig = plt.figure(figsize=(6.5, 1.8))
    ax = fig.add_axes([0.085, 0.23, 0.89, 0.63])
    GP.style_ax(ax)
    lo, hi = meas["mc"]["rng"][0] - 0.03, meas["mc"]["rng"][1] + 0.03
    band = base["band"]
    ax.axvspan(band[0] / f0, band[1] / f0, color=BANDC, lw=0, zorder=0)
    f, K = np.asarray(cv["f"]), np.asarray(cv["K"])
    s = (f >= lo) & (f <= hi)
    ax.plot(f[s] / f0, K[s], color=BASEC, lw=1.3, ls=GP.DASH, zorder=3)
    ax.plot(meas["f"] / f0, meas["K"], color="#c2410c", lw=1.7, zorder=4)
    ax.axhline(D.K_THR[0], color=MUTED, lw=0.9, ls=GP.DOT, zorder=2)
    for m in meas["mc"]["minima"]:
        ax.plot([m["f"] / f0], [m["K"]], "o", ms=4.5, mfc="#c2410c", mec="white", mew=0.8, zorder=6)
    for m in base["chars"]["K"]["minima"]:
        if lo <= m["f"] <= hi:
            ax.plot([m["f"] / f0], [m["K"]], "o", ms=4.5, mfc=BASEC, mec="white", mew=0.8, zorder=6)
    _ff0_axis(ax, lo, hi, f0)
    ax.set_ylim(1.0, 2.0)
    ax.yaxis.set_major_locator(MultipleLocator(0.2))
    ax.yaxis.set_major_formatter(GP.cfmt(1))
    ax.set_ylabel(r"$K_{\mathrm{ст}U}$")
    hl = [Line2D([], [], color="#c2410c", lw=1.7), Line2D([], [], color=BASEC, lw=1.3, ls=GP.DASH),
          Patch(color=BANDC), Line2D([], [], color=MUTED, lw=0.9, ls=GP.DOT),
          Line2D([], [], ls="none", marker="o", ms=4.5, mfc=INK2, mec="white")]
    ax.legend(hl, ["измерение", "расчёт", "рабочая полоса", "порог %s" % fc(D.K_THR[0], 1), "минимумы"],
              loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=5, fontsize=7, handlelength=1.8,
              columnspacing=1.0, frameon=False)
    return _save(fig, path)


def fig_expected(path, X):
    ch = X["ch"]
    items = X["items"]
    f0 = X["f0"]
    win = ch["window"]
    cb = ch["curves"]["base"]
    n = len(items)
    W = 6.5
    top, rt, rh, xt, bot = 0.22, 0.18, 0.62, 0.22, 0.64      # низ под легенду в две строки
    H = top + n * (rt + rh + xt) + bot
    fig = plt.figure(figsize=(W, H))
    L, Rm, gx = 0.083, 0.012, 0.085
    w = (1 - L - Rm - 2 * gx) / 3
    for j, t in enumerate([r"$K_{\mathrm{ст}U}$", "КЭ на оси и худший в конусе 45°",
                           r"КУ $G_R$, $G$ и КНД $D_R$, дБи"]):
        fig.text(L + j * (w + gx) + w / 2, 1 - 0.12 / H, t, fontsize=8.0, ha="center", va="center", color=INK)
    for r, (e, it) in enumerate(items):
        col = it["color"]
        cm = ch["curves"][it["key"]]
        y0 = top + r * (rt + rh + xt)
        des = [L_.get("designation") for L_ in item_layers(it, e) if L_.get("designation")] or [it["designation"]]
        fig.text(0.012, 1 - (y0 + rt * 0.55) / H, "%s, %s %s" % (it["label"], "платы" if len(des) > 1 else "плата",
                                                                  join_and(des)),
                 fontsize=7.8, weight="bold", color=INK, va="center")
        axs = [fig.add_axes([L + j * (w + gx), 1 - (y0 + rt + rh) / H, w, rh / H]) for j in range(3)]
        for a in axs:
            GP.style_ax(a)
            a.axvspan(it["band"][0] / f0, it["band"][1] / f0, color=BANDC, lw=0, zorder=0)
            if it["band"] != ch["base"]["band"]:
                a.axvspan(ch["base"]["band"][0] / f0, ch["base"]["band"][1] / f0, facecolor="none",
                          edgecolor="#c9c7bd", hatch="\\\\\\\\", lw=0, zorder=0)
        a1, a2, a3 = axs
        for c_, cl, lw in ((cb, BASEC, 1.1), (cm, col, 1.6)):
            a1.plot(np.asarray(c_["f"]) / f0, c_["K"], color=cl, lw=lw, zorder=3 if cl == BASEC else 4)
            if c_.get("ke_axis") is not None:
                a2.plot(np.asarray(c_["fa"]) / f0, c_["ke_axis"], color=cl, lw=lw, zorder=4)
                # у МП с линейной поляризацией в конусе показан наибольший |КЭ| (худший для линейной)
                kc_ = c_["ke_cone_abs"] if (c_ is cm and it["kind"] == "pol" and c_.get("ke_cone_abs") is not None) \
                    else c_["ke_cone"]
                a2.plot(np.asarray(c_["fa"]) / f0, kc_, color=cl, lw=lw * 0.75, ls=GP.DASH, zorder=3)
            ff = np.asarray(c_["ff"], float)
            gr = np.array([np.nan if v is None else v for v in c_["GR"]], float)
            dr = np.array([np.nan if v is None else v for v in c_["DR"]], float)
            gt_ = np.array([np.nan if v is None else v for v in (c_.get("Gtot") or [None] * len(ff))], float)
            a3.plot(ff / f0, gr, color=cl, lw=lw, marker="o", ms=2.4, zorder=4)
            a3.plot(ff / f0, dr, color=cl, lw=lw * 0.75, ls=GP.DASH, zorder=3)
            # КУ по обеим поляризациям G (его измеряют в опыте 3): штрихпунктир
            a3.plot(ff / f0, gt_, color=cl, lw=lw * 0.8, ls=(0, (5, 1.6, 1.2, 1.6)), zorder=5)
        for t in D.K_THR:
            a1.axhline(t, color=MUTED, lw=0.8, ls=GP.DOT)
        a1.set_ylim(1.0, 3.0)
        a1.yaxis.set_major_locator(MultipleLocator(0.5))
        a1.yaxis.set_major_formatter(GP.cfmt(1))
        a2.axhline(D.KE_THR, color=MUTED, lw=0.8, ls=GP.DOT)
        a2.axhline(0, color=AXIS, lw=0.7)
        a2.set_ylim(-0.4, 1.02)
        a2.yaxis.set_major_locator(MultipleLocator(0.4))
        a2.yaxis.set_major_formatter(GP.cfmt(1))
        a3.yaxis.set_major_locator(MaxNLocator(4, integer=True))
        a3.yaxis.set_major_formatter(GP.cfmt(0))
        for a in axs:
            _ff0_axis(a, win[0], win[1], f0, label=(r == n - 1), width_in=w * W)
    hl = [Line2D([], [], color="#333333", lw=1.6), Line2D([], [], color=BASEC, lw=1.1),
          Line2D([], [], color="#333333", lw=1.2, ls=GP.DASH),
          Line2D([], [], color="#333333", lw=1.3, ls=(0, (5, 1.6, 1.2, 1.6))), Patch(color=BANDC),
          Line2D([], [], color=MUTED, lw=0.8, ls=GP.DOT)]
    same_band = all(it["band"] == ch["base"]["band"] for _, it in items)
    labs = ["с МП (цвет строки), КЭ на оси, $G_R$", "патч без МП", "КЭ в конусе 45°, КНД $D_R$",
            "КУ по обеим поляризациям $G$",
            ("рабочая полоса %s ГГц" % D.band_text_ghz(ch["base"]["band"])) if same_band else "рабочая полоса платы",
            "пороги"]
    if not same_band:
        hl.append(Patch(facecolor="none", edgecolor="#c9c7bd", hatch="\\\\\\\\"))
        labs.append("полоса патча")
    fig.legend(hl, labs, loc="lower center", ncol=3, fontsize=6.7, handlelength=2.4, columnspacing=1.2,
               handletextpad=0.4, bbox_to_anchor=(0.5, 0.0))
    return _save(fig, path)


def cut3(run, fq, p0):
    """Сечение φ = p0 (θ от -180 до 180 по полным сечениям): правая и левая КП в дБ к максимуму правой (как у
    pkg_mpdata.Run.cut) и их сумма R + L в дБ к своему максимуму (её даёт сложение мощностей при двух ортогональных
    положениях линейной антенны). None, если на этой частоте нет дальнего поля."""
    c = run.cut(fq, p0, "circ")
    if c is None:
        return None
    pr, pl = 10 ** (np.asarray(c["main"]) / 10), 10 ** (np.asarray(c["cross"]) / 10)
    tot = pr + pl
    return dict(th=np.asarray(c["th"]), R=np.asarray(c["main"]), L=np.asarray(c["cross"]),
                S=10 * np.log10(np.maximum(tot / tot.max(), 1e-12)), full=bool(c["full"]))


DN_SUM_LS = (0, (6, 1.6, 1.3, 1.6))               # штрихпунктир суммы R + L на рисунке ДН (её меряют в опыте 4)


def dn_panel(ax, run_m, run_b, fq, p0, col, show_x, show_y):
    """Панель ДН: с МП правая КП (сплошная), левая (штриховая), сумма R + L (пунктир); патч без МП правая КП (серая);
    уровень -3 дБ и стрелка 2θ0,5р правой КП платы. Обозначение стрелки дано в легенде рисунка, на панели подписи нет,
    чтобы не закрывать кривые у вершины лепестка."""
    GP.style_ax(ax)
    ymax = -99.0
    cb = cut3(run_b, fq, p0)
    if cb is not None:
        ax.plot(cb["th"], cb["R"], color=BASEC, lw=1.15, zorder=3)
        ax.plot(cb["th"], cb["S"], color=BASEC, lw=1.0, ls=DN_SUM_LS, zorder=3)     # сумма R + L без МП
        ymax = max(ymax, float(np.max(cb["R"])))
    cm = cut3(run_m, fq, p0)
    if cm is not None:
        ax.plot(cm["th"], cm["L"], color=col, lw=1.0, ls=GP.DASH, zorder=4)
        ax.plot(cm["th"], cm["R"], color=col, lw=1.6, zorder=5)
        ax.plot(cm["th"], cm["S"], color="#111111", lw=1.15, ls=DN_SUM_LS, zorder=6)  # сумма R + L с МП (тёмная)
        ymax = max(ymax, float(np.max(cm["R"])), float(np.max(cm["S"])))
        b = D.hpbw(cm["th"], cm["R"])
        if b.get("w") is not None:
            ax.annotate("", xy=(b["left"], b["lvl"]), xytext=(b["right"], b["lvl"]), zorder=7,
                        arrowprops=dict(arrowstyle="<|-|>", color=col, lw=0.9, shrinkA=0, shrinkB=0,
                                        mutation_scale=6))
    GP.thr(ax, -3)
    ax.set_xlim(-180, 180)
    ax.set_ylim(-30.0, max(2.0, math.ceil(ymax) + 1.5))
    ax.xaxis.set_major_locator(FixedLocator([-90, 0, 90]))
    ax.xaxis.set_minor_locator(FixedLocator([-180, 180]))
    ax.yaxis.set_major_locator(MultipleLocator(10))
    ax.xaxis.set_major_formatter(GP.cfmt(0))
    ax.yaxis.set_major_formatter(GP.cfmt(0))
    ax.tick_params(labelsize=6.8)
    if show_x:
        ax.set_xlabel("θ, °", fontsize=7.2, labelpad=1)
    if show_y:
        ax.set_ylabel(r"$F(\theta)$, дБ", fontsize=7.2)
    else:
        ax.tick_params(labelleft=False)


def fig_dn(path, X):
    """ДН на рабочей частоте каждой платы, сечения φ = 0° и 90°: до трёх плат (шести панелей) в ряду, легенда снизу."""
    items = X["items"]
    kit = X["kit"]
    n = len(items)
    per = min(3, n)                                      # плат в ряду
    nr = (n + per - 1) // per
    W = 6.5
    top, rt, ph, xt, bot = 0.03, 0.2, 0.9, 0.34, 0.56       # низ под легенду в три строки
    H = top + nr * (rt + ph + xt) + bot
    fig = plt.figure(figsize=(W, H))
    L, gi_, go_, Rm = 0.082, 0.012, 0.035, 0.008       # слева место под подпись оси F(θ), дБ
    w = (1 - L - Rm - per * gi_ - (per - 1) * go_) / (2 * per)
    for m, (e, it) in enumerate(items):
        r, c = divmod(m, per)
        y0 = top + r * (rt + ph + xt)
        last = (m + per >= n)                            # под панелью нет следующего ряда
        for j, p0 in enumerate((0, 90)):
            x = L + c * (2 * w + gi_ + go_) + j * (w + gi_)
            ax = fig.add_axes([x, 1 - (y0 + rt + ph) / H, w, ph / H])
            dn_panel(ax, e["run"], kit["base"], it["f0"], p0, it["color"], last, c == 0 and j == 0)
            ax.set_title("%s, φ = %d°" % (it["key"], p0), fontsize=6.8, loc="left", pad=2)
    hl = [Line2D([], [], color="#777777", lw=1.6), Line2D([], [], color="#777777", lw=1.0, ls=GP.DASH),
          Line2D([], [], color="#111111", lw=1.15, ls=DN_SUM_LS), Line2D([], [], color=BASEC, lw=1.15),
          Line2D([], [], color=BASEC, lw=1.0, ls=DN_SUM_LS),
          Line2D([], [], color=MUTED, lw=0.9, ls=GP.DOT),
          Line2D([], [], color="#333333", ls="none", marker=r"$\leftrightarrow$", ms=13, mew=0.3)]
    labs = ["с МП, правая КП (цвет платы)", "с МП, левая КП (цвет платы)", "с МП, сумма R + L (чёрный штрихпунктир)",
            "патч без МП, правая КП", "патч без МП, сумма R + L", "уровень −3 дБ",
            r"ширина луча $2\theta_{0{,}5\mathrm{р}}$ правой КП с МП"]
    fig.legend(hl, labs, loc="lower center", ncol=3, fontsize=6.6, handlelength=2.6, columnspacing=1.6,
               handletextpad=0.5, bbox_to_anchor=(0.5, 0.0))
    fig.savefig(path, dpi=DPI, facecolor="white", bbox_inches="tight", pad_inches=0.03)   # подпись оси не режется
    plt.close(fig)
    return path


# ====================================================================== документ
_TNR = {}


def word_w_cm(word, size, bold):
    """Ширина слова шрифтом Times New Roman, см (метрики из файла шрифта Windows)."""
    from PIL import ImageFont
    key = (bool(bold), float(size))
    if key not in _TNR:
        fn = "timesbd.ttf" if bold else "times.ttf"
        p = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts" / fn
        try:
            _TNR[key] = ImageFont.truetype(str(p), size=int(round(size * 20)))
        except OSError:
            _TNR[key] = None
    f = _TNR[key]
    if f is None:
        return 0.55 * size * len(word) / 72 * 2.54
    return f.getlength(word) / 20.0 / 72.0 * 2.54


def header_font(header, widths, font, warn, key):
    """Кегль шапки таблицы, при котором каждое слово шапки помещается в ширину своего столбца (без переноса
    внутри слова, правило оформления таблиц); если не помещается и при 8 пт, замечание."""
    fs = float(font)
    while True:
        bad = []
        for h, w in zip(header, widths):
            avail = w - 2 * 0.08 - 0.05
            for wd in plain(str(h).replace("K_стU", KST)).split():
                if word_w_cm(wd, fs, True) > avail:
                    bad.append(wd)
        if not bad or fs <= 8.0:
            if bad:
                warn.append("таблица %s: слова шапки шире столбца: %s" % (key, ", ".join(bad)))
            return fs
        fs -= 0.5


class Builder:
    """Два прохода: первый собирает порядок рисунков, таблиц, формул и ссылок, второй пишет документ."""

    def __init__(self, plan=None):
        self.doc = Document()
        self.plan = plan
        self.figs, self.tabs, self.eqs, self.cites = [], [], [], []
        self.texts = []
        self.secnums = set()
        self.pending = None
        self.warn = []
        self.elems = []                              # элементы текста в логическом порядке (для заполнения пустот)
        self._last_par = None
        self._last_formula = None
        self._setup()

    # --- нумерация (номера известны во втором проходе)
    def tab_no(self, key):
        return (self.plan["tabs"].index(key) + 1) if (self.plan and key in self.plan["tabs"]) else 0

    def eq_no(self, key):
        return (self.plan["eqs"].index(key) + 1) if (self.plan and key in self.plan["eqs"]) else 0

    def fref(self, key):
        return str((self.plan["figs"].index(key) + 1) if (self.plan and key in self.plan["figs"]) else 0)

    def tref(self, key):
        return str(self.tab_no(key))

    def eref(self, *keys):
        return ", ".join("(%d)" % self.eq_no(k) for k in keys)

    def cite(self, *keys):
        for k in keys:
            if k not in self.cites:
                self.cites.append(k)
        order = self.plan["cites"] if self.plan else self.cites
        nums = sorted(order.index(k) + 1 for k in keys if k in order)
        if not nums:
            return "[0]"
        parts, i = [], 0
        while i < len(nums):
            j = i
            while j + 1 < len(nums) and nums[j + 1] == nums[j] + 1:
                j += 1
            parts.append(("%d-%d" % (nums[i], nums[j])) if j - i >= 2 else ", ".join(str(x) for x in nums[i:j + 1]))
            i = j + 1
        return "[%s]" % ", ".join(parts)

    # --- оформление
    def _fonts(self, rpr_owner, size=None):
        rpr = rpr_owner.get_or_add_rPr()
        rf = rpr.find(qn("w:rFonts"))
        if rf is None:
            rf = OxmlElement("w:rFonts")
            rpr.insert(0, rf)
        for a in list(rf.attrib):
            if "Theme" in a or "theme" in a:
                del rf.attrib[a]
        for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
            rf.set(qn(a), FONT)

    @staticmethod
    def _lang(rpr_owner):
        """Язык текста русский (нужен для автоматического переноса)."""
        rpr = rpr_owner.get_or_add_rPr()
        for old in rpr.findall(qn("w:lang")):
            rpr.remove(old)
        el = OxmlElement("w:lang")
        el.set(qn("w:val"), "ru-RU")
        el.set(qn("w:eastAsia"), "ru-RU")
        el.set(qn("w:bidi"), "ar-SA")
        rpr.append(el)

    @staticmethod
    def no_hyph(par_or_style_el):
        """Запрет переноса в абзаце или стиле (заголовки, подписи, шапки таблиц)."""
        el = getattr(par_or_style_el, "_p", None)
        el = el if el is not None else getattr(par_or_style_el, "element", par_or_style_el)
        ppr = el.get_or_add_pPr()
        if ppr.find(qn("w:suppressAutoHyphens")) is not None:
            return
        sa = OxmlElement("w:suppressAutoHyphens")
        ppr.insert_element_before(sa, "w:kinsoku", "w:wordWrap", "w:overflowPunct", "w:topLinePunct",
                                  "w:autoSpaceDE", "w:autoSpaceDN", "w:bidi", "w:adjustRightInd", "w:snapToGrid",
                                  "w:spacing", "w:ind", "w:contextualSpacing", "w:mirrorIndents",
                                  "w:suppressOverlap", "w:jc", "w:textDirection", "w:textAlignment",
                                  "w:textboxTightWrap", "w:outlineLvl", "w:divId", "w:cnfStyle", "w:rPr",
                                  "w:sectPr", "w:pPrChange")

    def props(self, date):
        """Свойства документа: название, автор, дата создания по факту, без служебных сведений python-docx."""
        cp = self.doc.core_properties
        cp.title = TITLE
        cp.subject = "Методические указания к лабораторной работе"
        cp.author = AUTHOR
        cp.last_modified_by = AUTHOR
        cp.comments = ""
        cp.keywords = "метаповерхность, патч-антенна, круговая поляризация"
        cp.category = "Методические указания"
        cp.created = date
        cp.modified = date
        cp.revision = 1
        cp.language = "ru-RU"
        self.strip_template()

    def strip_template(self):
        """Следы шаблона python-docx: связь с customXml (стиль библиографии из шаблона) и миниатюра пустой первой
        страницы удаляются (части без связей в пакет не пишутся), docProps/app.xml заменяется своим (приложение,
        организация; статистику Word дописывает patch_docx_app после выгрузки PDF)."""
        part = self.doc.part
        for rid, rel in list(part.rels.items()):
            if rel.reltype.endswith("/customXml"):
                del part.rels[rid]
        pkg = part.package
        for rid, rel in list(pkg.rels.items()):
            if rel.reltype.endswith("/metadata/thumbnail"):
                del pkg.rels[rid]
        for p_ in pkg.iter_parts():
            if str(p_.partname) == "/docProps/app.xml":
                p_._blob = app_xml().encode("utf-8")

    def _setup(self):
        doc = self.doc
        sett = doc.settings.element                  # автоматический перенос слов (русский язык задан в стилях)
        for tag in ("w:autoHyphenation", "w:consecutiveHyphenLimit"):
            for old in sett.findall(qn(tag)):
                sett.remove(old)
        ah = OxmlElement("w:autoHyphenation")
        ah.set(qn("w:val"), "true")
        hl = OxmlElement("w:consecutiveHyphenLimit")
        hl.set(qn("w:val"), "2")
        dts = sett.find(qn("w:defaultTabStop"))
        if dts is not None:
            dts.addnext(ah)
        else:
            sett.append(ah)
        ah.addnext(hl)
        sec = doc.sections[0]
        sec.page_width, sec.page_height = Mm(210), Mm(297)
        sec.left_margin, sec.right_margin, sec.top_margin, sec.bottom_margin = Mm(30), Mm(15), Mm(20), Mm(20)
        sec.footer_distance = Mm(10)
        sec.header_distance = Mm(10)
        sec.different_first_page_header_footer = True
        st = doc.styles["Normal"]
        st.font.name = FONT
        st.font.size = Pt(12)
        self._fonts(st.element)
        pf = st.paragraph_format
        pf.line_spacing = LINE
        pf.space_after = Pt(0)
        pf.space_before = Pt(0)
        pf.first_line_indent = Cm(1.25)
        pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        pf.widow_control = True
        self._lang(st.element)
        for name, size, before, after in (("Heading 1", 14, 12, 6), ("Heading 2", 12, 10, 4),
                                          ("Heading 3", 12, 8, 3)):
            h = doc.styles[name]
            h.font.name = FONT
            h.font.size = Pt(size)
            h.font.bold = True
            h.font.italic = False
            h.font.color.rgb = RGBColor(0, 0, 0)
            self._fonts(h.element)
            self._lang(h.element)
            hp = h.paragraph_format
            hp.space_before = Pt(before)
            hp.space_after = Pt(after)
            hp.keep_with_next = True
            hp.first_line_indent = Cm(1.25)
            hp.left_indent = Cm(0)
            hp.alignment = WD_ALIGN_PARAGRAPH.LEFT
            hp.line_spacing = LINE
            self.no_hyph(h.element)
        fp = sec.footer.paragraphs[0]
        fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        fp.paragraph_format.first_line_indent = Cm(0)
        fld = OxmlElement("w:fldSimple")
        fld.set(qn("w:instr"), "PAGE")
        r = OxmlElement("w:r")
        t = OxmlElement("w:t")
        t.text = "2"
        r.append(t)
        fld.append(r)
        fp._p.append(fld)

    def rich(self, par, text, size=None, bold=False, italic=False, color=None):
        text = text.replace("K_стU", KST)            # строки из словаря характеристик
        text = text.replace("²", "^{2}")             # степень атрибутом надстрочного знака в том же шрифте
        # неразрывный пробел между числом и единицей, вокруг знаков сравнения и перед коротким числом в конце
        # оборота («таблице 3.», «≤ 2.»): строка там не рвётся
        text = re.sub(r"(\d) (?=(?:(?:мм|см|мкм|МГц|ГГц|дБи|дБм|дБ|Ом|нс|мин|м|шт|ч)(?![А-Яа-яёЁ])|%|°))",
                      r"\1" + NBSP, text)
        text = re.sub(r" ([≤≥=≈<>]) ", NBSP + r"\1" + NBSP, text)
        # короткая формула в строке («(x − y)/√2», «R + L», «1 − |Г|²») не рвётся на знаке плюс или минус
        text = re.sub(r"(?<=[\w)*}|²°]) ([+−]) (?=[\w(*|√])", NBSP + r"\1" + NBSP, text)
        text = re.sub(r"(?<=[А-Яа-яёЁ]) (?=\d{1,3}(?:,\d{1,2})?[.;)](?:\s|$))", NBSP, text)
        # «поз.», «п.», «табл.», «рис.» и номер за ними не разрываются («Шпильки поз.» / «11, 12»)
        text = re.sub(r"(?<![\w.])([Пп]оз\.|[Пп]\.|[Тт]абл\.|[Рр]ис\.) (?=\d)", r"\1" + NBSP, text)
        self.texts.append(plain(text))
        text = re.sub(r"(?<=\d)-(?=\d)", NBHY, text)    # диапазон чисел не переносится по дефису
        text = re.sub(r"(?<![\w)\]])-(?=\d)", MINUS, text)     # отрицательное число: знак минус, не дефис
        tok = re.compile(r"(\*\*[^*]+\*\*|\*[^*]+\*|_\{[^}]*\}|\^\{[^}]*\}|\n)")
        pos = 0

        def run(t, b=False, i=False, sub=False, sup=False):
            if not t:
                return
            r = par.add_run(t)
            if bold or b:                            # False не писать: иначе run гасит жирный стиль заголовка
                r.bold = True
            if italic or i:
                r.italic = True
            if sub:
                r.font.subscript = True
            if sup:
                r.font.superscript = True
            if size:
                r.font.size = Pt(size)
            if color:
                r.font.color.rgb = RGBColor.from_string(color.lstrip("#"))
        for m in tok.finditer(text):
            run(text[pos:m.start()])
            t = m.group(0)
            if t == "\n":
                par.add_run().add_break()
            elif t.startswith("**"):
                run(t[2:-2], b=True)
            elif t.startswith("*"):
                run(t[1:-1], i=True)
            elif t.startswith("_{"):
                run(t[2:-1], sub=True)
            else:
                run(t[2:-1], sup=True)
            pos = m.end()
        run(text[pos:])
        return par

    def p(self, text, indent=True, align=None, size=None, before=0, after=0, keep=False, bold=False, italic=False,
          color=None):
        """Абзац основного текста: элемент, который отложенный рисунок может пропустить вперёд себя."""
        cont = bool(self.elems) and self.elems[-1]["t"] == "f" and text[:1].islower()
        if cont and self._last_formula is not None:          # «где ...» после формулы: формула не отрывается от него
            for fp_ in self._last_formula:
                fp_.paragraph_format.keep_with_next = True
        par = self._para(text, indent, align, size, before, after, keep, bold, italic, color)
        self.elems.append(dict(t="p", m=plain(text.replace("K_стU", KST))))
        self._last_par = par
        self._tick()
        return par

    def pl(self, text, indent=True, **kw):
        """Абзац перед формулой: длинный делится по последнему предложению, и короткий хвост, который вводит
        формулу, держится с ней отдельным абзацем (длинный абзац целиком не тянется на следующую страницу)."""
        if len(plain(text)) > LEAD_MAX:
            for m in reversed(list(re.finditer(r"\. (?=[А-ЯЁA-Z*Δ])", text))):
                tail = text[m.end():]
                if len(plain(tail)) <= LEAD_MAX:
                    self.p(text[:m.end() - 1], indent=indent, **kw)
                    return self.p(tail, indent=True, **kw)
        return self.p(text, indent=indent, **kw)

    def _tick(self):
        if self.pending:
            self.pending[-1] -= 1
            if self.pending[-1] <= 0:
                self._flush()

    def _flush(self):
        if self.pending:
            _, put, _ = self.pending
            self.pending = None
            put()

    def _para(self, text, indent=True, align=None, size=None, before=0, after=0, keep=False, bold=False,
              italic=False, color=None):
        par = self.doc.add_paragraph()
        f = par.paragraph_format
        if not indent:
            f.first_line_indent = Cm(0)
        if align == "center":
            par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        elif align == "left":
            par.alignment = WD_ALIGN_PARAGRAPH.LEFT
        elif align == "right":
            par.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        f.space_before = Pt(before)
        f.space_after = Pt(after)
        if keep:
            f.keep_with_next = True
        self.rich(par, text, size=size, bold=bold, italic=italic, color=color)
        return par

    def items(self, lst, fmt="%d)"):
        for n, t in enumerate(lst):
            self.p((fmt % (n + 1)) + " " + t)

    def h(self, level, text, new_page=False, center=False):
        self._flush()
        self.elems.append(dict(t="h", m=plain(text)))
        par = self.doc.add_paragraph(style="Heading %d" % level)
        if new_page:
            par.paragraph_format.page_break_before = True
        if center:
            par.alignment = WD_ALIGN_PARAGRAPH.CENTER
            par.paragraph_format.first_line_indent = Cm(0)
        mm = re.match(r"(\d+(?:\.\d+)+)\s", text)
        if mm:
            self.secnums.add(mm.group(1))
        self.rich(par, text)
        return par

    def page_break(self):
        self._flush()
        self.elems.append(dict(t="h"))
        self.doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

    def formula(self, key, latex, number=True):
        """Формула Word с номером справа (таблица без рамок); элемент текста, который отложенный рисунок может
        пропустить вперёд себя вместе с соседними абзацами."""
        if self.elems and self.elems[-1]["t"] == "p" and self._last_par is not None and \
                len(self.elems[-1].get("m") or "") <= LEAD_MAX:
            # короткий абзац перед формулой не отрывается от неё; длинный не держится, иначе цепочка «абзац,
            # формула, где ..., формула» становится неразрывной и оставляет пустоту внизу страницы
            self._last_par.paragraph_format.keep_with_next = True
        self.elems.append(dict(t="f"))
        xml = Math(latex).xml()
        self.texts.append(re.sub(r"<[^>]+>", "", xml))
        if not number:
            par = self.doc.add_paragraph()
            par.paragraph_format.first_line_indent = Cm(0)
            par.paragraph_format.space_before = Pt(3)
            par.paragraph_format.space_after = Pt(3)
            par._p.append(parse_xml(xml))
            self._last_formula = [par]
            self._tick()
            return
        if key not in self.eqs:
            self.eqs.append(key)
        n = self.eq_no(key)
        t = self.doc.add_table(rows=1, cols=2)
        t.autofit = False
        self._tbl_layout(t, [TW_CM - 1.6, 1.6], borders=False)
        c0, c1 = t.cell(0, 0), t.cell(0, 1)
        p0 = c0.paragraphs[0]
        p0.paragraph_format.first_line_indent = Cm(0)
        p0.paragraph_format.space_before = Pt(2)
        p0.paragraph_format.space_after = Pt(2)
        p0._p.append(parse_xml(xml))
        p1 = c1.paragraphs[0]
        p1.paragraph_format.first_line_indent = Cm(0)
        p1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p1.add_run("(%d)" % n)
        for c in (c0, c1):
            c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        self._last_formula = [p0, p1]
        self._tick()

    def _tbl_layout(self, t, widths, borders=True, cell_mar=0.08):
        tbl = t._tbl
        tblPr = tbl.tblPr
        lay = OxmlElement("w:tblLayout")
        lay.set(qn("w:type"), "fixed")
        tblPr.append(lay)
        tw = OxmlElement("w:tblW")
        tw.set(qn("w:w"), str(int(sum(widths) / 2.54 * 1440)))
        tw.set(qn("w:type"), "dxa")
        for old in tblPr.findall(qn("w:tblW")):
            tblPr.remove(old)
        tblPr.append(tw)
        bd = OxmlElement("w:tblBorders")
        for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
            el = OxmlElement("w:" + edge)
            el.set(qn("w:val"), "single" if borders else "nil")
            if borders:
                el.set(qn("w:sz"), "4")
                el.set(qn("w:space"), "0")
                el.set(qn("w:color"), "000000")
            bd.append(el)
        tblPr.append(bd)
        mar = OxmlElement("w:tblCellMar")
        for edge in ("left", "right"):
            el = OxmlElement("w:" + edge)
            el.set(qn("w:w"), str(int(cell_mar / 2.54 * 1440)))
            el.set(qn("w:type"), "dxa")
            mar.append(el)
        tblPr.append(mar)
        grid = tbl.tblGrid
        for gc, w in zip(grid.findall(qn("w:gridCol")), widths):
            gc.set(qn("w:w"), str(int(w / 2.54 * 1440)))
        for row in t.rows:
            for c, w in zip(row.cells, widths):
                c.width = Cm(w)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER

    def table(self, key, title, header, rows, widths, font=10, align=None, first_bold=False, note=None,
              split=False):
        """Таблица с заголовком «Таблица N – ...». Отложенный рисунок может пропустить её вперёд себя; план второго
        прохода может и саму таблицу отложить на k следующих абзацев (пустота перед таблицей внизу страницы).
        split: таблица с длинными ячейками рвётся между строками (шапка повторяется), иначе малая таблица не рвётся."""
        if key not in self.tabs:
            self.tabs.append(key)
        cap_t = "Таблица %d – %s" % (self.tab_no(key), title)
        tk = "t:" + key
        self.elems.append(dict(t="t", key=tk, m=plain(cap_t.replace("K_стU", KST))))
        hfont = header_font(header, widths, font, self.warn, key)
        k = int(((self.plan or {}).get("defer") or {}).get(tk, 0)) if self.pending is None else 0
        if k > 0:
            self.pending = [tk, lambda: self._put_table(key, cap_t, header, rows, widths, font, align, first_bold,
                                                        note, hfont, split), k]
            return None
        t = self._put_table(key, cap_t, header, rows, widths, font, align, first_bold, note, hfont, split)
        self._tick()
        return t

    def _put_table(self, key, cap_t, header, rows, widths, font, align, first_bold, note, hfont, split=False):
        cp = self._para(cap_t, indent=False, align="left", before=6, after=3, keep=True, size=11)
        cp.paragraph_format.keep_together = True
        self.no_hyph(cp)
        t = self.doc.add_table(rows=1 + len(rows), cols=len(header))
        t.autofit = False
        self._tbl_layout(t, widths)
        align = align or (["left"] + ["center"] * (len(header) - 1))

        def fill(cell, text, bold=False, al="left", keep=False, fs=font, hyph=True):
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            par = cell.paragraphs[0]
            pf = par.paragraph_format
            pf.first_line_indent = Cm(0)
            pf.line_spacing = 1.0
            pf.space_before = Pt(1)
            pf.space_after = Pt(1)
            if keep:
                pf.keep_with_next = True
            if not hyph:
                self.no_hyph(par)
            par.alignment = {"left": WD_ALIGN_PARAGRAPH.LEFT, "center": WD_ALIGN_PARAGRAPH.CENTER,
                             "right": WD_ALIGN_PARAGRAPH.RIGHT}[al]
            self.rich(par, str(text), size=fs, bold=bold)
        for j, hd in enumerate(header):
            fill(t.rows[0].cells[j], hd, bold=True, al="center", keep=True, fs=hfont, hyph=False)
        trPr = t.rows[0]._tr.get_or_add_trPr()
        th = OxmlElement("w:tblHeader")
        th.set(qn("w:val"), "true")
        trPr.append(th)
        for i, row in enumerate(rows):
            tr = t.rows[i + 1]
            if not split:                            # у таблицы с длинными ячейками (split) строка может перейти на
                cs = OxmlElement("w:cantSplit")      # следующую страницу (шапка повторяется): иначе высокая строка
                cs.set(qn("w:val"), "true")          # уходит на новую страницу целиком и оставляет пустоту
                tr._tr.get_or_add_trPr().append(cs)
            cells = list(tr.cells)
            for j, val in enumerate(row):
                if val is None:                      # None: ячейка сливается с левой
                    continue
                keep_row = False if split else ((i < len(rows) - 1) or bool(note)) if len(rows) <= 8 else (i < 2)
                # малую таблицу
                # не разрывать, примечание под таблицей не отрывать от неё
                fill(cells[j], val, bold=(first_bold and j == 0), al=align[j], keep=keep_row)
            j = 0
            while j < len(row):
                if row[j] is not None:
                    k = j
                    while k + 1 < len(row) and row[k + 1] is None:
                        k += 1
                    if k > j:
                        cells[j].merge(cells[k])
                    j = k + 1
                else:
                    j += 1
        if note:
            self._para(note, indent=True, size=10, before=2, after=4)
        else:
            sp = self.doc.add_paragraph()
            sp.paragraph_format.space_after = Pt(2)
            sp.paragraph_format.line_spacing = 0.8
        return t

    def figure(self, key, path, caption, width_cm=TW_CM):
        """Рисунок с подписью. План второго прохода может отложить рисунок на k следующих элементов (абзацев и
        таблиц), которые заполнят пустоту перед ним, или уменьшить его ширину (scale)."""
        self._flush()
        self.elems.append(dict(t="fig", key=key))
        if key not in self.figs:
            self.figs.append(key)
        k = int(((self.plan or {}).get("defer") or {}).get(key, 0))
        if k > 0:
            self.pending = [key, lambda: self._put_figure(key, path, caption, width_cm), k]
            return
        self._put_figure(key, path, caption, width_cm)

    def _put_figure(self, key, path, caption, width_cm):
        sc = float(((self.plan or {}).get("scale") or {}).get(key, 1.0))
        par = self.doc.add_paragraph()
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        f = par.paragraph_format
        f.first_line_indent = Cm(0)
        f.space_before = Pt(6)
        f.keep_with_next = True
        f.line_spacing = 1.0
        if self.plan is not None:
            par.add_run().add_picture(str(path), width=Cm(width_cm * sc))
        cp = self._para("Рисунок %s – %s" % (self.fref(key), caption), indent=False, align="center", size=11,
                        after=6)
        cp.paragraph_format.keep_together = True
        self.no_hyph(cp)
        return par


# ====================================================================== текст
def kind_title(it):
    """Название свойства платы: заголовок из набора (title), иначе по виду."""
    return it.get("title") or it.get("kind_ru") or ""


def label_of(it):
    t = kind_title(it)
    return "%s «%s»" % (it["key"], t) if t else it["key"]


def verdict_words(st):
    return D.VERDICT_WORDS.get(st or "", "не оценивалось")


def purpose(it):
    """Назначение МП (замысел, не вывод расчёта) по общему словарю пакета."""
    return D.KIND_WHAT.get(it["kind"], D.KIND_WHAT["other"])


def hand_words(X):
    h = float(X["P0"]["hand"])
    return dict(adj="правой" if h >= 0 else "левой", nom="правая" if h >= 0 else "левая",
                other="левую" if h >= 0 else "правую", u="(*x* + *y*)/√2" if h >= 0 else "(*x* − *y*)/√2",
                v="(*x* − *y*)/√2" if h >= 0 else "(*x* + *y*)/√2")


def gam_of_k(k):
    return (k - 1.0) / (k + 1.0)


def mismatch_db(k):
    g = gam_of_k(k)
    return -10 * math.log10(1 - g * g)


def ring_cut_diag(P):
    """По какой диагонали патча срезаны углы колец (местные углы (+x', -y') и (-x', +y'), повёрнутые на rot)."""
    rr = math.radians(float(P.get("rot") or 0.0))
    dx, dy = math.cos(rr) + math.sin(rr), math.sin(rr) - math.cos(rr)
    h = float(P.get("hand") or 1)
    return "u" if abs(dx + dy * h) >= abs(dx - dy * h) else "v"


def board_words(bc, bj=None):
    """Рисунок платы словами (для подраздела 2.5)."""
    if bc["kind"] == "loop":
        sq = abs(bc["long"] - bc["short"]) < 1e-6
        s = "%s %s×%s мм, полоска %s мм" % ("квадратное кольцо" if sq else "петля", fg(bc["long"]), fg(bc["short"]),
                                           fg(bc["wm"]))
        if not sq:
            s += {"u": ", вдоль диагонали *u*", "v": ", вдоль диагонали *v*", "x": ", вдоль оси *x*",
                  "y": ", вдоль оси *y*"}.get(bc["along"], "")
        if bc.get("cut"):
            s += ", углы срезаны катетом %s мм по диагонали *%s*" % (fg(round(bc["cm"], 2)), bc["cut"])
        return s
    gi = bc["gi"]
    N = bc["N"]
    Ny = int(bc["P"].get("Nmy") or N)
    r2 = lambda v: fg(round(float(v), 2))   # noqa: E731
    s = "решётка %d×%d колец %s×%s мм с шагом %s мм, полоска %s мм" % (N, Ny, r2(gi["am"]), r2(gi["amy"]),
                                                                    r2(gi["pm"]), r2(gi["wm"]))
    nc = bc["n_corner"]
    same = (bj or {}).get("same_diag")
    if nc:
        if nc == 2:
            s += ", без двух колец над %s углами патча" % ("срезанными" if same else "целыми")
        else:
            s += ", без %d колец у двух %s углов патча" % (nc, "срезанных" if same else "целых")
    if bc["scaled"]:
        s += ", %d угловых кольца изменены" % bc["scaled"]
    if gi["cm"] > 1e-6:
        s += ", углы колец срезаны катетом %s мм по диагонали *%s*" % (fg(round(gi["cm"], 2)), ring_cut_diag(bc["P"]))
    return s


def sec_title(B, X):
    ch = X["ch"]
    hw = hand_words(X)
    lm = X.get("lab_meta") or {}                     # «lab» в описании набора: составитель, факультет, кафедра, УДК
    for t in ("Министерство науки и высшего образования Российской Федерации",
              "Московский государственный технический университет имени Н. Э. Баумана"):
        B.p(t, indent=False, align="center", size=13, after=2)
    B.p(lm.get("faculty") or DEPT[0], indent=False, align="center", size=12, before=6)
    B.p(lm.get("department") or DEPT[1], indent=False, align="center", size=12)
    B.p("УДК %s" % (lm.get("udc") or UDC), indent=False, align="left", size=12, before=30)
    for _ in range(5):
        B.p("", indent=False)
    B.p("МЕТАПОВЕРХНОСТИ НАД ПАТЧ-АНТЕННОЙ КРУГОВОЙ ПОЛЯРИЗАЦИИ", indent=False, align="center", size=16, bold=True,
        after=10)
    B.p("Методические указания к лабораторной работе", indent=False, align="center", size=14, after=20)
    n = len(X["items"])
    des = [L["designation"] for e, it in X["items"] for L in item_layers(it, e) if L.get("designation")]
    mp_w = "%s сменной метаповерхности" % NUM_GEN[1] if n == 1 else \
        "%s сменных метаповерхностей" % NUM_GEN.get(n, str(n))
    if len(des) != n:
        bw = "%s %s" % (NUM_BOARDS.get(len(des), "%d плат" % len(des)), ", ".join(des))
    else:
        bw = ("плата " if len(des) == 1 else "платы ") + ", ".join(des)
    B.p("Исследуемая антенна %s состоит из патч-антенны %s (%s ГГц, %s круговая поляризация) и %s (%s)." % (
        ch["assembly"], ch["patch"], fc(X["f0"], 2), hw["nom"], mp_w, bw), indent=False, align="center", size=12)
    B.p("Составитель %s" % (lm.get("compiler") or "______________________"), indent=False, align="center", size=12,
        before=40)
    if ch["errors"]:
        errs = [re.sub(r"не из ряда Резонита \(([^)]*)\)", lambda m: "не из стандартного ряда толщин FR4 (%s)" % " / ".join(
            x.strip() for x in m.group(1).split(", ")), x) for x in ch["errors"]]
        B.p("ПРОБНЫЙ ВЫПУСК: в наборе есть ошибки сборки (%s), платы в таком виде не изготавливаются."
            % "; ".join(errs), indent=False, align="center", size=11, color="#c62828", before=12)
    fp = B.doc.sections[0].first_page_footer.paragraphs[0]     # город и год внизу титульного листа
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fp.paragraph_format.first_line_indent = Cm(0)
    B.rich(fp, "Москва %s" % ch["date"][-4:], size=13)
    B.page_break()


def sec_goal(B, X):
    hw = hand_words(X)
    n = len(X["items"])
    B.h(1, "1 Цель работы")
    B.p("Цель работы состоит в том, чтобы изучить, как метаповерхность из печатных медных колец и петель, "
        "установленная над патч-антенной с %s круговой поляризацией в её ближней зоне, меняет поляризацию и "
        "направленность излучения антенны и её согласование с линией передачи, и проверить это измерением." % hw["adj"])
    B.p("%s набора рассчитана так, чтобы ярко показать одно свойство и при этом сохранить остальные характеристики "
        "патча. В работе проверяют и само свойство, и то, что остальные характеристики сохраняются (таблицы %s и "
        "%s)." % ("Метаповерхность" if n == 1 else "Каждая из %s метаповерхностей" % NUM_GEN.get(n, str(n)),
                  B.tref("props"), B.tref("verdict")))
    B.p("В работе выполняют четыре опыта.")
    B.items(["Измеряют коэффициент стоячей волны по напряжению %s исследуемой антенны без метаповерхности и с каждой "
             "метаповерхностью набора, находят полосы %s ≤ %s и %s ≤ %s и частоты минимумов %s." % (
                 KST, KST, fc(D.K_THR[0], 1), KST, fc(D.K_THR[1], 0), KST),
             "Измеряют коэффициент эллиптичности (КЭ) на оси антенны в полосе частот методом вращения линейной "
             "антенны.",
             "Измеряют коэффициент усиления (КУ) методом сравнения и его изменение при установке метаповерхности.",
             "Снимают диаграмму направленности (ДН) поворотом исследуемой антенны и находят ширину луча %s." % W05])
    B.p("Результаты сравнивают с расчётом (раздел 6) и объясняют связью патча и метаповерхности (раздел 2).")


def sec_theory(B, X):
    P0, fit, ch = X["P0"], X["fit_base"], X["ch"]
    base = ch["base"]["chars"]
    f0 = X["f0"]
    hw = hand_words(X)
    B.h(1, "2 Краткая теория")
    # ---- 2.1
    B.h(2, "2.1 Согласование, КНД и КУ")
    B.pl("Антенна согласована с линией передачи, если подведённая к ней мощность не отражается обратно в линию. "
        "Рассогласование описывают коэффициентом отражения Г и коэффициентом стоячей волны по напряжению %s %s"
        % (KST, B.cite("sazonov")))
    B.formula("gam", r"Г = \frac{Z_{2} − Z_{1}}{Z_{2} + Z_{1}},\quad K_{\text{ст}U} = \frac{1 + |Г|}{1 − |Г|},")
    k1, k2 = D.K_THR
    B.p("где *Z*_{1} это волновое сопротивление линии передачи (50 Ом), *Z*_{2} это входное сопротивление антенны. От "
        "входа отражается доля |Г|² подведённой мощности, поэтому реализованный КУ меньше КУ на потери "
        "рассогласования −10lg(1 − |Г|²) дБ. Порог %s ≤ %s соответствует |Г| ≤ %s, при этом отражается не более "
        "%s %% мощности, а потери рассогласования не больше %s дБ. Это требование к исследуемому патчу в рабочей "
        "полосе %s ГГц. Порог %s ≤ %s (|Г| ≤ %s, %s %% мощности, %s дБ) ограничивает более широкую полосу, где "
        "антенна ещё пригодна к работе с небольшими потерями." % (
            KST, fc(k1, 1), fc(gam_of_k(k1), 3), fc(100 * gam_of_k(k1) ** 2, 1), fc(mismatch_db(k1), 2),
            D.band_text_ghz(ch["base"]["band"]), KST, fc(k2, 0), fc(gam_of_k(k2), 3),
            fc(100 * gam_of_k(k2) ** 2, 0), fc(mismatch_db(k2), 2)), indent=False)
    B.pl("Направленность антенны характеризуют коэффициентом направленного действия (КНД) *D*. Он показывает, во "
        "сколько раз плотность потока мощности, излучаемой в данном направлении, больше, чем у изотропной антенны с "
        "той же излучаемой мощностью. Коэффициент усиления (КУ) учитывает ещё потери в антенне, а реализованный КУ "
        "и потери рассогласования")
    B.formula("gain", r"G = ηD,\quad G_{\text{р}} = (1 − |Г|^{2})\,ηD = η_{\text{п}}D,")
    B.p("где η это КПД антенны, η_{п} = (1 − |Г|²)η это полный КПД. КНД и КУ выражают в децибелах относительно "
        "изотропной антенны (дБи). У антенны с круговой поляризацией их находят отдельно по правой и левой круговым "
        "составляющим поля. В работе %s и %s это реализованный КУ и КНД по правой круговой составляющей в зените, "
        "%s = %s/η_{п}." % (GR, DR, DR, GR), indent=False)
    # ---- 2.2
    B.h(2, "2.2 Поляризация, коэффициент эллиптичности и их измерение")
    B.p("Поляризация волны определяется тем, как меняется во времени направление вектора *E* в плоскости, "
        "перпендикулярной направлению распространения. В общем случае конец вектора описывает эллипс поляризации "
        "(рисунок %s, а) с большой полуосью *a* и малой *b*, большая ось наклонена к оси *x* на угол τ. Если смотреть "
        "вслед уходящей волне и вектор вращается по часовой стрелке, поляризация правая, против часовой стрелки "
        "левая. Линейная (*b* = 0) и круговая (*b* = *a*) поляризации это частные случаи эллиптической %s. На "
        "рисунке %s, а эллипс показан в осях антенны *x*, *y* при взгляде на неё сверху, навстречу волне, поэтому "
        "правая КП там вращается против часовой стрелки." % (B.fref("pol"), B.cite("balanis", "sazonov"),
                                                             B.fref("pol")))
    B.formula("ke", r"\text{КЭ} = \frac{b}{a},\quad r = \frac{a}{b} = \frac{1}{\text{КЭ}},\quad "
                    r"r_{\text{дБ}} = 20\lg r,")
    rdb = 20 * math.log10(1 / D.KE_THR)
    B.pl("где КЭ это коэффициент эллиптичности (от 0 у линейной до 1 у круговой поляризации), *r* это осевое отношение. "
        "Порогу КЭ ≥ %s, по которому в работе определяют полосу КП, соответствует *r* ≤ %s дБ. В расчёте КЭ находят "
        "через амплитуды правой и левой круговых составляющих поля %s и %s" % (fc(D.KE_THR, 1), fc(rdb, 1), ER, EL),
        indent=False)
    B.formula("keRL", r"\text{КЭ} = \frac{|E_{R}| − |E_{L}|}{|E_{R}| + |E_{L}|},")
    B.pl("знак плюс соответствует правой поляризации, минус левой. Если принимать волну антенной с линейной "
        "поляризацией и поворачивать её вокруг линии визирования на угол ψ, принятая мощность меняется как",
        indent=False)
    B.formula("ppsi", r"P(ψ) = P_{\text{max}}\left[\cos^{2}(ψ − τ) + \text{КЭ}^{2}\,\sin^{2}(ψ − τ)\right] = "
                      r"A + B\cos 2(ψ − τ),")
    B.p("где *A* = %s(1 + КЭ²)/2, *B* = %s(1 − КЭ²)/2. Отсюда" % (PMAX, PMAX), indent=False)
    B.formula("kemeas", r"\text{КЭ} = \sqrt{\frac{P_{\text{min}}}{P_{\text{max}}}} = \sqrt{\frac{A − B}{A + B}},\quad "
                        r"r_{\text{дБ}} = 10\lg\frac{P_{\text{max}}}{P_{\text{min}}}.")
    B.p("Угол τ равен углу ψ, при котором мощность наибольшая. При круговой поляризации *P*(ψ) от угла не зависит, "
        "при линейной в минимуме падает до нуля (рисунок %s, б). Направление вращения по одной мощности не "
        "определить, для этого нужна фаза принятого сигнала (5.2) или антенна с известной круговой поляризацией."
        % B.fref("pol"))
    B.figure("pol", X["figs"]["pol"], "Поляризация: а) эллипс поляризации, %s КП, б) мощность на выходе повёрнутой "
             "линейной антенны по формуле %s" % (hw["nom"], B.eref("ppsi")))
    # ---- 2.3
    B.h(2, "2.3 Патч-антенна с круговой поляризацией и одной точкой питания")
    B.p("Исследуемая антенна это квадратный патч со стороной *L* = %s мм на плате FR4, поднятый над землёй %s×%s мм "
        "на %s мм. Два противоположных угла патча срезаны катетом *c* = %s мм, штырь питания стоит на оси *x* в "
        "точке *x* = %s мм (рисунок %s, а). Центральная частота патча %s = %s ГГц, рабочая полоса %s ГГц, на "
        "графиках частота отложена в долях %s." % (
            fg(P0["Lx"]), fg(P0["G"]), fg(P0["G"]), fg(P0["h"]), fg(P0["c"]), fg(P0["xf"]), B.fref("patch"), F0S,
            fc(f0, 2), D.band_text_ghz(ch["base"]["band"]), F0S))
    B.pl("Патч вместе с землёй образует резонатор %s. У квадратного патча две основные моды с токами вдоль сторон "
        "имеют одну частоту. Срезанные углы снимают это вырождение, собственными становятся моды с токами вдоль "
        "диагоналей патча *u* = %s и *v* = %s. Диагональ *v* проходит через срезанные углы и короче диагонали *u*, поэтому "
        "частота моды *v* выше (%s > %s). Штырь на оси *x* лежит под углом 45° к обеим диагоналям и возбуждает обе "
        "моды. Поле каждой моды в зените описывается резонансной кривой" % (B.cite("balanis"), hw["u"], hw["v"], FV,
                                                                            FU))
    B.formula("modes", r"E_{u} = \frac{A_{u}}{1 + jQ_{u}\left(\frac{f}{f_{u}} − \frac{f_{u}}{f}\right)},\quad "
                       r"E_{v} = \frac{A_{v}}{1 + jQ_{v}\left(\frac{f}{f_{v}} − \frac{f_{v}}{f}\right)},")
    B.p("где *A*_{u}, *A*_{v} это амплитуды возбуждения мод, %s, %s собственные частоты, %s, %s добротности мод."
        % (FU, FV, QU, QV), indent=False)
    B.pl("На частотах между %s и %s мода *u* возбуждается выше своей собственной частоты и отстаёт по фазе, мода *v* "
        "ниже своей и опережает. Волна имеет круговую поляризацию (КП), если составляющие поля по двум диагоналям "
        "равны по амплитуде и сдвинуты по фазе на 90°" % (FU, FV))
    B.formula("cp", r"\left|\frac{E_{v}}{E_{u}}\right| = 1,\quad \arg\frac{E_{v}}{E_{u}} = 90°.")
    B.p("При равных добротностях *Q* и равных амплитудах *A*_{u} = *A*_{v} условие %s выполняется на частоте "
        "%s = √(%s%s), если разнос частот мод равен" % (B.eref("cp"), FC, FU, FV), indent=False)
    B.formula("sep", r"\frac{f_{v} − f_{u}}{f_{\text{ц}}} = \frac{1}{Q}.")
    B.p("Опережает мода, диагональ которой проходит через срезанные углы, а знаки амплитуд *A*_{u} и *A*_{v} задаёт "
        "положение штыря. Поэтому направление вращения определяется взаимным расположением срезов и штыря. При "
        "срезах на диагонали *v* = %s и штыре на оси *x*, как у исследуемого патча, поляризация %s. Срезы на другой "
        "диагонали при том же положении штыря (или штырь на оси *y* при тех же срезах) дают %s поляризацию. Поворот "
        "всей антенны вокруг оси *z* направление вращения не меняет, поворачивается только эллипс поляризации."
        % (hw["v"], hw["nom"], hw["other"]))
    kc = ke_band_coef(D.KE_THR)
    bw_est = kc * fit["f0m"] / fit["Q"] * 1000
    E = base["KE"]
    fq = X["ffq_base"]
    B.p("Отношение %s/%s рассчитанного поля в зените патча (рисунок %s, б) описывается формулами %s с невязкой %s %% "
        "при %s = %s ГГц, %s = %s, %s = %s ГГц, %s = %s, |*A*_{v}/*A*_{u}| = %s. Невязка это наибольшее "
        "относительное отклонение %s/%s по формулам %s от расчёта на частотах мониторов дальнего поля %s-%s ГГц. "
        "Разнос мод %d МГц, а по условию %s при *Q* = √(%s%s) = %s он должен быть %d МГц, то есть "
        "*Q*(%s − %s)/%s = %s. Вместе с неравными амплитудами это делает круговую поляризацию на оси неполной, "
        "наибольший КЭ на оси %s на %s МГц." % (
            EV, EU, B.fref("patch"), B.eref("modes"), fc(100 * fit["resid"], 1), FU, fc(fit["fu"], 3), QU,
            fc(fit["Qu"], 1), FV, fc(fit["fv"], 3), QV, fc(fit["Qv"], 1), fc(fit["C"], 2), EV, EU, B.eref("modes"),
            fc(fq[0], 2), fc(fq[-1], 2), sep_mhz(fit), B.eref("sep"), QU, QV,
            fc(fit["Q"], 1), int(D.rhu(1000 * fit["f0m"] / fit["Q"])), FV, FU, FC, fc(fit["qd"], 2),
            fc(E["axis_max"]["KE"], 2), fmhz(E["axis_max"]["f"])))
    B.figure("patch", X["figs"]["patch"], "Патч со срезанными углами: а) диагонали мод *u* и *v*, б) отношение "
             "составляющих поля в зените и КЭ на оси без метаповерхности по расчёту")
    B.p("Полоса круговой поляризации одной пары мод узкая. Если условие %s выполнено точно, из %s для КЭ ≥ %s "
        "следует ширина полосы" % (B.eref("sep"), B.eref("modes"), fc(D.KE_THR, 1)), indent=True)
    B.formula("bw", r"\frac{Δf_{\text{КЭ}}}{f_{\text{ц}}} ≈ \frac{%s}{Q}," % fc(kc, 2))
    b14 = base["K"]["band_1.4"]
    B.p("у патча это %d МГц. По расчёту полоса КЭ ≥ %s на оси %s, а полоса %s ≤ %s намного шире, %s. Полосу КП "
        "расширяет только снижение добротности при соответственно большем разносе частот мод по условию %s (при "
        "прежнем разносе сдвиг фаз мод станет меньше 90°) или ещё один резонанс." % (
            int(D.rhu(bw_est)), fc(D.KE_THR, 1), band_cell(E["band_axis_0.7"], short=True, unit=True), KST,
            fc(D.K_THR[0], 1), band_cell(b14, short=True, unit=True), B.eref("sep")), indent=False)
    sec_ms(B, X)
    sec_boards(B, X)


def sec_ms(B, X):
    f0 = X["f0"]
    l0 = lam0(f0)
    B.h(2, "2.4 Метаповерхность над патчем")
    arr = [(e, it, X["boards"][it["key"]]) for e, it in X["items"]]
    allb = [bc for _, _, bb in arr for bc in bb if bc]
    pms = sorted({bc["pm"] for bc in allb if bc["kind"] == "array"})
    loops = [bc for bc in allb if bc["kind"] == "loop"]
    arrs = [bc for bc in allb if bc["kind"] == "array"]
    gms = [bc["gm"] for bc in allb]

    def rng(vals, f, nd=None):
        lo, hi = min(vals), max(vals)
        a, b = (f(lo), f(hi)) if nd is None else (fc(lo, nd), fc(hi, nd))
        return a if a == b else "%s-%s" % (a, b)
    gz = [bc["gm"] for bc in arrs] or gms
    lg = [bc["gm"] for bc in loops]
    rz = l0 / (2 * math.pi)
    sq = [bc for bc in loops if bc.get("square")]
    el = [bc for bc in loops if not bc.get("square")]
    both = bool(sq and el)
    loop_ins = "одной петлёй или одним кольцом" if both else "одним кольцом" if sq else "одной петлёй"
    loop_short = "петлёй или кольцом" if both else "кольцом" if sq else "петлёй"
    loop_nom = "петля или кольцо" if both else "кольцо" if sq else "петля"
    loop_gen = "петли или кольца" if both else "кольца" if sq else "петли"
    loop_gpl = "петель и колец" if both else "колец" if sq else "петель"
    cites = B.cite("ta2015", "patent", "nasim2016", "chaimool_pier")
    # сколько плат с петлёй или кольцом стоит над патчем у каждой МП (по данным набора)
    nl = [(it["key"], [bc for bc in bb if bc["kind"] == "loop"]) for _, it, bb in arr]
    nl = [(k, v) for k, v in nl if v]
    stacks = [(k, v) for k, v in nl if len(v) > 1]        # МП с двумя и более такими платами одна над другой
    if stacks:
        grp = {}
        for k, v in nl:
            grp.setdefault(len(v), []).append(k)
        cnt_w = {1: "одна", 2: "две", 3: "три"}
        cnt_po = {1: "по одной", 2: "по две", 3: "по три"}
        if len(grp) == 1:
            n_ = next(iter(grp))
            above_w = "%s платы, каждая с %s" % (cnt_po.get(n_, "по %d" % n_), loop_ins)
        else:
            above_w = "платы с %s (%s)" % (loop_ins, ", ".join(
                "у %s %s" % (join_and(ks), (cnt_po if len(ks) > 1 else cnt_w).get(n_, str(n_)))
                for n_, ks in sorted(grp.items())))
    else:
        above_w = "платы с %s" % loop_ins
    t = ("Метаповерхностью (МП) называют тонкую структуру из малых по сравнению с длиной волны элементов, "
         "расположенных с малым шагом. ")
    if arrs:
        t += ("В работе это платы FR4 с решётками медных колец (шаг колец %s мм, это %s λ_{0}, λ_{0} = %s мм на %s)%s. "
              "Платы с решётками стоят над патчем на %s мм (до %s λ_{0}), в ближней реактивной зоне патча, где "
              "запасённая энергия поля больше излучаемой, поэтому решётка работает как часть резонатора и меняет "
              "частоты, добротности и поля мод *u* и *v* %s." % (
                  rng(pms, lambda v: fg(round(v, 2))), rng([x / l0 for x in pms], None, 2), fc(l0, 0), F0S,
                  (", над которыми стоят %s" % above_w) if loops else "",
                  rng(gz, lambda v: fg(round(v, 2))), fc(max(gz) / l0, 2), cites))
    else:
        t += "В работе это платы FR4 с %s над патчем %s." % (loop_ins, cites)
    if loops:
        t += (" Платы с %s стоят на высоте %s мм (%s λ_{0}), у границы реактивной зоны%s (для малого излучателя она "
              "около λ_{0}/2π ≈ %s мм), и связаны с патчем и реактивно, и через излучение." % (
                  loop_short, rng(lg, lambda v: fg(round(v, 2))), rng([g / l0 for g in lg], None, 2),
                  " и дальше" if max(lg) > 1.5 * rz else "", fc(rz, 0)))
    B.p(t)
    rings_am = sorted({bc["am"] for bc in arrs})
    eps_m = max(float(it["board"]["eps_m"]) for _, it, _ in arr)
    efac = math.sqrt((eps_m + 1) / 2)                     # ε_эфф не больше (ε + 1)/2: поле кольца наполовину в FR4
    fb = X["fit_base"]
    fits_ok = [f for f in (X["fits"].get(it["key"]) for _, it, _ in arr) if f and f["resid"] <= FIT_OK]
    ups = any(mhz_int(f["fu"]) > mhz_int(fb["fu"]) or mhz_int(f["fv"]) > mhz_int(fb["fv"]) for f in fits_ok)
    if rings_am:
        rp = [bc["perim"] for bc in arrs]
        B.p("**Ёмкостная нагрузка.** Кольцо решётки со стороной %s мм имеет периметр %s λ_{0} с учётом срезанных "
            "углов. Даже если поле кольца наполовину в FR4 и эффективная проницаемость равна (ε + 1)/2 = %s, "
            "электрический периметр не больше %s λ_{0}, меньше длины волны. Поэтому отдельное кольцо нерезонансно "
            "(собственная частота не ниже %s ГГц) и ведёт себя как ёмкость, а резонанс всей решётки в расчёте не "
            "определялся. Одна такая решётка близко к патчу добавляет электрическую энергию и понижает частоты мод, "
            "как диэлектрическое покрытие %s.%s" % (
                rng(rings_am, lambda v: fg(round(v, 2))), rng([p_ / l0 for p_ in rp], None, 2),
                fc(efac ** 2, 2), fc(max(rp) / l0 * efac, 2), fc(C_MMGHZ / (max(rp) * efac), 1),
                B.cite("bahl1982"),
                (" В МП набора над решёткой стоят ещё платы с %s, вся структура связана, и частоты мод по расчёту "
                 "смещаются не только вниз (таблица %s)." % (loop_short, B.tref("modes"))) if (ups and loops) else ""))
        if any(bc.get("n_corner") for bc in arrs):
            B.p("**Анизотропия решётки.** У решёток набора нет колец у двух противоположных углов, поэтому вдоль "
                "диагоналей *u* и *v* решётка устроена по-разному и на моды действует по-разному. Так МП меняет "
                "отношение амплитуд и сдвиг фаз составляющих поля по диагоналям, то есть условие %s, а с ним и КЭ. "
                "Какую моду решётка смещает сильнее, по одному расположению колец сказать нельзя%s. Что получилось по "
                "расчёту, показывают таблицы %s и %s. Анизотропная МП меняет поляризацию и в обратную сторону, из "
                "линейной в круговую %s." % (
                    B.eref("cp"), ", так как она работает вместе с платами над ней" if loops else "",
                    B.tref("modes"), B.tref("rho"), B.cite("zhu2013")))
    if loops:
        t = ("**%s над патчем.** Наведённый ток %s переизлучает волну, которая в зените складывается с волной патча, "
             "как у директора волнового канала %s. Директор настраивают выше рабочей частоты, тогда его сопротивление "
             "ёмкостное, наведённый ток опережает по фазе, и с учётом набега фазы на пути до директора "
             "переизлучённое поле усиливает поле излучателя в направлении на директор (элемент, настроенный ниже "
             "рабочей частоты, работает как рефлектор). Периметр %s набора %s λ_{0}, меньше длины волны в воздухе, а "
             "FR4 понижает их собственную частоту (в расчёте она не определялась)." % (
                 cap(loop_nom), loop_gen, B.cite("balanis"), loop_gpl,
                 rng([bc["perim"] / l0 for bc in loops], None, 2)))
        if sq:
            t += " Квадратное кольцо по симметрии связано с модами *u* и *v* одинаково."
        eld = [bc for bc in el if bc["along"] in ("u", "v")]
        if eld:
            d_ = eld[0]["along"]
            t += (" Петля, вытянутая вдоль диагонали *%s*, связана с модами по-разному, по геометрии в основном с "
                  "модой *%s*." % (d_, d_))
        wres = wide_resonator(X)                     # МП, у которой кольцо работает как второй резонатор
        wkeys = [w_["key"] for w_ in wres]
        stacks = [(k, v) for k, v in stacks if k not in wkeys]
        if stacks:
            # два элемента один над другим: второй директор (теория волнового канала), размеры по данным набора
            down = [k for k, v in stacks if all(bc.get("square") for bc in v) and
                    all(v[i + 1]["perim"] < v[i]["perim"] - 1e-6 for i in range(len(v) - 1))]
            t += (" У %s таких элементов %s, один над другим, как несколько директоров волнового канала. Каждый "
                  "следующий директор сужает луч и поднимает КНД меньше предыдущего, и директоры обычно делают тем "
                  "короче, чем дальше они от излучателя %s.%s Вклад каждой платы отдельно в расчёте не определялся." % (
                      join_and([k for k, _ in stacks]),
                      "два" if all(len(v) == 2 for _, v in stacks) else "два или три", B.cite("balanis"),
                      (" У %s верхнее кольцо меньше нижнего (%s)." % (
                          join_and(down), ", ".join("%s мм" % " и ".join(
                              fg(round(bc["long"], 2)) for bc in reversed(v)) for k, v in stacks if k in down)))
                      if down else ""))
        if wres:
            t += " У %s кольцо и петля служат другой цели, расширению полосы согласования, о ней ниже." % join_and(wkeys)
        B.p(t)
        for w_ in wres:
            B.p(wide_theory(B, X, w_, l0))
    rows = [["без МП"] + _fit_cells(fb)]
    for e, it in X["items"]:
        rows.append([it["key"]] + _fit_cells(X["fits"].get(it["key"])))
    ref0 = X["ch"]["base"]["ref_freqs"]
    same_ref = all(it["ref_freqs"] == ref0 for _, it in X["items"])
    B.p("Частоты и добротности мод, найденные подгонкой формул %s к полю расчёта в зените, даны в таблице %s. При "
        "невязке больше %d %% поле двумя модами не описывается (к модам патча добавляется резонанс МП), и частоты мод "
        "не приводятся. Условие %s прямо проверяет таблица %s, где дано отношение составляющих поля по диагоналям "
        "%s/%s на опорных частотах *f*_{1}, %s, *f*_{2} (края и середина рабочей полосы)." % (
            B.eref("modes"), B.tref("modes"), int(round(100 * FIT_OK)), B.eref("cp"), B.tref("rho"), EV, EU, F0S))
    B.table("modes", "Моды *u* и *v* по расчёту поля в зените",
            ["Антенна", "%s, ГГц" % FU, QU, "%s, ГГц" % FV, QV, "%s − %s, МГц" % (FV, FU),
             "*Q*(%s − %s)/%s" % (FV, FU, FC), "Невязка, %"],
            rows, [2.0, 1.9, 1.5, 1.9, 1.5, 2.3, 2.9, 2.5], font=10)
    rows = []
    for nm, rh, ref, c in [("без МП", X["rho"]["без МП"], ref0, X["ch"]["base"]["chars"])] + [
            (it["key"], X["rho"].get(it["key"]) or {}, it["ref_freqs"], it["mp"]) for _, it in X["items"]]:
        vs = [rh.get(fk(q)) for q in ref]
        rows.append([nm, " / ".join(NODATA if v is None else fc(v[0], 2) for v in vs),
                     " / ".join(NODATA if v is None else "%s°" % fc(v[1], 0) for v in vs),
                     trio(c["KE"]["axis_at"], ref)])
    fl = ("на %s ГГц" % ghz_list(ref0)) if same_ref else "на *f*_{1} / %s / *f*_{2}" % F0S
    B.table("rho", "Отношение составляющих поля по диагоналям в зените по расчёту (для круговой поляризации нужны "
            "|%s/%s| = 1 и сдвиг фаз 90°)" % (EV, EU),
            ["Антенна", "|%s/%s| %s" % (EV, EU, fl), "Сдвиг фаз arg(%s/%s) %s" % (EV, EU, fl), "КЭ на оси %s" % fl],
            rows, [2.1, 4.7, 5.0, 4.7], font=10)


def n_minima(n):
    """Число минимумов словами: «один минимум», «два минимума» (цифра рядом с «МП» читается как номер МП)."""
    return {1: "один минимум", 2: "два минимума", 3: "три минимума", 4: "четыре минимума"}.get(
        int(n), "%d минимумов" % int(n))


def wide_resonator(X):
    """Широкополосные МП набора, у которых над патчем стоит квадратное кольцо (второй резонатор): [{key, it, ring,
    loop (вытянутая петля вдоль диагонали патча выше кольца или None), arr (решётка без угловых колец под кольцом или
    None)}]. По данным плат набора."""
    out = []
    for _, it in X["items"]:
        if it["kind"] != "wide":
            continue
        bb = X["boards"][it["key"]]
        rings = [bc for bc in bb if bc["kind"] == "loop" and bc.get("square")]
        if not rings:
            continue
        ring = rings[0]
        loops = [bc for bc in bb if bc["kind"] == "loop" and not bc.get("square") and bc.get("along") in ("u", "v")
                 and bc["gm"] > ring["gm"]]
        arrs = [bc for bc in bb if bc["kind"] == "array" and bc.get("n_corner") and bc["gm"] < ring["gm"]]
        out.append(dict(key=it["key"], it=it, ring=ring, loop=loops[0] if loops else None,
                        arr=arrs[0] if arrs else None))
    return out


def wide_theory(B, X, w, l0):
    """Абзац теории о расширении полосы согласования вторым резонатором (кольцо над патчем) и о том, зачем над
    кольцом петля вдоль диагонали патча, а под ним решётка. Простыми словами, числа только из геометрии плат."""
    ring, loop, arr = w["ring"], w["loop"], w["arr"]
    t = ("**Кольцо как второй резонатор.** Полосу согласования расширяют, добавляя к антенне второй резонатор, "
         "связанный с первым полем. У пары связанных резонаторов два резонанса, и на кривой %s вместо одного минимума "
         "получаются два, так устроены и двухэтажные патч-антенны %s. У %s вторым резонатором служит квадратное "
         "кольцо %s." % (KST, B.cite("balanis"), w["key"], plata(ring, "gen", "платы МП")))
    # кольцо над патчем и директор, и второй резонатор сразу: по периметру одно от другого не отличить (у других МП
    # набора кольца не меньше, а названы директорами), поэтому довод не периметр, а подбор размеров и высот расчётом
    big = [it_["key"] for _, it_ in X["items"] if it_["key"] != w["key"] and any(
        bc["kind"] == "loop" and bc.get("square") and bc["perim"] >= ring["perim"] - 1e-6
        for bc in X["boards"][it_["key"]])]
    ms_ = (w["it"]["mp"]["K"].get("minima") or [])
    mb_ = (w["it"]["base"]["K"].get("minima") or [])
    ga_, gb_ = (D.at(w["it"]["mp"], "G", "GR_at", w["it"]["f0"]), D.at(w["it"]["base"], "G", "GR_at", w["it"]["f0"]))
    gup_ = None not in (ga_, gb_) and round(ga_, 2) - round(gb_, 2) >= D.KEEP["g_same"] - 1e-9
    t += (" Кольцо или петля над патчем всегда действует двояко: наведённый ток переизлучает волну (действие "
          "директора, см. выше) и через связь с патчем меняет входное сопротивление антенны (действие второго "
          "резонатора). Собственная частота кольца в расчёте не определялась, и по периметру (%s λ_{0}) эти "
          "действия не различить%s. Какое из них заметнее, зависит от размеров и высот плат, они подобраны "
          "расчётом под свойство каждой МП. У %s так, что %sполоса согласования расширяется (числа в 2.5.1)%s." % (
              fc(ring["perim"] / l0, 2),
              (": у %s есть кольца не меньше, и там они описаны как директоры" % join_and(big)) if big else "",
              w["key"],
              ("на кривой %s получаются %s (%s МГц) и " % (KST, n_minima(len(ms_)),
                                                         " и ".join(fmhz(m_["f"]) for m_ in ms_)))
              if len(ms_) > len(mb_) and len(ms_) > 1 else "",
              ", а рост КУ у неё попутный" if gup_ else ""))
    t += (" Кольцо квадратное и стоит над центром патча, поэтому с модами *u* и *v* оно связано одинаково и вносит в "
          "обе одну и ту же нагрузку. От этой нагрузки полоса согласования расширяется, но добротность мод падает, а "
          "по условию %s при меньшей добротности тот же разнос частот мод даёт сдвиг фаз меньше 90°. Поэтому одно "
          "кольцо расширяет полосу согласования, но ухудшает круговую поляризацию." % B.eref("sep"))
    if loop:
        d_ = loop["along"]
        o_ = "v" if d_ == "u" else "u"
        t += (" Круговую поляризацию возвращает петля %s, вытянутая вдоль диагонали *%s*. Поле моды *%s* направлено "
              "вдоль длинных сторон петли и наводит в ней ток, а поле моды *%s* направлено поперёк и петлю почти не "
              "возбуждает. Петля действует в основном на моду *%s*: она снимает с этой моды часть нагрузки, внесённой "
              "кольцом, и возвращает сдвиг фаз мод к 90°, а входное сопротивление в середине полосы к уровню патча." % (
                  plata(loop, "gen", "платы МП"), d_, d_, o_, d_))
    if arr:
        t += (" Решётка %s без двух угловых колец действует на моды по-разному (см. выше) и поддерживает разнос их "
              "частот." % plata(arr, "gen", "платы МП"))
    return t


def sep_mhz(fit):
    """Разнос мод f_v - f_u, МГц, по напечатанным частотам мод (в ГГц с тремя знаками)."""
    return mhz_int(fit["fv"]) - mhz_int(fit["fu"])


def _fit_cells(fit):
    if not fit:
        return [NODATA, None, None, None, None, None, "-"]
    if fit["resid"] > FIT_OK:
        return ["двумя модами не описывается", None, None, None, None, None, fc(100 * fit["resid"], 1)]
    return [fc(fit["fu"], 3), fc(fit["Qu"], 1), fc(fit["fv"], 3), fc(fit["Qv"], 1),
            str(sep_mhz(fit)), fc(fit["qd"], 2), fc(100 * fit["resid"], 1)]


def kit_structure(X):
    """Состав МП набора одной фразой по данным: сколько плат у каждой МП, что на нижней плате и на платах над ней,
    куда обращена медь. Пусто, если все МП из одной платы."""
    bbs = [(it["key"], X["boards"][it["key"]]) for _, it in X["items"]]
    if all(len(bb) == 1 for _, bb in bbs):
        return ""
    grp = {}
    for k, bb in bbs:
        grp.setdefault(len(bb), []).append(k)
    if len(grp) == 1:
        n_ = next(iter(grp))
        t = "%s состоит из %s." % ("Каждая МП" if len(bbs) > 1 else "МП", n_boards_words(n_))
    else:
        t = cap(join_and(["%s %s из %s" % (join_and(ks), "состоят" if len(ks) > 1 else "состоит", n_boards_words(n_))
                          for n_, ks in sorted(grp.items())], last=", ")) + "."
    multi = [bb for _, bb in bbs if len(bb) > 1]
    if all(bb[0]["kind"] == "array" and all(bc["kind"] == "loop" for bc in bb[1:]) for bb in multi):
        ups = [bc for bb in multi for bc in bb[1:]]
        sq, el = any(bc.get("square") for bc in ups), any(not bc.get("square") for bc in ups)
        t += " На нижней плате решётка колец, на каждой плате над ней %s." % (
            "одна петля или одно кольцо" if (sq and el) else "одно кольцо" if sq else "одна петля")
    sides = {bc["side"] for _, bb in bbs for bc in bb}
    if sides == {1}:
        t += " Все платы стоят медью вверх."
    elif sides == {-1}:
        t += " Все платы стоят медью к патчу."
    return t


def kit_contrast(X):
    """Свойства МП набора рядом: по столбцу на главную величину каждого вида МП набора (полосы K_стU ≤ 1,4 и ≤ 2, G_R
    и ширина луча, КЭ на оси в рабочей полосе) и наибольший K_стU в рабочей полосе, строки без МП и с каждой МП. Своя
    величина каждой МП выделена жирным. -> (шапка, строки, ширины, фразы «что даёт МП» по напечатанным числам) или
    None, если видов с такой величиной в наборе нет."""
    items = [it for _, it in X["items"]]
    kinds = []
    for it in items:
        if it["kind"] in ("wide", "gain", "pol") and it["kind"] not in kinds:
            kinds.append(it["kind"])
    if not kinds:
        return None
    ch = X["ch"]

    def beam(c, f0):
        d = c["DN"]["hpbw_R"].get(fk(f0)) or {}
        return [(d.get(p) or {}).get("w") for p in ("0", "90")]

    def kbw(c):
        return [(c["K"].get(k_) or {}).get("mhz") for k_ in K_BANDS]

    def cell(c, f0, k):
        if k == "wide":
            return [" / ".join(("%d" % v_) if v_ is not None else "нет" for v_ in kbw(c))]
        if k == "gain":
            g, ws = D.at(c, "G", "GR_at", f0), beam(c, f0)
            return [NODATA if g is None else fc(g, G_ND),
                    NODATA if None in ws else "%s° / %s°" % (fc(ws[0], 0), fc(ws[1], 0))]
        lo, hi = c["KE"]["axis_range_band"]
        return [NODATA if None in (lo, hi) else "от %s до %s" % (fthr(lo, D.KE_THR), fthr(hi, D.KE_THR))]
    head = {"wide": ["Полосы %s ≤ %s / ≤ %s, МГц" % (KST, fc(D.K_THR[0], 1), fc(D.K_THR[1], 0))],
            "gain": ["%s на %s, дБи" % (GR, F0S), "%s правой КП на %s, φ = 0° / 90°" % (W05, F0S)],
            "pol": ["КЭ на оси в рабочей полосе"]}
    wid = {"wide": [3.0], "gain": [2.0, 2.9], "pol": [3.3]}
    header = ["Антенна"] + [h for k in kinds for h in head[k]] + ["Наибольший %s в рабочей полосе" % KST]
    w0 = [w for k in kinds for w in wid[k]] + [2.9]
    sc = (TW_CM - 1.7) / sum(w0)
    widths = [1.7] + [round(w * sc, 2) for w in w0]
    bc = ch["base"]["chars"]
    rows = [["без МП"] + [v for k in kinds for v in cell(bc, ch["base"]["f0"], k)] +
            [fthr(bc["K"]["max_band"]["K"], D.K_THR[0])]]
    says = []
    for it in items:
        mp, b, f0 = it["mp"], it["base"], it["f0"]
        r = [it["key"]]
        for k in kinds:
            v = cell(mp, f0, k)
            r += [("**%s**" % x) if (k == it["kind"] and x not in (NODATA,)) else x for x in v]
        r.append(fthr(mp["K"]["max_band"]["K"], D.K_THR[0]))
        rows.append(r)
        if it["kind"] == "wide":
            # главная величина широкополосной МП это полоса согласования: названы те полосы, которые по расчёту шире
            pr = [(t_, a_, c_) for t_, a_, c_ in zip(K_BAND_THR, kbw(mp), kbw(b)) if None not in (a_, c_) and a_ > c_]
            if pr and pr[0][0] == K_BAND_THR[0]:
                says.append("%s расширяет полосу согласования, %s" % (it["key"], " и ".join(
                    "полоса %s ≤ %s %d против %d МГц" % (KST, t_, a_, c_) for t_, a_, c_ in pr)))
        elif it["kind"] == "gain":
            g1, g2 = D.at(mp, "G", "GR_at", f0), D.at(b, "G", "GR_at", f0)
            ws, wb = beam(mp, f0), beam(b, f0)
            if None not in (g1, g2):
                t = "%s %s %s на %s дБ" % (it["key"], "поднимает" if g1 >= g2 else "снижает", GR,
                                           fc(abs(rdp(g1, g2, G_ND)), G_ND))
                if None not in ws + wb:
                    t += " и %s" % narrower(list(zip(wb, ws))).replace("уже на", "сужает луч на").replace(
                        "шире на", "расширяет луч на").replace("меняется на", "меняет ширину луча на")
                says.append(t)
        elif it["kind"] == "pol":
            lo, hi = mp["KE"]["axis_range_band"]
            if None not in (lo, hi):
                em = max(abs(lo), abs(hi), 1e-6)
                says.append("%s делает поляризацию %s, |КЭ| в рабочей полосе не больше %s (осевое отношение не меньше "
                            "%s дБ)" % (it["key"], "почти линейной" if em <= D.VERDICT["pol_lin"][0] else
                                        "эллиптической", fc(em, 2), fc(20 * math.log10(1 / em), 1)))
    # различимость свойств: показывает ли какая-нибудь МП чужое свойство по порогам пакета (pkg_mpdata.VERDICT)
    V = getattr(D, "VERDICT", {})
    kb14 = (bc["K"].get(K_BANDS[0]) or {}).get("mhz")
    bws = (getattr(D, "KEEP", {}).get("bw_same") or (15.0, 0.10))
    thr_j = max(float(bws[0]), float(bws[1]) * kb14) if kb14 else float(bws[0])   # порог свойства, как в pkg_mpdata
    thr_g = float((V.get("gain_db") or (1.0,))[0])
    thr_p = float((V.get("pol_lin") or (0.3,))[0])
    names = {"wide": "полоса %s ≤ %s шире, чем у патча, не меньше чем на %d МГц" % (
        KST, fc(D.K_THR[0], 1), int(math.ceil(thr_j - 1e-9))),
             "gain": "%s выше не меньше чем на %s дБ" % (GR, fc(thr_g, 0)),
             "pol": "|КЭ| на оси в рабочей полосе не больше %s" % fc(thr_p, 1)}
    extra = []
    for it in items:
        mp, b, f0 = it["mp"], it["base"], it["f0"]
        for k in kinds:
            if k == it["kind"]:
                continue
            if k == "wide":
                A_ = mp["K"].get(K_BANDS[0]) or {}
                am_, bm_ = A_.get("mhz"), (b["K"].get(K_BANDS[0]) or {}).get("mhz")
                hit = (am_ is not None and A_.get("overlap_mhz", 0) >= A_.get("band_mhz", 1) and
                       (am_ - (bm_ or 0)) >= thr_j - 1e-9)
                w = "расширяет и полосу согласования (полоса %s ≤ %s %s МГц)" % (KST, fc(D.K_THR[0], 1),
                                                                               am_ if am_ is not None else "")
            elif k == "gain":
                g1, g2 = D.at(mp, "G", "GR_at", f0), D.at(b, "G", "GR_at", f0)
                hit = None not in (g1, g2) and rdp(g1, g2, G_ND) >= thr_g
                w = "поднимает и %s (на %s дБ)" % (GR, fc(rdp(g1, g2, G_ND), G_ND) if hit else "")
            else:
                lo, hi = mp["KE"]["axis_range_band"]
                hit = None not in (lo, hi) and max(abs(lo), abs(hi)) <= thr_p
                w = "делает и поляризацию почти линейной"
            if hit:
                extra.append("%s %s" % (it["key"], w))
    # то же по величинам, которые измеряют в опытах 3 и 4: КУ по обеим поляризациям G и луч суммы R + L
    meas_x, why_x = [], []
    gains = [it for it in items if it["kind"] == "gain"]
    for it in items:
        if it["kind"] == "gain":
            continue
        mp, b, f0 = it["mp"], it["base"], it["f0"]
        gt, gb = D.at(mp, "G", "Gtot_at", f0), D.at(b, "G", "Gtot_at", f0)
        if None in (gt, gb) or rdp(gt, gb, G_ND) < thr_g:
            continue
        hs = (X.get("hp_sum") or {}).get(it["key"]) or {}
        ds = [((hs.get("b") or {}).get(p), (hs.get("m") or {}).get(p)) for p in ("0", "90")]
        bt = (", луч суммы R + L %s" % narrower(ds)) if all(None not in x for x in ds) else ""
        meas_x.append("%s (*G* выше на %s дБ%s)" % (it["key"], fc(rdp(gt, gb, G_ND), G_ND), bt))
        g1, g2 = D.at(mp, "G", "GR_at", f0), D.at(b, "G", "GR_at", f0)
        if None not in (g1, g2) and g1 < g2:
            why_x.append("у %s по правой КП усиление падает (%s %s против %s дБи у патча)" % (
                it["key"], GR, fc(g1, G_ND), fc(g2, G_ND)))
    if len(items) > 1 and len(kinds) > 1:
        crit = join_and([names[k] for k in kinds], last=", ")
        if extra:
            cross = "По принятым порогам (%s) кроме своего свойства %s." % (crit, join_and(extra))
        else:
            cross = "По принятым порогам (%s) каждая МП показывает только своё свойство." % crit
        if meas_x:
            cross += (" Но в опытах 3 и 4 измеряют не %s, а КУ по обеим поляризациям *G* и луч суммы R + L, и по ним "
                      "направленной выглядит и %s. Её свойством остаётся поляризация, потому что %s%s. Различает "
                      "такие МП опыт 2 (КЭ)." % (
                          GR, join_and(meas_x), join_and(why_x) if why_x else "главное изменение у неё в КЭ",
                          (", а у %s растёт" % join_and([g_["key"] for g_ in gains])) if (gains and why_x) else ""))
    else:
        cross = ""
    return header, rows, widths, says, cross


def sec_boards(B, X):
    B.h(2, "2.5 Метаповерхности набора")
    side_any = any(pn["kind"] == "side" for pn in X["lay_panels"])
    st = kit_structure(X)
    B.p("Платы набора показаны на рисунке %s (штрихом патч под платой, точкой штырь питания, диагонали *u* и *v* как "
        "на рисунке %s)%s, высоты плат над патчем даны также в таблице %s.%s Разности величин с МП и без МП вычислены "
        "по приведённым (округлённым) значениям." % (
            B.fref("lay"), B.fref("patch"),
            ", справа в каждой строке вид сбоку в одном масштабе с высотами низа плат над медью патча" if side_any
            else "", B.tref("mount"), (" " + st) if st else ""))
    kc = kit_contrast(X)
    if kc:
        header, rows_c, widths, says, cross = kc
        n = len(X["items"])
        B.p("%s рассчитана так, чтобы ярко показать одно свойство и при этом сохранить остальные характеристики "
            "патча. Главные величины свойств сведены в таблицу %s, своя величина каждой МП выделена жирным.%s%s Что "
            "каждая МП сохраняет из характеристик патча и чем за свойство заплачено, перечислено в таблице %s." % (
                "Метаповерхность" if n == 1 else "Каждая МП", B.tref("props"),
                (" По расчёту %s." % join_and(says, last=", ")) if says else "", (" " + cross) if cross else "",
                B.tref("verdict")))
        B.table("props", "Свойства МП набора рядом с патчем без МП по расчёту", header, rows_c, widths, font=9)
    else:
        B.p("Что каждая МП сохраняет из характеристик патча и чем за свойство заплачено, показано в таблице %s."
            % B.tref("verdict"))
    lets = X["lay_letters"]

    def span(ls):
        return ls[0] if len(ls) == 1 else "%s), %s" % (ls[0], ls[1]) if len(ls) == 2 else "%s)-%s" % (ls[0], ls[-1])
    if side_any:
        cap_ = ("Платы МП, виды сверху (платы каждой МП снизу вверх) и вид сбоку с высотами низа плат над медью "
                "патча в мм: " + ", ".join("%s) %s" % (span(lets[it["key"]]), it["key"]) for _, it in X["items"]))
    else:
        cap_ = "Раскладка плат МП, вид сверху: " + ", ".join(
            "%s) %s, плата %s" % (pn["letter"], pn["key"], pn["des"]) for pn in X["lay_panels"])
    for n, (e, it) in enumerate(X["items"]):
        B.h(3, "2.5.%d %s" % (n + 1, label_of(it)))
        pars = mp_paragraphs(B, X, e, it)
        B.p(pars[0])
        if n == 0:                                   # общий рисунок после описания первой МП
            B.figure("lay", X["figs"]["lay"], cap_)
        for t in pars[1:]:
            B.p(t)


def _mode_words(fit, fb, tmodes, esep, f0):
    """Что показывает подгонка мод (только при малой невязке): сдвиги f_u и f_v, добротности, Q(f_v - f_u)/f_ц и где
    лежит f0 относительно частот мод. При большой невязке только сам факт, без выводов о модах."""
    if not fit:
        return ""
    if fit["resid"] > FIT_OK:
        return ("Поле в зените с этой МП двумя модами не описывается (невязка %s %%, таблица %s), к модам патча "
                "добавляется резонанс МП." % (fc(100 * fit["resid"], 1), tmodes))
    du, dv = mhz_int(fit["fu"]) - mhz_int(fb["fu"]), mhz_int(fit["fv"]) - mhz_int(fb["fv"])   # по таблице мод

    def mv1(d):
        return "почти не изменилась" if abs(d) < 5 else "%s на %d МГц" % ("опустилась" if d < 0 else "поднялась",
                                                                           abs(d))
    if du < -4 and dv < -4:
        mv = "частоты мод *u* и *v* опустились на %d и %d МГц" % (abs(du), abs(dv))
    elif du > 4 and dv > 4:
        mv = "частоты мод *u* и *v* поднялись на %d и %d МГц" % (abs(du), abs(dv))
    else:
        mv = "частота моды *u* %s, моды *v* %s" % (mv1(du), mv1(dv))
    t = ("По подгонке мод (таблица %s) %s, добротности %s и %s (без МП %s и %s), *Q*(%s − %s)/%s = %s (без МП %s)." % (
        tmodes, mv, fc(fit["Qu"], 1), fc(fit["Qv"], 1), fc(fb["Qu"], 1), fc(fb["Qv"], 1), FV, FU, FC,
        fc(fit["qd"], 2), fc(fb["qd"], 2)))
    q = fit["qd"]
    if f0 <= fit["fu"]:
        t += (" Частота %s оказалась ниже частот обеих мод (%s = %s ГГц), там обе моды возбуждаются ниже своих "
              "резонансов и почти в фазе." % (F0S, FU, fc(fit["fu"], 3)))
    elif f0 >= fit["fv"]:
        t += (" Частота %s оказалась выше частот обеих мод (%s = %s ГГц), там обе моды возбуждаются выше своих "
              "резонансов и почти в фазе." % (F0S, FV, fc(fit["fv"], 3)))
    elif abs(q - 1) <= 0.3:
        t += " Частота %s лежит между частотами мод, условие %s выполняется %s." % (
            F0S, esep, "почти точно" if abs(q - 1) <= 0.1 else "приближённо")
    elif q > 1.3:
        t += " Разнос мод больше нужного по условию %s." % esep
    else:
        t += " Разнос мод меньше нужного по условию %s, сдвиг фаз мод меньше 90°." % esep
    return t


def lay_ref(B, X, it):
    """Ссылка на панели платы в общем рисунке раскладки: «3, а и б»."""
    ls = X["lay_letters"].get(it["key"]) or []
    if len(ls) > 2:
        return "%s, %s-%s" % (B.fref("lay"), ls[0], ls[-1])
    return "%s, %s" % (B.fref("lay"), " и ".join(ls)) if ls else B.fref("lay")


def mech_text(B, X, e, it):
    """Механизм по данным расчёта: отношение составляющих поля по диагоналям (таблица rho), подгонка мод, действие
    плат с петлёй или кольцом как директоров (по КУ и ширине луча). Без утверждений, которых данные не
    подтверждают."""
    bcs = X["boards"][it["key"]]
    loops = [bc for bc in bcs if bc["kind"] == "loop"]
    mp, b = it["mp"], it["base"]
    f0, ref = it["f0"], it["ref_freqs"]
    ts = []
    rm, rb = rho_rng(X["rho"].get(it["key"]) or {}, ref), rho_rng(X["rho"]["без МП"], ref)
    e0 = D.at(mp, "KE", "axis_at", f0)
    if rm and rb:
        tr = B.tref("rho")
        if e0 is not None and abs(e0) <= D.VERDICT["pol_lin"][1]:
            ts.append("По таблице %s сдвиг фаз составляющих поля по диагоналям в рабочей полосе с этой МП %s (без МП "
                      "%s), |%s/%s| %s. Сдвиг фаз далёк от 90°, поэтому поле близко к линейному." % (
                          tr, rng_txt(rm[2], rm[3], 0, "°"), rng_txt(rb[2], rb[3], 0, "°"), EV, EU,
                          rng_txt(rm[0], rm[1], 2)))
        else:
            t = ("По таблице %s в рабочей полосе |%s/%s| меняется %s (без МП %s), сдвиг фаз %s (без МП %s)." % (
                tr, EV, EU, rng_txt(rm[0], rm[1], 2), rng_txt(rb[0], rb[1], 2), rng_txt(rm[2], rm[3], 0, "°"),
                rng_txt(rb[2], rb[3], 0, "°")))
            im = max(abs(math.log(rm[0])), abs(math.log(rm[1])))      # неравенство амплитуд на краях полосы
            ib = max(abs(math.log(rb[0])), abs(math.log(rb[1])))
            pm_ = max(abs(rm[2] - 90), abs(rm[3] - 90))
            pb_ = max(abs(rb[2] - 90), abs(rb[3] - 90))
            if im < 0.7 * ib and pm_ <= pb_ + 5:
                t += (" Амплитуды составляющих на краях рабочей полосы ближе друг к другу, чем без МП, поэтому КЭ там "
                      "выше.")
            elif abs(im - ib) <= 0.1 and pm_ <= pb_ + 5:
                t += " Отношение составляющих почти то же, что без МП, поэтому круговая поляризация сохраняется."
            ts.append(t)
    mw = _mode_words(X["fits"].get(it["key"]), X["fit_base"], B.tref("modes"), B.eref("sep"), f0)
    if mw:
        ts.append(mw)
    gt, gb = D.at(mp, "G", "Gtot_at", f0), D.at(b, "G", "Gtot_at", f0)
    hs = X["hp_sum"].get(it["key"]) or {}
    if loops and None not in (gt, gb) and hs:
        dg = rdp(gt, gb, G_ND)
        ds = [(hs["b"].get(p), hs["m"].get(p)) for p in ("0", "90")]
        if dg >= D.VERDICT["gain_db"][1] and all(None not in x for x in ds) and any(
                rdp(x[0], x[1], 0) > 0 for x in ds):
            lin = e0 is not None and abs(e0) <= D.VERDICT["pol_lin"][1]
            l0 = lam0(f0)
            sq = all(bc.get("square") for bc in loops)
            if len(loops) == 1:
                bc = loops[0]
                who = ("директора, роль которого по геометрии может играть %s %s на высоте %s λ_{0}" % (
                    "кольцо" if sq else "петля", plata(bc, "gen", "платы МП"), fc(bc["gm"] / l0, 2)))
            else:
                who = ("директоров волнового канала, роль которых по геометрии могут играть %s %s плат на высотах %s "
                       "λ_{0}" % ("кольца" if sq else "петли и кольца",
                                  join_and([adj_case(bc["name"], "gen") for bc in loops]),
                                  join_and([fc(bc["gm"] / l0, 2) for bc in loops])))
            if it["kind"] == "wide" and any(w_["key"] == it["key"] for w_ in wide_resonator(X)):
                # кольцо и петля этой МП служат полосе согласования, рост КУ у неё попутный
                ts.append("Попутно КУ по обеим поляризациям на %s ГГц выше на %s дБ, луч суммы R + L в сечениях φ = 0° "
                          "и 90° %s: кольцо и петля над патчем переизлучают волну в зенит, как директоры волнового "
                          "канала." % (fc(f0, 2), fc(dg, G_ND), narrower(ds)))
            else:
                ts.append("КУ по обеим поляризациям на %s ГГц выше на %s дБ, луч суммы R + L в сечениях φ = 0° и 90° "
                          "%s%s. Это согласуется с действием %s (вклад каждой платы отдельно не рассчитывался)." % (
                              fc(f0, 2), fc(dg, G_ND), narrower(ds),
                              " (у почти линейной поляризации ширина луча в двух главных плоскостях разная)" if lin
                              else "", who))
    return " ".join(ts)


def wide_mech(B, X, it):
    """Как широкополосная МП с кольцом получает своё свойство, по данным расчёта готовой МП: два минимума K_стU
    вместо одного (второй резонанс), сдвиг фаз составляющих поля по диагоналям (таблица rho). Пусто, если у МП нет
    кольца над патчем."""
    ws = [w_ for w_ in wide_resonator(X) if w_["key"] == it["key"]]
    if not ws:
        return ""
    w = ws[0]
    mp, b = it["mp"], it["base"]
    ms, mb = mp["K"].get("minima") or [], b["K"].get("minima") or []

    def mins(lst):
        return " и ".join("%s на %s МГц" % (fthr(m_["K"], D.K_THR[0]), fmhz(m_["f"])) for m_ in lst)
    t = ("Широкую полосу согласования даёт кольцо %s: вместе с патчем оно образует пару связанных резонаторов (2.4)." %
         plata(w["ring"], "gen", "платы МП"))
    if len(ms) > len(mb) and mb:
        t += (" По расчёту на кривой %s с %s %s, %s, а у патча без МП %s, %s." % (
            KST, it["key"], n_minima(len(ms)), mins(ms), n_minima(len(mb)), mins(mb)))
    elif ms and mb:
        t += " По расчёту минимумы %s с МП %s, у патча без МП %s." % (KST, mins(ms), mins(mb))
    rm = rho_rng(X["rho"].get(it["key"]) or {}, it["ref_freqs"])
    rb = rho_rng(X["rho"]["без МП"], it["ref_freqs"])
    rh0 = (X["rho"].get(it["key"]) or {}).get(fk(it["f0"]))
    if w["loop"]:
        t += " Петля %s вдоль диагонали *%s* возвращает сдвиг фаз мод к 90°" % (
            plata(w["loop"], "gen", "платы МП"), w["loop"]["along"])
        if rm and rb and rh0 and abs(rh0[1] - 90) <= 15:
            t += " (по таблице %s на %s он равен %s°)" % (B.tref("rho"), F0S, fc(rh0[1], 0))
        t += "."
    if w["arr"]:
        t += " Решётка %s поддерживает разнос частот мод." % plata(w["arr"], "gen", "платы МП")
    t += (" Роль каждой платы установлена расчётами промежуточных вариантов (решётка и кольцо без петли, затем с "
          "петлёй) и моделью связанных резонаторов, собственные частоты кольца и петли отдельно не определялись, а "
          "числа в таблицах указаний относятся к готовой МП.")
    return t


def mp_paragraphs(B, X, e, it):
    """Абзацы подраздела МП: что на платах, механизм по данным (поле по диагоналям, моды, КУ), ожидаемое по расчёту."""
    bcs = X["boards"][it["key"]]
    up = bcs[-1]
    out = []
    side_w = "медью вверх" if up["side"] > 0 else "медью к патчу"
    if len(bcs) > 1:
        same = len({(bc["Sm"], bc["tm"]) for bc in bcs}) == 1
        if same:
            t = "МП состоит из %s FR4 %s×%s×%s мм (рисунок %s), высоты даны по низу платы над медью патча." % (
                n_boards_words(len(bcs)), fg(up["Sm"]), fg(up["Sm"]), fg(up["tm"]), lay_ref(B, X, it))
        else:
            t = "МП состоит из %s FR4 (рисунок %s), высоты даны по низу платы над медью патча." % (
                n_boards_words(len(bcs)), lay_ref(B, X, it))
        mixed = len({bc["side"] for bc in bcs}) > 1       # медь у плат этой МП с разных сторон
        for bc in bcs:
            size = "" if same else " %s×%s×%s мм" % (fg(bc["Sm"]), fg(bc["Sm"]), fg(bc["tm"]))
            if bc["gm"] < D.GM_MIN:
                where = "лежит на плате патча" if bc["k"] == 0 else "лежит на плате под ней"
            else:
                where = "стоит на высоте %s мм" % fg(round(bc["gm"], 2))
            if mixed:
                where += ", медью вверх" if bc["side"] > 0 else ", медью к патчу"
            t += " %s%s %s, на ней %s." % (cap(plata(bc)), size, where, board_words(bc, bc["bj"]))
        out.append(t)
    elif up["gm"] < D.GM_MIN:
        out.append("Плата FR4 %s×%s×%s мм лежит прямо на плате патча, %s, на ней %s (рисунок %s)." % (
            fg(up["Sm"]), fg(up["Sm"]), fg(up["tm"]), side_w, board_words(up, up["bj"]), lay_ref(B, X, it)))
    else:
        out.append("Плата FR4 %s×%s×%s мм на высоте %s мм над патчем, %s, на ней %s (рисунок %s)." % (
            fg(up["Sm"]), fg(up["Sm"]), fg(up["tm"]), fg(round(up["gm"], 2)), side_w, board_words(up, up["bj"]),
            lay_ref(B, X, it)))
    tw = wide_mech(B, X, it) if it["kind"] == "wide" else ""
    if tw:
        out.append(tw)
    t = mech_text(B, X, e, it)
    if t:
        out.append(t)
    out.append(" ".join(result_sentences(X, it)))
    return out


def k_over(c, ref, thr):
    """Опорные частоты, где K_стU выше порога: «на 2,40 ГГц K_стU = 1,43»."""
    bad = [(q, c["K"]["at"][fk(q)]) for q in ref if c["K"]["at"].get(fk(q)) is not None and
           c["K"]["at"][fk(q)] > thr + 1e-9]
    return ", ".join("на %s ГГц %s = %s" % (fc(q, 2), KST, fthr(v, thr)) for q, v in bad)


def result_sentences(X, it):
    """Ожидаемое по расчёту: главная величина свойства против патча без МП и вывод (только из характеристик). Что
    сохраняется и цена свойства даны в сводной таблице (keeps_costs)."""
    mp, b = it["mp"], it["base"]
    f0 = it["f0"]
    f0s = fc(f0, 2)
    ref = it["ref_freqs"]
    k = it["kind"]
    v = it["verdict"]
    st = v.get("status") or ""
    res = []
    kt = KST + " ≤ " + fc(D.K_THR[0], 1)
    et = "КЭ ≥ %s на оси" % fc(D.KE_THR, 1)
    if k == "wide":
        # главная величина: полосы согласования по уровням 1,4 и 2 против патча без МП
        parts = []
        for thr_, key_ in zip(K_BAND_THR, K_BANDS):
            sm, sb = seg_of(mp["K"].get(key_) or {}), seg_of(b["K"].get(key_) or {})
            if sm and sb:
                parts.append("полоса %s ≤ %s с МП %s против %s без МП" % (KST, thr_, seg_txt(sm), seg_txt(sb)))
            elif sb:
                parts.append("полосы %s ≤ %s у %s с МП нет (без МП %s)" % (KST, thr_, F0S, seg_txt(sb)))
        if parts:
            res.append("По расчёту %s." % ", ".join(parts))
        km_, kb_ = mp["K"]["max_band"], b["K"]["max_band"]
        wn = wide_notes(it)
        if wn.get("hump"):
            # полоса из двух резонансов: подъём между минимумами, запас до требования, в том числе при допусках
            res.append("Полоса %s образована %s минимумами, между ними %s (%s)." % (
                kt, {2: "двумя", 3: "тремя", 4: "четырьмя"}.get(wn["n"], "%d" % wn["n"]), wn["hump"],
                ", ".join([wn["margin"]] + ([wn["tol"]] if wn.get("tol") else []))))
        if wn.get("way"):
            res.append("Расширилась она %s (%s), а наибольший %s внутри рабочей полосы %s, %s на %s МГц (без МП %s "
                       "на %s МГц)." % (wn["way"], wn["edges"], KST, wn["inside"], fthr(km_["K"], D.K_THR[0]),
                                        fmhz(km_["f"]), fthr(kb_["K"], D.K_THR[0]), fmhz(kb_["f"])))
        else:
            res.append("Наибольший %s в рабочей полосе %s на %s МГц (без МП %s на %s МГц)." % (
                KST, fthr(km_["K"], D.K_THR[0]), fmhz(km_["f"]), fthr(kb_["K"], D.K_THR[0]), fmhz(kb_["f"])))
        # круговая поляризация должна сохраниться: КЭ на оси и полоса КЭ (попутная характеристика)
        bm, bb = mp["KE"]["band_axis_0.7"], b["KE"]["band_axis_0.7"]
        sm, sb = seg_of(bm), seg_of(bb)
        lo_, hi_ = mp["KE"]["axis_range_band"]
        blo, bhi = b["KE"]["axis_range_band"]
        t = "КЭ на оси в рабочей полосе от %s до %s (без МП от %s до %s)" % (
            fthr(lo_, D.KE_THR), fthr(hi_, D.KE_THR), fthr(blo, D.KE_THR), fthr(bhi, D.KE_THR))
        if sm:
            t += ", полоса %s %s%s против %s без МП" % (
                et, seg_txt(sm), "" if bm.get("at_f0") else " (полоса не содержит %s)" % F0S,
                seg_txt(sb) if sb else "нет")
        res.append(t + ".")
    elif k == "gain":
        a, c_ = D.at(mp, "G", "DR_at", f0), D.at(b, "G", "DR_at", f0)
        g1, g2 = D.at(mp, "G", "GR_at", f0), D.at(b, "G", "GR_at", f0)
        if None not in (a, c_, g1, g2):
            dg = [rdp(D.at(mp, "G", "GR_at", q), D.at(b, "G", "GR_at", q), G_ND) for q in ref
                  if None not in (D.at(mp, "G", "GR_at", q), D.at(b, "G", "GR_at", q))]
            res.append("По расчёту на %s ГГц КУ по правой КП %s = %s дБи, это %s, чем без МП (%s дБи), в рабочей "
                       "полосе выигрыш от %s до %s дБ. КНД %s = %s дБи, %s." % (
                           f0s, GR, fc(g1, G_ND), dsign(rdp(g1, g2, G_ND), G_ND), fc(g2, G_ND), fc(min(dg), G_ND),
                           fc(max(dg), G_ND), DR, fc(a, G_ND), dsign(rdp(a, c_, G_ND), G_ND)))
        bm = (mp["DN"]["hpbw_R"].get(fk(f0)) or {})
        bb = (b["DN"]["hpbw_R"].get(fk(f0)) or {})
        ws = [(bm.get(p) or {}).get("w") for p in ("0", "90")]
        wb = [(bb.get(p) or {}).get("w") for p in ("0", "90")]
        if None not in ws + wb:
            res.append("Ширина луча %s по правой КП в сечениях φ = 0° и 90° равна %s° и %s° против %s° и %s° без МП." % (
                W05, fc(ws[0], 0), fc(ws[1], 0), fc(wb[0], 0), fc(wb[1], 0)))
    elif k == "pol":
        e0 = D.at(mp, "KE", "axis_at", f0)
        lo_, hi_ = mp["KE"]["axis_range_band"]
        tau = mp["pol"]["tau_at"].get(fk(f0))
        emax = max(abs(lo_), abs(hi_), 1e-6)
        t = ("По расчёту КЭ на оси на %s ГГц %s (без МП %s), в рабочей полосе от %s до %s, осевое отношение не "
             "меньше %s дБ." % (f0s, sg_txt(e0), sg_txt(D.at(b, "KE", "axis_at", f0)), sg_txt(lo_), sg_txt(hi_),
                                fc(20 * math.log10(1 / emax), 1)))
        if tau is not None and e0 is not None and abs(e0) <= D.TAU_KE_MAX:
            t += " Большая ось эллипса наклонена к оси *x* на τ = %s°." % fc(tau, 0)
        res.append(t)
        gt, gr = D.at(mp, "G", "Gtot_at", f0), D.at(mp, "G", "GR_at", f0)
        if None not in (gt, gr):
            res.append("КУ по обеим поляризациям %s дБи (без МП %s дБи), из него на правую КП приходится %s = %s дБи."
                       % (fc(gt, G_ND), fc(D.at(b, "G", "Gtot_at", f0), G_ND), GR, fc(gr, G_ND)))
    elif k == "tune":
        km, kb = seg_of(mp["K"]["band_1.4"]), seg_of(b["K"]["band_1.4"])
        if km and kb:
            res.append("По расчёту середина полосы %s %s (%s против %s без МП)." % (
                kt, shift_words(seg_mid(km) - seg_mid(kb)), seg_txt(km), seg_txt(kb)))
        res.append("Максимум КЭ на оси на %s МГц против %s МГц без МП." % (fmhz(mp["KE"]["axis_max"]["f"]),
                                                                          fmhz(b["KE"]["axis_max"]["f"])))
    else:
        res.append("По расчёту " + band_sent(kt, mp["K"]["band_1.4"], b["K"]["band_1.4"], low=True))
        res.append(band_sent(et, mp["KE"]["band_axis_0.7"], b["KE"]["band_axis_0.7"]))
    # вывод о свойстве, что сохранено и что стало хуже, даны один раз в сводной таблице раздела 6 (verdict_cells)
    return res


def tol_words(it):
    """Разброс при допусках, отсчитанный от номинала на той же сетке: главная величина свойства («полоса КЭ ≥ 0,7
    на оси меняется от −6 до +4 МГц») и наибольший K_стU в рабочей полосе с названием отклонения, которое меняет его
    сильнее всего. Без номинала диапазон самих значений."""
    tl = [t for t in it.get("tol") or [] if not t.get("missing")]
    if not tl:
        return ""
    f0 = it["f0"]
    nom = it.get("tol_nom") or {}
    if nom.get("missing"):
        nom = {}

    def sg(x, nd):
        s_ = fc(abs(x), nd)
        return s_ if s_ == fc(0, nd) else ("+" if x > 0 else MINUS) + s_

    def span(get, nd, unit="", dunit=None):
        vals = [x for x in (get(t) for t in tl) if x is not None]
        if not vals:
            return ""
        nv = get(nom) if nom else None
        if nv is None:                                  # номинала на сетке допусков нет: сами значения
            a_, b_ = fc(min(vals), nd), fc(max(vals), nd)
            if a_ == b_:
                a_, b_ = fc(min(vals), nd + 1), fc(max(vals), nd + 1)
            return ("%s%s" % (a_, unit)) if a_ == b_ else ("от %s до %s%s" % (a_, b_, unit))
        du = unit if dunit is None else dunit
        # разности по напечатанным значениям (как в таблице допусков паспорта): 0,05 и 0,01 это +0,04
        lo, hi = rnd(min(vals), nd) - rnd(nv, nd), rnd(max(vals), nd) - rnd(nv, nd)
        if fc(max(abs(lo), abs(hi)), nd) == fc(0, nd):
            return "меняется меньше чем на %s%s" % (fc(10.0 ** -nd, nd), du)
        if lo < 0 < hi and fc(-lo, nd) == fc(hi, nd):
            return "меняется не больше чем на ±%s%s" % (fc(hi, nd), du)
        return "меняется от %s до %s%s" % (sg(lo, nd), sg(hi, nd), du)
    k = it["kind"]
    out = []
    if k == "wide":
        s_ = span(lambda t: t.get("K_band_14"), 0, " МГц")
        if s_:
            out.append("полоса %s ≤ %s %s" % (KST, fc(D.K_THR[0], 1), s_))
        # подъём K_стU между двумя минимумами: то же правило и те же данные, что в разделе допусков паспорта
        hh = [(D.wide_hump({"hump": t.get("K_hump")}), t) for t in tl] if hasattr(D, "wide_hump") else []
        hh = [(h_, t_) for h_, t_ in hh if h_]
        if hh:
            brk = [(h_, t_) for h_, t_ in hh if not h_["ok"]]
            req_ = fc(D.KEEP["k_req"], 1)
            if brk:
                out.append("между двумя минимумами %s поднимается выше %s при %s %s, полоса %s ≤ %s при этом "
                           "обрывается у подъёма" % (
                               KST, req_, "отклонении" if len(brk) == 1 else "отклонениях",
                               join_and(["«%s» (%s)" % (t_.get("label") or "", fc(h_["K"], 2)) for h_, t_ in brk]),
                               KST, req_))
            else:
                hw, tw_ = max(hh, key=lambda p_: p_[0]["raw"])
                hn = D.wide_hump({"hump": nom.get("K_hump")}) if nom else None
                out.append("между двумя минимумами %s поднимается не выше %s (отклонение «%s»%s), полоса %s ≤ %s ни "
                           "при одном отклонении не рвётся" % (
                               KST, fc(hw["K"], 2), tw_.get("label") or "",
                               (", номинал на сетке расчёта допусков %s" % fc(hn["K"], 2)) if hn else "", KST, req_))
    elif k == "gain":
        s_ = span(lambda t: t.get("GR_f0"), G_ND, " дБи", " дБ")         # в формате таблицы КУ
        if s_:
            out.append("%s на %s ГГц %s" % (GR, fc(f0, 2), s_))
    elif k == "pol":
        s_ = span(lambda t: (t.get("KE_axis_at") or {}).get(fk(f0)), 2)
        if s_:
            out.append("КЭ на оси на %s ГГц %s" % (fc(f0, 2), s_))
    ks = [((t.get("K_max") or {}).get("K"), t.get("label") or "") for t in tl]
    ks = [x for x in ks if x[0] is not None]
    if ks:
        # запас до требования: те же данные и то же правило, что в разделе допусков паспорта (pkg_mpdata.tol_margin)
        mg = D.tol_margin(tl)
        thr = mg["req"]
        lo, hi = min(x[0] for x in ks), max(x[0] for x in ks)
        nk = (nom.get("K_max") or {}).get("K") if nom else None
        km = ((it.get("mp") or {}).get("K") or {}).get("max_band", {}).get("K")    # номинал на основной сетке
        t = "наибольший %s в рабочей полосе от %s до %s" % (KST, fc(lo, 2), fc(hi, 2))
        level = hi > thr + 1e-9 and fc(hi, 2) == fc(thr, 2)        # до сотых равно порогу, в третьем знаке выше
        if nk is not None:
            if km is not None and fc(km, 2) != fc(nk, 2):          # номинал на сетке допусков не тот, что в других
                t += " при номинале %s на сетке расчёта допусков (на основной сетке номинал %s)" % (    # таблицах
                    fc(nk, 2), fc(km, 2))
            else:
                t += " при номинале %s" % fc(nk, 2)
            worst = max(ks, key=lambda x: x[0])                    # отклонение, при котором K_стU наибольший

            def k3(ts):
                return "%s %s" % ("отклонении" if len(ts) == 1 else "отклонениях", join_and(
                    ["«%s» (до округления %s)" % (t_.get("label") or "", fc(t_["K_max"]["K"], 3)) for t_ in ts]))

            def near_txt(ts):                                      # как в паспорте: один запас числом, иначе «меньше»
                if len(ts) == 1:
                    return "запас до требования %s всего %s при %s" % (
                        fc(thr, 1), fc(thr - float(ts[0]["K_max"]["K"]), 3), k3(ts))
                return "запас до требования %s меньше %s при %s" % (fc(thr, 1), fc(D.TOL_NEAR_K, 2), k3(ts))
            said = False
            if level:                                              # все отклонения с превышением в третьем знаке
                t += ", верхнее значение на уровне требования %s, превышение только в третьем знаке при %s%s" % (
                    fc(thr, 1), k3(mg["over"]), (", " + near_txt(mg["near"]).replace(
                        "запас до требования %s " % fc(thr, 1), "запас ")) if mg["near"] else "")
                said = True
            elif hi > thr + 1e-9 and nk <= thr + 1e-9:
                # все отклонения, выводящие за требование: то же правило и те же данные, что в паспорте
                # (pkg_mpdata.tol_sens: значение, округлённое до сотых, больше требования)
                over = [((t_.get("K_max") or {}).get("K"), t_.get("label") or "") for t_ in D.tol_over(tl)]
                dk = rdp(worst[0], nk, 2)
                t += ", на сетке расчёта допусков выше требования %s при %s %s" % (
                    fc(thr, 1), "отклонении" if len(over) == 1 else "отклонениях",
                    join_and(["«%s» (%s)" % (x[1], fc(x[0], 2)) for x in over]))
                if km is not None and fc(km, 2) != fc(nk, 2):
                    t += ", прирост до %s, на основной сетке при номинале %s это около %s" % (
                        fc(dk, 2), fc(km, 2), fc(rnd(km, 2) + dk, 2))
                else:
                    t += ", прирост до %s" % fc(dk, 2)
                said = True
            elif mg["near"] and not mg["over"]:                    # требование выполнено, запас мал: названы все
                t += ", требование %s выполнено, %s" % (fc(thr, 1), near_txt(mg["near"]).replace(
                    "запас до требования %s " % fc(thr, 1), "запас "))
                said = True
            elif fc(abs(worst[0] - nk), 2) != fc(0, 2):
                t += ", наибольшее значение при отклонении «%s»" % worst[1]
            if hi <= thr + 1e-9 and not said and nk <= thr + 1e-9:   # «на грани» и «на уровне» уже сказано выше
                t += ", ни одно отклонение не выводит его за требование %s" % fc(thr, 1)
        out.append(t)
    return ", ".join(out)


def tol_kinds(it):
    """Какие отклонения посчитаны у МП, по подписям расчётов допусков: «зазоры плат», «ε FR4 плат МП», «размер колец
    нижней платы (±0,05 мм)». Только то, что есть в данных, в порядке появления."""
    out = []
    for t in it.get("tol") or []:
        if t.get("missing"):
            continue
        lb = (t.get("label") or "").strip()
        m = re.match(r"^кольц[ао] (.*?) ?(?:меньше|больше) на ([\d,]+) мм$", lb)
        if m:
            w = "размер колец%s (±%s мм)" % ((" " + m.group(1)) if m.group(1) else "", m.group(2))
        elif re.search(r"плата .*(ниже|выше) на", lb) or re.search(r"зазор", lb):
            w = "зазоры плат"
        elif "ε" in lb:
            w = "ε FR4 плат МП"
        else:
            w = lb
        if w and w not in out:
            out.append(w)
    return out


def tol_scope(X):
    """Абзац о расчёте допусков из данных: у каждой МП свои отклонения (tol_kinds) и своя сетка расчёта допусков, от
    чего отсчитан разброс (номинал на той же сетке или сами значения). Пустая строка, если допуски не считались."""
    parts = []
    for _, it in X["items"]:
        tl = [t for t in it.get("tol") or [] if not t.get("missing")]
        if not tl:
            continue
        ns = sorted({X["mesh_nwl"].get(t.get("mesh")) for t in tl if X["mesh_nwl"].get(t.get("mesh"))})
        mesh = " и ".join("%s %s" % (n_, D.plural(n_, ("ячейка", "ячейки", "ячеек"))) for n_ in ns)
        nom = bool(it.get("tol_nom")) and not it["tol_nom"].get("missing")
        parts.append((it["key"], join_and(tol_kinds(it)), mesh, nom))
    if not parts:
        return ""
    all_nom, no_nom = all(p[3] for p in parts), not any(p[3] for p in parts)
    segs = []
    for k, kinds, mesh, nom in parts:
        s = "у %s %s" % (k, kinds)
        if mesh:
            s += " на сетке %s на длину волны" % mesh
        if not all_nom and not no_nom:
            s += " (отсчёт от номинала на той же сетке)" if nom else " (даны сами значения)"
        segs.append(s)
    return "Разброс при допусках получен расчётом отклонений%s: %s." % (
        ", он отсчитан от номинала на той же сетке" if all_nom else "", ", ".join(segs))


def verdict_cells(X, it):
    """Строка сводной таблицы по общему правилу пакета (pkg_mpdata.verdict, те же фразы, что в паспорте и на сводном
    листе): свойство по расчёту против патча без МП, что сохранено и что попутно стало лучше, что стало хуже и
    разброс при допусках."""
    v = it["verdict"]
    st = v.get("status") or ""

    def sents(xs):
        return " ".join(cap(x) + "." for x in xs or [])
    stt = D.VERDICT_WORDS.get(st, verdict_words(st))           # коротко: что сохранено и что хуже, в столбцах справа
    if v.get("cost_names") and st in ("есть", "слабо"):
        stt += " ценой " + join_and(v["cost_names"])
    prop = "%s, свойство %s." % (cap(kind_title(it)), stt)
    if v.get("text"):
        prop += " %s." % cap(v["text"])
    # перечни той же функцией и из тех же строк, что на сводном листе и в паспорте (pkg_mpdata.verdict_parts)
    parts = {hd: lst for hd, lst in D.verdict_parts(v, short=True)}
    heads = dict(D.VERDICT_HEADS)
    kept = sents(parts.get(heads["kept"]))
    if parts.get(heads["better"]):
        kept += (" " if kept else "") + "Лучше, чем у патча, стало следующее. " + sents(parts[heads["better"]])
    worse = sents(parts.get(heads["worse_only"])) or "Нет."
    tw = tol_words(it)
    if tw:
        worse += " При допусках %s." % tw
    return [it["key"], prop, kept or "-", worse]


def fastener_of(it):
    """Крепёж МП по данным крепления: винт (screw) или шпилька с гайкой (stud)."""
    m = it.get("mount") or {}
    return m.get("fastener") or ("stud" if m.get("nut") else "screw")


def _orient_one(b):
    if (b.get("key") or {}).get("use") and D.key_shift(b):
        return "ключ ⌀%s рядом с ключом платы патча (смещён на %s мм %s)" % (
            fg(b["key"]["d"]), fg(abs(D.key_shift(b))), D.key_side(D.key_shift(b)))
    if (b.get("key") or {}).get("use"):
        return "ключ ⌀%s над ключом платы патча" % fg(b["key"]["d"])
    if b.get("sym90"):
        return "любой стороной к ключу (рисунок не меняется при повороте на 90°)"
    if b.get("mark"):
        return "меткой у ключа платы патча, вершиной к краю платы со стороны ключа"    # как в паспорте и КД
    return "по рисунку раскладки"


def orient_short(it):
    """Ориентация платы (у МП из нескольких плат каждой платы) по ключу, метке или симметрии из характеристик.
    Платы с одинаковой ориентацией названы вместе («средняя и верхняя: ...»)."""
    bl = item_layers(it)
    if len(bl) > 1:
        grp = []
        for L in bl:
            o = _orient_one(L)
            g = next((g for g in grp if g[0] == o), None)
            if g is None:
                grp.append((o, [L["name"]]))
            else:
                g[1].append(L["name"])
        if len(grp) == 1:
            return "%s платы: %s" % ("обе" if len(bl) == 2 else "все", grp[0][0])
        return ", ".join("%s: %s" % (join_and(ns), o) for o, ns in grp)
    return _orient_one(it["board"])


def flip_cons(X):
    """Что делает с платами набора зеркальное отражение при перевороте (по рисункам плат)."""
    allb = [bc for _, it in X["items"] for bc in X["boards"][it["key"]]]
    cons = []
    if any(bc["kind"] == "array" and bc.get("n_corner") for bc in allb):
        cons.append("решётка без колец над срезанными углами оказывается тогда без колец над целыми углами, как у "
                    "поляризационной МП")
    if any(bc["kind"] == "loop" and not bc.get("square") and bc["along"] in ("u", "v") for bc in allb):
        cons.append("вытянутая петля ложится вдоль диагонали срезов")
    if any(bc["kind"] == "loop" and bc.get("cut") for bc in allb):
        cons.append("срезы углов квадратных петель переходят на другую диагональ")
    return cons


def sec_object(B, X):
    ch, P0 = X["ch"], X["P0"]
    B.h(1, "3 Объект исследования и макет")
    B.h(2, "3.1 Состав макета")
    B.p("Макет состоит из изготовленной патч-антенны %s и сменных плат метаповерхностей (таблица %s), вместе они "
        "образуют антенну %s. Патч не разбирают и не меняют, над ним по очереди ставят платы МП." % (
            ch["patch"], B.tref("parts"), ch["assembly"]))
    B.p("Патч-антенна собрана из двух плат FR4 толщиной %s мм на полиамидных (нейлон) стойках %s мм. Нижняя плата несёт медь "
        "земли %s×%s мм, на верхней сверху патч %s×%s мм со срезанными углами (катет %s мм), а снизу ёмкостный "
        "диск ⌀%s мм, к которому подходит центральный проводник розетки SMA (*x* = %s мм). В центре патч соединён с "
        "землёй перемычкой ⌀%s мм. Медь патча находится на высоте %s мм над медью земли (рисунок %s). Сторону "
        "патча перед работой проверяют штангенциркулем, так как частоты мод обратно пропорциональны *L* и отклонение "
        "*L* на 1 %% сдвигает их примерно на 1 %% (около %d МГц)." % (
            fg(P0["hb"]), fg(P0["ga"]), fg(P0["G"]), fg(P0["G"]), fg(P0["Lx"]), fg(P0["Ly"]), fg(P0["c"]),
            fg(2 * P0["rd"]), fg(P0["xf"]), fg(2 * P0["rsh"]), fg(P0["h"]), B.fref("mock"),
            int(D.rhu(10 * X["f0"]))))
    # позиции те же, что в таблице состава сборочного чертежа, паспорте и на наглядном листе (D.parts_of)
    rows = []
    for r_ in D.parts_of(ch):
        if r_["kind"] == "asm":
            rows.append([str(r_["pos"]), r_["des"] or ch["patch"],
                         "Антенна (патч КП %s ГГц), изготовлена" % fc(X["f0"], 2), "1", "опорная, без МП"])
        elif r_["kind"] == "board":
            e, it = X["items"][r_["j"]]
            layers = item_layers(it, e)
            L = layers[r_["bi"]] if r_["bi"] < len(layers) else {}
            nm = ("Плата %s, %s" % (label_of(it), L.get("name"))) if (len(layers) > 1 and L.get("name")) else \
                "Плата %s" % label_of(it)
            rows.append([str(r_["pos"]), r_["des"] or "-", nm, "1",
                         purpose(it) if r_["bi"] == 0 else "вместе с %s" % plata(layers[0], "ins")])
        else:
            # наименование позиции дословно как в паспорте и на сборочном чертеже (pkg_mpdata.parts_list)
            rows.append([str(r_["pos"]), "", r_["name"], str(sum(r_["q"])), "крепление " + join_and(r_["keys"])])
    rows_parts = rows
    epss = sorted({fc(it["board"]["eps_m"], 1) for _, it in X["items"]})
    tands = sorted({fc(it["board"]["tand_m"], 3) for _, it in X["items"]})
    emin, emax = getattr(D, "ENGAGE_MIN", None), getattr(D, "ENGAGE_MAX", None)
    eng = ("%s-%s" % (fc(emin, 1), fc(emax, 1))) if (emin and emax) else fc(D.ENGAGE, 1)
    kinds = {fastener_of(it) for _, it in X["items"]}
    fast_w = ("полиамидными винтами М2,5" if kinds == {"screw"} else
              "полиамидными шпильками М2,5 с гайкой сверху" if kinds == {"stud"} else
              "полиамидными винтами М2,5, а при большом зазоре (длинных винтов нет) шпильками М2,5 с гайкой сверху")
    nbmax = max(len(X["boards"][it["key"]]) for _, it in X["items"])
    B.p("Платы МП изготовлены из FR4 (в расчёте ε = %s, tg δ = %s) с медью на одной стороне. Рисунок каждой платы "
        "описан в 2.5. Плату МП ставят на полиамидные втулки ⌀5/⌀2,7 мм над угловыми отверстиями платы патча%s и крепят "
        "%s (таблица %s), которые ввинчиваются в верхние концы стоек патча на %s мм%s. Металлический крепёж не "
        "применяют, он искажает поле." % (
            "/".join(epss), "/".join(tands),
            ", следующую плату на втулки над отверстиями платы под ней (ярус втулок на каждую плату)" if nbmax > 1
            else "", fast_w, B.tref("mount"), eng,
            (", а если свободной резьбы в стойке меньше расчётной, то не меньше чем на %d оборота (%s мм, порядок "
             "сборки в 3.2)" % (D.STUD_TURNS_MIN, fc(D.STUD_TURNS_MIN * D.PITCH, 2))) if "stud" in kinds else ""))
    B.table("parts", "Состав макета (позиции как в сборочном чертеже %sСБ)" % ch["assembly"],
            ["Поз.", "Обозначение", "Наименование", "Кол.", "Назначение"], rows_parts,
            [1.0, 3.1, 5.0, 1.2, 6.2], font=9, align=["center", "left", "left", "center", "left"])
    rows = []
    for e, it in X["items"]:
        m = it["mount"]
        tb = None if m.get("tiers") else two_board_mount(e["board"]["P"])   # старый словарь без ярусов втулок
        if tb:
            sp = "%s под нижнюю плату, %s между платами" % (tb["low"], tb["up"])
            scr = tb["screw"]
        else:
            sp = m["spacer_short"]
            scr = m["screw_short"] if fastener_of(it) == "stud" else (m.get("fast_short") or m["screw_short"])
        gaps = " / ".join(fg(round(float(L["gm"]), 2)) for L in item_layers(it, e))
        rows.append([it["key"], gaps, sp, scr, orient_short(it)])
    # примечание к таблице крепежа: допустимые замены (одни правила и данные с паспортом и ТТ СБ,
    # pkg_mpdata.fastener_subst), позиции по таблице состава макета
    # колонки из стоек каждой МП описаны абзацем у таблицы крепления (ниже), в примечании они не пересказываются
    alt_any = any((it["mount"].get("alt") or {}).get("short") for _, it in X["items"])
    sub = D.fastener_subst(D.subst_entries(ch), D.parts_of(ch), X["f0"], pos_ref=" (таблица %s)" % B.tref("parts"),
                           cols_ref=(" (описаны у таблицы %s)" % B.tref("mount"))
                           if alt_any else "") if hasattr(D, "fastener_subst") else None
    B.table("mount", "Крепление и ориентация плат МП", ["МП", "Высота плат над патчем, мм" if nbmax > 1 else
                                                       "Зазор над патчем, мм",
                                                       "Втулки на каждую стойку", "Крепёж, 4 шт.", "Ориентация"],
            rows, [1.3, 2.2, 5.2, 3.9, 3.9] if nbmax > 2 else [1.3, 1.8, 5.3, 4.1, 4.0], font=9,
            align=["center", "center", "left", "left", "left"],
            note=("Примечание. %s. %s" % (sub["head"], sub["text"].replace("шпильки, стойки, винты и гайки",
                                                                 "шпильки, стойки и гайки"))) if sub else None)
    tiers = [t for _, it in X["items"] for t in (it["mount"].get("tiers") or [])]
    alts = [(it["key"], it["mount"].get("alt") or {}) for _, it in X["items"]]
    alts = [(k, a) for k, a in alts if a.get("short")]
    t = ""
    if nbmax > 1:
        t = ("Высоты в таблице даны по низу каждой платы над медью патча, платы перечислены снизу вверх, как и ярусы "
             "втулок. ")
    cut_keys = [it["key"] for _, it in X["items"] if any(t_.get("cut") for t_ in (it["mount"].get("tiers") or []))]
    if tiers and not cut_keys:
        t += "Все втулки стандартной длины, подрезать их не нужно."
    elif cut_keys:
        tol_sp = getattr(D, "SPACER_TOL", None)
        t += ("Высоты плат %s не набираются из втулок стандартного ряда (%s мм), поэтому по одной втулке на стойку в "
              "ярусе укорачивают до размера из таблицы%s, все четыре втулки яруса до одной длины, торцы "
              "перпендикулярно оси. Перекос платы меняет зазор, от которого зависят характеристики." % (
                  join_and(cut_keys), ", ".join(str(s_) for s_ in getattr(D, "SPACERS", ())),
                  (" с допуском ±%s мм" % fc(tol_sp, 1)) if tol_sp else ""))
    if alts:
        em = max(float(a.get("max_err") or 0.0) for _, a in alts)
        t += (" Если полиамидного резьбового прутка М2,5 для шпилек нет, шпильку с гайкой заменяют колонкой из "
              "полиамидных шестигранных стоек М2,5 и винтов, %s." % (
                  "зазоры плат при этом те же" if em < 0.05 else
                  "зазоры плат при этом отличаются не больше чем на %s мм" % fc(em, 1)))
        t += " " + " ".join("У %s это %s." % (k, a.get("short_plain") or a["short"]) for k, a in alts)
    if t:
        B.p(t.strip())
    B.h(2, "3.2 Сборка и ориентация")
    kh = D.key_hole()
    e_m, it_m = X["mock_item"]
    B.p("Ось *x* макета направлена от центра патча к штырю питания, ось *y* к ключевому отверстию ⌀%s платы патча в "
        "точке (%s; %s), ось *z* от земли к патчу. Стойки стоят по углам в точках (±%s; ±%s). Разнесённый вид макета "
        "и фото патча сверху в этих осях показаны на рисунке %s." % (
            fg(kh["key_d"]), fg(kh["key"][0]), fg(kh["key"][1]), fg(kh["corner"]), fg(kh["corner"]),
            B.fref("mock")))
    B.figure("mock", X["figs"]["mock"], ("Макет: а) разнесённый вид с %s, б) изготовленный патч, вид сверху в "
                                         "осях *x*, *y* (обведены ключ и проекция штыря питания)" % it_m["key"])
             if X["figs"].get("mock_top") else
             ("Макет: а) разнесённый вид с %s, б) изготовленный патч без МП" % it_m["key"])
             if X["figs"].get("mock_photo") else "Макет, разнесённый вид с %s" % it_m["key"])
    nbs = {it["key"]: len(X["boards"][it["key"]]) for _, it in X["items"]}
    singles = [it for e, it in X["items"] if nbs[it["key"]] == 1]
    twos = [it for e, it in X["items"] if nbs[it["key"]] > 1]            # МП из двух и трёх плат
    keys = lambda L: join_and([it["key"] for it in L])                  # noqa: E731
    sc = [it for it in singles if fastener_of(it) == "screw"]
    sd = [it for it in singles if fastener_of(it) == "stud"]
    ts = [it for it in twos if fastener_of(it) == "stud"]
    tw = [it for it in twos if fastener_of(it) != "stud"]
    turns = next((it["mount"].get("turns") for it in sd + ts if it["mount"].get("turns")), 4)
    steps = ["Вывернуть 4 верхних винта платы патча (их сохраняют для работы без МП, нижние винты не трогают)."]
    dchk = next((it["mount"].get("depth_short") for it in sd + ts + sc + tw if it["mount"].get("depth_short")), "")
    if dchk:                                         # глубина резьбы стоек: одна формулировка с паспортом набора
        steps[0] += " " + dchk.rstrip(". ").replace("резьбы стойки: ввернуть", "резьбы стойки, для этого ввернуть") + "."
    # число оборотов шпильки в шаге сборки согласовано с проверкой глубины резьбы в шаге 1
    less_t = " (или меньше, на число оборотов, найденное в п. 1, если свободной резьбы не хватает)" if dchk else ""

    def who(L):
        """«МП из двух плат (МП-1) и из трёх плат (МП-2 и МП-3)»."""
        grp = {}
        for it in L:
            grp.setdefault(nbs[it["key"]], []).append(it["key"])
        return "МП " + join_and(["из %s (%s)" % (n_boards_words(n_), join_and(ks)) for n_, ks in sorted(grp.items())])

    def tier_seq(L, acc=True):
        """«втулки первого яруса и нижнюю плату, затем втулки второго яруса и среднюю плату, ...» по МП с наибольшим
        числом плат (имена плат из данных); у МП с меньшим числом плат ярусов меньше."""
        top = max(L, key=lambda it: nbs[it["key"]])
        lay = item_layers(top)
        seq = ["втулки %s яруса и %s" % (ORD_GEN.get(k + 1, "%d-го" % (k + 1)), plata(b, "acc"))
               for k, b in enumerate(lay)]
        t = seq[0] + "".join(", затем " + s_ for s_ in seq[1:])
        less = {}
        for it in L:
            if nbs[it["key"]] < len(lay):
                less.setdefault(nbs[it["key"]], []).append(it)
        note = ""
        if less:
            parts = []
            for n_, its in sorted(less.items()):
                nm = join_and([b.get("name") or "" for b in item_layers(its[0])])
                parts.append("%s %s %s%s" % (join_and([it["key"] for it in its]),
                                             {2: "два", 3: "три", 4: "четыре"}.get(n_, str(n_)),
                                             "ярусов" if n_ > 4 else "яруса",
                                             (" (платы %s)" % nm) if nm else ""))
            note = " У %s." % join_and(parts)
        return t, note
    if sc:
        steps.append("%s на винтах (%s) поставить на угловые отверстия платы патча втулки по таблице %s, положить "
                     "плату МП медью вверх с ориентацией по той же таблице, пропустить винты сквозь плату МП, втулки и "
                     "плату патча и ввернуть в стойки до прилегания головки, без усилия." % (
                         "Для МП из одной платы" if twos else "Для платы", keys(sc), B.tref("mount")))
    if sd:
        steps.append("%s на шпильках (%s) ввернуть шпильки сквозь угловые отверстия платы патча в стойки на %d "
                     "оборота%s, надеть на них втулки по таблице %s и плату МП медью вверх с ориентацией по той же "
                     "таблице, навернуть гайки до прилегания, без усилия." % (
                         "Для МП из одной платы" if twos else "Для платы", keys(sd), turns, less_t, B.tref("mount")))
    for L, stud in ((ts, True), (tw, False)):
        if not L:
            continue
        ors = {_orient_one(b) for it in L for b in item_layers(it)}
        o1 = ("медью вверх, %s" % ors.pop()) if len(ors) == 1 else (
            "медью вверх с ориентацией по таблице %s" % B.tref("mount"))
        seq, note = tier_seq(L)
        if stud:
            steps.append("%s собирают ярусами снизу вверх. Шпильки ввернуть сквозь угловые отверстия платы патча в "
                         "стойки на %d оборота%s. На шпильки надеть %s (втулки по таблице %s), каждую плату %s. Сверху "
                         "навернуть гайки до прилегания, без усилия.%s" % (cap(who(L)), turns, less_t, seq,
                                                                         B.tref("mount"), o1, note))
        else:
            steps.append("%s собирают ярусами снизу вверх. На угловые отверстия платы патча поставить %s (втулки по "
                         "таблице %s), каждую плату %s. Затем сквозь все платы, втулки и плату патча пропустить общие "
                         "винты и ввернуть их в стойки до прилегания головки, без усилия.%s" % (
                             cap(who(L)), seq, B.tref("mount"), o1, note))
    for _, it in X["items"]:                         # ключ платы смещён вдоль кромки: как её класть
        for b in item_layers(it):
            dx = D.key_shift(b)
            if not dx:
                continue
            nm = ("%s платы %s" % (D.name_gen(b["name"]), it["key"])) if b.get("name") else ("платы %s" % it["key"])
            steps.append("У %s ключевое отверстие ⌀%s стоит не на оси платы: оно смещено на %s мм %s%s, если смотреть "
                         "на макет сверху при ключе платы патча у дальней кромки. На оси у этой платы проходит медь "
                         "колец. Плату кладут так, чтобы её ключ оказался рядом с ключом платы патча, на %s мм %s него."
                         % (nm, fg(b["key"]["d"]), fg(abs(dx)), D.key_side(dx),
                            ", к углу платы без колец" if b["key"].get("free_corner") else "", fg(abs(dx)),
                            "правее" if dx > 0 else "левее"))
    if ts or tw:
        htop = max(bc["gm"] + bc["tm"] for it in ts + tw for bc in X["boards"][it["key"]])
        # высоты плат по таблице крепления: допуск высоты каждой платы над платой патча по посчитанным отклонениям
        # (поле tol набора, D.height_tols; замечание контроля: у нижней платы МП-1 считалось ±0,3 мм), высота
        # накопительная, в допуск укладывается она, а не ярус; одинаковые высоты у четырёх стоек значат, что платы
        # параллельны плате патча и втулки сели без перекоса. Шаг сборки не длиннее прежнего: страницы 10-12 полные
        if hasattr(D, "H_CHECK_TOL"):
            if hasattr(D, "height_tol_words"):
                ents = []
                for _, it in X["items"]:
                    nms = [b.get("name") or "" for b in item_layers(it)]
                    ents.append((it["key"], nms, D.height_tols(it.get("tol"), nms)))
                tol_w = D.height_tol_words(ents, ex_lead="на ")
            else:
                tol_w = "±%s мм" % fc(D.H_CHECK_TOL, 1)
            steps.append("После сборки проверить штангенциркулем высоты плат над платой патча у четырёх стоек: они "
                         "одинаковы и отличаются от таблицы %s не больше чем на %s.%s"
                         % (B.tref("mount"), tol_w, (
                             " Проверку повторяют на мачте с осью антенны горизонтально (опыты 2-4): стопа плат "
                             "высотой до %s мм на полиамидном крепеже не должна провисать." % fc(htop, 0))
                            if htop >= 40.0 else ""))
        else:
            steps.append("После сборки проверить, что платы параллельны плате патча (зазоры у четырёх стоек одинаковы) "
                         "и втулки каждого яруса сели на плату без перекоса.%s" % (
                             (" Стопа плат высотой до %s мм держится на полиамидном крепеже, поэтому проверку "
                              "повторяют, когда антенна закреплена на мачте осью горизонтально (опыты 2-4): платы не "
                              "должны провисать." % fc(htop, 0)) if htop >= 40.0 else ""))
    studs_any, screws_any = bool(sd + ts), bool(sc + tw)
    off = ("снять гайки или вывернуть винты, снять платы, втулки и шпильки" if (studs_any and screws_any) else
           "снять гайки, платы, втулки и вывернуть шпильки" if studs_any else "вывернуть винты, снять платы и втулки")
    steps.append("Для смены МП %s. Без МП вернуть на место исходные винты.%s" % (
        off, " В опыте 3 шпильки оставляют в стойках (5.3)." if studs_any else ""))
    B.p("Платы МП ставят в следующем порядке.")
    B.items(steps)
    cons = flip_cons(X)
    B.p("Плату с несимметричным рисунком нельзя поворачивать на 90°, иначе её анизотропия перейдёт на другую "
        "диагональ патча, и свойство платы потеряется или изменится на противоположное. Нельзя и переворачивать "
        "плату медью к патчу. Перевёрнутая плата не только ближе к патчу на свою толщину, её рисунок отражается "
        "зеркально, и при ключе на оси *y* анизотропия переходит на другую диагональ.%s Медь на платах МП с одной "
        "стороны, она должна быть сверху." % ((" " + cap(", ".join(cons[:-1]) + (", а " if len(cons) > 1 else "") +
                                                cons[-1]) + ".") if cons else ""))


def wide_notes(it, tref_tol=None):
    """Части фраз о двухрезонансной полосе согласования широкополосной МП (одни данные с выводом паспорта,
    pkg_mpdata.wide_detail): n (число минимумов, образующих полосу K_стU ≤ 1,4), hump «K_стU поднимается до 1,29 на
    2527 МГц», tol «при допусках подъём не выше 1,33 и полоса не рвётся» (или о разрыве), margin «запас до 1,4 равен
    0,11», way «в основном вверх по частоте», edges «нижний край ниже на 26 МГц, верхний выше на 70 МГц», inside
    «практически как без МП». Пустой словарь у МП другого вида или без подъёма."""
    if it.get("kind") != "wide" or not hasattr(D, "wide_hump"):
        return {}
    mp, b = it["mp"], it["base"]
    out = {}
    hm = D.wide_hump(mp["K"])
    seg = D._seg(mp["K"].get("band_1.4") or {})          # напечатанные края полосы с f0, МГц
    req = fc(D.KEEP["k_req"], 1)
    if hm and seg and seg[0] <= mhz_int(hm["f"]) <= seg[1]:
        out["n"] = len([m for m in mp["K"].get("minima") or [] if hm["f_lo"] - 1e-9 <= m["f"] <= hm["f_hi"] + 1e-9])
        out["hump"] = "%s поднимается до %s на %s МГц" % (KST, fc(hm["K"], 2), fmhz(hm["f"]))
        out["margin"] = "запас до %s равен %s" % (req, fc(hm["margin"], 2))
        ht = D.wide_hump_tol(it.get("tol"), it.get("tol_nom")) if hasattr(D, "wide_hump_tol") else None
        if ht and not ht["brk"]:
            out["tol"] = "при допусках подъём не выше %s и полоса не рвётся%s" % (
                fc(ht["worst"]["K"], 2), (", таблица %s" % tref_tol) if tref_tol else "")
        elif ht:
            out["tol"] = "при %s %s подъём выше %s и полоса рвётся%s" % (
                "отклонениях" if len(ht["brk"]) > 1 else "отклонении",
                join_and(["«%s»" % l_ for _, l_ in ht["brk"]]), req, (", таблица %s" % tref_tol) if tref_tol else "")
    ed = D.wide_edges(mp, b) if hasattr(D, "wide_edges") else None
    if ed:
        dn_, up_ = -ed[0], ed[1]
        out["way"] = ("в основном вверх по частоте" if up_ > 0 and up_ > dn_ else
                      "в основном вниз по частоте" if dn_ > 0 and dn_ > up_ else "")
        out["edges"] = "нижний край %s, верхний %s" % tuple(
            ("%s на %d МГц" % ("ниже" if d_ < 0 else "выше", abs(d_))) if d_ else "на месте" for d_ in ed)
        out["edges_signed"] = "нижний край %s МГц, верхний %s МГц" % (sgs(ed[0], 0), sgs(ed[1], 0))
        km, kb = round(mp["K"]["max_band"]["K"], 2), round(b["K"]["max_band"]["K"], 2)
        out["inside"] = ("практически как без МП" if abs(km - kb) <= D.KEEP["k_same"] + 1e-9 else
                         "ниже, чем без МП" if km < kb else "выше, чем без МП")
        out["inside_num"] = "%s против %s" % (fc(km, 2), fc(kb, 2))
    return out


def wide_exp1(B, X, it):
    """Что измерять в опыте 1 с широкополосной МП (её главный опыт): K_стU в широкой полосе обзора, ширина полос по
    уровням 1,4 и 2 против патча без МП, чем подтверждается свойство. Числа из характеристик, порог свойства как в
    pkg_mpdata.verdict. Пусто у МП другого вида."""
    if it["kind"] != "wide":
        return ""
    mp, b = it["mp"], it["base"]
    k1, k2 = fc(D.K_THR[0], 1), fc(D.K_THR[1], 0)
    sw = D.wide_sweep(mp, b) if hasattr(D, "wide_sweep") else None
    d = []
    for thr_, key_ in zip(K_BAND_THR, K_BANDS):
        a_, c_ = (mp["K"].get(key_) or {}).get("mhz"), (b["K"].get(key_) or {}).get("mhz")
        if None not in (a_, c_):
            d.append((thr_, a_, c_))
    t = ("Для %s этот опыт главный, так как её свойство это широкая полоса согласования. Кривые %s патча без МП и "
         "патча с %s строят на одном графике%s с линиями уровней %s и %s, по каждому уровню находят края и ширину "
         "полосы без МП и с МП, записывают их в таблицу %s и сравнивают." % (
             it["key"], KST, it["key"],
             (" в полосе не уже %s-%s ГГц" % (fc(sw[0], 1), fc(sw[1], 1))) if sw else "", k1, k2, B.tref("form1")))
    if d:
        t += " По расчёту (таблицы %s и %s) с %s %s" % (B.tref("K"), B.tref("dK"), it["key"], " и ".join(
            "полоса %s ≤ %s %s (%d против %d МГц)" % (
                KST, thr_, ("шире на %d МГц" % (a_ - c_)) if a_ > c_ else ("уже на %d МГц" % (c_ - a_)) if a_ < c_
                else "той же ширины", a_, c_) for thr_, a_, c_ in d))
        ms, mb = mp["K"].get("minima") or [], b["K"].get("minima") or []
        if len(ms) > len(mb) and mb:
            t += ", а на расчётной кривой %s вместо %s" % (
                n_minima(len(ms)), "одного" if len(mb) == 1 else "%d" % len(mb))
        t += "."
        req_ = fc(D.KEEP["k_req"], 1)
        wn = wide_notes(it, B.tref("verdict"))
        if wn.get("hump"):
            # подъём между минимумами и запас до требования, в том числе при допусках (тот же вывод, что в паспорте)
            t += (" Между ними %s (%s). Если у образца этот подъём выше %s, полоса с %s обрывается у него, тогда в "
                  "отчёте приводят оба участка, и в любом случае записывают в таблицу %s наибольший %s между двумя "
                  "минимумами и наибольший %s в рабочей полосе %s ГГц (без МП и с %s, рядом расчёт)." % (
                      wn["hump"], ", ".join([wn["margin"]] + ([wn["tol"]] if wn.get("tol") else [])), req_, F0S,
                      B.tref("form1"), KST, KST, D.band_text_ghz(it["band"]), it["key"]))
        if wn.get("way"):
            t += (" Полоса расширяется %s (по расчёту %s, таблица %s), а наибольший %s внутри рабочей полосы %s "
                  "(%s)." % (wn["way"], wn["edges_signed"], B.tref("dK"), KST, wn["inside"], wn["inside_num"]))
        mc = (X.get("meas") or {}).get("mc") or {}
        if len(mc.get("minima") or []) > 1:
            # у измеренного образца без МП минимумов уже несколько: число минимумов на образце ничего не различает
            t += (" У образца без МП на измеренной кривой уже %s (таблица %s), поэтому на образце свойство "
                  "показывает не число минимумов, а ширина полос, сдвиг краёв полосы %s ≤ %s и то, куда смещаются "
                  "минимумы." % (n_minima(len(mc["minima"])), B.tref("meas"), KST, k1))
    kb = (b["K"].get(K_BANDS[0]) or {}).get("mhz")
    bws = getattr(D, "KEEP", {}).get("bw_same") or (15.0, 0.10)
    if kb:
        thr_mhz = int(math.ceil(max(float(bws[0]), float(bws[1]) * kb) - 1e-9))
        t += (" Свойство подтверждено, если измеренная полоса %s ≤ %s с %s шире, чем у патча без МП в том же опыте, не "
              "меньше чем на %d МГц (большее из %d МГц и %d %% полосы патча с округлением вверх) и %s в рабочей "
              "полосе не выше %s%s. Круговую поляризацию, которая при этом должна сохраниться, проверяет опыт 2." % (
                  KST, k1, it["key"], thr_mhz, int(bws[0]), int(round(100 * bws[1])), KST,
                  fc(D.KEEP["k_req"], 1) if hasattr(D, "KEEP") else k1,
                  "".join(" (по уровню %s порог не задан, расчётное расширение на %d МГц справочное)" % (
                      thr_, a_ - c_) for thr_, a_, c_ in d[1:] if a_ > c_)))
    return t


def wide_form(B, X, it):
    """Бланк главного опыта широкополосной МП: измеренные края и ширина полос K_стU по двум уровням без МП и с МП,
    изменение и расчётное изменение (по напечатанным краям, как в таблице dK); ниже графы наибольшего K_стU между двумя
    минимумами и наибольшего K_стU в рабочей полосе: без МП и с МП (измерение) и по расчёту (те же числа, что в
    паспорте и таблице K). Пустые ячейки заполняет студент."""
    if it["kind"] != "wide":
        return
    mp, b = it["mp"], it["base"]
    rows = []
    for thr_, key_ in zip(K_BAND_THR, K_BANDS):
        am, ab = (mp["K"].get(key_) or {}).get("at_f0"), (b["K"].get(key_) or {}).get("at_f0")
        if not (am and ab):
            continue
        rows += [["≤ %s" % thr_, "без МП", "", "", "", "-", "-"],
                 ["≤ %s" % thr_, "с %s" % it["key"], "", "", "", "", sgs(am["mhz"] - ab["mhz"], 0)]]
    if not rows:
        return
    # наибольший K_стU между двумя минимумами (горб двухрезонансной полосы) и в рабочей полосе: по расчёту
    hm, hb = D.wide_hump(mp["K"]), D.wide_hump(b["K"])

    def hump_c(h_, c_):
        if h_:
            return "%s на %s МГц" % (fc(h_["K"], 2), fmhz(h_["f"]))
        n_ = len(c_["K"].get("minima") or [])
        return "один минимум" if n_ == 1 else "минимумов нет" if n_ == 0 else "нет"
    kmx = [c_["K"]["max_band"] for c_ in (b, mp)]
    # изменение по расчёту по напечатанным значениям (как в таблице dK); без горба у патча изменения нет
    calc = [("между двумя минимумами", hump_c(hb, b), hump_c(hm, mp),
             sgs(rdp(hm["K"], hb["K"], 2), 2) if (hm and hb) else "-"),
            ("в рабочей полосе %s ГГц" % D.band_text_ghz(it["band"]),
             "%s на %s МГц" % (fc(kmx[0]["K"], 2), fmhz(kmx[0]["f"])),
             "%s на %s МГц" % (fc(kmx[1]["K"], 2), fmhz(kmx[1]["f"])), sgs(rdp(kmx[1]["K"], kmx[0]["K"], 2), 2))]
    # строка-шапка второй части бланка жирным (KST с курсивом внутри жирного не размечается: жирное только слово),
    # подписи в две строки явным переносом, без переноса слов по слогам
    rows.append(["**Наибольший** %s" % KST, None, "**Без МП,**\n**измерено**", "**С %s,**\n**измерено**" % it["key"],
                 "**Без МП,**\n**расчёт**", "**С %s,**\n**расчёт**" % it["key"], "**Изменение**\n**по расчёту**"])
    for nm_, cb_, cm_, dc_ in calc:
        rows.append([nm_, None, "", "", cb_, cm_, dc_])
    B.table("form1", "Бланк опыта 1 для %s: полосы и наибольший %s, измерение и расчёт" % (it["key"], KST),
            ["Уровень %s" % KST, "Антенна", "Нижний край, МГц", "Верхний край, МГц", "Ширина, МГц",
             "Изменение ширины, МГц", "Изменение ширины по расчёту, МГц"], rows, [2.1, 2.1, 2.4, 2.4, 2.2, 2.6, 2.7],
            font=9, align=["center"] * 7)


def sec_equipment(B, X):
    B.h(1, "4 Оборудование и меры безопасности")
    lo, hi = X["meas_range"]
    P0 = X["P0"]
    B.items(["Векторный анализатор цепей (ВАЦ) с двумя портами на %s-%s ГГц и калибровочные меры SMA (короткое "
             "замыкание, холостой ход, согласованная нагрузка, перемычка для калибровки на проход)." % (
                 fc(lo, 1), fc(hi, 1)),
             "Фазостабильные измерительные кабели с разъёмами SMA, коаксиальные переходы.",
             "Ферритовая защёлка на кабель исследуемой антенны с паспортным импедансом на %s ГГц (обычные защёлки из "
             "никель-цинкового феррита работают примерно до %s ГГц) или РПМ, которым оборачивают кабель. Земля патча "
             "%s мм, это %s λ_{0}, поэтому ток на оплётке кабеля заметно меняет %s, КЭ и ДН." % (
                 D.band_text_ghz(X["ch"]["base"]["band"]), fc(FERRITE_GHZ, 0), fg(P0["G"]),
                 fc(float(P0["G"]) / lam0(X["f0"]), 2), KST),
             "Вспомогательная антенна с линейной поляризацией на %s-%s ГГц, для опыта 2 рупорная с развязкой "
             "поляризаций не хуже %s дБ (логопериодическую допускают только после проверки развязки по 5.2, "
             "полуволновый вибратор перекрывает только часть диапазона, нужен набор вибраторов), и эталонная антенна "
             "с известным КУ (опыт 3), обычно рупорная с паспортом." % (fc(lo, 1), fc(hi, 1), fc(-XPOL_DB[1], 0)),
             "Устройство поворота вспомогательной антенны вокруг линии визирования с отсчётом угла не хуже 1° и, если "
             "есть, поворотное устройство для исследуемой антенны (ДН).",
             "Стойки из пенопласта или дерева, радиопоглощающий материал (РПМ), рулетка, макет с набором плат МП и "
             "полиамидным крепежом (таблицы %s и %s), отвёртка, штангенциркуль." % (
                 B.tref("parts"), B.tref("mount"))])
    B.p("**Меры безопасности.** Приборы включают в сеть с заземлением по инструкции, выходную мощность ВАЦ не "
        "повышают. Перед подключением кабеля к порту ВАЦ снимают статический заряд (заземлённый браслет), разъёмы SMA "
        "затягивают ключом, не вращая центральный проводник. Антенны на стойках закрепляют от падения при повороте.")


def sec_procedure(B, X):
    far = X["far"]
    lo, hi = X["meas_range"]
    ni = len(X["items"])
    npsi = int(round(180 / STEP_PSI))
    B.h(1, "5 Порядок выполнения работы")
    nbs = [len(X["boards"][it["key"]]) for _, it in X["items"]]
    e3 = []
    for n_, tm_ in ((1, T_EXP["e3_one"]), (2, T_EXP["e3_two"]), (3, T_EXP["e3_three"])):
        if not any((nb == n_) or (n_ == 3 and nb > 3) for nb in nbs):
            continue
        tt = ("около %d мин" % tm_) if isinstance(tm_, int) else "%d-%d мин" % tm_
        e3.append(tt if len(set(nbs)) == 1 else "%s с МП из %s" % (tt, n_boards_words(n_)))
    t_e1 = T_EXP["e1"] + T_EXP["e1_more"] * sum(1 for nb in nbs if nb > 2)
    B.p("Перед опытами включить ВАЦ и прогреть его по инструкции к прибору, проверить макет (стойки и винты затянуты "
        "без перекоса, плата патча не прогнута, разъём SMA чистый). Платы МП брать за края, медь не трогать. Работу "
        "выполняет бригада из %d-%d студентов. Опыт 1 проводят с патчем без МП и со всеми МП (%d %s), опыты 2, 3 и 4 "
        "с патчем без МП и с МП по заданию преподавателя, разные бригады берут разные МП. Опыт 1 занимает около "
        "%d мин, опыт 2 около %d мин на конфигурацию (%d %s вспомогательной антенны, у патча без МП полный "
        "оборот, %d %s, около %d мин), опыт 3 %s (%s повтора Δ*G*, в каждом платы ставят и снимают), опыт 4 "
        "около %d мин на одно сечение ДН одной конфигурации." % (
            NBRIG[0], NBRIG[1], ni + 1, D.plural(ni + 1, ("конфигурация", "конфигурации", "конфигураций")),
            t_e1, T_EXP["e2"], npsi, D.plural(npsi, POS_W), 2 * npsi, D.plural(2 * npsi, POS_W),
            T_EXP["e2_full"], join_and(e3), NUMW.get(N_REP, N_REP), T_EXP["e4"]))
    B.h(2, "5.1 Опыт 1. Измерение %s" % KST)
    l0 = lam0(X["f0"])
    npts = 401
    step = (hi - lo) / (npts - 1) * 1000
    same_f0 = all(abs(it["f0"] - X["f0"]) < 1e-9 for _, it in X["items"])
    B.items(["Установить на ВАЦ диапазон %s-%s ГГц (он покрывает расчёт всех МП набора), шаг 1-5 МГц (например, "
             "%d точка с шагом %s МГц), формат %s (на приборе SWR). Края полос находят по интерполяции между "
             "точками." % (fc(lo, 1), fc(hi, 1), npts, fc(step, 2), KST),
             "Выполнить однопортовую калибровку на конце измерительного кабеля (плоскость калибровки у разъёма "
             "антенны). После неё на согласованной нагрузке %s близок к 1 во всём диапазоне." % KST,
             "Подключить патч без МП, кабель отвести прямо назад по оси −*z* и закрепить одинаково во всех опытах. "
             "Защёлку (или РПМ) поставить на кабель в %s мм от разъёма антенны, так как в расчёте учтён кабель %s мм "
             "без феррита и ток оплётки на этом участке должен быть таким же. Металлические предметы и руки держать не "
             "ближе 2λ_{0} (около %d см) от антенны." % (
                 fg(X["P0"]["Lcx"]), fg(X["P0"]["Lcx"]), int(round(2 * l0 / 10))),
             "Записать %s(*f*) в файл и маркерами найти значения на опорных частотах, наибольший в рабочей полосе, "
             "минимумы и края полос %s ≤ %s и ≤ %s." % (KST, KST, fc(D.K_THR[0], 1), fc(D.K_THR[1], 0)),
             "Повторить измерение с каждой МП, собирая макет по 3.2. Платы менять, не отсоединяя и не сдвигая "
             "кабель.",
             "Для каждой МП найти изменение относительно патча без МП, измеренного в этом же опыте (разность %s на "
             "опорных частотах, сдвиг краёв полосы %s ≤ %s, изменение ширины полос %s ≤ %s и ≤ %s, положение "
             "минимумов), и сравнить с таблицей %s. Сами кривые сравнить с таблицей %s и рисунком %s%s." % (
                 KST, KST, fc(D.K_THR[0], 1), KST, fc(D.K_THR[0], 1), fc(D.K_THR[1], 0), B.tref("dK"), B.tref("K"),
                 B.fref("exp"),
                 (", патч без МП также с прежним измерением образца (таблица %s)" % B.tref("meas"))
                 if X.get("meas") else "")])
    for _, it in X["items"]:                 # у широкополосной МП опыт 1 главный: её свойство это полоса согласования
        t = wide_exp1(B, X, it)
        if t:
            B.p(t)
            wide_form(B, X, it)
    B.p("Опорой опыта служит измеренный %s патча без МП, а не расчётный, потому что образец отличается от модели "
        "(раздел 6). С расчётом надёжно сравнивается изменение характеристик от МП." % KST)
    B.p("Полосой считают участок частот, содержащий %s, где %s не превышает порога. Края находят по пересечению "
        "уровня, ширину выражают в мегагерцах и в процентах от средней частоты полосы." % (
            ("%s = %s ГГц" % (F0S, fc(X["f0"], 2))) if same_f0 else "рабочую частоту МП", KST))
    # ---- опыт 2
    B.h(2, "5.2 Опыт 2. Измерение поляризации")
    B.pl("Схема установки показана на рисунке %s. Исследуемая антенна может работать на приём или на передачу, по "
        "теореме взаимности результат одинаков. Вспомогательная линейная антенна стоит на оси исследуемой антенны в "
        "дальней зоне %s" % (B.fref("setup"), B.cite("fradin")))
    B.formula("far", r"R ≥ \frac{2(L_{1} + L_{2})^{2}}{λ},\quad R ≫ λ,")
    rr = far["rows"]
    B.p("где %s = %s мм это наибольший размер исследуемой антенны (диагональ объёма %s×%s×%s мм, который занимает "
        "антенна с самой высокой МП набора от земли до верхней платы), %s это наибольший размер "
        "вспомогательной антенны, λ это длина волны (%s-%s мм в полосе %s-%s ГГц). В опыте 3 %s это больший из размеров "
        "исследуемой и эталонной антенн. Расстояния по первому условию даны в таблице %s, а второе условие "
        "выполняется при *R* ≥ 10λ = %s м." % (
            L1S, fc(far["L1"], 0), fg(far["side"]), fg(far["side"]), fc(far["height"], 0), L2S, fc(far["lmin"], 0),
            fc(far["lmax"], 0), fc(far["fl"], 2), fc(far["fh"], 2), L1S, B.tref("far"), fc(far["r10"], 2)),
        indent=False)
    rows = []
    for r_ in rr:
        nm = r_["name"] + ((", %s = %s мм" % (L2S, fc(r_["L2"], 0))) if "вибратор" in r_["name"] else "")
        rows.append([nm, fc(r_["exp2"], 2)] + [fc(r_["ref"][Lr], 2) for Lr in REF_HORNS])
    B.table("far", "Наименьшее расстояние *R* между антеннами по формуле %s, м" % B.eref("far"),
            ["Вспомогательная антенна", "Опыт 2"] + ["Опыт 3, эталон рупор %s мм" % fg(Lr) for Lr in REF_HORNS],
            rows, [6.1, 2.6, 3.9, 3.9], font=10, align=["left", "center", "center", "center"])
    big = max(r_["ref"][REF_HORNS[-1]] for r_ in rr)
    B.p("Расстояние выбирают не меньше наибольшего значения из таблицы %s для имеющихся антенн и не меньше 10λ. С "
        "рупорами %s мм (вспомогательным и эталоном) это %s м. С рупорами %s мм нужно %s м, что в учебной комнате "
        "обычно недостижимо, тогда берут антенны меньшего размера или ставят их ближе. При расстоянии вдвое меньше "
        "требуемого набег фазы на краях раскрыва π/4 вместо π/8, и КУ большого рупора занижается примерно на %s дБ "
        "(оценка для равномерного раскрыва). Эта ошибка одинакова с МП и без неё и сокращается в разности Δ*G* "
        "(5.3)." % (
            B.tref("far"), fg(REF_HORNS[0]), fc(far["R_rec"], 2), fg(REF_HORNS[-1]), fc(big, 1),
            fc(far["half_loss"], 1)))
    lfs = 20 * math.log10(4 * math.pi * far["R_rec"] * 1000 / far["lmin"])
    lowk = X["lowke"]
    t = "Ослабление 20lg(4π*R*/λ) между изотропными антеннами на расстоянии %s м составляет %s дБ." % (
        fc(far["R_rec"], 2), fc(lfs, 0))
    if lowk:
        it_, e_ = lowk
        dep = -20 * math.log10(max(abs(e_), 1e-6))
        xp_ = -XPOL_DB[1]                      # глубину минимума на образце ограничивает развязка вспомогательной антенны
        t += (" Минимум *P*(ψ) у %s по расчёту ниже максимума на %s дБ (КЭ %s на %s ГГц), но это оценка для одной "
              "частоты. На образце глубину минимума ограничивает поляризационная развязка вспомогательной антенны, "
              "%s-%s дБ. Поэтому с запасом 10 дБ достаточно динамического диапазона ВАЦ около %s дБ без учёта КУ "
              "антенн." % (it_["key"], fc(dep, 0), fc(abs(e_), 2), fc(it_["f0"], 2), fc(-XPOL_DB[0], 0), fc(xp_, 0),
                           fc(rnd(lfs, 0) + xp_ + 10, 0)))
    B.p(t)
    B.figure("setup", X["figs"]["setup"], "Схема установки для опытов 2 и 3")
    B.p("Основной способ использует всю частотную характеристику при каждом положении вспомогательной антенны.")
    B.items(["Совместить оси антенн, фазовый центр вспомогательной антенны поставить на ось её поворота. Положение "
             "ψ = 0 соответствует поляризации вспомогательной антенны вдоль оси *x* исследуемой антенны (на штырь "
             "питания), ψ отсчитывают от оси *x* к оси *y*, тогда τ сравнивается с расчётом напрямую.",
             "Выполнить калибровку на проход (перемычка между концами кабелей), формат |*S*_{21}| в децибелах, "
             "диапазон %s-%s ГГц." % (fc(lo, 1), fc(hi, 1)),
             "Для патча без МП и МП по заданию преподавателя при ψ = 0, %d, ..., %d° сохранить всю частотную "
             "характеристику |*S*_{21}|(*f*), всего %d %s на конфигурацию. У патча без МП снять полный оборот "
             "ψ = 0, %d, ..., %d° (%d %s) и сравнить *P*(ψ) с *P*(ψ + 180°)." % (
                 STEP_PSI, 180 - STEP_PSI, npsi, D.plural(npsi, REC_W), STEP_PSI, 360 - STEP_PSI, 2 * npsi,
                 D.plural(2 * npsi, REC_W)),
             "Для каждой частоты перевести |*S*_{21}| из децибел в относительную мощность *P*_{k} и подогнать к "
             "записанным точкам зависимость %s методом наименьших квадратов." % B.eref("ppsi")])
    B.p("При равномерном шаге по ψ подгонка сводится к суммам")
    B.formula("fit", r"A = \frac{1}{N}\sum P_{k},\quad B\cos 2τ = \frac{2}{N}\sum P_{k}\cos 2ψ_{k},\quad "
                     r"B\sin 2τ = \frac{2}{N}\sum P_{k}\sin 2ψ_{k},")
    B.p("где *N* = %d (на полном обороте %d) это число положений, ψ_{k} это угол поворота. По *A* и *B* из %s находят "
        "КЭ(*f*) и *r*(*f*), угол τ с учётом знаков обеих сумм. Строят КЭ(*f*) и τ(*f*), находят полосу КЭ ≥ %s и "
        "сравнивают с таблицей %s и рисунком %s, для одной-двух частот строят *P*(ψ), как на рисунке %s, б. Подгонка "
        "по всем точкам не требует попадать в минимум *P*(ψ), и промах по углу на результат почти не влияет." % (
            npsi, 2 * npsi, B.eref("kemeas"), fc(D.KE_THR, 1), B.tref("KE"), B.fref("exp"), B.fref("pol")),
        indent=False)
    oa = X.get("offaxis") or {}
    t = ("Разность *P*(ψ) и *P*(ψ + 180°) на полном обороте показывает ошибки юстировки с периодом 360° (например, "
         "качание луча вспомогательной антенны при перекосе оси её поворота), которые на полуобороте попадают в *A*, "
         "*B* и τ, а на полном обороте в суммы %s не входят. Если разность не больше разброса повторных записей, для "
         "МП достаточно полуоборота, иначе ось поворота выставляют заново." % B.eref("fit"))
    if oa:
        v = [fc(oa[d_], 2) for d_ in OFFAXIS_DEG]
        if len(set(v)) == 1:
            t += (" Несоосность антенн до %s° меняет КЭ не больше чем на %s (по расчётным ДН)." % (
                fc(OFFAXIS_DEG[-1], 0), v[0]))
        else:
            t += (" Несоосность антенн на %s меняет КЭ не больше чем на %s (по расчётным ДН)." % (
                " и ".join("%s°" % fc(d_, 0) for d_ in OFFAXIS_DEG), " и ".join(v)))
    B.p(t)
    B.p("Если ВАЦ стабильно измеряет фазу, а кабель вспомогательной антенны при повороте не изгибается, достаточно "
        "двух комплексных измерений *S*_{21}, *S*_{x} при ψ = 0 и *S*_{y} при ψ = 90°. Тогда %s ∝ *S*_{x} + "
        "j*S*_{y}, %s ∝ *S*_{x} − j*S*_{y}, КЭ находят по %s, а знак разности фаз *S*_{y} и *S*_{x} показывает "
        "направление вращения (проверяют на патче без МП, поляризация которого %s)." % (
            ER, EL, B.eref("keRL"), hand_words(X)["nom"]))
    pe = X["perr"]
    t = ("Погрешность метода вращения определяют прежде всего переотражения, так как отражённая волна меняет "
         "направление вращения и добавляется к составляющей другого направления. ")
    rf = pe["refl"]
    t += ("Если отражённый сигнал слабее прямого на %s дБ, у патча без МП (КЭ %s на %s ГГц по расчёту) измеряется КЭ "
          "от %s до %s, при отражении на уровне −%s дБ от %s до %s." % (
              fc(-REFL_DB[0], 0), fc(rf["e"], 2), fc(X["f0"], 2), fc(rf["r"][0][0], 2), fc(rf["r"][0][1], 2),
              fc(-REFL_DB[1], 0), fc(rf["r"][1][0], 2), fc(rf["r"][1][1], 2)))
    xp = pe.get("xpol")
    if xp:
        def ar_rng(r_):
            # верхняя граница выше 80 дБ это полное взаимное гашение (предел счёта), а не физическая граница
            if r_[1] > 80.0:
                return "не меньше %s дБ" % fc(r_[0], 1)
            return "от %s до %s дБ" % (fc(r_[0], 1), fc(r_[1], 1))
        t += (" Для почти линейной поляризации (%s) важна развязка самой вспомогательной антенны, при развязке %s дБ "
              "осевое отношение %s дБ (КЭ %s) измеряется как %s, при %s дБ %s%s." % (
                  xp["key"], fc(-XPOL_DB[0], 0), fc(xp["rdb"], 1), fc(xp["e"], 2), ar_rng(xp["r"][0]),
                  fc(-XPOL_DB[1], 0), ar_rng(xp["r"][1]),
                  " (сверху оно не ограничено, при взаимном гашении сколь угодно велико)"
                  if max(xp["r"][0][1], xp["r"][1][1]) > 80.0 else ""))
    B.p(t)
    span = hi - lo
    gw = X["gate"]
    B.p("Чтобы уменьшить погрешность, РПМ кладут в точках зеркального отражения на полу и у стен, проверяют развязку "
        "вспомогательной антенны по нулю двух скрещенных одинаковых линейных антенн (не хуже %s дБ) и ставят фазовый "
        "центр на ось поворота. Стробирование ВАЦ (при полосе %s ГГц разрешение около %s нс) убирает только дальние "
        "отражения. Поле мод *u* и *v* затухает с постоянной времени *Q*/(π*f*) = %s и %s нс (таблица %s), до −40 дБ за "
        "%s нс, и короткое окно обрезает этот звон и искажает КЭ(*f*). Поэтому окно ставят от прямого сигнала длиной "
        "не меньше %d*Q*/(π*f*) = %s нс, то есть %d-%d нс, и расширяют, пока КЭ(*f*) не перестанет меняться, сравнивая "
        "с КЭ(*f*) без окна. При *R* = %s м и высоте антенн %s м отражение от пола запаздывает всего на %s нс, окно его "
        "не отделяет, его гасят РПМ и высота антенн. Окно %d нс убирает отражения от стен, потолка и предметов дальше "
        "%s м от линии визирования." % (
            fc(-XPOL_DB[1], 0), fc(span, 1), fc(1 / span, 1), fc(gw["tau"][0], 1), fc(gw["tau"][1], 1),
            B.tref("modes"), fc(gw["t40"], 1), GATE_NTAU, fc(gw["tmin"], 1), gw["lo"], gw["hi"],
            fc(far["R_rec"], 2), fc(H_ANT, 0), fc(gw["floor"], 1), gw["lo"], fc(gw["wall"], 1)))
    dke = pe.get("dke")
    if dke:
        d_ = abs(rdp(dke["em"], dke["eb"], 2))           # по напечатанным КЭ
        ok = [d_ > 2 * h_ + 1e-9 for h_ in dke["h"]]    # различие больше суммы погрешностей двух измерений
        t = ("Наибольшее различие КЭ с %s и без МП в рабочей полосе %s (на %s ГГц %s против %s), а погрешность "
             "от отражений при таком КЭ около ±%s при −%s дБ и ±%s при −%s дБ." % (
                 dke["key"], fc(d_, 2), fc(dke["f"], 2), fc(dke["em"], 2), fc(dke["eb"], 2),
                 fc(dke["h"][1], 2), fc(-REFL_DB[1], 0), fc(dke["h"][0], 2), fc(-REFL_DB[0], 0)))
        if ok[1] and not ok[0]:
            t += " Поэтому различие надёжно видно только при отражениях не выше −%s дБ." % fc(-REFL_DB[1], 0)
        elif all(ok):
            t += " Различие видно уже при отражениях −%s дБ." % fc(-REFL_DB[0], 0)
        else:
            t += " Даже при отражениях −%s дБ различие сравнимо с погрешностью." % fc(-REFL_DB[1], 0)
        B.p(t)
    # ---- опыт 3
    B.h(2, "5.3 Опыт 3. Измерение КУ")
    B.pl("КУ измеряют методом сравнения (замещения) на той же установке %s. На место исследуемой антенны ставят "
        "эталонную антенну с известным КУ *G*_{эт}, поляризация которой совпадает с поляризацией вспомогательной "
        "антенны, и записывают |*S*_{21}|_{эт}. Затем ставят исследуемую антенну, записывают |*S*_{21}|_{иссл} и "
        "находят КУ" %
        B.cite("fradin", "balanis"))
    B.formula("gcmp", r"G = G_{\text{эт}} + 10\lg(1 − |Г_{\text{эт}}|^{2}) + |S_{21}|_{\text{иссл}} − "
                      r"|S_{21}|_{\text{эт}}\quad\text{[дБ]},")
    lowk = X.get("lowke")
    B.pl("где Г_{эт} это коэффициент отражения эталона (поправка нужна, если КУ эталона в паспорте указан без потерь "
        "рассогласования). Поляризация исследуемой антенны в общем случае эллиптическая%s, поэтому её КУ измеряют "
        "при двух ортогональных положениях линейной вспомогательной антенны. Эталон измеряют при каждом из этих "
        "положений, поворачивая его вместе со вспомогательной антенной, КУ *G*_{1} и *G*_{2} находят по %s и "
        "складывают по мощности" % ((" (у %s почти линейная)" % lowk[0]["key"]) if lowk else "", B.eref("gcmp")),
        indent=False)
    B.formula("gsum", r"G = 10\lg\left(10^{0,1G_{1}} + 10^{0,1G_{2}}\right),\quad "
                      r"G_{R} = G + 10\lg\frac{(1 + \text{КЭ})^{2}}{2(1 + \text{КЭ}^{2})},")
    B.pl("где *G*_{1}, *G*_{2} это КУ при двух положениях, *G* это КУ по обеим поляризациям, %s это КУ по правой "
        "круговой составляющей, КЭ берут из опыта 2. Формула для %s "
        "верна при преобладании правой составляющей (КЭ > 0, проверяют по фазе, 5.2), измеренный КУ включает потери "
        "рассогласования, как реализованный КУ расчёта. Без эталона КУ двух одинаковых линейных антенн находят по "
        "формуле Фрииса из одного измерения между ними после калибровки на проход" % (GR, GR), indent=False)
    B.formula("friis", r"G = \frac{1}{2}\left[|S_{21}|_{\text{дБ}} + 20\lg\frac{4πR}{λ}\right],")
    gd = gain_delta(X)
    dtxt = (" (у %s по расчёту %s в рабочей полосе больше на %s-%s дБ)" % (gd[0], GR, fc(gd[1], 1), fc(gd[2], 1))
            if gd else "")
    big = bool(gd) and gd[2] > CMP_ERR[1]
    err = "метода сравнения без безэховой камеры (паспорт эталона, переотражения, юстировка, обычно %s-%s дБ)" % (
        fc(CMP_ERR[0], 1), fc(CMP_ERR[1], 0))
    if big:
        t = "Ожидаемые различия КУ с МП и без неё%s того же порядка, что и погрешность %s." % (dtxt, err)
    else:
        t = "Ожидаемые различия КУ с МП и без неё малы%s, это сравнимо с погрешностью %s." % (dtxt, err)
    B.p("затем одну из них используют как эталон. " + t, indent=False)
    B.p("Поэтому измеряют разность")              # короткий вводный абзац держится с формулой
    B.formula("dg", r"ΔG = G_{\text{с МП}} − G_{\text{без МП}}")
    studs = [it["key"] for _, it in X["items"] if fastener_of(it) == "stud"]
    st_t = ""
    if studs:
        st_t = (" У %s шпильки остаются в стойках и без МП (плату патча прижимают гайками), меняют только платы, "
                "втулки и гайки, затягивая от руки, а один раз проверяют, что шпильки без плат меняют |*S*_{21}| меньше "
                "разброса повторов." % ((", ".join(studs[:-1]) + " и " + studs[-1]) if len(studs) > 1 else studs[0]))
    B.p("подряд, не трогая установку и эталон. Антенну жёстко крепят к мачте за плату земли, кабель с защёлкой "
        "закрепляют на мачте.%s В каждом из %s повторов (при недостатке времени %s) измеряют с МП и без неё при "
        "двух положениях вспомогательной антенны, разности усредняют и сравнивают среднее с разбросом. Погрешность "
        "эталона в разности сокращается. Ожидаемая Δ*G* дана в таблице %s. ДН правой и левой составляющих отдельно "
        "дают комплексные *S*_{21} при двух положениях вспомогательной антенны (5.2)." % (
            st_t, NUM_GEN.get(N_REP, N_REP), NUM_GEN.get(N_REP - 1, N_REP - 1), B.tref("G")), indent=False)
    # ---- опыт 4
    de = X.get("dn_err") or {}
    f0w = ("%s = %s ГГц" % (F0S, fc(X["f0"], 2))) if same_f0 else "рабочей частоте МП"
    npts = int(round(2 * DN_SPAN / DN_STEP)) + 1
    B.h(2, "5.4 Опыт 4. Диаграмма направленности и ширина луча")
    t = ("Сужение луча, которое по расчёту дают МП, проверяют по ширине главного лепестка %s. Её находят по "
         "относительным уровням одной записи, эталон и калибровка на проход для этого не нужны, поэтому ширина луча "
         "служит независимой проверкой наряду с Δ*G*." % W05)
    if gd and de.get("narrow"):
        dd = de["delta"][de["narrow_key"]]
        t += (" У %s по расчёту луч суммы R + L уже на %s° и %s° (таблица %s), а прирост %s не больше %s дБ и сравним с "
              "погрешностью метода сравнения." % (gd[0], fc(-dd[0], 0), fc(-dd[1], 0), B.tref("W"), GR,
                                                  fc(gd[2], G_ND)))
    B.p(t + " Нужно поворотное устройство исследуемой антенны с отсчётом угла не хуже 1°.")
    B.items(["Закрепить исследуемую антенну на поворотном устройстве так, чтобы ось поворота проходила через центр "
             "патча (около него фазовый центр) перпендикулярно линии визирования. Угол θ = 0 соответствует направлению "
             "оси *z* антенны на вспомогательную антенну. Для сечения φ = 0° в плоскости поворота лежит ось *x* "
             "антенны, для φ = 90° антенну поворачивают вокруг оси *z* на 90°, и в плоскости поворота лежит ось *y*. "
             "Кабель с защёлкой закрепить так, чтобы при повороте он не изгибался у разъёма.",
             "При θ от −%d до %d° с шагом %d° (%d %s) сохранить |*S*_{21}|(*f*) сначала при положении "
             "вспомогательной антенны ψ = 0, затем всю ДН при ψ = 90°." % (DN_SPAN, DN_SPAN, DN_STEP, npts,
                                                                          D.plural(npts, POS_W)),
             "На %s для каждого θ сложить мощности двух положений, нормировать к наибольшему значению и построить "
             "*F*(θ), дБ, в декартовых координатах с линией уровня −3 дБ. Это ДН суммы правой и левой составляющих "
             "(R + L), её сравнивают со штрихпунктирной кривой рисунка %s (сумма R + L с МП чёрным, без МП серым)." % (
                 f0w, B.fref("dn")),
             "Найти ширину луча %s как разность углов, при которых *F*(θ) пересекает уровень −3 дБ по обе стороны от "
             "максимума (линейная интерполяция между соседними точками)." % W05,
             "Не меняя расстояния и положения вспомогательной антенны, повторить измерение с МП по заданию "
             "преподавателя, найти изменение ширины луча от МП и сравнить с таблицей %s." % B.tref("W")])
    if de:
        rp = [ripple_db(db) for db in REFL_DB]
        B.pl("Погрешность ширины луча определяют переотражения. Отражение на уровне −%s дБ меняет измеренный уровень "
             "до ±%s дБ, на пологом склоне лепестка это сдвигает пересечение уровня −3 дБ, и ширина луча ошибается до "
             "±%s°, при −%s дБ (±%s дБ) до ±%s° (оценка по расчётным ДН). Поэтому вершину лепестка сглаживают. Через "
             "точки выше −%s дБ методом наименьших квадратов проводят параболу" % (
                 fc(-REFL_DB[0], 0), fc(rp[0], 1), fc(de["err"][0], 0), fc(-REFL_DB[1], 0), fc(rp[1], 1),
                 fc(de["err"][1], 0), fc(-DN_FIT_DB, 0)))
        B.formula("dnfit", r"F(θ) ≈ F_{0} − k(θ − θ_{0})^{2},\quad 2θ_{0,5\text{р}} = 2\sqrt{\frac{3}{k}},")
        t = ("где *F*_{0} и θ_{0} это уровень и направление максимума, *k* это кривизна вершины лепестка, дБ/град². "
             "Парабола усредняет быстрые пульсации уровня%s. Медленные пульсации с периодом по θ порядка ширины луча "
             "она не убирает, от них помогают РПМ и одинаковые условия измерения с МП и без неё." % (
                 (", а ширина луча по ней отличается от точной не больше чем на %s° (по расчётным ДН)" %
                  fc(max(de["bias"], 0.1), 1)) if de.get("bias") is not None else ""))
        if de.get("narrow"):
            n_ = de["narrow"]
            if n_ > 2 * de["err"][1] and not n_ > 2 * de["err"][0]:
                t += (" Сужение луча на %s° у %s больше удвоенной ошибки одного отсчёта только при отражениях не выше "
                      "−%s дБ." % (fc(n_, 0), de["narrow_key"], fc(-REFL_DB[1], 0)))
            elif n_ > 2 * de["err"][0]:
                t += " Сужение луча на %s° у %s видно уже при отражениях −%s дБ." % (
                    fc(n_, 0), de["narrow_key"], fc(-REFL_DB[0], 0))
            else:
                t += (" Сужение луча на %s° у %s сравнимо с ошибкой одного отсчёта даже при отражениях −%s дБ, поэтому "
                      "сглаживание и повторные записи обязательны." % (fc(n_, 0), de["narrow_key"],
                                                                      fc(-REFL_DB[1], 0)))
        B.p(t, indent=False)


def sec_expected(B, X):
    ch = X["ch"]
    base = ch["base"]
    bc = base["chars"]
    B.h(1, "6 Ожидаемые результаты расчёта")
    P0 = X["P0"]
    runs_c = [("без МП", bc)] + [(it["key"], it["mp"]) for _, it in X["items"]]
    nwl = [(nm, c["calc"].get("nwl")) for nm, c in runs_c]
    if len({n for _, n in nwl}) == 1 and nwl[0][1]:
        mesh_t = "все на одной сетке %s %s на длину волны" % (nwl[0][1], D.plural(nwl[0][1], ("ячейка", "ячейки",
                                                                                         "ячеек")))
    else:
        mesh_t = "на сетках (ячеек на длину волны) " + ", ".join("%s %s" % (nm, n or NODATA) for nm, n in nwl)
    same_f0 = all(abs(it["f0"] - X["f0"]) < 1e-9 for _, it in X["items"])
    B.p("Характеристики рассчитаны в CST Studio Suite 2026 во временной области для каждой МП над одним и тем же "
        "патчем, %s. Модель повторяет изготовленный образец, включая разъём SMA (фланец %s мм) и кабель %s мм, FR4 "
        "ε = %s, tg δ = %s. Полосы найдены по правилу 5.1, если %s в полосу не попадает, указан ближайший участок и "
        "его перекрытие с рабочей полосой. КЭ на оси и худший КЭ в конусе θ = 45° (наименьший по восьми азимутам) "
        "рассчитаны в дальней зоне." % (mesh_t, fg(P0["fl"]), fg(P0["Lcx"]), fc(P0["eps"], 1), fc(P0["tand"], 3),
                                        F0S if same_f0 else "рабочая частота"))
    mu = X.get("mesh")
    if mu:
        def and_(xs):
            return (", ".join(xs[:-1]) + " и " + xs[-1]) if len(xs) > 1 else xs[0]
        many = len(mu["who"]) > 1
        t = ("Неопределённость расчёта оценена по разнице сеток. %s %s на сетке %s %s на длину волны %s от основн%s не "
             "больше чем на %s МГц по краям полос %s ≤ %s и КЭ ≥ %s, на %s по %s, на %s по КЭ, на %s дБ по КУ (разности "
             "значений с двумя знаками, как в паспорте набора) и на %s° по ширине луча." % (
                 "Расчёты" if many else "Расчёт", and_(mu["who"]), mu["nwl"],
                 D.plural(mu["nwl"], ("ячейка", "ячейки", "ячеек")), "отличаются" if many else "отличается",
                 "ых" if many else "ого", fc(mu["df"], 0), KST, fc(D.K_THR[0], 1), fc(D.KE_THR, 1), fc(mu["dK"], 2),
                 KST, fc(mu["dke"], 2), fc(mu["dg"], 2), fc(mu["dw"], 1)))
        bq = mu.get("base")
        if bq:
            def bnd(b_):
                a_ = (b_ or {}).get("at_f0")
                return "%d-%d МГц" % seg_edges(a_) if a_ else "нет"
            edge = abs(bq["q"] - base["band"][0]) < 1e-9 or abs(bq["q"] - base["band"][1]) < 1e-9
            t += (" У патча без МП на этой сетке %s на %s ГГц%s %s против %s, полоса %s ≤ %s %s против %s, КЭ на оси "
                  "%s против %s." % (
                      KST, fc(bq["q"], 2), " (край рабочей полосы)" if edge else "", fc(bq["K"][0], 2),
                      fc(bq["K"][1], 2), KST, fc(D.K_THR[0], 1), bnd(bq["band"][0]), bnd(bq["band"][1]),
                      trio(bq["KE"][0], bq["ref"]), trio(bq["KE"][1], bq["ref"])))
        t += " Меньшие различия МП и патча без МП незначимы."
        if mu.get("missing"):
            t += " Для %s расчёта на другой сетке нет, %s неопределённость по сетке не оценена." % (
                and_(mu["missing"]), "их" if len(mu["missing"]) > 1 else "её")
        B.p(t)
    runs = [("без МП", None, bc, base)] + [(it["key"], it, it["mp"], it) for _, it in X["items"]]
    ref0 = base["ref_freqs"]
    same_ref = all(src["ref_freqs"] == ref0 for _, _, _, src in runs)
    rows = []
    for nm, it, c, src in runs:
        ref = src["ref_freqs"]
        rows.append([nm] + ([] if same_ref else [ghz_list(ref)]) +
                    [trio(c["K"]["at"], ref, thr=D.K_THR[0]),
                     "%s на %s" % (fthr(c["K"]["max_band"]["K"], D.K_THR[0]), fmhz(c["K"]["max_band"]["f"])),
                     band_cell(c["K"]["band_1.4"]), band_cell(c["K"]["band_2.0"], short=True), mins_cell(c["K"])])
    # ---- КЭ (строки считаются до абзаца: пояснение «не опр.» стоит в абзаце перед таблицами, не под таблицей)
    rows_ke = []
    undef = False
    pol_note = False
    for nm, it, c, src in runs:
        ref = src["ref_freqs"]
        E = c["KE"]
        taus = []
        for q in ref:
            tv = c["pol"]["tau_at"].get(fk(q))
            kz = c["pol"]["ke_zenith_at"].get(fk(q))
            if tv is None:
                taus.append(NODATA)
            elif kz is not None and abs(kz) > D.TAU_KE_MAX:
                taus.append("не опр.")
                undef = True
            else:
                taus.append("%s°" % fc(tv, 0))
        is_pol = it is not None and it["kind"] == "pol"
        if is_pol and E.get("axis_range_band") and E.get("cone_abs_at"):
            # у линейной поляризации показатель это наибольший |КЭ|: на оси в рабочей полосе и по азимутам конуса
            rb_ = E["axis_range_band"]
            kmax_c = "|КЭ| до %s в рабочей полосе" % fc(max(abs(rb_[0]), abs(rb_[1])), 2)
            cone_c = "|КЭ| до " + trio(E["cone_abs_at"], ref)
            pol_note = True
        else:
            kmax_c = "%s на %s" % (fc(E["axis_max"]["KE"], 2), fmhz(E["axis_max"]["f"]))
            cone_c = trio(E["cone_at"], ref, thr=D.KE_THR)
        rows_ke.append([nm, trio(E["axis_at"], ref, thr=D.KE_THR), kmax_c,
                        band_cell(E["band_axis_0.7"], True), cone_c, " / ".join(taus)])
    B.p("Ожидаемые значения %s и КЭ даны в таблицах %s и %s на опорных частотах *f*_{1}, %s, *f*_{2} (края и середина "
        "рабочей полосы), кривые на рисунке %s в зависимости от *f*/%s, %s = %s ГГц.%s" % (
            KST, B.tref("K"), B.tref("KE"), F0S, B.fref("exp"), F0S, F0S, fc(X["f0"], 2),
            (" При |КЭ| > %s эллипс почти круг, и наклон его оси τ не определён (в таблице %s «не опр.»)." % (
                fc(D.TAU_KE_MAX, 1), B.tref("KE"))) if undef else "") + (
            (" У МП с линейной поляризацией худшим считается не наименьший КЭ, а наибольший |КЭ|, поэтому для неё в "
             "таблице %s и на рисунке %s (штриховая линия) дан наибольший |КЭ| на оси в рабочей полосе и по азимутам "
             "конуса 45°." % (B.tref("KE"), B.fref("exp"))) if pol_note else ""))
    tail_h = ["Наибольший в рабочей полосе", "Полоса %s ≤ %s, МГц" % (KST, fc(D.K_THR[0], 1)),
              "Полоса %s ≤ %s, МГц" % (KST, fc(D.K_THR[1], 0)), "Минимумы %s, МГц" % KST]
    if same_ref:                                 # опорные частоты у всех одни: в шапке, без отдельного столбца
        B.table("K", "%s по расчёту" % KST, ["Антенна", "%s на %s ГГц" % (KST, ghz_list(ref0))] + tail_h,
                rows, [1.5, 2.6, 2.0, 4.6, 3.3, 2.5], font=9)
    else:
        B.table("K", "%s по расчёту" % KST, ["Антенна", "%s / %s / %s, ГГц" % ("*f*_{1}", F0S, "*f*_{2}"),
                                             "%s на %s / %s / %s" % (KST, "*f*_{1}", F0S, "*f*_{2}")] + tail_h,
                rows, [1.5, 1.9, 2.1, 1.9, 3.3, 3.2, 2.6], font=9)
    # абзац о минимумах стоит сразу после таблицы K_стU (он о ней), а не после рисунка: так пустоту перед таблицей
    # внизу страницы есть чем заполнить (две таблицы подряд не переставляются)
    B.p("Положение минимумов %s относительно рабочей полосы %s ГГц по расчёту такое. Без МП %s. %s" % (
        KST, D.band_text_ghz(base["band"]), mins_words(bc, base["band"]),
        " ".join("С %s %s." % (it["key"], mins_words(it["mp"], it["band"])) for _, it in X["items"])))
    B.table("KE", "КЭ по расчёту (на опорных частотах из таблицы %s)" % B.tref("K"),
            ["Антенна", "КЭ на оси, %s / %s / %s" % ("*f*_{1}", F0S, "*f*_{2}"), "Наибольший КЭ на оси, МГц",
             "Полоса КЭ ≥ %s на оси, МГц" % fc(D.KE_THR, 1), "Худший КЭ в конусе 45°",
             "Наклон большой оси τ"],
            rows_ke, [1.4, 2.6, 2.6, 4.6, 2.6, 2.7], font=9)
    B.figure("exp", X["figs"]["exp"], "Ожидаемые %s, КЭ и КУ с каждой МП (цвет) и без МП (серый). Отрицательный "
             "КЭ означает преобладание левой КП. В опыте 3 измеряют *G* (штрихпунктир)" % KST)
    expected_meas(B, X)
    # ---- КУ
    rows, rows_w = [], []
    for nm, it, c, src in runs:
        ref, f0 = src["ref_freqs"], src["f0"]
        d = c["DN"]["hpbw_R"].get(fk(f0)) or {}
        ws = [(d.get(p) or {}).get("w") for p in ("0", "90")]
        hs = (X["hp_sum"].get(nm) or {}).get("m") if it is not None else X["hp_sum"]["без МП"]["m"]
        hs = [(hs or {}).get(p) for p in ("0", "90")]
        if it is None:
            dgt = dws = dwr = "-"
        else:
            vals = []
            for q in ref:
                a_, b_ = c["G"]["Gtot_at"].get(fk(q)), it["base"]["G"]["Gtot_at"].get(fk(q))
                vals.append(NODATA if None in (a_, b_) else fc(rdp(a_, b_, G_ND), G_ND))   # по напечатанным G
            dgt = " / ".join(vals)
            hb = [((X["hp_sum"].get(nm) or {}).get("b") or {}).get(p) for p in ("0", "90")]
            db_ = it["base"]["DN"]["hpbw_R"].get(fk(f0)) or {}
            wb = [(db_.get(p) or {}).get("w") for p in ("0", "90")]

            def dwt(a, b):                                  # изменение ширины луча по напечатанным градусам
                return " / ".join(NODATA if None in (x, y) else "%s°" % sgs(rdp(x, y, 0), 0) for x, y in zip(a, b))
            dws, dwr = dwt(hs, hb), dwt(ws, wb)
        rows.append([nm, trio(c["G"]["GR_at"], ref, G_ND), trio(c["G"]["DR_at"], ref, G_ND),
                     trio(c["G"]["Gtot_at"], ref, G_ND), dgt])

        def wt(v):
            return " / ".join(("%s°" % fc(w, 0)) if w is not None else NODATA for w in v)
        rows_w.append([nm, wt(hs), dws, wt(ws), dwr])
    f0w = ("%s = %s ГГц" % (F0S, fc(X["f0"], 2))) if same_f0 else "рабочей частоте МП"
    mg = X.get("mesh")
    # связь прироста G_R и ΔG через КЭ (формула gsum): называется у МП, которые заметно меняют КЭ на оси
    pf_t = ""
    pfs = []
    for _, it in X["items"]:
        em, eb = D.at(it["mp"], "KE", "axis_at", it["f0"]), D.at(it["base"], "KE", "axis_at", it["f0"])
        if None in (em, eb):
            continue
        pm_, pb_ = pol_factor_db(rnd(em, 2)), pol_factor_db(rnd(eb, 2))
        if abs(pm_ - pb_) >= D.KEEP.get("g_same", 0.3):
            gq = [D.at(it[s_], "G", n_, it["f0"]) for s_ in ("mp", "base") for n_ in ("Gtot_at", "GR_at")]
            # разность ΔG и прироста G_R по напечатанным в таблице числам
            dtab = None if None in gq else rdp(gq[0], gq[2], G_ND) - rdp(gq[1], gq[3], G_ND)
            pfs.append((it["key"], em, pm_, eb, pb_, dtab))
    if pfs:
        pf_t = (" %s отличается от *G* на поляризационную поправку формулы %s, поэтому прирост %s равен Δ*G* только "
                "при неизменном КЭ. %s" % (GR, B.eref("gsum"), GR, " ".join(
                    "У %s при КЭ %s поправка %s дБ против %s дБ у патча (КЭ %s), поэтому прирост %s %s Δ*G* примерно "
                    "на %s дБ%s."
                    % (k, sg_txt(em), sg_txt(pm_), sg_txt(pb_), sg_txt(eb), GR,
                       "меньше" if pm_ < pb_ else "больше", fc(abs(pm_ - pb_), 0),
                       (" (по числам таблицы на %s дБ)" % fc(abs(dtab), 2)) if dtab is not None else "")
                    for k, em, pm_, eb, pb_, dtab in pfs)))
    B.p("КУ, КНД и разность Δ*G* КУ по обеим поляризациям с МП и без МП (её измеряют в опыте 3) даны в таблице %s. КУ "
        "и КНД даны с двумя знаками%s, Δ*G* равна разности напечатанных *G*.%s Ширина луча на %s дана в таблице %s, ДН "
        "на рисунке %s (левая КП нормирована к максимуму правой, сумма R + L к своему максимуму). В опыте 4 измеряют "
        "ДН суммы R + L, поэтому с измерением сравнивают ширину луча суммы и её изменение от МП." % (
            B.tref("G"), (" (разница сеток по КУ %s дБ)" % fc(mg["dg"], 2)) if mg else "", pf_t, f0w, B.tref("W"),
            B.fref("dn")))
    B.table("G", "КУ и КНД по расчёту (на опорных частотах из таблицы %s)" % B.tref("K"),
            ["Антенна", "%s, дБи" % GR, "%s, дБи" % DR, "*G*, дБи", "Δ*G*, дБ"],
            rows, [1.9, 3.6, 3.6, 3.6, 3.8], font=9)
    B.table("W", "Ширина луча %s по расчёту на %s, сечения φ = 0° / 90°" % (W05, F0S),
            ["Антенна", "Сумма R + L", "Изменение от МП", "Правая КП", "Изменение от МП"],
            rows_w, [1.9, 3.6, 3.7, 3.6, 3.7], font=9)
    B.figure("dn", X["figs"]["dn"], "Нормированные ДН на %s в сечениях φ = 0° и 90°" % (
        ("%s = %s ГГц" % (F0S, fc(X["f0"], 2))) if same_f0 else "рабочей частоте МП"))
    rows = [verdict_cells(X, it) for _, it in X["items"]]
    tsc = tol_scope(X)
    B.p("Сводный вывод по расчёту, который нужно проверить на макете, приведён в таблице %s. Каждая МП должна "
        "показать своё свойство и сохранить остальные характеристики патча, поэтому в таблице названо и то, что "
        "сохранено, и то, что стало хуже, чем у патча без МП.%s%s" % (
            B.tref("verdict"),
            (" Совместная полоса это участок частот, содержащий %s, где одновременно %s ≤ %s и КЭ на оси ≥ %s, то "
             "есть антенна сразу и согласована, и излучает круговую поляризацию." % (
                 F0S, KST, fc(D.K_THR[0], 1), fc(D.KE_THR, 1)))
            if any("овместная полоса" in str(c_) for r_ in rows for c_ in r_) else "",
            (" " + tsc) if tsc else ""))
    B.table("verdict", "Что показывает каждая МП по расчёту",
            ["МП", "Свойство по расчёту", "Что сохранено или стало лучше",
             "Что хуже, чем у патча, и разброс при допусках"], rows,
            [1.2, 5.2, 4.9, 5.2], font=9, align=["center", "left", "left", "left"], split=True)


def expected_meas(B, X):
    """Опора опыта 1: измеренный K_стU изготовленного патча без МП (вариант платы образца не установлен) и таблица
    изменений характеристик согласования от МП по расчёту, которые сравнивают с измеренными изменениями."""
    ch = X["ch"]
    base = ch["base"]
    bc = base["chars"]
    P0 = X["P0"]
    meas = X.get("meas")
    pv = X.get("variants")
    var_t = ""
    if pv:
        var_t = (" Какой из вариантов платы патча (*L* = %s мм) стоит в образце, не установлено, расчёт выполнен для "
                 "*L* = %s мм." % (" / ".join(fg(x) for x in pv), fg(P0["Lx"])))

    def cmp_par():
        B.p("С расчётом сравнивают не сами значения %s, а их изменение от МП относительно патча без МП, измеренного в "
            "том же опыте (таблица %s). Отличия образца от модели входят и в измерение без МП, и в измерение с МП. "
            "Кривая образца отличается от расчётной и по форме, поэтому изменения переносятся на образец приближённо, "
            "сравнивают прежде всего направление и порядок сдвига краёв полосы и то, появляется ли минимум %s в "
            "рабочей полосе." % (KST, B.tref("dK"), KST))
    if meas:
        mc = meas["mc"]
        ref = base["ref_freqs"]
        b14m, b14c = mc["band_14"], bc["K"]["band_1.4"]
        rows = [["%s на %s ГГц" % (KST, ghz_list(ref)), trio(mc["at"], ref), trio(bc["K"]["at"], ref)],
                ["Наибольший %s в %s ГГц" % (KST, D.band_text_ghz(base["band"])),
                 "%s на %s МГц" % (fc(mc["max_band"]["K"], 2), fmhz(mc["max_band"]["f"])),
                 "%s на %s МГц" % (fc(bc["K"]["max_band"]["K"], 2), fmhz(bc["K"]["max_band"]["f"]))],
                ["Полоса %s ≤ %s, МГц" % (KST, fc(D.K_THR[0], 1)), band_cell(b14m, edge="край измерения"),
                 band_cell(b14c)],
                ["Минимумы %s, МГц" % KST, ", ".join("%s на %s" % (fc(m["K"], 2), fmhz(m["f"]))
                                                     for m in mc["minima"]) or "нет", mins_cell(bc["K"], sep=", ")]]
        sh = ""
        if b14m.get("at_f0") and b14c.get("at_f0"):
            dlo = seg_edges(b14m["at_f0"])[0] - seg_edges(b14c["at_f0"])[0]
            dhi = seg_edges(b14m["at_f0"])[1] - seg_edges(b14c["at_f0"])[1]
            if dlo * dhi > 0:
                edges = "По измерению края полосы %s ≤ %s сдвинуты %s на %d и %d МГц" % (
                    KST, fc(D.K_THR[0], 1), "вниз" if dlo < 0 else "вверх", abs(dlo), abs(dhi))
            else:
                edges = "Нижний край полосы %s ≤ %s по измерению сдвинут %s, верхний %s" % (
                    KST, fc(D.K_THR[0], 1), shift_words(dlo), shift_words(dhi))
            sh = " %s, ширина %d МГц против %d МГц." % (edges, b14m["mhz"], b14c["mhz"])
        nm_, nc_ = len(mc["minima"]), len([m for m in bc["K"]["minima"] if m["K"] < D.K_THR[-1]])
        if nm_ != nc_:
            sh += " У измеренной кривой %s, у расчётной %s." % (n_minima(nm_), n_minima(nc_))
        B.p("Изготовленный образец патча без МП (опора опыта 1, см. 5.1) уже измерен в диапазоне %d-%d МГц (кривая "
            "%s снята с экрана ВАЦ), с расчётом его сравнивают таблица %s и рисунок %s.%s%s В паспорте патча это "
            "измерение сравнивается с расчётом на более грубой сетке, поэтому сдвиг краёв там немного другой." % (
                mhz_int(mc["rng"][0]), mhz_int(mc["rng"][1]), KST, B.tref("meas"), B.fref("meas"), sh, var_t))
        cmp_par()                                # до рисунка и таблиц: текст, которым заполняется пустота перед ними
        B.figure("meas", X["figs"]["meas"], "%s изготовленного патча без МП, измерение и расчёт" % KST)
        B.table("meas", "%s изготовленного патча без МП" % KST, ["Величина", "Измерение", "Расчёт"], rows,
                [5.5, 5.5, 5.5], font=9, align=["left", "left", "left"])
    else:
        B.p("Опорой опыта 1 служит %s патча без МП, измеренный в этом же опыте. Данных прежнего измерения "
            "изготовленного патча нет, сравнение с образцом не приводится.%s" % (KST, var_t))
    # изменение от МП по расчёту
    thr = D.K_THR[0]
    rows = []
    for _, it in X["items"]:
        mp, b, ref = it["mp"], it["base"], it["ref_freqs"]
        dk = " / ".join(sgs(rdp(mp["K"]["at"].get(fk(q)), b["K"]["at"].get(fk(q)), 2), 2) for q in ref)
        dmax = sgs(rdp(mp["K"]["max_band"]["K"], b["K"]["max_band"]["K"], 2), 2)
        am, ab = mp["K"]["band_1.4"].get("at_f0"), b["K"]["band_1.4"].get("at_f0")
        if am and ab:
            dlo, dhi = seg_edges(am)[0] - seg_edges(ab)[0], seg_edges(am)[1] - seg_edges(ab)[1]
            edge = "%s / %s" % (sgs(dlo, 0), sgs(dhi, 0))
            wid = sgs(am["mhz"] - ab["mhz"], 0)
        else:
            edge = wid = "полосы с МП нет" if ab else NODATA
        a2, b2 = (mp["K"].get(K_BANDS[1]) or {}).get("mhz"), (b["K"].get(K_BANDS[1]) or {}).get("mhz")
        if wid not in (NODATA, "полосы с МП нет"):     # вторая полоса согласования (уровень 2) рядом с первой
            wid += " / %s" % (sgs(a2 - b2, 0) if None not in (a2, b2) else "нет" if b2 is not None else NODATA)
        rows.append([it["key"], dk, dmax, edge, wid, mins_cell(mp["K"])])
    same_ref = all(it["ref_freqs"] == base["ref_freqs"] for _, it in X["items"])
    fl = ("на %s ГГц" % ghz_list(base["ref_freqs"])) if same_ref else "на *f*_{1} / %s / *f*_{2}" % F0S
    if not meas:
        cmp_par()
    B.table("dK", "Изменение %s от МП по расчёту (с МП минус без МП)" % KST,
            ["МП", "Δ%s %s" % (KST, fl), "Изменение наибольшего %s в рабочей полосе" % KST,
             "Сдвиг краёв полосы %s ≤ %s, нижний / верхний, МГц" % (KST, fc(thr, 1)),
             "Изменение ширины полос %s ≤ %s / ≤ %s, МГц" % (KST, fc(thr, 1), fc(D.K_THR[1], 0)),
             "Минимумы %s с МП, МГц" % KST],
            rows, [1.3, 3.3, 2.7, 3.5, 2.9, 2.8], font=9)


def sec_report(B, X):
    B.h(1, "7 Содержание отчёта")
    cmp_t = ("таблицами %s, %s и %s" % (B.tref("dK"), B.tref("K"), B.tref("meas"))) if X.get("meas") else (
        "таблицами %s и %s" % (B.tref("dK"), B.tref("K")))
    B.items(["Цель работы, описание макета, схема установки, перечень оборудования.",
             "Опыт 1. Графики %s(*f*/%s) без МП и с каждой МП, значения на опорных частотах, полосы %s ≤ %s и ≤ %s и "
             "минимумы, изменение от МП, сравнение с %s.%s" % (
                 KST, F0S, KST, fc(D.K_THR[0], 1), fc(D.K_THR[1], 0), cmp_t,
                 "".join(" Для %s общий график %s с патчем без МП, сравнение ширины полос по обоим уровням и "
                         "наибольшего %s между минимумами и в рабочей полосе (заполненная таблица %s)." % (
                             it_["key"], KST, KST, B.tref("form1"))
                         for _, it_ in X["items"] if it_["kind"] == "wide")),
             "Опыт 2. Графики КЭ(*f*) и τ(*f*), полосы КЭ ≥ %s и совместная полоса (участок с %s, где сразу КЭ на оси "
             "≥ %s и %s ≤ %s), оценка погрешности (и по разности *P*(ψ) и *P*(ψ + 180°) у патча без МП), сравнение с "
             "таблицей %s." % (fc(D.KE_THR, 1), F0S, fc(D.KE_THR, 1), KST, fc(D.K_THR[0], 1), B.tref("KE")),
             "Опыт 3. *G*, %s и Δ*G* (среднее и разброс по повторам), сравнение с таблицей %s." % (GR, B.tref("G")),
             "Опыт 4. Нормированные ДН *F*(θ), дБ, в декартовых координатах с уровнем −3 дБ, ширина луча %s без "
             "МП и с МП (по пересечению уровня и по параболе), её изменение, сравнение с таблицей %s." % (
                 W05, B.tref("W")),
             "Выводы по каждой МП: выражено ли свойство, сохранились ли остальные характеристики патча (таблицы %s и "
             "%s), причины расхождений с расчётом." % (B.tref("props"), B.tref("verdict"))])


def questions(X):
    """(вопрос, ответ): ответы с числами из расчёта."""
    ch, fit = X["ch"], X["fit_base"]
    bc = ch["base"]["chars"]
    kc = ke_band_coef(D.KE_THR)
    far = X["far"]
    Bq = X["B"]
    hw = hand_words(X)
    qa = []
    qa.append(("Почему патч со срезанными углами при одной точке питания излучает волну с круговой поляризацией, и "
               "какие условия для этого нужны?",
               "Срезанные углы снимают вырождение мод, моды вдоль диагоналей *u* и *v* получают разные частоты (по "
               "расчёту %s и %s ГГц), штырь на оси *x* возбуждает обе. Между частотами одна мода отстаёт, другая "
               "опережает, и при равных амплитудах и *Q*(%s − %s)/%s ≈ 1 выполняется условие КП %s." % (
                   fc(fit["fu"], 3), fc(fit["fv"], 3), FV, FU, FC, Bq.eref("cp"))))
    qa.append(("Как направление вращения поля зависит от расположения срезов и штыря? Что изменится при повороте на "
               "90° платы патча относительно штыря и при повороте всей антенны вокруг оси *z*?",
               "Опережает мода диагонали со срезами (её частота выше), а знаки амплитуд мод задаёт штырь, поэтому "
               "направление вращения задаёт их взаимное расположение. Плата патча, повёрнутая относительно штыря "
               "(срезы на другой диагонали), даёт %s поляризацию, как и штырь на оси *y* при прежних срезах. При "
               "повороте всей антенны срезы и штырь поворачиваются вместе, поляризация остаётся %s, а большая ось "
               "эллипса (угол τ) поворачивается на тот же угол." % (hw["other"], hw["nom"])))
    k1, k2 = D.K_THR
    qa.append(("Как связаны Г, %s и потери рассогласования, чему они равны при %s = %s и %s?"
               % (KST, KST, fc(k1, 1), fc(k2, 0)),
               "Г = (*Z*_{2} − *Z*_{1})/(*Z*_{2} + *Z*_{1}), %s = (1 + |Г|)/(1 − |Г|), отражается доля |Г|² "
               "мощности, потери −10lg(1 − |Г|²). При %s = %s отражается %s %% мощности (|Г| = %s), потери %s дБ, "
               "при %s = %s отражается %s %% (|Г| = %s), потери %s дБ." % (
                   KST, KST, fc(k1, 1), fc(100 * gam_of_k(k1) ** 2, 1), fc(gam_of_k(k1), 3), fc(mismatch_db(k1), 2),
                   KST, fc(k2, 0), fc(100 * gam_of_k(k2) ** 2, 0), fc(gam_of_k(k2), 3), fc(mismatch_db(k2), 2))))
    rdb = 20 * math.log10(1 / D.KE_THR)
    qa.append(("Как связаны КЭ и осевое отношение? Найдите осевое отношение при КЭ = %s." % fc(D.KE_THR, 1),
               "КЭ = *b*/*a*, осевое отношение *r* = *a*/*b* = 1/КЭ, в децибелах *r*_{дБ} = 20lg(1/КЭ). При КЭ = %s "
               "осевое отношение *r* = %s, или %s дБ." % (fc(D.KE_THR, 1), fc(1 / D.KE_THR, 2), fc(rdb, 1))))
    qa.append(("Почему для КЭ достаточно найти %s и %s и как определить направление вращения?" % (PMAX, PMIN),
               "КЭ = √(%s/%s), так как по формуле %s максимум мощности пропорционален *a*², а минимум *b*². Проекции "
               "эллипса от направления вращения не зависят, его дают комплексные *S*_{21} при ψ = 0 и 90° "
               "(%s ∝ *S*_{x} + j*S*_{y}, %s ∝ *S*_{x} − j*S*_{y}) или антенна с известной КП." % (
                   PMIN, PMAX, Bq.eref("ppsi"), ER, EL)))
    qa.append(("Почему полоса КП патча много уже полосы согласования? Оцените её по добротности мод.",
               "КП есть только там, где разность фаз мод близка к 90°, а амплитуды близки, и то и другое меняется с "
               "частотой тем быстрее, чем выше *Q*. По формуле %s полоса КЭ ≥ %s около %s %s/*Q*, при *Q* = %s это "
               "%d МГц, по расчёту поля %s. Согласование дают оба резонанса вместе, полоса %s ≤ %s у патча %s." % (
                   Bq.eref("bw"), fc(D.KE_THR, 1), fc(kc, 2), FC, fc(fit["Q"], 1),
                   int(D.rhu(kc * fit["f0m"] / fit["Q"] * 1000)), bw_short(bc["KE"]["band_axis_0.7"]), KST,
                   fc(D.K_THR[0], 1), bw_short(bc["K"]["band_1.4"]))))
    rb = X["rho"]["без МП"]
    pol = [(e, it) for e, it in X["items"] if it["kind"] == "pol"]
    tx = ""
    if pol:
        e_, it_ = pol[0]
        kv = D.at(it_["mp"], "KE", "axis_at", it_["f0"])
        r1, r0 = (X["rho"].get(it_["key"]) or {}).get(fk(it_["f0"])), rb.get(fk(it_["f0"]))
        if None not in (kv, r1, r0):
            tx = (" У %s по расчёту сдвиг фаз составляющих на %s ГГц %s° вместо %s° без МП, КЭ на оси %s." % (
                it_["key"], fc(it_["f0"], 2), fc(r1[1], 0), fc(r0[1], 0), sg_txt(kv)))
    wide = [(e, it) for e, it in X["items"] if it["kind"] == "wide"]
    if wide:
        e_, it_ = wide[0]
        rm, r0 = rho_rng(X["rho"].get(it_["key"]) or {}, it_["ref_freqs"]), rho_rng(rb, it_["ref_freqs"])
        kv = D.at(it_["mp"], "KE", "axis_at", it_["f0"])
        kb_ = D.at(it_["base"], "KE", "axis_at", it_["f0"])
        if rm and r0 and None not in (kv, kb_):
            tx += (" У %s в рабочей полосе сдвиг фаз составляющих %s (без МП %s), |%s/%s| %s (без МП %s), КЭ на оси на "
                   "%s ГГц %s против %s без МП." % (
                       it_["key"], rng_txt(rm[2], rm[3], 0, "°"), rng_txt(r0[2], r0[3], 0, "°"), EV, EU,
                       rng_txt(rm[0], rm[1], 2), rng_txt(r0[0], r0[1], 2), fc(it_["f0"], 2), sg_txt(kv),
                       sg_txt(kb_)))
    qa.append(("Как метаповерхность над патчем меняет условие круговой поляризации и чем это видно в расчёте?",
               "Малые кольца нерезонансны и ведут себя как ёмкости, решётка близко к патчу входит в его резонатор и "
               "меняет частоты и добротности мод. Без колец у двух противоположных углов она действует на моды *u* и "
               "*v* по-разному, меняются отношение амплитуд и сдвиг фаз составляющих поля по диагоналям, а с ними "
               "КЭ.%s" % tx))
    for w_ in wide_resonator(X):                 # широкополосная МП с кольцом: как она расширяет полосу согласования
        it_ = w_["it"]
        mp_, b_ = it_["mp"], it_["base"]
        sm_, sb_ = seg_of(mp_["K"].get(K_BANDS[0]) or {}), seg_of(b_["K"].get(K_BANDS[0]) or {})
        ms_, mb_ = mp_["K"].get("minima") or [], b_["K"].get("minima") or []
        num = ""
        if sm_ and sb_:
            num = " По расчёту полоса %s ≤ %s с %s %s против %s без МП" % (KST, fc(D.K_THR[0], 1), it_["key"],
                                                                         seg_txt(sm_), seg_txt(sb_))
            if len(ms_) > len(mb_):
                num += ", минимумы %s на %s МГц" % (KST, " и ".join(fmhz(m_["f"]) for m_ in ms_))
            num += "."
        lp, ar = w_["loop"], w_["arr"]
        qa.append(("За счёт чего %s расширяет полосу согласования%s?" % (
            it_["key"], " и зачем над кольцом стоит петля" if lp else ""),
                   "Кольцо %s связано с патчем и работает как второй резонатор (его собственная частота в расчёте "
                   "не определялась, размеры и высота подобраны расчётом). У пары связанных резонаторов два "
                   "резонанса согласования, полоса %s расширяется.%s Но "
                   "кольцо нагружает обе моды патча одинаково, их добротность падает, и при том же разносе частот "
                   "сдвиг фаз мод становится меньше 90°, круговая поляризация ухудшается.%s%s" % (
                       plata(w_["ring"], "gen", "платы МП"), KST, num,
                       (" Петля вдоль диагонали *%s* связана в основном с модой *%s*, она снимает с неё часть нагрузки "
                        "кольца и возвращает сдвиг фаз к 90°." % (lp["along"], lp["along"])) if lp else "",
                       " Решётка без двух угловых колец поддерживает разнос частот мод." if ar else "")))
    tx = ""
    gain = [(e, it) for e, it in X["items"] if it["kind"] == "gain"]
    if gain:
        e_, it_ = gain[0]
        a, c_ = D.at(it_["mp"], "G", "DR_at", it_["f0"]), D.at(it_["base"], "G", "DR_at", it_["f0"])
        if None not in (a, c_):
            tx += " У %s по расчёту %s на %s ГГц %s дБи против %s дБи без МП." % (
                it_["key"], DR, fc(it_["f0"], 2), fc(a, G_ND), fc(c_, G_ND))
    de = X.get("dn_err") or {}
    if gain and de.get("narrow"):
        dd = de["delta"][de["narrow_key"]]
        tx += (" Луч суммы R + L в сечениях φ = 0° и 90° уже на %s° и %s°. Вклад каждой платы отдельно не "
               "рассчитывался." % (fc(-dd[0], 0), fc(-dd[1], 0)))
    if gain:
        lp = [bc for bc in X["boards"][gain[0][1]["key"]] if bc["kind"] == "loop"]
        if len(lp) > 1 and all(bc.get("square") for bc in lp):
            dn_ = all(lp[i + 1]["long"] < lp[i]["long"] - 1e-6 for i in range(len(lp) - 1))
            tx += (" У %s над решёткой %s одно над другим (%s мм снизу вверх)%s." % (
                gain[0][1]["key"], {2: "два кольца", 3: "три кольца"}.get(len(lp), "%d колец" % len(lp)),
                " и ".join(fg(round(bc["long"], 2)) for bc in lp),
                ", верхнее меньше, как директоры волнового канала" if dn_ else ""))
    wk9 = [w_["key"] for w_ in wide_resonator(X)]
    if wk9 and gain:
        oth9 = [it_["key"] for _, it_ in X["items"] if it_["key"] not in wk9 and
                any(bc["kind"] == "loop" for bc in X["boards"][it_["key"]])]
        tx += (" Кольцо над патчем одновременно меняет и входное сопротивление антенны, как второй резонатор. У %s "
               "размеры и высоты плат подобраны расчётом под это действие (полоса согласования)%s. Собственные "
               "частоты колец и петель в расчёте не определялись." % (
                   join_and(wk9), (", у %s под действие директора" % join_and(oth9)) if oth9 else ""))
    qa.append(("Что даёт петля или кольцо над патчем и почему директоры делают короче резонансных?",
               "Наведённый ток переизлучает волну. Элемент, настроенный выше рабочей частоты (короче резонансного), "
               "имеет ёмкостное сопротивление, его ток опережает по фазе, и с учётом набега фазы до него "
               "переизлучённое поле складывается с полем патча в зените, как у директора волнового канала (длинный "
               "элемент работал бы как рефлектор).%s" % tx))
    de = X.get("dn_err") or {}
    gd = gain_delta(X)
    tw = ""
    if gd and de.get("narrow") and de.get("err"):
        tw = (" Ширина луча эталона не требует, %s сужает луч на %s° при ошибке отсчёта около ±%s° (отражения "
              "−%s дБ)." % (gd[0], fc(de["narrow"], 0), fc(de["err"][-1], 0), fc(-REFL_DB[-1], 0)))
    pq_, pa_ = "", ""
    thr_g_ = float((getattr(D, "VERDICT", {}).get("gain_db") or (1.0,))[0])
    for _, it_ in X["items"]:              # МП, которая по измеряемому G выглядит направленной, а по G_R нет
        if it_["kind"] == "gain":
            continue
        f0_ = it_["f0"]
        gt_, gb_ = D.at(it_["mp"], "G", "Gtot_at", f0_), D.at(it_["base"], "G", "Gtot_at", f0_)
        g1_, g2_ = D.at(it_["mp"], "G", "GR_at", f0_), D.at(it_["base"], "G", "GR_at", f0_)
        if None in (gt_, gb_, g1_, g2_) or rdp(gt_, gb_, G_ND) < thr_g_ or g1_ >= g2_:
            continue
        pq_ = " Почему %s с ростом *G* не называют направленной?" % it_["key"]
        pa_ = (" У %s *G* выше на %s дБ, но %s ниже (%s против %s дБи у патча): мощность правой КП переходит в "
               "линейную поляризацию, это и есть её свойство, а рост *G* попутный." % (
                   it_["key"], fc(rdp(gt_, gb_, G_ND), G_ND), GR, fc(g1_, G_ND), fc(g2_, G_ND)))
        break
    qa.append(("Зачем при измерении КУ нужны два ортогональных положения линейной антенны, как перейти к %s и "
               "почему выигрыш от МП проверяют разностью Δ*G* и шириной луча?%s" % (GR, pq_),
               "Линейная антенна принимает проекцию поля на свою ось, сумма мощностей при двух ортогональных "
               "положениях даёт *G*, множитель (1 + КЭ)²/(2(1 + КЭ²)) даёт %s по формуле %s при преобладании правой "
               "КП. %s, а в разности, измеренной подряд, погрешность эталона сокращается.%s%s" % (
                   GR, Bq.eref("gsum"), gain_answer(X), tw, pa_)))
    r150 = far["rows"][1]
    qa.append(("Как выбрать расстояние между антеннами и почему в опыте 3 учитывают размер эталона?",
               "По формуле %s для антенн, которые реально используются. Эталон в опыте 3 тоже должен быть в дальней "
               "зоне, иначе его КУ занижен, а КУ исследуемой антенны завышен. С рупорами %s мм *R* ≥ %s м, с рупорами "
               "%s мм %s м (таблица %s), условие *R* ≥ 10λ даёт %s м." % (
                   Bq.eref("far"), fg(REF_HORNS[0]), fc(r150["ref"][REF_HORNS[0]], 2), fg(REF_HORNS[-1]),
                   fc(far["rows"][2]["ref"][REF_HORNS[-1]], 2), Bq.tref("far"), fc(far["r10"], 2))))
    pe = X["perr"]
    rf = pe["refl"]
    gw = X["gate"]
    qa.append(("Почему переотражения искажают КЭ, измеренный методом вращения, и как это уменьшить?",
               "Отражённая волна меняет направление вращения и добавляется к составляющей другого направления. При "
               "отражении −%s дБ КЭ патча без МП %s измеряется в пределах %s-%s. Помогают РПМ в точках отражения "
               "(отражение от пола при *R* = %s м запаздывает на %s нс, его стробированием не отделить), развязка "
               "вспомогательной антенны не хуже %s дБ и стробирование ВАЦ с окном не короче %d*Q*/(π*f*), %d-%d нс, "
               "иначе окно обрезает звон антенны." % (
                   fc(-REFL_DB[0], 0), fc(rf["e"], 2), fc(rf["r"][0][0], 2), fc(rf["r"][0][1], 2),
                   fc(far["R_rec"], 2), fc(gw["floor"], 1), fc(-XPOL_DB[1], 0), GATE_NTAU, gw["lo"], gw["hi"])))
    meas = X.get("meas")
    if meas and meas["mc"]["band_14"].get("at_f0") and bc["K"]["band_1.4"].get("at_f0"):
        a, b = meas["mc"]["band_14"]["at_f0"], bc["K"]["band_1.4"]["at_f0"]
        tx = ("Измеренная полоса %s ≤ %s образца %d-%d МГц против %d-%d МГц по расчёту. " % (
            (KST, fc(D.K_THR[0], 1)) + seg_edges(a) + seg_edges(b)))
    else:
        tx = ""
    pv = X.get("variants")
    qa.append(("Почему в опыте 1 с расчётом сравнивают изменение %s от МП, а не сами значения, и что сильнее всего "
               "сдвигает частоту патча?" % KST,
               "%sОбразец отличается от модели%s. Поле патча в основном в воздухе, частоту сильнее всего сдвигают "
               "высота стоек и зазоры между платами, меньше ε FR4, добавляются размер патча, пайка, разъём, кабель и "
               "калибровка. Эти отличия входят и в измерение без МП, и в измерение с МП, поэтому сравнивать с "
               "расчётом надёжнее изменение от МП." % (
                   tx, (", вариант платы патча в образце (*L* = %s мм) не установлен" % " / ".join(fg(x) for x in pv))
                   if pv else "")))
    qa.append(("Почему плату МП нельзя поворачивать на 90° и переворачивать?",
               "Поворот на 90° переносит анизотропию на другую диагональ патча, свойство платы теряется или меняется на "
               "противоположное. Перевёрнутая плата ближе к патчу и отражена зеркально, при ключе на оси *y* её "
               "анизотропия тоже переходит на другую диагональ%s." % (
                   " (подробнее в 3.2)" if flip_cons(X) else "")))
    return qa


def sec_questions(B, X):
    B.h(1, "8 Контрольные вопросы")
    for n, (q, _) in enumerate(X["qa"]):
        B.p("%d. %s" % (n + 1, q))


# Записи по ГОСТ Р 7.0.100-2018 (заголовок по первому автору при одном-трёх авторах, при четырёх запись под
# заглавием; разделитель «. –» между областями заменён точкой, как разрешает стандарт)
REFS = {
    "balanis": "Balanis, C. A. Antenna theory : analysis and design / C. A. Balanis. 4th ed. Hoboken : Wiley, 2016. "
               "1104 p.",
    "sazonov": "Сазонов, Д. М. Антенны и устройства СВЧ : учебник для вузов / Д. М. Сазонов. Москва : Высшая школа, "
               "1988. 432 с.",
    "fradin": "Фрадин, А. З. Измерение параметров антенно-фидерных устройств / А. З. Фрадин, Е. В. Рыжков. 2-е изд. "
              "Москва : Связь, 1972. 352 с.",
    "ta2015": "Ta, S. X. Low-profile broadband circularly polarized patch antenna using metasurface / S. X. Ta, I. Park "
              "// IEEE Transactions on Antennas and Propagation. 2015. Vol. 63, no. 12. P. 5929-5934.",
    "patent": "Patent No. 9831557 B2 United States. Broadband circularly polarized antenna using metasurface : publ. "
              "28.11.2017 / I. Park, S. X. Ta.",
    "nasim2016": "Nasimuddin. Bandwidth enhancement of a single-feed circularly polarized antenna using a metasurface : "
                 "metamaterial-based wideband CP rectangular microstrip antenna / Nasimuddin, Z. N. Chen, X. Qing // "
                 "IEEE Antennas and Propagation Magazine. 2016. Vol. 58, no. 2. P. 39-46.",
    "chaimool_pier": "Chaimool, S. Simultaneous gain and bandwidths enhancement of a single-feed circularly polarized "
                     "microstrip patch antenna using a metamaterial reflective surface / S. Chaimool, K. L. Chung, "
                     "P. Akkaraekthalin // Progress In Electromagnetics Research B. 2010. Vol. 22. P. 23-37.",
    "bahl1982": "Bahl, I. J. Design of microstrip antennas covered with a dielectric layer / I. J. Bahl, P. Bhartia, "
                "S. S. Stuchly // IEEE Transactions on Antennas and Propagation. 1982. Vol. 30, no. 2. P. 314-318.",
    "zhu2013": "Linear-to-circular polarization conversion using metasurface / H. L. Zhu, S. W. Cheung, K. L. Chung, "
               "T. I. Yuk // IEEE Transactions on Antennas and Propagation. 2013. Vol. 61, no. 9. P. 4615-4623.",
    "chaimool_ieice": "Chaimool, S. Bandwidth and gain enhancement of microstrip patch antennas using reflective "
                      "metasurface / S. Chaimool, K. L. Chung, P. Akkaraekthalin // IEICE Transactions on "
                      "Communications. 2010. Vol. E93-B, no. 10. P. 2496-2503.",
}


def sec_refs(B, X):
    B.h(1, "Список литературы")
    order = B.plan["cites"] if B.plan else B.cites
    for n, k in enumerate(order):
        par = B.p("%d. %s" % (n + 1, REFS[k]), indent=True, align="left", size=11)
        par.paragraph_format.keep_together = True


def sec_answers(B, X):
    B.h(1, "Приложение А", new_page=True, center=True)
    B.p("(справочное)", indent=False, align="center", after=2)
    B.p("Ответы на контрольные вопросы", indent=False, align="center", bold=True, after=4)
    size = float((B.plan or {}).get("ans_size") or ANS_SIZE[0])     # кегль может быть поджат (короткий хвост)
    for n, (q, a) in enumerate(X["qa"]):
        B.p("%d. %s" % (n + 1, a), size=size)


def build_doc(X, plan=None):
    B = Builder(plan)
    X["B"] = B
    sec_title(B, X)
    sec_goal(B, X)
    sec_theory(B, X)
    sec_object(B, X)
    sec_equipment(B, X)
    sec_procedure(B, X)
    sec_expected(B, X)
    sec_report(B, X)
    X["qa"] = questions(X)
    sec_questions(B, X)
    sec_refs(B, X)
    sec_answers(B, X)
    B.props(X["date"])
    return B


# ====================================================================== проверки текста
def text_checks(B, X):
    txt = "\n".join(B.texts)
    errs, notes = [], []
    if "\u2014" in txt:
        errs.append("длинное тире: %d" % txt.count("\u2014"))
    for m in re.finditer(r".{0,30} - .{0,30}", txt):
        errs.append("« - » как тире: «%s»" % m.group(0))
    if "КСВН" in txt or "КСВ " in txt:
        errs.append("КСВН вместо K_стU")
    for pat, why in (("н/д", "«н/д» вместо «нет расчёта»"), ("Резонит", "имя изготовителя")):
        if pat in txt:
            errs.append(why)
    if re.search(r"минус\s+\d", txt):
        errs.append("«минус» словом перед числом вместо знака")
    tags = {X["ch"]["service"]["runs"][k]["tag"] for k in X["ch"]["service"]["runs"]}
    for pat in ["C:\\", "WORK", ".py", "pkg_", "mslib", "patchlib", "kit.json", "data.npz", "metrics.json"]:
        if pat in txt:
            errs.append("служебное «%s»" % pat)
    for pat in sorted(tags) + ["runs"]:
        if pat and re.search(r"(?<![\wА-Яа-я])%s(?![\wА-Яа-я])" % re.escape(pat), txt):
            errs.append("служебное «%s»" % pat)
    for m in re.finditer(r"(?<![\w.])\d+\.\d+(?![\w.])", txt):
        if m.group(0) in B.secnums:              # номера разделов «2.1», ссылки «по 3.2»
            continue
        errs.append("десятичная точка: «%s»" % txt[max(0, m.start() - 20):m.end() + 20].replace("\n", " "))
    en = txt.count("\u2013")
    notes.append("коротких тире: %d (только подписи рисунков и таблиц)" % en)
    return errs, notes


# ====================================================================== Word -> PDF
WD_STATS = dict(Words=0, Lines=1, Pages=2, Characters=3, Paragraphs=4, CharactersWithSpaces=5)   # wdStatistic*


def to_pdf(docx_path, pdf_path, stats=None):
    """PDF через Word; в stats (словарь) пишется статистика документа по Word и версия Word для app.xml."""
    import pythoncom
    import win32com.client as w
    pythoncom.CoInitialize()
    word = w.DispatchEx("Word.Application")
    word.Visible = False
    word.DisplayAlerts = 0
    pages = None
    try:
        doc = word.Documents.Open(str(docx_path), False, False, False)
        doc.Fields.Update()
        doc.Repaginate()
        pages = int(doc.ComputeStatistics(2))
        if stats is not None:
            for nm, k in WD_STATS.items():
                stats[nm] = int(doc.ComputeStatistics(k))
            try:
                stats["AppVersion"] = "%d.0000" % int(float(str(word.Version)))
            except (TypeError, ValueError):
                pass
        # DOCX не пересохраняется: иначе Word впишет в свойства имя своего пользователя (lastModifiedBy)
        # PDF со свойствами документа (название, автор): IncludeDocProps = True, остальное по умолчанию
        doc.ExportAsFixedFormat(str(pdf_path), 17, False, 0, 0, 1, 1, 0, True, True, 0, True, True, False)
        doc.Close(False)
    finally:
        word.Quit()
        pythoncom.CoUninitialize()
    return pages


def app_xml(stats=None):
    """docProps/app.xml без следов шаблона python-docx: приложение, организация и (после выгрузки PDF) статистика
    Word (страницы, слова, знаки, строки, абзацы) и его версия."""
    s = stats or {}
    el = [("TotalTime", "0")]
    for nm in ("Pages", "Words", "Characters", "Lines", "Paragraphs", "CharactersWithSpaces"):
        if s.get(nm) is not None:
            el.append((nm, str(int(s[nm]))))
    el += [("Application", "Microsoft Office Word"), ("DocSecurity", "0"), ("ScaleCrop", "false"),
           ("Company", COMPANY), ("LinksUpToDate", "false"), ("SharedDoc", "false"), ("HyperlinksChanged", "false")]
    if s.get("AppVersion"):
        el.append(("AppVersion", s["AppVersion"]))
    body = "".join("<%s>%s</%s>" % (k, _esc(v), k) for k, v in el)
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            '<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties" '
            'xmlns:vt="http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes">%s</Properties>' % body)


def patch_docx_app(docx_path, stats):
    """Переписать docProps/app.xml готового DOCX статистикой Word (остальные части пакета без изменений)."""
    import zipfile
    src = Path(docx_path)
    tmp = src.with_name(src.stem + "_app.tmp")
    with zipfile.ZipFile(src) as zi, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zo:
        for info in zi.infolist():
            data = zi.read(info.filename)
            if info.filename == "docProps/app.xml":
                data = app_xml(stats).encode("utf-8")
            zo.writestr(info, data)
    os.replace(tmp, src)


def _pdf_blocks(pdf_path):
    try:
        import pymupdf as fitz                   # новое имя пакета (старое fitz выдаёт предупреждение в журнал)
    except ImportError:
        import fitz
    pages, H = [], 842.0
    with fitz.open(str(pdf_path)) as pdf:
        for page in pdf:
            H = page.rect.height
            bl = []
            for b in page.get_text("dict")["blocks"]:
                y0, y1 = b["bbox"][1], b["bbox"][3]
                if y0 > H - 62:                      # колонтитул с номером страницы
                    continue
                txt, lines = "", []
                if b["type"] == 0:
                    txt = " ".join(s["text"] for ln in b["lines"] for s in ln["spans"]).strip()
                    lines = [(ln["bbox"][1], " ".join(s["text"] for s in ln["spans"]).strip()) for ln in b["lines"]]
                bl.append(dict(y0=y0, y1=y1, img=(b["type"] == 1), text=txt, lines=lines))
            bl.sort(key=lambda q: q["y0"])
            pages.append(bl)
    return pages, H


def find_voids(pdf_path, plan):
    """Страницы с пустотой внизу больше VOID_PT, после которых страница начинается рисунком или заголовком таблицы
    (рисунок или таблица не поместились целиком). Возвращает [{page, free, key, kind, img_h, cap_h, nxt, cap_y1}];
    у таблицы key «t:<ключ>», cap_y1 верх её заголовка."""
    pages, H = _pdf_blocks(pdf_path)
    bottom = H - 20 / 25.4 * 72
    out = []
    for i in range(1, len(pages) - 1):
        bl, nxt = pages[i], pages[i + 1]
        if not bl or not nxt:
            continue
        free = bottom - max(b["y1"] for b in bl)
        if free < VOID_PT:
            continue
        mt = re.match(r"Таблица (\d+) – ", nxt[0]["text"]) if not nxt[0]["img"] else None
        if mt:
            num = int(mt.group(1))
            if 1 <= num <= len(plan["tabs"]):
                out.append(dict(page=i + 1, free=free, key="t:" + plan["tabs"][num - 1], num=num, kind="t",
                                img_h=None, cap_h=0.0, nxt=nxt, cap_y1=nxt[0]["y0"],
                                page_bottom=max(b["y1"] for b in nxt)))
            continue
        if not nxt[0]["img"]:
            continue
        cap = next((b for b in nxt if re.match(r"Рисунок \d+ – ", b["text"])), None)
        mm = re.match(r"Рисунок (\d+) ", cap["text"]) if cap else None
        if not mm:
            continue
        num = int(mm.group(1))
        if not (1 <= num <= len(plan["figs"])):
            continue
        imgs = [b for b in nxt if b["img"] and b["y0"] < cap["y0"]]
        if not imgs:
            continue
        img_h = min(max(b["y1"] for b in imgs), cap["y0"]) - nxt[0]["y0"]
        out.append(dict(page=i + 1, free=free, key=plan["figs"][num - 1], num=num, kind="fig", img_h=img_h,
                        cap_h=cap["y1"] - cap["y0"] + 12, nxt=nxt, cap_y1=cap["y1"],
                        page_bottom=max(b["y1"] for b in nxt)))
    return out


def tail_short(pdf_path):
    """Последняя страница занята меньше чем на TAIL_PT (короткий хвост приложения)."""
    pages, H = _pdf_blocks(pdf_path)
    if len(pages) < 2 or not pages[-1]:
        return False
    top = 20 / 25.4 * 72
    return max(b["y1"] for b in pages[-1]) - top < TAIL_PT


def _nm(s):
    return re.sub(r"\s+", "", s or "")[:14]


def apply_void_fixes(fixes, plan, elems, log):
    """Пустота перед рисунком: уменьшить рисунок (не меньше 0,9 ширины), если он почти помещается, иначе отложить
    его на столько следующих элементов своего подраздела (абзацев, таблиц и формул до заголовка или другого
    рисунка), сколько их уместится в пустоте. Формула не отрывается ни от абзаца перед ней, ни от продолжения после
    неё (абзац со строчной буквы, «где ...»). Высоты берутся из PDF по началу текста элементов на странице, куда ушёл
    рисунок."""
    changed = False
    for fx in fixes:
        key = fx["key"]
        tab = fx.get("kind") == "t"
        what = ("таблицей %d" if tab else "рисунком %d") % fx["num"]
        if not tab:
            s_now = plan["scale"].get(key, 1.0)
            s = (fx["free"] - fx["cap_h"] - 8) / max(fx["img_h"], 1.0)
            if 0.9 <= s < 1.0 and s_now * s >= 0.85:
                plan["scale"][key] = round(s_now * s * 0.99, 3)
                log.append("пустота на стр. %d (%d пт): рисунок %d уменьшен до %s ширины" % (
                    fx["page"], fx["free"], fx["num"], plan["scale"][key]))
                changed = True
                continue
        idx = next((i for i, e in enumerate(elems) if e["t"] in ("fig", "t") and e.get("key") == key), None)
        if idx is None:
            continue
        stops = ("h", "fig", "t") if tab else ("h", "fig")   # таблица не обгоняет другую таблицу (нумерация)
        foll, j = [], idx + 1
        while j < len(elems) and elems[j]["t"] not in stops:
            foll.append(elems[j])
            j += 1
        stop = elems[j] if j < len(elems) else None
        cur = plan["defer"].get(key, 0)
        rest = foll[cur:]
        lines = sorted((y, t) for b in fx["nxt"] if not b["img"] for y, t in b["lines"] if y >= fx["cap_y1"] - 1)
        imgs = sorted(b["y0"] for b in fx["nxt"] if b["img"] and b["y0"] >= fx["cap_y1"] - 1)
        if not rest or not lines:
            log.append("пустота на стр. %d (%d пт) перед %s: переносить нечего" % (fx["page"], fx["free"], what))
            continue

        def ypos(e):
            """Верх элемента e на странице: по началу текста, у рисунка по верху изображения, у конца документа
            по низу страницы."""
            if e is None:
                return fx["page_bottom"] + 4
            if e["t"] == "fig":
                return imgs[0] if imgs else None
            if not e.get("m"):
                return None
            mk = _nm(e["m"])[:12]
            return next((y for y, t in lines if _nm(t).startswith(mk)), None)

        def cut_ok(a, b):
            if b is not None and b["t"] == "f":
                return False                         # абзац перед формулой остаётся с ней
            if a["t"] == "f" and b is not None and b["t"] == "p" and (b.get("m") or "x")[:1].islower():
                return False                         # продолжение после формулы («где ...») остаётся с ней
            return True
        y0 = ypos(rest[0]) if tab else lines[0][0]   # начало первого элемента после таблицы или подписи рисунка
        if y0 is None:
            log.append("пустота на стр. %d (%d пт) перед %s: элемент после неё не найден" % (fx["page"], fx["free"],
                                                                                         what))
            continue
        k = 0
        for n in range(1, len(rest) + 1):
            nxt = rest[n] if n < len(rest) else stop
            if not cut_ok(rest[n - 1], nxt):
                continue
            y = ypos(nxt)
            if y is None or y - y0 > fx["free"] - 10:
                break
            k = n
        # абзац, который целиком в пустоту не помещается, может начаться в ней и продолжиться на следующей странице
        # (перед рисунком или таблицей): длинный абзац (не меньше SPLIT_LINES[0] строк), в пустоте не меньше
        # SPLIT_LINES[1] строк, абзац не связан с формулой после него. Висячих строк не будет: Word держит не меньше
        # двух строк абзаца на каждой странице.
        if k < len(rest) and rest[k]["t"] == "p":
            nxt = rest[k + 1] if k + 1 < len(rest) else stop
            ya = y0 if k == 0 else ypos(rest[k])
            yb = ypos(nxt)
            if ya is not None and cut_ok(rest[k], nxt) and \
                    (yb is None or yb - ya >= SPLIT_LINES[0] * LINE_PT) and \
                    fx["free"] - 10 - (ya - y0) >= SPLIT_LINES[1] * LINE_PT:
                k += 1
        if k:
            plan["defer"][key] = cur + k
            log.append("пустота на стр. %d (%d пт): %s перенесён(а) за %d элемент(а) текста" % (
                fx["page"], fx["free"], ("таблица %d" if tab else "рисунок %d") % fx["num"], plan["defer"][key]))
            changed = True
        else:
            log.append("пустота на стр. %d (%d пт) перед %s не заполнена" % (fx["page"], fx["free"], what))
    return changed


def pdf_pages_png(pdf_path, out_dir, dpi=80):
    try:
        import pymupdf as fitz
    except ImportError:
        try:
            import fitz
        except ImportError:
            return []
    out = []
    for old in Path(out_dir).glob("стр_*.png"):      # страницы прежнего выпуска (их могло быть больше)
        old.unlink()
    with fitz.open(str(pdf_path)) as pdf:
        for i, page in enumerate(pdf):
            p = Path(out_dir) / ("стр_%02d.png" % (i + 1))
            page.get_pixmap(dpi=dpi).save(str(p))
            out.append(p)
    return out


# ====================================================================== запуск
def parse(argv):
    pos, opt = [], {"--chars": None, "--sample": None, "--log": None, "--work": None, "--draft": False,
                    "--no-pdf": False, "--pages": False}
    i = 1
    while i < len(argv):
        a = argv[i]
        if a in ("--chars", "--sample", "--log", "--work"):
            if i + 1 >= len(argv):
                raise SystemExit("после %s нужен путь" % a)
            opt[a] = argv[i + 1]
            i += 2
            continue
        if a in ("--draft", "--no-pdf", "--pages"):
            opt[a] = True
        elif a.startswith("--"):
            raise SystemExit("неизвестный ключ %s" % a)
        else:
            pos.append(a)
        i += 1
    return pos, opt


def ap_loss_db(delta):
    """Уменьшение КУ равномерно возбуждённого раскрыва при квадратичном набеге фазы delta на краю (в двух
    плоскостях), дБ."""
    t = np.linspace(0.0, 1.0, 4001)
    f = np.exp(1j * delta * t * t)
    I = complex(((f[1:] + f[:-1]) / 2.0 * np.diff(t)).sum())
    return float(-2.0 * 10.0 * math.log10(abs(I) ** 2))


def far_table(ch, X):
    """Дальняя зона опытов 2 и 3 для реальных размеров антенн: R ≥ 2(L1 + L2)²/λmin (в опыте 3 L1 больший из
    размеров исследуемой и эталонной антенн) и R ≥ 10λmax, м."""
    items = ch["items"]
    P = X["P0"]
    side = max([float(P["G"])] + [float(b["Sm"]) for it in items for b in (it.get("boards") or [it["board"]])])
    # высота антенны от меди земли до верха самой высокой платы МП набора
    tops = [float(b["gm"]) + float(b["tm"]) for it in items for b in (it.get("boards") or [it["board"]])]
    height = float(P["h"]) + float(P["tcu"]) + (max(tops) if tops else 0.0)
    L1 = math.sqrt(2 * side * side + height * height)
    fl = min([ch["base"]["band"][0]] + [it["band"][0] for it in items])
    fh = max([ch["base"]["band"][1]] + [it["band"][1] for it in items])
    lmin, lmax = C_MMGHZ / fh, C_MMGHZ / fl
    l0 = C_MMGHZ / ch["base"]["f0"]

    def r(a, b):
        return 2.0 * (a + b) ** 2 / lmin / 1000.0
    rows = []
    for nm, L in AUX:
        L2 = l0 / 2 if L is None else L
        rows.append(dict(name=nm, L2=L2, exp2=r(L1, L2), ref={Lr: r(max(L1, Lr), L2) for Lr in REF_HORNS}))
    r10 = 10.0 * lmax / 1000.0
    horn = next(x for x in rows if x["name"].startswith("рупор"))
    R_rec = max(horn["ref"][REF_HORNS[0]], r10)            # рупоры наименьшего раскрыва и эталон того же размера
    return dict(side=side, height=height, L1=L1, fl=fl, fh=fh, lmin=lmin, lmax=lmax, rows=rows, r10=r10, R_rec=R_rec,
                half_loss=ap_loss_db(math.pi / 4))


def ke_refl(e, rho):
    """Пределы измеренного КЭ при переотражении с относительной амплитудой rho (отражённая волна меняет направление
    вращения и добавляется к составляющей другого направления с любой фазой)."""
    q = (1 - abs(e)) / (1 + abs(e))
    q1, q2 = abs(q - rho), q + rho
    return (1 - q2) / (1 + q2), (1 - q1) / (1 + q1)


def ke_xpol(e, chi):
    """Пределы измеренного КЭ при поляризационной развязке вспомогательной антенны chi (амплитуда)."""
    e = abs(e)
    return max((e - chi) / (1 + chi * e), 1e-6), min((e + chi) / (1 - chi * e), 1.0)


CMP_ERR = (0.5, 1.0)        # типичная погрешность КУ методом сравнения без безэховой камеры, дБ


def gain_delta(X):
    """Выигрыш G_R направленной МП в рабочей полосе по расчёту (по напечатанным в таблице КУ значениям): (плата, мин,
    макс)."""
    for e, it in X["items"]:
        if it["kind"] != "gain":
            continue
        dg = [rdp(D.at(it["mp"], "G", "GR_at", q), D.at(it["base"], "G", "GR_at", q), G_ND) for q in it["ref_freqs"]
              if None not in (D.at(it["mp"], "G", "GR_at", q), D.at(it["base"], "G", "GR_at", q))]
        if dg:
            return it["key"], min(dg), max(dg)
    return None


def gain_answer(X):
    """Ответ о выигрыше КУ платы относительно погрешности метода сравнения (по данным)."""
    gd = gain_delta(X)
    if not gd:
        return "Выигрыш МП мал"
    if gd[2] <= CMP_ERR[1]:
        return "Выигрыш %s по расчёту не больше %s дБ, это сравнимо с погрешностью сравнения (%s-%s дБ)" % (
            gd[0], fc(gd[2], 1), fc(CMP_ERR[0], 1), fc(CMP_ERR[1], 0))
    return "Выигрыш %s по расчёту %s-%s дБ того же порядка, что и погрешность сравнения (%s-%s дБ)" % (
        gd[0], fc(gd[1], 1), fc(gd[2], 1), fc(CMP_ERR[0], 1), fc(CMP_ERR[1], 0))


def pol_errors(X):
    """Оценки погрешности метода вращения: переотражения у патча без МП на f0, развязка для платы с наименьшим КЭ,
    наибольшее различие КЭ платы и патча без МП на опорных частотах (с погрешностью при таком КЭ)."""
    ch = X["ch"]
    e0 = D.at(ch["base"]["chars"], "KE", "axis_at", X["f0"])
    out = {}
    if e0 is not None:
        out["refl"] = dict(e=abs(e0), r=[ke_refl(e0, 10 ** (db / 20)) for db in REFL_DB])
    if X.get("lowke"):
        it_, e_ = X["lowke"]
        rr = []
        for db in XPOL_DB:
            lo, hi = ke_xpol(e_, 10 ** (db / 20))
            rr.append((20 * math.log10(1 / hi), 20 * math.log10(1 / lo)))
        out["xpol"] = dict(key=it_["key"], e=abs(e_), rdb=20 * math.log10(1 / abs(e_)), r=rr)
    best = None
    kinds = ("wide",) if any(it["kind"] == "wide" for _, it in X["items"]) else ("wide", "gain", "other")
    for _, it in X["items"]:
        if it["kind"] not in kinds:
            continue
        for q in it["ref_freqs"]:
            a_, b_ = D.at(it["mp"], "KE", "axis_at", q), D.at(it["base"], "KE", "axis_at", q)
            if None in (a_, b_):
                continue
            if best is None or abs(a_ - b_) > abs(best["d"]):
                best = dict(d=a_ - b_, em=a_, eb=b_, key=it["key"], f=q)
    if best:
        e_ = min(abs(best["em"]), abs(best["eb"]))
        best["h"] = [(lambda r_: (r_[1] - r_[0]) / 2)(ke_refl(e_, 10 ** (db / 20))) for db in REFL_DB]
        out["dke"] = best
    if "refl" not in out:
        out["refl"] = dict(e=0.0, r=[(0.0, 0.0), (0.0, 0.0)])
    return out


def gate_info(X):
    """Окно стробирования по звону антенны и задержки отражений (опыт 2). Постоянная времени поля моды Q/(πf_м) по
    подгонке мод патча без МП, нс; окно не короче GATE_NTAU постоянных (округление вверх до GATE_STEP нс); задержка
    отражения от пола при высоте антенн H_ANT на расстоянии R_rec, нс; разность хода, которую отсекает окно, м, и
    расстояние от линии визирования, дальше которого отражения от стен отсекаются, м."""
    fb = X["fit_base"]
    taus = [fb["Qu"] / (math.pi * fb["fu"]), fb["Qv"] / (math.pi * fb["fv"])]      # f в ГГц: нс
    tmin = GATE_NTAU * max(taus)
    lo = int(GATE_STEP * math.ceil(tmin / GATE_STEP - 1e-9))
    c = C_MMGHZ / 1000.0                                                             # м/нс
    R = X["far"]["R_rec"]
    path = c * lo
    return dict(tau=taus, t40=max(taus) * math.log(100.0), tmin=tmin, lo=lo, hi=lo + GATE_STEP,
                floor=(2 * math.hypot(R / 2, H_ANT) - R) / c, path=path,
                wall=math.sqrt(((R + path) / 2) ** 2 - (R / 2) ** 2))


def offaxis_ke(runs, degs=OFFAXIS_DEG):
    """Наибольшее изменение КЭ при отклонении направления от оси антенны на degs (по сечениям ДН φ = 0, 45, 90, 135°
    всех прогонов на их рабочих частотах): {угол: |ΔКЭ|}; пусто, если сечений нет."""
    out = {}
    for run, fq in runs:
        for p0 in D.CUT_PHIS:
            c = run.cut(fq, p0, "circ")
            if c is None:
                continue
            th = np.asarray(c["th"], float)
            R, L = 10 ** (np.asarray(c["main"]) / 20), 10 ** (np.asarray(c["cross"]) / 20)
            ke = (R - L) / (R + L)
            k0 = float(np.interp(0.0, th, ke))
            for dg in degs:
                d = max(abs(float(np.interp(s * dg, th, ke)) - k0) for s in (-1, 1))
                out[dg] = max(out.get(dg, 0.0), d)
    return out


def dn_errors(X):
    """Оценки для опыта 4 (ширина луча суммы R + L на f0): ошибка отсчёта по одному пересечению уровня -3 дБ при
    переотражениях REFL_DB (наибольшая по патчу и всем МП), смещение ширины при сглаживании вершины параболой,
    изменение ширины от каждой МП по напечатанным градусам {ключ: (Δ при φ = 0°, Δ при φ = 90°)} и наибольшее сужение
    луча направленной МП (если она есть в наборе). Пусто, если сечений ДН нет."""
    kit = X["kit"]
    runs = [(kit["base"], X["f0"])] + [(e["run"], it["f0"]) for e, it in X["items"]]
    err = []
    for db in REFL_DB:
        v = [dn_sens(r, q, ripple_db(db)) for r, q in runs]
        v = [x for x in v if x is not None]
        err.append(max(v) if v else None)
    if any(x is None for x in err):
        return {}
    delta = {}
    for e, it in X["items"]:
        hs = X["hp_sum"].get(it["key"]) or {}
        d = [rdp((hs.get("m") or {}).get(p), (hs.get("b") or {}).get(p), 0) for p in ("0", "90")]
        if None not in d:
            delta[it["key"]] = tuple(d)
    out = dict(err=err, bias=dn_parab_bias(runs), delta=delta, narrow=None, narrow_key=None)
    for e, it in X["items"]:
        if it["kind"] == "gain" and it["key"] in delta:
            out["narrow"], out["narrow_key"] = min(-x for x in delta[it["key"]]), it["key"]
            break
    return out


def hp_sum(run, fq):
    """2θ0,5р суммы R + L в сечениях φ = 0 и 90° (по полным сечениям прогона), град."""
    out = {}
    for p0 in (0, 90):
        c = cut3(run, fq, p0)
        out[str(p0)] = None if c is None else D.hpbw(c["th"], c["S"]).get("w")
    return out


def _strip_run(p):
    """Параметры без настроек расчёта D.RUN_KEYS, в том числе во вложенных словарях плат (low, top2)."""
    out = {}
    for k, v in (p or {}).items():
        if k in D.RUN_KEYS:
            continue
        out[k] = _strip_run(v) if isinstance(v, dict) else v
    return out


def _same_params(a, b):
    if set(a) != set(b):
        return False
    for k in a:
        va, vb = a[k], b[k]
        if isinstance(va, (int, float)) and isinstance(vb, (int, float)) and not isinstance(va, bool):
            if abs(float(va) - float(vb)) > 1e-6:
                return False
        elif va != vb:
            return False
    return True


MS_KEYS = ("Nm", "Nmy", "Sm", "am", "amy", "cm", "eps_m", "gm", "ms", "ms_shape", "ms_side", "pm", "pmy", "rot",
           "tand_m", "tm", "wm", "low", "top2", "ccut", "cscale", "hcut")     # параметры плат МП (без МП не влияют)


def _model_params(p):
    """Параметры модели без настроек расчёта. Без МП (ms = 0) параметры платы МП на модель не влияют и отбрасываются,
    тогда патч без МП сравнивается и с прогонами библиотеки патча, где этих ключей нет."""
    p = _strip_run(p)
    if not p.get("ms"):
        p = {k: v for k, v in p.items() if k not in MS_KEYS}
    return p


def _runs_dirs():
    """Папки прогонов для оценки по сетке: прогоны МП и прогоны библиотеки патча (та же модель патча без МП)."""
    out = [Path(D.RUNS)]
    pl_root = getattr(D.PL, "ROOT", None)
    if pl_root and (Path(pl_root) / "runs").is_dir() and Path(pl_root) / "runs" != Path(D.RUNS):
        out.append(Path(pl_root) / "runs")
    return out


def _load_run(d):
    """Прогон из любой папки прогонов (pkg_mpdata.Run читает из RUNS, на время чтения RUNS подменяется)."""
    d = Path(d)
    if d.parent == Path(D.RUNS):
        return D.Run(d.name)
    old = D.RUNS
    try:
        D.RUNS = d.parent
        return D.Run(d.name)
    finally:
        D.RUNS = old


def mesh_unc(kit, ch):
    """Неопределённость расчёта по разнице сеток: прогоны тех же моделей на более грубой сетке в папках прогонов МП и
    библиотеки патча (только чтение). Наибольшие расхождения краёв полос K_стU ≤ 1,4 и КЭ ≥ 0,7 (МГц), K_стU, КЭ на
    оси и G_R на опорных частотах, 2θ0,5р на f0. Берётся самая мелкая из более грубых сеток (при равных самый новый
    прогон). У патча без МП сохраняются сами значения на двух сетках. None, если пар нет."""
    idx = []
    for root in _runs_dirs():
        try:
            dirs = sorted(root.iterdir())
        except OSError:
            continue
        for d in dirs:
            mj, dn = d / "metrics.json", d / "data.npz"
            if not (mj.is_file() and dn.is_file()):
                continue
            try:
                m = json.loads(mj.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
            idx.append((d, _model_params(m.get("params")), m.get("mesh") or {}, dn.stat().st_mtime))
    if not idx:
        return None
    runs = [("патча без МП", kit["base"], ch["base"], True)] + [(it["key"], e["run"], it, False)
                                                               for e, it in zip(kit["items"], ch["items"])]
    found, missing = [], []
    for nm, r, src, is_base in runs:
        n0 = (r.m.get("mesh") or {}).get("nwl") or 0
        p0 = _model_params(r.params)
        best = None
        for d, p, ms, mt in idx:
            n1 = ms.get("nwl") or 0
            if d.resolve() == Path(r.dir).resolve() or not n1 or n1 >= n0 or not _same_params(p0, p):
                continue
            if best is None or n1 > best[1] or (n1 == best[1] and mt > best[2]):
                best = (d, n1, mt)
        if best:
            found.append((nm, r, src, is_base, best))
        elif not is_base:
            missing.append(nm)
    if not found:
        return None
    nmax = max(b[1] for *_, b in found)
    missing += [x[0] for x in found if x[4][1] != nmax and not x[3]]
    found = [x for x in found if x[4][1] == nmax]          # одна сетка сравнения для всех
    df = dK = dke = dg = dw = 0.0
    who, base_cmp = [], None
    for nm, r, src, is_base, (d, n1, _) in found:
        try:
            r1 = _load_run(d)
        except Exception:                            # noqa: BLE001  (чужая папка прогонов: любой сбой = нет пары)
            if not is_base:
                missing.append(nm)
            continue
        ref, f0, band = src["ref_freqs"], src["f0"], tuple(src["band"])
        c0 = D.run_chars(r, ref, f0, band, ch["window"])
        c1 = D.run_chars(r1, ref, f0, band, ch["window"])
        for sect, nmb in (("K", "band_1.4"), ("KE", "band_axis_0.7")):
            a, b = (c0.get(sect) or {}).get(nmb) or {}, (c1.get(sect) or {}).get(nmb) or {}
            if a.get("at_f0") and b.get("at_f0"):
                df = max(df, abs(seg_edges(a["at_f0"])[0] - seg_edges(b["at_f0"])[0]),
                         abs(seg_edges(a["at_f0"])[1] - seg_edges(b["at_f0"])[1]))
        for q in ref:
            a, b = c0["K"]["at"].get(fk(q)), c1["K"]["at"].get(fk(q))
            if None not in (a, b):
                dK = max(dK, abs(rdp(a, b, 2)))                    # по напечатанным K_стU
            for sect, nmv, acc in (("KE", "axis_at", "dke"), ("G", "GR_at", "dg")):
                a, b = D.at(c0, sect, nmv, q), D.at(c1, sect, nmv, q)
                if None not in (a, b):
                    if acc == "dke":                               # по напечатанным КЭ (два знака, как в паспорте):
                        dke = max(dke, abs(rdp(a, b, 2)))          # 0,68 и 0,64 это разница 0,04, а не 0,03
                    else:
                        dg = max(dg, abs(rdp(a, b, 2)))            # по напечатанным КУ (два знака)
        for p_ in ("0", "90"):
            a = ((c0["DN"]["hpbw_R"].get(fk(f0)) or {}).get(p_) or {}).get("w")
            b = ((c1["DN"]["hpbw_R"].get(fk(f0)) or {}).get(p_) or {}).get("w")
            if None not in (a, b):
                dw = max(dw, abs(a - b))
        if is_base:
            dks = [(abs(rdp(c0["K"]["at"][fk(q)], c1["K"]["at"][fk(q)], 2)), q) for q in ref]
            qk = max(dks)[1]
            base_cmp = dict(ref=ref, q=qk, K=(c1["K"]["at"][fk(qk)], c0["K"]["at"][fk(qk)]),
                            band=(c1["K"]["band_1.4"], c0["K"]["band_1.4"]),
                            KE=(c1["KE"]["axis_at"], c0["KE"]["axis_at"]), tag=d.name)
        who.append(nm)
    if not who:
        return None
    return dict(who=who, nwl=nmax, df=df, dK=dK, dke=dke, dg=dg, dw=dw, base=base_cmp, missing=missing,
                tags=[x[4][0].name for x in found])


def prepare_context(kit, ch, opt, work):
    items = list(zip(kit["items"], ch["items"]))
    P0 = D.ms_full({})
    f0 = ch["base"]["f0"]
    l0 = lam0(f0)
    X = dict(kit=kit, ch=ch, items=items, P0=P0, f0=f0,
             date=datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None))   # свойства DOCX в UTC
    X["fit_base"] = fit_modes(kit["base"], P0["hand"])
    if X["fit_base"] is None:
        raise RuntimeError("подгонка мод патча без МП не удалась (мало мониторов дальнего поля)")
    X["ffq_base"] = sorted(float(q) for q in kit["base"].ffq)
    X["fits"] = {it["key"]: fit_modes(e["run"], P0["hand"]) for e, it in items}
    X["boards"] = {it["key"]: item_boards(e, it, P0["hand"], l0) for e, it in items}
    X["far"] = far_table(ch, X)
    X["R_rec"] = X["far"]["R_rec"]
    X["mesh_nwl"] = {"грубая": D.PL.MESH_COARSE.get("nwl"), "мелкая": D.PL.MESH_FINE.get("nwl"),
                     "сверхмелкая": D.MESH_XF.get("nwl")}
    los = [ch["curves"][k]["f"][0] for k in ch["curves"]]
    his = [ch["curves"][k]["f"][-1] for k in ch["curves"]]
    X["meas_range"] = (math.floor(min(los) * 10 + 1e-6) / 10, math.ceil(max(his) * 10 - 1e-6) / 10)
    low = [(it, D.at(it["mp"], "KE", "axis_at", it["f0"])) for _, it in items]
    low = [(it, v) for it, v in low if v is not None and abs(v) < 0.4]
    X["lowke"] = min(low, key=lambda p: abs(p[1])) if low else None
    X["perr"] = pol_errors(X)
    X["gate"] = gate_info(X)
    X["offaxis"] = offaxis_ke([(kit["base"], f0)] + [(e["run"], it["f0"]) for e, it in items])
    X["hp_sum"] = {"без МП": dict(m=hp_sum(kit["base"], f0))}
    for e, it in items:
        X["hp_sum"][it["key"]] = dict(m=hp_sum(e["run"], it["f0"]), b=hp_sum(kit["base"], it["f0"]))
    X["mesh"] = mesh_unc(kit, ch)
    refs_all = sorted({float(q) for q in ch["base"]["ref_freqs"]} | {float(q) for _, it in items for q in it["ref_freqs"]})
    X["rho"] = {"без МП": rho_at(kit["base"], P0["hand"], refs_all)}
    for e, it in items:
        X["rho"][it["key"]] = rho_at(e["run"], P0["hand"], it["ref_freqs"])
    X["variants"] = patch_variants(opt["--sample"])
    X["dn_err"] = dn_errors(X)
    ex = []
    if X["lowke"]:
        ex.append((abs(X["lowke"][1]), "КЭ = %s (%s на %s ГГц)" % (fc(abs(X["lowke"][1]), 2), X["lowke"][0]["key"],
                                                                   fc(X["lowke"][0]["f0"], 2))))
        X["pol_ex_color"] = X["lowke"][0]["color"]
    else:
        X["pol_ex_color"] = BASEC
    X["pol_examples"] = ex
    meas = read_measured(opt["--sample"])
    if meas:
        meas["mc"] = meas_chars(meas, ch["base"], ch.get("patch_meas"))
    X["meas"] = meas
    X["photo_top"] = None
    if meas and meas.get("photo"):
        try:
            X["photo_top"] = photo_top(meas["photo"])
        except (OSError, ValueError, np.linalg.LinAlgError):
            X["photo_top"] = None
    # разнесённый вид: МП с наибольшим числом плат (видны все ярусы), из них лучше та, у которой на каждом ярусе одна
    # втулка (без составных втулок)
    def one_piece(it):
        return all(len(t.get("pieces") or []) + (1 if t.get("cut") else 0) <= 1
                   for t in (it["mount"].get("tiers") or []))
    nbm = max(len(X["boards"][it["key"]]) for _, it in items)
    most = [(e, it) for e, it in items if len(X["boards"][it["key"]]) == nbm]
    X["mock_item"] = next(((e, it) for e, it in most if one_piece(it)), None) or most[0]
    figs = {}
    figs["patch"] = fig_patch_modes(work / "01_патч_моды.png", X)
    figs["pol"] = fig_polarization(work / "02_поляризация.png", X)
    X["lay_panels"], X["lay_letters"] = layout_panels(X)
    figs["lay"] = fig_layouts(work / "03_раскладка.png", X)
    figs["mock"] = fig_mockup(work / "04_макет.png", X)
    figs["mock_photo"] = bool(meas and meas.get("photo"))
    figs["mock_top"] = X["photo_top"] is not None
    figs["setup"] = fig_setup(work / "05_установка.png", X)
    if meas:
        figs["meas"] = fig_measured(work / "06_измерение_образца.png", X)
    figs["exp"] = fig_expected(work / "07_ожидаемые_характеристики.png", X)
    figs["dn"] = fig_dn(work / "08_ДН.png", X)
    X["figs"] = figs
    return X


def main(argv):
    pos, opt = parse(argv)
    if len(pos) < 2:
        print(__doc__)
        return 2
    kit_path, out_dir = Path(pos[0]), Path(pos[1])
    log = ["pkg_lab: набор %s" % kit_path]
    try:
        kit, ch, src = D.prepare(str(kit_path), opt["--chars"])
    except Exception as ex:                      # noqa: BLE001
        print("ОШИБКА: %s: %s" % (type(ex).__name__, ex))
        D.write_log(opt["--log"], log + ["ОШИБКА %s: %s" % (type(ex).__name__, ex)])
        return 2
    log.append("характеристики: %s" % src)
    # все платы модели (основная, нижняя low, третья top2) должны быть описаны в характеристиках pkg_mpdata
    bad = []
    for e, it in zip(kit["items"], ch["items"]):
        nm_, nl_, nb_ = model_boards(e["board"]["P"]), len(e["board"].get("layers") or [1]), len(it.get("boards") or [1])
        if not (nm_ == nl_ == nb_):
            bad.append("%s (в модели плат %d, в описании плат %d, в характеристиках %d)" % (it["key"], nm_, nl_, nb_))
    if bad:
        msg = "не все платы модели описаны в характеристиках набора (pkg_mpdata): %s" % "; ".join(bad)
        print("ОШИБКА: " + msg)
        D.write_log(opt["--log"], log + ["ОШИБКА " + msg])
        return 2
    for x in ch["errors"]:
        print("ОШИБКА СБОРКИ %s" % x)
    if ch["errors"] and not opt["--draft"]:
        print("методические указания не записаны: ошибки сборки набора (для просмотра ключ --draft)")
        D.write_log(opt["--log"], log + ["не записано: ошибки сборки"] + D.service_lines(kit, ch))
        return 2
    if opt["--chars"] and not src.startswith("файл"):
        D.write_chars(ch, opt["--chars"])
        log.append("записан %s" % opt["--chars"])
    tmp = None
    if opt["--work"]:
        work = Path(opt["--work"])
        work.mkdir(parents=True, exist_ok=True)
    else:
        tmp = tempfile.mkdtemp(prefix="pkg_lab_")
        work = Path(tmp)
    code = 0
    try:
        X = prepare_context(kit, ch, opt, work)
        try:                                         # сведения титула из описания набора (необязательный раздел lab)
            X["lab_meta"] = dict(json.loads(kit_path.read_text(encoding="utf-8")).get("lab") or {})
        except (OSError, ValueError, AttributeError):
            X["lab_meta"] = {}
        if not X["lab_meta"].get("compiler"):
            log.append("титул: составитель не задан (раздел lab описания набора: compiler, faculty, department, udc)")
        log.append("платы МП: %s; разнесённый вид с %s" % (", ".join(
            "%s %d (%s)" % (it["key"], len(X["boards"][it["key"]]), ", ".join(
                "%s %s мм" % (bc["name"] or "плата", fg(round(bc["gm"], 2))) for bc in X["boards"][it["key"]]))
            for _, it in X["items"]), X["mock_item"][1]["key"]))
        fb = X["fit_base"]
        log.append("моды без МП: fu %.4f Qu %.2f fv %.4f Qv %.2f C %.3f невязка %.4f" % (
            fb["fu"], fb["Qu"], fb["fv"], fb["Qv"], fb["C"], fb["resid"]))
        for k, f in X["fits"].items():
            log.append("моды %s: %s" % (k, "нет" if not f else "fu %.4f Qu %.2f fv %.4f Qv %.2f невязка %.4f" % (
                f["fu"], f["Qu"], f["fv"], f["Qv"], f["resid"])))
        mu = X.get("mesh")
        log.append("сетка: %s" % ("пар нет" if not mu else "%s на %s ячеек/λ, прогоны %s, без пары %s" % (
            ", ".join(mu["who"]), mu["nwl"], ", ".join(mu.get("tags") or []), ", ".join(mu.get("missing") or []) or "-")))
        gw = X["gate"]
        log.append("окно стробирования: τ %.2f / %.2f нс, не короче %.2f нс, %d-%d нс; пол %.2f нс, стены дальше %.2f м; "
                   "несоосность %s" % (gw["tau"][0], gw["tau"][1], gw["tmin"], gw["lo"], gw["hi"], gw["floor"],
                                      gw["wall"], {k: round(v, 4) for k, v in (X.get("offaxis") or {}).items()}))
        if not X["meas"]:
            print("замечание: нет данных изготовленного образца (%s)" % (opt["--sample"] or SAMPLE_DEF))
            log.append("нет данных образца")
            code = 1
        else:
            log.append("образец: %s" % X["meas"]["dir"])
        B1 = build_doc(X, plan=None)
        plan = dict(figs=B1.figs, tabs=B1.tabs, eqs=B1.eqs, cites=B1.cites, defer={}, scale={})
        out_dir.mkdir(parents=True, exist_ok=True)
        docx_p = out_dir / OUT_DOCX
        pdf_p = docx_p.with_suffix(".pdf")
        pages, B2 = None, None
        wst = {}
        for it_no in range(FIT_ITER if not opt["--no-pdf"] else 1):
            B2 = build_doc(X, plan=plan)
            B2.doc.save(str(docx_p))
            if opt["--no-pdf"]:
                break
            try:
                wst.clear()
                pages = to_pdf(docx_p.resolve(), pdf_p.resolve(), wst)
            except Exception as ex:              # noqa: BLE001
                print("ОШИБКА PDF: %s: %s" % (type(ex).__name__, ex))
                log.append("ОШИБКА PDF %s: %s" % (type(ex).__name__, ex))
                pages = None
                code = 2
                break
            fixes = find_voids(pdf_p, plan)
            if not fixes or it_no == FIT_ITER - 1:
                for fx in fixes:
                    log.append("осталась пустота на стр. %d (%d пт) перед %s %d" % (
                        fx["page"], fx["free"], "таблицей" if fx.get("kind") == "t" else "рисунком", fx["num"]))
                break
            if not apply_void_fixes(fixes, plan, B2.elems, log):
                break
        # короткий хвост приложения на последней странице: кегль ответов уменьшается шагами, пока хвост не уйдёт; если
        # и наименьший кегль страницу не убирает, возвращается обычный
        if pages is not None and code != 2 and not opt["--no-pdf"]:
            p_first = pages
            while tail_short(pdf_p) and plan.get("ans_size", ANS_SIZE[0]) > ANS_SIZE[1] + 1e-9:
                plan["ans_size"] = plan.get("ans_size", ANS_SIZE[0]) - ANS_SIZE[2]
                B2 = build_doc(X, plan=plan)
                B2.doc.save(str(docx_p))
                wst.clear()
                pages = to_pdf(docx_p.resolve(), pdf_p.resolve(), wst)
                if pages < p_first:
                    log.append("короткий хвост приложения: кегль ответов %s, страниц %d вместо %d" % (
                        fc(plan["ans_size"], 1), pages, p_first))
                    break
            else:
                if plan.get("ans_size") and pages >= p_first:
                    plan.pop("ans_size")
                    B2 = build_doc(X, plan=plan)
                    B2.doc.save(str(docx_p))
                    wst.clear()
                    pages = to_pdf(docx_p.resolve(), pdf_p.resolve(), wst)
        if pages is not None and wst:                # статистика Word последней выгрузки в свойства DOCX
            patch_docx_app(docx_p, wst)
            log.append("app.xml: страниц %s, слов %s, знаков %s, Word %s" % (
                wst.get("Pages"), wst.get("Words"), wst.get("CharactersWithSpaces"), wst.get("AppVersion")))
        errs, notes = text_checks(B2, X)
        print("ok: %s" % docx_p)
        log.append("записан %s" % docx_p)
        for x in errs:
            print("ОШИБКА проверки текста: %s" % x)
        for x in B2.warn:
            print("замечание: %s" % x)
        for x in notes:
            print("  %s" % x)
        log += ["проверка: " + x for x in errs] + ["замечание: " + x for x in B2.warn] + notes
        if errs:
            code = 2
        if B2.warn:
            code = max(code, 1)
        if pages is not None:
            print("ok: %s (%s стр.)" % (pdf_p, pages))
            log.append("PDF %s, страниц %s" % (pdf_p, pages))
            if not (PAGES_OK[0] <= pages <= PAGES_OK[1]):
                print("замечание: страниц %s вне %d-%d" % (pages, PAGES_OK[0], PAGES_OK[1]))
                code = max(code, 1)
            if opt["--pages"]:
                pp = pdf_pages_png(pdf_p, work)
                print("страницы PNG: %d в %s" % (len(pp), work))
        for ln in log:
            if ln.startswith(("пустота", "осталась")):
                print("  " + ln)
        if ch["errors"]:
            code = 2
    finally:
        if tmp:
            shutil.rmtree(tmp, ignore_errors=True)
    D.write_log(opt["--log"], log + D.service_lines(kit, ch))
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv))

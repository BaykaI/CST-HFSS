# -*- coding: utf-8 -*-
"""Стенд быстрой смены образца 16x8 (12-17,5 ГГц) под покупные КВП - упрощённая версия с понятными
именами деталей. Каждое тело в CST и в STEP называется по-русски с номером позиции.

Позиции (номер = порядок в спецификации и в просмотрщике):
 01 Основание (с опорами эксцентрика)      08 Втулки скольжения (2)
 02 Порт 1 неподвижный (к КВП1)            09 Направляющие Ø12 (2) - они же силовые тяги
 03 Штифт круглый Ø4                        10 Пружины (2) - прижим 2x200 Н
 04 Штифт срезанный Ø4                      11 Задняя плита - упор пружин
 05 Вставка-держатель 15 мм                 12 Эксцентрик с рукояткой - отвод порта 2
 06 Образец                                 13 КВП1, 14 КВП2 (покупные, условно)
 07 Порт 2 подвижный (к КВП2)               15 Винты М4x12 (8) - крепят КВП к портам

Оси: z - ось канала (вставка z 0..Li), x вдоль широкой стенки a, y вверх (вдоль b). мм.
python stand2.py -> mech\\stand2\\Стенд_16x8.stp (+ детали отдельно), names.txt
"""
import re
import shutil
import sys
from pathlib import Path

import cst.interface as ci

sys.path.insert(0, r"C:\WORK\diel\cst")
from mech import brick, cyl, octagon  # noqa: E402

OUT = Path(r"C:\WORK\diel\cst\mech\stand2")
OUT.mkdir(parents=True, exist_ok=True)

PAR = [
    ("a", 16.0, "канал: широкая стенка"), ("b", 8.0, "канал: узкая стенка"),
    ("W", 35.0, "контур вставок и бобышек портов (как фланец 16x8)"), ("ch", 2.5, "фаска углов"),
    ("Li", 15.0, "длина держателя"), ("Ll2", 21.7, "длина Line2 (LRL)"),
    ("px", 13.0, "штифты порта 1: x = -px круглый, +px срезанный"), ("pd", 4.0, "штифт Ø"),
    ("pp", 2.5, "вылет штифта"), ("ph", 4.05, "отв. под штифт во вставке"),
    ("lw", 1.5, "контактный поясок вокруг канала"), ("relief", 0.03, "занижение торца вне пояска"),
    ("pad", 7.0, "опора вокруг отв. под штифт"),
    ("fx", 12.5, "ГОСТ 13317-89 16x8: полушаг отв. вдоль a"), ("fy", 13.0, "полушаг вдоль b"),
    ("Lb", 8.0, "бобышка порта"), ("Tp", 12.0, "толщина плиты порта"), ("PW", 50.0, "полуширина плит"),
    ("yb", -37.0, "верх основания"), ("yt", 25.0, "верх плит"),
    ("rx", 36.0, "направляющие: x = +-rx, y = 0"), ("rd", 12.0, "направляющие Ø"),
    ("Lr", 80.0, "задняя плита от торца порта 2"),
    ("kft", 4.5, "КВП: фланец"), ("kbl", 42.0, "КВП: длина корпуса (условно)"),
    ("cz", 18.5, "ось эксцентрика z"), ("cy", -32.0, "ось эксцентрика y"), ("cR", 9.0, "кулачок R"), ("ce", 5.5, "эксцентриситет"),
]

ALSI = "AlSi10Mg"
NAMES = []          # (компонент:тело) в порядке создания -> имена в STEP


def materials(H):
    for nm, col, sig in ((ALSI, "0.75, 0.77, 0.8", "2e7"), ("Сталь", "0.45, 0.45, 0.5", "1.4e6"),
                         ("Латунь", "0.85, 0.7, 0.35", "1.5e7"), ("Д16Т", "0.66, 0.68, 0.72", "1.9e7")):
        r, g, b_ = col.split(", ")
        H("material " + nm, 'With Material\n.Reset\n.Name "%s"\n.Folder ""\n.Type "Lossy metal"\n'
                            '.Mu "1"\n.Sigma "%s"\n.Colour "%s", "%s", "%s"\n.Create\nEnd With' % (nm, sig, r, g, b_))
    for nm, eps, col in (("Полиацеталь", "3.0", "0.25, 0.25, 0.28"), ("PLA", "2.7", "0.95, 0.55, 0.15")):
        r, g, b_ = col.split(", ")
        H("material " + nm, 'With Material\n.Reset\n.Name "%s"\n.Folder ""\n.Type "Normal"\n.Epsilon "%s"\n'
                            '.Mu "1"\n.Colour "%s", "%s", "%s"\n.Create\nEnd With' % (nm, eps, r, g, b_))


def cut(target, tool_code, tool):
    return tool_code + '\nSolid.Subtract "%s", "Cut:%s"' % (target, tool)


def add(target, part):
    return '\nSolid.Add "%s", "%s"' % (target, part)


def reg(full):
    NAMES.append(full)
    return full


# ------------------------------------------------------------------ 05 вставка
def insert(H, comp, name, L, channel=True):
    T = reg("%s:%s" % (comp, name))
    H(name + " тело", octagon(name, comp, ALSI, 0, 0, "0", L))
    if channel:
        H(name + " канал", cut(T, brick("ch_" + name, "Cut", "Vacuum", ("-a/2", "a/2"), ("-b/2", "b/2"), ("0", L)),
                               "ch_" + name))
    for i, sx in enumerate(("-px", "px"), 1):
        H("%s отв %d" % (name, i), cut(T, cyl("ph%d_%s" % (i, name), "Cut", "Vacuum", "z", "ph/2", ("0", L), sx, "0"),
                                       "ph%d_%s" % (i, name)))
    for e, (za, zb) in enumerate((("0", "relief"), ("%s-relief" % L, L)), 1):
        t = "rel%d_%s" % (e, name)
        code = [brick(t, "Cut", "Vacuum", ("-W/2", "W/2"), ("-W/2", "W/2"), (za, zb)),
                brick(t + "r", "Cut", "Vacuum", ("-a/2-lw", "a/2+lw"), ("-b/2-lw", "b/2+lw"), (za, zb)),
                'Solid.Subtract "Cut:%s", "Cut:%sr"' % (t, t)]
        for i, sx in enumerate(("-px", "px"), 1):
            code += [cyl("%sp%d" % (t, i), "Cut", "Vacuum", "z", "pad/2", (za, zb), sx, "0"),
                     'Solid.Subtract "Cut:%s", "Cut:%sp%d"' % (t, t, i)]
        code.append('Solid.Subtract "%s", "Cut:%s"' % (T, t))
        H("%s поясок %d" % (name, e), "\n".join(code))
    H(name + " ручка", brick("tab_" + name, comp, ALSI, ("-6", "6"), ("W/2-0.5", "W/2+11"),
                             ("%s/2-4" % L, "%s/2+4" % L)) + add(T, "%s:tab_%s" % (comp, name)) + "\n" +
      cut(T, cyl("tabh_" + name, "Cut", "Vacuum", "z", "2.5", ("%s/2-5" % L, "%s/2+5" % L), "0", "W/2+6"), "tabh_" + name))


# ------------------------------------------------------------------ порты
def port(H, comp, name, face, sign, pins):
    T = reg("%s:%s" % (comp, name))
    if sign < 0:
        zb, zp, y0 = ("(%s)-Lb" % face, face), ("(%s)-Lb-Tp" % face, "(%s)-Lb" % face), "yb"
    else:
        zb, zp, y0 = (face, "(%s)+Lb" % face), ("(%s)+Lb" % face, "(%s)+Lb+Tp" % face), "yb+5"
    H(name + " бобышка", octagon(name, comp, ALSI, 0, 0, zb[0], "Lb"))
    H(name + " плита", brick("pl_" + name, comp, ALSI, ("-PW", "PW"), (y0, "yt"), zp) + add(T, "%s:pl_%s" % (comp, name)))
    zall = (zp[0], zb[1]) if sign < 0 else (zb[0], zp[1])
    H(name + " канал", cut(T, brick("ch_" + name, "Cut", "Vacuum", ("-a/2", "a/2"), ("-b/2", "b/2"), zall), "ch_" + name))
    zt = (zp[0], "(%s)+8" % zp[0]) if sign < 0 else ("(%s)-8" % zp[1], zp[1])
    k = 0
    for sx in ("fx", "-fx"):
        for sy in ("fy", "-fy"):
            k += 1
            H("%s резьба М4 %d" % (name, k), cut(T, cyl("t%d_%s" % (k, name), "Cut", "Vacuum", "z", "1.65", zt, sx, sy),
                                                 "t%d_%s" % (k, name)))
    for i, sx in enumerate(("-rx", "rx"), 1):
        # порт 1: резьба М10 под конец направляющей (глубина 10); порт 2: отверстие Ø16 под втулку
        zr = ("(%s)-10" % zp[1], zp[1]) if sign < 0 else zp
        H("%s отв направляющей %d" % (name, i), cut(T, cyl("rh%d_%s" % (i, name), "Cut", "Vacuum", "z",
                                                           "4.25" if sign < 0 else "8", zr, sx, "0"), "rh%d_%s" % (i, name)))
    if pins:
        for i, sx in enumerate(("-px", "px"), 1):
            H("%s гнездо штифта %d" % (name, i), cut(T, cyl("ps%d_%s" % (i, name), "Cut", "Vacuum", "z", "pd/2",
                                                            ("(%s)-6" % face, face), sx, "0"), "ps%d_%s" % (i, name)))
    else:
        for i, sx in enumerate(("-px", "px"), 1):
            H("%s свободное отв %d" % (name, i), cut(T, cyl("fh%d_%s" % (i, name), "Cut", "Vacuum", "z", "2.5",
                                                            (face, "(%s)+6" % face), sx, "0"), "fh%d_%s" % (i, name)))
        H(name + " зуб", brick("tooth_" + name, comp, ALSI, ("-6", "6"), ("yb+1", "yb+5"),
                                ("(%s)+Lb" % face, "(%s)+Lb+6" % face)) + add(T, "%s:tooth_%s" % (comp, name)))


def pins(H):
    H("штифт круглый", cyl("Штифт_круглый_Ø4", "03_Штифт_круглый", "Сталь", "z", "pd/2", ("-6", "pp"), "-px", "0"))
    reg("03_Штифт_круглый:Штифт_круглый_Ø4")
    T = reg("04_Штифт_срезанный:Штифт_срезанный_Ø4")
    H("штифт срезанный", cyl("Штифт_срезанный_Ø4", "04_Штифт_срезанный", "Сталь", "z", "pd/2", ("-6", "pp"), "px", "0") +
      "\n" + brick("df1", "Cut", "Vacuum", ("px+0.7", "px+3"), ("-3", "3"), ("-7", "3")) +
      "\n" + brick("df2", "Cut", "Vacuum", ("px-3", "px-0.7"), ("-3", "3"), ("-7", "3")) +
      '\nSolid.Subtract "%s", "Cut:df1"\nSolid.Subtract "%s", "Cut:df2"' % (T, T))


# ------------------------------------------------------------------ КВП (покупной, условно)
def kvp(H, comp, name, face, sign):
    T = reg("%s:%s" % (comp, name))
    s = sign
    f0, f1 = (face, "(%s)+kft" % face) if s > 0 else ("(%s)-kft" % face, face)
    b0, b1 = (f1, "(%s)+kbl" % f1) if s > 0 else ("(%s)-kbl" % f0, f0)
    H(name + " фланец", octagon(name, comp, "Латунь", 0, 0, f0, "kft"))
    H(name + " корпус", brick("b_" + name, comp, "Латунь", ("-12", "12"), ("-8", "8"), (b0, b1)) + add(T, "%s:b_%s" % (comp, name)))
    H(name + " канал", cut(T, brick("ch_" + name, "Cut", "Vacuum", ("-a/2", "a/2"), ("-b/2", "b/2"),
                                    (f0, "(%s)-3" % b1) if s > 0 else ("(%s)+3" % b0, f1)), "ch_" + name))
    gz = (face, "(%s)+1.3" % face) if s > 0 else ("(%s)-1.3" % face, face)
    H(name + " канавка", cut(T, cyl("gr_" + name, "Cut", "Vacuum", "z", "15", gz, "0", "0", ri="12"), "gr_" + name))
    k = 0
    for sx in ("fx", "-fx"):
        for sy in ("fy", "-fy"):
            k += 1
            H("%s отв %d" % (name, k), cut(T, cyl("h%d_%s" % (k, name), "Cut", "Vacuum", "z", "2.25", (f0, f1), sx, sy),
                                           "h%d_%s" % (k, name)))
            # 15 винт М4x12 ISO 4762: головка за фланцем КВП, резьба в плите порта
            hz = (f1, "(%s)+4" % f1) if s > 0 else ("(%s)-4" % f0, f0)
            sz = ("(%s)-8" % f0, f1) if s > 0 else (f0, "(%s)+8" % f1)
            nm = "Винт_М4x12_%s_%d" % (name[-1], k)
            H("винт %s %d" % (name, k), cyl(nm, "15_Винты_М4", "Сталь", "z", "1.95", sz, sx, sy) + "\n" +
              cyl(nm + "h", "15_Винты_М4", "Сталь", "z", "3.5", hz, sx, sy) + add("15_Винты_М4:" + nm, "15_Винты_М4:%sh" % nm))
            reg("15_Винты_М4:" + nm)
    # коаксиальный разъём (тип N) на широкой стенке: шестигранник + резьбовая часть
    zc = "(%s)+(%d)*30" % (face, s)
    H(name + " разъём", cyl("nh_" + name, comp, "Латунь", "y", "9", ("8", "13"), "0", zc) + "\n" +
      cyl("nt_" + name, comp, "Латунь", "y", "7.9", ("13", "24"), "0", zc) +
      add(T, "%s:nh_%s" % (comp, name)) + add(T, "%s:nt_%s" % (comp, name)))


# ------------------------------------------------------------------ рама
def frame(H):
    T = reg("01_Основание:Основание")
    H("основание", brick("Основание", "01_Основание", "Д16Т", ("-55", "55"), ("yb-12", "yb"), ("-60", "Li+Lb+Tp+Lr+12")))
    H("основание паз", cut(T, brick("slot", "Cut", "Vacuum", ("-7", "7"), ("yb-12", "yb"), ("cz-16", "cz+16")), "slot"))
    for i, (x0, x1) in enumerate((("-46", "-38"), ("38", "46")), 1):
        H("опора эксцентрика %d" % i, brick("br%d" % i, "01_Основание", "Д16Т", (x0, x1), ("yb", "cy+8"), ("cz-6", "cz+4")) +
          add(T, "01_Основание:br%d" % i) + "\n" +
          cut(T, cyl("brh%d" % i, "Cut", "Vacuum", "x", "4", (x0, x1), "cy", "cz"), "brh%d" % i))
    for i, sx in enumerate(("-rx", "rx"), 1):
        nm = "Втулка_%d" % i
        H("втулка %d" % i, cyl(nm, "08_Втулки", "Полиацеталь", "z", "8", ("Li+Lb", "Li+Lb+Tp"), sx, "0", ri="6.1"))
        reg("08_Втулки:" + nm)
        nm = "Направляющая_Ø12_%d" % i
        H("направляющая %d" % i, cyl(nm, "09_Направляющие", "Сталь", "z", "rd/2", ("-Lb", "Li+Lb+Tp+Lr+6"), sx, "0") +
          "\n" + cyl(nm + "t", "09_Направляющие", "Сталь", "z", "4.25", ("-Lb-10", "-Lb"), sx, "0") +
          add("09_Направляющие:" + nm, "09_Направляющие:%st" % nm))
        reg("09_Направляющие:" + nm)
        # пружина: витки-торы с шагом 2,9 (проволока Ø3) от траверсы до задней плиты
        nm = "Пружина_%d" % i
        code = []
        n = 25
        for j in range(n):
            code.append('With Torus\n.Reset\n.Name "%s_%d"\n.Component "10_Пружины"\n.Material "Сталь"\n'
                        '.OuterRadius "11"\n.InnerRadius "8"\n.Axis "z"\n.Xcenter "%s"\n.Ycenter "0"\n'
                        '.Zcenter "Li+Lb+Tp+1.5+%d*(Lr-12-3)/%d"\n.Segments "0"\n.Create\nEnd With'
                        % (nm, j, sx, j, n - 1))
        for j in range(1, n):
            code.append('Solid.Add "10_Пружины:%s_0", "10_Пружины:%s_%d"' % (nm, nm, j))
        code.append('Solid.Rename "10_Пружины:%s_0", "%s"' % (nm, nm))
        H("пружина %d" % i, "\n".join(code))
        reg("10_Пружины:" + nm)
    T = reg("11_Задняя_плита:Задняя_плита")
    H("задняя плита", brick("Задняя_плита", "11_Задняя_плита", ALSI, ("-PW", "PW"), ("-20", "20"),
                            ("Li+Lb+Tp+Lr-12", "Li+Lb+Tp+Lr")) + "\n" +
      cut(T, brick("rop", "Cut", "Vacuum", ("-20", "20"), ("-14", "14"), ("Li+Lb+Tp+Lr-12", "Li+Lb+Tp+Lr")), "rop"))
    for i, sx in enumerate(("-rx", "rx"), 1):
        H("задняя плита отв %d" % i, cut(T, cyl("rph%d" % i, "Cut", "Vacuum", "z", "rd/2", ("Li+Lb+Tp+Lr-12", "Li+Lb+Tp+Lr"),
                                                sx, "0"), "rph%d" % i))
        # стопорный винт М5 сверху - фиксирует плиту на направляющей
        H("задняя плита стопор %d" % i, cut(T, cyl("rps%d" % i, "Cut", "Vacuum", "y", "2.1", ("6", "20"), sx,
                                                   "Li+Lb+Tp+Lr-6"), "rps%d" % i))
    T = reg("12_Эксцентрик:Эксцентрик_с_рукояткой")
    H("эксцентрик", cyl("Эксцентрик_с_рукояткой", "12_Эксцентрик", "Сталь", "x", "4", ("-46", "62"), "cy", "cz") + "\n" +
      cyl("cd", "12_Эксцентрик", "Сталь", "x", "cR", ("-4", "4"), "cy", "cz-ce") + add(T, "12_Эксцентрик:cd") + "\n" +
      brick("cl", "12_Эксцентрик", "Сталь", ("58", "62"), ("cy", "cy+40"), ("cz-3", "cz+3")) + add(T, "12_Эксцентрик:cl") +
      "\n" + cyl("ck", "12_Эксцентрик", "Полиацеталь", "x", "6", ("56", "72"), "cy+40", "cz") + add(T, "12_Эксцентрик:ck"))


def sample(H):
    H("образец", brick("Образец_15.95x8x14.97", "06_Образец", "PLA", ("-a/2+0.025", "a/2-0.025"), ("-b/2", "b/2"),
                       ("0", "Li-0.03")))
    reg("06_Образец:Образец_15.95x8x14.97")


def build_all(H):
    frame(H)
    port(H, "02_Порт1_неподвижный", "Порт1_неподвижный", "0", -1, pins=True)
    pins(H)
    insert(H, "05_Вставка_держатель_15", "Вставка_держатель_15мм", "Li")
    sample(H)
    port(H, "07_Порт2_подвижный", "Порт2_подвижный", "Li", +1, pins=False)
    kvp(H, "13_КВП1_покупной", "КВП1", "-Lb-Tp", -1)
    kvp(H, "14_КВП2_покупной", "КВП2", "Li+Lb+Tp", +1)


PARTS = {
    "Вставка_держатель_15мм": lambda H: insert(H, "05_Вставка_держатель_15", "Вставка_держатель_15мм", "Li"),
    "Вставка_Line2_21.7мм": lambda H: insert(H, "Вставка_Line2", "Вставка_Line2_21.7мм", "Ll2"),
    "Вставка_Reflect_15мм": lambda H: insert(H, "Вставка_Reflect", "Вставка_Reflect_15мм", "Li", channel=False),
    "Порт1_неподвижный": lambda H: port(H, "02_Порт1_неподвижный", "Порт1_неподвижный", "0", -1, pins=True),
    "Порт2_подвижный": lambda H: port(H, "07_Порт2_подвижный", "Порт2_подвижный", "Li", +1, pins=False),
    "Задняя_плита": lambda H: frame_rear_only(H),
    "Основание": lambda H: base_only(H),
}


def base_only(H):
    T = reg("01_Основание:Основание")
    H("основание", brick("Основание", "01_Основание", "Д16Т", ("-55", "55"), ("yb-12", "yb"), ("-60", "Li+Lb+Tp+Lr+12")))
    H("основание паз", cut(T, brick("slot", "Cut", "Vacuum", ("-7", "7"), ("yb-12", "yb"), ("cz-16", "cz+16")), "slot"))
    for i, (x0, x1) in enumerate((("-46", "-38"), ("38", "46")), 1):
        H("опора %d" % i, brick("br%d" % i, "01_Основание", "Д16Т", (x0, x1), ("yb", "cy+8"), ("cz-6", "cz+4")) +
          add(T, "01_Основание:br%d" % i) + "\n" +
          cut(T, cyl("brh%d" % i, "Cut", "Vacuum", "x", "4", (x0, x1), "cy", "cz"), "brh%d" % i))


def frame_rear_only(H):
    T = reg("11_Задняя_плита:Задняя_плита")
    H("задняя плита", brick("Задняя_плита", "11_Задняя_плита", ALSI, ("-PW", "PW"), ("-20", "20"),
                            ("Li+Lb+Tp+Lr-12", "Li+Lb+Tp+Lr")) + "\n" +
      cut(T, brick("rop", "Cut", "Vacuum", ("-20", "20"), ("-14", "14"), ("Li+Lb+Tp+Lr-12", "Li+Lb+Tp+Lr")), "rop"))
    for i, sx in enumerate(("-rx", "rx"), 1):
        H("отв %d" % i, cut(T, cyl("rph%d" % i, "Cut", "Vacuum", "z", "rd/2", ("Li+Lb+Tp+Lr-12", "Li+Lb+Tp+Lr"), sx, "0"),
                            "rph%d" % i))
        H("стопор %d" % i, cut(T, cyl("rps%d" % i, "Cut", "Vacuum", "y", "2.1", ("6", "20"), sx, "Li+Lb+Tp+Lr-6"), "rps%d" % i))


def step_names(path, names):
    """CST пишет тела в STEP как '1', '2', ... - вписываем русские имена (ISO 10303-21, \\X2\\ UTF-16)."""
    def enc(s):
        out, buf = [], []
        for ch in s:
            if ord(ch) < 128 and ch != "'":
                if buf:
                    out.append("\\X2\\" + "".join("%04X" % ord(c) for c in buf) + "\\X0\\")
                    buf = []
                out.append(ch)
            else:
                buf.append(ch)
        if buf:
            out.append("\\X2\\" + "".join("%04X" % ord(c) for c in buf) + "\\X0\\")
        return "".join(out)
    txt = path.read_text(encoding="latin-1")
    cnt = [0]

    def rep(m):
        i = int(m.group(2)) - 1
        cnt[0] += 1
        return "%s('%s'" % (m.group(1), enc(names[i].split(":")[1]) if 0 <= i < len(names) else m.group(2))
    txt = re.sub(r"(MANIFOLD_SOLID_BREP|SHAPE_REPRESENTATION)\('(\d+)'", rep, txt)
    path.write_text(txt, encoding="latin-1")
    return cnt[0]


def make(de, cst_path, step, fn):
    for p in (cst_path, cst_path.with_suffix("")):
        if p.is_dir():
            shutil.rmtree(p, ignore_errors=True)
        elif p.exists():
            p.unlink()
    NAMES.clear()
    prj = de.new_mws()
    prj.save(str(cst_path), allow_overwrite=True)
    V = lambda c, t=1800: prj.schematic.execute_vba_code("Sub Main()\n" + c + "\nEnd Sub\n", timeout=t)
    V("\n".join('  StoreParameter "%s", "%s"' % (n, v) for n, v, _ in PAR))
    H = prj.model3d.add_to_history
    H("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
    materials(H)
    fn(H)
    lst = OUT / (step.stem + "_тела.txt")
    V('  RebuildOnParametricChange False, False\n  Dim h As Integer, i As Integer\n  h = FreeFile\n'
      '  Open "%s" For Output As #h\n  For i = 0 To Solid.GetNumberOfShapes - 1\n'
      '    Print #h, Solid.GetNameOfShapeFromIndex(i) & "|" & Solid.GetVolume(Solid.GetNameOfShapeFromIndex(i))\n'
      '  Next i\n  Close #h' % lst)
    if step.exists():
        step.unlink()
    V('  With STEP\n    .Reset\n    .FileName "%s"\n    .WriteAll\n  End With' % step)
    prj.save()
    prj.close()
    order = [l.split("|")[0] for l in lst.read_text(encoding="cp1251").splitlines() if l.strip()]
    n = step_names(step, order)
    return order, n


def main():
    de = ci.DesignEnvironment()
    de.set_quiet_mode(True)
    try:
        order, n = make(de, OUT / "stand2_asm.cst", OUT / "Стенд_16x8_сборка.stp", build_all)
        print("сборка: тел %d, имён вписано %d" % (len(order), n))
        for nm, fn in PARTS.items():
            o, n = make(de, OUT / ("p_%s.cst" % (list(PARTS).index(nm) + 1)), OUT / (nm + ".stp"), fn)
            print("%s: тел %d" % (nm, len(o)))
    finally:
        de.close()


if __name__ == "__main__":
    main()

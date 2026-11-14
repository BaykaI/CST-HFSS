# -*- coding: utf-8 -*-
"""Стенд v5 = v4 + доработки по CST (05.10.2026) и двум разборам (метрология, механика/технология).

Главное:
* Пластина базируется кинематически: левый вал - призма 90° (вершина +8,485 над осью вала = 0,7071·Ø12),
  правый вал - плоский паз 12,6 с опорой на верхнюю образующую (+6,000). По x смещение канала <= 0,025 мм
  (CST: при 0,05 мм в образце запирается TE20 у 14,4 ГГц, пик tgδ +0,29·10⁻³). Призма и паз режутся ЭЭО в одной
  установке с каналом. Низ пластины -15 (запас до кулачка при перебеге). Отверстия под палец нет.
* Порт 2: бронзовые втулки с буртами, левая Ø12 F7 круглая, правая овальная (F7 по y, 12,4 по x); отверстия втулок
  режутся ЭЭО после запрессовки вместе с каналом. Смещение на стыке 2 <= 0,04 мм.
* Порт 1: сквозное Ø10 H7, валы - поясок Ø10 k6 x 11,5 + гайка М8 сзади.
* Пружины d 2,8 / D 18,2 (наружн. 21), 17 витков, 200 Н на 66 мм (жёсткость ~6,7 Н/мм).
* Кулачок: опоры вала рядом с кулачком (пролёт <= 30), муфта к мотору, датчики положения (флажок + 2 датчика Холла),
  зуб порта 2 до y = -40 со стальной вставкой, паз основания до z = 41.
* Основание: 2 штифта Ø5 под порт 1; задняя стойка без перестановки, отверстия под валы Ø12,5.
python stand5.py -> mech\\stand5\\Стенд_16x8_v5.stp (+ тела.txt)
"""
import sys
from pathlib import Path

import cst.interface as ci

sys.path.insert(0, r"C:\WORK\diel\cst")
import stand2 as s2  # noqa: E402
import stand4 as s4  # noqa: E402
from mech import brick, cyl, octagon  # noqa: E402

OUT = Path(r"C:\WORK\diel\cst\mech\stand5")
OUT.mkdir(parents=True, exist_ok=True)
cut, add, ALSI = s2.cut, s2.add, s2.ALSI


def setp(name, val, desc):
    for i, (n, v, d) in enumerate(s2.PAR):
        if n == name:
            s2.PAR[i] = (name, val, desc)
            return
    s2.PAR.append((name, val, desc))


setp("Iy0", -15.0, "пластина: низ")
setp("relief", 0.0, "занижения нет: торцы пластины плоские (CST: полость занижения резонирует)")
setp("bx", 13.0, "бобышка порта: полуширина по x (26)")
setp("by", 9.0, "бобышка порта: полувысота по y (18)")
setp("vr", 8.4853, "призма: вершина над осью вала")
setp("vd", 6.3, "призма и паз: полуширина у стенок (зазор 0,3 на сторону)")
setp("fw", 6.3, "плоский паз: полуширина")
setp("mx", 82.0, "ось мотора x")


# ------------------------------------------------------------------ 03 пластина
def P_RELIEF():
    return float(dict((n, v) for n, v, _ in s2.PAR)['relief'])


def plate5(H, comp, name, L, channel=True):
    T = "%s:%s" % (comp, name)
    H(name + " корпус", brick(name, comp, ALSI, ("-IW", "IW"), ("Iy0", "Iy1"), ("0", L)))
    for i, sx in enumerate(("-IW", "IW-14"), 1):
        H("%s ушко %d" % (name, i), brick("ear%d_%s" % (i, name), comp, ALSI, (sx, "%s+14" % sx), ("Iy1", "Iy1+8"), ("0", L)) +
          add(T, "%s:ear%d_%s" % (comp, i, name)))
    H(name + " метка порта 1", cut(T, brick("mk_" + name, "Cut", "Vacuum", ("-IW", "-IW+4"), ("Iy1+4", "Iy1+8"), ("0", "3")),
                                   "mk_" + name))
    H(name + " призма", 'With Extrude\n.Reset\n.Name "vn_%s"\n.Component "Cut"\n.Material "Vacuum"\n.Mode "Pointlist"\n'
      '.Height "%s"\n.Twist "0.0"\n.Taper "0.0"\n.Origin "0.0", "0.0", "0.0"\n.Uvector "1.0", "0.0", "0.0"\n'
      '.Vvector "0.0", "1.0", "0.0"\n.Point "-rx-vd", "Iy0"\n.LineTo "-rx-vd", "vr-vd"\n.LineTo "-rx", "vr"\n'
      '.LineTo "-rx+vd", "vr-vd"\n.LineTo "-rx+vd", "Iy0"\n.LineTo "-rx-vd", "Iy0"\n.Create\nEnd With\n'
      'Solid.Subtract "%s", "Cut:vn_%s"' % (name, L, T, name))
    H(name + " плоский паз", cut(T, brick("fn_" + name, "Cut", "Vacuum", ("rx-fw", "rx+fw"), ("Iy0", "rd/2"), ("0", L)),
                                 "fn_" + name))
    if channel:
        H(name + " канал", cut(T, brick("ch_" + name, "Cut", "Vacuum", ("-a/2", "a/2"), ("-b/2", "b/2"), ("0", L)), "ch_" + name))
    for e, (za, zb) in enumerate((("0", "relief"), ("%s-relief" % L, L)), 1):
        if P_RELIEF() <= 0:
            break
        t = "rel%d_%s" % (e, name)
        H("%s поясок %d" % (name, e),
          "\n".join([brick(t, "Cut", "Vacuum", ("-IW", "IW"), ("Iy0", "Iy1+8"), (za, zb)),
                     brick(t + "r", "Cut", "Vacuum", ("-a/2-lw", "a/2+lw"), ("-b/2-lw", "b/2+lw"), (za, zb)),
                     'Solid.Subtract "Cut:%s", "Cut:%sr"' % (t, t),
                     'Solid.Subtract "%s", "Cut:%s"' % (T, t)]))


# ------------------------------------------------------------------ 02/05 порты
def port5(H, comp, name, face, sign):
    T = "%s:%s" % (comp, name)
    if sign < 0:
        zb, zp, y0 = ("(%s)-Lb" % face, face), ("(%s)-Lb-Tp" % face, "(%s)-Lb" % face), "yb"
    else:
        zb, zp, y0 = (face, "(%s)+Lb" % face), ("(%s)+Lb" % face, "(%s)+Lb+Tp" % face), "yb+5"
    H(name + " бобышка", brick(name, comp, ALSI, ("-bx", "bx"), ("-by", "by"), zb))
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
        r = "5" if sign < 0 else "8"          # порт 1: сквозное Ø10 H7 под поясок вала; порт 2: Ø16 H7 под втулку
        H("%s отв направляющей %d" % (name, i), cut(T, cyl("rh%d_%s" % (i, name), "Cut", "Vacuum", "z", r, zp, sx, "0"),
                                                    "rh%d_%s" % (i, name)))
    if sign < 0:   # 4 резьбы М5 и 2 отверстия под штифты Ø5 снизу
        for k, sx in enumerate(("-42", "-22", "22", "42"), 1):
            H("%s резьба М5 %d" % (name, k), cut(T, cyl("m5_%d_%s" % (k, name), "Cut", "Vacuum", "y", "2.1", ("yb", "yb+10"),
                                                        sx, "-Lb-Tp/2"), "m5_%d_%s" % (k, name)))
        for k, sx in enumerate(("-32", "32"), 1):
            H("%s штифт %d" % (name, k), cut(T, cyl("dp%d_%s" % (k, name), "Cut", "Vacuum", "y", "2.5", ("yb", "yb+8"),
                                                    sx, "-Lb-Tp/2"), "dp%d_%s" % (k, name)))
    else:          # зуб под кулачок до y = -40 + закалённая стальная вставка 10x8x3 на рабочей грани
        H(name + " зуб", brick("tooth_" + name, comp, ALSI, ("-5", "5"), ("-40", "yb+5"),
                                ("(%s)+Lb+3" % face, "(%s)+Lb+9" % face)) + add(T, "%s:tooth_%s" % (comp, name)))
        H(name + " вставка зуба", brick("Вставка_зуба_стальная", comp, "Сталь", ("-5", "5"), ("-40", "-32"),
                                         ("(%s)+Lb" % face, "(%s)+Lb+3" % face)))


# ------------------------------------------------------------------ 01 основание
def base5(H):
    T = "01_Основание:Основание"
    H("основание", brick("Основание", "01_Основание", "Д16Т", ("-55", "55"), ("yb-12", "yb"), ("-66", "Li+Lb+Tp+Lr+12")))
    # паз под кулачок и зуб порта 2 (зуб в открытом положении уходит на +10)
    H("основание паз", cut(T, brick("slot", "Cut", "Vacuum", ("-7", "7"), ("yb-12", "yb"), ("cz-16", "44")), "slot"))
    # карман под флажок датчиков положения
    H("основание карман флажка", cut(T, brick("flp", "Cut", "Vacuum", ("50", "55"), ("yb-5", "yb"), ("cz-9", "cz+9")), "flp"))
    # опоры вала кулачка рядом с кулачком (пролёт 26 мм), бронзовые втулки Ø8 F7 (в модели - отверстие)
    for i, (x0, x1) in enumerate((("-17", "-9"), ("9", "17")), 1):
        H("опора вала %d" % i, brick("br%d" % i, "01_Основание", "Д16Т", (x0, x1), ("yb", "cy+9"), ("cz-10", "cz+4")) +
          add(T, "01_Основание:br%d" % i) + "\n" +
          cut(T, cyl("brh%d" % i, "Cut", "Vacuum", "x", "4", (x0, x1), "cy", "cz"), "brh%d" % i))


# ------------------------------------------------------------------ 06-09 втулки, валы, пружины, задняя стойка
def rails5(H):
    for i, sx in enumerate(("-rx", "rx"), 1):
        nm = "Втулка_бронзовая_%d" % i
        code = [cyl(nm, "06_Втулки", "Бронза", "z", "8", ("Li+Lb", "Li+Lb+Tp"), sx, "0"),
                cyl(nm + "f1", "06_Втулки", "Бронза", "z", "10", ("Li+Lb-2", "Li+Lb"), sx, "0"),
                'Solid.Add "06_Втулки:%s", "06_Втулки:%sf1"' % (nm, nm),
                cyl(nm + "b", "Cut", "Vacuum", "z", "6.01", ("Li+Lb-2", "Li+Lb+Tp"), sx, "0"),
                'Solid.Subtract "06_Втулки:%s", "Cut:%sb"' % (nm, nm)]
        if i == 2:   # правая - овальная: 12,4 по x, F7 по y
            code += [brick(nm + "o", "Cut", "Vacuum", ("%s-6.2" % sx, "%s+6.2" % sx), ("-6.01", "6.01"), ("Li+Lb-2", "Li+Lb+Tp")),
                     'Solid.Subtract "06_Втулки:%s", "Cut:%so"' % (nm, nm)]
        H("втулка %d" % i, "\n".join(code))
        nm = "Направляющая_D12_%d" % i
        H("направляющая %d" % i,
          "\n".join([cyl(nm, "07_Направляющие", "Сталь", "z", "rd/2", ("-Lb", "Li+Lb+Tp+Lr"), sx, "0"),
                     cyl(nm + "p", "07_Направляющие", "Сталь", "z", "5", ("-Lb-11.5", "-Lb"), sx, "0"),
                     cyl(nm + "m", "07_Направляющие", "Сталь", "z", "4", ("-Lb-Tp-9", "-Lb-11.5"), sx, "0"),
                     cyl(nm + "r", "07_Направляющие", "Сталь", "z", "5", ("Li+Lb+Tp+Lr", "Li+Lb+Tp+Lr+18"), sx, "0"),
                     'Solid.Add "07_Направляющие:%s", "07_Направляющие:%sp"' % (nm, nm),
                     'Solid.Add "07_Направляющие:%s", "07_Направляющие:%sm"' % (nm, nm),
                     'Solid.Add "07_Направляющие:%s", "07_Направляющие:%sr"' % (nm, nm)]))
        H("гайка М8 %d" % i, cyl("Гайка_М8_%d" % i, "07_Направляющие", "Сталь", "z", "6.5", ("-Lb-Tp-6.5", "-Lb-Tp"), sx, "0",
                                 ri="4"))
        H("гайка М10 %d" % i, cyl("Гайка_М10_%d" % i, "07_Направляющие", "Сталь", "z", "8", ("Li+Lb+Tp+Lr", "Li+Lb+Tp+Lr+8"),
                                  sx, "0", ri="5"))
        nm = "Пружина_%d" % i
        n = 25
        code = ['With Torus\n.Reset\n.Name "%s_%d"\n.Component "08_Пружины"\n.Material "Сталь"\n.OuterRadius "10.5"\n'
                '.InnerRadius "7.7"\n.Axis "z"\n.Xcenter "%s"\n.Ycenter "0"\n.Zcenter "Li+Lb+Tp+1.4+%d*(Lr-12-2.8)/%d"\n'
                '.Segments "0"\n.Create\nEnd With' % (nm, j, sx, j, n - 1) for j in range(n)]
        code += ['Solid.Add "08_Пружины:%s_0", "08_Пружины:%s_%d"' % (nm, nm, j) for j in range(1, n)]
        code.append('Solid.Rename "08_Пружины:%s_0", "%s"' % (nm, nm))
        H("пружина %d" % i, "\n".join(code))
    T = "09_Задняя_стойка:Задняя_стойка"
    H("задняя стойка", brick("Задняя_стойка", "09_Задняя_стойка", ALSI, ("-PW", "PW"), ("yb", "20"),
                             ("Li+Lb+Tp+Lr-12", "Li+Lb+Tp+Lr")))
    for i, sx in enumerate(("-rx", "rx"), 1):
        H("задняя стойка отв %d" % i, cut(T, cyl("rph%d" % i, "Cut", "Vacuum", "z", "6.25", ("Li+Lb+Tp+Lr-12", "Li+Lb+Tp+Lr"),
                                                 sx, "0"), "rph%d" % i))


# ------------------------------------------------------------------ 10-12 кулачок, мотор, датчики
def drive5(H):
    T = "10_Вал_с_кулачком:Вал_с_кулачком"
    H("вал", cyl("Вал_с_кулачком", "10_Вал_с_кулачком", "Сталь", "x", "4", ("-19", "62"), "cy", "cz") + "\n" +
      cyl("cd", "10_Вал_с_кулачком", "Сталь", "x", "cR", ("-4", "4"), "cy", "cz-ce") + add(T, "10_Вал_с_кулачком:cd") + "\n" +
      cyl("fl", "10_Вал_с_кулачком", "Сталь", "x", "6", ("51", "53.5"), "cy", "cz") + add(T, "10_Вал_с_кулачком:fl"))
    T = "11_Мотор-редуктор:Мотор-редуктор_12В"
    H("мотор кронштейн", brick("Мотор-редуктор_12В", "11_Мотор-редуктор", "Д16Т", ("55", "64"), ("yb-12", "cy+23"),
                                ("cz-29", "cz-25")) + "\n" +
      brick("mb2", "11_Мотор-редуктор", "Д16Т", ("55", "57"), ("yb-12", "cy+23"), ("cz-29", "cz+29")) +
      add(T, "11_Мотор-редуктор:mb2") + "\n" +
      cut(T, cyl("mbh", "Cut", "Vacuum", "x", "4.5", ("55", "57"), "cy", "cz"), "mbh"))
    H("мотор муфта", cyl("cp", "11_Мотор-редуктор", "Сталь", "x", "7", ("57", "63"), "cy", "cz") + add(T, "11_Мотор-редуктор:cp") +
      "\n" + cut(T, cyl("cpb", "Cut", "Vacuum", "x", "4", ("57", "62"), "cy", "cz"), "cpb"))
    H("мотор редуктор", brick("gb", "11_Мотор-редуктор", "Сталь", ("64", "100"), ("yb-12", "cy+23"), ("cz-29", "cz+29")) +
      add(T, "11_Мотор-редуктор:gb"))
    H("мотор двигатель", cyl("mt", "11_Мотор-редуктор", "Сталь", "y", "18", ("cy+23", "cy+83"), "mx", "cz") +
      add(T, "11_Мотор-редуктор:mt"))
    # датчики Холла на кронштейне у флажка: 0° (закрыто) и 180° (открыто)
    T = "12_Датчики_положения:Датчики_положения"
    H("датчики", brick("Датчики_положения", "12_Датчики_положения", "Полиацеталь", ("50.5", "54.5"), ("yb", "cy+12"),
                       ("cz-13", "cz-10")) + "\n" +
      brick("hs1", "12_Датчики_положения", "Полиацеталь", ("50.5", "54"), ("cy+7", "cy+11"), ("cz-10", "cz-7")) +
      add(T, "12_Датчики_положения:hs1") + "\n" +
      brick("hs2", "12_Датчики_положения", "Полиацеталь", ("50.5", "54"), ("cy-4", "cy"), ("cz-10", "cz-7")) +
      add(T, "12_Датчики_положения:hs2"))


# ------------------------------------------------------------------ крепёж
def mounts5(H):
    B, RS = "01_Основание:Основание", "09_Задняя_стойка:Задняя_стойка"
    for k, sx in enumerate(("-42", "-22", "22", "42"), 1):      # порт 1: 4 x М5x16 снизу
        n = "m5p%d" % k
        H("порт 1 к основанию %d" % k,
          cut(B, cyl(n + "a", "Cut", "Vacuum", "y", "2.75", ("yb-6.5", "yb"), sx, "-Lb-Tp/2"), n + "a") + "\n" +
          cut(B, cyl(n + "b", "Cut", "Vacuum", "y", "5", ("yb-12", "yb-6.5"), sx, "-Lb-Tp/2"), n + "b") + "\n" +
          cyl("Винт_М5x16_п1_%d" % k, "17_Винты_М5", "Сталь", "y", "2.5", ("yb-6.5", "yb+9.5"), sx, "-Lb-Tp/2") + "\n" +
          cyl(n + "h", "17_Винты_М5", "Сталь", "y", "4.25", ("yb-11.5", "yb-6.5"), sx, "-Lb-Tp/2") +
          add("17_Винты_М5:Винт_М5x16_п1_%d" % k, "17_Винты_М5:%sh" % n))
    for k, sx in enumerate(("-32", "32"), 1):                    # штифты Ø5 x 16 порт 1 - основание
        H("штифт %d" % k, cut(B, cyl("dpb%d" % k, "Cut", "Vacuum", "y", "2.5", ("yb-12", "yb"), sx, "-Lb-Tp/2"), "dpb%d" % k) +
          "\n" + cyl("Штифт_D5x16_%d" % k, "18_Штифты_D5", "Сталь", "y", "2.5", ("yb-8", "yb+8"), sx, "-Lb-Tp/2"))
    zc = "Li+Lb+Tp+Lr-6"                                         # задняя стойка: 2 x М5x16 снизу
    for k, sx in enumerate(("-40", "40"), 1):
        n = "m5r%d" % k
        H("задняя стойка к основанию %d" % k,
          cut(B, cyl(n + "a", "Cut", "Vacuum", "y", "2.75", ("yb-6.5", "yb"), sx, zc), n + "a") + "\n" +
          cut(B, cyl(n + "b", "Cut", "Vacuum", "y", "5", ("yb-12", "yb-6.5"), sx, zc), n + "b") + "\n" +
          cut(RS, cyl(n + "t", "Cut", "Vacuum", "y", "2.1", ("yb", "yb+10"), sx, zc), n + "t") + "\n" +
          cyl("Винт_М5x16_ст_%d" % k, "17_Винты_М5", "Сталь", "y", "2.5", ("yb-6.5", "yb+9.5"), sx, zc) + "\n" +
          cyl(n + "h", "17_Винты_М5", "Сталь", "y", "4.25", ("yb-11.5", "yb-6.5"), sx, zc) +
          add("17_Винты_М5:Винт_М5x16_ст_%d" % k, "17_Винты_М5:%sh" % n))


def bronze(H):
    H("material Бронза", 'With Material\n.Reset\n.Name "Бронза"\n.Folder ""\n.Type "Lossy metal"\n.Mu "1"\n.Sigma "1e7"\n'
                         '.Colour "0.8", "0.55", "0.3"\n.Create\nEnd With')


def build5(H):
    bronze(H)
    base5(H)
    rails5(H)
    drive5(H)
    port5(H, "02_Порт1_неподвижный", "Порт1_неподвижный", "0", -1)
    plate5(H, "03_Вставка_пластина_15", "Вставка_пластина_15мм", "Li")
    H("образец", brick("Образец_16.00x8x14.85", "04_Образец", "PLA", ("-a/2", "a/2"), ("-b/2", "b/2"),
                       ("0.05", "Li-gap_s+0.05")))
    port5(H, "05_Порт2_подвижный", "Порт2_подвижный", "Li", +1)
    s2.kvp(H, "14_КВП1_покупной", "КВП1", "-Lb-Tp", -1)
    s2.kvp(H, "15_КВП2_покупной", "КВП2", "Li+Lb+Tp", +1)
    H("переименовать винты", 'Component.Rename "15_Винты_М4", "16_Винты_М4"')
    s4.controller4(H)
    mounts5(H)


# отдельные детали (в координатах сборки) для пакета
PARTS = {
    "03_Вставка_пластина_15мм": lambda H: plate5(H, "03_Вставка", "Вставка_пластина_15мм", "Li"),
    "03a_Вставка_Line2_21.7мм": lambda H: plate5(H, "03_Вставка", "Вставка_Line2_21.7мм", "Ll2"),
    "03b_Вставка_Reflect_15мм": lambda H: plate5(H, "03_Вставка", "Вставка_Reflect_15мм", "Li", channel=False),
    "02_Порт1_неподвижный": lambda H: port5(H, "02_Порт1", "Порт1_неподвижный", "0", -1),
    "05_Порт2_подвижный": lambda H: port5(H, "05_Порт2", "Порт2_подвижный", "Li", +1),
    "01_Основание": base5,
    "09_Задняя_стойка": lambda H: rails5_rear(H),
    "06_Втулки_бронзовые": lambda H: (bronze(H), rails5_bush(H)),
    "07_Направляющая_D12": lambda H: rails5_rod(H),
    "10_Вал_с_кулачком": lambda H: drive5_shaft(H),
}


def rails5_rear(H):
    T = "09_Задняя_стойка:Задняя_стойка"
    H("задняя стойка", brick("Задняя_стойка", "09_Задняя_стойка", ALSI, ("-PW", "PW"), ("yb", "20"),
                             ("Li+Lb+Tp+Lr-12", "Li+Lb+Tp+Lr")))
    for i, sx in enumerate(("-rx", "rx"), 1):
        H("отв %d" % i, cut(T, cyl("rph%d" % i, "Cut", "Vacuum", "z", "6.25", ("Li+Lb+Tp+Lr-12", "Li+Lb+Tp+Lr"), sx, "0"),
                            "rph%d" % i))
        H("резьба М5 %d" % i, cut(T, cyl("rt%d" % i, "Cut", "Vacuum", "y", "2.1", ("yb", "yb+10"), "%s*40/36" % sx,
                                         "Li+Lb+Tp+Lr-6"), "rt%d" % i))


def rails5_bush(H):
    for i, sx in enumerate(("-rx", "rx"), 1):
        nm = "Втулка_бронзовая_%d" % i
        code = [cyl(nm, "06_Втулки", "Бронза", "z", "8", ("Li+Lb", "Li+Lb+Tp"), sx, "0"),
                cyl(nm + "f1", "06_Втулки", "Бронза", "z", "10", ("Li+Lb-2", "Li+Lb"), sx, "0"),
                'Solid.Add "06_Втулки:%s", "06_Втулки:%sf1"' % (nm, nm),
                cyl(nm + "b", "Cut", "Vacuum", "z", "6.01", ("Li+Lb-2", "Li+Lb+Tp"), sx, "0"),
                'Solid.Subtract "06_Втулки:%s", "Cut:%sb"' % (nm, nm)]
        if i == 2:
            code += [brick(nm + "o", "Cut", "Vacuum", ("%s-6.2" % sx, "%s+6.2" % sx), ("-6.01", "6.01"), ("Li+Lb-2", "Li+Lb+Tp")),
                     'Solid.Subtract "06_Втулки:%s", "Cut:%so"' % (nm, nm)]
        H("втулка %d" % i, "\n".join(code))


def rails5_rod(H):
    nm = "Направляющая_D12"
    H("направляющая", "\n".join([cyl(nm, "07_Направляющие", "Сталь", "z", "rd/2", ("-Lb", "Li+Lb+Tp+Lr"), "-rx", "0"),
                                 cyl(nm + "p", "07_Направляющие", "Сталь", "z", "5", ("-Lb-11.5", "-Lb"), "-rx", "0"),
                                 cyl(nm + "m", "07_Направляющие", "Сталь", "z", "4", ("-Lb-Tp-9", "-Lb-11.5"), "-rx", "0"),
                                 cyl(nm + "r", "07_Направляющие", "Сталь", "z", "5", ("Li+Lb+Tp+Lr", "Li+Lb+Tp+Lr+18"), "-rx", "0"),
                                 'Solid.Add "07_Направляющие:%s", "07_Направляющие:%sp"' % (nm, nm),
                                 'Solid.Add "07_Направляющие:%s", "07_Направляющие:%sm"' % (nm, nm),
                                 'Solid.Add "07_Направляющие:%s", "07_Направляющие:%sr"' % (nm, nm)]))


def drive5_shaft(H):
    T = "10_Вал_с_кулачком:Вал_с_кулачком"
    H("вал", cyl("Вал_с_кулачком", "10_Вал_с_кулачком", "Сталь", "x", "4", ("-19", "62"), "cy", "cz") + "\n" +
      cyl("cd", "10_Вал_с_кулачком", "Сталь", "x", "cR", ("-4", "4"), "cy", "cz-ce") + add(T, "10_Вал_с_кулачком:cd") + "\n" +
      cyl("fl", "10_Вал_с_кулачком", "Сталь", "x", "6", ("51", "53.5"), "cy", "cz") + add(T, "10_Вал_с_кулачком:fl"))


if __name__ == "__main__":
    s2.OUT = OUT
    de = ci.DesignEnvironment()
    de.set_quiet_mode(True)
    try:
        order, n = s2.make(de, OUT / "stand5_asm.cst", OUT / "Стенд_16x8_v5.stp", build5)
        print("сборка: тел %d, имён %d" % (len(order), n))
        if "parts" in sys.argv:
            PD = OUT / "parts"
            PD.mkdir(exist_ok=True)
            s2.OUT = PD
            for k, (nm, fn) in enumerate(PARTS.items(), 1):
                o, n = s2.make(de, PD / ("p%02d.cst" % k), PD / (nm + ".stp"), fn)
                print(nm, "тел", len(o))
    finally:
        de.close()

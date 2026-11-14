# -*- coding: utf-8 -*-
"""Стенд быстрой смены образца для волноводных измерений ε (16x8, 12-17,5 ГГц) под покупные КВП
с фланцем 16x8 по ГОСТ 13317-89 (□35, 4 отв. Ø4,5 по 25x26, t 4,5, канавка Ø24/Ø30 x 1,3 - чертёж СВВ).

Схема (по разбору C:\\WORK\\diel\\cst\\Разбор_кассеты.md; аналог - EM Labs WSF):
* КВП не дорабатываются: к каждому один раз штатными винтами М4 крепится печатный ПЕРЕХОДНИК-ПОРТ
  (AlSi10Mg, канал 16x8 прошит электроэрозией вместе с вставками), его передний торец - притёртый
  опорный торец измерения (плоскость калибровки).
* Порт 1 - неподвижная стойка; на торце 2 штифта Ø4 (круглый x = -13 и срезанный x = +13, вылет 2,5).
* Порт 2 - траверса на двух шлифованных тягах Ø12 (полимерные втулки с зазором -> самоустановка),
  штифтов нет (свободные отверстия Ø5 - для Thru).
* Силовой контур - тяги на уровне оси; прижим - две одинаковые пружины на тягах (по 200 Н),
  равнодействующая на оси, рука на усилие не влияет. Эксцентрик под рукояткой только ОТВОДИТ
  траверсу на 10 мм; в закрытом положении кулачок не касается траверсы (зазор 1 мм).
* Вставки (все цельные, печать + ЭЭО канала): держатель 15 мм (2-3 шт.), Line2 21,7 мм, Reflect 15 мм
  (сплошной). Торцы с контактным пояском 1,5 мм вокруг канала + опоры у отверстий, остальное занижено
  на 0,03 мм. Отверстия Ø4,05 под штифты порта 1 сквозные (вставку можно развернуть на 180°).
  Ручка-лепесток сверху. Ложемент: две фторопластовые опоры на 0,2 мм ниже рабочего положения.
* Оснастка образца: упорная плита (образец вдвигается до упора -> вровень с торцом порта 1) и толкатель.

Оси: z - ось канала, вставка z 0..Li; x вдоль широкой стенки a, y вдоль b (вверх). Всё в мм.
python stand.py -> mech\\stand\\*.stp (сборка + отдельные детали), stand.txt (объёмы)
"""
import shutil
import sys
from pathlib import Path

import cst.interface as ci

sys.path.insert(0, r"C:\WORK\diel\cst")
from mech import brick, cyl, octagon, sub  # noqa: E402

OUT = Path(r"C:\WORK\diel\cst\mech\stand")
OUT.mkdir(parents=True, exist_ok=True)
LOG = OUT / "stand.txt"

PAR = [
    ("a", 16.0, "канал: широкая стенка"), ("b", 8.0, "канал: узкая стенка"),
    ("W", 35.0, "контур вставок и портов (как фланец 16x8)"), ("ch", 2.5, "фаска углов контура"),
    ("Li", 15.0, "длина держателя (и Reflect)"), ("Ll2", 21.7, "длина Line2 для LRL (+6,7 = λg/4 на 14,8 ГГц)"),
    ("px", 13.0, "штифты порта 1: x = -px (круглый), +px (срезанный), y = 0"),
    ("pd", 4.0, "штифт Ø"), ("pp", 2.5, "вылет штифта"), ("ph", 4.05, "отв. под штифт во вставке"),
    ("lw", 1.5, "ширина контактного пояска вокруг канала"), ("relief", 0.03, "занижение торца вне пояска"),
    ("pad", 7.0, "опора вокруг отверстия под штифт, Ø"),
    ("fx", 12.5, "ГОСТ: полушаг отверстий вдоль a"), ("fy", 13.0, "ГОСТ: полушаг вдоль b"),
    ("Lb", 8.0, "бобышка порта (выступ торца перед плитой)"), ("Tp", 12.0, "толщина плиты порта"),
    ("PW", 50.0, "полуширина плит порта/траверсы по x"), ("yb", -37.0, "верх основания (низ стойки порта 1)"),
    ("yt", 25.0, "верх плит"), ("rx", 36.0, "тяги: x = +-rx, y = 0"), ("rd", 12.0, "тяги: Ø"),
    ("Lr", 80.0, "задняя плита: расстояние от торца порта 2"),
    ("kft", 4.5, "КВП: толщина фланца"), ("kbx", 13.0, "КВП: полуширина корпуса по x (условно)"),
    ("kby", 9.0, "КВП: полувысота корпуса по y (условно)"), ("kbl", 40.0, "КВП: длина корпуса (условно)"),
    ("cz", 18.5, "ось эксцентрика: z (= Li + Lb - 4,5)"), ("cy", -32.0, "ось эксцентрика: y"),
    ("cR", 9.0, "диск эксцентрика: R"), ("ce", 5.5, "эксцентриситет (ход отвода 2e = 11)"),
]

ALSI = "AlSi10Mg"


def materials(H):
    for nm, col, sig in ((ALSI, "0.75, 0.77, 0.8", "2e7"), ("Steel", "0.45, 0.45, 0.5", "1.4e6"),
                         ("Brass", "0.85, 0.7, 0.35", "1.5e7"), ("D16T", "0.66, 0.68, 0.72", "1.9e7")):
        r, g, b_ = col.split(", ")
        H("material " + nm, 'With Material\n.Reset\n.Name "%s"\n.Folder ""\n.Type "Lossy metal"\n'
                            '.Mu "1"\n.Sigma "%s"\n.Colour "%s", "%s", "%s"\n.Create\nEnd With' % (nm, sig, r, g, b_))
    for nm, eps, col in (("PTFE", "2.05", "0.95, 0.95, 0.92"), ("POM", "3.0", "0.25, 0.25, 0.28"),
                         ("PLA", "2.7", "0.95, 0.55, 0.15")):
        r, g, b_ = col.split(", ")
        H("material " + nm, 'With Material\n.Reset\n.Name "%s"\n.Folder ""\n.Type "Normal"\n.Epsilon "%s"\n'
                            '.Mu "1"\n.Colour "%s", "%s", "%s"\n.Create\nEnd With' % (nm, eps, r, g, b_))


# ---------------------------------------------------------------- вставки
def insert(H, name, L, channel=True, z0="0"):
    """Цельная вставка длиной L (выражение), торцы с пояском, сквозные отв. под штифты, ручка."""
    comp = "Insert_" + name
    zl = "(%s)" % z0
    zr = "(%s+%s)" % (z0, L)
    H(name + " body", octagon(name, comp, ALSI, 0, 0, z0, L))
    if channel:
        H(name + " channel", sub("%s:%s" % (comp, name),
                                 brick(name + "_ch", "Cut", "Vacuum", ("-a/2", "a/2"), ("-b/2", "b/2"), (zl, zr)),
                                 name + "_ch"))
    for i, sx in enumerate(("-px", "px"), 1):
        H("%s pin hole %d" % (name, i), sub("%s:%s" % (comp, name),
                                            cyl("%s_ph%d" % (name, i), "Cut", "Vacuum", "z", "ph/2", (zl, zr), sx, "0"),
                                            "%s_ph%d" % (name, i)))
    # контактный поясок: инструмент = весь торец глубиной lr минус пояс и опоры
    for e, (za, zb) in enumerate(((zl, zl + "+relief"), (zr + "-relief", zr)), 1):
        t = "%s_rel%d" % (name, e)
        code = [brick(t, "Cut", "Vacuum", ("-W/2", "W/2"), ("-W/2", "W/2"), (za, zb)),
                brick(t + "_ring", "Cut", "Vacuum", ("-a/2-lw", "a/2+lw"), ("-b/2-lw", "b/2+lw"), (za, zb)),
                'Solid.Subtract "Cut:%s", "Cut:%s_ring"' % (t, t)]
        for i, sx in enumerate(("-px", "px"), 1):
            code += [cyl("%s_pad%d" % (t, i), "Cut", "Vacuum", "z", "pad/2", (za, zb), sx, "0"),
                     'Solid.Subtract "Cut:%s", "Cut:%s_pad%d"' % (t, t, i)]
        code.append('Solid.Subtract "%s:%s", "Cut:%s"' % (comp, name, t))
        H("%s land %d" % (name, e), "\n".join(code))
    # ручка-лепесток сверху с отверстием
    H(name + " tab", brick(name + "_tab", comp, ALSI, ("-6", "6"), ("W/2-0.5", "W/2+11"),
                           ("%s+%s/2-4" % (z0, L), "%s+%s/2+4" % (z0, L))) +
      '\nSolid.Add "%s:%s", "%s:%s_tab"\n' % (comp, name, comp, name) +
      cyl(name + "_tabh", "Cut", "Vacuum", "z", "2.5", ("%s+%s/2-5" % (z0, L), "%s+%s/2+5" % (z0, L)), "0", "W/2+6") +
      '\nSolid.Subtract "%s:%s", "Cut:%s_tabh"' % (comp, name, name))


def sample(H, z0="0"):
    H("sample", brick("Sample", "Sample", "PLA", ("-a/2+0.025", "a/2-0.025"), ("-b/2", "b/2"), (z0, "Li-0.03")))


# ---------------------------------------------------------------- КВП (покупной, условно)
def kvp(H, name, z_face, sign):
    """Фланец ГОСТ 16x8 (чертёж СВВ) + условный корпус. z_face - плоскость фланца, sign = +1: корпус в +z."""
    comp = "KVP_" + name
    z1 = z_face
    z2 = "(%s)+(%d)*kft" % (z_face, sign)
    zb2 = "(%s)+(%d)*(kft+kbl)" % (z_face, sign)
    lo, hi = (z1, z2) if sign > 0 else (z2, z1)
    H(name + " flange", octagon(name, comp, "Brass", 0, 0, lo, "kft"))
    blo, bhi = (z2, zb2) if sign > 0 else (zb2, z2)
    H(name + " body", brick(name + "_b", comp, "Brass", ("-kbx", "kbx"), ("-kby", "kby"), (blo, bhi)) +
      '\nSolid.Add "%s:%s", "%s:%s_b"' % (comp, name, comp, name))
    H(name + " channel", sub("%s:%s" % (comp, name),
                             brick(name + "_ch", "Cut", "Vacuum", ("-a/2", "a/2"), ("-b/2", "b/2"),
                                   (lo if sign > 0 else blo, bhi if sign > 0 else hi)), name + "_ch"))
    # канавка Ø24/Ø30 x 1,3 на торце фланца
    gz = (z1, "(%s)+1.3" % z1) if sign > 0 else ("(%s)-1.3" % z1, z1)
    H(name + " groove", sub("%s:%s" % (comp, name), cyl(name + "_gr", "Cut", "Vacuum", "z", "15", gz, "0", "0", ri="12"),
                            name + "_gr"))
    k = 0
    for sx in ("fx", "-fx"):
        for sy in ("fy", "-fy"):
            k += 1
            H("%s hole %d" % (name, k), sub("%s:%s" % (comp, name), cyl("%s_h%d" % (name, k), "Cut", "Vacuum", "z", "2.25",
                                                                        (lo, hi), sx, sy), "%s_h%d" % (name, k)))
            # винт М4x12 ISO 4762: головка за фланцем КВП, резьба в плите порта
            hz = ("(%s)-4" % lo, lo) if sign < 0 else (hi, "(%s)+4" % hi)
            sz = (lo, "(%s)+8" % hi) if sign < 0 else ("(%s)-8" % lo, hi)
            H("%s screw %d" % (name, k), cyl("%s_s%d" % (name, k), "Hardware", "Steel", "z", "1.95", sz, sx, sy) + "\n" +
              cyl("%s_sh%d" % (name, k), "Hardware", "Steel", "z", "3.5", hz, sx, sy) +
              '\nSolid.Add "Hardware:%s_s%d", "Hardware:%s_sh%d"' % (name, k, name, k))
    # коаксиальный разъём на широкой стенке (условно)
    zc = "(%s)+(%d)*(kft+kbl-10)" % (z_face, sign)
    H(name + " connector", cyl(name + "_sma", comp, "Brass", "y", "4.5", ("kby", "kby+12"), "0", zc))


# ---------------------------------------------------------------- порты
def port(H, name, face_z, sign, pins):
    """Переходник-порт: бобышка W x W длиной Lb (торец = опорная плоскость) + плита 2PW x (yt-y0) x Tp.
    sign = -1: порт 1 (плита при z < 0); +1: порт 2 (траверса)."""
    comp = "Port_" + name
    if sign < 0:
        zb = ("(%s)-Lb" % face_z, face_z)
        zp = ("(%s)-Lb-Tp" % face_z, "(%s)-Lb" % face_z)
        y0 = "yb"
    else:
        zb = (face_z, "(%s)+Lb" % face_z)
        zp = ("(%s)+Lb" % face_z, "(%s)+Lb+Tp" % face_z)
        y0 = "yb+5"
    H(name + " boss", octagon(name, comp, ALSI, 0, 0, zb[0], "Lb"))
    H(name + " plate", brick(name + "_pl", comp, ALSI, ("-PW", "PW"), (y0, "yt"), zp) +
      '\nSolid.Add "%s:%s", "%s:%s_pl"' % (comp, name, comp, name))
    zall = (zp[0], zb[1]) if sign < 0 else (zb[0], zp[1])
    H(name + " channel", sub("%s:%s" % (comp, name), brick(name + "_ch", "Cut", "Vacuum", ("-a/2", "a/2"), ("-b/2", "b/2"),
                                                           zall), name + "_ch"))
    # резьба М4 под фланец КВП (сторона плиты), глубина 8
    k = 0
    zt = (zp[0], "(%s)+8" % zp[0]) if sign < 0 else ("(%s)-8" % zp[1], zp[1])
    for sx in ("fx", "-fx"):
        for sy in ("fy", "-fy"):
            k += 1
            H("%s thread %d" % (name, k), sub("%s:%s" % (comp, name), cyl("%s_t%d" % (name, k), "Cut", "Vacuum", "z", "1.65",
                                                                          zt, sx, sy), "%s_t%d" % (name, k)))
    # отверстия под тяги: порт 1 - посадка тяги, порт 2 - втулки (Ø16) с полимерной втулкой Ø12,2
    for i, sx in enumerate(("-rx", "rx"), 1):
        r = "rd/2" if sign < 0 else "8"
        H("%s rod hole %d" % (name, i), sub("%s:%s" % (comp, name), cyl("%s_rh%d" % (name, i), "Cut", "Vacuum", "z", r,
                                                                        zp, sx, "0"), "%s_rh%d" % (name, i)))
        if sign > 0:
            H("%s bushing %d" % (name, i), cyl("%s_bu%d" % (name, i), "Hardware", "POM", "z", "8", zp, sx, "0", ri="6.1"))
    zh = (face_z, "(%s)+pp" % face_z) if sign < 0 else None
    for i, sx in enumerate(("-px", "px"), 1):
        if pins:   # штифты Ø4: гнездо 6 мм + вылет pp
            H("%s pin seat %d" % (name, i), sub("%s:%s" % (comp, name), cyl("%s_ps%d" % (name, i), "Cut", "Vacuum", "z",
                                                                            "pd/2", ("(%s)-6" % face_z, face_z), sx, "0"),
                                                "%s_ps%d" % (name, i)))
            H("%s pin %d" % (name, i), cyl("%s_pin%d" % (name, i), "Hardware", "Steel", "z", "pd/2",
                                           ("(%s)-6" % face_z, zh[1]), sx, "0"))
        else:      # свободные отверстия Ø5 под штифты порта 1 (Thru)
            H("%s free hole %d" % (name, i), sub("%s:%s" % (comp, name), cyl("%s_fh%d" % (name, i), "Cut", "Vacuum", "z",
                                                                             "2.5", (face_z, "(%s)+6" % face_z), sx, "0"),
                                                 "%s_fh%d" % (name, i)))
    if pins:   # срезанный штифт (x = +px): лыски по x - держит только поворот вокруг оси
        H(name + " diamond flats", brick(name + "_df1", "Cut", "Vacuum", ("px+0.7", "px+3"), ("-3", "3"),
                                         ("(%s)-7" % face_z, "(%s)+3" % face_z)) + "\n" +
          brick(name + "_df2", "Cut", "Vacuum", ("px-3", "px-0.7"), ("-3", "3"), ("(%s)-7" % face_z, "(%s)+3" % face_z)) +
          '\nSolid.Subtract "Hardware:%s_pin2", "Cut:%s_df1"\nSolid.Subtract "Hardware:%s_pin2", "Cut:%s_df2"'
          % (name, name, name, name))
    if sign > 0:   # зуб под эксцентрик внизу траверсы
        H(name + " tooth", brick(name + "_tooth", comp, ALSI, ("-6", "6"), ("yb+1", "yb+5"),
                                 ("(%s)+Lb" % face_z, "(%s)+Lb+6" % face_z)) +
          '\nSolid.Add "%s:%s", "%s:%s_tooth"' % (comp, name, comp, name))


def frame(H):
    """Основание, тяги, пружины, задняя плита, эксцентрик, ложемент."""
    H("base", brick("Base", "Frame", "D16T", ("-55", "55"), ("yb-12", "yb"), ("-75", "Li+Lb+Tp+Lr+20")))
    H("base cam slot", sub("Frame:Base", brick("Base_slot", "Cut", "Vacuum", ("-7", "7"), ("yb-12", "yb"),
                                               ("cz-16", "cz+16")), "Base_slot"))
    for i, sx in enumerate(("-rx", "rx"), 1):
        H("rod %d" % i, cyl("Rod%d" % i, "Hardware", "Steel", "z", "rd/2", ("-Lb-Tp-8", "Li+Lb+Tp+Lr+18"), sx, "0"))
        H("rod nut %d" % i, cyl("RodNut%d" % i, "Hardware", "Steel", "z", "10", ("-Lb-Tp-7", "-Lb-Tp"), sx, "0", ri="6"))
        H("spring %d" % i, cyl("Spring%d" % i, "Hardware", "Steel", "z", "11", ("Li+Lb+Tp", "Li+Lb+Tp+Lr-12"), sx, "0",
                                ri="8"))
        H("collar %d" % i, cyl("Collar%d" % i, "Hardware", "Steel", "z", "12", ("Li+Lb+Tp+Lr", "Li+Lb+Tp+Lr+8"), sx, "0",
                                ri="6"))
    H("rear plate", brick("Rear", "Frame", ALSI, ("-PW", "PW"), ("-20", "20"), ("Li+Lb+Tp+Lr-12", "Li+Lb+Tp+Lr")))
    H("rear plate opening", sub("Frame:Rear", brick("Rear_op", "Cut", "Vacuum", ("-20", "20"), ("-14", "14"),
                                                    ("Li+Lb+Tp+Lr-12", "Li+Lb+Tp+Lr")), "Rear_op"))
    for i, sx in enumerate(("-rx", "rx"), 1):
        H("rear rod hole %d" % i, sub("Frame:Rear", cyl("Rear_h%d" % i, "Cut", "Vacuum", "z", "rd/2",
                                                        ("Li+Lb+Tp+Lr-12", "Li+Lb+Tp+Lr"), sx, "0"), "Rear_h%d" % i))
    # эксцентрик: вал по x в двух опорах, диск (закрытое положение - эксцентриситет к -z), рукоятка
    H("cam shaft", cyl("CamShaft", "Hardware", "Steel", "x", "4", ("-46", "62"), "cy", "cz"))
    H("cam disc", cyl("CamDisc", "Hardware", "Steel", "x", "cR", ("-4", "4"), "cy", "cz-ce"))
    for i, (x0, x1) in enumerate((("-46", "-38"), ("38", "46")), 1):
        H("cam bearing %d" % i, brick("CamBr%d" % i, "Frame", "D16T", (x0, x1), ("yb", "cy+8"), ("cz-6", "cz+4")) + "\n" +
          cyl("CamBr%d_h" % i, "Cut", "Vacuum", "x", "4", (x0, x1), "cy", "cz") +
          '\nSolid.Subtract "Frame:CamBr%d", "Cut:CamBr%d_h"' % (i, i))
    H("cam lever", brick("CamLever", "Hardware", "Steel", ("58", "62"), ("cy", "cy+40"), ("cz-3", "cz+3")) + "\n" +
      cyl("CamKnob", "Hardware", "POM", "x", "6", ("56", "72"), "cy+40", "cz"))
    # ложемент вставки: стойки + фторопластовые накладки на 0,2 ниже вставки
    for i, (x0, x1) in enumerate((("-16", "-8"), ("8", "16")), 1):
        H("cradle %d" % i, brick("Cradle%d" % i, "Frame", "D16T", (x0, x1), ("yb", "-W/2-0.7"), ("Li/2-4.5", "Li/2+4.5")) +
          "\n" + brick("CradlePad%d" % i, "Frame", "PTFE", (x0, x1), ("-W/2-0.7", "-W/2-0.2"), ("Li/2-4.5", "Li/2+4.5")))


def tools(H, z0):
    """Упорная плита (для установки образца вровень) и толкатель, разложены в стороне."""
    H("stop plate", octagon("StopPlate", "Tool", ALSI, 0, 0, z0, "4") + "\n" +
      brick("StopPlate_h", "Tool", ALSI, ("-5", "5"), ("W/2-0.5", "W/2+15"), (z0, "(%s)+4" % z0)) +
      '\nSolid.Add "Tool:StopPlate", "Tool:StopPlate_h"')
    H("pusher", brick("Pusher", "Tool", "POM", ("-a/2+0.3", "a/2-0.3"), ("-b/2+0.3", "b/2-0.3"),
                      ("(%s)+10" % z0, "(%s)+45" % z0)) + "\n" +
      brick("Pusher_h", "Tool", "POM", ("-12", "12"), ("-8", "8"), ("(%s)+45" % z0, "(%s)+55" % z0)) +
      '\nSolid.Add "Tool:Pusher", "Tool:Pusher_h"')


# ---------------------------------------------------------------- сборки и детали
def build_all(H):
    kvp(H, "KVP1", "-Lb-Tp", -1)
    port(H, "Port1", "0", -1, pins=True)
    insert(H, "Holder15", "Li")
    sample(H)
    port(H, "Port2", "Li", +1, pins=False)
    kvp(H, "KVP2", "Li+Lb+Tp", +1)
    frame(H)


PARTS = {   # имя STEP -> функция построения детали (в координатах сборки)
    "Вставка_держатель_15мм": lambda H: insert(H, "Holder15", "Li"),
    "Вставка_Line2_21.7мм": lambda H: insert(H, "Line2", "Ll2"),
    "Вставка_Reflect_15мм": lambda H: insert(H, "Reflect", "Li", channel=False),
    "Порт1_стойка": lambda H: port(H, "Port1", "0", -1, pins=True),
    "Порт2_траверса": lambda H: port(H, "Port2", "Li", +1, pins=False),
    "Оснастка_упор_и_толкатель": lambda H: tools(H, "0"),
}


def make(de, path, step, fn, report=None):
    for p in (path, path.with_suffix("")):
        if p.is_dir():
            shutil.rmtree(p, ignore_errors=True)
        elif p.exists():
            p.unlink()
    prj = de.new_mws()
    prj.save(str(path), allow_overwrite=True)
    V = lambda c, t=1800: prj.schematic.execute_vba_code("Sub Main()\n" + c + "\nEnd Sub\n", timeout=t)
    V("\n".join('  StoreParameter "%s", "%s"' % (n, v) for n, v, _ in PAR))
    H = prj.model3d.add_to_history
    H("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
    materials(H)
    fn(H)
    V("  RebuildOnParametricChange False, False")
    if report:
        V('  Dim h As Integer\n  h = FreeFile\n  Open "%s" For Append As #h\n'
          '  Print #h, "%s: shapes=" & Solid.GetNumberOfShapes\n  Close #h' % (LOG, report))
    if step.exists():
        step.unlink()
    V('  With STEP\n    .Reset\n    .FileName "%s"\n    .WriteAll\n  End With' % step)
    prj.save()
    prj.close()


def main():
    if LOG.exists():
        LOG.unlink()
    de = ci.DesignEnvironment()
    de.set_quiet_mode(True)
    try:
        make(de, OUT / "stand_asm.cst", OUT / "Стенд_сборка.stp", build_all, "сборка")
        for nm, fn in PARTS.items():
            make(de, OUT / ("part_%d.cst" % (list(PARTS).index(nm) + 1)), OUT / (nm + ".stp"), fn, nm)
    finally:
        de.close()
    print(LOG.read_text(encoding="cp1251", errors="replace"))
    for f in sorted(OUT.glob("*.stp")):
        print("%-40s %6.0f КБ" % (f.name, f.stat().st_size / 1024))


if __name__ == "__main__":
    main()

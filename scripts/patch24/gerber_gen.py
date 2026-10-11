# -*- coding: utf-8 -*-
"""Gerber RS-274X + Excellon для пакета платы патча (требования Резонит).
Начало координат - левый нижний угол платы, центр платы (22.5, 22.5). Вид сверху (со стороны патча)."""
import json
import math
import shutil
import sys
from pathlib import Path

ROOT = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(r"C:\WORK\patch24\thick_fr4\gerber")
B = 45.0                      # сторона платы
C0 = B / 2
EDGE = 0.3                    # отступ меди от контура (Резонит >= 0,25)
F = json.load(open(sys.argv[1] if len(sys.argv) > 1 else r"C:\WORK\patch24\thick_fr4\final_narrow.json"))
EPS = [float(v) for v in sys.argv[3].split(",")] if len(sys.argv) > 3 else [4.5, 4.45, 4.4, 4.35, 4.3]
TD = F.get("td", 1.6)
XF = F["xf"]                  # штырь по +x от центра
PIN_HOLE = 1.5                # под жилу SMA 1,27
RO = 2.05                     # вырез в земле под фторопласт (R)
RD = F["rd"]                  # диск
CORNER = 19.0                 # стяжка М2,5
CORNER_D = 2.7
KEY = (0.0, 19.0)             # ключ ориентации (от центра)
KEY_D = 1.6
CLR = 0.6                     # кольцевой зазор меди вокруг НЕметаллизированных отверстий


def c(x, y):
    return C0 + x, C0 + y


def g(v):
    return "%d" % round(v * 1e6)


class Gbr:
    def __init__(self, name, func):
        self.l = ["G04 patch24 RHCP, %s*" % name, "%FSLAX46Y46*%", "%MOMM*%", "%%TF.FileFunction,%s*%%" % func,
                  "%ADD10C,0.100000*%"]
        self.ap = {}
        self.pol = "D"
        self.l.append("%LPD*%")

    def polarity(self, p):
        if p != self.pol:
            self.l.append("%%LP%s*%%" % p)
            self.pol = p

    def circle(self, x, y, d, pol="D"):
        self.polarity(pol)
        if d not in self.ap:
            code = 11 + len(self.ap)
            self.ap[d] = code
            self.l.insert(len(self.l) - (1 if self.l[-1].startswith("%LP") else 0), "%%ADD%dC,%.6f*%%" % (code, d))
        # апертуры должны быть объявлены до использования - вставляем в заголовок
        self.l.append("D%d*" % self.ap[d])
        self.l.append("X%sY%sD03*" % (g(x), g(y)))

    def region(self, pts, pol="D"):
        self.polarity(pol)
        self.l += ["G36*", "X%sY%sD02*" % (g(pts[0][0]), g(pts[0][1]))]
        self.l += ["X%sY%sD01*" % (g(x), g(y)) for x, y in pts[1:] + [pts[0]]]
        self.l.append("G37*")

    def outline(self):
        self.l.append("D10*")
        pts = [(0, 0), (B, 0), (B, B), (0, B)]
        self.l.append("X%sY%sD02*" % (g(0), g(0)))
        self.l += ["X%sY%sD01*" % (g(x), g(y)) for x, y in pts[1:] + [pts[0]]]

    def save(self, p):
        head = [s for s in self.l if s.startswith("%ADD")]
        body = [s for s in self.l if not s.startswith("%ADD")]
        # заголовок: всё до первого %LP, затем все апертуры
        k = body.index("%LPD*%")
        out = body[:k] + head + body[k:] + ["M02*"]
        p.write_text("\n".join(out) + "\n", encoding="ascii")


def drill(p, holes, plated):
    tools = sorted({d for _, _, d in holes})
    L = ["M48", ";patch24 RHCP " + ("PLATED" if plated else "NON-PLATED"), "METRIC,LZ", "FMAT,2"]
    L += ["T%dC%.3f" % (i + 1, d) for i, d in enumerate(tools)]
    L += ["%", "G90", "G05"]
    for i, d in enumerate(tools):
        L.append("T%d" % (i + 1))
        L += ["X%.4fY%.4f" % (x, y) for x, y, dd in holes if dd == d]
    L.append("M30")
    p.write_text("\n".join(L) + "\n", encoding="ascii")


def mech_holes():
    h = [c(sx * CORNER, sy * CORNER) + (CORNER_D,) for sx in (-1, 1) for sy in (-1, 1)]
    h.append(c(*KEY) + (KEY_D,))
    return h


def patch_poly(L, cc):
    pts = [(-L / 2, -L / 2), (L / 2 - cc, -L / 2), (L / 2, -L / 2 + cc), (L / 2, L / 2), (-L / 2 + cc, L / 2),
           (-L / 2, L / 2 - cc)]
    return [c(x, y) for x, y in pts]


def board(name, top=None, bot=None, npth=(), pth=(), note=""):
    d = ROOT / name
    d.mkdir(parents=True, exist_ok=True)
    o = Gbr(name, "Profile,NP"); o.outline(); o.save(d / (name + "_Contour.gko"))
    if top:
        g1 = Gbr(name, "Copper,L1,Top"); top(g1); g1.save(d / (name + "_Top.gtl"))
    if bot:
        g2 = Gbr(name, "Copper,L2,Bot"); bot(g2); g2.save(d / (name + "_Bot.gbl"))
    if npth:
        drill(d / (name + "_NPTH.drl"), list(npth), False)
    if pth:
        drill(d / (name + "_PTH.drl"), list(pth), True)
    (d / "README.txt").write_text(note, encoding="utf-8")


if ROOT.exists():
    shutil.rmtree(ROOT)
MH = mech_holes()
fx, fy = c(XF, 0)
TA, TB, NB, TC = F.get("tA", 1.6), F.get("tB", 1.6), int(F.get("nB", 3)), F.get("tC", 1.6)
EPS0 = F.get("eps", 4.4)


def mat(t):
    return common.replace("толщина 1,6 мм", ("толщина %.1f мм" % t).replace(".", ","))


common = ("Материал FR4 (Tg 135), толщина 1,6 мм, фольга 35 мкм, без паяльной маски, без маркировки,\n"
          "покрытие HASL или иммерсионное золото. Размер 45 x 45 мм, контур - файл *_Contour.gko.\n"
          "Файл *_NPTH.drl - неметаллизированные отверстия, *_PTH.drl - металлизированные (если есть).\n"
          "Координаты в мм, начало - левый нижний угол платы, вид сверху.\n")


def clear_mech(gb, with_feed=True):
    for x, y, d in MH:
        gb.circle(x, y, d + 2 * CLR, pol="C")


def gnd(gb):
    gb.region([(EDGE, EDGE), (B - EDGE, EDGE), (B - EDGE, B - EDGE), (EDGE, B - EDGE)])
    gb.circle(fx, fy, 2 * RO, pol="C")
    clear_mech(gb)


board("A_GND", bot=gnd, npth=MH + [(fx, fy, PIN_HOLE)],
      note="Плата А - ЗЕМЛЯ, 1 шт. на антенну.\n" + mat(TA) +
      "Медь только на нижней стороне (Bot): сплошная земля с вырезом D4,1 вокруг отверстия под жилу SMA.\n"
      "К этой меди снизу припаивается фланец SMA. Верхняя сторона без меди.\n")
board("B_SPACER", npth=MH + [(fx, fy, PIN_HOLE)],
      note="Плата Б - ПРОСТАВКА, %d шт. на антенну.\n" % NB + mat(TB) +
      "Медь полностью стравлена с обеих сторон (медных слоёв нет). Только контур и сверловка.\n")
board("C_DISC", top=lambda gb: gb.circle(fx, fy, 2 * RD), npth=MH, pth=[(fx, fy, PIN_HOLE)],
      note="Плата В - ДИСК, 1 шт. на антенну.\n" + mat(TC) +
      "Сверху площадка D%.2f с металлизированным отверстием D%.1f (готовый диаметр) в центре. Низ без меди.\n" % (2 * RD, PIN_HOLE))
trim = [(4.5, ), (4.45, ), (4.4, ), (4.35, ), (4.3, )]
names = []
for eps_like in EPS:
    s = (EPS0 / eps_like) ** 0.574
    L, cc = F["Lx"] * s, F["c"] * s
    nm = "D_PATCH_L%.2f" % L
    names.append((nm, L, cc, eps_like))
    board(nm, top=lambda gb, L=L, cc=cc: gb.region(patch_poly(L, cc)), npth=MH,
          note=("Плата Г - ПАТЧ (правая круговая), вариант стороны %.2f мм, срез углов %.2f мм (под eps %.3f).\n"
                % (L, cc, eps_like)) + mat(TD) +
          "Сверху патч, низ без меди. Отверстия под жилу НЕТ.\n"
          "Первый заказ - все 5 вариантов D_PATCH_* (подгонка под eps партии), далее - один выбранный.\n")

(ROOT / "ЗАКАЗ_README.txt").write_text(
    ("Патч 2,45 ГГц RHCP, пакет %d плат FR4, 45 x 45 мм, высота %.1f мм. Gerber RS-274X + Excellon, мм.\n\n"
     "Состав на одну антенну (снизу вверх): A_GND x1, B_SPACER x%d, C_DISC x1, D_PATCH_* x1.\n" % (NB + 3, F["h"], NB)) +
    "Общие отверстия всех плат: 4 x D%.1f по углам (+-%.0f мм от центра) под нейлоновые М2,5;\n"
    "ключ ориентации D%.1f в точке (0; +%.0f) от центра - совместить на всех платах, медью вверх;\n"
    "отверстие под жилу D%.1f в точке (+%.2f; 0) от центра (кроме D_PATCH).\n\n"
    "Варианты патча (подгонка под eps партии FR4, размер ~ eps^-0,574):\n" % (CORNER_D, CORNER, KEY_D, KEY[1], PIN_HOLE, XF)
    + "".join("  %s: сторона %.2f, срез %.2f (eps %.3f)\n" % n for n in names)
    + "\nТолщина плат: A %.1f; B %.1f x%d; C %.1f; D (патч) %.1f мм. Высота пакета %.1f мм.\n" % (TA, TB, NB, TC, TD, F["h"])
    + "Ключ заказа: FR4 Tg135 (Dk ~4,5 на 2,45 ГГц), фольга 35 мкм, без маски и маркировки.\n"
    + "\nПОВОРОТ ПЛАТЫ ПАТЧА НА 90° МЕНЯЕТ ПОЛЯРИЗАЦИЮ НА ЛЕВУЮ - собирать строго по ключу.\n", encoding="utf-8")
print("ok", [n[0] for n in names])

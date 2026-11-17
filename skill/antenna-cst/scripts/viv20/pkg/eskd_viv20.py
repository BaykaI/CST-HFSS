# -*- coding: utf-8 -*-
"""Комплект ЕСКД: антенна Вивальди L-диапазона (вариант 20), плата FR4 160 x 223,105 x 1,5 мм, экспоненциальный раскрыв.
Документы (блок номеров viv20 521-539, ПРАВИЛА_КД.md):
  МГТУ.464656.521   - антенна плоскостная, спецификация (A4, форма 2 ГОСТ 2.104, ГОСТ 2.106);
  МГТУ.464656.521СБ - антенна плоскостная, сборочный чертёж (A3, 1 лист);
  МГТУ.758756.522   - плата печатная (A3, 2 листа: верхний слой; нижний слой и вершины кромки раскрыва).
Геометрия - geom20 (те же точки, что итоговая модель CST и файлы фотошаблонов, стык линии и шлейфа заполнен).
Помощники листов - C:\\WORK\\gost_redo\\prod\\eskd_prod.py (только импорт), рамка и надпись - C:\\WORK\\gostlib\\eskd.py,
форма 2 - sheet2.py. PNG листов 200 dpi; DXF листов пишется своим выводом с обрезкой выносных элементов по их контуру.
  python eskd_viv20.py   (Python 3.12)"""
import math
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

sys.path.insert(0, r"C:\WORK\viv20\pkg")
sys.path.insert(0, r"C:\WORK\gost_redo\prod")
import matplotlib                                  # noqa: E402
import numpy as np                                 # noqa: E402
import geom20 as g                                 # noqa: E402
import eskd_prod as K                              # noqa: E402
import sheet2                                      # noqa: E402
from eskd_prod import E, fm                        # noqa: E402
from matplotlib.patches import Arc, Circle, Polygon   # noqa: E402

matplotlib.rcParams.update({"mathtext.fontset": "custom", "mathtext.rm": "GOST Type BU", "mathtext.it": "GOST Type BU"})
KSTU = r"$K_{\mathrm{стU}}$"                         # K с нижним индексом «стU»
NB = "\u00a0"                                        # неразрывный пробел (не отрывать число от единицы)

NAME = "Вивальди_экспоненциальная_FR4_160x223_1.20-1.78ГГц_1.5ГГц"
C_ANT, C_PCB = "МГТУ.464656.521", "МГТУ.758756.522"
W, L, TH = g.B, g.LB, g.H
T_TOT = g.H + 2 * g.TCU                              # 1,57 мм с фольгой
XA = W / 2                                           # ось щели (X на плате)
TOP = g.to_board(g.top_poly())
BOT = g.to_board(g.bot_poly(fab=True))
XLB = g.XL + XA                                      # ось вертикального участка линии, 55
XEB = g.XE + XA                                      # центр шлейфа, 87,15
MAT = "Стеклотекстолит FR4, 1,5 мм"
MASS = K.pcb_mass(W * L, T_TOT, abs(g.area(TOP)) + abs(g.area(BOT)))
BOARD = "ANT_VIV20"
SMA_OUT = K.SMA_FL + K.SMA_BL                        # вылет условного соединителя SMA за торец, 9,6 мм
REMOVED = Path(r"C:\WORK\gost_redo\viv20\removed_files.txt")


def f3(v):
    """Три знака после запятой с округлением половины вверх (154,1375 -> 154,138)."""
    return str(Decimal(repr(float(v))).quantize(Decimal("0.001"), rounding=ROUND_HALF_UP)).replace(".", ",")


def radius_dim(sh, c, r, ang, s, ext=10.0):
    """Радиус: линия от центра через дугу наружу (стрелка у дуги), полка с текстом."""
    a = math.radians(ang)
    u = np.array([math.cos(a), math.sin(a)])
    p = np.array(c) + u * r
    e = p + u * ext
    sh.line(tuple(np.array(c) + u * r * 0.55), tuple(e), E.LW_THIN)
    sh.arrow(tuple(p), u)
    w = E.cw(E.S35) * len(s) + 2
    sgn = 1 if u[0] >= 0 else -1
    sh.line(tuple(e), (e[0] + sgn * w, e[1]), E.LW_THIN)
    sh.text(e[0] + sgn * w / 2, e[1] + 0.8, s, va="bottom")


def angle_dim(sh, c, r, a0, a1, s, tdist=4.0, rot=0):
    """Угловой размер: дуга радиуса r (мм листа) от a0 до a1 (град), стрелки на концах, текст у середины."""
    sh.arc(c, r, a0, a1, E.LW_THIN)
    for a, sg in ((a0, 1), (a1, -1)):
        ar = math.radians(a)
        tip = (c[0] + r * math.cos(ar), c[1] + r * math.sin(ar))
        sh.arrow(tip, (sg * math.sin(ar), -sg * math.cos(ar)))
    am = math.radians((a0 + a1) / 2)
    sh.text(c[0] + (r + tdist) * math.cos(am), c[1] + (r + tdist) * math.sin(am), s, rot=rot)


def _clip_rect(art):
    cp = art.get_clip_path()
    if cp is None:
        return None
    v = cp._path.vertices                                  # TransformedPath: путь в координатах листа
    return float(v[:, 0].min()), float(v[:, 1].min()), float(v[:, 0].max()), float(v[:, 1].max())


def to_dxf_clipped(sh, path):
    """DXF листа (мм листа) как eskd.Sheet.to_dxf, но всё, что обрезано контуром выносного элемента, обрезается и в DXF;
    окружности (обозначения выносных элементов, отверстия), дуги и стрелки тоже выводятся."""
    import ezdxf
    doc = ezdxf.new("R2010")
    doc.header["$INSUNITS"] = 4
    for n_, col in (("CONTOUR", 7), ("TEXT", 3), ("HOLES", 1)):
        doc.layers.add(n_, color=col)
    msp = doc.modelspace()
    for ln in sh.ax.lines:
        xs, ys = ln.get_xdata(), ln.get_ydata()
        pts = list(zip(xs, ys))
        rc = _clip_rect(ln)
        for p, q in zip(pts[:-1], pts[1:]):
            seg = (p, q) if rc is None else K._clip_seg(p, q, *rc)
            if seg:
                msp.add_line(seg[0], seg[1], dxfattribs={"layer": "CONTOUR"})
    for pa in sh.ax.patches:
        if _clip_rect(pa) is not None:
            continue                                         # штриховка выносных элементов в DXF не выводится
        if isinstance(pa, Arc):
            msp.add_arc(pa.center, pa.width / 2, pa.theta1, pa.theta2, dxfattribs={"layer": "CONTOUR"})
        elif isinstance(pa, Circle) and pa.get_facecolor()[3] == 0:
            msp.add_circle(pa.center, pa.radius, dxfattribs={"layer": "HOLES"})
        elif isinstance(pa, Polygon) and len(pa.get_xy()) <= 5 and pa.get_facecolor()[:3] == (0.0, 0.0, 0.0):
            msp.add_lwpolyline([tuple(v) for v in pa.get_xy()], close=True, dxfattribs={"layer": "CONTOUR"})
    for t in sh.ax.texts:
        s = t.get_text().replace(KSTU, "Kст.U")
        if not s.strip():
            continue
        x, y = t.get_position()
        hgt = t.get_fontsize() / E.PT * E.CAP
        msp.add_text(s, dxfattribs={"layer": "TEXT", "height": hgt,
                                    "rotation": t.get_rotation()}).set_placement((x, y))
    doc.saveas(str(path))


class Pkg(K.Pkg):
    def add(self, sh, code, title, fmt, scale, sheet_no="1", sheets="1", kind=""):
        self.n += 1
        bad = sh.check()
        stem = ("ЕСКД_%02d_%s%s" % (self.n, code, ("_" + kind) if kind else "")).replace(" ", "_")
        if bad:
            self.bad[stem] = bad
        for t in sh.texts:                    # штриховку под надписями прерывают (ГОСТ 2.306/2.307)
            t.set_bbox(dict(boxstyle="square,pad=0.08", fc="white", ec="none"))
            t.set_zorder(4)
        to_dxf_clipped(sh, self.dir / (stem + ".dxf"))
        sh.save(self.pdf, self.dir / (stem + ".png"), dpi=200)
        self.sheets.append((stem, code, title, fmt, scale, sheet_no, sheets))
        print("  %-55s check: %s" % (stem, "0" if not bad else "%d: %s" % (len(bad), "; ".join(bad[:6]))))
        return bad

    def readme(self, docs, extra=(), visual_files=(), notes=()):
        L_ = ["Чертежи - %s" % self.product, "",
              "КОМПЛЕКТ ЕСКД (основной, для изготовления): Чертежи_ЕСКД_%s.pdf - все листы; PNG (200 dpi) и DXF каждого "
              "листа (мм листа, слои CONTOUR/TEXT/HOLES; выносные элементы обрезаны по контуру, как в PDF) - файлы "
              "ЕСКД_NN_<обозначение>_*.png/.dxf." % self.code,
              "Оформлено: рамка ГОСТ 2.301, основная надпись ГОСТ 2.104 (форма 1 - первый лист чертежа, форма 2 - первый "
              "лист спецификации, форма 2а - последующие), шрифт ГОСТ 2.304 тип Б, масштабы ГОСТ 2.302, линии ГОСТ 2.303, "
              "изображения ГОСТ 2.305, штриховка ГОСТ 2.306, размеры ГОСТ 2.307, ТТ ГОСТ 2.316, платы печатные ГОСТ 2.417 "
              "(класс точности - ГОСТ Р 53429-2009), сборочный чертёж ГОСТ 2.109 (номера позиций по спецификации), "
              "спецификация ГОСТ 2.106.",
              "Обозначения МГТУ.ХХХХХХ.ННН условные (код организации МГТУ - по требованию), регистрационные номера - "
              "блок 521-539 изделия viv20 (C:\\WORK\\gostlib\\ПРАВИЛА_КД.md). Графы «Разраб.», «Пров.», «Т.контр.», "
              "«Н.контр.», «Утв.», литера и организация не заполнены, заполняются при оформлении.", "", "Документы:"]
        for code, title, fmt, n, sc in docs:
            L_.append("  %s - %s (%s, листов %s%s)" % (code, title, fmt, n, (", М " + sc) if sc else ""))
        L_ += ["", "Листы:"]
        for stem, code, title, fmt, scale, sno, sns in self.sheets:
            L_.append("  %s - %s, лист %s из %s" % (stem, code, sno, sns))
        if notes:
            L_ += ["", "Примечания:"] + ["  " + x for x in notes]
        if extra:
            L_ += ["", "Прочие файлы этой папки (не чертежи):"] + ["  " + x for x in extra]
        L_ += ["", "НАГЛЯДНЫЕ ЧЕРТЕЖИ (без рамки, не документы ЕСКД, цветные, с пояснениями):"] + \
              ["  " + x for x in visual_files]
        (self.dir / "README.txt").write_text("\n".join(L_) + "\n", encoding="utf-8")


def inside_board(tr, k):
    return lambda p: -1e-9 <= ((p[0] - tr.ox) / k if tr.mw is None else W - (p[0] - tr.ox) / k) <= W and \
        -1e-9 <= (p[1] - tr.oy) / k <= L


# ======================================================================== спецификация
SPEC_W = [6, 6, 8, 70, 63, 10, 22]


def sheet_spec(pk):
    sh = sheet2.Sheet2("A4", "Антенна плоскостная", C_ANT, form="2", sheet="1", sheets="1")
    x0, ytop, hh, rh = 20.0, 278.0, 15.0, 8.0
    Wt = sum(SPEC_W)
    ybot = 45.0
    Ln = lambda p, q, w: sh.line(p, q, w, track=False)
    Ln((x0, ytop), (x0 + Wt, ytop), E.LW_S)
    Ln((x0, ytop - hh), (x0 + Wt, ytop - hh), E.LW_S)
    xx = x0
    for wcol in SPEC_W[:-1]:
        xx += wcol
        Ln((xx, ytop), (xx, ybot), E.LW_S)
    nmax = int((ytop - hh - ybot) // rh)
    for i in range(1, nmax + 1):
        Ln((x0, ytop - hh - i * rh), (x0 + Wt, ytop - hh - i * rh), E.LW_THIN)
    heads = ["Формат", "Зона", "Поз.", "Обозначение", "Наименование", "Кол.", "Приме-\nчание"]
    xx = x0
    for wcol, hd in zip(SPEC_W, heads):
        cxh = xx + wcol / 2
        if wcol <= 10:
            sh.text(cxh, ytop - hh / 2, hd, size=E.S25 if wcol > 6 else 0.6, rot=90, track=False)
        else:
            lines = hd.split("\n")
            for k_, s_ in enumerate(lines):
                sh.text(cxh, ytop - hh / 2 + (len(lines) - 1) * 2.0 - 4.0 * k_, s_, size=E.S35, track=False)
        xx += wcol
    rows = [("", "", "", "", "", "", "", False),
            ("", "", "", "", "Документация", "", "", True),
            ("", "", "", "", "", "", "", False),
            ("A3", "", "", C_ANT + "СБ", "Сборочный чертёж", "", "", False),
            ("", "", "", "", "", "", "", False),
            ("", "", "", "", "Детали", "", "", True),
            ("", "", "", "", "", "", "", False),
            ("A3", "", "1", C_PCB, "Плата печатная", "1", "", False),
            ("", "", "", "", "", "", "", False),
            ("", "", "", "", "Прочие изделия", "", "", True),
            ("", "", "", "", "", "", "", False),
            ("", "", "2", "", "Соединитель коаксиальный", "1", "тип не", False),
            ("", "", "", "", "SMA (розетка) торцевой,", "", "выбран", False),
            ("", "", "", "", "50 Ом, под плату 1,5 мм", "", "", False)]
    for r, row in enumerate(rows):
        yc = ytop - hh - r * rh - rh / 2
        fmt_, zone, pos_, cd, name, qty, note, head = row
        xx = x0
        for c_, (wcol, s_) in enumerate(zip(SPEC_W, [fmt_, zone, pos_, cd, name, qty, note])):
            if s_:
                if c_ in (3, 4) and not head:
                    sz = min(E.S35, (wcol - 3) / (E.cw(1.0) * max(len(s_), 1)))
                    sh.text(xx + 1.5, yc, s_, ha="left", size=sz, track=False)
                else:
                    sz = min(E.S35, (wcol - 1.5) / (E.cw(1.0) * max(len(s_), 1)))
                    sh.text(xx + wcol / 2, yc, s_, size=sz, track=False)
                    if head:
                        wt = E.cw(E.S35) * len(s_)
                        sh.line((xx + wcol / 2 - wt / 2, yc - 2.2), (xx + wcol / 2 + wt / 2, yc - 2.2), E.LW_THIN,
                                track=False)
            xx += wcol
    pk.add(sh, C_ANT, "Антенна плоскостная. Спецификация", "A4", "", kind="Спецификация")


# ======================================================================== лист 1 платы: верхний слой
def tt_pcb():
    return [
        "*Размер для справок.",
        "Материал основания - стеклотекстолит фольгированный FR4 (Tg 135): толщина диэлектрика 1,5%sмм, фольга медная "
        "35%sмкм с двух сторон (общая толщина около 1,57%sмм)." % (NB, NB, NB),
        "Класс точности 3 по ГОСТ Р 53429-2009.",
        "Проводящий рисунок выполнять по файлам фотошаблонов %s_Top.gtl (верхний слой), %s_Bot.gbl (нижний слой), "
        "контур платы - по файлу %s_Contour.gko. Начало координат - левый нижний угол платы на главном виде." %
        (BOARD, BOARD, BOARD),
        "Кромки раскрыва - ломаные линии по вершинам таблицы (лист 2), левая кромка симметрична правой относительно "
        "оси X = 80.",
        "Предельные отклонения размеров элементов проводящего рисунка - по ГОСТ Р 53429-2009 для класса точности 3, "
        "координат вершин кромок раскрыва ±0,1%sмм." % NB,
        "Медь верхнего слоя выходит на все кромки платы, медь нижнего слоя - на кромку Y = 0. Контур фрезеровать "
        "по меди, заусенцы удалить.",
        "Отверстий нет.",
        "Покрытие открытой меди - иммерсионное золото или горячее лужение. Паяльную маску и маркировку не наносить.",
        "Проводящий рисунок показан штриховкой. Нижний слой - лист 2."]


def sheet_pcb1(pk):
    sh = E.Sheet("A3", title="Плата печатная", code=C_PCB, material=MAT, scale="1:1", mass=K.kg(MASS), sheet="1",
                 sheets="2")
    ox, oy = 45.0, 40.0
    tr = K.T(ox, oy, 1.0)
    K.outline(sh, tr, [(0, 0), (W, 0), (W, L), (0, L)])
    K.copper(sh, tr, [TOP], hatch="////")
    K.axis(sh, tr(XA, -5), tr(XA, L + 4))
    K.hd(sh, tr(0, 0), tr(XA, 0), oy - 10, fm(XA))
    K.hd(sh, tr(0, 0), tr(W, 0), oy - 20, fm(W) + "±0,2")
    K.vd(sh, tr(0, 0), tr(0, L), ox - 14, fm(L, 3) + "±0,2")
    K.hd(sh, tr(XA - g.WA / 2, L), tr(XA + g.WA / 2, L), oy + L + 9, fm(g.WA))
    K.dmark(sh, tr(XA, 31.0), 33.0, "А", (ox + 128, oy + 100))
    # вид слева (толщина) и стрелка вида Б
    xl = ox + W + 17
    sh.rect(xl, oy, T_TOT, L)
    K.hd(sh, (xl, oy + L), (xl + T_TOT, oy + L), oy + L + 16, fm(T_TOT, 2) + "*")
    ya = oy + 150
    sh.line((xl - 11, ya), (xl - 1.2, ya), E.LW_THIN, track=False)
    sh.arrow((xl - 0.7, ya), (1, 0), L=3.5, Wd=1.3)
    sh.text(xl - 7.5, ya + 4.5, "Б", size=E.S50)
    # выносной элемент А (2:1): щель и резонатор
    k = 2.0
    x0w, x1w, y0w, y1w = XA - 13.0, XA + 20.0, -2.0, 63.0
    sx, sy = 252.0, 148.0
    tra = K.T(sx - k * x0w, sy - k * y0w, k)
    m0 = K.mark(sh)
    K.outline(sh, tra, [(0, 0), (W, 0), (W, L), (0, L)])
    K.copper(sh, tra, [TOP], hatch="////")
    w_, h_ = (x1w - x0w) * k, (y1w - y0w) * k
    K.clip_frame(sh, m0, sx, sy, w_, h_, inside_board(tra, k))
    K.axis(sh, tra(XA, -1.0), tra(XA, y1w + 2.5))
    cc = tra(XA, g.YC)
    sh.line((cc[0] - g.RC * k - 3, cc[1]), (cc[0] + g.RC * k + 3, cc[1]), E.LW_THIN, ls=E.LS_CENTER, track=False)
    sh.diam(cc, g.RC * k, 35.0, "⌀" + fm(2 * g.RC))
    K.vd(sh, tra(x0w, 0), tra(XA - g.RC, g.YC), sx - 7, fm(g.YC, 1))
    K.vd(sh, tra(x0w, 0), tra(XA - g.S / 2, g.Y0), sx - 16, fm(g.Y0))
    ys = 50.0
    K.hd(sh, tra(XA - g.S / 2, ys), tra(XA + g.S / 2, ys), tra(0, ys)[1] + 0.001, fm(g.S))
    E.view_label(sh, sx + w_ / 2, sy + h_ + 8, "А", "2:1")
    # параметры кромки раскрыва
    rows = [["Ось раскрыва (ось щели) X", "80"],
            ["Начало раскрыва Y₀", fm(g.Y0)],
            ["Длина раскрыва Lт", fm(g.LT, 3)],
            ["Ширина щели s", fm(g.S, 4)],
            ["Ширина раскрыва у кромки Y = %s" % fm(L, 3), fm(g.WA, 3)],
            ["Коэффициент раскрыва R, 1/мм", fm(g.RR, 4)],
            ["c₁", fm(g.C1, 6)],
            ["c₂", fm(g.C2, 6)]]
    tx = 323.0
    yb = sh.table(tx, 279, ["Параметр кромки раскрыва, мм", "Значение"], rows, [64, 25], h=6.0)
    lines = ["Правая кромка: X = 80 + c₁·exp(R·(Y - Y₀)) + c₂,",
             "Y₀ ≤ Y ≤ %s; левая кромка - симметрично." % fm(L, 3),
             "На плате кромка - ломаная по %d вершинам (лист 2)," % g.N_TAPER,
             "c₁ = (Wa/2 - s/2)/(exp(R·Lт) - 1), c₂ = s/2 - c₁."]
    for i, s in enumerate(lines):
        sh.text(tx, yb - 6 - 5 * i, s, ha="left", size=E.S25)
    sh.tnotes(tt_pcb(), x=234, y=66, width=178)
    pk.add(sh, C_PCB, "Плата печатная", "A3", "1:1", "1", "2", kind="Плата_лист1")


# ======================================================================== лист 2 платы: нижний слой
def sheet_pcb2(pk):
    sh = E.Sheet("A3", code=C_PCB, sheet="2", form="2a")
    kb = 0.5
    ox2, oy2 = 30.0, 150.0
    trb = K.T(ox2, oy2, kb, mirror_w=W)
    K.outline(sh, trb, [(0, 0), (W, 0), (W, L), (0, L)])
    K.copper(sh, trb, [BOT], hatch="\\\\\\\\")
    K.axis(sh, trb(XA, -3), trb(XA, L + 3))
    E.view_label(sh, ox2 + W * kb / 2, oy2 + L * kb + 9, "Б", "1:2")
    K.hd(sh, trb(0, 0), trb(XLB, 0), oy2 - 8, fm(XLB))
    K.dmark(sh, trb(76.0, 33.0), 21.0, "В", (ox2 + W * kb + 10, oy2 + 70))
    # выносной элемент В (2:1): вид со стороны нижнего слоя
    k = 2.0
    X0, X1, Y0w, Y1w = 46.0, 116.0, -2.0, 66.0
    sx, sy = 140.0, 128.0
    tre = K.T(sx - k * (W - X1), sy - k * Y0w, k, mirror_w=W)
    m0 = K.mark(sh)
    K.outline(sh, tre, [(0, 0), (W, 0), (W, L), (0, L)])
    K.copper(sh, tre, [BOT], hatch="\\\\\\\\")
    w_, h_ = (X1 - X0) * k, (Y1w - Y0w) * k
    K.clip_frame(sh, m0, sx, sy, w_, h_, inside_board(tre, k))
    K.axis(sh, tre(XA, -5.0), tre(XA, Y1w + 1.0))
    E.view_label(sh, sx + w_ / 2, sy + h_ + 18, "В", "2:1")
    hw, h2, h1 = g.W / 2, g.W2 / 2, g.W1 / 2
    yS2, yS1, yL = g.LP, g.LP + g.L2, g.YS0
    K.hd(sh, tre(XLB - hw, 1.5), tre(XLB + hw, 1.5), tre(0, 1.5)[1] + 0.001, fm(g.W))
    K.hd(sh, tre(XLB - h2, 20.0), tre(XLB + h2, 20.0), tre(0, 20.0)[1] + 0.001, fm(g.W2))
    K.hd(sh, tre(XLB - h1, 40.7), tre(XLB + h1, 40.7), tre(0, 40.7)[1] + 0.001, fm(g.W1, 2))
    K.hd(sh, tre(XLB - hw, 48.5), tre(XLB + hw, 48.5), tre(0, 48.5)[1] + 0.001, fm(g.W))
    xm = XA - 8.0
    K.vd(sh, tre(xm, g.YX - hw), tre(xm, g.YX + hw), tre(xm, 0)[0] + 0.001, fm(g.W))
    xr = sx + w_ + 9
    K.vd(sh, tre(XLB + hw, 0), tre(XLB + h2, yS2), xr, fm(g.LP), tpos=-0.9)
    K.vd(sh, tre(XLB + h2, yS2), tre(XLB + h1, yS1), xr, fm(g.L2))
    K.vd(sh, tre(XLB + h1, yS1), tre(XLB + h1, yL), xr, fm(g.L1))
    ytop = g.YX + hw
    K.vd(sh, tre(XLB + hw, 0), tre(XLB - hw + g.CH, ytop), xr + 10, fm(ytop))
    K.hd(sh, tre(XLB - hw, ytop), tre(XLB - hw + g.CH, ytop), tre(0, ytop)[1] + 8, fm(g.CH, 3) + "×45°")
    sh.line(tre(XLB - hw, ytop - g.CH), tre(XLB - hw, ytop), E.LW_THIN, track=False)
    K.hd(sh, tre(XLB, 0), tre(XA, 0), sy - 10, fm(XA - XLB))
    K.hd(sh, tre(XA, Y1w), tre(XEB, g.YX), sy + h_ + 6, fm(g.XE))
    cs = tre(XEB, g.YX)
    a_half = g.AST / 2
    radius_dim(sh, cs, g.RS * k, 205.0, "R" + fm(g.RS), ext=9.0)
    angle_dim(sh, cs, g.RS * k * 0.58, 180.0 - a_half, 180.0 + a_half, fm(g.AST, 1) + "°", tdist=3.4, rot=90)
    rows = []
    for i in range(20):
        r = []
        for j in range(3):
            m = i + 20 * j
            r += [str(m + 1), f3(g.YS[m]), f3(g.XS_T[m] + XA)]
        rows.append(r)
    sh.table(26, 133, ["№", "Y", "X"] * 3, rows, [7, 15, 15] * 3, h=5.0,
             title="Вершины правой кромки раскрыва, мм")
    notes = ["Вид Б - нижний слой, вид со стороны нижнего слоя.",
             "Ось X = 80 - ось щели верхнего слоя.",
             "Стык линии и шлейфа - по пересечению",
             "кромок шлейфа с кромками линии.",
             "Таблица - вершины правой кромки",
             "раскрыва верхнего слоя (лист 1), X от",
             "левой кромки платы на главном виде;",
             "вершины соединять прямыми, левая",
             "кромка симметрична относительно X = 80."]
    for i, s in enumerate(notes):
        sh.text(318, 120 - 5 * i, s, ha="left", size=E.S25)
    pk.add(sh, C_PCB, "Плата печатная", "A3", "", "2", "2", kind="Плата_лист2")


# ======================================================================== сборочный чертёж
def tt_sb():
    return [
        "*Размеры для справок. Соединитель поз. 2 показан условно, тип не выбран; размер %s* дан для "
        "соединителя с вылетом %s%sмм за торец платы." % (fm(L + SMA_OUT, 1), fm(SMA_OUT, 1), NB),
        "Соединитель поз. 2 установить на торец платы Y = 0 по оси полосковой линии: центральный контакт - на "
        "полосковую линию нижнего слоя, выводы корпуса со стороны верхнего слоя - на медь верхнего слоя. Выводы "
        "корпуса со стороны нижнего слоя не паять, к полосковой линии они не должны прилегать.",
        "Паять припоем ПОС 61 ГОСТ 21931-76.",
        "Коэффициент стоячей волны по напряжению %s на входе антенны в полосе частот от%s1312,5 до%s1687,5%sМГц "
        "не более 1,7 (контроль после сборки)." % (KSTU, NB, NB, NB)]


def sheet_sb(pk):
    sh = E.Sheet("A3", title="Антенна плоскостная\nСборочный чертёж", code=C_ANT + "СБ", material="",
                 scale="1:1", mass="", sheet="1", sheets="1")
    ox, oy = 50.0, 42.0
    tr = K.T(ox, oy, 1.0)
    K.outline(sh, tr, [(0, 0), (W, 0), (W, L), (0, L)])
    P = [tr(*p) for p in TOP]
    for p, q in zip(P, P[1:] + P[:1]):
        if not ((abs(p[1] - oy) < 1e-6 and abs(q[1] - oy) < 1e-6) or (abs(p[0] - ox) < 1e-6 and abs(q[0] - ox) < 1e-6) or
                (abs(p[0] - ox - W) < 1e-6 and abs(q[0] - ox - W) < 1e-6) or
                (abs(p[1] - oy - L) < 1e-6 and abs(q[1] - oy - L) < 1e-6)):
            sh.line(p, q, E.LW_THIN)
    Pb = [tr(*p) for p in BOT]
    for p, q in zip(Pb, Pb[1:] + Pb[:1]):
        if p[1] > oy + 1e-6 or q[1] > oy + 1e-6:
            sh.line(p, q, E.LW_THIN, ls=E.LS_HIDDEN, track=False)
    tr_s = lambda a, b: (ox + b, oy + a)
    K.sma_plan(sh, tr_s, XLB, legs=[(XLB - 6.8, XLB - 2.8), (XLB + 2.8, XLB + 6.8)], dash=[(XLB - 0.5, XLB + 0.5)])
    K.axis(sh, tr(XLB, -SMA_OUT - 3), tr(XLB, 66))
    K.axis(sh, tr(XA, -5), tr(XA, L + 4))
    K.hd(sh, tr(0, L), tr(W, L), oy + L + 9, fm(W) + "*")
    K.vd(sh, tr(W, 0), tr(W, L), ox + W + 10, fm(L, 3) + "*")
    # габарит с условным соединителем и установочный размер соединителя
    K.vd(sh, tr(XLB - K.SMA_BD / 2, -SMA_OUT), tr(0, L), ox - 20, fm(L + SMA_OUT, 1) + "*")
    K.hd(sh, tr(0, 0), tr(XLB, -SMA_OUT), oy - SMA_OUT - 18, fm(XLB))
    K.posn(sh, tr(18, 170), (ox - 8, oy + 190), 1, right=False)
    K.posn(sh, tr(XLB + 2, -5), (ox + XLB + 18, oy - 20), 2)
    ya = oy + 6
    sh.line((ox - 12, ya), (ox - 1.2, ya), E.LW_THIN, track=False)
    sh.arrow((ox - 0.7, ya), (1, 0), L=3.5, Wd=1.3)
    sh.text(ox - 8, ya + 4.5, "А", size=E.S50)
    # вид А (4:1): ребро платы у соединителя (без повторных номеров позиций)
    kA = 4.0
    ax0, az0 = 300.0, 190.0
    trA = lambda X, Z: (ax0 + kA * Z, az0 + kA * X)
    K.sma_edge(sh, trA, T_TOT, center=T_TOT / 2)
    Yb = 10.0
    for p_, q_ in (((0, 0), (Yb, 0)), ((0, T_TOT), (Yb, T_TOT)), ((0, 0), (0, T_TOT))):
        sh.line(trA(*p_), trA(*q_), E.LW_MAIN)
    wv = K.wavy(trA(Yb, -0.8), trA(Yb, T_TOT + 0.8), amp=0.5, per=5)
    for i in range(len(wv) - 1):
        sh.line(tuple(wv[i]), tuple(wv[i + 1]), E.LW_THIN, track=False)
    K.axis(sh, trA(-SMA_OUT - 3, T_TOT / 2), trA(Yb + 3, T_TOT / 2))
    E.view_label(sh, trA(Yb, T_TOT / 2)[0], trA(Yb + 3, 0)[1] + 12, "А", "4:1")
    sh.tnotes(tt_sb(), x=234, y=66, width=178)
    pk.add(sh, C_ANT + "СБ", "Антенна плоскостная. Сборочный чертёж", "A3", "1:1", kind="Сборочный_чертёж")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    import libpath
    d3 = libpath.pkg_dir(NAME) / "03_Чертежи"
    import os
    if not os.environ.get("ESKD_OUT"):
        old = sorted(d3.glob("ЕСКД_*"))
        if old:
            REMOVED.parent.mkdir(parents=True, exist_ok=True)
            with open(REMOVED, "a", encoding="utf-8") as fh:
                for p in old:
                    fh.write("%s\n" % p)
            for p in old:
                p.unlink()
    pk = Pkg(NAME, C_ANT, "антенна плоскостная Вивальди L-диапазона (вариант 20), экспоненциальный раскрыв, "
                          "плата FR4 160 x 223,105 x 1,5 мм")
    sheet_spec(pk)
    sheet_sb(pk)
    sheet_pcb1(pk)
    sheet_pcb2(pk)
    bad = pk.close()
    pk.readme([(C_ANT, "Антенна плоскостная. Спецификация", "A4", 1, ""),
               (C_ANT + "СБ", "Антенна плоскостная. Сборочный чертёж", "A3", 1, "1:1, вид А 4:1"),
               (C_PCB, "Плата печатная (ГОСТ 2.417)", "A3", 2, "1:1, выносной элемент А 2:1, вид Б 1:2, "
                                                       "выносной элемент В 2:1")],
              extra=["%s.dxf - контур (OUTLINE), медь верхнего (TOP) и нижнего (BOTTOM) слоёв 1:1 в координатах "
                     "платы (X от левой кромки, Y от торца входа; в модели CST x = X - 80, y = Y), для завода/станка."
                     % BOARD],
              visual_files=["Наглядный_чертёж.pdf - 2 листа: общий вид и состав, параметрическое описание раскрыва "
                            "и узел питания", "Наглядный_лист1.png, Наглядный_лист2.png - те же листы в PNG"],
              notes=["Геометрия - C:\\WORK\\viv20\\pkg\\geom20.py: те же точки, что в итоговой модели CST (кромка "
                     "раскрыва - ломаная по 60 вершинам экспоненты, шлейф - 25 точек дуги, стык линии и шлейфа "
                     "заполнен) и в файлах фотошаблонов.",
                     "Стык линии и вершины радиального шлейфа заполнен медью (в исходной модели была перемычка "
                     "0,024 мм, изготовить нельзя; добавлено 1,65 мм2 меди). Итоговая модель CST пакета построена так же "
                     "и пересчитана: K_стU в полосе ТЗ не более 1,385.",
                     "Допуски: контур ±0,2, вершины кромки ±0,1, проводящий рисунок - по ГОСТ Р 53429-2009 для класса "
                     "точности 3. Приняты по правилам оформления пакетов, а не по расчёту чувствительности (он не "
                     "выполнялся).",
                     "Толщина: 1,5 мм - толщина диэлектрика (как в модели), с фольгой около 1,57 мм.",
                     "Соединитель SMA - покупной, тип в исходных данных не задан и в модели не учитывался; изображён "
                     "условно, вылет 9,6 мм и габарит 232,7* - для условного соединителя.",
                     "K_стU ≤ 1,7 в ТТ сборочного чертежа - требование ТЗ варианта 20 (расчёт 1,385 в полосе).",
                     "17.11.2026 после рецензии добавлена спецификация (лист ЕСКД_01), листы перенумерованы; прежние "
                     "файлы ЕСКД_* записаны в C:\\WORK\\gost_redo\\viv20\\removed_files.txt."])
    print("ИТОГО check:", bad)

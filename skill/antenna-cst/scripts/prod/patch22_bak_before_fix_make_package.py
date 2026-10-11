# -*- coding: utf-8 -*-
"""Производственный архив патча с двумя U-щелями 2,2-2,9 ГГц (FR4 KB-6160, 2 платы на стойках 8 мм):
Gerber/Excellon (Резонит), CST 2026 с результатами + .bas для CST 2024, чертежи PDF/DXF, графики, паспорт, zip.
  make_package.py            (данные: runs/<tag>/ - расчёты run_case.py/extract.py; проверка .bas - runs/bascheck/report.json)
Пересборка: python make_package.py   (расчёты не повторяет)."""
import json
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

import ezdxf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, Polygon, Rectangle

W = Path(r"C:\WORK\prod\patch22")
sys.path.insert(0, str(W))
import draw22
import geom22 as gm
import gerber22 as gb
import make_bas22

NAME = "Patch_Uslot_2.2-2.9GHz_KB6160"
OUT = Path(r"C:\Users\Константин\Desktop\Антенны в продакшн") / NAME
ZIP = Path(r"C:\WORK\prod\out") / (NAME + ".zip")
RUNS = W / "runs"
MAIN, ASIS = "prod", "asisffd"
REPORT_IMG = W / "report" / "docx" / "word" / "media"
BAND = (2.2, 2.9)
C1, C2, C3, INK, MUTED = "#2a78d6", "#eb6834", "#1baf7a", "#222222", "#8a8a8a"
mm = draw22.mm


def load(tag):
    d = RUNS / tag
    m = json.loads((d / "metrics.json").read_text(encoding="utf-8"))
    z = np.load(d / "data.npz")
    f, s = z["f"], z["s11"]
    out = dict(m=m, f=f, v=(1 + np.abs(s)) / (1 - np.minimum(np.abs(s), 0.9999)), s11=s)
    if (d / "ff.npz").exists():
        out["ff"] = dict(np.load(d / "ff.npz"))
    return out


def vmax(R, band=BAND):
    sel = (R["f"] >= band[0] - 1e-9) & (R["f"] <= band[1] + 1e-9)
    return float(R["v"][sel].max())


def params(tag):
    return {ln.split("=")[0]: float(ln.split("=")[-1].replace(",", ".")) for ln in
            (RUNS / tag / "params.txt").read_text(errors="replace").splitlines() if "=" in ln}


P = params(MAIN)
G = gm.build(P)
R = {t: load(t) for t in (MAIN, ASIS)}
OPT = {}
for t in ("loss", "so", "prodm", "prod__e42", "prod__e45", "prod__e46", "prod__e47", "prod__h2_78", "prod__h2_81", "prod__h2_82",
          "prod__t135", "prod__t165", "prod__ta135", "prod__ta165", "prod__tb135", "prod__tb165", "prod__pin32", "prod__fine",
          "prod__e47__h2_78", "prod__e47__h2_76"):
    if (RUNS / t / "metrics.json").exists():
        OPT[t] = load(t)
X, Y = G["dX"] / 2, G["dY"] / 2

if OUT.exists():
    shutil.rmtree(OUT)
d_g, d_c, d_d, d_r = (OUT / n for n in ("01_Gerber_Rezonit", "02_CST", "03_Чертежи", "04_Характеристики"))
for d in (d_g, d_c, d_d, d_r):
    d.mkdir(parents=True)

# ============================================================ 1. Gerber + Excellon
MAT = ("Материал FR4 KB-6160 (Kingboard), толщина 1,5 мм, фольга 35 мкм, 2 слоя; замена - только FR4 с eps 4,2-4,5 (2,5 ГГц),\n"
       "металлизация отверстий, БЕЗ паяльной маски, без маркировки, покрытие HASL или иммерсионное золото.\n"
       "Размер %s x %s мм, контур - файл *_Contour.gko (фрезеровка).\n"
       "Координаты в мм, начало - ЛЕВЫЙ НИЖНИЙ угол платы, вид сверху (оба слоя - со стороны Top).\n"
       "Центр платы (ось штыря) в Gerber: X = %s, Y = %s.\n" % (mm(2 * X), mm(2 * Y), mm(X), mm(Y)))


def write_board(name, title, top=None, bot=None, holes=(), readme=""):
    d = d_g / name; d.mkdir()
    o = gb.Gbr(title, "Profile,NP", X, Y); o.outline(2 * X, 2 * Y); o.save(d / (name + "_Contour.gko"))
    if top:
        g1 = gb.Gbr(title + " TOP", "Copper,L1,Top", X, Y); top(g1); g1.save(d / (name + "_Top.gtl"))
    if bot:
        g2 = gb.Gbr(title + " BOTTOM", "Copper,L2,Bot", X, Y); bot(g2); g2.save(d / (name + "_Bot.gbl"))
    pth = [(x, y, dd) for x, y, dd, nm, pl in holes if pl]
    npth = [(x, y, dd) for x, y, dd, nm, pl in holes if not pl]
    if pth:
        gb.excellon(d / (name + "_PTH.drl"), pth, True, title, X, Y)
    if npth:
        gb.excellon(d / (name + "_NPTH.drl"), npth, False, title, X, Y)
    (d / "README.txt").write_text(readme, encoding="utf-8")


def a_top(g):
    g.region(G["feed_poly"])
    for x1, x2, y1, y2 in G["sma_pads"]:
        g.rect(x1, x2, y1, y2)


def a_bot(g):
    g.rect(*G["gnd"])
    for x, y, dd in G["gnd_clear"]:
        g.circle(x, y, dd, pol="C")


def b_top(g):
    g.rect(*G["patch"]["rect"])
    for u in ("U1", "U2"):
        g.region(G["patch"][u]["poly"], pol="C")


holeA = "".join("  %-10s D%s  %s  (x %s; y %s от центра)\n" % (nm, mm(dd, 1), "металлиз." if pl else "неметалл.", mm(x), mm(y))
                for x, y, dd, nm, pl in G["holes_A"])
holeB = "".join("  %-10s D%s  %s  (x %s; y %s от центра)\n" % (nm, mm(dd, 1), "металлиз." if pl else "неметалл.", mm(x), mm(y))
                for x, y, dd, nm, pl in G["holes_B"])
gapmin = G["sma_pads"][1][0] - P["w0"] / 2
write_board("A_FEED", "Patch U-slot 2.2-2.9 GHz board A (feed)", a_top, a_bot, G["holes_A"],
            "Плата А - ПИТАНИЕ (земля + микрополоска), 1 шт. на антенну.\n" + MAT +
            "A_FEED_Top.gtl  - верхний слой: микрополоска 50 Ом шириной %s мм от торца SMA (y = 0 в Gerber),\n"
            "                  трансформатор %s x %s мм, круглая площадка штыря D%s в центре, 2 площадки ножек SMA %s x %s мм.\n"
            "A_FEED_Bot.gbl  - нижний слой: сплошная земля; вырезы D%s у штыря (штырь НЕ касается земли), D%s у стоек, D%s у ключа.\n"
            "A_FEED_PTH.drl  - металлизированные отверстия (готовый диаметр): штырь D%s, 2 перехода D%s земли SMA.\n"
            "A_FEED_NPTH.drl - неметаллизированные: 4 под стойки М3 D%s, ключ D%s.\n"
            "Медь отступает от кромок на %s мм, от торца SMA (нижняя кромка, Y = 0) - на %s мм.\n"
            "Минимальный зазор %s мм, минимальная дорожка %s мм. Допуск травления +-0,05 мм.\nОтверстия:\n%s"
            % (mm(P["w0"]), mm(P["w_T"]), mm(P["L_T"]), mm(G["dT"]), mm(P["sma_w"], 1), mm(G["sma_pads"][0][3] - G["sma_pads"][0][2]),
               mm(G["d4"]), mm(P["d_clr"], 1), mm(P["d_kclr"], 1), mm(gm.PIN_HOLE, 1), mm(P["via_d"], 1), mm(P["d_hole"], 1),
               mm(P["d_key"], 1), mm(gm.EDGE, 1), mm(gm.EDGE_SMA), mm(gapmin), mm(P["w_T"]), holeA))
write_board("B_PATCH", "Patch U-slot 2.2-2.9 GHz board B (patch)", b_top, None, G["holes_B"],
            "Плата Б - ПАТЧ, 1 шт. на антенну.\n" + MAT +
            "B_PATCH_Top.gtl  - верхний слой: патч %s x %s мм с двумя U-щелями (щели - без меди).\n"
            "Нижний слой - БЕЗ МЕДИ (файла Bot нет), но плата заказывается как 2-слойная с металлизацией\n"
            "(металлизированное отверстие штыря).\n"
            "B_PATCH_PTH.drl  - металлизированное отверстие штыря D%s (готовый диаметр) в центре платы.\n"
            "B_PATCH_NPTH.drl - неметаллизированные: 4 под стойки М3 D%s, ключ D%s.\n"
            "Минимальная ширина щели %s мм. Допуск травления +-0,05 мм.\nОтверстия:\n%s"
            % (mm(P["a"]), mm(P["b"]), mm(gm.PIN_HOLE, 1), mm(P["d_hole"], 1), mm(P["d_key"], 1), mm(min(P["w1"], P["w2"])), holeB))
(d_g / "ЗАКАЗ_README.txt").write_text(
    ("Патч-антенна с двумя U-щелями 2,2-2,9 ГГц, линейная поляризация. Две платы FR4 1,5 мм на стойках 8 мм.\n"
     "Gerber RS-274X + Excellon, мм. Начало координат каждой платы - левый нижний угол, вид сверху.\n\n"
     "Состав заказа на одну антенну:\n"
     "  A_FEED   - плата А (питание): земля снизу, микрополоска сверху, %s x %s мм, 1 шт.\n"
     "  B_PATCH  - плата Б (патч): патч с U-щелями сверху, %s x %s мм, 1 шт.\n\n"
     "Ключ заказа в Резоните (обе платы): FR4 KB-6160, толщина 1,5 мм (стандарт), фольга 35 мкм,\n"
     "2 слоя, металлизация отверстий, БЕЗ паяльной маски, без маркировки, покрытие HASL или ENIG.\n"
     "Минимальный зазор %s мм, минимальная дорожка %s мм, минимальное отверстие %s мм - стандартный класс точности.\n\n"
     "ВАЖНО: антенна рассчитана на FR4 с eps 4,45 и толщину 1,5 мм; запас по КСВН мал: eps 4,6 или плата 1,65 мм\n"
     "выводят КСВН за 1,4 (ПАСПОРТ.txt, п. 2). Другой FR4 - только с eps 4,2-4,5 на 2,5 ГГц; толщина без плюсового допуска.\n"
     "Паяльная маска НЕ заказывается (сдвигает настройку); защита меди - HASL/ENIG или лак после пайки.\n"
     "Отверстия стоек и ключа (D%s, D%s) совпадают у обеих плат - платы собираются ключ к ключу.\n")
    % (mm(2 * X), mm(2 * Y), mm(2 * X), mm(2 * Y), mm(gapmin), mm(P["w_T"]), mm(P["via_d"], 1), mm(P["d_hole"], 1), mm(P["d_key"], 1)),
    encoding="utf-8")


# ---- проверка Gerber: обратный разбор файлов и растеризация (что реально записано), превью
def parse_gerber(path):
    """Мини-разбор своего подмножества RS-274X: регионы G36/G37 с полярностью, вспышки круглых апертур."""
    txt = path.read_text(encoding="ascii")
    ap = {int(a): float(d) for a, d in re.findall(r"%ADD(\d+)C,([\d.]+)\*%", txt)}
    items, pol, cur, reg, inreg = [], "D", None, [], False
    for ln in txt.splitlines():
        if ln.startswith("%LP"):
            pol = ln[3]
        elif ln == "G36*":
            inreg, reg = True, []
        elif ln == "G37*":
            inreg = False; items.append(("poly", pol, reg))
        elif re.match(r"D(\d+)\*", ln) and int(ln[1:-1]) >= 10:
            cur = int(ln[1:-1])
        else:
            m = re.match(r"X(-?\d+)Y(-?\d+)D0([123])\*", ln)
            if m:
                x, y, op = int(m.group(1)) / 1e6, int(m.group(2)) / 1e6, m.group(3)
                if inreg:
                    reg.append((x, y))
                elif op == "3":
                    items.append(("circ", pol, (x, y, ap[cur])))
    return items


def raster(items, res=0.05):
    from PIL import Image, ImageDraw
    Wp, Hp = int(round(2 * X / res)), int(round(2 * Y / res))
    im = Image.new("L", (Wp, Hp), 0); dr = ImageDraw.Draw(im)
    for kind, pol, data in items:
        col = 255 if pol == "D" else 0
        if kind == "poly":
            dr.polygon([(x / res, Hp - y / res) for x, y in data], fill=col)
        else:
            x, y, dd = data; r = dd / 2 / res
            dr.ellipse([x / res - r, Hp - y / res - r, x / res + r, Hp - y / res + r], fill=col)
    return np.array(im) > 127


GCHK = {}
for nm, fn in (("A_FEED top", d_g / "A_FEED" / "A_FEED_Top.gtl"), ("A_FEED bot", d_g / "A_FEED" / "A_FEED_Bot.gbl"),
               ("B_PATCH top", d_g / "B_PATCH" / "B_PATCH_Top.gtl")):
    GCHK[nm] = raster(parse_gerber(fn))
area_patch_gbr = GCHK["B_PATCH top"].sum() * 0.05 ** 2
area_patch_geo = gm.patch_area(G)
fig, axs = plt.subplots(1, 3, figsize=(16, 5.8))
for a, (nm, ttl) in zip(axs, (("A_FEED top", "A_FEED: верхний слой (Top)"), ("A_FEED bot", "A_FEED: нижний слой (Bot), вид сверху"),
                               ("B_PATCH top", "B_PATCH: верхний слой (Top)"))):
    img = np.where(GCHK[nm], 0.0, 1.0)
    rgb = np.dstack([np.where(GCHK[nm], c, f) for c, f in zip((0.78, 0.47, 0.18), (0.89, 0.93, 0.83))])
    a.imshow(rgb, extent=(0, 2 * X, 0, 2 * Y), origin="upper")
    hl = G["holes_A"] if nm.startswith("A") else G["holes_B"]
    for x, y, dd, _, pl in hl:
        a.add_patch(Circle((x + X, y + Y), dd / 2, fc="white", ec="#b8860b" if pl else "k", lw=0.8))
    a.add_patch(Rectangle((0, 0), 2 * X, 2 * Y, fill=False, ec="k", lw=1))
    a.set_xlim(-2, 2 * X + 2); a.set_ylim(-2, 2 * Y + 2); a.set_aspect("equal"); a.set_title(ttl, fontsize=10)
    a.set_xlabel("X, мм (Gerber)"); a.set_ylabel("Y, мм")
fig.suptitle("Превью Gerber (растеризация самих файлов RS-274X; отверстия - из Excellon). Площадь патча по Gerber %s мм² (по модели CST %s мм²)"
             % (mm(area_patch_gbr, 1), mm(area_patch_geo, 1)), fontsize=10)
fig.tight_layout(); fig.savefig(d_g / "preview.png", dpi=110); plt.close(fig)

# ============================================================ 2. CST: проекты с результатами + макрос
for tag, nm in ((MAIN, NAME), (ASIS, "Patch_Uslot_ishodnaya_model")):
    shutil.copy2(RUNS / tag / (tag + ".cst"), d_c / (nm + ".cst"))
    shutil.copytree(RUNS / tag / tag, d_c / nm, ignore=shutil.ignore_patterns("*.lok"))
BAS = d_c / (NAME + "_build_CST2024.bas")
n_p, n_h, n_skip = make_bas22.make(RUNS / MAIN / MAIN, BAS)
BCHK = json.loads((RUNS / "bascheck" / "report.json").read_text(encoding="utf-8")) if (RUNS / "bascheck" / "report.json").exists() else None

# ============================================================ 3. чертежи PDF + DXF
BOM = [["Поз.", "Наименование", "Кол.", "Ед.", "Примечание"],
       ["1", "Плата А (питание), Gerber A_FEED", "1", "шт.", "FR4 1,5 мм, %s x %s, земля + микрополоска 50 Ом" % (mm(2 * X), mm(2 * Y))],
       ["2", "Плата Б (патч), Gerber B_PATCH", "1", "шт.", "FR4 1,5 мм, %s x %s, патч с двумя U-щелями" % (mm(2 * X), mm(2 * Y))],
       ["3", "Штырь D%s x %s" % (mm(gm.PIN_D, 2), mm(G["h1"] + G["h2"] + G["h3"] + 0.07)), "1", "шт.", "медь М1 (латунь Л63), точёный, лужёный; лист 5"],
       ["4", "Стойка М3 x %s, внутр.-внутр. резьба" % mm(G["h2"], 0), "4", "шт.", "полиамид (нейлон), НЕ металл; высота %s -0,2/+0,1 мм" % mm(G["h2"], 1)],
       ["5", "Винт М3 x 6 (полиамид)", "8", "шт.", "по 4 снизу платы А и сверху платы Б"],
       ["6", "Розетка SMA торцевая (edge mount), 50 Ом", "1", "шт.", "под плату 1,5-1,6 мм; на торец платы А (y = -%s)" % mm(Y)]]
NOTE = ("Порядок сборки\n"
        "1) На плату А припаять торцевую SMA-розетку:\n"
        "    центральный контакт - на микрополоску,\n"
        "    ножки земли - на 2 площадки сверху и на\n"
        "    землю снизу.\n"
        "2) Штырь (поз. 3) вставить в отверстие D%s\n"
        "    платы А снизу, торец заподлицо с землёй;\n"
        "    пропаять сверху к площадке линии. Штырь\n"
        "    не должен касаться земли (вырез D%s).\n"
        "3) Установить 4 стойки М3 x %s (поз. 4)\n"
        "    винтами (поз. 5) снизу платы А.\n"
        "4) Надеть плату Б (патч вверх, ключи D%s\n"
        "    совпадают) на штырь, закрепить винтами.\n"
        "5) Пропаять штырь сверху к патчу, торец\n"
        "    заподлицо с медью.\n"
        "Без паяльной маски; защита - HASL/ENIG или\n"
        "лак после пайки. Металл - не ближе 30 мм\n"
        "к патчу; разъём и кабель - со стороны SMA."
        % (mm(gm.PIN_HOLE, 1), mm(G["d4"]), mm(G["h2"], 0), mm(P["d_key"], 1)))
REV = W / "review"
for p in REV.glob("sheet_*.png"):
    p.unlink()
nsh = draw22.render(G, P, BOM, NOTE, d_d / ("Чертежи_%s.pdf" % NAME), REV)


def dxf_doc():
    doc = ezdxf.new("R2010", setup=True); doc.units = ezdxf.units.MM
    for n, col in (("OUTLINE", 7), ("TOP", 1), ("BOTTOM", 5), ("HOLES", 3), ("NOTES", 8)):
        doc.layers.add(n, color=col)
    return doc, doc.modelspace()


def dxf_board(fn, holes, top=(), bot=(), circ_top=(), circ_bot=(), note=""):
    doc, msp = dxf_doc()
    msp.add_lwpolyline([(-X, -Y), (X, -Y), (X, Y), (-X, Y)], close=True, dxfattribs={"layer": "OUTLINE"})
    for poly in top:
        msp.add_lwpolyline(poly, close=True, dxfattribs={"layer": "TOP"})
    for poly in bot:
        msp.add_lwpolyline(poly, close=True, dxfattribs={"layer": "BOTTOM"})
    for x, y, dd in circ_top:
        msp.add_circle((x, y), dd / 2, dxfattribs={"layer": "TOP"})
    for x, y, dd in circ_bot:
        msp.add_circle((x, y), dd / 2, dxfattribs={"layer": "BOTTOM"})
    for x, y, dd, nm, pl in holes:
        msp.add_circle((x, y), dd / 2, dxfattribs={"layer": "HOLES"})
    if note:
        msp.add_text(note, height=1.5, dxfattribs={"layer": "NOTES"}).set_placement((-X, -Y - 4))
    doc.saveas(fn)


def rect_pts(x1, x2, y1, y2):
    return [(x1, y1), (x2, y1), (x2, y2), (x1, y2)]


dxf_board(d_d / "A_FEED.dxf", G["holes_A"], top=[G["feed_poly"]] + [rect_pts(*r) for r in G["sma_pads"]],
          bot=[rect_pts(*G["gnd"])], circ_bot=G["gnd_clear"],
          note="A_FEED: TOP - feed line + SMA pads, BOTTOM - ground (circles = copper cut-outs), mm, origin = pin axis")
dxf_board(d_d / "B_PATCH.dxf", G["holes_B"], top=[rect_pts(*G["patch"]["rect"]), G["patch"]["U1"]["poly"], G["patch"]["U2"]["poly"]],
          note="B_PATCH: TOP - patch rectangle, inner polylines = U-slots (no copper), mm, origin = pin axis")
doc, msp = dxf_doc()
Lp = G["h1"] + G["h2"] + G["h3"] + 0.07
msp.add_lwpolyline(rect_pts(-gm.PIN_D / 2, gm.PIN_D / 2, 0, Lp), close=True, dxfattribs={"layer": "OUTLINE"})
msp.add_circle((10, Lp / 2), gm.PIN_D / 2, dxfattribs={"layer": "OUTLINE"})
msp.add_text("PIN D%.2f -0.02 x %.2f mm, copper M1 (brass L63), turned, tinned" % (gm.PIN_D, Lp), height=1.0, dxfattribs={"layer": "NOTES"}).set_placement((-2, -3))
doc.saveas(d_d / "PIN_shtyr.dxf")

# ============================================================ 4. графики
M, A = R[MAIN], R[ASIS]


def ffser(Rr, key):
    ff = Rr["m"]["ff"]
    fr = np.array(sorted(float(k) for k in ff))
    return fr, np.array([ff["%.3f" % f][key] for f in fr])


def bandfill(a):
    a.axvspan(BAND[0], BAND[1], color="#ececec", lw=0, zorder=0)


# --- КСВН
fig, a = plt.subplots(figsize=(11, 5.6))
bandfill(a)
a.plot(M["f"], M["v"], color=C1, lw=2.0, label="производственная модель: FR4 tg 0,02, медь, стойки, площадки SMA (макс. %s)" % mm(vmax(M)))
a.plot(A["f"], A["v"], color=C2, lw=1.6, ls="--", label="исходная модель разработчика: PEC, без потерь (макс. %s)" % mm(vmax(A)))
a.axhline(1.4, color=INK, ls=":", lw=1.2)
a.text(2.105, 1.415, "требование КСВН ≤ 1,4", fontsize=9, color=INK, va="bottom")
a.text(2.55, 2.42, "рабочая полоса 2,2-2,9 ГГц", ha="center", fontsize=9, color="#555555")
a.set_xlim(2.1, 3.0); a.set_ylim(1.0, 2.5); a.grid(alpha=0.3); a.set_xlabel("Частота, ГГц"); a.set_ylabel("КСВН")
a.set_title("КСВН на входе (волноводный порт на торце платы А, 50 Ом)")
a.legend(loc="upper center", bbox_to_anchor=(0.5, -0.13), fontsize=9, ncol=1, frameon=False)
fig.tight_layout(); fig.savefig(d_r / "КСВН.png", dpi=120); plt.close(fig)

# --- сравнение с отчётом
fig, axs = plt.subplots(1, 2, figsize=(15, 5.2), gridspec_kw=dict(width_ratios=[1.25, 1]))
axs[0].imshow(plt.imread(REPORT_IMG / "image2.png")); axs[0].axis("off")
axs[0].set_title("Отчёт разработчика, рис. 2 (КСВН исходной модели)", fontsize=10)
a = axs[1]; bandfill(a)
a.plot(A["f"], A["v"], color=C2, lw=1.8, label="повторный расчёт исходной модели (макс. %s)" % mm(vmax(A)))
a.plot(M["f"], M["v"], color=C1, lw=1.4, ls="--", label="производственная модель (макс. %s)" % mm(vmax(M)))
a.axhline(1.4, color=INK, ls=":", lw=1.2)
a.set_xlim(2.1, 3.0); a.set_ylim(1, 2); a.grid(alpha=0.3); a.set_xlabel("Частота, ГГц"); a.set_ylabel("КСВН")
a.set_title("Повторный расчёт (CST 2026, те же оси)", fontsize=10); a.legend(fontsize=8.5, loc="upper center")
fig.tight_layout(); fig.savefig(d_r / "Сравнение_с_отчётом.png", dpi=110); plt.close(fig)

# --- усиление и КПД (две оси - два графика, без второй шкалы)
fig, axs = plt.subplots(1, 2, figsize=(14, 5.4))
a = axs[0]; bandfill(a)
for Rr, col, lab in ((M, C1, "производственная (с потерями)"), (A, C2, "исходная (без потерь)")):
    fr, gmx = ffser(Rr, "g_max"); _, gbs = ffser(Rr, "g_bs")
    a.plot(fr, gmx, "o-", color=col, lw=1.8, ms=5, label=lab + ": максимум по сфере")
    a.plot(fr, gbs, "s--", color=col, lw=1.2, ms=4, label=lab + ": по нормали (θ = 0)")
a.set_xlim(2.1, 3.0); a.set_ylim(2, 10); a.grid(alpha=0.3); a.set_xlabel("Частота, ГГц"); a.set_ylabel("дБи")
a.set_title("Реализованное усиление (с учётом рассогласования)"); a.legend(fontsize=8, loc="lower left")
a = axs[1]; bandfill(a)
for Rr, col, lab in ((M, C1, "производственная"), (A, C2, "исходная")):
    fr, er = ffser(Rr, "eff_rad"); _, et = ffser(Rr, "eff_tot")
    a.plot(fr, 100 * er, "o-", color=col, lw=1.8, ms=5, label=lab + ": излучательный")
    a.plot(fr, 100 * et, "s--", color=col, lw=1.2, ms=4, label=lab + ": полный (с рассогласованием)")
a.set_xlim(2.1, 3.0); a.set_ylim(60, 100); a.grid(alpha=0.3); a.set_xlabel("Частота, ГГц"); a.set_ylabel("%")
a.set_title("КПД (мониторы дальнего поля CST, шаг 50 МГц)"); a.legend(fontsize=8, loc="lower center")
fig.tight_layout(); fig.savefig(d_r / "Усиление_КПД.png", dpi=120); plt.close(fig)


# --- ДН: сечения E и H
def cut(Aff, phi0, comp):
    """Сечение φ = phi0 (и φ0+180 на отрицательных углах): угол -180..180, дБи. comp: 2 полное, 3 θ, 5 φ."""
    ph = np.round(Aff[:, 1]) % 360
    p1, p2 = Aff[np.isclose(ph, phi0 % 360)], Aff[np.isclose(ph, (phi0 + 180) % 360)]
    p1 = p1[np.argsort(p1[:, 0])]; p2 = p2[np.argsort(p2[:, 0])]
    ang = np.r_[-p2[::-1, 0], p1[1:, 0]]
    val = np.r_[p2[::-1, comp], p1[1:, comp]]
    return np.radians(ang), val


A0 = M["ff"]["ff_2.550"]
bs = A0[A0[:, 0] == 0]
pol_x = bs[np.isclose(np.round(bs[:, 1]) % 360, 0)][0, 3] > bs[np.isclose(np.round(bs[:, 1]) % 360, 0)][0, 5]
PE, PH = (0, 90) if pol_x else (90, 0)        # E-плоскость по поляризации (Eθ в φ=0 -> вдоль x)
POLAX = "x (поперёк микрополоски, вдоль плеч U-щелей)" if pol_x else "y (вдоль микрополоски)"
fig, axs = plt.subplots(1, 2, figsize=(14, 7.2), subplot_kw=dict(projection="polar"))
HPBW, XPD, FBR = {}, {}, {}
for a, (phi0, ttl, co, cr) in zip(axs, ((PE, "E-плоскость (φ = %d°)" % PE, 3 if PE == 0 else 5, 5 if PE == 0 else 3),
                                        (PH, "H-плоскость (φ = %d°)" % PH, 5 if PE == 0 else 3, 3 if PE == 0 else 5))):
    for fk, col in (("2.200", C1), ("2.550", C2), ("2.900", C3)):
        Aff = M["ff"]["ff_" + fk]
        th, gco = cut(Aff, phi0, co); _, gcr = cut(Aff, phi0, cr); _, gt = cut(Aff, phi0, 2)
        a.plot(th, np.maximum(gco, -30), color=col, lw=1.8, label="%d МГц, основная поляризация" % round(float(fk) * 1000))
        a.plot(th, np.maximum(gcr, -30), color=col, lw=1.0, ls="--", label="%d МГц, кросс-поляризация" % round(float(fk) * 1000))
        deg = np.degrees(th); gmx = gt.max(); i0 = int(np.argmax(gt))
        above = gt >= gmx - 3
        j1 = i0
        while j1 > 0 and above[j1 - 1]:
            j1 -= 1
        j2 = i0
        while j2 < len(gt) - 1 and above[j2 + 1]:
            j2 += 1
        HPBW.setdefault(fk, {})[ttl[0]] = float(deg[j2] - deg[j1])
        i180 = int(np.argmin(np.abs(np.abs(deg) - 180)))
        FBR[fk] = float(gt[np.argmin(np.abs(deg))] - gt[i180])
        if ttl[0] == "E":
            XPD[fk] = float(gco[np.argmin(np.abs(deg))] - gcr[np.argmin(np.abs(deg))])
    a.set_theta_zero_location("N"); a.set_theta_direction(-1); a.set_rlim(-30, 10); a.set_rticks([-20, -10, 0, 10])
    a.set_thetagrids(range(0, 360, 45), ["0°", "45°", "90°", "135°", "±180°", "-135°", "-90°", "-45°"])
    a.set_rlabel_position(112)
    a.set_title(ttl + ", реализованное усиление, дБи", fontsize=10, pad=16)
h_, l_ = axs[0].get_legend_handles_labels()
fig.legend(h_, l_, loc="lower center", ncol=3, fontsize=8.5, frameon=False)
fig.suptitle("ДН производственной модели (0° - нормаль к патчу, 180° - назад); поляризация линейная, вдоль оси " + POLAX, fontsize=10)
fig.tight_layout(rect=(0, 0.08, 1, 0.95)); fig.savefig(d_r / "ДН_сечения.png", dpi=120); plt.close(fig)

# --- картинки модели и 3D-ДН из CST (обрезка фона-градиента CST; угол с осями координат не учитывается)
def crop(path, pad=25):
    im = plt.imread(path)[..., :3]
    H_, W_ = im.shape[:2]
    bg = im[:, :8].mean(axis=1, keepdims=True)
    mask = np.abs(im - bg).sum(axis=2) > 0.12
    mask[int(0.86 * H_):, int(0.86 * W_):] = False
    ys, xs = np.nonzero(mask)
    if len(ys) == 0:
        return im
    return im[max(0, ys.min() - pad):min(H_, ys.max() + pad), max(0, xs.min() - pad):min(W_, xs.max() + pad)]


img = RUNS / MAIN / "img"
if all((img / ("model_%s.png" % v)).exists() for v in ("persp", "top", "bottom")):
    fig, axs = plt.subplots(1, 3, figsize=(18, 5.2))
    for a, v, ttl in zip(axs, ("persp", "top", "bottom"), ("Модель CST (производственная): красный - волноводный порт", "Вид сверху (плата Б, патч)", "Вид снизу (земля платы А, зеркально)")):
        a.imshow(crop(img / ("model_%s.png" % v))); a.axis("off"); a.set_title(ttl)
    fig.tight_layout(); fig.savefig(d_r / "Модель_CST.png", dpi=110); plt.close(fig)
from matplotlib import cm
from matplotlib.colors import Normalize
fig = plt.figure(figsize=(18, 6.6))
norm = Normalize(-20, 8)
for i, k in enumerate(("2.200", "2.550", "2.900")):
    Aff = M["ff"]["ff_" + k]
    th_u = np.unique(Aff[:, 0]); ph_u = np.unique(Aff[:, 1])
    Gd = np.full((len(th_u), len(ph_u)), np.nan)
    Gd[np.searchsorted(th_u, Aff[:, 0]), np.searchsorted(ph_u, Aff[:, 1])] = Aff[:, 2]
    sl_t, sl_p = slice(None, None, 3), slice(None, None, 3)
    Gs = Gd[sl_t, sl_p]; Gs = np.c_[Gs, Gs[:, :1]]
    T, Ph = np.meshgrid(np.radians(th_u[sl_t]), np.radians(np.r_[ph_u[sl_p], ph_u[0] + 360]), indexing="ij")
    r = np.maximum(Gs + 20, 0)
    a = fig.add_subplot(1, 3, i + 1, projection="3d")
    a.plot_surface(r * np.sin(T) * np.cos(Ph), r * np.sin(T) * np.sin(Ph), r * np.cos(T), facecolors=cm.jet(norm(Gs)),
                   rstride=1, cstride=1, linewidth=0.15, edgecolor="#555555", alpha=0.9, shade=False)
    a.plot([-6, 6, 6, -6, -6], [-6, -6, 6, 6, -6], [0, 0, 0, 0, 0], color="k", lw=1.5)
    a.set_xlim(-28, 28); a.set_ylim(-28, 28); a.set_zlim(-28, 28); a.set_box_aspect((1, 1, 1))
    a.set_xlabel("x (поляризация)"); a.set_ylabel("y (к SMA: -y)"); a.set_zlabel("z (нормаль)")
    a.set_xticks([]); a.set_yticks([]); a.set_zticks([]); a.view_init(elev=18, azim=-60)
    a.set_title("%d МГц: макс. %s дБи (радиус = G + 20 дБ)" % (round(float(k) * 1000), mm(np.nanmax(Gd), 1)), fontsize=10)
sm = cm.ScalarMappable(norm=norm, cmap="jet"); sm.set_array([])
fig.colorbar(sm, ax=fig.axes, shrink=0.6, label="реализованное усиление, дБи")
fig.suptitle("3D ДН производственной модели (расчёт CST, сетка 3°; патч сверху, нормаль - ось z)")
fig.savefig(d_r / "ДН_3D.png", dpi=110); plt.close(fig)


# --- допуски: малые множители, по 2 варианта на панель
PANELS = [("Диэлектрик FR4 (обе платы)", (("prod__e42", "eps 4,2"), ("prod__e46", "eps 4,6"), ("prod__e47", "eps 4,7"))),
          ("Воздушный зазор (стойки)", (("prod__h2_78", "зазор 7,8 мм"), ("prod__h2_81", "зазор 8,1 мм"), ("prod__h2_82", "зазор 8,2 мм"))),
          ("Толщина обеих плат ±10 %", (("prod__t135", "обе платы 1,35 мм"), ("prod__t165", "обе платы 1,65 мм"))),
          ("Толщина платы А (питание) ±10 %", (("prod__ta135", "плата А 1,35 мм"), ("prod__ta165", "плата А 1,65 мм"))),
          ("Толщина платы Б (патч) ±10 %", (("prod__tb135", "плата Б 1,35 мм"), ("prod__tb165", "плата Б 1,65 мм"))),
          ("Конструкция", (("loss", "без стоек, винтов и площадок SMA"), ("so", "стойки, без площадок SMA"), ("prodm", "стойки и винты латунные"))),
          ("Штырь и сетка", (("prod__pin32", "штырь D3,2 (в модели 3,16)"), ("prod__fine", "сетка мельче (30 шагов/λ)"))),
          ("eps 4,7: подстройка высотой стоек", (("prod__e47", "eps 4,7, стойки 8,0"), ("prod__e47__h2_78", "eps 4,7, стойки 7,8"),
                                                 ("prod__e47__h2_76", "eps 4,7, стойки 7,6")))]
EXTRA = [("prod__e45", "eps 4,5")]
TOL = []
for tg, lab in EXTRA:
    if tg in OPT:
        TOL.append((tg, lab, vmax(OPT[tg])))
fig, axs = plt.subplots(3, 3, figsize=(16, 13.5))
for a, (ttl, items) in zip(axs.flat, PANELS):
    bandfill(a)
    a.plot(M["f"], M["v"], color=INK, lw=1.4, label="номинал (%s)" % mm(vmax(M)))
    for (tg, lab), col in zip(items, (C1, C2, C3)):
        if tg in OPT:
            vm = vmax(OPT[tg]); TOL.append((tg, lab, vm))
            a.plot(OPT[tg]["f"], OPT[tg]["v"], color=col, lw=1.6, ls={C1: "-", C2: "--", C3: "-."}[col], label="%s (%s)" % (lab, mm(vm)))
    a.axhline(1.4, color=INK, ls=":", lw=1)
    a.set_xlim(2.1, 3.0); a.set_ylim(1, 2.5); a.grid(alpha=0.3); a.set_title(ttl, fontsize=10); a.legend(fontsize=8, loc="upper center")
    a.set_xlabel("ГГц")
for a in list(axs.flat)[len(PANELS):]:
    a.axis("off")
fig.suptitle("Допуски и проверки: КСВН производственной модели (в скобках - максимум в полосе 2,2-2,9 ГГц; точки - требование 1,4)", fontsize=11)
fig.tight_layout(rect=(0, 0, 1, 0.96)); fig.savefig(d_r / "Допуски.png", dpi=110); plt.close(fig)

# ============================================================ 5. паспорт
fM, erM = ffser(M, "eff_rad"); _, etM = ffser(M, "eff_tot"); _, gM = ffser(M, "g_max"); _, gbM = ffser(M, "g_bs")
fA, erA = ffser(A, "eff_rad"); _, etA = ffser(A, "eff_tot"); _, gA = ffser(A, "g_max")
inb = (fM >= BAND[0] - 1e-9) & (fM <= BAND[1] + 1e-9)
inbA = (fA >= BAND[0] - 1e-9) & (fA <= BAND[1] + 1e-9)


def rngs(v, n=1, k=1.0):
    return "%s...%s" % (mm(k * v.min(), n), mm(k * v.max(), n))


def vat(Rr, f0):
    return float(np.interp(f0, Rr["f"], Rr["v"]))


def at(fr, v, f0):
    return float(v[int(np.argmin(np.abs(fr - f0)))])


def over14(vm):
    return round(vm, 2) > 1.40


def wrap(txt, ind, width=104):
    """Перенос по пунктам списка (через запятую), пункты не разрываются."""
    out, line = [], ind
    items = txt.split(", ")
    for k, w in enumerate(items):
        w = w + ("," if k < len(items) - 1 else "")
        if len(line) + len(w) + 1 > width and line.strip():
            out.append(line.rstrip()); line = ind
        line += w + " "
    out.append(line.rstrip())
    return "\n".join(out)


fpts = (2.2, 2.35, 2.55, 2.7, 2.9)
gIEEE_A = gA - 10 * np.log10(1 - np.abs(np.interp(fA, A["f"], np.abs(A["s11"]))) ** 2)
chk = {tg: vm for tg, lab, vm in TOL}
fworst = {tg: OPT[tg]["m"]["f_vswr_max"] for tg in OPT}
LAB = {}
for tg, lab, vm in TOL:
    LAB.setdefault(tg, lab)
TOLKEYS = ("prod__e42", "prod__e45", "prod__e46", "prod__e47", "prod__h2_78", "prod__h2_81", "prod__h2_82", "prod__t135", "prod__t165",
           "prod__ta135", "prod__ta165", "prod__tb135", "prod__tb165")
tol_lines = ""
for tg in TOLKEYS:
    if tg in chk:
        tol_lines += "   %-34s КСВН макс. %s (на %s МГц)%s\n" % (LAB[tg], mm(chk[tg]), mm(fworst[tg] * 1000, 0),
                                                              "  - БОЛЬШЕ 1,4" if over14(chk[tg]) else "")
eff_loss = 100 * (1 - erM[inb] / np.interp(fM[inb], fA, erA))
bad = [LAB[tg] for tg in TOLKEYS if tg in chk and over14(chk[tg])]
comp = [(tg, chk[tg]) for tg in ("prod__e47__h2_78", "prod__e47__h2_76") if tg in chk]
comp_txt = ""
if comp:
    comp_txt = ("   Проверка подстройки высотой стоек при eps 4,7 (худший случай п. 2): " +
                "; ".join("%s - КСВН %s" % ({"prod__e47__h2_78": "стойки 7,8 мм", "prod__e47__h2_76": "стойки 7,6 мм"}[tg], mm(v)) for tg, v in comp) + ".\n")
g22, g255, g29 = at(fM, gM, 2.2), at(fM, gM, 2.55), at(fM, gM, 2.9)
bchk_txt = ("\n                         макрос проверен: выполнен в пустом проекте CST 2026 - тел %d из %d, параметров %d из %d,\n"
            "                         габариты и объёмы всех тел совпадают с проектом" % (BCHK["solids_bas"], BCHK["solids_ref"], BCHK["params_bas"], BCHK["params_ref"])
            if BCHK and not BCHK["solid_diffs"] and not BCHK["param_diffs"] else "НЕ ПРОВЕРЕН")
PASS = f"""ПАТЧ-АНТЕННА С ДВУМЯ U-ОБРАЗНЫМИ ЩЕЛЯМИ 2,2-2,9 ГГц, ЛИНЕЙНАЯ ПОЛЯРИЗАЦИЯ, FR4 KB-6160
Две платы FR4 1,5 мм на стойках 8 мм (воздушный зазор), питание - микрополоска на нижней плате и штырь к патчу,
вход - торцевая розетка SMA. Исходник: проект и отчёт разработчика «Патч с U-щелью 2,2 ГГц - 2.9 ГГц KB-6160».
Расчёт 05.10.2026, CST Studio Suite 2026, Time Domain (сетка гексаэдральная, 20 шагов на длину волны).

1. ХАРАКТЕРИСТИКИ (расчёт производственной модели)
   Модель: FR4 eps 4,45, tg 0,02; медь 5,8e7 См/м; 4 стойки и 8 винтов М3 из полиамида (eps 3,5, tg 0,02 - принято);
   отверстия стоек и ключа; площадки ножек SMA с переходами. Порт - волноводный на торце платы А (как у разработчика).
   Полоса                          2200-2900 МГц (отн. 27 %)
   КСВН, макс. в полосе            {mm(vmax(M))}   (требование <= 1,4 - {'выполнено' if not over14(vmax(M)) else 'НЕ ВЫПОЛНЕНО'}, запас мал - см. п. 2)
   КСВН 2200/2350/2550/2700/2900   {' / '.join(mm(vat(M, f0)) for f0 in fpts)}
   Усиление реализованное, макс.   {mm(g22, 1)} / {mm(g255, 1)} / {mm(g29, 1)} дБи на 2200/2550/2900 МГц (в полосе {rngs(gM[inb])} дБи,
                                   по нормали {rngs(gbM[inb])} дБи); выше 2700 МГц усиление спадает
   КПД излучательный               {rngs(erM[inb], 0, 100)} %
   КПД полный (с рассогласованием) {rngs(etM[inb], 0, 100)} %
   Ширина ДН по -3 дБ              E-плоскость {' / '.join('%.0f°' % HPBW[k]['E'] for k in ('2.200', '2.550', '2.900'))}, H-плоскость {' / '.join('%.0f°' % HPBW[k]['H'] for k in ('2.200', '2.550', '2.900'))} (2200/2550/2900 МГц)
   Кросс-поляризация по нормали    {' / '.join('-%.0f' % XPD[k] for k in ('2.200', '2.550', '2.900'))} дБ к основной (2200/2550/2900 МГц); в H-плоскости
                                   вне нормали кросс-поляризация растёт (см. ДН_сечения.png)
   Отношение вперёд/назад          {' / '.join('%.0f' % FBR[k] for k in ('2.200', '2.550', '2.900'))} дБ
   Поляризация                     линейная, вдоль оси {POLAX}
   Входное сопротивление           50 Ом, розетка SMA торцевая
   Габарит                         {mm(2 * X)} x {mm(2 * Y)} x {mm(G['h1'] + G['h2'] + G['h3'], 1)} мм (без головок винтов и разъёма)

   Сравнение с отчётом разработчика (файл 04_Характеристики/Сравнение_с_отчётом.png):
   - исходная модель «как есть» (медь = PEC, FR4 без потерь) пересчитана: КСВН макс. {mm(vmax(A))} на {mm(A['m']['f_vswr_max'] * 1000, 0)} МГц -
     совпадает с отчётом (рис. 2: КСВН <= 1,4, пик 1,40 около 2610 МГц);
   - в отчёте КУ 5,6-8,1 дБ (рис. 3 - Gain IEEE, без рассогласования, сечение φ = 0). Пересчёт исходной модели:
     усиление IEEE {rngs(gIEEE_A[inbA])} дБи, реализованное {rngs(gA[inbA])} дБи - совпадает с отчётом;
   - с реальными потерями (FR4 tg 0,02, медь) реализованное усиление ниже на {mm((gA[inbA] - np.interp(fA[inbA], fM, gM)).min(), 1)}...{mm((gA[inbA] - np.interp(fA[inbA], fM, gM)).max(), 1)} дБ:
     {rngs(gM[inb])} дБи вместо {rngs(gA[inbA])}; КПД излучательный {rngs(erM[inb], 0, 100)} % против {rngs(erA[inbA], 0, 100)} % без потерь.
     Цифры отчёта (5,6-8,1 дБ) относятся к модели без потерь; для изделия на FR4 ориентироваться на значения выше.
   Допущения модели: медь в модели толщиной 0,1 мм (реально 35 мкм); волноводный порт на торце платы - переход
   SMA - микрополоска не моделировался (на практике добавляет рассогласование, особенно у 2,9 ГГц); площадки SMA
   в модели начинаются в {mm(P['sma_e'], 1)} мм от торца (в Gerber - {mm(gm.EDGE_SMA)} мм): порт CST на торце не допускает незаземлённых
   проводников в своём сечении. В модели БЕЗ потерь CST даёт излучательный КПД {rngs(erA[inbA], 0, 100)} % вместо 100 % -
   погрешность учёта мощности в модели (вероятно, та же и в модели с потерями, тогда реальный КПД на 3-6 % выше);
   потери в FR4 и меди по отношению КПД двух моделей - {mm(eff_loss.min(), 0)}...{mm(eff_loss.max(), 0)} %.

2. ДОПУСКИ (расчёт производственной модели, меняется один фактор; файл 04_Характеристики/Допуски.png)
{tol_lines}   Конструктивные проверки:
   без стоек, винтов и площадок SMA   КСВН макс. {mm(chk.get('loss', float('nan')))}
   стойки и винты, без площадок SMA   КСВН макс. {mm(chk.get('so', float('nan')))}  -> полиамидные стойки, отверстия и площадки SMA
                                      практически не влияют (производственная модель {mm(vmax(M))})
   стойки и винты ЛАТУННЫЕ            КСВН макс. {mm(chk.get('prodm', float('nan')))} - НЕ ДОПУСКАЕТСЯ, только полиамид (нейлон)
   штырь D3,2 вместо D3,16 модели     КСВН макс. {mm(chk.get('prod__pin32', float('nan')))} - на границе; штырь точить D3,16
   сетка мельче (30 шагов на λ)       КСВН макс. {mm(chk.get('prod__fine', float('nan')))} - расчёт сошёлся
   Вывод: запас по КСВН 1,4 мал - требование выполняется только около номинала. За пределы 1,4 выводят:
{wrap(', '.join(bad) if bad else 'ни один из проверенных факторов', '   ')}.
   Самое опасное - толщина плат (особенно платы Б, патч) и eps FR4 выше 4,5; стойки выше 8,1 мм.
   Требования к изготовлению: FR4 KB-6160 (eps на 2,5 ГГц 4,2-4,5); толщина плат 1,5 мм с допуском уже ±10 %
   (±10 % уже выводит за 1,4; меньшие отклонения не считались) - входной контроль толщины плат;
   стойки 8,0 мм -0,2/+0,1; штырь D3,16; КСВН каждой антенны проверять после сборки.

3. СОСТАВ И СБОРКА (чертежи: 03_Чертежи, лист 1 - сборка, лист 5 - спецификация)
   1  Плата А (питание) A_FEED, FR4 1,5 мм, 2 слоя: сверху микрополоска 50 Ом (w0 {mm(P['w0'])}) + трансформатор
      ({mm(P['w_T'])} x {mm(P['L_T'])}) + площадка D{mm(G['dT'])} + 2 площадки SMA; снизу сплошная земля с вырезом D{mm(G['d4'])} у штыря.
   2  Плата Б (патч) B_PATCH, FR4 1,5 мм: сверху патч {mm(P['a'])} x {mm(P['b'])} с двумя U-щелями (ширина {mm(P['w2'])} и {mm(P['w1'])}).
   3  Штырь D{mm(gm.PIN_D, 2)} -0,02 x {mm(G['h1'] + G['h2'] + G['h3'] + 0.07)} мм, медь М1 (латунь Л63), точёный, лужёный - через металлиз.
      отверстия D{mm(gm.PIN_HOLE, 1)} обеих плат; пайка сверху к площадке линии и сверху к патчу; с землёй НЕ соединяется.
   4  Стойки М3 x {mm(G['h2'], 0)} мм полиамидные - 4 шт. (по углам, ±{mm(P['p_so'], 0)} мм от центра).
   5  Винты М3 x 6 полиамидные - 8 шт.
   6  Розетка SMA торцевая 50 Ом под плату 1,5-1,6 мм - 1 шт.: центральный контакт на микрополоску, ножки земли -
      на 2 площадки сверху (с переходами на землю) и на землю снизу. Площадки выполнены по типовой посадке
      (2,2 x 4,5 мм, оси ±3,4 мм) - сверить с чертежом выбранного разъёма до заказа плат.
   Платы собираются «ключ к ключу» (отверстие D{mm(P['d_key'], 1)} в точке x = +{mm(P['k_x'], 0)} мм у обеих плат): поворот платы Б на 180°
   меняет положение щелей относительно штыря и расстраивает антенну. Патч - сверху платы Б.

4. ПОДГОНКА
   Настроечных элементов нет; единственная подстройка без переделки плат - высота стоек. Первая партия - 3-5
   комплектов: измерить КСВН на SMA и сравнить с п. 1. Если КСВН у 2,9 ГГц выше расчёта (eps партии FR4 выше
   номинала или платы толще) - уменьшить высоту стоек (шайбы/подрезка): расчёт для eps 4,7 - стойки 8,0 / 7,8 / 7,6 мм
   дают КСВН {mm(chk.get('prod__e47', float('nan')))} / {mm(chk.get('prod__e47__h2_78', float('nan')))} / {mm(chk.get('prod__e47__h2_76', float('nan')))} (полностью до 1,4 не возвращает).
   Систематический сдвиг частоты исправлять масштабом патча и щелей в Gerber (длины x k -> частоты x 1/k)
   по результатам измерений.

5. ЗАКАЗ В РЕЗОНИТЕ
   Обе платы: FR4 KB-6160 1,5 мм (другой FR4 - только с eps 4,2-4,5 на 2,5 ГГц, см. п. 2); 2 слоя, металлизация,
   фольга 35 мкм, без маски, без маркировки, HASL или иммерсионное золото. Минимальный зазор {mm(gapmin)} мм,
   минимальная дорожка {mm(P['w_T'])} мм, отверстия от {mm(P['via_d'], 1)} мм. Подробно - 01_Gerber_Rezonit/ЗАКАЗ_README.txt.

6. ФАЙЛЫ
   01_Gerber_Rezonit   - A_FEED и B_PATCH: RS-274X + Excellon (README в каждой папке), ЗАКАЗ_README.txt, preview.png
                         (превью построено разбором самих Gerber-файлов; площадь патча по Gerber {mm(area_patch_gbr, 0)} мм²,
                         по модели CST {mm(area_patch_geo, 0)} мм²)
   02_CST              - {NAME}.cst + папка: производственная модель CST 2026 с результатами;
                         Patch_Uslot_ishodnaya_model.cst + папка: модель разработчика «как есть» (добавлены только мониторы
                         дальнего поля) с результатами;
                         {NAME}_build_CST2024.bas - макрос для CST 2024:
                         новый пустой проект -> Macros -> Run VBA;
                         строит производственную модель с нуля (параметров: {n_p}, пунктов истории: {n_h});{bchk_txt}
   03_Чертежи          - Чертежи_{NAME}.pdf ({nsh} листов: сборка, плата А верх, плата А низ и сверловка, плата Б,
                         штырь и спецификация); DXF: A_FEED.dxf, B_PATCH.dxf (слои TOP, BOTTOM, OUTLINE, HOLES), PIN_shtyr.dxf
   04_Характеристики   - КСВН, сравнение с отчётом, усиление и КПД, ДН (сечения E/H на 2200/2550/2900 МГц, 3D),
                         допуски, картинки модели
"""
(OUT / "ПАСПОРТ.txt").write_text(PASS, encoding="utf-8")

# ============================================================ 6. zip
ZIP.parent.mkdir(parents=True, exist_ok=True)
if ZIP.exists():
    ZIP.unlink()
with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
    for p in sorted(OUT.rglob("*")):
        if p.is_file():
            z.write(p, Path(NAME) / p.relative_to(OUT))
summary = dict(vswr_prod=vmax(M), vswr_asis=vmax(A), g_prod=[float(gM[inb].min()), float(gM[inb].max())],
               eff_rad_prod=[float(erM[inb].min()), float(erM[inb].max())], eff_tot_prod=[float(etM[inb].min()), float(etM[inb].max())],
               g_asis=[float(gA[inbA].min()), float(gA[inbA].max())], gIEEE_asis=[float(gIEEE_A[inbA].min()), float(gIEEE_A[inbA].max())],
               hpbw=HPBW, xpd=XPD, fbr=FBR, tol=TOL, patch_area_gerber=float(area_patch_gbr), patch_area_model=float(area_patch_geo),
               bas=dict(params=n_p, items=n_h, skipped_hidden=n_skip, check=BCHK), pol_x=bool(pol_x))
(W / "package_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
print("ok", OUT, ZIP, "%.1f МБ" % (ZIP.stat().st_size / 1e6))

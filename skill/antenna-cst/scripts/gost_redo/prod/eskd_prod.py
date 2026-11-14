# -*- coding: utf-8 -*-
"""Общие функции комплектов ЕСКД семейства prod + gsm (блок номеров 251-279): Вивальди антиподная 2,4 ГГц,
печатные диполи B8-B3 100x40 и 128x60, патчи с двумя U-щелями 2,2-2,9 и 5,0-6,0 ГГц.
Основа - C:\\WORK\\gostlib\\eskd.py (не меняется). Здесь: медь платы со штриховкой, отверстия, номера позиций,
волнистая граница выносного элемента, сохранение листов (check, PNG, DXF, PDF), README, переименование наглядного PDF.

Обозначения (ПРАВИЛА_КД.md):
  Вивальди 2,4           МГТУ.464656.251 (антенна, СБ), МГТУ.758755.252 (плата 91 x 170,88)
  Диполь 128x60          МГТУ.464651.253, МГТУ.758754.254 (плата 128,16 x 60)
  Диполь 100x40          МГТУ.464651.255, МГТУ.758753.256 (плата 100 x 40)
  Патч U-щели 2,2-2,9    МГТУ.464656.257, платы МГТУ.758754.258 (А) и .259 (Б), штырь МГТУ.715111.260
  Патч U-щели 5,0-6,0    МГТУ.464656.261, платы МГТУ.758753.262 (А) и .263 (Б), штырь МГТУ.715111.264,
                         втулка МГТУ.713141.265"""
import math
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, r"C:\WORK\gostlib")
import eskd as E                                   # noqa: E402
import libpath                                     # noqa: E402
import matplotlib                                  # noqa: E402
import numpy as np                                 # noqa: E402
from matplotlib.backends.backend_pdf import PdfPages   # noqa: E402
from matplotlib.patches import Circle, PathPatch, Polygon   # noqa: E402
from matplotlib.path import Path as MPath          # noqa: E402

matplotlib.rcParams["hatch.linewidth"] = 0.6       # ~0,2 мм - тонкая линия штриховки
HERE = Path(r"C:\WORK\gost_redo\prod")
REMOVED = HERE / "removed_files.txt"
SYS_PY = str(Path.home() / "AppData" / "Local" / "Programs" / "Python" / "Python312" / "python.exe")
#   ^ системный Python с pymupdf (рендер наглядного PDF в PNG); полный путь - иначе Windows найдёт python.exe CST
RHO_FR4, RHO_CU = 1.85e-3, 8.9e-3                   # г/мм3


def fm(x, nd=2):
    """Размерное число: до nd знаков, без хвостовых нулей, десятичная запятая."""
    s = ("%.*f" % (nd, x)).rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s.replace(".", ",")


def kg(g):
    """Масса, г -> строка в кг (2 значащие цифры)."""
    k = g / 1000.0
    nd = max(2, 1 - int(math.floor(math.log10(k))))
    return ("%.*f" % (nd, k)).rstrip("0").rstrip(".").replace(".", ",")


def loop_area(L):
    return 0.5 * sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(L, L[1:] + L[:1]))


def orient(L, ccw=True):
    L = [tuple(map(float, p)) for p in L]
    return L if (loop_area(L) > 0) == ccw else L[::-1]


class T:
    """Преобразование координат платы (мм, X, Y) -> мм листа: p = (ox + k*X', oy + k*Y), X' = X или W - X (вид снизу)."""

    def __init__(self, ox, oy, k, mirror_w=None):
        self.ox, self.oy, self.k, self.mw = ox, oy, k, mirror_w

    def __call__(self, x, y):
        if self.mw is not None:
            x = self.mw - x
        return (self.ox + self.k * x, self.oy + self.k * y)


def copper(sh, tr, loops, hatch="////", lw=E.LW_MAIN, holes=()):
    """Медь: контуры loops (внешние) и holes (вырезы) - составной путь со штриховкой, контуры основной линией.
    Вырезы обходятся в обратную сторону - заливка по ненулевому правилу оставляет их пустыми."""
    verts, codes = [], []
    for L, ccw in [(L, True) for L in loops] + [(H, False) for H in holes]:
        L = orient(L, ccw if tr.mw is None else not ccw)
        P = [tr(*p) for p in L]
        verts += P + [P[0]]
        codes += [MPath.MOVETO] + [MPath.LINETO] * (len(P) - 1) + [MPath.CLOSEPOLY]
    if verts:
        sh.ax.add_patch(PathPatch(MPath(verts, codes), fc="none", ec="k", lw=0, hatch=hatch))
    for L in list(loops) + list(holes):
        P = [tr(*p) for p in L]
        for p, q in zip(P, P[1:] + P[:1]):
            sh.line(p, q, lw)


def disk(sh, tr, x, y, d, lw=E.LW_MAIN, hatch=None, white=True):
    """Круг (площадка - hatch, отверстие - белый): заливка + окружность."""
    c, r = tr(x, y), d / 2 * tr.k
    if hatch:
        sh.ax.add_patch(Circle(c, r, fc="none", ec="k", lw=0, hatch=hatch))
    elif white:
        sh.ax.add_patch(Circle(c, r, fc="white", ec="none", lw=0, zorder=2.5))
    sh.ax.add_patch(Circle(c, r, fc="none", ec="k", lw=lw * E.PT, zorder=2.6))


def hole(sh, tr, x, y, d, cross=True):
    """Отверстие: белый круг поверх штриховки, окружность основной линией, центровые линии."""
    disk(sh, tr, x, y, d)
    if cross:
        c, r = tr(x, y), d / 2 * tr.k
        e = min(2.0, max(1.0, r * 0.6))
        sh.line((c[0] - r - e, c[1]), (c[0] + r + e, c[1]), E.LW_THIN, ls=E.LS_CENTER, track=False)
        sh.line((c[0], c[1] - r - e), (c[0], c[1] + r + e), E.LW_THIN, ls=E.LS_CENTER, track=False)


def outline(sh, tr, pts, lw=E.LW_MAIN):
    P = [tr(*p) for p in pts]
    for p, q in zip(P, P[1:] + P[:1]):
        sh.line(p, q, lw)


def posn(sh, tip, shelf, n, right=True, size=E.S50):
    """Номер позиции ГОСТ 2.109: линия-выноска с точкой на изображении детали, полка, номер над полкой."""
    sh.line(tip, shelf, E.LW_THIN)
    sh.ax.add_patch(Circle(tip, 0.6, fc="k", ec="k", lw=0))
    w = E.cw(size) * len(str(n)) + 3
    x2 = shelf[0] + (w if right else -w)
    sh.line(shelf, (x2, shelf[1]), E.LW_THIN)
    sh.text((shelf[0] + x2) / 2, shelf[1] + 0.9, str(n), va="bottom", size=size)


def note(sh, tip, shelf, s, right=True, size=E.S35, arrow=False):
    """Выноска с надписью на полке (ГОСТ 2.316): от точки (точка или стрелка) к полке."""
    sh.line(tip, shelf, E.LW_THIN)
    if arrow:
        sh.arrow(tuple(tip), np.array(tip) - np.array(shelf), L=2.5, Wd=0.8)
    else:
        sh.ax.add_patch(Circle(tip, 0.45, fc="k", ec="k", lw=0))
    w = E.cw(size) * len(s) + 2
    x2 = shelf[0] + (w if right else -w)
    sh.line(shelf, (x2, shelf[1]), E.LW_THIN)
    sh.text((shelf[0] + x2) / 2, shelf[1] + 0.8, s, va="bottom", size=size)


def wavy(p, q, amp=0.6, per=7.0):
    p, q = np.asarray(p, float), np.asarray(q, float)
    L = float(np.linalg.norm(q - p))
    n = max(6, int(L / 0.4))
    t = np.linspace(0, 1, n + 1)
    d = (q - p) / max(L, 1e-9)
    nr = np.array([-d[1], d[0]])
    return p + np.outer(t * L, d) + np.outer(amp * np.sin(2 * np.pi * t * L / per), nr)


def mark(sh):
    return (len(sh.ax.lines), len(sh.ax.patches), len(sh.segs))


def clip_frame(sh, m0, x0, y0, w, h, inside=lambda p: True, amp=0.6):
    """Граница выносного элемента (волнистая сплошная тонкая, ГОСТ 2.303): всё, что нарисовано после метки m0,
    обрезается прямоугольником (x0, y0, w, h) с волнистыми сторонами; волнистая линия - только там, где inside(точка)
    истинно (по материалу), отрезки проверки наездов обрезаются по прямоугольнику."""
    corners = [(x0, y0), (x0 + w, y0), (x0 + w, y0 + h), (x0, y0 + h)]
    edges = [wavy(corners[i], corners[(i + 1) % 4], amp) for i in range(4)]
    path = MPath(np.vstack(edges))
    for art in sh.ax.lines[m0[0]:] + sh.ax.patches[m0[1]:]:
        art.set_clip_path(path, sh.ax.transData)
    clip_segs(sh, m0[2], x0 + amp, y0 + amp, x0 + w - amp, y0 + h - amp)
    for e in edges:
        m = np.array([bool(inside(tuple(pt))) for pt in e])
        for i in range(len(e) - 1):
            if m[i] and m[i + 1]:
                sh.line(tuple(e[i]), tuple(e[i + 1]), E.LW_THIN, track=False)


def clip_segs(sh, n0, x0, y0, x1, y1):
    """Отрезки проверки, добавленные после n0, обрезать по прямоугольнику (чтобы невидимые части не мешали check)."""
    out = sh.segs[:n0]
    for p, q in sh.segs[n0:]:
        c = _clip_seg(p, q, x0, y0, x1, y1)
        if c:
            out.append(c)
    sh.segs = out


def _clip_seg(p, q, x0, y0, x1, y1):
    """Отсечение отрезка прямоугольником (Лианг-Барски)."""
    (px, py), (qx, qy) = p, q
    dx, dy = qx - px, qy - py
    t0, t1 = 0.0, 1.0
    for pp, qq in ((-dx, px - x0), (dx, x1 - px), (-dy, py - y0), (dy, y1 - py)):
        if abs(pp) < 1e-12:
            if qq < 0:
                return None
            continue
        r = qq / pp
        if pp < 0:
            t0 = max(t0, r)
        else:
            t1 = min(t1, r)
        if t0 > t1:
            return None
    return ((px + t0 * dx, py + t0 * dy), (px + t1 * dx, py + t1 * dy))


SMA_FL, SMA_FW, SMA_BL, SMA_BD, SMA_LL, SMA_LT = 1.6, 9.5, 8.0, 6.35, 4.0, 0.5   # условные размеры SMA, мм


def sma_plan(sh, tr, yc, legs=(), contact=None, dash=()):
    """Соединитель SMA торцевой упрощённо, вид на плоскость платы (торец X = 0, ось по -X, ось Y = yc): фланец,
    корпус, видимые лапки legs [(y1, y2)] и центральный контакт contact (y1, y2) на видимой стороне; dash - лапки
    на невидимой стороне (штриховой). Размеры условные (тип соединителя не задан)."""
    def R(x1, x2, y1, y2, lw=E.LW_MAIN, ls="-", track=True):
        P = [tr(x1, y1), tr(x2, y1), tr(x2, y2), tr(x1, y2)]
        for p, q in zip(P, P[1:] + P[:1]):
            sh.line(p, q, lw if ls == "-" else E.LW_THIN, ls=ls, track=track)
    R(-SMA_FL, 0, yc - SMA_FW / 2, yc + SMA_FW / 2)
    R(-SMA_FL - SMA_BL, -SMA_FL, yc - SMA_BD / 2, yc + SMA_BD / 2)
    for y1, y2 in legs:
        R(0, SMA_LL, y1, y2)
    if contact:
        R(0, SMA_LL - 0.5, contact[0], contact[1])
    for y1, y2 in dash:
        R(0, SMA_LL, y1, y2, ls=E.LS_HIDDEN, track=False)


def sma_edge(sh, tr, t, top_contact=True, center=0.0):
    """Соединитель SMA, вид с ребра платы (толщина t по вертикали, середина - center): фланец, корпус, лапки на обеих
    сторонах, центральный контакт на верхней (top_contact) или нижней стороне. tr: (X, Z) -> лист."""
    def R(x1, x2, y1, y2):
        P = [tr(x1, y1), tr(x2, y1), tr(x2, y2), tr(x1, y2)]
        for p, q in zip(P, P[1:] + P[:1]):
            sh.line(p, q, E.LW_MAIN)
    c = center
    R(-SMA_FL, 0, c - SMA_FW / 2, c + SMA_FW / 2)
    R(-SMA_FL - SMA_BL, -SMA_FL, c - SMA_BD / 2, c + SMA_BD / 2)
    R(0, SMA_LL, c + t / 2, c + t / 2 + SMA_LT)
    R(0, SMA_LL, c - t / 2 - SMA_LT, c - t / 2)


class Pkg:
    """Комплект листов пакета: PDF (все листы), PNG + DXF каждого листа, журнал check()."""

    def __init__(self, name, code_main, product, std_note=""):
        import os
        self.dir = libpath.pkg_dir(name) / "03_Чертежи"
        assert self.dir.is_dir(), self.dir
        if os.environ.get("ESKD_OUT"):                 # пробный вывод (не в пакет)
            self.dir = Path(os.environ["ESKD_OUT"]) / name
            self.dir.mkdir(parents=True, exist_ok=True)
        self.code = code_main
        self.product = product
        self.pdf_path = self.dir / ("Чертежи_ЕСКД_%s.pdf" % code_main)
        self.pdf = PdfPages(self.pdf_path)
        self.sheets = []
        self.bad = {}
        self.n = 0
        self.std_note = std_note

    def add(self, sh, code, title, fmt, scale, sheet_no="1", sheets="1", kind=""):
        self.n += 1
        bad = sh.check()
        stem = "ЕСКД_%02d_%s%s" % (self.n, code, ("_" + kind) if kind else "")
        stem = stem.replace(" ", "_")
        if bad:
            self.bad[stem] = bad
        for t in sh.texts:                    # штриховку под надписями прерывают (ГОСТ 2.306/2.307)
            t.set_bbox(dict(boxstyle="square,pad=0.08", fc="white", ec="none"))
            t.set_zorder(4)
        sh.to_dxf(self.dir / (stem + ".dxf"))
        sh.save(self.pdf, self.dir / (stem + ".png"), dpi=110)
        self.sheets.append((stem, code, title, fmt, scale, sheet_no, sheets))
        print("  %-55s check: %s" % (stem, "0" if not bad else "%d: %s" % (len(bad), "; ".join(bad[:6]))))
        return bad

    def close(self):
        self.pdf.close()
        tot = sum(len(v) for v in self.bad.values())
        print("ИТОГО check() по пакету: %d" % tot)
        return tot

    def readme(self, docs, extra=(), visual_files=(), notes=()):
        L = ["Чертежи — %s" % self.product, "",
             "КОМПЛЕКТ ЕСКД (основной, для изготовления): Чертежи_ЕСКД_%s.pdf - все листы; PNG (110 dpi) и DXF каждого "
             "листа (мм листа, слои CONTOUR/TEXT/HOLES) - файлы ЕСКД_NN_<обозначение>_*.png/.dxf." % self.code,
             "Оформлено: рамка ГОСТ 2.301, основная надпись ГОСТ 2.104 (форма 1 - первый лист документа, форма 2а - "
             "последующие), шрифт ГОСТ 2.304 тип Б, масштабы ГОСТ 2.302, линии ГОСТ 2.303, изображения ГОСТ 2.305, "
             "штриховка ГОСТ 2.306, размеры ГОСТ 2.307, ТТ ГОСТ 2.316, платы печатные ГОСТ 2.417 (класс точности - "
             "ГОСТ Р 53429-2009), сборочный чертёж ГОСТ 2.109 (номера позиций, таблица состава на поле чертежа)%s." %
             self.std_note,
             "Обозначения МГТУ.ХХХХХХ.ННН условные (код организации МГТУ - по требованию), регистрационные номера - "
             "блок 251-279 семейства prod + gsm. Графы «Разраб.», «Пров.», «Т.контр.», «Н.контр.», «Утв.», литера и "
             "организация не заполнены - заполняются при оформлении.", "", "Документы:"]
        for code, title, fmt, n, sc in docs:
            L.append("  %s - %s (%s, листов %s, М %s)" % (code, title, fmt, n, sc))
        L += ["", "Листы:"]
        for stem, code, title, fmt, scale, sno, sns in self.sheets:
            L.append("  %s - %s, лист %s из %s" % (stem, code, sno, sns))
        if notes:
            L += ["", "Примечания:"] + ["  " + x for x in notes]
        if extra:
            L += ["", "Прочие файлы этой папки (не чертежи):"] + ["  " + x for x in extra]
        L += ["", "НАГЛЯДНЫЕ ЧЕРТЕЖИ (без рамки, не документы ЕСКД; цветные, с пояснениями и англ. обозначениями "
                  "разрешены):"] + ["  " + x for x in visual_files]
        (self.dir / "README.txt").write_text("\n".join(L) + "\n", encoding="utf-8")


def keep_visual(pkg_dir03, old_pdf_name):
    """Наглядный PDF -> Наглядный_чертёж.pdf (+ Наглядный_листN.png рендером страниц); путь прежнего файла -
    в removed_files.txt. Повторный запуск ничего не портит. Возвращает список файлов наглядного комплекта."""
    d = Path(pkg_dir03)
    old, new = d / old_pdf_name, d / "Наглядный_чертёж.pdf"
    if old.exists() and not new.exists():
        shutil.move(str(old), str(new))
        with open(REMOVED, "a", encoding="utf-8") as fh:
            fh.write(str(old) + "\n")
    assert new.exists(), new
    if not list(d.glob("Наглядный_лист*.png")):
        code = ("import pymupdf,sys\nd=pymupdf.open(sys.argv[1])\n"
                "for i,p in enumerate(d):\n    p.get_pixmap(dpi=110).save(sys.argv[2]+'%d.png'%(i+1))\n")
        subprocess.run([SYS_PY, "-c", code, str(new), str(d / "Наглядный_лист")], check=True, cwd=str(HERE))
    return ["Наглядный_чертёж.pdf"] + sorted(p.name for p in d.glob("Наглядный_лист*.png"))


def pcb_mass(area_mm2, t, cu_area_mm2, t_cu=0.035):
    return area_mm2 * t * RHO_FR4 + cu_area_mm2 * t_cu * RHO_CU


def comp_table(sh, x, y, rows, title=None, widths=(12, 55, 75, 12, 36), h=7):
    """Таблица состава СБ: Поз. | Обозначение | Наименование | Кол. | Примечание; строки-разделы ("", "", "Детали")."""
    cols = ["Поз.", "Обозначение", "Наименование", "Кол.", "Примечание"]
    return sh.table(x, y, cols, rows, list(widths), h=h, title=title)


def hd(sh, p, q, y, s, size=E.S35, tpos=0.5, tol=None):
    """Горизонтальный размер между точками листа p, q с размерной линией на высоте y (вне отрезка pq по y)."""
    hi, lo = max(p[1], q[1]), min(p[1], q[1])
    off = y - hi if y >= hi else y - lo
    if abs(off) < 1e-6:
        off = 1e-3
    sh.dim(p, q, off, s, "h", tpos=tpos, size=size, tol=tol)


def vd(sh, p, q, x, s, size=E.S35, tpos=0.5, tol=None):
    """Вертикальный размер с размерной линией на абсциссе x."""
    hi, lo = max(p[0], q[0]), min(p[0], q[0])
    off = x - hi if x >= hi else x - lo
    if abs(off) < 1e-6:
        off = 1e-3
    sh.dim(p, q, off, s, "v", tpos=tpos, size=size, tol=tol)


def axis(sh, p, q):
    """Осевая линия (штрихпунктирная тонкая)."""
    sh.line(p, q, E.LW_THIN, ls=E.LS_CENTER, track=False)


def finish(pk, docs, old_pdf, extra=(), vis_desc="", notes=()):
    """Закрыть PDF, сохранить наглядный комплект (переименование + PNG), README. Возвращает число замечаний check()."""
    import os
    bad = pk.close()
    if os.environ.get("ESKD_OUT"):
        vis = ["Наглядный_чертёж.pdf"]
    else:
        vis = keep_visual(pk.dir, old_pdf)
    pngs = [v for v in vis if v.endswith(".png")]
    vfiles = ["Наглядный_чертёж.pdf - %s (прежнее имя %s)" % (vis_desc, old_pdf)]
    if pngs:
        vfiles.append("%s - те же листы в PNG (110 dpi)" % ", ".join(pngs))
    pk.readme(docs, extra=extra, visual_files=vfiles, notes=notes)
    return bad


def dmark(sh, c, r, letter, pos, right=True):
    """Выносной элемент ГОСТ 2.305 на основном изображении: тонкая окружность, выноска к полке, буква над полкой."""
    sh.circle(c, r, E.LW_THIN, track=False)
    d = np.array(pos, float) - np.array(c, float)
    d /= max(np.linalg.norm(d), 1e-9)
    p0 = (c[0] + d[0] * r, c[1] + d[1] * r)
    sh.line(p0, pos, E.LW_THIN)
    x2 = pos[0] + (7 if right else -7)
    sh.line(pos, (x2, pos[1]), E.LW_THIN)
    sh.text((pos[0] + x2) / 2, pos[1] + 0.8, letter, va="bottom", size=E.S50)


def chamfer_dim_tr(sh, xr, yt, c, s1, count=None, rise=9.0, shelf=(10.0, 16.0)):
    """Размер фаски 45° у правого верхнего угла (xr, yt) детали-тела вращения (аналог E.chamfer_dim, зеркально):
    выносные линии вверх от концов катета c (мм листа), размерная линия со стрелками снаружи, «c×45°» на полке выноски,
    под полкой - количество (для тела вращения не пишут)."""
    yd = yt + rise
    sh.line((xr - c, yt), (xr - c, yd + 1.5), E.LW_THIN)
    sh.line((xr, yt - c), (xr, yd + 1.5), E.LW_THIN)
    sh.line((xr - c - 6, yd), (xr + 6, yd), E.LW_THIN)
    sh.arrow((xr - c, yd), (1, 0))
    sh.arrow((xr, yd), (-1, 0))
    pos = (xr + shelf[0], yd + shelf[1])
    sh.leader((xr - c / 2, yd), pos, s1, arrow=False)
    if count:
        wsh = E.cw(E.S35) * len(s1) + 2
        sh.text(pos[0] + wsh / 2, pos[1] - 0.8, count, va="top")


def sheet_rod(pk, code, title, material, D_txt, D, L_txt, L, k, mass_g, tt, chamfer=None, kind="Деталь",
              hole=None, D_tol=None, L_tol=None):
    """Деталь-тело вращения на A4 (ГОСТ 2.109): штырь (сплошной) или втулка (hole = (d, d_txt) - продольный разрез).
    Ось горизонтальная; D_txt, L_txt - размерные надписи; chamfer - (c, текст) фаска на правом торце."""
    sh = E.Sheet("A4", title=title, code=code, material=material, scale=E.scale_str(k), mass=kg(mass_g))
    cx, cy = 105.0, 185.0
    x0, x1 = cx - L * k / 2, cx + L * k / 2
    r = D * k / 2
    if hole is None:
        c = chamfer[0] * k if chamfer else 0.0
        pts = [(x0, cy - r), (x1 - c, cy - r), (x1, cy - r + c), (x1, cy + r - c), (x1 - c, cy + r), (x0, cy + r)]
        sh.poly(pts)
        if c:
            sh.line((x1 - c, cy - r), (x1 - c, cy + r), E.LW_MAIN)
    else:
        rh = hole[0] * k / 2
        for sg in (1, -1):
            pts = [(x0, cy + sg * rh), (x1, cy + sg * rh), (x1, cy + sg * r), (x0, cy + sg * r)]
            sh.poly(pts, hatch="xxxx")
    K_axis = lambda p, q: sh.line(p, q, E.LW_THIN, ls=E.LS_CENTER, track=False)
    K_axis((x0 - 6, cy), (x1 + 6, cy))
    hd(sh, (x0, cy - r), (x1, cy - r), cy - r - 12, L_txt, tol=L_tol)
    vd(sh, (x0, cy - r), (x0, cy + r), x0 - 12, D_txt, tol=D_tol)
    sh.texts = [t for t in sh.texts if t.get_text().strip()]       # пустое верхнее отклонение (нулевое не пишут)
    if hole is not None:
        vd(sh, (x1, cy - hole[0] * k / 2), (x1, cy + hole[0] * k / 2), x1 + 10, hole[1])
        sh.text(cx, cy + r + 14, "", size=E.S50, track=False)
    if chamfer:                        # фаска - размером катета (ГОСТ 2.307 п. 7.6), замечание рецензента 13.11.2026
        chamfer_dim_tr(sh, x1, cy + r, chamfer[0] * k, chamfer[1])
    E.gen_rough(sh, "Ra 3,2")
    sh.tnotes(tt, x=24, y=66, width=180)
    pk.add(sh, code, title.replace("\n", " "), "A4", E.scale_str(k), kind=kind)

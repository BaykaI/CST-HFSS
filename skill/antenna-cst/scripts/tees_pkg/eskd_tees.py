# -*- coding: utf-8 -*-
"""Семейство «Тройники» (ТВ-143.01, ТВ5.35.000): надстройка над общей ЕСКД-библиотекой C:\\WORK\\gostlib\\eskd.py
(саму библиотеку НЕ менять - ею пользуются другие семейства).

Что добавлено поверх eskd:
  View          - вид/сечение куба: модельные мм (u, v) -> мм листа, с отражением осей (fu/fv: u -> C - u) для
                  видов по ГОСТ 2.305 (вид справа - слева от главного, вид сверху - под главным);
  View.section  - сечение по прямоугольным ячейкам: металл - штриховка 45° (ГОСТ 2.306, одна для всех сечений детали),
                  полость - без штриховки, контур - сплошная основная; возвращает рёбра в мм модели (для сверки/DXF 1:1);
  View.DH/DV    - размер между точками модели с размерной линией на заданной координате модели;
  cut_line      - положение секущей плоскости ГОСТ 2.305 (штрихи разомкнутой линии, стрелки в 2,5 мм от внешнего
                  конца штриха, буквы 5 мм снаружи);
  white         - «разрыв штриховки» под размерным числом (белая подложка последнего текста);
  gap           - разрыв выносной линии у чужой стрелки (ГОСТ 2.307), чтобы линия не шла сквозь стрелку;
  axes_icon     - значок осей координат у вида (тонкие линии, буквы 3,5);
  finish        - check() + PDF-страница + PNG 110 dpi + DXF листа, журнал наездов."""
import sys

import numpy as np
import matplotlib
from matplotlib.patches import Rectangle, Circle

sys.path.insert(0, r"C:\WORK\gostlib")
import eskd as E  # noqa: E402

matplotlib.rcParams["hatch.linewidth"] = 0.3
HATCH = "////"                       # 45°, шаг одинаковый для всех сечений детали (ГОСТ 2.306)
LW_CUT = 0.75                        # разомкнутая линия: 1,5 s при s = 0,5 (ГОСТ 2.303)


def f2(v, nd=2):
    """Число для чертежа: nd знаков, без хвостовых нулей, десятичная запятая."""
    s = ("%.*f" % (nd, round(v, nd) + 0.0)).rstrip("0").rstrip(".")
    return s.replace(".", ",")


class View:
    """Изображение куба C×C: p(u, v) = (ox + k·u', oy + k·v'), u' = C - u при fu, v' = C - v при fv.
    Габарит изображения всегда [ox, ox + k·C] × [oy, oy + k·C]."""

    def __init__(self, sh, ox, oy, k, fu=False, fv=False, C=35.0):
        E.scale_str(k)                                  # только масштабы ГОСТ 2.302
        self.sh, self.ox, self.oy, self.k, self.fu, self.fv, self.C = sh, ox, oy, k, fu, fv, C

    def p(self, u, v):
        u = self.C - u if self.fu else u
        v = self.C - v if self.fv else v
        return (self.ox + self.k * u, self.oy + self.k * v)

    def rect(self, u0, u1, v0, v1, w=E.LW_MAIN):
        self.sh.poly([self.p(u0, v0), self.p(u1, v0), self.p(u1, v1), self.p(u0, v1)], w)

    def line(self, a, b, w=E.LW_MAIN, ls="-", track=True):
        self.sh.line(self.p(*a), self.p(*b), w, ls=ls, track=track)

    def center(self, a, b):
        self.sh.center(self.p(*a), self.p(*b))

    def dim(self, a, b, off, s, orient="h", tpos=0.5, size=E.S35, tol=None):
        self.sh.dim(self.p(*a), self.p(*b), off, s, orient, tpos, size, tol)

    def DH(self, P, Q, at, s, tpos=0.5, size=E.S35, tol=None):
        """Горизонтальный (по листу) размер между точками модели P, Q; размерная линия - на v = at модели."""
        sp, sq = self.p(*P), self.p(*Q)
        yl = self.p(0, at)[1]
        hi, lo = max(sp[1], sq[1]), min(sp[1], sq[1])
        off = max(yl - hi, 1e-6) if yl >= hi - 1e-9 else min(yl - lo, -1e-6)
        if lo + 1e-9 < yl < hi - 1e-9:
            raise ValueError("размерная линия между точками: %s" % s)
        self.sh.dim(sp, sq, off, s, "h", tpos, size, tol)

    def DV(self, P, Q, at, s, tpos=0.5, size=E.S35, tol=None):
        """Вертикальный (по листу) размер между точками модели P, Q; размерная линия - на u = at модели."""
        sp, sq = self.p(*P), self.p(*Q)
        xl = self.p(at, 0)[0]
        hi, lo = max(sp[0], sq[0]), min(sp[0], sq[0])
        off = max(xl - hi, 1e-6) if xl >= hi - 1e-9 else min(xl - lo, -1e-6)
        if lo + 1e-9 < xl < hi - 1e-9:
            raise ValueError("размерная линия между точками: %s" % s)
        self.sh.dim(sp, sq, off, s, "v", tpos, size, tol)

    # ------------------------------------------------------------------------------------------ сечение
    def section(self, air, metal=(), circles=()):
        """air/metal - прямоугольники (u0, u1, v0, v1) в мм модели; металл перекрывает полость; вне куба - воздух.
        circles - металлические штыри поперёк плоскости (u, v, r). Возвращает рёбра контура в мм модели."""
        C = self.C
        rr = list(air) + list(metal)
        us = sorted({0.0, C} | {r[0] for r in rr} | {r[1] for r in rr})
        vs = sorted({0.0, C} | {r[2] for r in rr} | {r[3] for r in rr})
        us = [u for u in us if 0 <= u <= C]
        vs = [v for v in vs if 0 <= v <= C]

        def is_metal(u, v):
            inn = lambda r: r[0] < u < r[1] and r[2] < v < r[3]
            if any(inn(r) for r in metal):
                return 1
            return 0 if any(inn(r) for r in air) else 1

        G = np.array([[is_metal((us[i] + us[i + 1]) / 2, (vs[j] + vs[j + 1]) / 2) for j in range(len(vs) - 1)]
                      for i in range(len(us) - 1)])
        ax = self.sh.ax
        for i in range(G.shape[0]):                      # штриховка: сливаем ячейки по столбцу
            j = 0
            while j < G.shape[1]:
                if G[i, j]:
                    j2 = j
                    while j2 + 1 < G.shape[1] and G[i, j2 + 1]:
                        j2 += 1
                    a, b = self.p(us[i], vs[j]), self.p(us[i + 1], vs[j2 + 1])
                    ax.add_patch(Rectangle((min(a[0], b[0]), min(a[1], b[1])), abs(b[0] - a[0]), abs(b[1] - a[1]),
                                           fc="none", ec="k", hatch=HATCH, lw=0, zorder=1))
                    j = j2 + 1
                else:
                    j += 1
        nu, nv = G.shape
        Gp = np.zeros((nu + 2, nv + 2), int)
        Gp[1:-1, 1:-1] = G
        hor, ver = [], []
        for i in range(nu):
            for j in range(nv + 1):
                if Gp[i + 1, j] != Gp[i + 1, j + 1]:
                    hor.append((vs[j], us[i], us[i + 1]))
        for i in range(nu + 1):
            for j in range(nv):
                if Gp[i, j + 1] != Gp[i + 1, j + 1]:
                    ver.append((us[i], vs[j], vs[j + 1]))

        def merge(lst):
            out = []
            for c, a, b in sorted(lst):
                if out and abs(out[-1][0] - c) < 1e-9 and abs(out[-1][2] - a) < 1e-9:
                    out[-1] = (c, out[-1][1], b)
                else:
                    out.append((c, a, b))
            return out
        edges = [((a, c), (b, c)) for c, a, b in merge(hor)] + [((c, a), (c, b)) for c, a, b in merge(ver)]
        for a, b in edges:
            self.line(a, b)
        for (cu, cv, r) in circles:
            c = self.p(cu, cv)
            ax.add_patch(Circle(c, r * self.k, fc="none", ec="k", hatch=HATCH, lw=0, zorder=1.6))
            self.sh.circle(c, r * self.k)
        return edges


# ============================================================================================ разрез: видимые рёбра
_AX = {"x": 0, "y": 1, "z": 2}


def edges_behind(cav, metal, posts, C, axis, value, look, ua, va):
    """Видимые рёбра полости ЗА секущей плоскостью (разрез ГОСТ 2.305; замечание рецензента 13.11.2026, п. 7).
    cav / metal - коробки ((x0, x1), (y0, y1), (z0, z1)) в мм модели (полость = объединение cav минус metal, металл
    вне полости и внутри куба C×C×C); posts - штыри с осью Y: dict(xc, zc, r, ybot, ytop). Плоскость coord[axis] =
    value, взгляд look = ±1 вдоль оси (остаётся часть по направлению взгляда). Карта глубины на сетке границ коробок:
    для каждой ячейки плоскости, лежащей в полости, луч по направлению взгляда до первого металла (или выход из куба -
    «насквозь»). Ребро - общая граница двух ячеек полости с разной встреченной поверхностью. Возвращает отрезки
    ((u0, v0), (u1, v1)) в мм модели (оси ua, va плоскости)."""
    i, iu, iv = _AX[axis], _AX[ua], _AX[va]
    eps = 1e-9

    def in_box(p, b):
        return all(b[k][0] < p[k] < b[k][1] for k in range(3))

    def post_at(p):
        for n, po in enumerate(posts):
            if po["ybot"] < p[1] < po["ytop"] and (p[0] - po["xc"]) ** 2 + (p[2] - po["zc"]) ** 2 < po["r"] ** 2:
                return n
        return None

    def air(p):
        if not all(0 < p[k] < C for k in range(3)):
            return True
        return any(in_box(p, b) for b in cav) and not any(in_box(p, b) for b in metal) and post_at(p) is None

    if axis == "y":                                   # штыри вдоль взгляда: допускаются только рассечённые
        for po in posts:
            behind = po["ytop"] <= value if look < 0 else po["ybot"] >= value
            if behind:
                raise ValueError("edges_behind: штырь целиком за плоскостью вида вдоль Y - не поддержано")

    def bounds(k):
        s = {0.0, C}
        for b in list(cav) + list(metal):
            s |= {b[k][0], b[k][1]}
        for po in posts:
            if k == 1:
                s |= {po["ybot"], po["ytop"]}
            elif axis != "y":
                c = po["xc"] if k == 0 else po["zc"]
                s |= {c - po["r"], c + po["r"]}
                if i != 1:                            # ширина следа рассечённого штыря
                    oc = po["zc"] if i == 2 else po["xc"]
                    if abs(value - oc) < po["r"]:
                        hw = (po["r"] ** 2 - (value - oc) ** 2) ** 0.5
                        s |= {c - hw, c + hw}
        return sorted(x for x in s if -eps <= x <= C + eps)

    us, vs, ws = bounds(iu), bounds(iv), bounds(i)

    def hit(u, v):
        """None - металл в плоскости; иначе метка первой встреченной поверхности."""
        p = [0.0, 0.0, 0.0]
        p[iu], p[iv], p[i] = u, v, value
        if not air(p):
            return None
        bk = [w for w in ws if (w - value) * look > eps]
        for po in posts:                              # пересечения луча с цилиндром штыря
            if axis == "y":
                continue
            o = po["zc"] if i == 2 else po["xc"]
            c = po["xc"] if i == 2 else po["zc"]
            uu = p[0] if i == 2 else p[2]
            if po["ybot"] < p[1] < po["ytop"] and abs(uu - c) < po["r"]:
                h = (po["r"] ** 2 - (uu - c) ** 2) ** 0.5
                bk += [w for w in (o - h, o + h) if (w - value) * look > eps]
        bk = sorted(set(bk), key=lambda w: (w - value) * look)
        prev = value
        for w in bk + [value + look * (C + 1.0)]:
            q = list(p)
            q[i] = (prev + w) / 2
            if not (0 < q[i] < C):
                return "насквозь"
            if not air(q):
                n = post_at(q)
                return ("штырь", n) if n is not None else round(prev, 6)
            prev = w
        return "насквозь"

    nu, nv = len(us) - 1, len(vs) - 1
    H = [[hit((us[a] + us[a + 1]) / 2, (vs[b] + vs[b + 1]) / 2) for b in range(nv)] for a in range(nu)]
    hor, ver = [], []
    for a in range(nu):
        for b in range(nv - 1):
            h1, h2 = H[a][b], H[a][b + 1]
            if h1 is not None and h2 is not None and h1 != h2:
                hor.append((vs[b + 1], us[a], us[a + 1]))
    for a in range(nu - 1):
        for b in range(nv):
            h1, h2 = H[a][b], H[a + 1][b]
            if h1 is not None and h2 is not None and h1 != h2:
                ver.append((us[a + 1], vs[b], vs[b + 1]))

    def merge(lst):
        out = []
        for c, a, b in sorted(lst):
            if out and abs(out[-1][0] - c) < 1e-9 and abs(out[-1][2] - a) < 1e-9:
                out[-1] = (c, out[-1][1], b)
            else:
                out.append((c, a, b))
        return out
    return [((a, c), (b, c)) for c, a, b in merge(hor)] + [((c, a), (c, b)) for c, a, b in merge(ver)]


def draw_edges(view, edges):
    """Видимые рёбра за секущей плоскостью - сплошная основная (ГОСТ 2.303)."""
    for a, b in edges:
        view.line(a, b)


def flat_frame(sh, edge_pt, normal, dist=8.0, tol="0,02"):
    """Рамка плоскостности ГОСТ 2.308 с выноской ПО НОРМАЛИ к грани (замечание рецензента 13.11.2026, п. 5):
    edge_pt - точка на контуре грани или на её выносной линии (мм листа), normal - наружная нормаль (±1, 0) / (0, ±1);
    dist - длина выноски от грани до рамки."""
    nx, ny = normal
    w = 7.0 + E.cw(E.S25) * len(tol) + 3
    if nx:                                            # грань вертикальная - выноска горизонтальная
        x = edge_pt[0] + nx * dist - (w if nx < 0 else 0)
        y = edge_pt[1] - 3.0
        E.fcf(sh, x, y, ["flat", tol], tip=tuple(edge_pt), side="left" if nx > 0 else "right")
    else:                                             # грань горизонтальная - выноска вертикальная
        x = edge_pt[0] - 3.5
        y = edge_pt[1] + ny * dist - (6.0 if ny < 0 else 0)
        E.fcf(sh, x, y, ["flat", tol], tip=tuple(edge_pt), side="bottom" if ny > 0 else "top")


# ============================================================================================ обозначения
def cut_line(sh, A, B, letter, look, Ls=8.0, gap=1.5, la=7.0):
    """Секущая плоскость ГОСТ 2.305: A, B - точки листа на концах следа плоскости (обычно на контуре изображения);
    штрихи разомкнутой линии наружу (длина Ls, отступ gap от контура; gap = (gA, gB) - свой у каждого конца, например
    штрих за размерными линиями), стрелка взгляда look в 2,5 мм от внешнего конца штриха, буква 5 мм снаружи."""
    A, B = np.array(A, float), np.array(B, float)
    d = (B - A) / np.linalg.norm(B - A)
    a = np.array(look, float) / np.linalg.norm(look)
    gA, gB = gap if isinstance(gap, (tuple, list)) else (gap, gap)
    for end, out, g in ((A, -d, gA), (B, d, gB)):
        s0 = end + out * g
        s1 = s0 + out * Ls
        sh.line(tuple(s0), tuple(s1), LW_CUT)
        q = s1 - out * 2.5
        tip = q + a * la
        sh.line(tuple(q), tuple(tip), E.LW_THIN, track=False)
        sh.arrow(tuple(tip), tuple(a), L=3.5, Wd=1.2)
        t = q + a * la * 0.55 + out * 5.0
        sh.text(t[0], t[1], letter, size=E.S50)


def nb(items):
    """ТТ: неразрывные пробелы в «X = 35», «16 × 8», «0,3 мм», чтобы перенос строки не рвал выражение."""
    import re
    out = []
    for s in items:
        s = s.replace(" = ", "\u00a0=\u00a0").replace(" × ", "\u00a0×\u00a0").replace(" - ", "\u00a0– ")
        s = re.sub(r"(\d) (мм|кг|г/см³|мм³|ГГц)", "\\1\u00a0\\2", s)
        out.append(s)
    return out


def white(sh, pad=0.6):
    """Белая подложка под последний текст (разрыв штриховки под размерным числом, ГОСТ 2.307/2.306)."""
    sh.texts[-1].set_bbox(dict(fc="white", ec="none", pad=pad))
    sh.texts[-1].set_zorder(5)


def gap(sh, at, along, half=1.0):
    """Разрыв тонкой выносной линии у чужой стрелки (ГОСТ 2.307: при недостатке места для стрелки близко
    расположенную выносную линию допускается прерывать). at - точка листа на линии (обычно уровень размерной линии
    со стрелкой), along - 'v' | 'h' - направление разрываемой линии; разрыв ±half мм. Обновляет и sh.segs (check)."""
    at = np.array(at, float)
    for ln in reversed(sh.ax.lines):
        xs, ys = ln.get_xdata(), ln.get_ydata()
        if len(xs) != 2:
            continue
        p, q = np.array([xs[0], ys[0]], float), np.array([xs[1], ys[1]], float)
        d = q - p
        L = float(np.linalg.norm(d))
        if L < 2 * half + 0.5:
            continue
        u = d / L
        if (along == "v" and abs(u[0]) > 1e-6) or (along == "h" and abs(u[1]) > 1e-6):
            continue
        t = float(np.dot(at - p, u))
        if not (half < t < L - half) or np.linalg.norm(p + u * t - at) > 0.05:
            continue
        g0, g1 = p + u * (t - half), p + u * (t + half)
        ln.set_data([p[0], g0[0]], [p[1], g0[1]])
        sh.ax.plot([g1[0], q[0]], [g1[1], q[1]], color=ln.get_color(), lw=ln.get_linewidth(),
                   ls=ln.get_linestyle(), solid_capstyle="butt")
        for i, (a, b) in enumerate(sh.segs):
            if (np.allclose(a, p) and np.allclose(b, q)) or (np.allclose(a, q) and np.allclose(b, p)):
                sh.segs[i:i + 1] = [(tuple(p), tuple(g0)), (tuple(g1), tuple(q))]
                break
        return
    raise ValueError("gap: линия (%s) через (%.2f, %.2f) не найдена" % (along, at[0], at[1]))


def axes_icon(sh, at, lu, lv, du=(1, 0), dv=(0, 1), L=9.0):
    """Значок осей координат: из точки at стрелки du, dv длиной L, буквы осей 3,5 за остриём."""
    x, y = at
    for (dx, dy), lab in ((du, lu), (dv, lv)):
        q = (x + dx * L, y + dy * L)
        sh.line((x, y), q, E.LW_THIN, track=False)
        sh.arrow(q, (dx, dy), L=2.2, Wd=0.9)
        sh.text(q[0] + dx * 3.2, q[1] + dy * 3.6, lab, size=E.S35)


def wavy(sh, p, q, amp=0.8, wl=6.0):
    """Тонкая волнистая линия обрыва (ГОСТ 2.303) от p до q (мм листа)."""
    p, q = np.array(p, float), np.array(q, float)
    L = np.linalg.norm(q - p)
    d = (q - p) / L
    n = np.array([-d[1], d[0]])
    t = np.linspace(0, L, max(8, int(L / wl * 12)))
    pts = p[None, :] + t[:, None] * d[None, :] + (amp * np.sin(2 * np.pi * t / wl))[:, None] * n[None, :]
    sh.ax.plot(pts[:, 0], pts[:, 1], color="k", lw=E.LW_THIN * E.PT)


def finish(sh, pdf, out_dir, name, log):
    """Проверка наездов + сохранение: страница PDF, PNG 110 dpi, DXF листа."""
    import os
    sh.texts = [t for t in sh.texts if t.get_text().strip()]     # пустое верхнее отклонение (35-0,62) - не текст
    bad = sh.check()
    log.append("%s: %s" % (name, "наездов нет" if not bad else "НАЕЗДЫ %d" % len(bad)))
    log += ["   " + b for b in bad]
    zd = os.environ.get("TEES_ZOOM")                  # отладка: копия листа 300 dpi для осмотра мелочей
    if zd:
        sh.fig.savefig(os.path.join(zd, name + "_300.png"), dpi=300)
    sh.to_dxf(out_dir / (name + ".dxf"))
    sh.save(pdf, out_dir / (name + ".png"))
    return bad

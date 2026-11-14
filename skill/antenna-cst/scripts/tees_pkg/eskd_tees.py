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

    def dim(self, a, b, off, s, orient="h", tpos=0.5, size=E.S35):
        self.sh.dim(self.p(*a), self.p(*b), off, s, orient, tpos, size)

    def DH(self, P, Q, at, s, tpos=0.5, size=E.S35):
        """Горизонтальный (по листу) размер между точками модели P, Q; размерная линия - на v = at модели."""
        sp, sq = self.p(*P), self.p(*Q)
        yl = self.p(0, at)[1]
        hi, lo = max(sp[1], sq[1]), min(sp[1], sq[1])
        off = max(yl - hi, 1e-6) if yl >= hi - 1e-9 else min(yl - lo, -1e-6)
        if lo + 1e-9 < yl < hi - 1e-9:
            raise ValueError("размерная линия между точками: %s" % s)
        self.sh.dim(sp, sq, off, s, "h", tpos, size)

    def DV(self, P, Q, at, s, tpos=0.5, size=E.S35):
        """Вертикальный (по листу) размер между точками модели P, Q; размерная линия - на u = at модели."""
        sp, sq = self.p(*P), self.p(*Q)
        xl = self.p(at, 0)[0]
        hi, lo = max(sp[0], sq[0]), min(sp[0], sq[0])
        off = max(xl - hi, 1e-6) if xl >= hi - 1e-9 else min(xl - lo, -1e-6)
        if lo + 1e-9 < xl < hi - 1e-9:
            raise ValueError("размерная линия между точками: %s" % s)
        self.sh.dim(sp, sq, off, s, "v", tpos, size)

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
    bad = sh.check()
    log.append("%s: %s" % (name, "наездов нет" if not bad else "НАЕЗДЫ %d" % len(bad)))
    log += ["   " + b for b in bad]
    zd = os.environ.get("TEES_ZOOM")                  # отладка: копия листа 300 dpi для осмотра мелочей
    if zd:
        sh.fig.savefig(os.path.join(zd, name + "_300.png"), dpi=300)
    sh.to_dxf(out_dir / (name + ".dxf"))
    sh.save(pdf, out_dir / (name + ".png"))
    return bad

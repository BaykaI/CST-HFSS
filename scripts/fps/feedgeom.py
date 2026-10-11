# -*- coding: utf-8 -*-
"""Генератор VBA-геометрии волноводного тракта 10x5 мм (eps 2.55, E || x, широкая стенка по y, ось z).
Все блоки - в компоненте comp, материал 'wg' (и 'ld1..3' для нагрузок). Координаты в мм (числа)."""
import math

import numpy as np

B, A = 5.0, 10.0          # узкая (x, вдоль E) и широкая (y) стенки


class Geo:
    def __init__(self, comp="FEED"):
        self.comp = comp
        self.vba = []
        self.n = 0

    def _name(self, p):
        self.n += 1
        return "%s%d" % (p, self.n)

    def box(self, x1, x2, y1, y2, z1, z2, mat="wg", p="S"):
        nm = self._name(p)
        self.vba.append('With Brick\n.Reset\n.Name "%s"\n.Component "%s"\n.Material "%s"\n'
                        '.Xrange "%.4f", "%.4f"\n.Yrange "%.4f", "%.4f"\n.Zrange "%.4f", "%.4f"\n.Create\nEnd With'
                        % (nm, self.comp, mat, min(x1, x2), max(x1, x2), min(y1, y2), max(y1, y2), min(z1, z2),
                           max(z1, z2)))
        return nm

    def straight(self, X, Y, z1, z2):
        return self.box(X - B / 2, X + B / 2, Y - A / 2, Y + A / 2, z1, z2)

    def _sbend_poly(self, c1, c2, z1, L, half, n=40):
        """Граница S-изгиба: центр c(z) = c1 + (c2-c1)(1-cos(pi s))/2, смещение по нормали ±half."""
        s = np.linspace(0, 1, n)
        zz = z1 + L * s
        cc = c1 + (c2 - c1) * (1 - np.cos(np.pi * s)) / 2
        dc = (c2 - c1) * np.pi / (2 * L) * np.sin(np.pi * s)       # dc/dz
        nrm = np.stack([np.ones_like(dc), -dc], 1) / np.sqrt(1 + dc ** 2)[:, None]   # нормаль в (c, z)
        left = np.stack([cc + half * nrm[:, 0], zz + half * nrm[:, 1]], 1)
        right = np.stack([cc - half * nrm[:, 0], zz - half * nrm[:, 1]], 1)
        # концы подрезать до плоскостей z1, z1+L (на концах наклон 0, смещение по z нулевое)
        return np.vstack([left, right[::-1]])

    def sbend(self, plane, fixed, c1, c2, z1, L):
        """plane='E': смещение по x (ширина B), выдавливание по y на A вокруг fixed=Y.
           plane='H': смещение по y (ширина A), выдавливание по x на B вокруг fixed=X."""
        if plane == "E":
            return self.sbend2("x", fixed, c1, c2, z1, L, B, A)
        return self.sbend2("y", fixed, c1, c2, z1, L, A, B)

    def sbend2(self, axis, fixed, c1, c2, z1, L, w, th):
        """S-изгиб со смещением вдоль axis ('x'|'y'): ширина w вдоль axis, толщина th вдоль другой оси
        (вокруг fixed)."""
        if abs(c2 - c1) < 1e-6:
            if axis == "x":
                return self.box(c1 - w / 2, c1 + w / 2, fixed - th / 2, fixed + th / 2, z1, z1 + L)
            return self.box(fixed - th / 2, fixed + th / 2, c1 - w / 2, c1 + w / 2, z1, z1 + L)
        poly = self._sbend_poly(c1, c2, z1, L, w / 2)
        nm = self._name("SB")
        if axis == "x":
            # нормаль +y, u = x, v = -z; CST выдавливает этот профиль в сторону -y -> начало в y = fixed + th/2
            wcs = 'WCS.ActivateWCS "local"\nWCS.SetNormal 0, 1, 0\nWCS.SetOrigin 0, %.4f, 0\nWCS.SetUVector 1, 0, 0\n' % (
                fixed + th / 2)
            pts = [(p[0], -p[1]) for p in poly]
        else:
            # нормаль +x, u = y, v = n × u = z; начало в x = fixed - th/2
            wcs = 'WCS.ActivateWCS "local"\nWCS.SetNormal 1, 0, 0\nWCS.SetOrigin %.4f, 0, 0\nWCS.SetUVector 0, 1, 0\n' % (
                fixed - th / 2)
            pts = [(p[0], p[1]) for p in poly]
        txt = "\n".join('.%s "%.4f", "%.4f"' % ("Point" if i == 0 else "LineTo", u, v)
                        for i, (u, v) in enumerate(pts + [pts[0]]))
        self.vba.append(wcs + 'With Polygon\n.Reset\n.Name "p%s"\n.Curve "c%s"\n%s\n.Create\nEnd With\n'
                              'With ExtrudeCurve\n.Reset\n.Name "%s"\n.Component "%s"\n.Material "wg"\n.Thickness "%.4f"\n'
                              '.Twistangle "0.0"\n.Taperangle "0.0"\n.DeleteProfile "True"\n.Curve "c%s:p%s"\n.Create\nEnd With\n'
                              'WCS.ActivateWCS "global"' % (nm, nm, txt, nm, self.comp, th, nm, nm))
        return nm

    def twist(self, X, Y, z1, L, wx, wy):
        """Плавная скрутка на 90°: профиль wx × wy (по x, y) в z1 -> wy × wx в z1 + L."""
        nm = self._name("TW")
        pts = [(-wx / 2, -wy / 2), (wx / 2, -wy / 2), (wx / 2, wy / 2), (-wx / 2, wy / 2), (-wx / 2, -wy / 2)]
        txt = "\n".join('.%s "%.4f", "%.4f"' % ("Point" if i == 0 else "LineTo", u, v) for i, (u, v) in enumerate(pts))
        self.vba.append('WCS.ActivateWCS "local"\nWCS.SetNormal 0, 0, 1\nWCS.SetOrigin %.4f, %.4f, %.4f\n'
                        'WCS.SetUVector 1, 0, 0\nWith Polygon\n.Reset\n.Name "p%s"\n.Curve "c%s"\n%s\n.Create\nEnd With\n'
                        'With ExtrudeCurve\n.Reset\n.Name "%s"\n.Component "%s"\n.Material "wg"\n.Thickness "%.4f"\n'
                        '.Twistangle "90"\n.Taperangle "0.0"\n.DeleteProfile "True"\n.Curve "c%s:p%s"\n.Create\nEnd With\n'
                        'WCS.ActivateWCS "global"' % (X, Y, z1, nm, nm, txt, nm, self.comp, L, nm, nm))
        return nm
    def branch_coupler(self, Xc, Y, zc, Lb, w1, w2, sp, Lz=10.0, sign=1, nb=3):
        """E-плоскостной 3-шлейфный ответвитель (coupler.py). sign=+1: волновод A (вход/прямой) при x > Xc.
        -> словарь X-координат: 'thru', 'coup' и z концов."""
        xa = Xc + sign * (Lb / 2 + B / 2)
        xb = Xc - sign * (Lb / 2 + B / 2)
        self.straight(xa, Y, zc - Lz, zc + Lz)
        self.straight(xb, Y, zc - Lz, zc + Lz)
        brs = ((-sp, w1), (0.0, w2), (sp, w1)) if nb == 3 else \
            ((-1.5 * sp, w1), (-0.5 * sp, w2), (0.5 * sp, w2), (1.5 * sp, w1))          # 4 шлейфа
        for zz, w in brs:
            self.box(Xc - Lb / 2, Xc + Lb / 2, Y - A / 2, Y + A / 2, zc + zz - w / 2, zc + zz + w / 2)
        return dict(thru=xa, coup=xb, z1=zc - Lz, z2=zc + Lz)

    def riblet(self, X, Yc, zc, Ls, wc, hc, Lc, t=1.505, Lz=18.0, sign=1):
        """Мост Риблета (riblet.py). sign=+1: волновод A (вход/прямой) при y > Yc. Ёмкостный выступ от x = X + B/2."""
        ya = Yc + sign * (t / 2 + A / 2)
        yb = Yc - sign * (t / 2 + A / 2)
        zc1, zc2 = zc - Lc / 2, zc + Lc / 2
        xt = X + B / 2 - hc                      # верх под выступом
        for yy in (ya, yb):
            # волноводы - только вне зоны связи; в зоне связи одна область шириной wc (гасит H30)
            self.straight(X, yy, zc - Lz, zc - Ls / 2)
            self.straight(X, yy, zc + Ls / 2, zc + Lz)
        self.box(X - B / 2, X + B / 2, Yc - wc / 2, Yc + wc / 2, zc - Ls / 2, zc1)
        self.box(X - B / 2, X + B / 2, Yc - wc / 2, Yc + wc / 2, zc2, zc + Ls / 2)
        self.box(X - B / 2, xt, Yc - wc / 2, Yc + wc / 2, zc1, zc2)       # под выступом (фон PEC = выступ)
        return dict(thru=ya, coup=yb, z1=zc - Lz, z2=zc + Lz)

    def load(self, X, Y, z_open, direction=-1, Ls=(4.0, 4.0, 5.0)):
        """Поглощающая нагрузка: 3 ступени ld1..ld3 от z_open в сторону direction, в конце - PEC (фон)."""
        z = z_open
        for i, L in enumerate(Ls):
            z2 = z + direction * L
            self.box(X - B / 2, X + B / 2, Y - A / 2, Y + A / 2, z, z2, mat="ld%d" % (i + 1), p="LD")
            z = z2
        return z

    def text(self):
        return "\n".join(self.vba)


def load_materials():
    """Нагрузочные материалы: eps 2.55, нарастающая проводимость."""
    out = ""
    for i, s in enumerate((0.3, 1.0, 3.0)):
        out += ('\nWith Material\n .Reset\n .Name "ld%d"\n .FrqType "all"\n .Type "Normal"\n .Epsilon "2.55"\n'
                ' .Mu "1"\n .Sigma "%g"\n .Colour "0.2", "0.2", "0.2"\n .Create\nEnd With' % (i + 1, s))
    return out

D = 11.505
XC = [-1.5 * D, -0.5 * D, 0.5 * D, 1.5 * D]
YR = [-1.5 * D, -0.5 * D, 0.5 * D, 1.5 * D]


def build_quad(g, CP, RB):
    """Квадрант 1:16 (локальные X, Y от центра квадранта, вход z = -5, выходы z = 216)."""
    off = lambda c: c["Lb"] / 2 + B / 2
    Yx = -11.5
    # --- дерево по x
    xa_A = -8.55
    cA = g.branch_coupler(xa_A + off(CP["cA"]), Yx, 15.0, sign=-1, **CP["cA"])      # 5..25
    g.straight(cA["thru"], Yx, -5.0, 5.0)                                           # вход
    g.load(cA["coup"], Yx, 5.0, -1, (3, 3, 4))
    xin_B = XC[0] + (XC[1] - XC[0]) / 2 - off(CP["cB"])     # вход cB (прямой) при центре -11.5
    xin_C = XC[2] + (XC[3] - XC[2]) / 2 - off(CP["cC"])
    g.sbend("E", Yx, cA["thru"], xin_B, 25.0, 25.0)
    g.sbend("E", Yx, cA["coup"], xin_C, 25.0, 25.0)
    g.straight(xin_B, Yx, 50.0, 60.0)
    g.straight(xin_C, Yx, 50.0, 60.0)
    cB = g.branch_coupler(xin_B + off(CP["cB"]), Yx, 70.0, sign=-1, **CP["cB"])     # 60..80
    cC = g.branch_coupler(xin_C + off(CP["cC"]), Yx, 70.0, sign=-1, **CP["cC"])
    g.load(cB["coup"], Yx, 60.0, -1, (3, 3, 4))
    g.load(cC["coup"], Yx, 60.0, -1, (3, 3, 4))
    for x1, x2 in ((cB["thru"], XC[0]), (cB["coup"], XC[1]), (cC["thru"], XC[2]), (cC["coup"], XC[3])):
        g.sbend("E", Yx, x1, x2, 80.0, 12.0)
        g.straight(x2, Yx, 92.0, 102.0)
    # --- дерево по y в каждом столбце
    ya_B = YR[0]                        # вход rbB = ряд ранга 0
    ya_C = YR[2]                        # вход rbC = ряд ранга 2
    ZOUT = 216.0
    for X in XC:
        rA = g.riblet(X, Yx + 5.7525, 120.0, sign=-1, **RB["rbA"])                  # прямой при Y = -11.5, связанный 0
        g.load(X, rA["coup"], 102.0, -1, (3, 3, 4))
        g.sbend("H", X, rA["thru"], ya_B, 138.0, 20.0)
        g.sbend("H", X, rA["coup"], ya_C, 138.0, 20.0)
        g.straight(X, ya_B, 158.0, 170.0)
        g.straight(X, ya_C, 158.0, 170.0)
        rBb = g.riblet(X, ya_B + 5.7525, 188.0, sign=-1, **RB["rbB"])               # прямой YR0, связанный YR1
        rCc = g.riblet(X, ya_C + 5.7525, 188.0, sign=-1, **RB["rbC"])               # прямой YR2, связанный YR3
        g.load(X, rBb["coup"], 170.0, -1, (3, 3, 4))
        g.load(X, rCc["coup"], 170.0, -1, (3, 3, 4))
        for Y in YR:
            g.straight(X, Y, 206.0, ZOUT)


    return dict(cA=cA, Yx=Yx, ZOUT=ZOUT)

class TGeo(Geo):
    """Geo с преобразованием координат: (x, y) -> [swap] -> x0 + sx*x', y0 + sy*y'; z -> z0 + z."""
    def __init__(self, comp, x0=0.0, y0=0.0, sx=1, sy=1, z0=0.0, swap=False, share=None):
        super().__init__(comp)
        self.t = (x0, y0, sx, sy, z0, swap)
        if share is not None:          # писать в общий список блоков и общий счётчик имён
            self.vba = share.vba
            self._parent = share

    def _name(self, p):
        if getattr(self, "_parent", None) is not None:
            return self._parent._name(p)
        return Geo._name(self, p)

    def _xy(self, x1, x2, y1, y2):
        x0, y0, sx, sy, z0, sw = self.t
        if sw:
            x1, x2, y1, y2 = y1, y2, x1, x2
        return x0 + sx * x1, x0 + sx * x2, y0 + sy * y1, y0 + sy * y2

    # примитивы после своего преобразования передаются родителю (композиция преобразований), иначе - в Geo
    def _up(self, meth):
        par = getattr(self, "_parent", None)
        if par is not None:
            return getattr(par, meth)
        return lambda *a: getattr(Geo, meth)(self, *a)

    def box(self, x1, x2, y1, y2, z1, z2, mat="wg", p="S"):
        z0 = self.t[4]
        return self._up("box")(*self._xy(x1, x2, y1, y2), z0 + z1, z0 + z2, mat, p)

    def sbend2(self, axis, fixed, c1, c2, z1, L, w, th):
        x0, y0, sx, sy, z0, sw = self.t
        if sw:
            axis = "y" if axis == "x" else "x"
        f = self._up("sbend2")
        if axis == "x":      # смещение по x (в системе родителя)
            return f("x", y0 + sy * fixed, x0 + sx * c1, x0 + sx * c2, z0 + z1, L, w, th)
        return f("y", x0 + sx * fixed, y0 + sy * c1, y0 + sy * c2, z0 + z1, L, w, th)

    def twist(self, X, Y, z1, L, wx, wy):
        x0, y0, sx, sy, z0, sw = self.t
        if sw:
            X, Y, wx, wy = Y, X, wy, wx
        return self._up("twist")(x0 + sx * X, y0 + sy * Y, z0 + z1, L, wx, wy)


def xtree(g, CP, z0, xin=0.0):
    """Дерево 1:4 по x (E || x) на y = 0: вход (xin, 0) на z0, выходы в XC на возвращаемой высоте."""
    off = lambda c: c["Lb"] / 2 + B / 2
    xa = -8.55
    g.straight(xin, 0.0, z0, z0 + 5)
    g.sbend("E", 0.0, xin, xa, z0 + 5, 25.0)             # плавный: крутой изгиб 12 мм давал резонанс на 14.03 ГГц
    g.straight(xa, 0.0, z0 + 30, z0 + 40)
    zA = z0 + 40
    cA = g.branch_coupler(xa + off(CP["cA"]), 0.0, zA + 10, sign=-1, **CP["cA"])
    g.load(cA["coup"], 0.0, zA, -1, (3, 3, 4))
    xin_B = XC[0] + (XC[1] - XC[0]) / 2 - off(CP["cB"])
    xin_C = XC[2] + (XC[3] - XC[2]) / 2 - off(CP["cC"])
    g.sbend("E", 0.0, cA["thru"], xin_B, zA + 20, 25.0)
    g.sbend("E", 0.0, cA["coup"], xin_C, zA + 20, 25.0)
    g.straight(xin_B, 0.0, zA + 45, zA + 55)
    g.straight(xin_C, 0.0, zA + 45, zA + 55)
    cB = g.branch_coupler(xin_B + off(CP["cB"]), 0.0, zA + 65, sign=-1, **CP["cB"])
    cC = g.branch_coupler(xin_C + off(CP["cC"]), 0.0, zA + 65, sign=-1, **CP["cC"])
    g.load(cB["coup"], 0.0, zA + 55, -1, (3, 3, 4))
    g.load(cC["coup"], 0.0, zA + 55, -1, (3, 3, 4))
    for x1, x2 in ((cB["thru"], XC[0]), (cB["coup"], XC[1]), (cC["thru"], XC[2]), (cC["coup"], XC[3])):
        g.sbend("E", 0.0, x1, x2, zA + 75, 12.0)
    return zA + 87


TWL = 20.0


def build_quad2(g, CP, RB=None):
    """Квадрант 1:16: дерево по x -> 4 скрутки -> 4 дерева по y (то же дерево с перестановкой осей) -> 16 скруток.
    Вход (0, 0) на z = -5 (E || x), выходы (XC[c], YR[r]) на ZOUT (E || x)."""
    z1 = xtree(g, CP, -5.0)                                   # 109
    # скрутки соседних столбцов/элементов - в шахматном порядке по z (стенки между ними не тоньше 1.5 мм)
    for c, X in enumerate(XC):
        zt = z1 + (TWL if c % 2 else 0.0)
        if c % 2:
            g.straight(X, 0.0, z1, zt)
        g.twist(X, 0.0, zt, TWL, B, A)                        # E || x -> E || y
        if not c % 2:
            g.box(X - A / 2, X + A / 2, -B / 2, B / 2, zt + TWL, z1 + 2 * TWL)
    z2 = z1 + 2 * TWL
    for X in XC:
        gy = TGeo(g.comp, X, 0.0, 1, 1, 0.0, swap=True, share=g)
        z3 = xtree(gy, CP, z2)
    for c, X in enumerate(XC):
        for r, Y in enumerate(YR):
            odd = (c + r) % 2
            zt = z3 + (TWL if odd else 0.0)
            if odd:
                g.box(X - A / 2, X + A / 2, Y - B / 2, Y + B / 2, z3, zt)
            g.twist(X, Y, zt, TWL, A, B)                      # E || y -> E || x
            g.straight(X, Y, zt + TWL, z3 + 2 * TWL + 5)
    return dict(ZOUT=z3 + 2 * TWL + 5, Yx=0.0, xin=0.0)

def cyl(g, X, Y, z1, z2, r, mat, ri=0.0):
    """Цилиндр вдоль z (с учётом сдвига/зеркала TGeo; для коаксиальных линий задержки)."""
    gg, x0, y0, sx, sy, z0 = g, 0.0, 0.0, 1, 1, 0.0
    while isinstance(gg, TGeo):
        a0, b0, a1, b1, c0, sw = gg.t
        if sw:
            X, Y = Y, X
        X, Y, z1, z2 = a0 + a1 * X, b0 + b1 * Y, c0 + z1, c0 + z2
        gg = getattr(gg, "_parent", None) or None
        if gg is None:
            break
    nm = g._name("CY")
    g.vba.append('With Cylinder\n.Reset\n.Name "%s"\n.Component "%s"\n.Material "%s"\n.OuterRadius "%.4f"\n'
                 '.InnerRadius "%.4f"\n.Axis "z"\n.Zrange "%.4f", "%.4f"\n.Xcenter "%.4f"\n.Ycenter "%.4f"\n'
                 '.Segments "0"\n.Create\nEnd With' % (nm, g.comp, mat, r, ri, min(z1, z2), max(z1, z2), X, Y))
    return nm


def build_comparator(g, CD, QX=23.0115):
    """Сравнивающее устройство Σ/Δ на 4 мостах CD (3 дБ) + 90° секции + коаксиальные ЛЗ.
    Низ z = 0: выходы Σ, Δel, Δaz (+ нагрузка ΔΔ); верх ZTOP: входы 4 квадрантов (±QX, ±QX), E || x."""
    off = CD["Lb"] / 2 + B / 2
    CD = dict(CD, nb=4)                                                      # 4-шлейфный мост cD4
    XS, XD = -10.0, 10.0
    # H3 (Σ, Δel) и H4 (Δaz, ΔΔ): волноводы друг над другом по y (E || y)
    for X in (XS, XD):
        gs = TGeo(g.comp, X, 0.0, 1, 1, 0.0, swap=True, share=g)
        gs.straight(-off, 0.0, 0.0, 5.0)
        gs.straight(off, 0.0, 0.0, 5.0) if X == XS else gs.load(off, 0.0, 5.0, -1, (1.5, 1.5, 2.0))
        gs.branch_coupler(0.0, 0.0, 15.0, sign=-1, **CD)                     # 5..25
        gs.sbend("E", 0.0, -off, -QX, 25.0, 30.0)                            # к нижней паре
        gs.sbend("E", 0.0, off, QX, 25.0, 30.0)                              # к верхней паре
        gs.straight(-QX, 0.0, 55.0, 70.0)                                    # опорное плечо
        g.box(X - 7.0, X + 7.0, QX - B / 2, QX + B / 2, 55.0, 70.0)          # 90° секция (широкий волновод)
        for Y in (-QX, QX):
            g.twist(X, Y, 70.0, 20.0, A, B)                                  # E || y -> E || x
    # изгибы по x к мостам H1 (низ, y = -QX) и H2 (верх, y = +QX)
    for Y in (-QX, QX):
        g.sbend("E", Y, XS, -off, 90.0, 20.0)
        g.sbend("E", Y, XD, off, 90.0, 20.0)
        g.branch_coupler(0.0, Y, 120.0, sign=-1, **CD)                       # 110..130
        g.sbend("E", Y, -off, -QX, 130.0, 50.0)                              # к q0 / q2
        g.sbend("E", Y, off, QX, 130.0, 50.0)                                # к q1 / q3
        g.straight(-QX, Y, 180.0, 195.0)
        g.box(QX - B / 2, QX + B / 2, Y - 7.0, Y + 7.0, 180.0, 195.0)        # 90° секция на q1 / q3
        for X in (-QX, QX):                                                  # коаксиальная ЛЗ с переходами
            g.straight(X, Y, 195.0, 202.0)
            cyl(g, X, Y, 202.0, 258.0, 2.0, "ptfe")
            cyl(g, X, Y, 202.0, 258.0, 0.6, "PEC")
            g.straight(X, Y, 258.0, 265.0)
    return dict(ZTOP=265.0, outs=dict(S=(XS, -off), Del=(XS, off), Daz=(XD, -off)))

def xtree2(g, CP, z0, Lz=8.0, ld=(2.0, 2.0, 2.0), LB=25.0, LS=12.0):
    """Компактное дерево 1:4 по x (E || x) на y = 0: вход прямо на оси прямого плеча cA (x = XA2), без входного изгиба.
    Нагрузки 6 мм, ответвители ±Lz. -> высота."""
    off = lambda c: c["Lb"] / 2 + B / 2
    nl = sum(ld)
    xa = XA2
    zA = z0 + nl
    g.straight(xa, 0.0, z0, zA)                                               # вход (над нагрузкой cA)
    cA = g.branch_coupler(xa + off(CP["cA"]), 0.0, zA + Lz, Lz=Lz, sign=-1, **CP["cA"])
    g.load(cA["coup"], 0.0, zA, -1, ld)
    xin_B = XC[0] + (XC[1] - XC[0]) / 2 - off(CP["cB"])
    xin_C = XC[2] + (XC[3] - XC[2]) / 2 - off(CP["cC"])
    z = zA + 2 * Lz
    g.sbend("E", 0.0, cA["thru"], xin_B, z, LB)
    g.sbend("E", 0.0, cA["coup"], xin_C, z, LB)
    z += LB
    g.straight(xin_B, 0.0, z, z + nl)
    g.straight(xin_C, 0.0, z, z + nl)
    z += nl
    cB = g.branch_coupler(xin_B + off(CP["cB"]), 0.0, z + Lz, Lz=Lz, sign=-1, **CP["cB"])
    cC = g.branch_coupler(xin_C + off(CP["cC"]), 0.0, z + Lz, Lz=Lz, sign=-1, **CP["cC"])
    g.load(cB["coup"], 0.0, z, -1, ld)
    g.load(cC["coup"], 0.0, z, -1, ld)
    z += 2 * Lz
    for x1, x2 in ((cB["thru"], XC[0]), (cB["coup"], XC[1]), (cC["thru"], XC[2]), (cC["coup"], XC[3])):
        g.sbend("E", 0.0, x1, x2, z, LS)
    return z + LS


XA2 = -8.55                     # ось входа дерева (прямое плечо первого ответвителя)
TWL2 = 17.5


def build_quad3(g, CP):
    """Компактный квадрант 1:16: дерево по x на y = XA2 -> 4 скрутки (17.5 мм, шахматно) -> 4 дерева по y
    (ось входа = y XA2 = выход дерева по x). Выходы (XC[c], YR[r]) с E || y (каналы повёрнуты, поворот
    поляризации делает сердцевина Фарадея). Вход (XA2, XA2) на z = 0."""
    gx = TGeo(g.comp, 0.0, XA2, 1, 1, 0.0, share=g)
    z1 = xtree2(gx, CP, 0.0)
    for c, X in enumerate(XC):
        zt = z1 + (TWL2 if c % 2 else 0.0)
        if c % 2:
            g.straight(X, XA2, z1, zt)
        g.twist(X, XA2, zt, TWL2, B, A)                                        # E || x -> E || y
        if not c % 2:
            g.box(X - A / 2, X + A / 2, XA2 - B / 2, XA2 + B / 2, zt + TWL2, z1 + 2 * TWL2)
    z2 = z1 + 2 * TWL2
    for X in XC:
        gy = TGeo(g.comp, X, 0.0, 1, 1, 0.0, swap=True, share=g)
        z3 = xtree2(gy, CP, z2)
    for X in XC:
        for Y in YR:
            g.box(X - A / 2, X + A / 2, Y - B / 2, Y + B / 2, z3, z3 + 3.0)   # выход E || y
    return dict(ZOUT=z3 + 3.0, xin=XA2, yin=XA2)

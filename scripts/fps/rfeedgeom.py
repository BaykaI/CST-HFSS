# -*- coding: utf-8 -*-
"""ВОЗДУШНЫЙ тракт: двухгребневый волновод 10 x 5 мм (гребни WR x HR на стенках, нормальных к E, зазор GR).
Подменяет узлы feedgeom (прямой участок, E-изгиб, ответвитель, нагрузка, скрутка) гребневыми версиями.
Канал = объединение пустотных (Vacuum) тел в фоне PEC; гребень = отсутствие тела (металл фона) - без булевых
операций: каждое сечение - 3 части (две боковые на полную высоту и центральная высотой GR).
Нагрузки - материалы rl1..rl3 (eps 1, нарастающая проводимость).
Импорт этого модуля меняет поведение feedgeom.Geo / TGeo (build_quad3 и т.д. строят воздушный тракт)."""
import numpy as np

import feedgeom as fg
from feedgeom import A, B, Geo

WR, GR = 3.0, 1.5
HR = (B - GR) / 2
MAT = "Vacuum"


def rbox(self, x1, x2, y1, y2, z1, z2, mat=None, p="S"):
    """Гребневое сечение: E вдоль меньшей стороны прямоугольника, гребни на её стенках по центру."""
    mat = mat or MAT
    xa, xb, ya, yb = min(x1, x2), max(x1, x2), min(y1, y2), max(y1, y2)
    if (xb - xa) <= (yb - ya):           # E || x, гребни на стенках x = const
        xc, yc = (xa + xb) / 2, (ya + yb) / 2
        self.box(xa, xb, ya, yc - WR / 2, z1, z2, mat, p)
        self.box(xa, xb, yc + WR / 2, yb, z1, z2, mat, p)
        return self.box(xc - GR / 2, xc + GR / 2, yc - WR / 2, yc + WR / 2, z1, z2, mat, p)
    xc, yc = (xa + xb) / 2, (ya + yb) / 2
    self.box(xa, xc - WR / 2, ya, yb, z1, z2, mat, p)
    self.box(xc + WR / 2, xb, ya, yb, z1, z2, mat, p)
    return self.box(xc - WR / 2, xc + WR / 2, yc - GR / 2, yc + GR / 2, z1, z2, mat, p)


def straight(self, X, Y, z1, z2):
    return self.rbox(X - B / 2, X + B / 2, Y - A / 2, Y + A / 2, z1, z2)


def sbend(self, plane, fixed, c1, c2, z1, L):
    """Только E-плоскостной изгиб (смещение по x, E || x): 3 полосы по y."""
    assert plane == "E"
    t = (A - WR) / 2
    self.sbend2("x", fixed - WR / 2 - t / 2, c1, c2, z1, L, B, t)
    self.sbend2("x", fixed + WR / 2 + t / 2, c1, c2, z1, L, B, t)
    return self.sbend2("x", fixed, c1, c2, z1, L, GR, WR)


def branch_coupler(self, Xc, Y, zc, Lb, w1, w2, sp, Lz=10.0, sign=1, nb=4, gb1=0.4, gb2=0.6, wrb=None,
                   w3=None, gb3=None):
    """Гребневой E-плоскостной шлейфный ответвитель (rcoupler.py). sign=+1: волновод A (вход/прямой) при x > Xc."""
    wb = (WR if wrb is None else wrb) / 2                    # полуширина гребня шлейфов
    xa = Xc + sign * (Lb / 2 + B / 2)
    xb = Xc - sign * (Lb / 2 + B / 2)
    self.straight(xa, Y, zc - Lz, zc + Lz)
    self.straight(xb, Y, zc - Lz, zc + Lz)
    if nb == 3:
        brs = ((-sp, w1, gb1), (0.0, w2, gb2), (sp, w1, gb1))
    elif nb == 4:
        brs = ((-1.5 * sp, w1, gb1), (-0.5 * sp, w2, gb2), (0.5 * sp, w2, gb2), (1.5 * sp, w1, gb1))
    else:
        brs = ((-2 * sp, w1, gb1), (-sp, w2, gb2), (0.0, w3, gb3), (sp, w2, gb2), (2 * sp, w1, gb1))
    for zz, w, gb in brs:
        z0 = zc + zz
        self.box(Xc - Lb / 2, Xc + Lb / 2, Y - A / 2, Y - wb, z0 - w / 2, z0 + w / 2, MAT)
        self.box(Xc - Lb / 2, Xc + Lb / 2, Y + wb, Y + A / 2, z0 - w / 2, z0 + w / 2, MAT)
        self.box(Xc - Lb / 2 - HR, Xc + Lb / 2 + HR, Y - wb, Y + wb, z0 - gb / 2, z0 + gb / 2, MAT)
    return dict(thru=xa, coup=xb, z1=zc - Lz, z2=zc + Lz)


LOAD_L = (1.2,) * 12                                  # нагрузка 14.4 мм (ld_robust.py: CST -43.7 дБ, 90% при разбросе -23.6)


def load(self, X, Y, z_open, direction=-1, Ls=None):
    """Поглощающая нагрузка в гребневом волноводе: ступени rl1..rl4 от z_open в сторону direction."""
    z = z_open
    for i, L in enumerate(Ls or LOAD_L):
        z2 = z + direction * L
        self.rbox(X - B / 2, X + B / 2, Y - A / 2, Y + A / 2, z, z2, mat="rl%d" % (i + 1), p="LD")
        z = z2
    return z


LOAD_SIG = (0.0404, 0.0447, 0.0638, 0.0973, 0.1541, 0.2626, 0.4800, 0.7550, 1.2893, 2.1448, 3.7209, 6.3374)


LOAD_EPS = (1.343, 1.005, 1.068, 1.355, 1.386, 1.664, 1.783, 1.917, 2.131, 2.281, 2.450, 1.525)


def load_materials():
    out = ""
    for i, s in enumerate(LOAD_SIG):
        out += ('\nWith Material\n .Reset\n .Name "rl%d"\n .FrqType "all"\n .Type "Normal"\n .Epsilon "%g"\n'
                ' .Mu "1"\n .Sigma "%g"\n .Colour "0.2", "0.2", "0.2"\n .Create\nEnd With'
                % (i + 1, LOAD_EPS[i] if LOAD_EPS else 1.0, s))
    return out


TW_SEG = 1          # число отрезков скрутки (скорость поворота ~ sin^2 по длине)
TW_SIGN = 1         # направление поворота начального профиля отрезка (совпадает с Twistangle CST)


def _twist_prim(self, X, Y, z1, L, wx, wy):
    """Скрутка 90° гребневого профиля wx x wy (гребни на стенках, нормальных меньшей стороне).
    TW_SEG > 1: составная скрутка, углы отрезков по интегралу sin^2 (плавный разгон поворота)."""
    if wx <= wy:          # E || x: гребни на стенках x = ±wx/2, по центру y
        h, g, w = wx / 2, GR / 2, WR / 2
        base = [(-h, -wy / 2), (h, -wy / 2), (h, -w), (g, -w), (g, w), (h, w), (h, wy / 2), (-h, wy / 2),
                (-h, w), (-g, w), (-g, -w), (-h, -w)]
    else:
        h, g, w = wy / 2, GR / 2, WR / 2
        base = [(-wx / 2, -h), (-w, -h), (-w, -g), (w, -g), (w, -h), (wx / 2, -h), (wx / 2, h), (w, h),
                (w, g), (-w, g), (-w, h), (-wx / 2, h)]
    n = max(1, int(TW_SEG))
    s_ = np.linspace(0, 1, n + 1)
    cum = 90.0 * (s_ - np.sin(2 * np.pi * s_) / (2 * np.pi)) if n > 1 else np.array([0.0, 90.0])
    nm = None
    for k in range(n):
        th = np.radians(TW_SIGN * cum[k])
        pts = [(u * np.cos(th) - v * np.sin(th), u * np.sin(th) + v * np.cos(th)) for u, v in base]
        pts = pts + [pts[0]]
        nm = self._name("TW")
        txt = "\n".join('.%s "%.4f", "%.4f"' % ("Point" if i == 0 else "LineTo", u, v) for i, (u, v) in enumerate(pts))
        self.vba.append('WCS.ActivateWCS "local"\nWCS.SetNormal 0, 0, 1\nWCS.SetOrigin %.4f, %.4f, %.4f\n'
                        'WCS.SetUVector 1, 0, 0\nWith Polygon\n.Reset\n.Name "p%s"\n.Curve "c%s"\n%s\n.Create\nEnd With\n'
                        'With ExtrudeCurve\n.Reset\n.Name "%s"\n.Component "%s"\n.Material "%s"\n.Thickness "%.4f"\n'
                        '.Twistangle "%.4f"\n.Taperangle "0.0"\n.DeleteProfile "True"\n.Curve "c%s:p%s"\n.Create\nEnd With\n'
                        'WCS.ActivateWCS "global"' % (X, Y, z1 + L * s_[k], nm, nm, txt, nm, self.comp, MAT, L / n,
                                                      cum[k + 1] - cum[k], nm, nm))
    return nm


def _sbend2_prim(self, axis, fixed, c1, c2, z1, L, w, th):
    """Как feedgeom.Geo.sbend2, но материал MAT."""
    if abs(c2 - c1) < 1e-6:
        if axis == "x":
            return self.box(c1 - w / 2, c1 + w / 2, fixed - th / 2, fixed + th / 2, z1, z1 + L, MAT)
        return self.box(fixed - th / 2, fixed + th / 2, c1 - w / 2, c1 + w / 2, z1, z1 + L, MAT)
    n0 = len(self.vba)
    nm = _orig_sbend2(self, axis, fixed, c1, c2, z1, L, w, th)
    self.vba[n0] = self.vba[n0].replace('.Material "wg"', '.Material "%s"' % MAT)
    return nm


_orig_sbend2 = Geo.sbend2
_orig_box = Geo.box


def _box_prim(self, x1, x2, y1, y2, z1, z2, mat=None, p="S"):
    return _orig_box(self, x1, x2, y1, y2, z1, z2, MAT if mat in (None, "wg") else mat, p)


Geo.rbox = rbox
Geo.straight = straight
Geo.sbend = sbend
Geo.branch_coupler = branch_coupler
Geo.load = load
Geo.twist = _twist_prim
Geo.sbend2 = _sbend2_prim
Geo.box = _box_prim
fg.load_materials = load_materials


def build_quad3(g, CP):
    """Воздушный компактный квадрант: как feedgeom.build_quad3, выходы - гребневые (E || y)."""
    gx = fg.TGeo(g.comp, 0.0, fg.XA2, 1, 1, 0.0, share=g)
    z1 = fg.xtree2(gx, CP, 0.0, **XT)
    for c, X in enumerate(fg.XC):
        zt = z1 + (TWL if c % 2 else 0.0)
        if c % 2:
            g.straight(X, fg.XA2, z1, zt)
        g.twist(X, fg.XA2, zt, TWL, B, A)
        if not c % 2:
            g.rbox(X - A / 2, X + A / 2, fg.XA2 - B / 2, fg.XA2 + B / 2, zt + TWL, z1 + 2 * TWL)
    z2 = z1 + 2 * TWL
    for X in fg.XC:
        gy = fg.TGeo(g.comp, X, 0.0, 1, 1, 0.0, swap=True, share=g)
        z3 = fg.xtree2(gy, CP, z2, **XT)
    for X in fg.XC:
        for Y in fg.YR:
            g.rbox(X - A / 2, X + A / 2, Y - B / 2, Y + B / 2, z3, z3 + 3.0)
    return dict(ZOUT=z3 + 3.0, xin=fg.XA2, yin=fg.XA2)


TWL = 17.5
XT = dict(Lz=12.0, ld=LOAD_L, LB=15.0, LS=8.0)       # укороченные изгибы: 10.7 мм на 15 (-30.4 дБ), 2.9 на 8 (-35)

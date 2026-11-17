# -*- coding: utf-8 -*-
r"""Форма 2 ГОСТ 2.104 (первый лист текстового документа, спецификация). Копия класса Sheet2 из
C:\WORK\gost_redo\viv7kv\backup_1114\generators\vv12lib.py (без изменений)."""
import sys

sys.path.insert(0, r"C:\WORK\gostlib")
import eskd as E  # noqa: E402


class Sheet2(E.Sheet):
    """Форма 2 (ГОСТ 2.104, первый лист текстового документа: спецификация) - form='2'; иначе как eskd.Sheet."""

    def _frame(self, title, code, material, scale, mass, sheet, sheets, org, liter):
        if self.form != "2":
            return super()._frame(title, code, material, scale, mass, sheet, sheets, org, liter)
        self.hstamp = 40
        W, H = self.W, self.H
        S, s_ = E.LW_S, E.LW_THIN
        L = lambda p, q, w=S: self.line(p, q, w, track=False)
        T = lambda x, y, t, sz=E.S25, **kw: self.text(x, y, t, size=sz, track=False, **kw)
        self.poly([(20, 5), (W - 5, 5), (W - 5, H - 5), (20, H - 5)], S, track=False)
        x0, y0 = self.x0, self.y0
        X = lambda x: x0 + x
        Y = lambda y: y0 + y
        self.poly([(X(0), Y(0)), (X(185), Y(0)), (X(185), Y(40)), (X(0), Y(40))], S, track=False)
        self.keepout.append((X(0), Y(0), X(185), Y(40)))
        for xx in (17, 40, 55, 65):
            L((X(xx), Y(0)), (X(xx), Y(40)))
        L((X(7), Y(20)), (X(7), Y(40)))
        for yy in (5, 10, 15, 30, 35):
            L((X(0), Y(yy)), (X(65), Y(yy)), s_)
        for yy in (20, 25):
            L((X(0), Y(yy)), (X(65), Y(yy)))
        for t, xa, xb in (("Изм.", 0, 7), ("Лист", 7, 17), ("№ докум.", 17, 40), ("Подп.", 40, 55), ("Дата", 55, 65)):
            T(X((xa + xb) / 2), Y(22.5), t, 0.6 if xb - xa < 8 else E.S25)
        for i, t in enumerate(("Разраб.", "Пров.", "Н.контр.", "Утв.")):
            T(X(1), Y(17.5 - 5 * i), t, ha="left")
        L((X(65), Y(25)), (X(185), Y(25)))                    # графа 2 сверху 15 мм
        L((X(135), Y(0)), (X(135), Y(25)))
        L((X(135), Y(15)), (X(185), Y(15)))
        L((X(135), Y(20)), (X(185), Y(20)))
        L((X(150), Y(15)), (X(150), Y(25)))
        L((X(165), Y(15)), (X(165), Y(25)))
        for xx in (140, 145):
            L((X(xx), Y(15)), (X(xx), Y(20)), s_)
        T(X(142.5), Y(22.5), "Лит.")
        T(X(157.5), Y(22.5), "Лист")
        T(X(175), Y(22.5), "Листов")
        T(X(157.5), Y(17.5), str(sheet), E.S35)
        T(X(175), Y(17.5), str(sheets), E.S35)
        for i, ch in enumerate(str(liter)[:3]):
            T(X(137.5 + 5 * i), Y(17.5), ch, E.S35)
        T(X(125), Y(32.5), code, min(E.S70, 112 / (E.cw(1.0) * max(len(code), 1))))
        tl = title.split(chr(10))
        sz1 = min(E.S50, 64 / (E.cw(1.0) * max(len(t) for t in tl)))
        for i, t in enumerate(tl):
            T(X(100), Y(12.5 + (len(tl) - 1) * 3.6 - 7.2 * i), t, sz1)
        if org:
            T(X(160), Y(7.5), org, min(E.S35, 46 / (E.cw(1.0) * len(org))))
        yy = 5
        for h, t in ((25, "Инв. № подл."), (35, "Подп. и дата"), (25, "Взам. инв. №"), (25, "Инв. № дубл."),
                     (35, "Подп. и дата")):
            self.poly([(8, yy), (20, yy), (20, yy + h), (8, yy + h)], S, track=False)
            L((13, yy), (13, yy + h))
            T(10.5, yy + h / 2, t, E.S25, rot=90)
            yy += h
        self.poly([(20, H - 19), (90, H - 19), (90, H - 5), (20, H - 5)], S, track=False)
        T(55, H - 12, code, min(E.S50, 66 / (E.cw(1.0) * max(len(code), 1))), rot=180)
        self.keepout.append((20, H - 19, 90, H - 5))
        T(X(95), 2.4, "Копировал")
        T(X(160), 2.4, "Формат %s" % self.fmt)

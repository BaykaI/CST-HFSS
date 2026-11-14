# -*- coding: utf-8 -*-
"""Gerber RS-274X (мм, формат 4.6, регионы G36/G37, вырезы - полярность LPC) и Excellon (мм) для плат патча.
Начало координат файлов - левый нижний угол платы, вид сверху (оба слоя - со стороны Top): X = x + BX/2, Y = y + BY/2."""


def _c(v):
    return "%d" % round(v * 1e6)


def layer(path, title, func, ops, BX, BY):
    """ops - по порядку: ("D"|"C", "poly", [(x,y),...]) или ("D"|"C", "circ", (x, y, d)). Координаты модели (центр платы)."""
    ox, oy = BX / 2, BY / 2
    ap = {}
    for pol, kind, g in ops:
        if kind == "circ":
            ap.setdefault(round(g[2], 4), 11 + len(ap))
    L = ["G04 %s*" % title, "G04 Origin = lower left corner of board, top view, units mm*",
         "%FSLAX46Y46*%", "%MOMM*%", "%%TF.FileFunction,%s*%%" % func, "%TF.Part,Single*%", "%ADD10C,0.100000*%"]
    L += ["%%ADD%dC,%.4f*%%" % (n, d) for d, n in ap.items()]
    L += ["G75*", "G01*"]
    pol_cur = None
    for pol, kind, g in ops:
        if pol != pol_cur:
            L.append("%%LP%s*%%" % pol); pol_cur = pol
        if kind == "poly":
            pts = list(g)
            L += ["G36*", "X%sY%sD02*" % (_c(pts[0][0] + ox), _c(pts[0][1] + oy))]
            L += ["X%sY%sD01*" % (_c(x + ox), _c(y + oy)) for x, y in pts[1:] + pts[:1]]
            L.append("G37*")
        else:
            x, y, d = g
            L += ["D%d*" % ap[round(d, 4)], "X%sY%sD03*" % (_c(x + ox), _c(y + oy))]
    L.append("M02*")
    path.write_text("\n".join(L) + "\n", encoding="ascii")


def outline(path, title, BX, BY):
    L = ["G04 %s - board outline (milling contour), %.2f x %.2f mm*" % (title, BX, BY), "%FSLAX46Y46*%", "%MOMM*%",
         "%TF.FileFunction,Profile,NP*%", "%ADD10C,0.100000*%", "G01*", "%LPD*%", "D10*"]
    pts = [(0, 0), (BX, 0), (BX, BY), (0, BY)]
    L.append("X%sY%sD02*" % (_c(0), _c(0)))
    L += ["X%sY%sD01*" % (_c(x), _c(y)) for x, y in pts[1:] + pts[:1]]
    L.append("M02*")
    path.write_text("\n".join(L) + "\n", encoding="ascii")


def excellon(path, title, holes, plated, BX, BY):
    """holes: [(x, y, d, name)] в координатах модели; d - готовый диаметр отверстия."""
    tools = sorted({round(h[2], 3) for h in holes})
    L = ["M48", ";%s - %s" % (title, "PLATED THROUGH HOLES (PTH)" if plated else "NON-PLATED HOLES (NPTH)"),
         ";Origin = lower left corner of board, top view; finished hole diameters, mm",
         ";TYPE=%s" % ("PLATED" if plated else "NON_PLATED"), "METRIC,LZ", "FMAT,2"]
    L += ["T%dC%.3f" % (i + 1, d) for i, d in enumerate(tools)] + ["%", "G90", "G05"]
    for i, d in enumerate(tools):
        L.append("T%d" % (i + 1))
        L += ["X%.4fY%.4f" % (h[0] + BX / 2, h[1] + BY / 2) for h in holes if round(h[2], 3) == d]
    L.append("M30")
    path.write_text("\n".join(L) + "\n", encoding="ascii")


def parse_gerber(path):
    """Мини-разбор своего Gerber для проверки: список (полярность, тип, данные) в мм от угла платы."""
    ops, ap, pol, cur, inreg = [], {}, "D", None, False
    for ln in path.read_text(encoding="ascii").splitlines():
        if ln.startswith("%ADD"):
            n = int(ln[4:ln.index("C")]); ap[n] = float(ln[ln.index(",") + 1:ln.index("*")])
        elif ln.startswith("%LP"):
            pol = ln[3]
        elif ln == "G36*":
            inreg, cur = True, []
        elif ln == "G37*":
            inreg = False; ops.append((pol, "poly", cur[:-1]))
        elif ln.startswith("D") and ln.endswith("*") and ln[1:-1].isdigit():
            curap = int(ln[1:-1])
        elif ln.startswith("X"):
            x = int(ln[1:ln.index("Y")]) / 1e6; y = int(ln[ln.index("Y") + 1:ln.index("D")]) / 1e6
            if inreg:
                cur.append((x, y))
            elif ln.endswith("D03*"):
                ops.append((pol, "circ", (x, y, ap[curap])))
    return ops

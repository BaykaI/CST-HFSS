# -*- coding: utf-8 -*-
"""Gerber RS-274X (мм, формат 4.6) и Excellon (мм) для двух плат патча с U-щелями.
Начало координат - левый нижний угол платы, вид сверху (оба слоя - со стороны Top)."""


def g(v):
    return "%d" % round(v * 1e6)


class Gbr:
    def __init__(self, title, func, ox, oy):
        self.title, self.func, self.ox, self.oy = title, func, ox, oy
        self.body = []
        self.ap = {}
        self.pol = None

    def _pol(self, p):
        if p != self.pol:
            self.body.append("%%LP%s*%%" % p); self.pol = p

    def _ap(self, d):
        d = round(d, 4)
        if d not in self.ap:
            self.ap[d] = 11 + len(self.ap)
        return self.ap[d]

    def region(self, pts, pol="D"):
        self._pol(pol)
        X = [(x + self.ox, y + self.oy) for x, y in pts]
        self.body += ["G36*", "X%sY%sD02*" % (g(X[0][0]), g(X[0][1]))]
        self.body += ["X%sY%sD01*" % (g(x), g(y)) for x, y in X[1:] + X[:1]]
        self.body.append("G37*")

    def rect(self, x1, x2, y1, y2, pol="D"):
        self.region([(x1, y1), (x2, y1), (x2, y2), (x1, y2)], pol)

    def circle(self, x, y, d, pol="D"):
        self._pol(pol)
        self.body += ["D%d*" % self._ap(d), "X%sY%sD03*" % (g(x + self.ox), g(y + self.oy))]

    def outline(self, W, H):
        self._pol("D")
        self.body.append("D10*")
        pts = [(0, 0), (W, 0), (W, H), (0, H)]
        self.body.append("X%sY%sD02*" % (g(0), g(0)))
        self.body += ["X%sY%sD01*" % (g(x), g(y)) for x, y in pts[1:] + pts[:1]]

    def save(self, path):
        head = ["G04 %s*" % self.title, "G04 units mm, origin = lower left board corner, view from top*",
                "%FSLAX46Y46*%", "%MOMM*%", "%%TF.FileFunction,%s*%%" % self.func, "%ADD10C,0.100000*%"]
        head += ["%%ADD%dC,%.4f*%%" % (c, d) for d, c in self.ap.items()]
        head.append("G01*")
        path.write_text("\n".join(head + self.body + ["M02*"]) + "\n", encoding="ascii")


def excellon(path, holes, plated, title, ox, oy):
    """holes: [(x, y, D)] в координатах модели; в файл - со сдвигом (ox, oy)."""
    tools = sorted({round(d, 3) for _, _, d in holes})
    L = ["M48", ";%s - %s" % (title, "PLATED THROUGH HOLES (finished diameters)" if plated else "NON-PLATED HOLES"),
         ";units mm, origin = lower left board corner, view from top", "METRIC,LZ", "FMAT,2"]
    L += ["T%dC%.3f" % (i + 1, d) for i, d in enumerate(tools)] + ["%", "G90", "G05"]
    for i, d in enumerate(tools):
        L.append("T%d" % (i + 1))
        L += ["X%.4fY%.4f" % (x + ox, y + oy) for x, y, dd in holes if round(dd, 3) == d]
    L.append("M30")
    path.write_text("\n".join(L) + "\n", encoding="ascii")

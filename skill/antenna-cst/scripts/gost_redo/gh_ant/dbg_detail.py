# -*- coding: utf-8 -*-
"""Отладка выноски выносного элемента (_detail_mark): что проверяется и что пересекается. Ничего не пишет в пакеты."""
import math
import sys
from pathlib import Path

sys.path.insert(0, r"C:\WORK\gh_ant")
import ghpkg as g  # noqa: E402

aid = sys.argv[1]
A = g.load_ant(aid)
A["_redraw"] = True
st = g.load_state(A)
inf = g.info(A)
P = {k: v for k, _, v in inf["params"]}
orig = g._detail_mark


def dm(S, c, w, h, letter, ang=45.0, L=8.0):
    a, b = w / 2 * 2 ** 0.25 + 1.5, h / 2 * 2 ** 0.25 + 1.5
    t = math.radians(ang)
    sx, sy = (1 if math.cos(t) >= 0 else -1), (1 if math.sin(t) >= 0 else -1)
    ct, st_ = math.cos(t), math.sin(t)
    p0 = (c[0] + a * sx * abs(ct) ** 0.5, c[1] + b * sy * abs(st_) ** 0.5)
    for LL in (L, L * 1.6, L * 2.2, L * 3.0, L * 4.0):
        p1 = (p0[0] + sx * LL * 0.7, p0[1] + sy * LL * 0.7)
        p2 = (p1[0] + sx * 7, p1[1])
        box = (min(p1[0], p2[0]) - 0.5, p1[1] - 0.5, max(p1[0], p2[0]) + 0.5, p1[1] + 7.0)
        hits = [(p, q) for p, q in S.segs if g._seg_box(p, q, box)]
        print("ang %s LL %.1f box %s hits %d %s" % (ang, LL, tuple(round(x, 1) for x in box), len(hits),
                                                   [tuple(map(lambda v: tuple(round(x, 1) for x in v), h)) for h in hits[:3]]))
        if not hits:
            break
    return orig(S, c, w, h, letter, ang, L)


g._detail_mark = dm
d = Path(r"C:\Users\D9F8~1\AppData\Local\Temp\claude\C--Users-----------\840aaf6e-1a11-4b94-867e-2d0ce2a24745\scratchpad\dbg")
d.mkdir(exist_ok=True)
logl = []
product = (A.get("product_ru") or A.get("title_ru"))[:34]
G = g.pcb_geometry(A)
g.drawings_pcb(A, G, P, d, logl, product)
print("\n".join(logl))

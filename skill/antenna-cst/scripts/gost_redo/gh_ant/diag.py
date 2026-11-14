# -*- coding: utf-8 -*-
"""Диагностика наездов: какие отрезки задевает текст (как в eskd.Sheet.check). Подключается к ghpkg._best_sheet.
python diag.py <id> — перерисовка пакета с печатью отрезков для каждого варианта листа."""
import sys

import numpy as np

sys.path.insert(0, r"C:\WORK\gh_ant")
sys.path.insert(0, r"C:\WORK\gost_redo\gh_ant")
import ghpkg as g  # noqa: E402


def diag(S):
    S.fig.canvas.draw()
    r = S.fig.canvas.get_renderer()
    inv = S.ax.transData.inverted()
    out = []
    for t in S.texts:
        bb = t.get_window_extent(r)
        (x0, y0), (x1, y1) = inv.transform([[bb.x0, bb.y0], [bb.x1, bb.y1]])
        x0, x1 = min(x0, x1) + 0.3, max(x0, x1) - 0.3
        y0, y1 = min(y0, y1) + 0.3, max(y0, y1) - 0.3
        for p, q in S.segs:
            if g._seg_box(p, q, (x0, y0, x1, y1)):
                out.append("«%s» [%.1f..%.1f × %.1f..%.1f] x отрезок (%.1f, %.1f)-(%.1f, %.1f)"
                           % (t.get_text()[:30], x0, x1, y0, y1, p[0], p[1], q[0], q[1]))
                break
    out += [x for x in S.check() if "текст/линия" not in x]
    return out


_orig = g._best_sheet


def _best(build, variants):
    for v in variants:
        S, k = build(v)
        if S is None:
            continue
        print("вариант", v)
        for x in diag(S)[:12]:
            print("   ", x)
        g.E.plt.close(S.fig)
    return _orig(build, variants)


g._best_sheet = _best

if __name__ == "__main__":
    import redraw
    redraw.redraw(sys.argv[1], [])

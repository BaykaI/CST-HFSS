# -*- coding: utf-8 -*-
"""ghpkg: медь — объединение тел (контур объединения, без внутренних границ перекрывающихся/примыкающих тел CST),
выносной элемент — те же функции с обрезкой по окну."""
p = r"C:\WORK\gh_ant\ghpkg.py"
s = open(p, encoding="utf-8").read()

i0 = s.index("def _pcb_copper(V, G, lay, tr=lambda L: L, hatch=\"////\"):")
i1 = s.index("def _pcb_vias(V, G, tr=lambda L: L):")
new_copper = '''def _clip_seg(p, q, r):
    """Отрезок pq, обрезанный прямоугольником r = (x0, y0, x1, y1), или None."""
    t0, t1 = 0.0, 1.0
    dx, dy = q[0] - p[0], q[1] - p[1]
    for pp, qq in ((-dx, p[0] - r[0]), (dx, r[2] - p[0]), (-dy, p[1] - r[1]), (dy, r[3] - p[1])):
        if abs(pp) < 1e-12:
            if qq < 0:
                return None
        else:
            t = qq / pp
            if pp < 0:
                t0 = max(t0, t)
            else:
                t1 = min(t1, t)
            if t0 > t1:
                return None
    return (p[0] + t0 * dx, p[1] + t0 * dy), (p[0] + t1 * dx, p[1] + t1 * dy)


def _copper_loops(G, lay, tr=lambda L: L):
    """[(номер тела, контур меди, [вырезы этого тела])] слоя (координаты после tr)."""
    out = []
    for oi, o in enumerate(G["layers"][lay]):
        holes = [np.asarray(tr(L), float) for L, dd in o["loops"] if dd % 2 == 1]
        for L, dd in o["loops"]:
            if dd % 2 == 0:
                out.append((oi, np.asarray(tr(L), float), holes))
    return out


def _union_runs(loops, k, win=None, eps=1e-3):
    """Контур объединения меди: части рёбер, снаружи которых нет меди другого тела (тела CST, перекрывающиеся или
    примыкающие друг к другу, — один проводник: внутренние границы не рисуются). k — масштаб (шаг проверки 0,15 мм
    листа); win — окно (мм модели), вне которого рёбра не нужны. -> [(p, q)] в координатах модели."""
    from matplotlib.path import Path as MPath
    P = [(oi, MPath(L), L, [MPath(H) for H in hs]) for oi, L, hs in loops]
    bbs = [(L.min(0), L.max(0)) for _, L, _ in loops]
    step = 0.15 / k
    out = []
    for i, (oi, _, L, _) in enumerate(P):
        lo, hi = bbs[i]
        if win is not None and (hi[0] < win[0] or lo[0] > win[2] or hi[1] < win[1] or lo[1] > win[3]):
            continue
        sg = 1.0 if parea(L) > 0 else -1.0
        oth = [P[j] for j in range(len(P)) if j != i and (bbs[j][0] <= hi + 1e-3).all() and (bbs[j][1] >= lo - 1e-3).all()]
        for a, b in zip(L, np.roll(L, -1, 0)):
            if win is not None:
                cs = _clip_seg(a, b, win)
                if cs is None:
                    continue
                a, b = np.array(cs[0]), np.array(cs[1])
            ln = float(np.hypot(*(b - a)))
            if ln < 1e-9:
                continue
            if not oth:
                out.append((tuple(a), tuple(b)))
                continue
            n = max(1, int(math.ceil(ln / step)))
            m = a + np.outer((np.arange(n) + 0.5) / n, b - a)
            d = (b - a) / ln
            q = m + sg * eps * np.array([d[1], -d[0]])            # точка рядом с ребром снаружи тела
            cov = np.zeros(n, bool)
            for _, Pj, _, Hj in oth:
                c = Pj.contains_points(q)
                for H in Hj:
                    c &= ~H.contains_points(q)
                cov |= c
            k0 = None
            for kk in range(n + 1):
                free = kk < n and not cov[kk]
                if free and k0 is None:
                    k0 = kk
                elif not free and k0 is not None:
                    out.append((tuple(a + (b - a) * k0 / n), tuple(a + (b - a) * kk / n)))
                    k0 = None
    return out


def _hatch_patch(V, L, hatch):
    """Штриховка области (без контура — контур рисуется отдельно)."""
    from matplotlib.patches import Polygon as MPolygon
    V.S.ax.add_patch(MPolygon([V.P(*p) for p in L], closed=True, fc="none", ec="k", hatch=hatch, lw=0))


def _pcb_copper(V, G, lay, tr=lambda L: L, hatch="////", style="hatch", win=None):
    """Проводящий рисунок слоя: штриховка (style 'hatch') или только контур ('outline'), контур — объединение тел
    меди, вырезы — белым поверх с контуром. win — окно выносного элемента (мм модели): всё обрезается по нему."""
    loops = _copper_loops(G, lay, tr)
    cl = (lambda L: clip_rect(L, *win)) if win is not None else (lambda L: L)
    lw = E.LW_MAIN if style == "hatch" else E.LW_THIN
    if style == "hatch":
        for _, L, _ in loops:
            c = cl(L)
            if len(c) >= 3:
                _hatch_patch(V, c, hatch)
    for p, q in _union_runs(loops, V.k, win):
        V.S.line(V.P(*p), V.P(*q), lw)
    done = set()
    for oi, _, hs in loops:
        if oi in done:
            continue
        done.add(oi)
        for H in hs:
            c = cl(H)
            if len(c) >= 3:
                V.poly(c, lw, fill="white" if style == "hatch" else None)


'''
s = s[:i0] + new_copper + s[i1:]

old_det = s[s.index("        # det['layers'] (необяз.): [(\"top\"|\"bot\", \"hatch\"|\"outline\"), ...]; по умолчанию — верхний слой штриховкой."):
            s.index("        _wavy_frame(S, n0, X0, Y0, (x2 - x1) * kd, (y2 - y1) * kd,")]
new_det = '''        # det['layers'] (необяз.): [("top"|"bot", "hatch"|"outline"), ...]; по умолчанию — верхний слой штриховкой.
        # Нижний слой — вид сверху сквозь плату (не зеркально), штриховка в другую сторону; outline — тонкий контур.
        wn = (x1 - e, y1 - e, x2 + e, y2 + e)
        for lay, sty in det.get("layers", [("top", "hatch")]):
            _pcb_copper(Vd, G, lay, hatch="////" if lay == "top" else "\\\\\\\\\\\\\\\\", style=sty, win=wn)
        if draw_v:
            _pcb_vias(Vd, G, clip)
        for a_, b_ in zip(ol, np.roll(ol, -1, 0)):          # кромки платы в окне
            cs = _clip_seg(a_, b_, wn)
            if cs is not None:
                S.line(Vd.P(*cs[0]), Vd.P(*cs[1]), E.LW_MAIN)
'''
s = s.replace(old_det, new_det)
open(p, "w", encoding="utf-8").write(s)
print("ok")

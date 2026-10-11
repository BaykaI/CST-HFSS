# -*- coding: utf-8 -*-
"""Независимый разбор DXF_corr: LINE/ARC -> замкнутые контуры (дуги дискретизируются очень мелко, 0,002 мм)."""
import ezdxf, math, json, sys
import numpy as np

D = r"C:\Users\Константин\Desktop\Антенны в продакшн\!На обработку\2.4 Вивальди + измерения\DXF_corr"
TOL = 1e-3
CH = 0.002


def arc_pts(c, r, a0, a1):
    sweep = (a1 - a0) % 360.0
    if sweep < 1e-9:
        sweep = 360.0
    dth = 2 * math.acos(max(-1, 1 - CH / r))
    n = max(2, int(math.ceil(math.radians(sweep) / dth)) + 1)
    return [(c[0] + r * math.cos(math.radians(a0 + sweep * k / (n - 1))), c[1] + r * math.sin(math.radians(a0 + sweep * k / (n - 1)))) for k in range(n)]


def segs_of(name):
    doc = ezdxf.readfile(D + "\\" + name + ".dxf")
    segs = []
    for e in doc.modelspace():
        t = e.dxftype()
        if t == "LINE":
            segs.append([(e.dxf.start.x, e.dxf.start.y), (e.dxf.end.x, e.dxf.end.y)])
        elif t == "ARC":
            segs.append(arc_pts((e.dxf.center.x, e.dxf.center.y), e.dxf.radius, e.dxf.start_angle, e.dxf.end_angle))
        elif t == "POLYLINE":
            p = [(v.dxf.location.x, v.dxf.location.y) for v in e.vertices]
            p.append(p[0])
            segs.append(p)
    return segs


def chain(segs):
    segs = [list(s) for s in segs]
    used = [False] * len(segs)
    loops = []
    for i in range(len(segs)):
        if used[i]:
            continue
        used[i] = True
        cur = list(segs[i])
        while True:
            if math.dist(cur[0], cur[-1]) < TOL and len(cur) > 2:
                break
            found = False
            for j in range(len(segs)):
                if used[j]:
                    continue
                s = segs[j]
                if math.dist(cur[-1], s[0]) < TOL:
                    cur += s[1:]; used[j] = True; found = True; break
                if math.dist(cur[-1], s[-1]) < TOL:
                    cur += s[::-1][1:]; used[j] = True; found = True; break
            if not found:
                print("  ! open chain from", cur[0], "to", cur[-1], file=sys.stderr)
                break
        loops.append(cur)
    return loops


def area(p):
    a = np.array(p)
    x, y = a[:, 0], a[:, 1]
    return 0.5 * float(np.sum(x[:-1] * y[1:] - x[1:] * y[:-1]))


if __name__ == "__main__":
    out = {}
    for name in ("KeepOut", "Top", "Bottom"):
        loops = chain(segs_of(name))
        print("=====", name, len(loops), "loops")
        res = []
        for L in loops:
            a = np.array(L)
            A = area(L)
            res.append(L)
            print("  n=%5d area=%10.4f  x %.4f..%.4f  y %.4f..%.4f  ctr (%.4f, %.4f)" % (len(L), A, a[:, 0].min(), a[:, 0].max(), a[:, 1].min(), a[:, 1].max(), a[:, 0].mean(), a[:, 1].mean()))
        out[name] = res
    json.dump(out, open(r"C:\WORK\prod\viv24\verify_geom\dxf_loops.json", "w"))

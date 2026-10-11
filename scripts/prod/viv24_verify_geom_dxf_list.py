# -*- coding: utf-8 -*-
import ezdxf, collections, math
D = r"C:\Users\Константин\Desktop\Антенны в продакшн\!На обработку\2.4 Вивальди + измерения\DXF_corr"
for name in ("KeepOut", "Top", "Bottom"):
    doc = ezdxf.readfile(D + "\\" + name + ".dxf")
    msp = doc.modelspace()
    print("=====", name, "units", doc.header.get("$INSUNITS"), "ver", doc.dxfversion)
    cnt = collections.Counter((e.dxftype(), e.dxf.layer) for e in msp)
    for k, v in cnt.items():
        print("  ", k, v)
    xs, ys = [], []
    for e in msp:
        t = e.dxftype()
        if t == "LINE":
            xs += [e.dxf.start.x, e.dxf.end.x]; ys += [e.dxf.start.y, e.dxf.end.y]
        elif t == "CIRCLE":
            c = e.dxf.center; r = e.dxf.radius
            print("   CIRCLE c=(%.4f, %.4f) r=%.4f" % (c.x, c.y, r))
        elif t == "ARC":
            c = e.dxf.center
            xs.append(c.x); ys.append(c.y)
        elif t == "LWPOLYLINE":
            pts = list(e.get_points("xyb"))
            xs += [p[0] for p in pts]; ys += [p[1] for p in pts]
            print("   LWPOLY n=%d closed=%s bulges=%d x %.3f..%.3f y %.3f..%.3f" % (len(pts), e.closed, sum(1 for p in pts if abs(p[2]) > 1e-12),
                  min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts)))
        elif t == "POLYLINE":
            pts = [v.dxf.location for v in e.vertices]
            print("   POLY n=%d closed=%s" % (len(pts), e.is_closed))
    if xs:
        print("  bbox lines/poly x %.4f..%.4f y %.4f..%.4f" % (min(xs), max(xs), min(ys), max(ys)))

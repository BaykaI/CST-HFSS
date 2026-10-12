# -*- coding: utf-8 -*-
"""Полный разбор B-rep STEP (AP214, T-FLEX): грани -> поверхность (тип, начало, ось, радиус) -> контуры -> рёбра
(тип кривой, центр/ось/радиус, концы). Выход: текст в stdout и JSON (если задан --json путь).
python -I step_dump.py file.stp [--json out.json]"""
import re
import sys
import json
import math
sys.stdout.reconfigure(encoding="utf-8")


def parse(fn):
    txt = open(fn, encoding="latin-1").read()
    E = {}
    # сложные сущности вида #3=(A()B()...) пропускаем — они только про единицы/контекст
    for m in re.finditer(r"#(\d+)\s*=\s*([A-Z0-9_]+)\s*\((.*?)\)\s*;", txt, re.S):
        E[int(m.group(1))] = (m.group(2), m.group(3))
    # B_SPLINE_SURFACE / RATIONAL — сложные; найдём отдельно как сырые строки
    raw = {}
    for m in re.finditer(r"#(\d+)\s*=\s*\((.*?)\)\s*;", txt, re.S):
        raw[int(m.group(1))] = m.group(2)
    return txt, E, raw


def refs(s):
    return [int(x) for x in re.findall(r"#(\d+)", s)]


def nums(s):
    return [float(x) for x in re.findall(r"[-+]?\d*\.?\d+(?:[Ee][-+]?\d+)?", s)]


class Step:
    def __init__(self, fn):
        self.fn = fn
        self.txt, self.E, self.raw = parse(fn)

    def pt(self, i):
        t, a = self.E[i]
        assert t in ("CARTESIAN_POINT",), t
        return [round(v, 4) for v in nums(a.split(",", 1)[1])[-3:]]

    def dir(self, i):
        t, a = self.E[i]
        assert t == "DIRECTION", t
        return [round(v, 5) for v in nums(a.split(",", 1)[1])[-3:]]

    def ax2(self, i):
        t, a = self.E[i]
        assert t == "AXIS2_PLACEMENT_3D", t
        r = refs(a)
        o = self.pt(r[0])
        z = self.dir(r[1]) if len(r) > 1 else [0, 0, 1]
        x = self.dir(r[2]) if len(r) > 2 else None
        return {"o": o, "z": z, "x": x}

    def surface(self, i):
        if i not in self.E:
            return {"type": "COMPLEX", "raw": self.raw.get(i, "")[:120]}
        t, a = self.E[i]
        r = refs(a)
        d = {"type": t, "id": i}
        if t == "PLANE":
            d.update(self.ax2(r[0]))
        elif t == "CYLINDRICAL_SURFACE":
            d.update(self.ax2(r[0]))
            d["R"] = round(nums(a.split(",", 1)[1].split(")")[-1] if False else a)[-1], 4)
        elif t == "CONICAL_SURFACE":
            d.update(self.ax2(r[0]))
            v = nums(a)
            d["R"] = round(v[-2], 4)
            d["half_angle_deg"] = round(v[-1], 4)
        elif t == "TOROIDAL_SURFACE":
            d.update(self.ax2(r[0]))
            v = nums(a)
            d["R"], d["r"] = round(v[-2], 4), round(v[-1], 4)
        elif t == "SPHERICAL_SURFACE":
            d.update(self.ax2(r[0]))
            d["R"] = round(nums(a)[-1], 4)
        else:
            d["raw"] = a[:150]
        return d

    def curve(self, i):
        if i not in self.E:
            return {"type": "COMPLEX", "raw": self.raw.get(i, "")[:200]}
        t, a = self.E[i]
        r = refs(a)
        d = {"type": t}
        if t == "LINE":
            d["p"] = self.pt(r[0])
            vt, va = self.E[r[1]]
            vr = refs(va)
            d["dir"] = self.dir(vr[0])
        elif t == "CIRCLE":
            d.update(self.ax2(r[0]))
            d["R"] = round(nums(a)[-1], 4)
        elif t == "ELLIPSE":
            d.update(self.ax2(r[0]))
            v = nums(a)
            d["a"], d["b"] = round(v[-2], 4), round(v[-1], 4)
        elif t == "B_SPLINE_CURVE_WITH_KNOTS":
            cps = [self.pt(k) for k in r if k in self.E and self.E[k][0] == "CARTESIAN_POINT"]
            d["ncp"] = len(cps)
            d["deg"] = int(nums(a.split(",", 1)[1])[0])
            d["cp_first"] = cps[0]
            d["cp_last"] = cps[-1]
            d["cps"] = cps
        elif t in ("SURFACE_CURVE", "SEAM_CURVE"):
            d = self.curve(r[0])
            d["wrapped"] = t
        else:
            d["raw"] = a[:150]
        return d

    def edge(self, oe):
        t, a = self.E[oe]
        assert t == "ORIENTED_EDGE", t
        r = refs(a)
        ec = r[0]
        sense = a.strip().endswith(".T.")
        t2, a2 = self.E[ec]
        r2 = refs(a2)
        v1 = self.pt(refs(self.E[r2[0]][1])[0])
        v2 = self.pt(refs(self.E[r2[1]][1])[0])
        c = self.curve(r2[2])
        return {"edge": ec, "sense": sense, "v1": v1, "v2": v2, "curve": c}

    def faces(self):
        out = []
        for i, (t, a) in sorted(self.E.items()):
            if t != "ADVANCED_FACE":
                continue
            r = refs(a)
            *bounds, surf = r
            same = a.strip().endswith(".T.")
            loops = []
            for b in bounds:
                bt, ba = self.E[b]
                outer = bt == "FACE_OUTER_BOUND"
                lr = refs(ba)[0]
                lt, la = self.E[lr]
                if lt == "VERTEX_LOOP":
                    loops.append({"outer": outer, "vertex": True, "edges": []})
                    continue
                edges = [self.edge(k) for k in refs(la)]
                loops.append({"outer": outer, "edges": edges})
            s = self.surface(surf)
            pts = [e["v1"] for L in loops for e in L["edges"]] + [e["v2"] for L in loops for e in L["edges"]]
            for L in loops:
                for e in L["edges"]:
                    c = e["curve"]
                    if c["type"] == "CIRCLE":
                        # добавим точки дуги для bbox (грубо: 4 экстремума, если на окружности)
                        pass
            bb = None
            if pts:
                xs, ys, zs = zip(*pts)
                bb = [min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)]
            out.append({"face": i, "same_sense": same, "surface": s, "loops": loops, "vbbox": bb})
        return out


def fmt_v(v):
    return "(" + ", ".join("%.3f" % x for x in v) + ")"


def describe_curve(c):
    t = c["type"]
    if t == "LINE":
        return "LINE p=%s d=%s" % (fmt_v(c["p"]), fmt_v(c["dir"]))
    if t == "CIRCLE":
        return "CIRCLE R=%.4f c=%s n=%s" % (c["R"], fmt_v(c["o"]), fmt_v(c["z"]))
    if t == "ELLIPSE":
        return "ELLIPSE a=%.4f b=%.4f c=%s n=%s" % (c["a"], c["b"], fmt_v(c["o"]), fmt_v(c["z"]))
    if t == "B_SPLINE_CURVE_WITH_KNOTS":
        return "BSPLINE deg=%d ncp=%d %s..%s" % (c["deg"], c["ncp"], fmt_v(c["cp_first"]), fmt_v(c["cp_last"]))
    return t + " " + c.get("raw", "")[:80]


def main(fn, jout=None):
    S = Step(fn)
    F = S.faces()
    print("=" * 100)
    print(fn, " граней:", len(F))
    for f in F:
        s = f["surface"]
        st = s["type"]
        extra = ""
        if "R" in s:
            extra += " R=%.4f" % s["R"]
        if "half_angle_deg" in s:
            extra += " полуугол=%.4f°" % s["half_angle_deg"]
        if "o" in s:
            extra += " o=%s n=%s" % (fmt_v(s["o"]), fmt_v(s["z"]))
        print("\nГРАНЬ #%d %s%s  same_sense=%s" % (f["face"], st, extra, f["same_sense"]))
        if f["vbbox"]:
            b = f["vbbox"]
            print("   вершины bbox: x[%.3f..%.3f] y[%.3f..%.3f] z[%.3f..%.3f]" % tuple(b))
        for L in f["loops"]:
            print("   контур %s, рёбер %d" % ("внешн" if L["outer"] else "внутр", len(L["edges"])))
            for e in L["edges"]:
                print("     e#%d %s -> %s : %s" % (e["edge"], fmt_v(e["v1"]), fmt_v(e["v2"]), describe_curve(e["curve"])))
    if jout:
        json.dump(F, open(jout, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    a = sys.argv[1:]
    j = None
    if "--json" in a:
        k = a.index("--json")
        j = a[k + 1]
        del a[k:k + 2]
    for f in a:
        main(f, j)

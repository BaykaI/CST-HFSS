# -*- coding: utf-8 -*-
import json, sys
import numpy as np
T = json.load(open(r"C:\WORK\patch24\meta\panel_k\KB_\table.json", encoding="utf-8"))
def bstr(r):
    s = []
    for b in r["boards"]:
        t = b["typ"]
        x = "%s%g" % (t, b["am"]) + ("x%g" % b["amy"] if abs(b["amy"] - b["am"]) > 1e-6 else "") + "@%g" % b["gm"]
        if b["N"] > 1: x += "p%g" % b["pm"]
        if b["cm"]: x += "c%g" % b["cm"]
        if b["rot"]: x += "r%g" % b["rot"]
        if b["ccut"]: x += "cc%d" % b["ccut"]
        if b["wm"] != 1.5: x += "w%g" % b["wm"]
        if b["shape"]: x += "o"
        if b["side"] < 0: x += "dn"
        s.append(x)
    return " + ".join(s) if s else "патч"
def line(r):
    g = lambda k: ("%5.2f" % r[k]) if k in r else "  -  "
    p = lambda k: ("%5.0f" % r[k]) if k in r else "  -  "
    return "%-22s n%s w14 %3.0f w20 %3.0f Km %.2f КЭ245 %.2f wE %3.0f G %.2f | rat %s %s %s | ph %s %s %s | %s" % (
        r["tag"], r["nwl"], r["w14"], r["w20"], r["kmax"], r["e245"], r["we"], r["G245"] or 0, g("rat240"), g("rat245"), g("rat250"), p("ph240"), p("ph245"), p("ph250"), bstr(r))
if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "tags":
        for r in T:
            if any(r["tag"].startswith(p) for p in sys.argv[2:]): print(line(r))
    elif mode == "pareto":
        R = [r for r in T if r["kmax"] <= float(sys.argv[2]) and "ff" not in r["extra"]]
        R.sort(key=lambda r: -r["w14"])
        best = -1
        for r in R:
            if r["e245"] > best + 1e-9:
                best = r["e245"]; print(line(r))
    elif mode == "top":
        key = sys.argv[2]; n = int(sys.argv[3])
        for r in sorted(T, key=lambda r: -r.get(key, -1e9))[:n]: print(line(r))
    elif mode == "prefixes":
        import collections, re
        c = collections.Counter(re.split(r"[_\d]", r["tag"])[0] for r in T)
        print(c)
